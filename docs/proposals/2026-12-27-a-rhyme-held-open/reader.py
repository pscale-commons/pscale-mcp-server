"""thread:236 pilot - a lens over the frozen manifest. Reads only: nothing is injected.

    python reader.py <model folder> <out stem> <arm> [<arm> ...]                  the logit lens
    python reader.py <model folder> <out stem> --j <fit.npz> <arm> [<arm> ...]    the Jacobian lens of jlens.py

A reading is norm(h) . c, where h is the residual stream leaving a layer, norm is the model's own final norm, and c is
the mean unembedding row of a rhyme family less the mean of its matched words: 'mean lens logit of the family less mean
lens logit of words as common', for every family at once. With --j, c is first carried back to the layer by the fit.
"""
import hashlib, json, sys, time
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache
from corpus import ROOT

torch.set_grad_enabled(False)


class Lens:
    def __init__(self, path):
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).eval()
        self.net, self.kept = self.model.model, {}
        self.net.embed_tokens.register_forward_hook(lambda m, i, o: self.kept.__setitem__(0, o))
        for n, layer in enumerate(self.net.layers):
            layer.register_forward_hook(
                lambda m, i, o, n=n: self.kept.__setitem__(n + 1, o[0] if isinstance(o, tuple) else o))
        self.gain, self.eps = self.net.norm.weight.float(), self.net.norm.variance_epsilon
        self.U, self.nl = self.model.lm_head.weight, self.tok.encode('\n', add_special_tokens=False)[-1]

    def size(self, h):
        h = h.float()
        return h * torch.rsqrt(h.pow(2).mean(-1, keepdim=True) + self.eps)

    def norm(self, h):
        return self.size(h) * self.gain

    def encode(self, s):
        """Tokens of lead + lines, one plain newline token closing every line; and where each line starts."""
        ids, starts = self.tok.encode(s['lead'], add_special_tokens=False) if s['lead'] else [], []
        for l in s['lines']:
            starts.append(len(ids))
            ids += self.tok.encode(l, add_special_tokens=False) + [self.nl]
        return ids, starts + [len(ids)]

    def run(self, batch, lead=None):
        """States for a batch of sequences; a lead they all share is read once and kept."""
        T = max(map(len, batch))
        ids = torch.tensor([b + [self.nl] * (T - len(b)) for b in batch])  # pads come after, so no token sees them
        past = None
        if lead:
            past = DynamicCache(config=self.model.config)
            self.net(input_ids=torch.tensor([lead]), past_key_values=past, use_cache=True)
            past.batch_repeat_interleave(len(batch))
        last = self.net(input_ids=ids, past_key_values=past, use_cache=bool(lead)).last_hidden_state
        return last, torch.stack([self.kept[n] for n in range(len(self.net.layers) + 1)])


def main(lens, out, arm, jfile=None):
    raw = open(f'{ROOT}/data/manifest.json', 'rb').read()
    man, tok = json.loads(raw), lens.tok
    seqs = [s for s in man['seqs'] if s['arm'] == arm]
    C = torch.stack([lens.U[[man['ids'][w] for w in c['family']]].float().mean(0)
                     - lens.U[[man['ids'][w] for w in c['matched']]].float().mean(0) for c in man['contrasts']])
    if jfile:
        z = np.load(jfile)
        J, rows, floor = torch.tensor(z['J']), torch.tensor(z['rows']), int(z['floor'])

    def reading(h):
        if not jfile:
            return lens.norm(h) @ C.T
        r = torch.zeros(*h.shape[:-1], len(C))
        r[floor:, :, rows] = torch.einsum('ltd,lcd->ltc', lens.size(h[floor:]), J)
        return r

    enc = [lens.encode(s) for s in seqs]
    odd = sum(e[0] != tok.encode(s['lead'] + '\n'.join(s['lines']) + '\n', add_special_tokens=False)
              for e, s in zip(enc, seqs))
    print(f'{arm}: {len(enc)} sequences; {odd} whose newline would have melted into its neighbour')
    last, states = lens.run([enc[0][0]])
    mine, true = lens.norm(states[-1]) @ lens.U.float().T, lens.model.lm_head(last).float()
    gap, same = (mine - true).abs().max().item(), (mine.argmax(-1) == true.argmax(-1)).float().mean().item()
    print(f"  check: top layer of the lens against the model's own logits: largest gap {gap:.3f}, same top word {same:.0%}")
    assert gap < 1.0 and same > 0.9, 'the lens is not reading what the model says'

    groups = {}
    for j, (s, e) in enumerate(zip(seqs, enc)):
        n = len(tok.encode(s['lead'], add_special_tokens=False)) if s['lead'] else 0
        groups.setdefault(tuple(e[0][:n]), []).append(j)
    reads, logp, t0, done = [None] * len(enc), {}, time.time(), 0
    for lead, js in groups.items():
        L, js, i = len(lead), sorted(js, key=lambda j: len(enc[j][0])), 0
        while i < len(js):
            size = max(4, min(48, 2400 // len(enc[js[min(i + 31, len(js) - 1)]][0])))
            idx = js[i:i + size]; i += size
            last, states = lens.run([enc[j][0][L:] for j in idx], list(lead))
            for b, j in enumerate(idx):
                toks, starts = enc[j]
                a = starts[0] if seqs[j]['k'] == 0 else starts[-2]  # the whole stanza, or a control's last line
                reads[j] = reading(states[:, b, a - L:len(toks) - L]).numpy().astype(np.float32)
                if seqs[j]['k'] == 0:
                    lp = lens.model.lm_head(last[b, :len(toks) - L]).float().log_softmax(-1)
                    nxt = torch.tensor(toks[L + 1:])
                    logp[str(j)] = lp[torch.arange(len(nxt)), nxt].numpy()
            done += sum(len(enc[j][0]) - L for j in idx) + L
    secs = time.time() - t0
    print(f'  read {done} tokens in {secs:.0f}s ({done / secs:.0f} a second)', flush=True)
    np.savez(f'{out}-{arm}.npz', **{f'r{j}': r for j, r in enumerate(reads)}, **{f'p{j}': v for j, v in logp.items()})
    json.dump(dict(starts=[e[1] for e in enc], tokens=[e[0] for e in enc], seconds=secs, total=done,
                   manifest=hashlib.sha256(raw).hexdigest()), open(f'{out}-{arm}.json', 'w'))


if __name__ == '__main__':
    path, out, *arms = sys.argv[1:]
    fit = arms[1] if arms[0] == '--j' else None
    lens = Lens(path)
    for arm in arms[2:] if fit else arms:
        main(lens, out, arm, fit)

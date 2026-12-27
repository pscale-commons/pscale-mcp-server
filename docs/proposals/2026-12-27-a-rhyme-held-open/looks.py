"""thread:236.13 - what a small model looks back at as a rhyme falls due, and what is left when the look is cut.

    python looks.py build  <model folder>     the texts and the choices, frozen and hashed before anything is read
    python looks.py read   <model folder>     every head's attention, uncut
    python looks.py cut    <model folder>     the same texts with looks barred
    python looks.py report

keel's question (pool:weft 1363): a reader has the page in front of it, so it need not carry a rhyme. Where does it look
as the rhyme falls due, and does the rhyme fall when that look is cut? Forty quatrains, both ways round, each after two
others in the same order. Q is the last token before the rhyme word of line 3 or 4, where the rhyme is lit.
"""
import hashlib, json, os, random, re, sys, time
import numpy as np, torch
import wordfreq
from corpus import ROOT, parts

OUT = f'{ROOT}/data/looks'
DUE = {('ABAB', 3): 1, ('ABAB', 4): 2, ('ABBA', 3): 2, ('ABBA', 4): 1}  # the line whose word is answered; the other is open
CHOICES = dict(
    look='attention from Q to the rhyme word of line 1 or 2, less its mean attention to the other content words of that '
         'same line (three letters or more, Zipf under 6): same line, same distance, only not the rhyme',
    heads='a head follows the scheme when its look at the due word beats its look at the other open word in all four '
          'cells (lines 3 and 4, both orders) and by a t of its forty-cell mean that clears 0.05 over every head tried',
    crossing='heads are chosen on one set of twenty and cut on the other',
    fallback='no such head: every head from the layer where the rhyme lights',
    left='(reading under a cut - reading with the word hidden) / (uncut - hidden), a ratio of means over quatrains',
    settles='the line barred from the word: under a quarter left, nothing was held; over three quarters, it was carried; '
            'between, both',
    reading='the due family less its matched words at Q, by the top layer (what the model would say) and by layers 18-32',
    holes='each rhyme joined to the line-end word the chosen heads look at most from Q; (1 + strips - edges) / 2')
CUTS = ['none', 'Q, scheme heads', 'Q, scheme heads: other word', 'Q, as many other heads', 'Q, every head',
        'Q, every head: other word', 'line', 'line: other word', 'line, word and line-end', 'line, word and line-end: other',
        'only the line may look', 'hidden']


def spans(tok, line):
    """Token ids of a line, and for each of its words the tokens that carry it."""
    e = tok(line, add_special_tokens=False, return_offsets_mapping=True)
    words = [(m.group(0).strip("'").lower(), m.span()) for m in re.finditer(r"[A-Za-z']+", line)]
    return e['input_ids'], [(w, [i for i, (s, t) in enumerate(e['offset_mapping']) if s < b and t > a]) for w, (a, b) in words]


def place(tok, nl, text):
    """Where everything stands in lead + stanza: per line its start, Q, rhyme word, line-end mark, and control words."""
    ids, lines = tok.encode(text['lead'], add_special_tokens=False), []
    lead = len(ids)
    for line in text['lines']:
        t, words = spans(tok, line)
        at, (_, last) = len(ids), words[-1]
        inner = [(w, s) for w, s in words[:-1] if s and s[-1] < last[0]]
        pick = [s for w, s in inner if len(w) > 2 and wordfreq.zipf_frequency(w, 'en') < 6] or [s for w, s in inner if len(w) > 2] or [s for _, s in inner]
        lines.append(dict(start=at, Q=at + last[0] - 1, W=[at + i for i in last], N=at + len(t),
                          C=[[at + i for i in s] for s in pick]))
        ids += t + [nl]
    return ids, lead, lines


def build(path):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path)
    man, pools = json.load(open(f'{ROOT}/data/manifest.json')), json.load(open(f'{ROOT}/data/pools.json'))['pools']
    lead = {(s['q'], s['order']): s['lead'] for s in man['seqs'] if s['arm'] == 'primed' and s['k'] == 0}
    rng, texts = random.Random(236.13), []
    chosen = {tuple(q['lines']) for q in man['sets']['tenny']}
    pool = [p for p in pools['ABBA'] if 'Memoriam' in p['book'] and tuple(p['lines']) not in chosen]
    ways = lambda q, form: dict(zip(('ABAB', 'ABBA') if form == 'ABAB' else ('ABBA', 'ABAB'),
                                    (q['lines'], q['lines'][:2] + [q['lines'][3], q['lines'][2]])))
    for name, form in (('brief', 'ABAB'), ('tenny', 'ABBA')):
        for i, q in enumerate(man['sets'][name]):
            bad = {q['A'][0], q['B'][0]} | {r[0] for e in q['ends'] for r in parts(e)}
            two = rng.sample([p for p in pool if not {p['A'][0], p['B'][0]} & bad], 2)
            for o, lines in ways(q, form).items():
                before = lead[i, o] if name == 'brief' else ''.join('\n'.join(ways(p, 'ABBA')[o]) + '\n\n' for p in two)
                texts.append(dict(set=name, q=i, order=o, lead=before, lines=lines))
    blob = json.dumps(dict(choices=CHOICES, cuts=CUTS, texts=texts), sort_keys=True).encode()
    open(f'{OUT}.json', 'wb').write(blob)
    print('looks sha256', hashlib.sha256(blob).hexdigest(), '|', len(texts), 'texts')
    t = next(t for t in texts if t['set'] == 'tenny' and t['order'] == 'ABAB')
    ids, n, L = place(tok, tok.encode('\n', add_special_tokens=False)[-1], t)
    print(t['lead'] + '\n'.join(t['lines']))
    for i, l in enumerate(L, 1):
        print(f"  line {i}: Q {tok.decode([ids[l['Q']]])!r} then {tok.decode([ids[x] for x in l['W']])!r}; set beside",
              [tok.decode([ids[x] for x in c]) for c in l['C']])


class Reader:
    def __init__(self, path):
        from reader import Lens
        self.lens = Lens(path)
        self.lens.model.set_attn_implementation('eager')
        self.layers, self.net, self.seen, self.masks = self.lens.net.layers, self.lens.net, {}, None
        self.heads = self.lens.model.config.num_attention_heads
        for n, layer in enumerate(self.layers):
            layer.self_attn.register_forward_pre_hook(self.bar(n), with_kwargs=True)
            layer.self_attn.register_forward_hook(lambda m, i, o, n=n: self.seen.__setitem__(n, o[1]))
        man = json.load(open(f'{ROOT}/data/manifest.json'))
        U = self.lens.U
        self.C = {(c['set'], c['q'], c['f']): (U[[man['ids'][w] for w in c['family']]].float().mean(0)
                                               - U[[man['ids'][w] for w in c['matched']]].float().mean(0)) for c in man['contrasts']}
        self.family = {(c['set'], c['q'], c['f']): [man['ids'][w] for w in c['family']] for c in man['contrasts']}

    def bar(self, n):
        def hook(m, args, kw):
            if self.masks is not None:
                kw['attention_mask'] = self.masks[n]
            return args, kw
        return hook

    def start(self, lead):
        from transformers import DynamicCache
        self.masks, past = None, DynamicCache(config=self.lens.model.config)
        self.net(input_ids=torch.tensor([lead]), past_key_values=past, use_cache=True)
        return past

    def run(self, past, ids, n_lead, bars):
        """One row a cut. bars: per row None or (query tokens, key tokens, heads as (layers, heads) booleans or None)."""
        import copy
        past = copy.deepcopy(past); past.batch_repeat_interleave(len(bars))
        T, low = len(ids) - n_lead, torch.finfo(torch.bfloat16).min
        base = torch.triu(torch.full((T, len(ids)), low, dtype=torch.bfloat16), diagonal=n_lead + 1)
        full = base.expand(len(bars), self.heads, T, len(ids)).clone()
        self.masks = []
        for n in range(len(self.layers)):
            m = full if not any(b and b[2] is not None for b in bars) else full.clone()
            for r, b in enumerate(bars):
                if b and (n == 0 or b[2] is not None):
                    q, k, heads = b
                    on = range(self.heads) if heads is None else np.flatnonzero(heads[n])
                    for h in on:
                        m[r, h][np.ix_([x - n_lead for x in q], k)] = low
                    if heads is None:
                        full[r] = m[r]
            self.masks.append(m)
        last = self.net(input_ids=torch.tensor([ids[n_lead:]] * len(bars)), past_key_values=past, use_cache=True,
                        attention_mask={'full_attention': full}).last_hidden_state
        self.masks = None
        return last, torch.stack([self.lens.kept[n] for n in range(len(self.layers) + 1)])


def texts():
    return json.load(open(f'{OUT}.json'))['texts']


def read(path):
    R, T, out, t0 = Reader(path), texts(), {}, time.time()
    where = [place(R.lens.tok, R.lens.nl, t) for t in T]
    order = sorted(range(len(T)), key=lambda j: len(where[j][0]))
    for i in range(0, len(T), 10):
        js = order[i:i + 10]
        R.lens.run([where[j][0] for j in js])                                    # pads come after, so no token sees them
        for b, j in enumerate(js):
            ids, n, L = where[j]
            for k in (3, 4):
                l = L[k - 1]
                rows = torch.stack([R.seen[x][b, :, l['start']:l['Q'] + 1] for x in range(len(R.layers))]).float()
                want = [rows[..., L[i]['W']].sum(-1) for i in range(3)] + [rows[..., [L[i]['N']]].sum(-1) for i in range(3)] \
                    + [torch.stack([rows[..., c].sum(-1) for c in L[i]['C']]).mean(0) for i in range(3)]
                out[f'{j}_{k}'] = torch.stack(want, -1).numpy().astype(np.float32)  # (layers, heads, tokens, W1-3 N1-3 C1-3)
    np.savez(f'{OUT}-seen.npz', **out)
    print(f'read {len(T)} texts in {time.time() - t0:.0f}s')


def at_q():
    """look[set][q, order, line k] = (layers, heads, 9) at Q."""
    z, T = np.load(f'{OUT}-seen.npz'), texts()
    return {(t['set'], t['q'], t['order'], k): z[f'{j}_{k}'][:, :, -1] for j, t in enumerate(T) for k in (3, 4)}


def choose(name):
    """Heads whose look changes sides with the scheme, on one set; (layers, heads) booleans, and their scores."""
    from scipy import stats
    S, cells = at_q(), []
    for (o, k), d in DUE.items():
        look = lambda s, i: s[..., i - 1] - s[..., 6 + i - 1]
        cells.append(np.stack([look(S[name, q, o, k], d) - look(S[name, q, o, k], 3 - d) for q in range(20)]))
    X = np.stack(cells)                                                        # (cells, quatrains, layers, heads)
    m = X.mean(0); t = m.mean(0) / (m.std(0, ddof=1) / 20 ** .5 + 1e-12)
    return (X.mean(1) > 0).all(0) & (stats.t.sf(t, 19) < .05 / t.size), t, X.mean(1)


def lights(path):
    """The layer where the rhyme lights: the first of three running whose uncut due reading is clear of nought."""
    from analyse import Arm, DUE as D, boot
    from transformers import AutoTokenizer
    man = json.load(open(f'{ROOT}/data/manifest.json'))
    stem = next(x for x in ('logit', 'smollm3') if os.path.exists(f'{ROOT}/data/{x}-primed.npz'))  # the first test's readings
    arm = Arm(man, 'primed', f'{ROOT}/data/{stem}', AutoTokenizer.from_pretrained(path))
    x = np.mean([[arm.net[q, o, k][:, arm.last[q, o, k] - 1, arm.own[q, f]] for q in range(arm.n)] for (o, k), f in D.items()], 0)
    clear = [boot(x[:, l], 2000)[1] > 0 for l in range(x.shape[1])]
    return next(l for l in range(len(clear) - 2) if all(clear[l:l + 3])), x.mean(0)


def cut(path):
    R, T, t0 = Reader(path), texts(), time.time()
    first, _ = lights(path)
    rng, chosen = np.random.default_rng(23613), {}
    for name, other in (('brief', 'tenny'), ('tenny', 'brief')):
        h, _, _ = choose(other)
        if not h.any():
            h = np.zeros_like(h); h[first - 1:] = True; print(f'{name}: no head stands out, so every head from layer {first}')
        spare = np.zeros_like(h)
        for l in range(h.shape[0]):
            free = np.flatnonzero(~h[l]); spare[l, rng.choice(free, min(len(free), h[l].sum()), replace=False)] = True
        chosen[name] = h, spare
    out = {}
    for j, t in enumerate(T):
        ids, n, L = place(R.lens.tok, R.lens.nl, t)
        past = R.start(ids[:n])
        for k in (3, 4):
            q, d = L[k - 1], DUE[t['order'], k]
            stop, line, Q = q['Q'] + 1, list(range(q['start'], q['Q'] + 1)), [q['Q']]
            W, X = L[d - 1], L[2 - d]
            h, spare = chosen[t['set']]
            after = list(range(W['W'][-1] + 1, stop))
            bars = [None, (Q, W['W'], h), (Q, X['W'], h), (Q, W['W'], spare), (Q, W['W'], None), (Q, X['W'], None),
                    (line, W['W'], None), (line, X['W'], None), (line, W['W'] + [W['N']], None), (line, X['W'] + [X['N']], None),
                    ([a for a in after if a < q['start']], W['W'], None), (after, W['W'], None)]
            last, states = R.run(past, ids[:stop], n, bars)
            f, g = ('A', 'B') if d == 1 else ('B', 'A')
            C = torch.stack([R.C[t['set'], t['q'], f], R.C[t['set'], t['q'], g]])
            p = R.lens.model.lm_head(last[:, -1]).float().softmax(-1)
            out[f'{j}_{k}'] = (R.lens.norm(states[:, :, -1]) @ C.T).numpy()                # (layers + 1, cuts, due | other)
            out[f'p{j}_{k}'] = np.stack([p[:, R.family[t['set'], t['q'], x]].sum(-1).numpy() for x in (f, g)], -1)
        if j % 20 == 19:
            print(f'  {j + 1}/{len(T)} texts, {time.time() - t0:.0f}s', flush=True)
    np.savez(f'{OUT}-cut.npz', **out, **{f'heads_{s}': c[0] for s, c in chosen.items()})
    print(f'cut in {time.time() - t0:.0f}s')


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        from looks_report import main
        main()
    else:
        dict(build=build, read=read, cut=cut)[sys.argv[1]](sys.argv[2])

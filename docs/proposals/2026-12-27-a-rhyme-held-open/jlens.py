"""thread:236 pilot - the Jacobian lens, fitted only along the directions the test reads.

The paper's recipe (transformer-circuits.pub/2026/workspace, 'Pseudocode'): put a gradient on the last layer's residual
stream at every position at once, carry it back to every layer, average over positions, then over passages. That takes
one backward pass per dimension, 2,048 a passage. A reading, though, is only ever J h . v, where v is a family's contrast
row under the final norm's gain, and that equals h . J'v: one pass per contrast. The one thing left out is the scale the
norm would give J h, so these readings are in units of their own, and are judged against the sham families.
"""
import json, sys, time
import numpy as np, torch
from corpus import ROOT
from reader import Lens

T, SKIP = 128, 4  # passages of 128 tokens, the first few tokens left out


def passages(tok, n):
    """n articles spread over WikiText-103's test split, saved as data/wikitext/test.parquet."""
    import pyarrow.parquet as pq
    text = pq.read_table(f'{ROOT}/data/wikitext/test.parquet')['text'].to_pylist()
    out, buf = [], ''
    for t in text:
        if t.startswith(' = ') and not t.startswith(' = = '):  # a new article
            if len(tok.encode(buf, add_special_tokens=False)) >= T:
                out.append(tok.encode(buf, add_special_tokens=False)[:T])
            buf = ''
        elif not t.startswith(' = '):
            buf += t
    step = len(out) / n
    return [out[int(i * step)] for i in range(n)]


def main(path, out, n, set_name):
    man, lens = json.load(open(f'{ROOT}/data/manifest.json')), Lens(path)
    for p in lens.model.parameters():
        p.requires_grad_(False)
    rows = [i for i, c in enumerate(man['contrasts']) if c['set'] == set_name]
    V = torch.stack([(lens.U[[man['ids'][w] for w in man['contrasts'][i]['family']]].float().mean(0)
                      - lens.U[[man['ids'][w] for w in man['contrasts'][i]['matched']]].float().mean(0)) * lens.gain
                     for i in rows])
    total, half, t0 = 0, [0, 0], time.time()
    layers = lens.net.layers
    FLOOR = len(layers) // 3  # the paper finds little to read in a model's first third

    def leaf(m, i, o):  # start the graph at FLOOR: nothing below it is read
        h = (o[0] if isinstance(o, tuple) else o).detach().requires_grad_(True)
        lens.kept[FLOOR] = h
        return (h,) + tuple(o[1:]) if isinstance(o, tuple) else h
    layers[FLOOR - 1].register_forward_hook(leaf)
    P = passages(lens.tok, n)
    print(len(P), 'passages; first:', repr(lens.tok.decode(P[0][:18])), flush=True)
    for m, ids in enumerate(P):
        with torch.enable_grad():
            lens.net(input_ids=torch.tensor([ids]), use_cache=False)
            hs = [lens.kept[l] for l in range(FLOOR, len(layers) + 1)]
            G = []
            for v in V:
                back = v.to(hs[-1].dtype).expand_as(hs[-1])
                g = torch.autograd.grad(hs[-1], hs[:-1], grad_outputs=back, retain_graph=True)
                G.append(torch.stack([x[0, SKIP:].float().mean(0) for x in g] + [v]))
        J = torch.stack(G, 1)  # (layers from FLOOR up, contrasts, width)
        total, half[m % 2] = total + J, half[m % 2] + J
        print(f'  passage {m + 1}: {time.time() - t0:.0f}s', flush=True)
    if len(P) > 1:
        cos = torch.nn.functional.cosine_similarity(*half, dim=-1).mean(1)
        print('odd passages against even, cosine by layer:', ' '.join(f'{FLOOR + i}:{c:.2f}' for i, c in enumerate(cos) if i % 3 == 0))
    np.savez(out, J=(total / len(P)).numpy(), rows=np.array(rows), floor=FLOOR, seconds=time.time() - t0)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])

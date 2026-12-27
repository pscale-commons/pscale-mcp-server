"""thread:236.13 - what the looks say (python looks.py report). Every sum was named in looks.json before anything was read."""
import json
import numpy as np
from corpus import ROOT
from looks import CUTS, DUE, OUT, at_q, choose, texts

RNG = np.random.default_rng(23613)
CELLS = list(DUE)


def boot(f, n, turns=10000):
    """f of a set of quatrains, with its 95% interval over quatrains."""
    draws = np.array([f(RNG.integers(0, n, n)) for _ in range(turns)])
    return f(np.arange(n)), *np.percentile(draws, [2.5, 97.5])


def readings():
    """top and band: (quatrains, cells, cuts, due|other) in logits; p: the chance given to any rhyming word."""
    z, T = np.load(f'{OUT}-cut.npz'), texts()
    at = {(t['set'], t['q'], t['order']): j for j, t in enumerate(T)}
    rows = [(s, q) for s in ('brief', 'tenny') for q in range(20)]
    get = lambda f: np.array([[f(at[s, q, o], k) for o, k in CELLS] for s, q in rows])
    return rows, get(lambda j, k: z[f'{j}_{k}'][-1]), get(lambda j, k: z[f'{j}_{k}'][18:33].mean(0)), get(lambda j, k: z[f'p{j}_{k}'])


def holes(first, second):
    """Two strips on a line of four, joining place 3 to `first` and place 4 to `second`: count the edges by walking them."""
    chords, ends = [(first, 3), (second, 4)], []
    for c, (a, b) in enumerate(chords):
        ends += [(a, c, 0), (b, c, 1)]
    # ends that share a place are laid so that they don't cross: what closes there comes before what opens there, the
    # last opened closing first and the last to close opening first
    ends.sort(key=lambda e: (e[0], 1 - e[2], -chords[e[1]][1 - e[2]]))
    order = [(c, s) for _, c, s in ends]
    n, seen, edges = len(order), set(), 0
    for g in range(n):                                        # walk each edge from the gap after end g
        if g in seen:
            continue
        edges, x = edges + 1, g
        while x not in seen:
            seen.add(x)
            c, s = order[(x + 1) % n]
            x = order.index((c, 1 - s))                       # up one side of the strip and down the other
    return (1 + len(chords) - edges) // 2


def main():
    rows, top, band, p = readings()
    n, none, hid = len(rows), CUTS.index('none'), CUTS.index('hidden')
    print(f'{n} quatrains, both ways round, lines 3 and 4')
    print('\nHOW MUCH OF THE RHYME IS LEFT          top layer, logits        share left [95%]        layers 18-32      chance of a rhyming word')
    left = lambda X, c: lambda i: (X[i][:, :, c, 0].mean() - X[i][:, :, hid, 0].mean()) / (X[i][:, :, none, 0].mean() - X[i][:, :, hid, 0].mean())
    for c, name in enumerate(CUTS):
        m, a, b = boot(left(top, c), n); w = left(band, c)(np.arange(n))
        print(f'  {name:36} {top[:, :, c, 0].mean():+6.2f}            {m:6.0%} [{a:5.0%}, {b:5.0%}]        {w:6.0%}            {p[:, :, c, 0].mean():6.1%}')
    print('\n  the same by set and cell (share left, top layer)')
    show = [CUTS.index(c) for c in ('Q, scheme heads', 'Q, every head', 'line', 'line, word and line-end', 'only the line may look')]
    print('  ' + ' ' * 24 + ' | '.join(f'{CUTS[c]:>24}' for c in show))
    for s, part in (('brief', slice(0, 20)), ('In Memoriam', slice(20, 40))):
        print(f'  {s:22}  ' + ' | '.join(f'{left(top[part], c)(np.arange(20)):24.0%}' for c in show))
    for x, (o, k) in enumerate(CELLS):
        print(f'  {o} line {k:<14}  ' + ' | '.join(f'{left(top[:, x:x + 1], c)(np.arange(n)):24.0%}' for c in show))
    step = [('looked at from the word before', none, 'Q, every head'), ('looked at from earlier in the same line', 'Q, every head', 'line'),
            ('fetched from the line-end mark beside it', 'line', 'line, word and line-end'), ('carried by the lines between', 'line, word and line-end', hid)]
    ix = lambda c: c if isinstance(c, int) else CUTS.index(c)
    print('\nWHERE THE RHYME COMES FROM (the shares add to one)')
    for name, a, b in step:
        m, lo, hi = boot(lambda i, a=ix(a), b=ix(b): left(top, a)(i) - left(top, b)(i), n)
        print(f'  {name:42} {m:5.0%} [{lo:4.0%}, {hi:4.0%}]')

    S = at_q()
    chosen = {s: choose(o)[0] for s, o in (('brief', 'tenny'), ('tenny', 'brief'))}
    print('\nWHAT THE CHOSEN HEADS LOOK AT FROM Q (share of their attention; heads chosen on the other set)')
    count = {}
    for s in chosen:
        for (o, k) in CELLS:
            A = np.stack([S[s, q, o, k][chosen[s]].mean(0) for q in range(20)])
            print(f'  {s:6} {o} line {k}: line 1 {A[:, 0].mean():.2f}  line 2 {A[:, 1].mean():.2f}' + (f'  line 3 {A[:, 2].mean():.2f}' if k == 4 else '')
                  + f'  | the line-end marks {A[:, 3:3 + k - 1].sum(1).mean():.2f}  | other words of those lines {A[:, 6:8].mean():.3f}  | due is line {DUE[o, k]}')
        for o in ('ABAB', 'ABBA'):
            to = lambda q, k: int(np.argmax(S[s, q, o, k][chosen[s]].mean(0)[:k - 1])) + 1
            count.setdefault(o, []).extend((to(q, 3), to(q, 4)) for q in range(20))
    print('\nTHE HOLES IN THE LOOKING, (1 + strips - edges) / 2')
    print('  the count itself: 3 to 1 and 4 to 2 gives', holes(1, 2), '| 3 to 2 and 4 to 1 gives', holes(2, 1), '| both to line 1', holes(1, 1), '| both to line 2', holes(2, 2))
    for o, L in count.items():
        g = [holes(*x) for x in L]
        print(f'  {o}: one hole in {sum(x == 1 for x in g)} of {len(g)}, none in {sum(x == 0 for x in g)} | joins made:',
              {f'3-{a} 4-{b}': L.count((a, b)) for a, b in sorted(set(L), key=lambda x: -L.count(x))})
    every = {o: [holes(int(np.argmax(S[s, q, o, 3].mean((0, 1))[:2])) + 1, int(np.argmax(S[s, q, o, 4].mean((0, 1))[:3])) + 1) for s in chosen for q in range(20)] for o in ('ABAB', 'ABBA')}
    print('  with all 576 heads taken together:', {o: f'one hole in {sum(v)} of {len(v)}' for o, v in every.items()})


if __name__ == '__main__':
    main()

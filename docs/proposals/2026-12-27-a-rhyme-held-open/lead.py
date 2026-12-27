"""thread:236.1321 - what tells the looks which word to go back to?

    python lead.py read <model folder>
    python lead.py report

keel (pool:weft 1364, thread:236.1321): 'What tells the looks which word to go back to may be the only thing held at all.
Hide the two stanzas before; if they still know, shuffle where the line-ends stand.' Five heads fetch the rhyme (looks.py), and
two stanzas in the same order stand before each quatrain. Each quatrain is read five ways, and the look of those heads is
taken at Q, the last token before the rhyme word of line 3 or 4.

  shown          as it was
  swapped        the same two stanzas with their last two lines the other way about, so that they show the other order
  not from Q     Q may not look at them; everything said before it still may
  not the line   nor may anything in the line being said
  never seen     nor may anything in the quatrain

The first token of all stays in sight in every cut, because a model parks its idle looking there.

FIXED before any of it was read:
  knows which    of the look those heads give to the rhyme words of lines 1 and 2, the share that goes to the due one, less the
                 share that same line gets when it isn't due (the other way round of the same quatrain). 1 is knowing, 0 is not,
                 and below 0 is going to the wrong one.
  line 3         nothing in the quatrain has shown its order yet but the sense of the line itself, so this is the line that tells.
  line 4         line 3 has rhymed by now, so the quatrain has shown its own order.
  what it says   known when hidden from Q, and not when never seen: the order is carried, and is held after all.
                 not known when hidden from Q: it is looked up again each time, as the rhyme was.
                 known when never seen: the quatrain tells it, and then the places of the line-ends are the next thing to shuffle.
                 swapped goes to the wrong word: it is the stanzas before that tell it.
  left           the rhyme's own reading, as in looks.py: (this way - word hidden) / (shown - word hidden), top layer.
Heads are chosen on one set of twenty quatrains and read on the other; intervals are over the forty.
"""
import hashlib, sys, time
import numpy as np, torch
from looks import DUE, OUT, Reader, choose, place, texts

WAYS = ['shown', 'swapped', 'not from Q', 'not the line', 'never seen']


def read(path):
    R, T, out, t0 = Reader(path), texts(), {}, time.time()
    heads = {s: choose(o)[0] for s, o in (('brief', 'tenny'), ('tenny', 'brief'))}
    at = {(t['set'], t['q'], t['order']): t for t in T}
    for s, q in sorted({(t['set'], t['q']) for t in T}):
        for shown, other in (('ABAB', 'ABBA'), ('ABBA', 'ABAB')):
            lead = at[s, q, shown]['lead']
            for o in (shown, other):                                       # the same lead before its own order, then before the other
                t = dict(lead=lead, lines=at[s, q, o]['lines'])
                ids, n, L = place(R.lens.tok, R.lens.nl, t)
                past = R.start(ids[:n]) if o == shown else past
                for k in (3, 4):
                    Q, start = L[k - 1]['Q'], L[k - 1]['start']
                    before = list(range(1, n))
                    bars = [None] if o == other else [None, ([Q], before, None), (list(range(start, Q + 1)), before, None), (list(range(n, Q + 1)), before, None)]
                    last, _ = R.run(past, ids[:Q + 1], n, bars)
                    look = torch.stack([torch.stack([R.seen[x][:, h, -1][:, L[i]['W']].sum(-1) for i in range(2)], -1)
                                        for x, h in zip(*np.nonzero(heads[s]))]).float().mean(0).numpy()              # (ways, line 1 | line 2)
                    f = 'A' if DUE[o, k] == 1 else 'B'
                    lit = (last[:, -1].float() @ R.C[s, q, f].float()).numpy()
                    for w, a, b in zip(['swapped'] if o == other else [WAYS[0], *WAYS[2:]], look, lit):
                        out[f'{s}|{q}|{o}|{k}|{w}'] = np.array([*a, b])
        if q == 19:
            print(f'  {s} read, {time.time() - t0:.0f}s', flush=True)
    np.savez(f'{OUT}-lead.npz', fixed=hashlib.sha256(__doc__.encode()).hexdigest(), **out)
    print(f'{len(out)} readings in {time.time() - t0:.0f}s; definitions sha256 {hashlib.sha256(__doc__.encode()).hexdigest()[:16]}')


def report():
    from looks import CUTS
    from looks_report import boot
    z, c, T = np.load(f'{OUT}-lead.npz'), np.load(f'{OUT}-cut.npz'), texts()
    j = {(t['set'], t['q'], t['order']): i for i, t in enumerate(T)}
    rows = [(s, q) for s in ('brief', 'tenny') for q in range(20)]
    get = lambda s, q, o, k, w: z[f'{s}|{q}|{o}|{k}|{w}']
    first = lambda v: v[0] / (v[0] + v[1])
    print('definitions as fixed:', str(z['fixed'])[:16], '| as they stand:', hashlib.sha256(__doc__.encode()).hexdigest()[:16])
    hid = np.array([[c[f'{j[s, q, o]}_{k}'][-1][CUTS.index('hidden'), 0] for (o, k) in DUE] for s, q in rows])
    lit = {w: np.array([[get(s, q, o, k, w)[2] for (o, k) in DUE] for s, q in rows]) for w in WAYS}
    cells = list(DUE)
    print(f'{"":14}{"KNOWS WHICH, line 3":>28}{"line 4":>28}{"goes to the due word, 3 | 4":>32}{"rhyme left, line 3":>28}{"line 4":>24}')
    for w in WAYS:
        line = []
        for k, sign in ((3, 1), (4, -1)):
            d = np.array([sign * (first(get(s, q, 'ABAB', k, w)) - first(get(s, q, 'ABBA', k, w))) for s, q in rows])
            line.append('{:+.2f} [{:+.2f}, {:+.2f}]'.format(*boot(lambda i: d[i].mean(), len(rows))))
        hits = []
        for k in (3, 4):
            hits.append(np.mean([np.argmax(get(s, q, o, k, w)[:2]) + 1 == DUE[o, k] for s, q in rows for o in ('ABAB', 'ABBA')]))
        for k in (3, 4):
            x = [i for i, (o, kk) in enumerate(cells) if kk == k]
            f = lambda i: (lit[w][i][:, x].mean() - hid[i][:, x].mean()) / (lit['shown'][i][:, x].mean() - hid[i][:, x].mean())
            line.append('{:.0%} [{:.0%}, {:.0%}]'.format(*boot(f, len(rows))))
        print(f'{w:14}{line[0]:>28}{line[1]:>28}{hits[0]:>25.0%} | {hits[1]:.0%}{line[2]:>28}{line[3]:>24}')
    print('\nshare of the look at lines 1 and 2 that goes to line 1, by the order of the quatrain')
    for w in WAYS:
        print(f'{w:14}' + '   '.join(f'{o} line {k}: {np.mean([first(get(s, q, o, k, w)) for s, q in rows]):.2f} (due is line {DUE[o, k]})' for o, k in cells))
    print('\nknows which, by set (brief quatrains | In Memoriam)')
    for w in WAYS:
        print(f'{w:14}' + '   '.join(f'line {k}: ' + ' | '.join(f'{np.mean([sg * (first(get(s, q, "ABAB", k, w)) - first(get(s, q, "ABBA", k, w))) for q in range(20)]):+.2f}' for s in ('brief', 'tenny')) for k, sg in ((3, 1), (4, -1))))


if __name__ == '__main__':
    read(sys.argv[2]) if sys.argv[1] == 'read' else report()

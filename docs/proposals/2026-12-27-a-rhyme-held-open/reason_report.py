"""Rhyme and reason - what the reader does (python reason.py report). The lifts, what is left of them and their sums were
named in reason.json beforehand; the last part, among words that rhyme, was added to check the four corners, which leave
out the one word that does both best: the poet's own."""
import json
import warnings
import numpy as np
from corpus import ROOT
from reason import OUT, ROWS, kin, lexicon

warnings.filterwarnings('ignore', 'Mean of empty slice')
RNG = np.random.default_rng(271226)
ROW = {r: i for i, r in enumerate(ROWS)}


def boot(f, n=40, turns=4000):
    d = np.array([f(RNG.integers(0, n, n)) for _ in range(turns)])
    return f(np.arange(n)), *np.percentile(d, [2.5, 97.5])


class Lab:
    """Every place's labels, its own and strangers', on the common words."""

    def __init__(self):
        self.L, self.C = lexicon(), json.load(open(f'{OUT}.json'))['cells']
        self.scores = np.load(f'{OUT}-scores.npz')['scores']
        man, L = json.load(open(f'{ROOT}/data/manifest.json')), self.L
        self.at = {w: i for i, w in enumerate(L['words'])}
        self.fam = {(c['set'], c['q'], c['f']): c['family'] for c in man['contrasts']}
        self.ends = sorted({r['own']['end'] for r in self.C} & L['has'])
        near = L['G'] @ np.stack([L['near'](e) for e in self.ends]).T
        self.near = {e: near[:, i] for i, e in enumerate(self.ends)}
        self.verse = near.mean(1)                                     # how near a word stands to verse line-ends in general
        z = lambda x: (x - x.mean()) / x.std()
        self.held = np.stack([np.ones(len(L['zipf'])), z(L['zipf']), z(L['zipf']) ** 2, z(L['syll']), z(self.verse)], 1)
        self.z = z

    def rhyme(self, key):
        x = np.zeros(len(self.L['words'])); x[[self.at[w] for w in self.fam[key] if w in self.at]] = 1; return x

    def labels(self, cell, who=None):
        """RHYME, SENSE (in standard deviations), KIND for a cell, or for the stranger it is handed."""
        r = who or cell
        return np.stack([self.rhyme((r['set'], r['q'], r['due'])), self.z(self.near[r['own']['end']]) if r['own']['end'] in self.near
                         else np.full(len(self.L['words']), np.nan), (self.L['kind'] == r['own']['kind']).astype(float)], 1)

    def use(self, cell):
        """Leave out the poem's own last words, the swapped lines' and their near relations: no word may answer for itself."""
        shut = {r['own']['end'] for r in self.C if (r['set'], r['q']) == (cell['set'], cell['q'])} | {o['end'] for o in cell['other']}
        return np.array([not any(kin(w, s) for s in shut) for w in self.L['words']])


def fit(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def main():
    lab = Lab(); C = [c for c in lab.C if c['own']['end'] in lab.near]
    ix = [i for i, c in enumerate(lab.C) if c['own']['end'] in lab.near]
    print(f'{len(C)} of {len(lab.C)} places have all three labels; {len(lab.L["words"])} words')
    poem = np.array([(0 if c['set'] == 'brief' else 20) + c['q'] for c in C])
    own, strange, both, bstr = [], [], [], []
    for i, c in zip(ix, C):
        u = lab.use(c); H = lab.held[u]; Y = lab.scores[i][:, u].T                      # (words, rows)
        A = lab.labels(c)[u]
        own.append(fit(np.c_[H, A], Y)[5:8])
        cen = A - A.mean(0); inter = np.stack([cen[:, 0] * cen[:, 1], cen[:, 0] * cen[:, 2], cen[:, 1] * cen[:, 2]], 1)
        both.append(fit(np.c_[H, A, inter], Y[:, :1])[8:11, 0])
        others = [C[j] for j in RNG.choice([j for j in range(len(C)) if poem[j] != (0 if c['set'] == 'brief' else 20) + c['q']], 8, replace=False)]
        s, b = [], []
        for o in others:
            B = lab.labels(c, o)[u]
            if B[:, 0].sum() < 1:
                continue
            s.append(fit(np.c_[H, B], Y)[5:8])
            cb = B - B.mean(0); b.append(fit(np.c_[H, B, cb[:, 0] * cb[:, 1], cb[:, 0] * cb[:, 2], cb[:, 1] * cb[:, 2]], Y[:, :1])[8:11, 0])
        strange.append(np.mean(s, 0)); bstr.append(np.mean(b, 0))
    lift = np.array(own) - np.array(strange)                                             # (places, labels, rows)
    P = np.stack([lift[poem == p].mean(0) for p in range(40)])                            # (poems, labels, rows)
    say = lambda v, pct=False: (('{:+5.0%} [{:+5.0%}, {:+5.0%}]' if pct else '{:+.2f} [{:+.2f}, {:+.2f}]').format(*v))
    labels = ('RHYME', 'SENSE', 'KIND')
    print('\nLIFT in the next-word score as the poet wrote it, strangers\' labels taken away')
    for l, name in enumerate(labels):
        print(f'  {name:6} {say(boot(lambda i, l=l: P[i, l, 0].mean()))}   (before strangers are taken away {np.mean([o[l, 0] for o in own]):+.2f}, strangers {np.mean([s[l, 0] for s in strange]):+.2f})')
    swap = P[:, :, [ROW['swap 1'], ROW['swap 2']]].mean(2); swapcut = P[:, :, [ROW['swap 1, look cut'], ROW['swap 2, look cut']]].mean(2)
    print('\nHOW MUCH IS LEFT                              RHYME                    SENSE                    KIND')
    for name, X in (('the rhyme\'s look cut', P[:, :, ROW['look cut']]), ('the sentence swapped', swap), ('both', swapcut),
                    ('earlier lines hidden, all but the due word', P[:, :, ROW['earlier lines hidden']])):
        print(f'  {name:43}', '   '.join(say(boot(lambda i, l=l, X=X: X[i, l].mean() / P[i, l, 0].mean()), True) for l in range(3)))
    # the sentence that was put in: does its own sense come with it?
    came = []
    for i, c in zip(ix, C):
        for n, o in enumerate(c['other']):
            if o['end'] in lab.near:
                u = lab.use(c); shutout = np.array([not kin(w, o['end']) for w in np.array(lab.L['words'])[u]])
                A = np.stack([lab.rhyme((c['set'], c['q'], c['due'])), lab.z(lab.near[o['end']]), (lab.L['kind'] == o['kind']).astype(float)], 1)[u][shutout]
                Y = lab.scores[i][ROW[f'swap {n + 1}'], u][shutout]
                came.append((poem[C.index(c)], *fit(np.c_[lab.held[u][shutout], A], Y)[5:8]))
    came = np.array(came); st = np.mean([s[:, 0] for s in strange], 0)
    Q = np.stack([came[came[:, 0] == p, 1:].mean(0) if (came[:, 0] == p).any() else np.full(3, np.nan) for p in range(40)]) - st
    print('  the swapped-in sentence brings its own: sense', say(boot(lambda i: np.nanmean(Q[i, 1]) / P[i, 1, 0].mean()), True), ' kind', say(boot(lambda i: np.nanmean(Q[i, 2]) / P[i, 2, 0].mean()), True))
    print('\nDO TWO LIFTS TOGETHER MAKE THEIR SUM? what is over or under it, in score, strangers\' taken away')
    B = np.array(both) - np.array(bstr); BP = np.stack([B[poem == p].mean(0) for p in range(40)])
    for l, name in enumerate(('rhyme and sense (one sd nearer)', 'rhyme and kind', 'sense (one sd nearer) and kind')):
        print(f'  {name:34} {say(boot(lambda i, l=l: BP[i, l].mean()))}')
    # the same with nothing fitted: four corners, sense cut at the nearest twentieth
    four = []
    for i, c in zip(ix, C):
        u = lab.use(c); H = lab.held[u]; y = lab.scores[i][0][u]; y = y - H @ fit(H, y)
        R, S = lab.rhyme((c['set'], c['q'], c['due']))[u] == 1, lab.near[c['own']['end']][u]; S = S >= np.quantile(S, .95)
        four.append([y[~R & ~S].mean(), y[R & ~S].mean() if (R & ~S).any() else np.nan, y[~R & S].mean(), y[R & S].mean() if (R & S).any() else np.nan, (R & S).sum()])
    F = np.array(four); FP = np.stack([np.nanmean(F[poem == p, :4], 0) for p in range(40)]); FP = FP - FP[:, :1]
    print('\nFOUR CORNERS (score above a word that neither rhymes nor fits):', '  '.join(f'{n} {np.nanmean(FP[:, i]):+.2f}' for i, n in ((1, 'rhymes only'), (2, 'fits only'), (3, 'both'))),
          f'| the sum of the two would be {np.nanmean(FP[:, 1]) + np.nanmean(FP[:, 2]):+.2f}; words that do both: {int(F[:, 4].sum())} over {int((F[:, 4] > 0).sum())} places')
    ok = ~np.isnan(FP[:, 3]); print('  over the sum:', say(boot(lambda i: np.nanmean(FP[ok][i % ok.sum(), 3] - FP[ok][i % ok.sum(), 1] - FP[ok][i % ok.sum(), 2]))))

    among(lab, ix, C, poem)


def among(lab, ix, C, poem):
    """Only among the words that rhyme: do sense and kind count there as they do elsewhere, and where does the poet's own come?"""
    rng, part, own = np.random.default_rng(4), [], []
    for n, (i, c) in enumerate(zip(ix, C)):
        fam = np.flatnonzero(lab.use(c) & (lab.rhyme((c['set'], c['q'], c['due'])) == 1))
        if len(fam) < 8:
            continue
        H = lab.held[fam][:, :2]
        def adds(row, x):
            v = [lab.near[x['own']['end']][fam], (lab.L['kind'][fam] == x['own']['kind']).astype(float)]
            return [fit(np.c_[H, (z - z.mean()) / (z.std() if d == 0 else 1)], lab.scores[i][row, fam])[2] if z.std() > 0 else np.nan for d, z in enumerate(v)]
        others = [C[j] for j in rng.choice(len(C), 12) if poem[j] != poem[n]]
        part.append((poem[n], *(np.array(adds(0, c)) - np.nanmean([adds(0, x) for x in others], 0))))
        if c['own']['end'] in lab.at:
            f, beats = np.append(fam, lab.at[c['own']['end']]), []
            for row in ('as written', 'look cut', 'swap 1'):
                y, h = lab.scores[i][ROW[row], f], lab.held[f][:, :2]; y = y - h @ fit(h, y); beats.append((y[:-1] < y[-1]).mean())
            own.append((poem[n], *beats))
    def by(rows, col):
        a = np.array(rows, float); p = np.array([np.nanmean(a[a[:, 0] == q, col]) if (a[:, 0] == q).any() else np.nan for q in range(40)]); p = p[~np.isnan(p)]
        return boot(lambda i: p[i % len(p)].mean())
    print(f'\nONLY AMONG WORDS THAT RHYME ({len(part)} places)')
    print('  one sd nearer in sense adds {:+.2f} [{:+.2f}, {:+.2f}]; being the right kind adds {:+.2f} [{:+.2f}, {:+.2f}]'.format(*by(part, 1), *by(part, 2)))
    print('  the poet\'s own word beats this share of its rhymes (half is chance): ' + '; '.join(f'{n} {{:.0%}} [{{:.0%}}, {{:.0%}}]'.format(*by(own, k)) for k, n in ((1, 'as written'), (2, "the rhyme's look cut"), (3, 'the sentence swapped'))))


if __name__ == '__main__':
    main()

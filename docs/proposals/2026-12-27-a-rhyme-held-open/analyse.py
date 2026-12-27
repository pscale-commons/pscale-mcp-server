"""thread:236 pilot - from readings to the answer.

    python analyse.py <model folder> <stem> <arm> [<arm> ...]

Three quantities decide the question, each net of the same last line read in unrhymed company:
  due        the family due at the next word, read at the token before the last word of lines 3 and 4
  still owed the other family at that moment in line 3: open, neither just read nor due next
  held       the owed family at the line-ends (A after line 2; B after line 3 of ABAB; A after line 3 of ABBA)
Then keel's number, the signed area of (0,0) P1..P4 in (A, B), ABAB less its own ABBA, and the checks on it.
"""
import json, sys
import numpy as np
from transformers import AutoTokenizer
from corpus import ROOT

RNG = np.random.default_rng(236)
DUE = {('ABAB', 3): 'A', ('ABAB', 4): 'B', ('ABBA', 3): 'B', ('ABBA', 4): 'A'}
SPOTS = ['first', 'middle', '-3', '-2', 'before last', 'last word', 'END']


def boot(x, n=10000):
    """Mean over quatrains, 95% interval, two-sided share of resamples on the far side of nought."""
    x = np.asarray(x, float)
    m = x[RNG.integers(0, len(x), (n, len(x)))].mean(1)
    return x.mean(), *np.percentile(m, [2.5, 97.5]), min(1.0, 2 * min((m <= 0).mean(), (m >= 0).mean()))


def area(P):
    """Signed area gone round by (0,0) P1..P4 (0,0); P is (..., points, 2)."""
    P = np.concatenate([np.zeros_like(P[..., :1, :]), P, np.zeros_like(P[..., :1, :])], -2)
    x, y = P[..., 0], P[..., 1]
    return 0.5 * (x[..., :-1] * y[..., 1:] - x[..., 1:] * y[..., :-1]).sum(-1)


class Arm:
    """net[q, order, k]: every token of line k read after lines 1..k-1, less its mean over the unrhymed companies,
    as (layers, tokens, contrasts). Line 1 has no company to be taken from, so its net is nought by construction."""

    def __init__(self, man, name, stem, tok):
        z, meta = np.load(f'{stem}-{name}.npz'), json.load(open(f'{stem}-{name}.json'))
        self.seqs, sets = [s for s in man['seqs'] if s['arm'] == name], man['sets']
        home = name if name in sets else 'brief'
        self.contrasts, self.n = man['contrasts'], len(sets[home])
        self.own = {(c['q'], c['f']): i for i, c in enumerate(man['contrasts']) if c['set'] == home}
        self.form, ctl, raw, self.logp, self.last = sets[home][0]['form'], {}, {}, {}, {}
        for j, s in enumerate(self.seqs):
            r = z[f'r{j}']
            if s['k']:
                ctl.setdefault((s['q'], s['order'], s['k']), []).append(r); continue
            st = np.array(meta['starts'][j]) - meta['starts'][j][0]
            self.logp[s['q'], s['order']] = z[f'p{j}'][-(st[4] - st[2]):].mean()  # a token of lines 3 and 4
            for k in range(1, 5):
                raw[s['q'], s['order'], k] = r[:, st[k - 1]:st[k]]
                line = s['lines'][k - 1]
                self.last[s['q'], s['order'], k] = len(
                    tok.encode(line[:len(line) - len(line.split()[-1])].rstrip(), add_special_tokens=False))
        self.net = {(q, o, k): r - np.mean(ctl.get((q, o, k)) or ctl[q, 'ABAB', k], 0) if k > 1 else np.zeros_like(r)
                    for (q, o, k), r in raw.items()}
        depth = next(iter(raw.values())).shape[0] - 1
        self.band = slice(round(.5 * depth), int(.9 * depth) + 1)

    def ends(self, q, o, a, b):
        """(layers, four line-ends, 2)"""
        return np.stack([self.net[q, o, k][:, -1][:, [a, b]] for k in range(1, 5)], 1)

    def paths(self, o):
        return np.stack([self.ends(q, o, self.own[q, 'A'], self.own[q, 'B']) for q in range(self.n)])

    def spots(self, q, o, k):
        """Band-averaged (net A, net B) at seven places along line k."""
        n = self.net[q, o, k][self.band].mean(0)[:, [self.own[q, 'A'], self.own[q, 'B']]]
        f = self.last[q, o, k]
        return np.array([n[0], n[f // 2], n[max(f - 3, 0)], n[f - 2], n[f - 1], n[-2], n[-1]])

    def strangers(self, turns):
        """Families of other quatrains, sharing no word with this one's: what every sum gives when nothing is there."""
        words = lambda q: set(self.contrasts[self.own[q, 'A']]['family'] + self.contrasts[self.own[q, 'B']]['family'])
        for _ in range(turns):
            for q in range(self.n):
                p = q
                while p == q or words(p) & words(q):
                    p = int(RNG.integers(self.n))
                yield q, self.own[p, 'A'], self.own[p, 'B']


def report(arm, name):
    say = lambda label, x: print(f'  {label:34} {{:+.3f}} [{{:+.3f}}, {{:+.3f}}] p {{:.4f}}'.format(*boot(x)))
    print(f'\n===== {name}: {arm.n} quatrains, layers {arm.band.start} to {arm.band.stop - 1}')
    S = {(o, k): np.stack([arm.spots(q, o, k) for q in range(arm.n)]) for o in ('ABAB', 'ABBA') for k in (2, 3, 4)}
    B = {o: arm.paths(o)[:, arm.band].mean(1) for o in ('ABAB', 'ABBA')}
    at = 'AB'.index
    held = (B['ABAB'][:, 1, 0] + B['ABAB'][:, 2, 1] + B['ABBA'][:, 2, 0]) / 3
    say('due', np.mean([S[c][:, 4, at(f)] for c, f in DUE.items()], 0))
    say('still owed, not due', np.mean([S[o, 3][:, 4, 1 - at(DUE[o, 3])] for o in B], 0))
    say('held at the line-ends', held)
    say('just paid, at the end of line 3', (B['ABAB'][:, 2, 0] + B['ABBA'][:, 2, 1]) / 2)

    num = area(B['ABAB']) - area(B['ABBA'])
    lin = (B['ABAB'][:, 2, 1] - B['ABAB'][:, 2, 0]) - (B['ABBA'][:, 2, 1] - B['ABBA'][:, 2, 0])
    for o in B:
        print(f'  {o} path (A, B):', ' '.join(f'({a:+.2f}, {b:+.2f})' for a, b in B[o].mean(0)))
    say('THE NUMBER, mean of the areas', num)
    idx = RNG.integers(0, arm.n, (10000, arm.n))
    lo, hi = np.percentile(area(B['ABAB'][idx].mean(1)) - area(B['ABBA'][idx].mean(1)), [2.5, 97.5])
    print(f"  {'the area of the average path':34} {area(B['ABAB'].mean(0)) - area(B['ABBA'].mean(0)):+.3f} [{lo:+.3f}, {hi:+.3f}]")
    sham = np.array([area(arm.ends(q, 'ABAB', a, b)[arm.band].mean(0)) - area(arm.ends(q, 'ABBA', a, b)[arm.band].mean(0))
                     for q, a, b in arm.strangers(200)]).reshape(-1, arm.n).mean(1)
    print(f'  strangers\' families: mean of the areas {sham.mean():+.3f}, sd {sham.std():.3f}; '
          f'{(np.abs(sham) >= abs(num.mean())).mean():.0%} land as far out as the number')
    say('line 3, (B-A) ABAB less ABBA', lin)
    need = lambda x: 2.8 * x.std(ddof=1) / 200 ** .5  # what 200 quatrains would catch four times in five
    print(f'  200 quatrains would catch a held rhyme of {(2 * need(num)) ** .5:.2f} by the area, {need(held):.2f} by the plain mean')

    print('  along the line, (net A, net B):')
    for (o, k), R in S.items():
        print(f'   {o} line {k}', ' | '.join(f'{s} {a:+.2f} {b:+.2f}' for s, (a, b) in zip(SPOTS, R.mean(0))),
              f'(se about {R.std(0, ddof=1).mean() / arm.n ** .5:.2f})')
    P = {o: arm.paths(o) for o in B}
    done, owed = (P['ABAB'][:, :, 2, 0] + P['ABBA'][:, :, 2, 1]) / 2, (P['ABAB'][:, :, 2, 1] + P['ABBA'][:, :, 2, 0]) / 2
    for label, x in (('just completed', done), ('still owed', owed)):
        cells = [(l, *boot(x[:, l], 2000)) for l in range(8, x.shape[1], 2)]
        print(f'  end of line 3 by layer, {label:14}', ' '.join(f"{l}:{m:+.2f}{'*' if a > 0 or b < 0 else ''}" for l, m, a, b, _ in cells))
    loops = []
    for l in range(1, P['ABAB'].shape[1]):
        lo, hi = np.percentile(area(P['ABAB'][idx, l].mean(1)) - area(P['ABBA'][idx, l].mean(1)), [2.5, 97.5])
        if lo > 0 or hi < 0:
            loops.append(l)
    print(f"  layers whose average path goes round a loop (95% clear of nought): {loops or 'none'} of {P['ABAB'].shape[1] - 1}")
    X = [np.stack([arm.ends(q, o, a, b) for q, a, b in arm.strangers(20)]).mean((0, 3)) for o in B]
    low = slice(arm.band.start * 13 // 18, arm.band.start * 13 // 18 + 3)
    for label, part in (('the band', arm.band), (f'layers {low.start} to {low.stop - 1}', low)):
        print(f"  strangers' families at the line-ends, {label}:",
              ', '.join(f'line {k + 1} {np.mean([x[part, k].mean() for x in X]):+.2f}' for k in (1, 2, 3)))
    other = 'ABBA' if arm.form == 'ABAB' else 'ABAB'
    lp = {o: [arm.logp[q, o] for q in range(arm.n)] for o in B}
    print(f'  log-probability a token of lines 3 and 4: as the poet wrote them {np.mean(lp[arm.form]):.2f} '
          f'(best known {max(lp[arm.form]):.2f}), swapped {np.mean(lp[other]):.2f}')


if __name__ == '__main__':
    path, stem, *names = sys.argv[1:]
    man, tok = json.load(open(f'{ROOT}/data/manifest.json')), AutoTokenizer.from_pretrained(path)
    for name in names:
        report(Arm(man, name, stem, tok), name)

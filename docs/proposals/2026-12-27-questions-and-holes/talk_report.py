"""Real talk in twos, threes and fours - the three answers (python talk.py report <labels a> <labels b>)."""
import collections, json, os
import numpy as np
from talk import DATA, holes, stretches, talks

RNG = np.random.default_rng(28)
NAMES = dict(A='the asker has it', Y='only you have it', F='a fact somebody has', W='nobody has it')


def boot(groups, f, turns=4000):
    """f over a list of per-meeting rows, resampling meetings."""
    keys = list(groups); n = len(keys)
    draws = [f([groups[keys[i]] for i in RNG.integers(0, n, n)]) for _ in range(turns)]
    return f([groups[k] for k in keys]), *np.nanpercentile(draws, [2.5, 97.5])


def shuffled(line):
    """The same stretches in another order, no two alike side by side."""
    line = list(line)
    for _ in range(200):
        p = [line[i] for i in RNG.permutation(len(line))]
        for _ in range(400):
            bad = [i for i in range(1, len(p)) if p[i] == p[i - 1]]
            if not bad:
                return p
            i, j = bad[0], int(RNG.integers(len(p))); p[i], p[j] = p[j], p[i]
    return p


def part_one(T):
    print('1. HOLES. Each meeting as a line of stretches; holes as a share of the most its strips could make')
    rows = {}
    for c, v in T.items():
        line = [s[0] for s in stretches(v)]; g, s = holes(line)
        rnd = np.array([holes(shuffled(line))[0] for _ in range(200)])
        rows[c] = dict(n=len({u['who'] for u in v}), len=len(line), s=s, g=g, rnd=rnd.mean(), sd=rnd.std())
    for n in (2, 3, 4, None):
        R = [r for r in rows.values() if n in (None, r['n'])]
        part = lambda R: sum(r['g'] for r in R) / sum(r['s'] / 2 for r in R)
        same = sum(r['rnd'] for r in R) / sum(r['s'] / 2 for r in R)
        m, a, b = boot(dict(enumerate(R)), part)
        k, ka, kb = boot(dict(enumerate(R)), lambda R: sum(r['g'] for r in R) / sum(r['rnd'] for r in R))
        print(f"   {('all' if n is None else 'in ' + {2: 'twos', 3: 'threes', 4: 'fours'}[n]):10} {len(R):2} meetings, {np.mean([r['len'] for r in R]):4.0f} stretches, {np.mean([r['s'] for r in R]):4.0f} strips, "
              f"{np.mean([r['g'] for r in R]):4.1f} holes: {m:.0%} [{a:.0%}, {b:.0%}] of the most; shuffled {same:.0%}; against shuffled {k:.2f} [{ka:.2f}, {kb:.2f}]")
    z = [(r['g'] - r['rnd']) / r['sd'] for r in rows.values()]
    print(f'   fewer holes than its own shuffle in {sum(x < 0 for x in z)} of {len(z)} meetings; mean distance {np.mean(z):+.1f} sd')
    return rows


def part_two(T):
    print('\n2. COMING HOME. Who opens a return: whoever spoke last when it was left, or whoever first brought it up')
    for n in (2, 3, 4, None):
        rows = {}
        for c, v in T.items():
            if n not in (None, len({u['who'] for u in v})):
                continue
            seen, first, L = {}, {}, []
            for thing, a, b in stretches(v):
                who, end = v[a]['who'], [i for i in range(a, b + 1) if v[i]['about'] and thing in v[i]['about']][-1]
                if thing in seen:
                    L.append((who, seen[thing], first[thing]))
                first.setdefault(thing, who); seen[thing] = v[end]['who']
            if len(L) < 4:
                continue
            by = np.array([x[0] for x in L])
            hit = np.mean([x[0] == x[1] for x in L]), np.mean([x[0] == x[2] for x in L])
            ch = np.mean([[np.mean(p == np.array([x[1] for x in L])), np.mean(p == np.array([x[2] for x in L]))] for p in (RNG.permutation(by) for _ in range(300))], 0)
            rows[c] = (len(L), *hit, *ch)
        w = lambda R, i: np.average([r[i] for r in R], weights=[r[0] for r in R])
        out = []
        for i, name in ((1, 'the last to speak of it'), (2, 'the first to raise it')):
            m, a, b = boot(rows, lambda R, i=i: w(R, i) - w(R, i + 2)); R = list(rows.values())
            out.append(f'{name} {w(R, i):.0%} (chance {w(R, i + 2):.0%}; {m:+.0%} [{a:+.0%}, {b:+.0%}])')
        print(f"   {('all' if n is None else 'in ' + {2: 'twos', 3: 'threes', 4: 'fours'}[n]):10} {sum(r[0] for r in rows.values()):4} returns: " + '; '.join(out))


def follow(T, Q, x, y, window=15):
    """What comes after each question the two readers agree on."""
    rows = []
    for q, l, m in zip(Q, x, y):
        if l != m or l == 'N':
            continue
        v = T[q['talk']]; i, u = q['i'], v[q['i']]; size = len({w['who'] for w in v})
        nxt = [w for w in v[i + 1:] if w['t'] <= u['t'] + window]; other = [w for w in nxt if w['who'] != u['who']]
        S = stretches(v); before = [s for s in S if s[1] < i]; now = before[-1][0] if before else None
        after = [s for s in S if s[2] >= i and any(v[k]['about'] and s[0] in v[k]['about'] and v[k]['t'] <= u['t'] + window for k in range(max(i, s[1]), s[2] + 1))]
        goes = again = None
        if after:
            th = after[-1] if after[0][0] == now and len(after) > 1 else after[0]
            goes = 'stays' if th[0] == now else 'back' if any(s[0] == th[0] for s in before) else 'new'
            again = any(s[0] == th[0] and s[1] > th[2] for s in S)
        agreed = lambda W: any(k in w['settles'] for w in W for k in ('Agreement', 'Confirmation'))
        rows.append(dict(talk=q['talk'], kind=l, size=size, early=i < len(v) / 2, takers=len({w['who'] for w in other}) / (size - 1), words=sum(len(w['text'].split()) for w in other),
                         mine=sum(len(w['text'].split()) for w in nxt if w['who'] == u['who']), goes=goes, again=again, settles=agreed(nxt), others=agreed(other)))
    return rows


share = lambda R, f, ok=lambda r: True: np.mean([f(r) for r in R if ok(r)]) if any(ok(r) for r in R) else np.nan
COLS = [('of the others, how many speak', lambda r: r['takers'], lambda r: r['size'] > 2, '{:.0%}'), ('words the others say', lambda r: r['words'], lambda r: True, '{:.1f}'),
        ('words the asker says', lambda r: r['mine'], lambda r: True, '{:.1f}'), ('something is agreed', lambda r: r['settles'], lambda r: True, '{:.0%}'),
        ('talk stays on the thing in hand', lambda r: r['goes'] == 'stays', lambda r: r['goes'], '{:.0%}'),
        ('talk goes back to an earlier thing', lambda r: r['goes'] == 'back', lambda r: r['goes'], '{:.0%}'), ('talk goes on to a new thing', lambda r: r['goes'] == 'new', lambda r: r['goes'], '{:.0%}'),
        ('that thing is come back to later', lambda r: r['again'], lambda r: r['again'] is not None, '{:.0%}')]


def cell(rows, k, name, turns=1500):
    f, ok = next((c[1], c[2]) for c in COLS if c[0] == name)
    G = collections.defaultdict(list); [G[r['talk']].append(r) for r in rows if r['kind'] == k]
    return boot(G, lambda R: share([r for g in R for r in g], f, ok), turns)


def part_three(T, a, b):
    Q = json.load(open(f'{DATA}/labels/questions.json'))
    A, B = json.load(open(a)), json.load(open(b)); n = [str(q['n']) for q in Q]
    x, y = np.array([A[k] for k in n]), np.array([B[k] for k in n]); po = (x == y).mean()
    pe = sum((x == l).mean() * (y == l).mean() for l in 'AYFWN')
    print(f'\n3. QUESTIONS. Two blind readers agree on {po:.0%} of {len(Q)} (kappa {(po - pe) / (1 - pe):.2f}); only those are used')
    print('   reader 1', dict(collections.Counter(x.tolist())), '| reader 2', dict(collections.Counter(y.tolist())))
    swaps = collections.Counter(''.join(sorted(p)) for p in zip(x, y) if p[0] != p[1]); print('   where they differ:', dict(swaps.most_common(5)))
    rows, cols = follow(T, Q, x, y), COLS
    kinds = [k for k in 'AYFW' if sum(r['kind'] == k for r in rows) >= 15]
    print('   ' + ' ' * 36 + ''.join(f'{NAMES[k] + " (" + str(sum(r["kind"] == k for r in rows)) + ")":>30}' for k in kinds))
    for name, f, ok, fmt in cols:
        print(f'   {name:36}' + ''.join(f'{(fmt + " [" + fmt + ", " + fmt + "]").format(*cell(rows, k, name)):>30}' for k in kinds))
    if 'Y' in kinds and 'W' in kinds:
        def less(R0, one, two, f, ok=lambda r: True):
            G = collections.defaultdict(list); [G[r['talk']].append(r) for r in R0]
            part = lambda R, ks: share([r for g in R for r in g if r['kind'] in ks], f, ok)
            return '{:.0%} against {:.0%}, {:+.0%} [{:+.0%}, {:+.0%}]'.format(part(list(G.values()), one), part(list(G.values()), two), *boot(G, lambda R: part(R, one) - part(R, two), 2000))
        moves = lambda w: (lambda r: r['goes'] == w)
        print('   NOBODY HAS IT against ONLY YOU HAVE IT')
        for w in (10, 15, 30):
            R = follow(T, Q, x, y, w); print(f'     within {w}s something is agreed: ' + less(R, 'W', 'Y', lambda r: r['settles']) + '; by somebody other than the asker: ' + less(R, 'W', 'Y', lambda r: r['others']))
        print('     in twos: ' + less([r for r in rows if r['size'] == 2], 'W', 'Y', lambda r: r['settles']) + '; in threes and fours: ' + less([r for r in rows if r['size'] > 2], 'W', 'Y', lambda r: r['settles']))
        seen = lambda r: r['again'] is not None
        print('     come back to later: ' + less(rows, 'W', 'Y', lambda r: r['again'], seen) + '; but only in the first half of a meeting: ' + less([r for r in rows if r['early']], 'W', 'Y', lambda r: r['again'], seen))
        print('   THE ASKER HAS IT against all the rest')
        for n, w in (('stays on the thing in hand', 'stays'), ('goes on to a new thing', 'new')):
            print(f'     the talk {n}: ' + less(rows, 'A', 'YFW', moves(w), lambda r: r['goes']))
    # what opens a return: how often is it one of these questions, and of which kind, beside stretches that open something new
    opens = {(q['talk'], q['i']): l for q, l, m in zip(Q, x, y) if l == m and l != 'N'}
    tally = collections.defaultdict(collections.Counter)
    for c, v in T.items():
        met = set()
        for th, a, _ in stretches(v):
            hit = next((opens[c, j] for j in range(a, max(-1, a - 4), -1) if (c, j) in opens), None)
            tally['back' if th in met else 'new'][hit] += 1; met.add(th)
    for k, name in (('back', 'returns'), ('new', 'first mentions')):
        t = sum(tally[k].values()); print(f'   {name} opened by or just after a question: {1 - tally[k][None] / t:.0%} of {t} (' + ', '.join(f'{NAMES[l]} {tally[k][l] / t:.0%}' for l in kinds) + ')')


def main(a=None, b=None):
    T = talks(); part_one(T); part_two(T)
    if a and b and os.path.exists(a) and os.path.exists(b):
        part_three(T, a, b)

"""The counselling talks - what was read, against what was fixed (python counsel.py report). The definitions stand at the head of counsel.py."""
import collections, hashlib, json, re
import numpy as np
import counsel
from classroom_report import KEEL, STOP
from counsel import BACK, DATA, chosen, replies, talks
from talk import holes

RNG = np.random.default_rng(1364)
NAMES = dict(A='the counsellor has it', Y='only the client has it', F='a fact somebody has', W='nobody has it')
f2, pc = '{:+.2f} [{:+.2f}, {:+.2f}]'.format, '{:+.0%} [{:+.0%}, {:+.0%}]'.format


def apart(x, good, n=5000):
    """Per talk values: good less poor, talks resampled within each; and how many pairs in 100 have the good one higher."""
    x, good = np.asarray(x, float), np.asarray(good); g, p = x[good & ~np.isnan(x)], x[~good & ~np.isnan(x)]
    d = [RNG.choice(g, len(g)).mean() - RNG.choice(p, len(p)).mean() for _ in range(n)]
    return (g.mean() - p.mean(), *np.percentile(d, [2.5, 97.5])), 100 * np.mean([(a > b) + .5 * (a == b) for a in g for b in p]), g.mean(), p.mean()


def tell(name, x, good, fmt=pc, m='{:.0%}'):
    d, auc, g, p = apart(x, good); print(f'   {name:66} good {m.format(g):>6}  poor {m.format(p):>6}   {fmt(*d):>26}   {auc:3.0f} pairs in 100'); return d, auc


def losses(z, T, C):
    """One dict a reply: who, how many tokens, the loss for each of the ten turns before, for all the other said before their last turn, and for its own side."""
    out = []
    for i, rs in C.items():
        for r in rs:
            for kind in ('own', 'stranger'):
                if f'{i}|{r}|{kind}' in z:
                    v = z[f'{i}|{r}|{kind}']; t = T[i]['turns'][r]
                    out.append(dict(talk=i, good=T[i]['good'], r=r, kind=kind, who=t['who'], size=v[0], back=v[1] - v[2:2 + BACK], before=v[1] - v[2 + BACK], side=v[1] - v[3 + BACK],
                                    reflects=next((m['reflects'] for m in t['marks'] if m['reflects'] == 'complex'), next((m['reflects'] for m in t['marks'] if m['reflects']), None))))
    return out


def strips(L):
    """Joins each reply to the turn it can least do without, if that beats 95 in 100 of the strangers'. Adds 'to': how many turns back, or 0."""
    cut = {w: np.quantile([x['size'] for x in L if x['who'] == w and x['kind'] == 'own'], [1 / 3, 2 / 3]) for w in ('therapist', 'client')}
    for x in L:
        x['third'], x['most'] = int(np.searchsorted(cut[x['who']], x['size'])), np.nanmax(x['back'])
    bar = {}
    for w in cut:
        for k in range(3):
            s = [x['most'] for x in L if x['kind'] == 'stranger' and x['who'] == w and x['third'] == k]; bar[w, k] = np.quantile(s, .95) if len(s) >= 8 else np.quantile([x['most'] for x in L if x['kind'] == 'stranger' and x['who'] == w], .95)
    for x in L:
        x['to'] = int(np.nanargmax(x['back'])) + 1 if x['most'] > bar[x['who'], x['third']] else 0
    return bar


def words():
    from nltk.stem.snowball import SnowballStemmer
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    stem = SnowballStemmer('english').stem; memo = {}; st = lambda w: memo.setdefault(w, None) or memo.__setitem__(w, stem(w)) or memo[w]; stop = {st(w) for w in ENGLISH_STOP_WORDS | KEEL} | ENGLISH_STOP_WORDS | KEEL

    def meaning(t):                                                                       # keel's, from files:who-brings-it-back 1.1
        out = []
        for w in re.findall(r"[a-z]+(?:'[a-z]+)?", t.lower().replace('’', "'")):
            w = re.sub(r"'(s|ll|re|ve|d|m|t)$", '', w)
            if len(w) >= 3 and w not in stop and st(w) not in stop:
                out.append(st(w))
        return list(dict.fromkeys(out))
    return meaning, lambda t: {st(w) for w in re.findall(r"\w+(?:'\w+)?", t.lower().replace('’', "'")) if w not in STOP}


def taken(turns, p, meaning, other=None):
    """keel's: of p's meaning-words, how many in a hundred were somebody else's first; near (the last thing said) and far. `other` stands in for the other's lines."""
    used, n, near, far, k = collections.defaultdict(dict), 0, 0, 0, 0
    for j, t in enumerate(turns):
        text = t['text']
        if t['who'] != p and other:
            text = other[k % len(other)]; k += 1
        cs = meaning(text)
        if t['who'] == p:
            n += len(cs)
            for s in cs:
                if used[s] and p not in used[s]:
                    if max(used[s].values()) >= j - 1: near += 1
                    else: far += 1
        for s in cs: used[s][t['who']] = j
    return (100 * near / n, 100 * far / n) if n else (0, 0)


def counts(T, ids):
    """Per talk: keel's count above chance, and the better one: how much of the client's words come back in the counsellor's replies."""
    meaning, plain = words(); out = {}
    for i in ids:
        turns = T[i]['turns']; like = [j for j in T if j != i and T[j]['topic'] == T[i]['topic']] or [j for j in T if j != i]
        like = like if len(like) <= 20 else list(RNG.choice(like, 20, replace=False)); a = np.array(taken(turns, 'therapist', meaning))
        b = np.mean([taken(turns, 'therapist', meaning, [t['text'] for t in T[j]['turns'] if t['who'] == 'client']) for j in like], 0); near, far, size = [], [], []
        for r in [r for r in replies(turns) if turns[r]['who'] == 'therapist']:
            w = plain(turns[r]['text']); last = plain(turns[r - 1]['text']); old = set().union(*[plain(turns[j]['text']) for j in range(r - 3, -1, -2)]) - last if r >= 3 else set()
            near.append(np.mean([x in w for x in last]) if last else np.nan); far.append(len(w & old) / max(1, len(w)) if old else np.nan); size.append(np.log(len(turns[r]['text'].split())))
        out[i] = dict(keel=(a - b).sum(), keel_far=(a - b)[1], near=np.nanmean(near) if len(near) else np.nan, far=np.nanmean(far) if len(far) else np.nan, size=np.mean(size) if size else np.nan)
    return out


def main(path, a=None, b=None):
    T = talks(path); C, z = chosen(T), np.load(f'{DATA}/counsel.npz')
    print('definitions as fixed:', str(z['fixed'])[:16], '| as they stand:', hashlib.sha256(counsel.__doc__.encode()).hexdigest()[:16])
    L = losses(z, T, C); bar = strips(L); own, odd = [x for x in L if x['kind'] == 'own'], [x for x in L if x['kind'] == 'stranger']; ids = [i for i in C if any(x['talk'] == i for x in own)]
    good = np.array([T[i]['good'] for i in ids]); per = lambda f, who: [np.nanmean([f(x) for x in own if x['talk'] == i and x['who'] == who] or [np.nan]) for i in ids]
    print(f'{len(ids)} talks ({good.sum()} good), {len(own)} replies, {len(odd)} strangers; what a strip has to cost, in nats, by role and third of length:', {f'{w[:6]} {k + 1}': round(float(v), 1) for (w, k), v in bar.items()})
    for w, n in (('therapist', "the counsellor's"), ('client', "the client's")):
        x = [y for y in own if y['who'] == w]; c = collections.Counter('nothing' if y['to'] == 0 else 'the last thing said' if y['to'] == 1 else 'the other, before that' if y['to'] % 2 else 'their own side' for y in x)
        print(f'   {n} replies are joined to: ' + ', '.join(f'{k} {v / len(x):.0%}' for k, v in c.most_common()))
    print('\n1. THE COUNSELLOR GOES BACK FURTHER IN GOOD TALKS (decides)')
    d, auc = tell("replies joined to what the client said before their last turn", per(lambda x: x['to'] >= 3 and x['to'] % 2 == 1, 'therapist'), good)
    print('   ->', 'HOLDS' if d[0] > 0 and d[1] > 0 else 'does not hold')
    print('   beside it, in nats a reply:')
    mean = {(w, k, q): np.nanmean([x[q] if q != 'last' else x['back'][0] for x in odd if x['who'] == w and x['third'] == k]) for w in ('therapist', 'client') for k in range(3) for q in ('before', 'side', 'last')}
    for q, n in (('before', 'hiding all the client said before their last turn'), ('last', "hiding the client's last turn"), ('side', "hiding all the counsellor's own earlier turns")):
        g = lambda x, q=q: (x[q] if q != 'last' else x['back'][0]) - mean[x['who'], x['third'], q]; tell(n + ', less strangers', per(g, 'therapist'), good, f2, '{:.2f}')
    X = [x for x in own if x['who'] == 'therapist' and not np.isnan(x['before'])]
    for q, n in (('before', 'all the client said before'), ('last', 'the last turn')):
        v = np.array([x[q] if q != 'last' else x['back'][0] for x in X]); M = np.column_stack([np.ones(len(X)), [x['good'] for x in X], np.log([x['size'] for x in X]), np.log([x['r'] for x in X])]); of = {i: np.array([k for k, x in enumerate(X) if x['talk'] == i], int) for i in ids}
        G, P = [i for i in ids if T[i]['good'] and len(of[i])], [i for i in ids if not T[i]['good'] and len(of[i])]; fit = lambda k: np.linalg.lstsq(M[k], v[k], rcond=None)[0][1]
        d = [fit(np.concatenate([of[i] for i in [*RNG.choice(G, len(G)), *RNG.choice(P, len(P))]])) for _ in range(2000)]
        print(f'      {n}, good less poor, the length of the reply and how much has been said allowed for: {f2(fit(np.arange(len(X))), *np.percentile(d, [2.5, 97.5]))}')
    print("\n2. THE CLIENT IS JOINED TO THE COUNSELLOR'S TURNS MORE IN POOR TALKS")
    d, _ = tell("the client's replies joined to a counsellor's turn", per(lambda x: x['to'] % 2 == 1, 'client'), good); print('   ->', 'HOLDS' if d[2] < 0 else 'does not hold')
    print('\n3. COMPLEX REFLECTIONS ARE JOINED AS SURELY AS SIMPLE ONES')
    R = {k: [x for x in own if x['reflects'] == k] for k in ('complex', 'simple')}; share = lambda X: np.mean([x['to'] % 2 == 1 for x in X]); dr = []
    for _ in range(4000):
        pick = collections.Counter(RNG.choice(ids, len(ids)).tolist()); s = [np.repeat([x['to'] % 2 == 1 for x in R[k]], [pick[x['talk']] for x in R[k]]) for k in ('complex', 'simple')]; dr.append(s[0].mean() - s[1].mean())
    print(f"   joined to something the client said: complex {share(R['complex']):.0%} of {len(R['complex'])}, simple {share(R['simple']):.0%} of {len(R['simple'])}; {pc(share(R['complex']) - share(R['simple']), *np.percentile(dr, [2.5, 97.5]))}")
    if a and b:
        who_has(T, a, b)
    print('\nTHE COUNTS, for comparison'); every = counts(T, list(T)); gs = lambda I: np.array([T[i]['good'] for i in I])
    for I, n in ((ids, f'the same {len(ids)}'), (list(T), f'all {len(T)}')):
        print('  ', n)
        for q, name in (('keel', "keel's: the counsellor's words that were the client's first, above chance"), ('keel_far', '   from before the last turn alone'), ('near', "how much of the client's last turn comes back"), ('far', "share of the reply's words that the client said before that"), ('size', 'nothing but the length of the replies (log words)')):
            tell(name, [every[i][q] for i in I], gs(I), f2, '{:.2f}')
    print('\nHOLES among the strips of the counsellor\'s replies (looked at afterwards)')
    for g in (True, False):
        S = {i: [(x['r'] - x['to'], x['r']) for x in own if x['talk'] == i and x['who'] == 'therapist' and x['to']] for i in ids if T[i]['good'] == g}; print(f"   {'good' if g else 'poor'}: {np.mean([len(s) for s in S.values()]):.1f} strips a talk, {np.mean([knot(s) for s in S.values()]):.2f} holes, {sum(map(knot, S.values())) / max(1, sum(map(len, S.values()))):.2f} a strip")


def knot(chords):
    """(1 + strips - edges) / 2, the strips laid on the line of turns; at one turn, what closes comes before what opens."""
    order = [(c, s) for _, s, c in sorted([(p, 1 - s, c) for c, ab in enumerate(chords) for s, p in enumerate(ab)])]; order = [(c, 1 - s) for c, s in order]
    where, seen, edges = {e: i for i, e in enumerate(order)}, set(), 0
    for g in range(len(order)):
        if g in seen: continue
        edges, x = edges + 1, g
        while x not in seen:
            seen.add(x); c, s = order[(x + 1) % len(order)]; x = where[c, 1 - s]
    return (1 + len(chords) - max(edges, 1)) // 2


def who_has(T, a, b):
    ids = [tuple(x) for x in json.load(open(f'{DATA}/labels/counsel-ids.json'))]; A, B = json.load(open(a)), json.load(open(b)); x, y = (np.array([Z[str(n + 1)] for n in range(len(ids))]) for Z in (A, B))
    po = (x == y).mean(); pe = sum((x == l).mean() * (y == l).mean() for l in 'AYFWN')
    print(f'\n4. POOR COUNSELLORS ASK MORE OF WHAT THEY ALREADY KNOW. Two blind readers agree on {po:.0%} of {len(ids)} (kappa {(po - pe) / (1 - pe):.2f}); only those are used')
    print('   reader 1', dict(collections.Counter(x.tolist())), '| reader 2', dict(collections.Counter(y.tolist())), '| where they differ:', dict(collections.Counter(''.join(sorted(p)) for p in zip(x, y) if p[0] != p[1]).most_common(5)))
    rows = [(i, T[i]['good'], l) for (i, _), l, m in zip(ids, x, y) if l == m and l != 'N']
    for g in (True, False):
        K = [l for _, h, l in rows if h == g]; print(f"   {'good' if g else 'poor'} talks, {len(K)} real questions: " + ', '.join(f'{NAMES[k]} {np.mean([l == k for l in K]):.0%}' for k in 'AYFW'))
    of = {g: collections.defaultdict(list) for g in (True, False)}; [of[g][i].append(l == 'A') for i, g, l in rows]
    draw = lambda D: np.concatenate([D[k] for k in RNG.choice(list(D), len(D))]).mean(); d = [draw(of[False]) - draw(of[True]) for _ in range(5000)]; m = [np.concatenate(list(of[g].values())).mean() for g in (False, True)]
    lo, hi = np.percentile(d, [2.5, 97.5]); print(f'   the share the counsellor already has the answer to, poor less good: {pc(m[0] - m[1], lo, hi)}  ->', 'HOLDS' if lo > 0 else 'does not hold')
    both = [(i, T[i]['good'], l == 'A' or q == 'A') for (i, _), l, q in zip(ids, x, y)]; print('   if either reader says so: poor {:.0%}, good {:.0%}'.format(*[np.mean([t for _, g, t in both if g == w]) for w in (False, True)]))

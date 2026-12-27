"""The classroom - what the model hears, and which questions go with it (python classroom.py report). Fixed at the head of classroom.py."""
import collections, hashlib, json, re
import numpy as np
from scipy.stats import rankdata, spearmanr
import classroom
from classroom import DATA, rows

RNG = np.random.default_rng(239)
NAMES = dict(A='the teacher has it', Y='only the child has it', F='a fact somebody has', W='nobody has it')
# NLTK's English stop words, which keep the number words; and keel's fillers and stop words are read from files:who-brings-it-back below
STOP = set("""i me my myself we our ours ourselves you you're you've you'll you'd your yours yourself yourselves he him his himself she she's her hers
herself it it's its itself they them their theirs themselves what which who whom this that that'll these those am is are was were be been being have has
had having do does did doing a an the and but if or because as until while of at by for with about against between into through during before after above
below to from up down in out on off over under again further then once here there when where why how all any both each few more most other some such no nor
not only own same so than too very s t can will just don don't should should've now d ll m o re ve y ain aren aren't couldn couldn't didn didn't doesn
doesn't hadn hadn't hasn hasn't haven haven't isn isn't ma mightn mightn't mustn mustn't needn needn't shan shan't shouldn shouldn't wasn wasn't weren
weren't won won't wouldn wouldn't""".split())
KEEL = set("""yeah yes no nope yep okay ok oh uh um hmm mm mhm huh ah er well like know mean think guess just really right sort kind lot
thing things something anything everything stuff got get gets getting gotta gonna wanna go goes going went gone come comes came want wants
wanted say says said saying tell told talk talking talked make makes made making take takes took see look looking good great nice bad sure
maybe actually pretty little bit way ways time times day days people person don didn doesn isn wasn weren won wouldn couldn shouldn dont didnt
doesnt isnt ive im youre thats theyre weve ill id hes shes lets cause because hello hi hey thank thanks please sorry bye welcome alright
absolutely definitely probably exactly basically literally feel feels feeling felt need needs needed try trying tried use used using let
maam sir did start long year big work differ doe real live problem""".split())


def counts(R):
    from nltk.stem.snowball import SnowballStemmer
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    stem = SnowballStemmer('english').stem; stop = {stem(w) for w in ENGLISH_STOP_WORDS | KEEL} | ENGLISH_STOP_WORDS | KEEL

    def meaning(t):                                                                       # keel's, from files:who-brings-it-back 1.1
        out = []
        for w in re.findall(r"[a-z]+(?:'[a-z]+)?", t.lower().replace('’', "'")):
            w = re.sub(r"'(s|ll|re|ve|d|m|t)$", '', w)
            if len(w) >= 3 and w not in stop and stem(w) not in stop:
                out.append(stem(w))
        return set(out)
    plain = lambda t: [stem(w) for w in re.findall(r"\w+(?:'\w+)?", t.lower().replace('’', "'")) if w not in STOP]
    keel = np.array([len(meaning(r['S']) & meaning(r['T'])) / max(1, len(meaning(r['T']))) for r in R])
    paper = np.array([np.mean([w in set(plain(r['T'])) for w in plain(r['S'])]) if plain(r['S']) else 0. for r in R])
    return keel, paper


def left(x, *by):
    """What is left of x's rank once the ranks in `by` have had their say."""
    M = np.column_stack([np.ones(len(x)), *map(rankdata, by)]); r = rankdata(x)
    return r - M @ np.linalg.lstsq(M, r, rcond=None)[0]


def boot(f, groups, n=2000):
    """f(indices), with its 95% interval over classrooms."""
    of = collections.defaultdict(list); [of[g].append(i) for i, g in enumerate(groups)]; of = [np.array(v) for v in of.values()]
    draws = [f(np.concatenate([of[k] for k in RNG.integers(0, len(of), len(of))])) for _ in range(n)]
    return f(np.arange(len(groups))), *np.nanpercentile(draws, [2.5, 97.5])


def main(path, a=None, b=None):
    R, z = rows(path), np.load(f'{DATA}/classroom.npz'); up, room = np.array([r['up'] for r in R]), [r['obs_id'] for r in R]
    print('definitions as fixed:', str(z['fixed'])[:16], '| as they stand:', hashlib.sha256(classroom.__doc__.encode()).hexdigest()[:16])
    get = lambda w: [z[f"{r['id']}|{w}"] for r in R]
    own, o1, o2, hid = map(get, ('own', 'other1', 'other2', 'hidden'))
    gain = [x - (y + w) / 2 for x, y, w in zip(own, o1, o2)]
    heard, a_token = np.array([g.sum() for g in gain]), np.array([g.mean() for g in gain]); against = np.array([(x - h).sum() for x, h in zip(own, hid)])
    keel, paper = counts(R); wt, ws = (np.array([len(r[k].split()) for r in R]) for k in 'TS')
    f3 = '{:.3f} [{:.3f}, {:.3f}]'.format; rho = lambda x, i: spearmanr(x[i], up[i])[0]
    print(f'\n1. THE GATE. {len(R)} exchanges, {len(set(room))} classrooms; rank agreement with the experts [95%]')
    M = {'heard, over the line': heard, 'heard, a token': a_token, 'against the line hidden': against, "keel's count": keel, "the paper's count": paper, "length of the teacher's line": wt}
    for name, x in M.items():
        p = lambda i: np.corrcoef(left(x[i], wt[i], ws[i]), left(up[i], wt[i], ws[i]))[0, 1]
        print(f'   {name:32}{f3(*boot(lambda i: rho(x, i), room, 1000)):>24}' + (f'   with both lengths allowed for {f3(*boot(p, room, 1000))}' if x is not wt else ''))
    print('   easier after its own child than after the others: ' + f'{np.mean(heard > 0):.0%} of lines; mean {heard.mean():+.2f} nats a line, {a_token.mean():+.3f} a token')
    for name, c in (("keel's count", keel), ("the paper's count", paper)):
        d, none = boot(lambda i: rho(heard, i) - rho(c, i), room), np.flatnonzero(c == 0); g = [room[i] for i in none]
        q = boot(lambda i: spearmanr(heard[none][i], up[none][i])[0], g)
        ql = boot(lambda i: np.corrcoef(left(heard[none][i], wt[none][i], ws[none][i]), left(up[none][i], wt[none][i], ws[none][i]))[0, 1], g)
        print(f"   against {name}: {d[0]:+.3f} [{d[1]:+.3f}, {d[2]:+.3f}]; where it finds no word shared ({len(none)}): {f3(*q)}, with lengths allowed for {f3(*ql)}"
              f"  ->  {'PASSES' if d[1] > 0 and q[1] > .1 else 'does not pass'}")
        more = lambda i: np.corrcoef(left(heard[i], c[i], wt[i], ws[i]), left(up[i], c[i], wt[i], ws[i]))[0, 1]
        print(f"      what it adds to that count and the lengths: {f3(*boot(more, room))}; and what that count adds to it: "
              + f3(*boot(lambda i: np.corrcoef(left(c[i], heard[i], wt[i], ws[i]), left(up[i], heard[i], wt[i], ws[i]))[0, 1], room)))
    if a and b:
        kinds(R, up, heard, a_token, keel, paper, wt, room, a, b)
    which(R, own, o1, o2, heard, paper, up, room, a, b)


def right(own, o1, o2):
    """Does the teacher's line fit this child's line better than either of the others?"""
    t = lambda L: np.array([x.sum() for x in L])
    return (t(own) > t(o1)) & (t(own) > t(o2))


def which(R, own, o1, o2, heard, paper, up, room, a, b):
    """Added once the gate had been read: the same scores, asked as a plain question."""
    ok, maj = right(own, o1, o2), np.array([r['uptake_majority'] for r in R]); f = '{:.0%} [{:.0%}, {:.0%}]'.format
    say = lambda m: f'{m.sum():>5}  ' + f(*boot(lambda i: ok[m][i].mean(), [r for r, t in zip(room, m) if t]))
    print('\n3. WHICH CHILD WAS THE TEACHER ANSWERING? The right one of three, where guessing gets 33% (added afterwards)')
    for name, m in (('all', maj != '-'), ('most raters say high', maj == '2.0'), ('middling', maj == '1.0'), ('low', maj == '0.0'), ('no word shared, by the stricter count', paper == 0)):
        print(f'   {name:40}' + say(m))
    both = lambda i: spearmanr(rankdata(heard[i]) + rankdata(paper[i]), up[i])[0]; f3 = '{:.3f} [{:.3f}, {:.3f}]'.format
    print('   model and stricter count together, ranks added: ' + f3(*boot(both, room)) + '; over the count alone ' + f3(*boot(lambda i: both(i) - spearmanr(paper[i], up[i])[0], room)))
    if a and b:
        ids = json.load(open(f'{DATA}/labels/classroom-ids.json')); at = {r['id']: i for i, r in enumerate(R)}; A, B = json.load(open(a)), json.load(open(b))
        for k in 'AY':
            I = np.array([at[i] for n, i in enumerate(ids, 1) if A[str(n)] == B[str(n)] == k])
            print(f'   among questions where {NAMES[k]} ({len(I)}): right child {ok[I].mean():.0%}; what the model heard against the rating ' + f3(*boot(lambda i: spearmanr(heard[I][i], up[I][i])[0], [room[i] for i in I])))


def kinds(R, up, heard, a_token, keel, paper, wt, room, a, b):
    ids = json.load(open(f'{DATA}/labels/classroom-ids.json')); at = {r['id']: i for i, r in enumerate(R)}
    A, B = json.load(open(a)), json.load(open(b)); x, y = (np.array([L[str(n + 1)] for n in range(len(ids))]) for L in (A, B)); po = (x == y).mean()
    pe = sum((x == l).mean() * (y == l).mean() for l in 'AYFWN')
    print(f'\n2. THE KINDS. Two blind readers agree on {po:.0%} of {len(ids)} (kappa {(po - pe) / (1 - pe):.2f}); only those are used')
    print('   reader 1', dict(collections.Counter(x.tolist())), '| reader 2', dict(collections.Counter(y.tolist())))
    print('   where they differ:', dict(collections.Counter(''.join(sorted(p)) for p in zip(x, y) if p[0] != p[1]).most_common(6)))
    same = [(at[i], l) for i, l, m in zip(ids, x, y) if l == m]; I, K = np.array([i for i, _ in same]), np.array([l for _, l in same]); g = [room[i] for i in I]
    real = (K != 'N').sum(); f2 = '{:+.2f} [{:+.2f}, {:+.2f}]'.format
    print(f'   {"":26}{"questions":>10}{"rated (z)":>24}{"heard, nats a line":>26}{"words the same (paper)":>26}{"words in the line":>19}')
    for k in 'AYFWN':
        m = K == k
        if m.sum() < 5:
            print(f'   {NAMES.get(k, "not a question"):26}{m.sum():>10}'); continue
        gg = [r for r, t in zip(g, m) if t]
        print(f'   {NAMES.get(k, "not a question"):26}{m.sum():>10}{f2(*boot(lambda i: up[I[m]][i].mean(), gg)):>24}{f2(*boot(lambda i: heard[I[m]][i].mean(), gg)):>26}{paper[I[m]].mean():>25.0%}{np.median(wt[I[m]]):>19.0f}')
    print(f'   of the real questions, the teacher has the answer to {np.mean(K[K != "N"] == "A"):.0%}, only the child to {np.mean(K[K != "N"] == "Y"):.0%} (of {real})')
    m = np.isin(K, list('AY')); i0, one, gg = I[m], K[m] == 'Y', [r for r, t in zip(g, m) if t]

    def gap(v, by):
        def f(i):
            M = np.column_stack([np.ones(len(i)), one[i], *[c[i0][i] for c in by]]); return np.linalg.lstsq(M, v[i0][i], rcond=None)[0][1]
        return boot(f, gg)
    lw = np.log(wt)
    d = gap(up, [lw])
    print(f"   DAVID'S: only the child has it, less the teacher has it, in the experts' rating: plainly {f2(*gap(up, []))}; the teacher's length allowed for {f2(*d)}  ->  {'HOLDS' if d[1] > 0 else 'does not hold'}")
    print(f"      with the paper's count allowed for as well {f2(*gap(up, [lw, paper]))}; and in what the model heard, length allowed for {f2(*gap(heard, [lw]))}")
    none = paper[i0] == 0
    f = lambda i: (lambda o, u, w: np.linalg.lstsq(np.column_stack([np.ones(len(o)), o, w]), u, rcond=None)[0][1])(one[none][i], up[i0][none][i], lw[i0][none][i])
    print(f"      where no word is shared ({none.sum()}): {f2(*boot(f, [r for r, t in zip(gg, none) if t]))}")
    ob = np.linalg.lstsq(np.column_stack([np.ones(len(one)), one, lw[i0]]), up[i0], rcond=None)[0][1]
    sh = [np.linalg.lstsq(np.column_stack([np.ones(len(one)), RNG.permutation(one), lw[i0]]), up[i0], rcond=None)[0][1] for _ in range(5000)]
    print(f'      shuffling the two kinds does as well {np.mean(np.abs(sh) >= abs(ob)):.4f} of the time')

"""Rhyme and reason - are the sound of a word and the sense of it two separate ways to the same place?

    python reason.py words                    in the language: rhyme, sense and kind over pairs of common words
    python reason.py build <model folder>     the texts, the swaps and the choices, frozen and hashed
    python reason.py run   <model folder>     the reader at Q, with the rhyme's look cut and with the sentence swapped
    python reason.py report

David, 27 December 2026: what a word sounds like runs at right angles to what it is about, and noun, verb and preposition
are 'not quite orthogonal, but there's definitely a differentiation'. Q is the token before the rhyme word, as in looks.py.
Three labels for every common word, none of them the model's: does it RHYME with the word due (CMUdict); how near is its
SENSE to the word the poet wrote there (GloVe vectors, their mean and two largest directions taken out); is it the same
KIND of word (its main use as a tagger counts it over 330,000 words of prose and verse; the poet's word marked by hand).
"""
import hashlib, json, random, sys, time
import numpy as np
from corpus import ROOT, end_word
from looks import DUE, OUT as LOOKS, choose, place, texts

OUT = f'{ROOT}/data/reason'
KINDS = dict(  # the kind of the last word of lines 3 and 4 as the poet wrote them, marked by hand before any reading
    brief='nn vd pd nn vj nv vv nd nv np vn nj nn nn jv nd vn jp nv nd'.split(),
    tenny='vp vv vn jn vv np dv jn dn dn np nn vn nv dv vn pv jv vn pj'.split())
NAMES = dict(n='noun', v='verb', j='adjective', d='adverb', p='pronoun')
CHOICES = dict(
    lift='least squares over common words of the next-word score at Q on the three labels, with how common the word is, its '
         'square, its syllables and its nearness to verse line-ends in general held still; the same with strangers\' labels '
         '(other poems\') taken away',
    left='lift under a change / lift unchanged, a ratio of means over forty poems',
    look='Q barred from the due word in the heads that follow the scheme, chosen on the other set of poems (looks.py)',
    swap='the line up to Q put out for the same line of another poem, twice over; the rhyme due stays the same',
    alone='the line barred from every word of the earlier lines but the due one: does the sense come back from them',
    right_angles='each change takes its own lift and leaves the others; and two lifts together make their sum')
ROWS = ['as written', 'look cut', 'earlier lines hidden', 'swap 1', 'swap 1, look cut', 'swap 2', 'swap 2, look cut']


def lexicon():
    """Common one-token words that have all three labels."""
    v, used = json.load(open(f'{ROOT}/data/pools.json'))['vocab'], json.load(open(f'{ROOT}/data/kinds.json'))
    main = {w: max(k, key=k.get) for w, k in used.items() if sum(k.values()) >= 5}
    words = sorted(w for w in v if w in main)
    vec = {}
    for line in open(f'{ROOT}/data/glove/glove.6B.300d.txt', encoding='utf8'):
        w, rest = line.split(' ', 1)
        if w in v:
            vec[w] = np.array(rest.split(), np.float32)
    words = [w for w in words if w in vec]
    G = np.stack([vec[w] for w in words]); mean = G.mean(0); G = G - mean
    top = np.linalg.svd(G, full_matrices=False)[2][:2]; G -= G @ top.T @ top
    unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
    near = lambda w: unit((vec[w] - mean) - (vec[w] - mean) @ top.T @ top)
    return dict(words=words, G=unit(G), near=near, has=set(vec), kind=np.array([main[w] for w in words]),
                rhyme=['/'.join(v[w]['rhyme']) for w in words], zipf=np.array([v[w]['zipf'] for w in words]),
                syll=np.array([v[w]['syll'] for w in words], float), id=np.array([v[w]['id'] for w in words]))


def pairs():
    """The three relations over every pair of common words: how far one goes with another, and as an angle."""
    L = lexicon(); rng = np.random.default_rng(1)
    for label, keep in (('all common words', np.ones(len(L['words']), bool)), ('words of one syllable', L['syll'] == 1)):
        i = np.flatnonzero(keep); i = rng.permutation(i)[:4000]; a, b = np.triu_indices(len(i), 1)
        r = np.unique(np.array(L['rhyme'])[i], return_inverse=True)[1]; k = np.unique(L['kind'][i], return_inverse=True)[1]
        R, S, K = (r[a] == r[b]).astype(np.float32), (L['G'][i] @ L['G'][i].T)[a, b], (k[a] == k[b]).astype(np.float32)
        print(f'{label}: {len(i)} words, {len(a):,} pairs, {int(R.sum()):,} of them rhyme')
        for x, y, X, Y in (('rhyme', 'sense', R, S), ('rhyme', 'kind', R, K), ('sense', 'kind', S, K)):
            c = float(np.corrcoef(X, Y)[0, 1])
            if x == 'rhyme':
                yes, no = Y[R == 1].mean(), Y[R == 0].mean()
                more = f'{y} where they rhyme {yes:.3f}, where they do not {no:.3f}'
                if y == 'sense':
                    more += f'; among the nearest 1% in sense {(S[R == 1] >= np.quantile(S, .99)).mean():.1%} of rhymes'
            else:
                hi = S >= np.quantile(S, .99)
                more = f'the same kind among the nearest 1% in sense {K[hi].mean():.0%}, among all {K.mean():.0%}'
            # shuffle whose word is whose, to see what chance gives
            null = []
            for _ in range(60):
                p = rng.permutation(len(i))
                Yp = (L['G'][i][p] @ L['G'][i][p].T)[a, b] if y == 'sense' else (k[p][a] == k[p][b]).astype(np.float32)
                null.append(float(np.corrcoef(X, Yp)[0, 1]))
            print(f'  {x} and {y}: {c:+.4f}, an angle of {np.degrees(np.arccos(c)):.1f} degrees (chance {np.mean(null):+.4f}, sd {np.std(null):.4f}); {more}')


def kin(a, b):
    """A word and its own near relations: hill and hills, sing and singing."""
    return a == b or a[:4] == b[:4] and min(len(a), len(b)) >= 4 or a.startswith(b) or b.startswith(a)


def build(path):
    man, T, rng, rows = json.load(open(f'{ROOT}/data/manifest.json')), texts(), random.Random(27122026), []
    kind = {(s, tuple(q['lines'])[2 + i]): NAMES[KINDS[s][j][i]] for s in KINDS for j, q in enumerate(man['sets'][s]) for i in (0, 1)}
    fam = {(c['set'], c['q'], c['f']): c['family'] for c in man['contrasts']}
    for j, t in enumerate(T):
        for k in (3, 4):
            due = 'AB'[DUE[t['order'], k] - 1]
            shut = set(fam[t['set'], t['q'], 'A'] + fam[t['set'], t['q'], 'B']) | {end_word(l) for l in t['lines']}
            pool = [u for u in T if u['set'] == t['set'] and u['order'] == t['order'] and u['q'] != t['q'] and end_word(u['lines'][k - 1]) not in shut]
            two = rng.sample(pool, 2)
            say = lambda u: dict(line=u['lines'][k - 1], end=end_word(u['lines'][k - 1]), kind=kind[u['set'], u['lines'][k - 1]])
            rows.append(dict(text=j, set=t['set'], q=t['q'], order=t['order'], k=k, due=due, own=say(t), other=[say(u) for u in two]))
    blob = json.dumps(dict(choices=CHOICES, rows=ROWS, cells=rows), sort_keys=True).encode()
    open(f'{OUT}.json', 'wb').write(blob)
    L = lexicon()
    print('reason sha256', hashlib.sha256(blob).hexdigest(), '|', len(rows), 'places |', len(L['words']), 'words with all three labels')
    for r in rows[:1] + rows[-1:]:
        e = r['own']['end']; s = L['G'] @ L['near'](e) if e in L['has'] else None
        print(f"  '{r['own']['line']}' ({r['own']['kind']}); nearest in sense:", [L['words'][i] for i in np.argsort(-s)[:9]] if s is not None else None,
              '| swapped for', [o['line'] for o in r['other']])


def run(path):
    import torch
    from looks import Reader
    R, T, C, L, t0 = Reader(path), texts(), json.load(open(f'{OUT}.json'))['cells'], lexicon(), time.time()
    heads = {'brief': choose('tenny')[0], 'tenny': choose('brief')[0]}
    low, ids_w, out = torch.finfo(torch.bfloat16).min, torch.tensor(L['id']), np.zeros((len(C), len(ROWS), len(L['words'])), np.float32)
    held = {}
    for c, r in enumerate(C):
        t = T[r['text']]
        if r['text'] not in held:
            ids, n, _ = place(R.lens.tok, R.lens.nl, t); held = {r['text']: (R.start(ids[:n]), n)}
        past, n = held[r['text']]
        seqs, bars = [], []
        for line, cuts in ((r['own']['line'], 3), (r['other'][0]['line'], 2), (r['other'][1]['line'], 2)):
            ids, _, P = place(R.lens.tok, R.lens.nl, dict(lead=t['lead'], lines=t['lines'][:r['k'] - 1] + [line]))
            me, W = P[r['k'] - 1], P['AB'.index(r['due'])]['W']
            row = list(range(me['start'], me['Q'] + 1))
            keep = set(W) | {p['N'] for p in P[:r['k'] - 1]}
            for b in ([None, ([me['Q']], W, heads[r['set']]), (row, [x for x in range(n, me['start']) if x not in keep], None)][:cuts]):
                seqs.append(ids[:me['Q'] + 1]); bars.append(b)
        T_, K = max(map(len, seqs)) - n, max(map(len, seqs))
        import copy
        p = copy.deepcopy(past); p.batch_repeat_interleave(len(seqs))
        base = torch.triu(torch.full((T_, K), low, dtype=torch.bfloat16), diagonal=n + 1).expand(len(seqs), R.heads, T_, K).clone()
        for i, b in enumerate(bars):
            if b and b[2] is None:
                for q in b[0]:
                    base[i, :, q - n, b[1]] = low
        R.masks = []
        for l in range(len(R.layers)):
            m = base.clone()
            for i, b in enumerate(bars):
                if b and b[2] is not None:
                    for h in np.flatnonzero(b[2][l]):
                        m[i, h, b[0][0] - n, b[1]] = low
            R.masks.append(m)
        last = R.net(input_ids=torch.tensor([s[n:] + [R.lens.nl] * (K - len(s)) for s in seqs]), past_key_values=p, use_cache=True,
                     attention_mask={'full_attention': base}).last_hidden_state
        R.masks = None
        at = torch.stack([last[i, len(s) - n - 1] for i, s in enumerate(seqs)])
        out[c] = R.lens.model.lm_head(at).float()[:, ids_w].numpy()
        if c % 40 == 39:
            print(f'  {c + 1}/{len(C)} places, {time.time() - t0:.0f}s', flush=True)
    np.savez(f'{OUT}-scores.npz', scores=out)
    print(f'ran in {time.time() - t0:.0f}s')


if __name__ == '__main__':
    if sys.argv[1] == 'words':
        pairs()
    elif sys.argv[1] == 'report':
        from reason_report import main
        main()
    else:
        dict(build=build, run=run)[sys.argv[1]](sys.argv[2])

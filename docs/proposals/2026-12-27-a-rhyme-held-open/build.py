"""thread:236 pilot - freeze the texts, the word lists and the choices into one manifest, hashed before any reading.

ARMS
  brief   twenty ABAB quatrains, both ways round (the pilot keel asked for)
  tenny   twenty of In Memoriam's, which Tennyson wrote ABBA, both ways round: order is no longer the same thing as sense
  primed  the brief's twenty again, each after two other quatrains in the same order: the model has been told the scheme
READINGS  at every token of the last line read; the line-end is that line's newline
CONTROL   the same last line after unrhymed lines of the same book (R companies each), keel's 'unrhymed company'
"""
import hashlib, json, random, sys
from corpus import ROOT, draw, family, matched, parts

SEED, N, R = 236, 20, {'brief': 12, 'tenny': 12, 'primed': 8}
CHOICES = dict(
    band=[18, 32],  # layers averaged for the headline: half to nine tenths of the way up SmolLM3's 36
    number='signed area of (0,0) P1 P2 P3 P4 in (A, B), ABAB less its own ABBA, on band-averaged readings',
    linear='[(B-A) at line 3 of ABAB] less [(B-A) at line 3 of ABBA]: 2h if the owed rhyme is held, 0 for an echo',
    due='the token before the last word of lines 3 and 4: family due there less the other family',
    sham='the same sums with the families of quatrains that have nothing to do with the text',
    bootstrap=10000)


def orders(q):
    l, abab = q['lines'], q['form'] == 'ABAB'
    a2, b2 = (l[2], l[3]) if abab else (l[3], l[2])
    return {'ABAB': [l[0], l[1], a2, b2], 'ABBA': [l[0], l[1], b2, a2]}


def company(pool, bad, k, rng):
    """k lines of one book that rhyme with nothing here: not A, not B, not one another."""
    out, seen = [], set(bad)
    for line, vowel in rng.sample(pool, len(pool)):
        if vowel and not (vowel & seen):
            out.append(line); seen |= vowel
        if len(out) == k:
            return out
    raise RuntimeError('no company')


def main():
    d = json.load(open(f'{ROOT}/data/pools.json'))
    vocab = {w: {**r, 'rhyme': tuple(r['rhyme'])} for w, r in d['vocab'].items()}
    for form, pool in d['pools'].items():
        for q in pool:
            q['form'] = form
    tenny = [q for q in d['pools']['ABBA'] if 'Memoriam' in q['book']]
    sets = {'brief': draw(d['pools']['ABAB'], N, 3, SEED), 'tenny': draw(tenny, N, N, SEED)}
    assert all(len(s) == N for s in sets.values())
    chosen = {tuple(q['lines']) for s in sets.values() for q in s}
    books = {}
    for pool in d['pools'].values():
        for q in pool:
            if tuple(q['lines']) not in chosen:
                books.setdefault(q['book'], []).extend(
                    (l, {r[0] for r in parts(e)}) for l, e in zip(q['lines'], q['ends']))
    ends = {q[i] for pool in d['pools'].values() for q in [x['ends'] for x in pool] for i in range(4)}

    contrasts, seqs, rng = [], [], random.Random(SEED)
    for arm, qs in sets.items():
        for i, q in enumerate(qs):
            used, bad = set(q['ends']), {q['A'][0], q['B'][0]}
            for f in 'AB':
                fam = family(vocab, tuple(q[f]), used)
                contrasts.append(dict(set=arm, q=i, f=f, family=fam, matched=matched(vocab, fam, bad, ends, rng)))
    for arm in R:
        qs = sets['brief' if arm == 'primed' else arm]
        for i, q in enumerate(qs):
            bad = {q['A'][0], q['B'][0]} | {r[0] for e in q['ends'] for r in parts(e)}
            lead = {'ABAB': '', 'ABBA': ''}
            if arm == 'primed':
                ok = [p for p in d['pools']['ABAB'] if p['book'] == q['book'] and tuple(p['lines']) not in chosen
                      and not ({p['A'][0], p['B'][0]} & bad)]
                two = rng.sample(ok, 2)
                lead = {o: ''.join('\n'.join(orders(p)[o]) + '\n\n' for p in two) for o in lead}
            for o, lines in orders(q).items():
                seqs.append(dict(arm=arm, q=i, order=o, k=0, lead=lead[o], lines=lines))
                for k in (2, 3, 4):
                    if arm != 'primed' and k == 2 and o == 'ABBA':
                        continue  # lines 1 and 2 are the same both ways round
                    for _ in range(R[arm]):
                        seqs.append(dict(arm=arm, q=i, order=o, k=k, lead=lead[o],
                                         lines=company(books[q['book']], bad, k - 1, rng) + [lines[k - 1]]))
    man = dict(choices=CHOICES, seed=SEED, companies=R, sets=sets, contrasts=contrasts, seqs=seqs,
               ids={w: vocab[w]['id'] for c in contrasts for w in c['family'] + c['matched']})
    blob = json.dumps(man, sort_keys=True).encode()
    open(f'{ROOT}/data/manifest.json', 'wb').write(blob)
    print('manifest sha256', hashlib.sha256(blob).hexdigest())
    sizes = [len(c['family']) for c in contrasts]
    print(len(seqs), 'sequences;', len(contrasts), 'contrasts; family sizes', min(sizes), 'to', max(sizes))
    for arm in sets:
        print('\n' + arm)
        for q in sets[arm]:
            print(f"  {q['book'][:24]:24} {q['form']} {' / '.join(q['ends'])}")
    c = contrasts[0]
    print('\ne.g.', c['family'], '\n against', c['matched'][:20])


if __name__ == '__main__':
    main()

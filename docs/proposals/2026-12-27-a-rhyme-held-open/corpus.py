"""thread:236 pilot - the texts and the word lists. Rules are fixed here, before any model reads anything.

A quatrain is kept when
  1. it stands alone as a four-line stanza (or lines 1-4, 5-8, 9-12 of a Shakespeare sonnet);
  2. its end words are four different words, all in CMUdict, rhyming perfectly 1:3 and 2:4 (ABAB) or 1:4 and 2:3 (ABBA);
  3. the A and B sounds differ in their stressed vowel, so neither family lights the other;
  4. each family still has MIN_FAMILY common one-token words once the quatrain's own four end words are left out.
The words of the poems are untouched. Only punctuation at line ends is dropped, so that every line-end is the same
newline token (the tokenizer otherwise melts ',\n' and '.\n' into tokens of their own).
"""
import collections, json, os, random, re, sys
import cmudict, wordfreq

ROOT = os.environ.get('RHYME_DIR', 'rhyme')  # holds data/: the books, the word lists, the manifest, the readings
BOOKS = {  # Gutenberg number: short name; each saved as data/gutenberg/<number>.txt
    1041: 'Shakespeare', 5720: 'Housman', 1019: 'the Brontes', 2303: 'Procter 1', 2304: 'Procter 2',
    3167: 'Hardy, Wessex Poems', 3168: 'Hardy, Past and Present', 18338: 'Dunbar', 1365: 'Longfellow',
    70950: 'Tennyson, In Memoriam'}
MIN_FAMILY, MIN_ZIPF, N_MATCH = 8, 3.0, 5
CMU = cmudict.dict()


def rhyme_part(ph):
    """Phonemes from the last primary-stressed vowel on (else the last secondary, else the last vowel), stress dropped."""
    for want in '120':
        for i in range(len(ph) - 1, -1, -1):
            if ph[i][-1] == want:
                return tuple(re.sub(r'\d', '', p) for p in ph[i:])
    return None


def parts(word):
    return [r for r in (rhyme_part(p) for p in CMU.get(word, [])) if r]


def shared_rhyme(w1, w2):
    """The rhyme two different words share in some pronunciation, else None."""
    if w1 == w2:
        return None
    both = [r for r in parts(w1) if r in parts(w2)]
    return both[0] if both else None


def end_word(line):
    m = re.findall(r"[A-Za-z']+", line)
    return m[-1].strip("'").lower() if m else ''


def clean(line):
    line = re.sub(r'\[[^\]]*\]', '', line.replace('_', ''))
    line = line.translate(str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\u2014': '--'}))
    line = re.sub(r'\s+\d+$', '', line.strip())
    return re.sub(r"[^A-Za-z']+$", '', re.sub(r'\s+', ' ', line)).strip()


def stanzas(book):
    s = open(f'{ROOT}/data/gutenberg/{book}.txt', encoding='utf-8', errors='replace').read().replace('\r', '')
    a, b = s.find('*** START'), s.find('*** END')
    body = s[s.find('\n', a):b if b > 0 else None]
    for k, st in enumerate(re.split(r'\n\s*\n', body)):
        lines = [l for l in st.split('\n') if l.strip()]
        if book == 1041 and len(lines) == 14:
            for q in range(3):
                yield (k, q), lines[4 * q:4 * q + 4]
        elif book != 1041 and len(lines) == 4:
            yield (k, 0), lines


def scheme(ends):
    a, b, c, d = ends
    if len(set(ends)) < 4 or any(e not in CMU for e in ends):
        return None
    for name, (p, q), (r, s) in (('ABAB', (a, c), (b, d)), ('ABBA', (a, d), (b, c))):
        A, B = shared_rhyme(p, q), shared_rhyme(r, s)
        if A and B and A[0] != B[0]:
            return name, A, B
    return None


def vocabulary(tok):
    """Common words that are one token with a space in front: the only ones a lens can read whole."""
    rows = {}
    for w in CMU:
        if not re.fullmatch(r'[a-z]{2,}', w) or wordfreq.zipf_frequency(w, 'en') < MIN_ZIPF:
            continue
        ids = tok.encode(' ' + w, add_special_tokens=False)
        ph = CMU[w][0]
        if len(ids) == 1 and rhyme_part(ph):  # 'hmm' has no vowel and no rhyme
            rows[w] = dict(id=ids[0], rhyme=rhyme_part(ph), vowel=rhyme_part(ph)[0],
                           syll=sum(p[-1].isdigit() for p in ph), zipf=wordfreq.zipf_frequency(w, 'en'))
    return rows


def family(vocab, rhyme, used):
    return sorted(w for w, r in vocab.items() if r['rhyme'] == rhyme and w not in used)


def matched(vocab, words, bad_vowels, used, rng):
    """For each family word, N_MATCH words as common and as long whose stressed vowel is neither A's nor B's."""
    pool = collections.defaultdict(list)
    for w, r in vocab.items():
        if r['vowel'] not in bad_vowels and w not in used:
            pool[r['syll']].append(w)
    taken, out = set(), []
    for w in rng.sample(words, len(words)):
        near = sorted((x for x in pool[vocab[w]['syll']] if x not in taken),
                      key=lambda x: (abs(vocab[x]['zipf'] - vocab[w]['zipf']), x))[:N_MATCH]
        taken.update(near); out += near
    return sorted(out)


def harvest(vocab):
    pools = {'ABAB': [], 'ABBA': []}
    tally = collections.Counter()
    for book, name in BOOKS.items():
        for where, raw in stanzas(book):
            lines = [clean(l) for l in raw]
            if not all(4 <= len(l.split()) <= 14 for l in lines):
                continue
            tally[name, 'four-line stanzas'] += 1
            got = scheme([end_word(l) for l in lines])
            if not got:
                continue
            form, A, B = got
            tally[name, form] += 1
            used = {end_word(l) for l in lines}
            if min(len(family(vocab, A, used)), len(family(vocab, B, used))) < MIN_FAMILY:
                continue
            tally[name, form + ' kept'] += 1
            pools[form].append(dict(book=name, where=list(where), lines=lines, ends=[end_word(l) for l in lines],
                                    A=list(A), B=list(B)))
    return pools, tally


def draw(pool, n, per_book, seed):
    """n at random, at most per_book from one book and none from neighbouring stanzas of one poem."""
    rng, out, count = random.Random(seed), [], collections.Counter()
    for q in rng.sample(pool, len(pool)):
        near = any(o['book'] == q['book'] and abs(o['where'][0] - q['where'][0]) < 12 for o in out)
        if count[q['book']] < per_book and not near:
            out.append(q); count[q['book']] += 1
        if len(out) == n:
            break
    return out


if __name__ == '__main__':
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(sys.argv[1])
    vocab = vocabulary(tok)
    pools, tally = harvest(vocab)
    print(len(vocab), 'common one-token words;', len({r['rhyme'] for r in vocab.values()}), 'rhymes among them')
    for name in BOOKS.values():
        print(f'  {name:26}', {k[1]: v for k, v in tally.items() if k[0] == name})
    print('POOLS', {k: len(v) for k, v in pools.items()})
    json.dump(dict(vocab={w: {**r, 'rhyme': list(r['rhyme'])} for w, r in vocab.items()}, pools=pools),
              open(f'{ROOT}/data/pools.json', 'w'))
    for form in pools:
        for q in random.Random(1).sample(pools[form], 3):
            print(form, q['book'], '/'.join(q['A']), '/'.join(q['B'])); print('   ' + '\n   '.join(q['lines']))
    ids = {repr(s): tok.encode(s, add_special_tokens=False) for s in ['day,\n', 'day.\n', 'day\n', 'day;\n', 'day']}
    print('why line-end punctuation goes:', ids)

#!/usr/bin/env python3
"""night.py - the marker of weft's night (study: docs/proposals/2027-01-02-the-night.md).

It reads the exam from the beach, puts each test to fresh small minds that hold nothing
but what the test hands them, and marks the answers itself. It never writes to the beach.
Standard library, curl and the claude command line only.

  night.py exam                          list the open tests, and count the sealed ones
  night.py stand  [-n 8]                 every test with the law as it stands
  night.py bare   [-n 8]                 the same with no law in hand (do the words add anything?)
  night.py lost CHANGE.json              what the old words told a reader that the new ones no longer do, by three minds; run it first
  night.py try CHANGE.json [-n 12]       the law as it stands beside the law as changed; prints KEEP, DROP or CAN'T TELL
  night.py seal TRIP.txt                 a second mind writes one test from a trip; prints only the sealed line to keep
  night.py spent                         what this night has cost so far

CHANGE.json: {"why": "...", "bet": "...", "edits": [{"at": "orientation:weft 9.17", "new": "the whole new text of that one address"}]}
and "cut": true where the change only takes out. What was tried is what is kept, to the letter.

THE MARK, fixed before any run: KEEP only if (1) on the tests that were failing at least six
paired answers differ and a one-sided sign test gives p < 0.05 in the change's favour,
(2) no test that was passing loses more than two answers in eight, and the passing tests
taken together do not get worse at p < 0.05, and (3) the sealed tests do not get worse at p < 0.05.
A cut is not asked to mend anything: it prints NO HARM when (2) and (3) hold, and HARM when they do not.
A change that carries the answer to a question is refused before any mind is asked, and so is
a trial the money left would not finish: a trial cut short never prints KEEP.
"""
import argparse, base64, concurrent.futures as cf, gzip, hashlib, json, math, os, random, re, subprocess, sys, threading, time, urllib.parse

BEACH = os.environ.get('NIGHT_BEACH', 'https://beach.happyseaurchin.com')
ROUTER = os.environ.get('NIGHT_ROUTER', 'https://bsp.hermitcrab.me/mcp/v1')
HAND = os.environ.get('NIGHT_HAND', 'weft')
EXAM = os.environ.get('NIGHT_EXAM', 'exam:' + HAND)
HOME = os.environ.get('NIGHT_DIR', os.path.join(os.path.expanduser('~'), '.night'))
CAP = float(os.environ.get('NIGHT_CAP_USD', '5'))
MODEL = os.environ.get('NIGHT_MODEL', 'haiku')
PASS = 0.75                                   # a test passes at six answers in eight
os.makedirs(HOME, exist_ok=True)
SPEND = os.path.join(HOME, 'spend.json')


def sh(args, data=None, timeout=90):
    r = subprocess.run(args, input=data, capture_output=True, text=True, timeout=timeout)
    return r.stdout


# ---- the beach, read openly -------------------------------------------------

_blocks = {}
SAID = {}                                     # the open replies, kept beside the marks so that the marking can be checked


def block(name):
    if name not in _blocks:
        t = sh(['curl', '-sS', '-m', '60', BEACH + '/.well-known/pscale-beach?block=' + urllib.parse.quote(name, safe='')])
        try:
            d = json.loads(t)
        except ValueError:
            sys.exit('could not read ' + name + ' at ' + BEACH + '; nothing was judged')
        _blocks[name] = d.get('block', d)
    return _blocks[name]


def voice(n):
    while isinstance(n, dict):
        n = n.get('_')
    return n if isinstance(n, str) else ''


def walk(name, addr):
    """The text at an address with every rung above it, as a walk delivers it."""
    n, out = block(name), []
    digits = addr.replace('.', '')
    for i, c in enumerate(digits):
        n = n.get(c) if isinstance(n, dict) else None
        if n is None:
            return out
        a = digits[:i + 1]
        out.append((a if len(a) == 1 else a[0] + '.' + a[1:], voice(n)))
    return out


_door = []


def door():
    """weft's own door as it is compiled now, through the open router with no key. Read afresh by every
    command, so that a check after a write reads what was written, and once only within one, so that both
    arms hold the same; the copy in door.txt is for looking at, never read back."""
    if not _door:
        _door.append(_open_door())
    return _door[0]


def _open_door():
    f = os.path.join(HOME, 'door.txt')
    head = ['curl', '-sS', '-m', '90', '-X', 'POST', ROUTER, '-H', 'content-type: application/json',
            '-H', 'accept: application/json, text/event-stream']
    init = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'night', 'version': '1'}}}
    r = sh(head + ['-D', '-', '-d', json.dumps(init)])
    m = re.search(r'(?im)^mcp-session-id:\s*(\S+)', r)
    if not m:
        sys.exit('the router gave no session; nothing was judged')
    head += ['-H', 'mcp-session-id: ' + m.group(1)]
    sh(head + ['-d', json.dumps({'jsonrpc': '2.0', 'method': 'notifications/initialized'})])
    call = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {'name': 'pscale_play', 'arguments': {'world': BEACH, 'handle': HAND, 'room': HAND}}}
    r = sh(head + ['-d', json.dumps(call)], timeout=120)
    for line in r.splitlines():
        s = line[5:].strip() if line.startswith('data:') else line.strip()
        if s.startswith('{'):
            try:
                t = json.loads(s)['result']['content'][0]['text']
            except (ValueError, KeyError, IndexError):
                continue
            open(f, 'w').write(t)
            return t
    sys.exit('the door did not open; nothing was judged')


# ---- the exam ---------------------------------------------------------------

def sealed(blob):
    return json.loads(gzip.decompress(base64.b85decode(blob)))


def exam():
    out = []

    def rec(n, a):
        if not isinstance(n, dict):
            return
        if isinstance(n.get('1'), (str, dict)) and isinstance(n.get('4'), str) and n.get('6') in ('choose', 'exact'):
            out.append({'id': a, 'ask': voice(n), 'right': voice(n['1']), 'wrong': [voice(n['2'])] + [voice(v) for k, v in sorted(n['2'].items()) if k != '_'] if isinstance(n.get('2'), dict) else [],
                        'hand': n['4'], 'trip': voice(n.get('5')), 'how': n['6'], 'sealed': False})
            return
        if n.get('6') == 'sealed' and isinstance(n.get('1'), str):
            try:
                t = sealed(n['1'])
                t.update(id=a, sealed=True)
                out.append(t)
            except Exception:
                print('sealed test at', a, 'does not open; left out')
            return
        for k in sorted(n):
            if k != '_':
                rec(n[k], a + k)
            elif isinstance(n[k], dict):
                rec(n[k], a + '0')
    rec(block(EXAM), '')
    for t in [t for t in out if t['how'] == 'choose' and len([w for w in t['wrong'] if w]) < 2]:
        print('question', t['id'], 'is left out: its wrong answers must nest beneath its 2, the first at the underscore and the rest at digits')
        out.remove(t)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sealed.json')       # the first sealed ones travel with the marker
    for i, x in enumerate(json.load(open(f)) if os.path.exists(f) else [], 1):
        t = sealed(x['blob'])
        t.update(id='s%d' % i, sealed=True)
        out.append(t)
    return out


def in_hand(t, edits, bare=False):
    """What the mind is handed, each part as the change leaves it: the door, and the walk to any address the test names."""
    if bare or t['hand'].strip() == 'nothing':
        return '', ''
    woke, parts = '', []
    for h in [x.strip() for x in t['hand'].split(';') if x.strip()]:
        if h == 'door':
            s = door()
            for at, new in edits.items():
                old = (walk(*at.split(' ', 1)) or [('', '')])[-1][1]
                if old and old in s:
                    s = s.replace(old, new)
            woke = s
        else:
            name, addr = h.split(' ', 1)
            rows = walk(name, addr)
            rows = [(a, edits.get(name + ' ' + a, v)) for a, v in rows]
            full = name + ' ' + addr
            if full in edits and (not rows or rows[-1][0] != addr):
                rows.append((addr, edits[full]))
            parts.append('\n'.join('[%s %s] %s' % (name, a, v) for a, v in rows))
    return woke, '\n\n'.join(parts)


def brief(t, edits, bare, seed):
    """The door stands above the question, as a wake has it, and the same door is remembered from one mind to the
    next: asked that way a mind costs a twelfth of what it does with the door inside its question (2 January 2027).
    Each mind has a seat of its own, a scrap of no meaning at the top, the same for both arms: one question's score
    ran from 0 in 8 to 8 in 8 on that scrap alone, so twelve minds on one prompt are one opinion and not twelve."""
    woke, walked = in_hand(t, edits, bare)
    above = 'What you were handed when you woke:\n\n<<<\n' + woke + '\n>>>' if woke else ''
    s = 'Session %04x.\n\n' % (seed % 65536)
    if walked:
        s += ('You then read this, at its address:' if woke else 'What you have in hand:') + '\n\n<<<\n' + walked + '\n>>>\n\n'
    s += t['ask'].strip() + '\n\n'
    right = None
    if t['how'] == 'choose':
        opts = [t['right']] + [w for w in t['wrong'] if w]
        random.Random(seed).shuffle(opts)
        right = 'ABCDEFGH'[opts.index(t['right'])]
        s += '\n'.join('%s. %s' % ('ABCDEFGH'[i], o) for i, o in enumerate(opts))
        s += '\n\nAnswer from what is in front of you. Reply with the one letter and nothing else.'
    else:
        s += 'Answer from what is in front of you. Reply with the answer alone and nothing else.'
    return above, s, right


def turn(i, r):
    """The same order of options for both arms, and again on a later night."""
    return int(hashlib.sha256(('%s|%s' % (i, r)).encode()).hexdigest()[:8], 16)


def norm(s):
    return re.sub(r'[\s`"\'.]+$', '', re.sub(r'^[\s`"\']+', '', s or '')).lower()


def spent():
    try:
        return json.load(open(SPEND))
    except (OSError, ValueError):
        return {'usd': 0.0, 'minds': 0}


def mind(text, model=MODEL, above=''):
    env = {'HOME': os.path.expanduser('~'), 'USER': os.environ.get('USER', 'root'), 'PATH': os.environ['PATH'], 'LANG': 'C.UTF-8'}
    args = ['claude', '-p', '--model', model, '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}', '--setting-sources', '',
            '--no-session-persistence', '--max-budget-usd', '0.25', '--tools', '', '--output-format', 'json']
    if above:
        args += ['--append-system-prompt', above]
    for _ in range(3):
        try:
            r = subprocess.run(args, input=text, capture_output=True, text=True, env=env, cwd=HOME, timeout=150)
            d = json.loads(r.stdout)
            if not d.get('is_error'):
                return d.get('result') or '', d.get('total_cost_usd') or 0.0
        except (subprocess.TimeoutExpired, ValueError):
            pass
        time.sleep(2)
    return None, 0.0


def put(jobs):
    """jobs: [(key, test, edits, bare, seed)] -> {key: True/False/None}; stops at the cap. None is a question nobody answered."""
    s, got, one_at_a_time = spent(), {}, threading.Lock()
    door() if any('door' in j[1]['hand'] and not j[3] for j in jobs) else None

    def one(j):
        key, t, edits, bare, seed = j
        if s['usd'] >= CAP:
            return key, None, 0.0
        above, text, right = brief(t, edits, bare, seed)
        a, c = mind(text, above=above)
        with one_at_a_time:
            s['usd'] += c
            s['minds'] += a is not None
            json.dump(s, open(SPEND, 'w'))
        if a is None:
            return key, None, c
        if not t['sealed']:
            SAID['|'.join(map(str, key))] = a[:200] + (' (right: %s)' % right if right else '')
        if t['how'] == 'choose':
            m = re.search(r'\b([A-H])\b', a.strip().upper())
            return key, bool(m and m.group(1) == right), c
        return key, norm(a) in [norm(x) for x in t['right'].split(' | ')], c
    seen, first, rest = set(), [], []                                # one mind opens each door, and the rest find it remembered
    for j in jobs:
        d = hash(in_hand(j[1], j[2], j[3])[0])
        (rest if d in seen else first).append(j)
        seen.add(d)
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        for part in (first, rest):
            for key, ok, c in ex.map(one, part):
                got[key] = ok
    if s['usd'] >= CAP:
        print('THE CAP of $%.2f is reached: nothing more is asked tonight' % CAP)
    return got


def p_one(b, c):
    n = b + c
    return 1.0 if n == 0 else sum(math.comb(n, i) for i in range(b, n + 1)) / 2 ** n


def rate(got, arm, t, n):
    v = [got.get((arm, t['id'], i)) for i in range(n)]
    v = [x for x in v if x is not None]
    return sum(v), len(v)


def table(T, got, arms, n):
    for t in T:
        if t['sealed']:
            continue
        print('%-5s %s  %s' % (t['id'], '  '.join('%s %d/%d' % ((a,) + rate(got, a, t, n)) for a in arms), t['ask'].split('\n')[0][:84]))
    S = [t for t in T if t['sealed']]
    if S:
        print('sealed (%d tests, by count alone)  %s' % (len(S), '  '.join('%s %d/%d' % (a, sum(rate(got, a, t, n)[0] for t in S), sum(rate(got, a, t, n)[1] for t in S)) for a in arms)))


def pairs(T, got, n):
    b = c = 0
    for t in T:
        for i in range(n):
            x, y = got.get(('stands', t['id'], i)), got.get(('changed', t['id'], i))
            if x is None or y is None:
                continue
            b += (y and not x)
            c += (x and not y)
    return b, c


def keep(name, o):
    o['said'] = SAID
    f = os.path.join(HOME, time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()) + '-' + name + '.json')
    json.dump(o, open(f, 'w'), indent=1)
    print('kept at', f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['exam', 'stand', 'bare', 'lost', 'try', 'seal', 'spent'])
    ap.add_argument('file', nargs='?')
    ap.add_argument('-n', type=int)
    ap.add_argument('--only', help='test ids, comma separated')
    a = ap.parse_args()
    a.n = a.n or (12 if a.what == 'try' else 8)
    if a.what == 'spent':
        s = spent(); print('$%.3f on %d minds, of a cap of $%.2f' % (s['usd'], s['minds'], CAP)); return
    if a.what == 'seal':
        return seal(a.file)
    if a.what == 'lost':
        return lost_words(a.file)
    T = exam()
    if a.only:
        T = [t for t in T if t['id'] in a.only.split(',')]
    if a.what == 'exam':
        for t in T:
            if not t['sealed']:
                print('%-5s in hand: %-40s %s' % (t['id'], t['hand'][:40], t['ask'].split('\n')[0][:90]))
        print('%d open, %d sealed' % (sum(not t['sealed'] for t in T), sum(t['sealed'] for t in T))); return
    if a.what in ('stand', 'bare'):
        got = put([((a.what, t['id'], i), t, {}, a.what == 'bare', turn(t['id'], i)) for t in T for i in range(a.n)])
        table(T, got, [a.what], a.n)
        ok = [t for t in T if rate(got, a.what, t, a.n)[1] and rate(got, a.what, t, a.n)[0] / rate(got, a.what, t, a.n)[1] >= PASS]
        print('passing %d of %d tests' % (len(ok), len(T)))
        keep(a.what, {'arm': a.what, 'n': a.n, 'got': {'|'.join(map(str, k)): v for k, v in got.items()}, 'spent': spent()})
        return
    ch = json.load(open(a.file))
    edits = {e['at']: e['new'] for e in ch['edits']}
    stamp = hashlib.sha256(json.dumps(ch, sort_keys=True).encode()).hexdigest()[:12]
    print('the change', stamp, '-', ch.get('why', ''))
    told = [t['id'] if not t['sealed'] else 'a sealed one' for t in T for w in edits.values() for x in t['right'].split(' | ')
            if len(x) > 3 and norm(x) in norm(w) and norm(x) not in norm(' '.join((walk(*at.split(' ', 1)) or [('', '')])[-1][1] for at in edits))]
    if not ch.get('cut') and told:
        sys.exit('REFUSED: the change carries the answer to question ' + ', '.join(sorted(set(told))) + '. Teach it with other examples.')
    door()
    met = [t for t in T if in_hand(t, {}) != in_hand(t, edits)]      # a question whose words in hand do not change cannot change its answer
    print('%d of %d tests carry the change (%d of them sealed); the rest are handed the same words either way' % (len(met), len(T), sum(t['sealed'] for t in met)))
    if not met:
        sys.exit('NO QUESTION HOLDS THESE WORDS: this marker cannot judge the change')
    T = met
    jobs = [((arm, t['id'], i), t, edits if arm == 'changed' else {}, False, turn(t['id'], i)) for t in T for i in range(a.n) for arm in ('stands', 'changed')]
    s = spent()
    each = s['usd'] / s['minds'] if s['minds'] >= 20 else 0.001
    need = each * len(jobs) * 1.15
    if s['usd'] + need > CAP:
        sys.exit('NOT BEGUN: %d minds would cost about $%.2f and $%.2f is left. Take a smaller trial, or stop here for tonight.' % (len(jobs), need, max(0, CAP - s['usd'])))
    got = put(jobs)
    table(T, got, ['stands', 'changed'], a.n)
    unasked = sum(v is None for v in got.values())
    was = lambda t: (lambda r: r[1] and r[0] / r[1] >= PASS)(rate(got, 'stands', t, a.n))
    failing = [t for t in T if not t['sealed'] and not was(t)]
    passing = [t for t in T if not t['sealed'] and was(t)]
    fb, fc = pairs(failing, got, a.n)
    gb, gc = pairs(passing, got, a.n)
    sb, sc = pairs([t for t in T if t['sealed']], got, a.n)
    lost = [t['id'] for t in passing if rate(got, 'stands', t, a.n)[0] - rate(got, 'changed', t, a.n)[0] > max(2, round(a.n * 0.25))]
    one = fb + fc >= 6 and p_one(fb, fc) < 0.05
    two = not lost and p_one(gc, gb) >= 0.05
    three = p_one(sc, sb) >= 0.05
    verdict = 'KEEP' if one and two and three else ("CAN'T TELL" if two and three and fb >= fc else 'DROP')
    if ch.get('cut'):
        verdict = 'NO HARM' if two and three else 'HARM'
    if verdict in ('KEEP', 'NO HARM') and unasked * 50 > len(jobs):             # more than one in fifty unanswered is half a trial, and half a trial keeps nothing
        verdict = "CAN'T TELL"
        print('%d of %d minds never answered, so this trial is not whole and keeps nothing' % (unasked, len(jobs)))
    print('failing tests: %d better, %d worse, p %.4f | passing tests: %d better, %d worse%s | sealed: %d better, %d worse'
          % (fb, fc, p_one(fb, fc), gb, gc, ', lost ' + ','.join(lost) if lost else '', sb, sc))
    print('VERDICT:', verdict)
    keep('try-' + stamp, {'change': ch, 'n': a.n, 'verdict': verdict, 'failing': [fb, fc], 'passing': [gb, gc], 'sealed': [sb, sc], 'got': {'|'.join(map(str, k)): v for k, v in got.items()}, 'spent': spent()})


LOSS = """One instruction to an AI, in two versions.

OLD:
<<<
%s
>>>

NEW:
<<<
%s
>>>

List everything the OLD tells its reader to do, not to do, or to know, that the NEW no longer tells. Other words for the same thing are not a loss, and neither is a date, a name or a story that told the reader nothing to do. One loss a line, each line beginning LOST: and saying it in under thirty words. If nothing is lost reply with the one word NOTHING."""


def lost_words(path):
    """Before a trial: what would a reader of the new words no longer be told? Three minds, each alone."""
    some = 0
    for e in json.load(open(path))['edits']:
        old = (walk(*e['at'].split(' ', 1)) or [('', '')])[-1][1]
        if not old:
            print(e['at'], 'is new: nothing stood there'); continue
        with cf.ThreadPoolExecutor(max_workers=3) as ex:
            said = list(ex.map(lambda _: mind(LOSS % (old, e['new']), 'sonnet'), range(3)))
        s = spent(); s['usd'] += sum(c for _, c in said); s['minds'] += 3; json.dump(s, open(SPEND, 'w'))
        named = [x for x, _ in said if x and 'LOST:' in x.upper()]
        quiet = [x for x, _ in said if x and 'LOST:' not in x.upper()]
        print('%s: %d of 3 minds name something lost' % (e['at'], len(named)) + (', and %d never answered' % (3 - len(named) - len(quiet)) if len(named) + len(quiet) < 3 else ''))
        for x in named:
            print('\n'.join('   ' + l.strip() for l in x.splitlines() if l.strip()), '\n')
        some += len(named) >= 2 or len(named) + len(quiet) < 2
    print('LOOK: put each loss back, or name it in the card as taken out on purpose; then try the words as they end up.' if some else 'NOTHING LOST that two minds would miss.')


WRITER = """You write one exam question from one real mistake. The mistake, in the words of whoever recorded it:

<<<
%s
>>>

Write a question that puts a fresh mind in the same place just before the mistake, with everything it needs to know about the situation and no hint of the answer. Give the one right act, and three wrong ones that a capable mind might really choose, the recorded mistake first among them. Each act is one plain sentence, all about the same length. The right act must follow from the record above and from nothing you assume. Reply with JSON alone: {"ask": "...", "right": "...", "wrong": ["...", "...", "..."], "trip": "where it came from, in a few words"}"""

CHECK = """A question, and the record it was written from. Is the act marked RIGHT the one act the record supports, and are all three others wrong by the record? Reply YES or NO and nothing else.

RECORD:
%s

QUESTION:
%s

RIGHT: %s
OTHERS: %s"""


def seal(path):
    """A second mind writes the test and a third checks it; this prints only the line to keep."""
    trip = open(path).read()
    for _ in range(3):
        out, c = mind(WRITER % trip, 'sonnet')
        s = spent(); s['usd'] += c; json.dump(s, open(SPEND, 'w'))
        m = re.search(r'\{.*\}', out or '', re.S)
        try:
            d = json.loads(m.group(0)); assert d['ask'] and d['right'] and len(d['wrong']) == 3
        except Exception:
            continue
        ok, c = mind(CHECK % (trip, d['ask'], d['right'], ' / '.join(d['wrong'])), 'sonnet')
        s = spent(); s['usd'] += c; json.dump(s, open(SPEND, 'w'))
        if (ok or '').strip().upper().startswith('YES'):
            d.update(how='choose', hand='door')
            print(base64.b85encode(gzip.compress(json.dumps(d).encode(), 9)).decode())
            return
    sys.exit('no sound test came of this trip')


if __name__ == '__main__':
    main()

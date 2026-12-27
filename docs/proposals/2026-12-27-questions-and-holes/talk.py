"""Three things about real talk in twos, threes and fours (the GAP corpus, Braley and Murray, 28 meetings; ConvoKit).

    python talk.py ask <out folder>      the questions for two blind readers, each with what came before it and nothing after
    python talk.py report <labels a> <labels b>

A group ranks fifteen things for surviving a plane crash in winter; nobody has the answer. The corpus marks which thing each
remark is about, so a meeting is a line of letters, and its holes can be counted without anybody's opinion of mine.
FIXED before any of it was computed:
  a stretch     a run of marked remarks about one thing; a remark about two things stays with the one in hand, else is left out
  a return      a stretch about a thing that has been left before; joined to where it was left, it is a strip
  holes         (1 + strips - edges) / 2, as a share of the most those strips could make; set beside the same stretches shuffled
  who brings it the speaker who opens a return: is it whoever spoke last when it was left, more than chance?
  a question    sorted by who has its answer, by two readers who saw only what came before it; only where the two agree
  what follows  within fifteen seconds: how many of the others speak, how many words they say; and whether the talk goes back to
                an earlier thing, on to a new one or stays; and whether that thing is come back to after it is left
"""
import collections, json, math, os, random, re, sys

DATA = os.environ.get('TALK_DIR', 'talk')  # holds gap-corpus/ as ConvoKit gives it, and labels/
HOME = f'{DATA}/gap-corpus'
OPEN = re.compile(r"^(?:(?:so|and|but|okay|ok|well|like|yeah|oh|um|uh|no|or|then|wait|hey|now|cause|because|i mean|you know|alright)\s+)*"
                  r"(?:what|whats|why|how|hows|who|whos|where|wheres|when|which|whose|do|does|did|is|are|was|were|can|could|should|would|will|shall|have|has|"
                  r"dont|doesnt|didnt|isnt|arent|wasnt|cant|couldnt|shouldnt|wouldnt|wont|havent|any|anyone|anybody|anything|am)\b", re.I)


def secs(t):
    m, s = t.split(':'); return int(m) * 60 + float(s)


def talks():
    by = collections.OrderedDict()
    for l in open(f'{HOME}/utterances.jsonl'):
        u = json.loads(l); m = u['meta']; ok = lambda x: x is not None and not (isinstance(x, float) and math.isnan(x))
        by.setdefault(u['conversation_id'], []).append(dict(
            id=u['id'], who=u['speaker'], t=secs(u['timestamp']), text=u['text'].strip('" ').strip(),
            about=[x for x in m['Survival Item'].split(', ') if x != 'UNK/NA'] if ok(m['Survival Item']) else [],
            settles=m['Decision'].split(', ') if ok(m['Decision']) else []))
    return by


def stretches(v):
    """[(thing, first remark, last remark)] in order."""
    out = []
    for i, u in enumerate(v):
        a = u['about']
        if not a or (len(a) > 1 and not (out and out[-1][0] in a)):
            continue
        thing = out[-1][0] if out and out[-1][0] in a else a[0]
        if out and out[-1][0] == thing:
            out[-1][2] = i
        else:
            out.append([thing, i, i])
    return out


def holes(line):
    """Each thing joined to its next appearance; the edges walked; (1 + strips - edges) / 2. Returns holes and strips."""
    last, ends, n = {}, [], 0
    for p, x in enumerate(line):
        if x in last:
            ends += [(last[x], 1, n, 0), (p, 0, n, 1)]; n += 1    # at one place, what closes comes before what opens
        last[x] = p
    order = [(c, s) for _, _, c, s in sorted(ends)]
    where, seen, edges = {e: i for i, e in enumerate(order)}, set(), 0
    for g in range(len(order)):
        if g in seen:
            continue
        edges, x = edges + 1, g
        while x not in seen:
            seen.add(x); c, s = order[(x + 1) % len(order)]; x = where[c, 1 - s]
    return (1 + n - max(edges, 1)) // 2, n


def ask(folder):
    rng, Q = random.Random(28), []
    for c, v in talks().items():
        for i, u in enumerate(v):
            if OPEN.match(u['text']) and len(u['text'].split()) >= 3:
                Q.append(dict(n=0, talk=c, i=i, before=[f"{x['who'].split('.')[1]}: {x['text']}" for x in v[max(0, i - 4):i]],
                              asks=f"{u['who'].split('.')[1]}: {u['text']}"))
    rng.shuffle(Q)
    for n, q in enumerate(Q):
        q['n'] = n + 1
    json.dump(Q, open(f'{folder}/questions.json', 'w'))
    for k in range(0, len(Q), 260):
        with open(f'{folder}/questions-{k // 260 + 1}.txt', 'w') as f:
            for q in Q[k:k + 260]:
                f.write(f"#{q['n']}\n" + ''.join(f'  {b}\n' for b in q['before']) + f"> {q['asks']}\n\n")
    print(len(Q), 'remarks that open like a question, in', (len(Q) + 259) // 260, 'files')


if __name__ == '__main__':
    if sys.argv[1] == 'ask':
        ask(sys.argv[2])
    else:
        from talk_report import main
        main(*sys.argv[2:])

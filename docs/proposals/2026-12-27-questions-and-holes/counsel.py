"""The counselling talks: which earlier turn is each reply answering, and who has the answer to what the counsellor asks?

    python counsel.py check <AnnoMI-full.csv> <model folder>     one talk, read two ways, to see that they agree
    python counsel.py read  <AnnoMI-full.csv> <model folder>
    python counsel.py ask   <AnnoMI-full.csv> <out folder>       the counsellors' questions, for two blind readers
    python counsel.py report <AnnoMI-full.csv> [<labels a> <labels b>]

keel's job (pool:weft 1364, thread:239), its gate having passed by keel's bar (thread:239.31): 'For each reply, hide one earlier turn at a
time from it, and score how much harder the reply gets to expect. The turn whose loss costs most is the one it was answering. Join the
two and you have a strip.' On AnnoMI: 133 filmed demonstrations of motivational interviewing, marked good or poor by their makers.

FIXED before any of it was read or sorted. keel's own lines are 1 to 3, weft's are the rest.
  the talks       one speaker's lines run together as a turn; turns until 600 words have been said; at least 250 words and five counsellor
                  turns, which gives keel's 100 good and 20 poor. The model reads the 20 poor and 50 of the good, drawn by lot: the poor
                  ones set the precision, and this takes an hour less. Replies of four words or more, once forty words have been said:
                  all the counsellor's, and up to five of the client's in each talk, by lot; the first 32 tokens of each.
  a loss          how much likelier the reply is, given the talk before it, than with one earlier turn hidden from it (from its label and
                  its words, not from what was said between), summed over its tokens; the ten turns before it, one at a time. SmolLM3 3B, no
                  training.
  strangers       for one reply in four, a reply by the same role from another talk (on the same subject where there is one), as near in
                  length as can be, is put in its place and every turn hidden from it in the same way.
  a strip         joins a reply to the turn whose loss costs it most, if that beats 95 in 100 of the strangers' greatest losses, for the
                  same role and the same third of length
  1, DECIDES      the share of the counsellor's replies joined to something the client said before their last turn is higher in good talks.
                  HOLDS if the difference, talks resampled, is clear of nought. SUNK too if it sorts good from poor no better than counting
                  words does (keel's count: 75 pairs in 100)
  2               the client's replies are joined to the counsellor's turns more often in the poor talks
  3               complex reflections are joined as surely as simple ones
  4               poor counsellors ask more questions that they already have the answer to: the share of A among real questions, all of the
                  poor talks' questions against 300 drawn from the good, sorted by two readers who see neither the marks nor the purpose
  beside 1        the same with more give in it: what it costs a reply to have everything the client said before their last turn hidden at
                  once; what it costs to hide the last turn; and what it costs to hide the counsellor's own earlier turns
  the counts      keel's (files:who-brings-it-back), and the one that did better in the classroom: how much of what the other said in
                  their last turn, and before it, comes back in the reply, numbers kept, little words left out
"""
import collections, csv, hashlib, json, os, random, re, sys, time
import numpy as np

DATA = os.environ.get('TALK_DIR', 'talk')
HEAD, NAME, CUT, BACK = 'A counselling session.\n\n', dict(therapist='Counsellor', client='Client'), 32, 10


def talks(path):
    """{id: dict(good, topic, turns=[dict(who, text, marks)])}"""
    T, seen, out = collections.OrderedDict(), set(), collections.OrderedDict()
    for r in csv.DictReader(open(path, encoding='utf8')):
        k = (r['transcript_id'], int(r['utterance_id']))
        if k not in seen:                                                    # some talks were marked by several people: the first is kept
            seen.add(k); T.setdefault(r['transcript_id'], []).append(r)
    for i, v in T.items():
        v.sort(key=lambda r: int(r['utterance_id'])); turns, n = [], 0
        for r in v:
            if n >= 600:
                break
            t = re.sub(r'\s+', ' ', r['utterance_text']).strip(); n += len(t.split())
            m = dict(asks=r['question_exists'] == 'True', reflects=r['reflection_subtype'] if r['reflection_exists'] == 'True' else None)
            if turns and turns[-1]['who'] == r['interlocutor']:
                turns[-1]['text'] += ' ' + t; turns[-1]['marks'].append(m)
            else:
                turns.append(dict(who=r['interlocutor'], text=t, marks=[m]))
        if n >= 250 and sum(t['who'] == 'therapist' for t in turns) >= 5:
            out[i] = dict(good=v[0]['mi_quality'] == 'high', topic=v[0]['topic'].strip().lower(), turns=turns)
    return out


def replies(turns):
    said, out = 0, []
    for r, t in enumerate(turns):
        n = len(t['text'].split())
        if n >= 4 and said >= 40:
            out.append(r)
        said += n
    return out


class Reader:
    def __init__(self, path):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_grad_enabled(False); self.torch, self.tok = torch, AutoTokenizer.from_pretrained(path)
        self.net = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).eval()
        self.enc = lambda t: self.tok.encode(t, add_special_tokens=False)

    def lay(self, turns):
        """Token ids of the talk, and where each turn stands."""
        ids, at = self.enc(HEAD), []
        for t in turns:
            a = len(ids); label, text = self.enc(NAME[t['who']] + ':'), self.enc(' ' + t['text'])
            ids += label + text + self.enc('\n'); at.append((a, len(ids), label, text))
        return ids, at

    def open(self, ids):
        from transformers import DynamicCache
        c = DynamicCache(config=self.net.config); self.net.model(input_ids=self.torch.tensor([ids]), past_key_values=c, use_cache=True); return c

    def score(self, cache, P, jobs, most=300):
        """jobs: (start, label, text, hidden spans). Every job is laid end to end in one row that shares the talk behind it, each seeing only what
        came before its own start, less what is hidden, and itself. Returns the summed log-probability of each text."""
        torch, out, k = self.torch, [], 0
        while k < len(jobs):
            B, T = [], 0
            while k < len(jobs) and (not B or T + len(jobs[k][1]) + len(jobs[k][2]) <= most):
                B.append(jobs[k]); T += len(jobs[k][1]) + len(jobs[k][2]); k += 1
            low = torch.finfo(torch.bfloat16).min; m = torch.full((1, 1, T, P + T), low, dtype=torch.bfloat16); ids, pos, x, at = [], [], 0, []
            for s, label, text, hide in B:
                n = len(label) + len(text); m[0, 0, x:x + n, :s] = 0
                for a, b in hide:
                    m[0, 0, x:x + n, a:b] = low
                m[0, 0, x:x + n, P + x:P + x + n] = torch.triu(torch.full((n, n), low, dtype=torch.bfloat16), 1)
                ids += label + text; pos += range(s, s + n); at.append((x + len(label) - 1, text)); x += n
            H = self.net.model(input_ids=torch.tensor([ids]), position_ids=torch.tensor([pos]), past_key_values=cache, use_cache=True, attention_mask={'full_attention': m}).last_hidden_state[0]
            cache.crop(-T)                                                  # leaves the talk alone in the cache
            where, want = [y + i for y, t in at for i in range(len(t))], torch.tensor([w for _, t in at for w in t])
            lp = torch.cat([torch.log_softmax(self.net.lm_head(H[where[c:c + 512]]).float(), -1).gather(1, want[c:c + 512, None])[:, 0] for c in range(0, len(where), 512)])
            c = 0
            for _, t in at:
                out.append(lp[c:c + len(t)].sum().item()); c += len(t)
        return np.array(out, np.float32)


def ways(at, turns, r):
    """What is hidden, a row at a time: nothing; each of the ten turns before, the nearest first; all that the other said before their last turn;
    all that the reply's own side said. None where there is no such turn."""
    who = turns[r]['who']; span = lambda js: [at[j][:2] for j in js] or None
    return [[]] + [span([r - d]) if r >= d else None for d in range(1, BACK + 1)] + [span([j for j in range(r - 1) if turns[j]['who'] != who]), span([j for j in range(r) if turns[j]['who'] == who])]


def chosen(T):
    """{talk: replies the model reads}: every poor talk and fifty good; all the counsellor's replies and up to five of the client's."""
    rng = random.Random(50); good = rng.sample([i for i in T if T[i]['good']], 50); out = {}
    for i in T:
        if not T[i]['good'] or i in good:
            rs = replies(T[i]['turns']); c = [r for r in rs if T[i]['turns'][r]['who'] == 'client']
            out[i] = sorted([r for r in rs if r not in c] + rng.sample(c, min(5, len(c))))
    return out


def strangers(R, T, C):
    """{(talk, reply): the text ids that stand in}, for one reply in four."""
    rng, pool, out = random.Random(239), collections.defaultdict(list), {}
    for i, t in T.items():
        for r in replies(t['turns']):
            pool[t['turns'][r]['who']].append((i, t['topic'], R.enc(' ' + t['turns'][r]['text'])[:CUT]))
    for i, rs in C.items():
        t = T[i]
        for r in rs:
            if rng.random() < 1 / 4:
                n = len(R.enc(' ' + t['turns'][r]['text'])[:CUT]); P = [p for p in pool[t['turns'][r]['who']] if p[0] != i]
                P = [p for p in P if p[1] == t['topic']] if sum(p[1] == t['topic'] for p in P) >= 20 else P
                out[i, r] = min(P, key=lambda p: (abs(len(p[2]) - n), rng.random()))[2]
    return out


def read(path, model):
    R, T, out, t0, n = Reader(model), talks(path), {}, time.time(), 0
    C = chosen(T); S, order = strangers(R, T, C), list(C); random.Random(1364).shuffle(order)
    print(len(C), 'talks,', sum(map(len, C.values())), 'replies,', len(S), 'strangers; definitions sha256', hashlib.sha256(__doc__.encode()).hexdigest()[:16], flush=True)
    for k, i in enumerate(order):
        turns = T[i]['turns']; ids, at = R.lay(turns); cache, jobs, put = R.open(ids), [], []
        for r in C[i]:
            for kind, text in (('own', at[r][3][:CUT]), ('stranger', S.get((i, r)))):
                if text:
                    W = ways(at, turns, r); key = f'{i}|{r}|{kind}'; out[key] = np.full(len(W) + 1, np.nan, np.float32); out[key][0] = len(text)
                    for w, h in enumerate(W):
                        if h is not None:
                            jobs.append((at[r][0], at[r][2], text, h)); put.append((key, w + 1))
        for (key, w), v in zip(put, R.score(cache, len(ids), jobs)):
            out[key][w] = v
        n += sum(len(j[1]) + len(j[2]) for j in jobs)
        if k % 5 == 4 or k == len(order) - 1:
            np.savez(f'{DATA}/counsel.npz', fixed=hashlib.sha256(__doc__.encode()).hexdigest(), **out); print(f'  {k + 1} talks, {n} tokens in {time.time() - t0:.0f}s', flush=True)
    print('all read')


def check(path, model):
    import torch
    R, T = Reader(model), talks(path); i = sorted(T, key=lambda i: len(T[i]['turns']))[len(T) // 2]; turns = T[i]['turns']; ids, at = R.lay(turns); rs = replies(turns)[-2:]
    P, t0 = len(ids), time.time(); cache = R.open(ids); jobs = [(at[r][0], at[r][2], at[r][3][:CUT], h) for r in rs for h in ways(at, turns, r) if h is not None]
    fast = R.score(cache, P, jobs); t1 = time.time(); slow = []
    for s, label, text, hide in jobs[::4]:                                                                # the plain way: the talk up to there, read afresh, a row at a time
        seq = ids[:s] + label + text; n = len(seq); low = torch.finfo(torch.bfloat16).min; m = torch.triu(torch.full((n, n), low, dtype=torch.bfloat16), 1)
        for a, b in hide:
            m[s:, a:b] = low
        H = R.net.model(input_ids=torch.tensor([seq]), attention_mask={'full_attention': m[None, None]}, use_cache=False).last_hidden_state[0]
        slow.append(torch.log_softmax(R.net.lm_head(H[s + len(label) - 1:n - 1]).float(), -1).gather(1, torch.tensor(text)[:, None]).sum().item())
    f = fast[::4]; d = f - np.array(slow)
    print(f'{len(jobs)} rows laid end to end: {sum(len(j[1]) + len(j[2]) for j in jobs) / (t1 - t0):.0f} tokens a second; against the plain way: mean difference {d.mean():+.3f}, largest {np.abs(d).max():.3f} nats a reply; correlation {np.corrcoef(f, slow)[0, 1]:.5f}')


def ask(path, folder):
    T, rng = talks(path), random.Random(300)
    Q = {g: [(i, r) for i, t in T.items() if t['good'] == g for r, u in enumerate(t['turns']) if r and u['who'] == 'therapist' and any(m['asks'] for m in u['marks']) and '?' in u['text']] for g in (True, False)}
    pick = Q[False] + rng.sample(Q[True], min(300, len(Q[True]))); rng.shuffle(pick); json.dump(pick, open(f'{folder}/counsel-ids.json', 'w')); cut = lambda s, n: s if len(s.split()) <= n else '… ' + ' '.join(s.split()[-n:])
    with open(f'{folder}/counsel-questions.txt', 'w') as f:
        f.write('\n\n'.join(f"#{n}\n  Client: {cut(T[i]['turns'][r - 1]['text'], 40)}\n> Counsellor: {cut(T[i]['turns'][r]['text'], 70)}" for n, (i, r) in enumerate(pick, 1)) + '\n')
    print({('good' if g else 'poor'): len(v) for g, v in Q.items()}, 'turns that ask;', len(pick), 'drawn')


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        from counsel_report import main
        main(*sys.argv[2:])
    else:
        dict(read=read, check=check, ask=ask)[sys.argv[1]](*sys.argv[2:])

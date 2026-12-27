"""The classroom: can a small model hear a teacher build on a child, and which kind of question goes with it?

    python classroom.py score <uptake_data.csv> <model folder>
    python classroom.py ask <uptake_data.csv> <out folder>       the questions, for two blind readers
    python classroom.py report <uptake_data.csv> [<labels a> <labels b>]

keel's gate (pool:weft 1364, thread:239) and David's kinds of question, on Demszky and others' 2,246 exchanges from American fourth-
and fifth-grade maths lessons: a child's line, the teacher's next line, and three of thirteen experts on how far the teacher built on
what the child had just said. 1,998 of them carry that rating ('uptake').

FIXED before anything was scored or sorted:
  the reading     'A fourth-grade maths lesson.' / 'Child: ...' / 'Teacher: ...', in SmolLM3 3B; the teacher's first 96 tokens at most
  heard           how much easier the teacher's line is to expect after this child's line than after two other children's (their mean):
                  from other classrooms, as near as can be in length; summed over the line. This one decides it (keel's design).
  beside it       the same a token; and against the child's line hidden, the lesson and nothing else before the teacher
  the counts      keel's: the share of the teacher's meaning-words that were the child's. The paper's: the share of the child's words the
                  teacher says again, less stop words, numbers kept, stemmed; which got 0.52 there and is the harder bar
  the gate        by rank (Spearman) against the experts' rating: PASSES if it beats the count, the interval of the difference clear of
                  nought, and if where no word is shared its own interval is clear of 0.1. Said for each count. Classrooms resampled.
  allowing for    the length of the two lines, because a longer reply is rated higher and every one of these grows with length
  the kinds       480 teacher's lines of sixty words or fewer with a question mark, drawn by lot; the last real question in each,
                  sorted by who has the answer by two readers who see neither ratings nor purpose; only where they agree
  David's         is a question only the child can answer rated higher than one the teacher has the answer to? HOLDS if the difference is
                  clear of nought with the length of the teacher's line allowed for. The other kinds are told and not tested.
"""
import csv, hashlib, json, os, random, re, sys, time
import numpy as np

DATA = os.environ.get('TALK_DIR', 'talk')
HEAD = 'A fourth-grade maths lesson.\n\n'


def rows(path):
    R = [r for r in csv.DictReader(open(path, encoding='utf8')) if r['uptake_zscore'] not in ('', 'None', 'nan')]
    for r in R:
        r['id'] = f"{r['obs_id']}#{r['exchange_idx']}"; r['up'] = float(r['uptake_zscore'])
        r['S'], r['T'] = (re.sub(r'\s+', ' ', r[k]).strip() for k in ('student_text', 'teacher_text'))
    return R


def score(path, model):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_grad_enabled(False)
    R, tok = rows(path), AutoTokenizer.from_pretrained(model)
    net = AutoModelForCausalLM.from_pretrained(model, dtype=torch.bfloat16).eval()
    enc = lambda t: tok.encode(t, add_special_tokens=False)
    size, rng, jobs = [len(enc(r['S'])) for r in R], random.Random(239), []
    for i, r in enumerate(R):
        near = sorted((j for j in range(len(R)) if R[j]['obs_id'] != r['obs_id'] and R[j]['S'] != r['S']), key=lambda j: (abs(size[j] - size[i]), rng.random()))[:2]
        t = enc(' ' + r['T'])[:96]
        for w, s in (('own', r['S']), ('other1', R[near[0]]['S']), ('other2', R[near[1]]['S']), ('hidden', None)):
            jobs.append((r['id'], w, enc(HEAD + (f'Child: {s}\n' if s else '') + 'Teacher:'), t))
    jobs.sort(key=lambda j: len(j[2]) + len(j[3]))
    print(len(jobs), 'readings,', sum(len(j[2]) + len(j[3]) for j in jobs), 'tokens; definitions sha256', hashlib.sha256(__doc__.encode()).hexdigest()[:16], flush=True)
    out, t0, k = {}, time.time(), 0
    while k < len(jobs):
        longest = len(jobs[min(len(jobs) - 1, k + 63)][2]) + len(jobs[min(len(jobs) - 1, k + 63)][3])
        B = jobs[k:k + max(8, min(64, 3000 // longest))]; T = max(len(p) + len(t) for _, _, p, t in B)
        ids = torch.full((len(B), T), tok.eos_token_id)
        for b, (_, _, p, t) in enumerate(B):
            ids[b, :len(p) + len(t)] = torch.tensor(p + t)                             # pads come after, so no token sees them
        H = net.model(input_ids=ids, use_cache=False).last_hidden_state
        at = [(b, x) for b, (_, _, p, t) in enumerate(B) for x in range(len(p) - 1, len(p) + len(t) - 1)]
        h, want = H[[a for a, _ in at], [x for _, x in at]], torch.tensor([y for _, _, _, t in B for y in t])
        lp = torch.cat([torch.log_softmax(net.lm_head(h[c:c + 512]).float(), -1).gather(1, want[c:c + 512, None])[:, 0] for c in range(0, len(h), 512)])
        c = 0
        for i, w, _, t in B:
            out[f'{i}|{w}'] = lp[c:c + len(t)].numpy(); c += len(t)
        if (k // 1000) != ((k + len(B)) // 1000):
            print(f'  {k + len(B)} in {time.time() - t0:.0f}s', flush=True)
        k += len(B)
    np.savez(f'{DATA}/classroom.npz', fixed=hashlib.sha256(__doc__.encode()).hexdigest(), **out)
    print(f'scored in {time.time() - t0:.0f}s')


def ask(path, folder):
    pool = [r for r in rows(path) if '?' in r['T'] and len(r['T'].split()) <= 60]
    pick = random.Random(480).sample(pool, 480)
    json.dump([r['id'] for r in pick], open(f'{folder}/classroom-ids.json', 'w'))
    for k in range(0, 480, 240):
        with open(f'{folder}/classroom-{k // 240 + 1}.txt', 'w') as f:
            f.write('\n\n'.join(f"#{k + n + 1}\n  Child: {r['S']}\n> Teacher: {r['T']}" for n, r in enumerate(pick[k:k + 240])) + '\n')
    print(len(pool), 'lines with a question, 480 drawn')


if __name__ == '__main__':
    if sys.argv[1] == 'report':
        from classroom_report import main
        main(*sys.argv[2:])
    else:
        dict(score=score, ask=ask)[sys.argv[1]](*sys.argv[2:])

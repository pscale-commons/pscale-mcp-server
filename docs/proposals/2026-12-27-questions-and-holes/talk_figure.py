"""What a question does, by who has the answer.  python talk_figure.py <labels a> <labels b> <out.png>"""
import json, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from talk import DATA, talks
from talk_report import cell, follow

INK, SOFT, GRID, BLUE, PALE = '#191919', '#666666', '#bdbdbd', '#257de0', '#b6d5f8'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
Q = json.load(open(f'{DATA}/labels/questions.json')); A, B = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
n = [str(q['n']) for q in Q]; rows = follow(talks(), Q, [A[k] for k in n], [B[k] for k in n])
KINDS = [('A', 'The asker has it', '“Who’d ever need that?”'), ('Y', 'Only you have it', '“What did you put for three?”'),
         ('F', 'Somebody may know it', '“What’s steel wool?”'), ('W', 'Nobody here has it', '“Should the map go first?”')]
COLS = [('talk stays on the thing in hand', 'stays on the\nsame thing', 'A'), ('talk goes on to a new thing', 'goes on to\nsomething new', ''), ('something is agreed', 'something\nis agreed', '')]
fig = plt.figure(figsize=(7.2, 6.9), dpi=200)
fig.text(.04, .965, 'Who has the answer hardly shows in what comes next', fontsize=14.6, weight='bold', va='top')
fig.text(.04, .922, 'What happens within fifteen seconds of a question, in 28 real meetings of two to four people.\n'
         'They had to agree how to survive a plane crash, and none of them knew the answer.', fontsize=9, color=SOFT, va='top', linespacing=1.45)
for j, (_, head, _) in enumerate(COLS):
    fig.text(.365 + j * .213, .828, head, fontsize=9.8, weight='bold', va='top', linespacing=1.3)
for i, (k, name, eg) in enumerate(KINDS):
    y = .672 - i * .143
    fig.text(.04, y + .045, name, fontsize=11, weight='bold', va='center')
    fig.text(.04, y + .013, eg, fontsize=8.8, color=SOFT, va='center')
    fig.text(.04, y - .014, f'{sum(r["kind"] == k for r in rows)} questions', fontsize=8.2, color=SOFT, va='center')
    for j, (key, _, mark) in enumerate(COLS):
        m, lo, hi = cell(rows, k, key)
        ax = fig.add_axes([.365 + j * .213, y - .018, .20, .066]); ax.set_xlim(0, .98); ax.set_ylim(-.8, .8); ax.axis('off'); ax.axvline(0, color=GRID, lw=1)
        ax.barh(0, m, height=.95, color=BLUE if k == mark else PALE, zorder=2); ax.plot([lo, hi], [0, 0], color=INK, lw=1, zorder=3)
        ax.text(hi + .03, 0, f'{m:.0%}', va='center', fontsize=10.2, weight='bold' if k == mark else 'normal')
fig.text(.04, .083, 'The dark bar is the one difference that holds up when tested. The 52% doesn’t: 42% of those questions are\n'
         'proposals, which are what gets agreed, and without them it’s 32%. They also come later in a meeting.', fontsize=9, linespacing=1.4)
fig.text(.04, .016, 'The GAP corpus, its topics and agreements marked by other people. The questions were sorted by two AI readers working apart,\n'
         'who saw only what came before each one and agreed on 96%. The examples are made up. Thin lines are 95% intervals.', fontsize=7.2, color=SOFT, linespacing=1.45)
fig.savefig(sys.argv[3], facecolor='white')

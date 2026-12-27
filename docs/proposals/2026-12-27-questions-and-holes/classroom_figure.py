"""Who has the answer when a teacher asks, and whether it goes with listening.  python classroom_figure.py <uptake_data.csv> <labels a> <labels b> <out.png>"""
import json, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from classroom import DATA, rows
from classroom_report import boot

INK, SOFT, GRID, BLUE, PALE = '#191919', '#666666', '#bdbdbd', '#257de0', '#b6d5f8'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
at = {r['id']: r for r in rows(sys.argv[1])}; ids = json.load(open(f'{DATA}/labels/classroom-ids.json')); A, B = json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
Q = [(A[str(n)], at[i]) for n, i in enumerate(ids, 1) if A[str(n)] == B[str(n)] != 'N']; room = [r['obs_id'] for _, r in Q]
kind, high = np.array([k for k, _ in Q]), np.array([r['uptake_majority'] == '2.0' for _, r in Q])
ROWS = [('A', 'The teacher has it', '“What’s six times seven?”'), ('Y', 'Only the child has it', '“How did you get that?”'),
        ('F', 'Somebody may know it', '“Whose turn is it?”'), ('W', 'Nobody has it', '“Is maths found, or made up?”')]
fig = plt.figure(figsize=(6, 6.3), dpi=240)
fig.text(.05, .965, 'When a teacher asks', fontsize=17, weight='bold', va='top')
fig.text(.05, .905, f'{len(Q)} questions from American fourth- and fifth-grade maths\nlessons, by who has the answer.', fontsize=9.8, color=SOFT, va='top', linespacing=1.45)
for x, head in ((.44, 'how many of\nthe questions'), (.72, 'the teacher built on\nwhat the child said')):
    fig.text(x, .80, head, fontsize=9.6, weight='bold', va='top', linespacing=1.3)
for i, (k, name, eg) in enumerate(ROWS):
    y, m = .655 - i * .135, kind == k
    fig.text(.05, y + .022, name, fontsize=11.2, weight='bold', va='center'); fig.text(.05, y - .014, eg, fontsize=8.8, color=SOFT, va='center')
    for x, wide, val, on in ((.44, .16, boot(lambda j: m[j].mean(), room), True), (.72, .17, boot(lambda j: high[m][j].mean(), [r for r, t in zip(room, m) if t]) if m.sum() >= 50 else None, False)):
        ax = fig.add_axes([x, y - .03, wide, .066]); ax.set_xlim(0, 1); ax.set_ylim(-.8, .8); ax.axis('off'); ax.axvline(0, color=GRID, lw=1.2)
        if val is None:
            ax.text(.04, 0, 'too few to say' if m.any() else 'none to ask about', fontsize=8.6, color=SOFT, va='center'); continue
        v, lo, hi = val; ax.barh(0, v, height=.95, color=BLUE if on else PALE, zorder=2)
        if m.any():
            ax.plot([lo, hi], [0, 0], color=INK, lw=1, zorder=3)
        ax.text(max(hi, v) + .05, 0, f'{v:.0%}' if m.any() else 'not one', va='center', fontsize=10.6, weight='bold' if on else 'normal', clip_on=False)
fig.text(.05, .105, 'Who has the answer makes no difference that shows in how well the\nteacher listened, by the maths teachers who rated each reply.', fontsize=9.4, va='bottom', linespacing=1.4)
fig.text(.05, .022, 'Data: Demszky and others, 2021; the share rated ‘high’ by most of three raters. The questions were sorted by\ntwo different Claude models, working apart, who agreed on 90%. The examples are made up.', fontsize=7.2, color=SOFT, va='bottom', linespacing=1.45)
fig.savefig(sys.argv[4], facecolor='white')
print({k: (int((kind == k).sum()), round(float((kind == k).mean()), 3), round(float(high[kind == k].mean()), 3) if (kind == k).any() else None) for k in 'AYFW'})

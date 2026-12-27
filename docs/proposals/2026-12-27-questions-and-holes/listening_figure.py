"""Which child was the teacher answering?  python listening_figure.py <uptake_data.csv> <out.png>"""
import sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from classroom import DATA, rows
from classroom_report import boot, right

INK, SOFT, GRID, BLUE, PALE = '#191919', '#666666', '#bdbdbd', '#257de0', '#b6d5f8'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
R, z = rows(sys.argv[1]), np.load(f'{DATA}/classroom.npz'); ok = right(*[[z[f"{r['id']}|{w}"] for r in R] for w in ('own', 'other1', 'other2')])
maj = np.array([r['uptake_majority'] for r in R])
fig = plt.figure(figsize=(6, 5.3), dpi=240)
fig.text(.05, .955, 'When a teacher has listened, you can\ntell which child they’re answering', fontsize=14.6, weight='bold', va='top', linespacing=1.3)
fig.text(.05, .815, 'A small AI model gets the teacher’s reply and three children’s lines,\nand picks the line it fits best. How often it picks the right child:', fontsize=9.6, color=SOFT, va='top', linespacing=1.45)
ax = fig.add_axes([.38, .19, .54, .45]); ax.set_xlim(0, 1); ax.set_ylim(2.6, -.6); ax.axis('off')
for i, (k, name) in enumerate((('2.0', 'Rated high'), ('1.0', 'Middling'), ('0.0', 'Rated low'))):
    m = maj == k; v, lo, hi = boot(lambda j: ok[m][j].mean(), [r['obs_id'] for r, t in zip(R, m) if t])
    ax.barh(i, v, height=.6, color=BLUE if k == '2.0' else PALE, zorder=2); ax.plot([lo, hi], [i, i], color=INK, lw=1, zorder=3)
    ax.text(hi + .025, i, f'{v:.0%}', va='center', fontsize=13, weight='bold' if k == '2.0' else 'normal')
    y = .19 + .45 * (2.6 - i) / 3.2
    fig.text(.05, y + .022, name, fontsize=11.6, weight='bold', va='center'); fig.text(.05, y - .02, f'{m.sum()} replies', fontsize=9, color=SOFT, va='center')
ax.plot([1 / 3] * 2, [-.55, 2.5], color=INK, lw=1.2, ls=(0, (3, 2)), zorder=4); fig.text(.38 + .54 / 3, .185, 'guessing, 33%', fontsize=8.8, ha='center', va='top')
fig.text(.05, .03, 'Rated by experts in teaching maths, on how far the reply built on what the child had just said, in American\nfourth- and fifth-grade lessons (Demszky and others, 2021). The model is SmolLM3 3B, untrained for this.', fontsize=7.2, color=SOFT, va='bottom', linespacing=1.45)
fig.savefig(sys.argv[2], facecolor='white')

"""thread:236 pilot - the picture.  python figure.py <model folder> <stem> <out.png>"""
import json, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from transformers import AutoTokenizer
from analyse import Arm
from corpus import ROOT
path, stem, out = sys.argv[1:]
arm = Arm(json.load(open(f'{ROOT}/data/manifest.json')), 'primed', stem, AutoTokenizer.from_pretrained(path))
INK, SOFT, GRID, BLUE, ORANGE = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK})

def cells(o, k):
    R = np.stack([arm.spots(q, o, k) for q in range(arm.n)])
    return R.mean(0), R.std(0, ddof=1) / arm.n ** .5

fig, axes = plt.subplots(2, 1, figsize=(7.2, 9.2), dpi=200)
fig.subplots_adjust(left=.09, right=.97, top=.835, bottom=.105, hspace=.36)
fig.text(.03, .972, 'The rhyme lights up just before it’s needed,', fontsize=15.5, weight='bold', va='top')
fig.text(.03, .946, 'and is gone by the end of the line', fontsize=15.5, weight='bold', va='top')
fig.text(.03, .912, 'How strongly a small open model (SmolLM3 3B) lights each rhyme’s words as it reads. The peak is\n'
         'the word before the rhyme. Average of 20 quatrains, each after two others in the same scheme.',
         fontsize=9.3, color=SOFT, va='top', linespacing=1.45)
step, wide = 1.0, 8.6
for ax, o, sub in zip(axes, ('ABAB', 'ABBA'), ('ABAB', 'ABBA: the same four lines, with 3 and 4 swapped')):
    ax.set_title(sub, loc='left', fontsize=11.5, weight='bold', pad=10)
    for y in (0, .5, 1, 1.5):
        ax.axhline(y, color=GRID if y else '#bdbdbd', lw=1, zorder=0)
    X, M, S = [], [], []
    for n, k in enumerate((2, 3, 4)):
        m, s = cells(o, k); X.append(np.arange(7) * step + n * wide); M.append(m); S.append(s)
        ax.axvline(X[-1][-1], color='#bdbdbd', lw=1, zorder=0, ymax=.93)
        ax.text(X[-1][-1], 1.78, 'line end', ha='center', va='bottom', fontsize=8.5, color=SOFT)
        fam = o[k - 1]
        ax.text((X[-1][0] + X[-1][-1]) / 2, -.46, f'reading line {k}', ha='center', va='top', fontsize=10)
        ax.text((X[-1][0] + X[-1][-1]) / 2, -.60, f'it ends on the {fam} rhyme', ha='center', va='top', fontsize=8.8, color=SOFT)
    for i, c in enumerate((BLUE, ORANGE)):
        for n in range(3):
            ax.fill_between(X[n], M[n][:, i] - S[n][:, i], M[n][:, i] + S[n][:, i], color=c, alpha=.16, lw=0, zorder=1)
            ax.plot(X[n], M[n][:, i], color=c, lw=2, solid_capstyle='round', solid_joinstyle='round', zorder=3)
            ax.plot(X[n][-1], M[n][-1, i], 'o', color=c, ms=8, mec='white', mew=1.6, zorder=4)
    first, second = (1, 0), (2, 1)
    a_line, b_line = (1, 2) if o == 'ABAB' else (2, 1)
    for i, n, name in ((0, a_line, 'A'), (1, b_line, 'B')):
        j = int(M[n][:, i].argmax())
        ax.annotate(f'{name} rhyme  +{M[n][j, i]:.2f}', (X[n][j], M[n][j, i]), xytext=(-12, -2), textcoords='offset points',
                    ha='right', va='center', fontsize=10.2, bbox=dict(facecolor='white', edgecolor='none', pad=1.5), zorder=5)
    other = 1 if o == 'ABAB' else 0
    ax.annotate(f'{"AB"[other]} is still owed here,\nand isn’t lit', (X[1][4], M[1][4, other]), xytext=(X[1][1] - .2, -.33),
                fontsize=8.8, color=SOFT, ha='center', va='center', arrowprops=dict(arrowstyle='-', color='#9a9a9a', lw=.9, shrinkB=4))
    ax.set_ylim(-.4, 1.9); ax.set_xlim(-.5, X[-1][-1] + .8)
    ax.set_yticks([0, .5, 1, 1.5]); ax.set_yticklabels(['0', '0.5', '1.0', '1.5'], color=SOFT, fontsize=9); ax.set_xticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
fig.text(.03, .016, 'Logit lens, layers 18 to 32, in logits: words that rhyme less words as common, less the same line read after unrhymed lines.\n'
         'Shaded bands are ±1 standard error. Dots mark the line-ends, where a rhyme being held would have to show.',
         fontsize=8, color=SOFT, linespacing=1.4)
fig.savefig(out, facecolor='white')

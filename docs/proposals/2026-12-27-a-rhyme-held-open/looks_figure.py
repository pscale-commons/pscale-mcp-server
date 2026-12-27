"""thread:236.13 - the picture.  python looks_figure.py <out.png>"""
import sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from looks import CUTS, DUE, at_q, texts
from looks_report import boot, holes, readings

INK, SOFT, GRID, BLUE, ORANGE = '#191919', '#666666', '#bdbdbd', '#257de0', '#f47230'
FIVE, POEM = [(26, 1), (26, 3), (26, 8), (27, 0), (27, 1)], ('tenny', 6)  # the heads found in both sets; a typical poem
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
S, T = at_q(), texts()
pull = lambda s: np.mean([s[l, h] for l, h in FIVE], 0)
fig = plt.figure(figsize=(7.2, 10.4), dpi=200)
fig.text(.04, .977, 'It doesn’t carry the rhyme. It looks back for it.', fontsize=15.5, weight='bold', va='top')
fig.text(.04, .949, 'A small open model (SmolLM3 3B) reading verse. Each line runs from a rhyme about to fall due\n'
         'to the words that five of its 576 attention heads look back at: the thicker, the harder the look.',
         fontsize=9.3, color=SOFT, va='top', linespacing=1.45)

for o, y0, name in (('ABAB', .715, 'ABAB'), ('ABBA', .505, 'ABBA')):
    ax = fig.add_axes([.04, y0, .93, .165]); ax.set_xlim(0, 100); ax.set_ylim(4.62, .2); ax.axis('off')
    lines = next(t for t in T if (t['set'], t['q'], t['order']) == (*POEM, o))['lines']
    got = [holes(int(np.argmax(pull(S[s, q, o, 3])[:2])) + 1, int(np.argmax(pull(S[s, q, o, 4])[:3])) + 1) for s in ('brief', 'tenny') for q in range(20)]
    crossed = o == 'ABAB'
    ax.text(0, .3, f'{name}: ' + ('the looks cross, which makes a hole' if crossed else 'the looks nest, and there is no hole'), fontsize=11.5, weight='bold')
    for i, line in enumerate(lines, 1):
        ax.text(2, i, line, fontsize=11.3, va='center')
        ax.text(53.4, i, o[i - 1], fontsize=10.5, va='center', ha='center', color=SOFT)
        ax.plot(56, i, 'o', color=BLUE if o[i - 1] == 'A' else ORANGE, ms=8, mec='white', mew=1.4, zorder=5)
    for k in (3, 4):
        share = pull(S[(*POEM, o, k)])
        for j in range(1, k):
            if share[j - 1] < .02:
                continue
            a = np.linspace(-np.pi / 2, np.pi / 2, 60)
            due = j == DUE[o, k]
            ax.plot(57 + 5.6 * (k - j) * np.cos(a), (k + j) / 2 + (k - j) / 2 * np.sin(a), lw=9 * share[j - 1], solid_capstyle='round',
                    color=(BLUE if o[k - 1] == 'A' else ORANGE) if due else GRID, zorder=3 if due else 2, alpha=.95)
    n = sum(g == (1 if crossed else 0) for g in got)
    ax.text(78, 2.2, f'{n} of 40', fontsize=17, weight='bold', va='center')
    ax.text(78, 3.05, 'poems, read this\nway round, ' + ('cross' if crossed else 'don’t cross'), fontsize=9.3, color=SOFT, va='center', linespacing=1.35)

rows, top, band, p = readings()
hid = CUTS.index('hidden'); left = lambda c: lambda i: (top[i][:, :, c, 0].mean() - top[i][:, :, hid, 0].mean()) / (top[i][:, :, 0, 0].mean() - top[i][:, :, hid, 0].mean())
show = [('nothing', 'none'), ('its look at the other open word', 'Q, every head: other word'), ('as many other heads, picked at random', 'Q, as many other heads'),
        ('its look at the word it must answer', 'Q, scheme heads'), ('that same look, in all 576 heads', 'Q, every head'),
        ('everything between that might carry it', 'only the line may look')]
ax = fig.add_axes([.455, .075, .49, .325]); ax.set_ylim(len(show) - .4, -.6); ax.set_xlim(0, 1.18); ax.axis('off')
fig.text(.04, .455, 'Block that one look, and the rhyme goes dark', fontsize=11.5, weight='bold', va='bottom')
fig.text(.443, .412, 'What is blocked', fontsize=8.8, color=SOFT, ha='right', va='center')
fig.text(.458, .412, 'How much is left', fontsize=8.8, color=SOFT, va='center')
ax.axvline(0, color=GRID, lw=1)
for i, (label, c) in enumerate(show):
    m, lo, hi = boot(left(CUTS.index(c)), 40, 4000)
    w = max(m, 0)
    ax.barh(i, w, height=.56, color=BLUE, zorder=2)
    if hi - lo > .005 and hi > 0:
        ax.plot([max(lo, 0), hi], [i, i], color=INK, lw=1, zorder=4)
    ax.text(max(w, hi) + .02, i, 'none' if m < .005 else f'{m:.0%}', va='center', fontsize=10.5)
    ax.text(-.024, i, label, ha='right', va='center', fontsize=9.3)
fig.text(.04, .014, 'Forty quatrains, each both ways round, read after two others in the same scheme. The one drawn is typical: Tennyson, In Memoriam.\n'
         'Bars: words that rhyme less words as common, in the model’s own next-word scores; none is where it falls with the word hidden\n'
         'altogether. Thin lines are 95% intervals.', fontsize=7.3, color=SOFT, linespacing=1.45)
fig.savefig(sys.argv[1], facecolor='white')

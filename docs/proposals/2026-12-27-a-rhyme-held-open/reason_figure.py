"""Rhyme and reason - the picture.  python reason_figure.py <out.png>. The bars are what reason.py report prints."""
import sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

INK, SOFT, GRID, BLUE, ORANGE, AQUA = '#191919', '#666666', '#bdbdbd', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
LEFT = [('Block the look that brings the rhyme', [(-.02, -.08, .04), (1.00, .90, 1.10), (1.06, .98, 1.14)]),
        ('Swap the sentence for another poem’s', [(.89, .78, 1.00), (.24, .04, .37), (.04, -.13, .21)]),
        ('Hide the lines above, all but the word to rhyme with', [(1.06, 1.02, 1.11), (.89, .81, .95), (1.02, .96, 1.09)])]
fig = plt.figure(figsize=(7.2, 10.6), dpi=200)
fig.text(.04, .978, 'Rhyme and reason come by two separate ways', fontsize=15.5, weight='bold', va='top')
fig.text(.04, .951, 'A small open model (SmolLM3 3B), just before the rhyme word, in forty poems. The next word must\n'
         'sound right, make sense and be the right kind. What is left of each when one is taken away:',
         fontsize=9.3, color=SOFT, va='top', linespacing=1.45)
for n, (title, rows) in enumerate(LEFT):
    y0 = .765 - n * .147
    fig.text(.04, y0 + .115, title, fontsize=11.3, weight='bold', va='bottom')
    ax = fig.add_axes([.25, y0, .70, .108]); ax.set_xlim(0, 1.32); ax.set_ylim(2.6, -.6); ax.axis('off'); ax.axvline(0, color=GRID, lw=1)
    for i, ((m, lo, hi), name, c) in enumerate(zip(rows, ('the rhyme', 'the sense', 'the kind of word'), (BLUE, ORANGE, AQUA))):
        ax.barh(i, max(m, 0), height=.62, color=c, zorder=2)
        ax.plot([max(lo, 0), max(hi, 0)], [i, i], color=INK, lw=1, zorder=3)
        ax.text(max(hi, m, 0) + .025, i, 'none' if m < .005 else f'{m:.0%}', va='center', fontsize=10.5)
        ax.text(-.02, i, name, ha='right', va='center', fontsize=9.8)

fig.text(.04, .418, 'Right angles make a sheet. It takes a way home to close it.', fontsize=11.3, weight='bold', va='bottom')
u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 40)); t = np.linspace(0, 1, 120); tau = 2 * np.pi
sheet = lambda a, b: (a * 2 - 1, b * 2 - 1, .18 * np.sin(a * 3) * np.cos(b * 2))
tube = lambda a, b: (b * 3 - 1.5, .62 * np.cos(tau * a), .62 * np.sin(tau * a))
ring = lambda a, b: ((1.05 + .42 * np.cos(tau * a)) * np.cos(tau * b), (1.05 + .42 * np.cos(tau * a)) * np.sin(tau * b), .42 * np.sin(tau * a))
for n, (f, lim, view, name, words, mine) in enumerate((
        (sheet, 1.05, (38, -62), 'a sheet', 'sound and sense at\nright angles, and\nneither comes home', False),
        (tube, 1.05, (20, -58), 'a tube', 'the sound comes home;\nthe sense goes on along.\nThese poems, nearly', True),
        (ring, 1.05, (48, -60), 'a doughnut', 'both come home.\nLear’s limericks?\nA talk that returns?', False))):
    ax = fig.add_axes([-.005 + n * .335, .16, .34, .27], projection='3d'); ax.set_box_aspect((1, 1, 1)); ax.axis('off'); ax.view_init(*view)
    ax.plot_surface(*f(u, v), color='#e9e9e9', alpha=.55, linewidth=0, antialiased=True, shade=True)
    ax.plot(*f(t, np.full_like(t, .28 if n < 2 else .69)), color=BLUE, lw=2.6, zorder=9)
    ax.plot(*f(np.full_like(t, .62 if n == 0 else .2), t), color=ORANGE, lw=2.6, zorder=9)
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-lim, lim)
    fig.text(.17 + n * .33, .158, name, ha='center', fontsize=10.8, weight='bold', va='top')
    fig.text(.17 + n * .33, .138, words, ha='center', fontsize=8.7, color=INK if mine else SOFT, va='top', linespacing=1.4)
fig.text(.04, .068, 'Blue: the way the sound goes. Orange: the way the sense goes.', fontsize=8.7, color=SOFT)
fig.text(.04, .012, 'Rhyme: does a word rhyme with the one due. Sense: how near it is to the poet’s own word, on a map of meanings made from other text.\n'
         'Kind: is it a noun, a verb and so on, as the poet’s was. Each bar is the lift that gives in the model’s next-word score; thin lines are\n'
         '95% intervals. The three shapes are a way of seeing it, and not something measured inside the model.', fontsize=7.1, color=SOFT, linespacing=1.45)
fig.savefig(sys.argv[1], facecolor='white')

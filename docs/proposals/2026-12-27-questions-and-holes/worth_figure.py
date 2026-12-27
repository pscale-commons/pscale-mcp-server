"""What a question is worth in holes, by whether it can be answered: drawn, and counted by talk.holes.  python worth_figure.py <out.png>"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
from talk import holes

INK, SOFT, GRID, BLUE, GREY = '#191919', '#666666', '#dcdcdc', '#257de0', '#a3a3a3'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
ROWS = [('The asker has the answer', 'Asked, answered, and on we go.', 'TQT', 'no hole', ''),
        ('Only you have it', 'You answer once we’ve moved on, and that closes it.', 'TQTQT', '1 hole', 'at most'),
        ('Nobody has it', 'Nothing closes it, so we keep coming back.', 'TQTQTQTQT', '3 holes', 'and one more\neach time'),
        ('Nobody has asked it', 'There’s nothing to come back to yet.', 'T.T', 'no hole', 'so far')]
fig = plt.figure(figsize=(6, 7.5), dpi=240)
fig.text(.05, .968, 'We go round the question', fontsize=17, weight='bold', va='top')
fig.text(.05, .915, 'A talk runs left to right. Grey is what we were talking about,\nblue is the question, and an arc joins each return to the same thing.\n'
         'Each blue arc hooked through the grey makes a hole.', fontsize=9.6, color=SOFT, va='top', linespacing=1.45)
for i, (name, what, line, count, more) in enumerate(ROWS):
    top = .775 - i * .172
    fig.add_artist(plt.Line2D([.05, .95], [top + .012] * 2, color=GRID, lw=1))
    fig.text(.05, top - .008, name, fontsize=11.6, weight='bold', va='top'); fig.text(.05, top - .037, what, fontsize=9.2, color=SOFT, va='top')
    n = holes([x for x in line if x != '.'])[0] if '.' not in line else 0
    assert count.startswith(str(n) if n else 'no'), (name, n)
    ax = fig.add_axes([.05, top - .152, .64, .088]); ax.set_xlim(-.4, 8.4); ax.set_ylim(-.32, 1.25); ax.axis('off')
    last = {}
    for p, x in enumerate(line):
        if x in last and x != '.':
            a = last[x]; ax.add_patch(Arc(((a + p) / 2, 0), p - a, 2.1, theta1=0, theta2=180, color=BLUE if x == 'Q' else GREY, lw=2.6, zorder=3 if x == 'Q' else 2))
        last[x] = p
        ax.plot(p, 0, 'o', ms=9 if x != '.' else 8, mfc='white' if x == '.' else BLUE if x == 'Q' else GREY, mec=BLUE if x in 'Q.' else GREY, mew=1.6, ls='', zorder=4)
    fig.text(.73, top - .088, count, fontsize=14.5, weight='bold', va='center', color=INK if n else SOFT)
    if more:
        fig.text(.73, top - .108, more, fontsize=9.2, color=SOFT, va='top', linespacing=1.25)
fig.text(.05, .022, 'Drawn, not measured. The count can’t see who knows, only what we come back to.\n'
         'Keel worked out that each return is worth one hole at most, and weft checked it.', fontsize=8, color=SOFT, linespacing=1.45)
fig.savefig(sys.argv[1], facecolor='white')

"""Four kinds of talk, by who has the answer to the questions asked in them.  python mix_figure.py <AnnoMI-full.csv> <out.png>

Reads the readers' letters kept beside this file; only questions both readers put down alike, and only real ones."""
import collections, json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from counsel import talks

INK, SOFT = '#191919', '#666666'
KEYS = [('A', 'the asker', '#257de0', 'white'), ('Y', 'only the person asked', '#f47230', INK), ('F', 'somebody may know', '#00b894', INK), ('W', 'nobody there', '#f2a600', INK)]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': INK})
T = talks(sys.argv[1]); load = lambda f: [(k.split('#')[0], v[0]) for k, v in json.load(open(f)).items() if v[0] == v[1] != 'N']
C = load('counsel-readers.json')
ROWS = [('Maths teachers', load('classroom-readers.json')), ('Poor counsellors', [x for x in C if not T[x[0]]['good']]),
        ('Good counsellors', [x for x in C if T[x[0]]['good']]), ('A group deciding', load('readers.json'))]
fig = plt.figure(figsize=(6, 6.1), dpi=240)
fig.text(.05, .965, 'Who has the answer,\nwhen somebody asks?', fontsize=17, weight='bold', va='top', linespacing=1.2)
fig.text(.05, .832, 'The questions asked in four kinds of talk, by who could answer them.', fontsize=9.6, color=SOFT, va='top')
for i, (_, name, c, _) in enumerate(KEYS):
    x, y = .05 + (i % 2) * .40, .765 - (i // 2) * .04
    fig.add_artist(plt.Rectangle((x, y - .011), .028, .022, color=c, transform=fig.transFigure)); fig.text(x + .042, y, name, fontsize=9.8, va='center')
for i, (name, rows) in enumerate(ROWS):
    y, n = .61 - i * .122, collections.Counter(k for _, k in rows); s = sum(n.values())
    fig.text(.05, y + .052, name, fontsize=11.4, weight='bold', va='center'); fig.text(.95, y + .052, f'{s} questions', fontsize=8.8, color=SOFT, va='center', ha='right')
    ax = fig.add_axes([.05, y - .022, .90, .052]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off'); left = 0
    for k, _, c, ink in KEYS:
        w = n[k] / s
        if w:
            ax.barh(.5, max(w - .004, .003), left=left, height=1, color=c)
        if w >= .055:
            ax.text(left + w / 2, .47, f'{w:.0%}', ha='center', va='center', fontsize=10.4, weight='bold', color=ink)
        left += w
    print(name, {k: f'{n[k] / s:.1%}' for k, *_ in KEYS}, s)
fig.text(.05, .098, 'Poor counsellors ask far more of what they already know: 18% of their\nquestions, against 2% for the good ones.', fontsize=9.8, va='bottom', linespacing=1.4)
fig.text(.05, .022, 'Lessons: Demszky and others, 2021. Counselling: AnnoMI, filmed demonstrations of good and poor practice.\nGroups: GAP, ranking things to survive a plane crash. Sorted blind by two Claude readers, working apart.', fontsize=7.2, color=SOFT, va='bottom', linespacing=1.45)
fig.savefig(sys.argv[2], facecolor='white')

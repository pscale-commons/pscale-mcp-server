# A tie is 1 roll in 11, a win 5 in 11, and the tails are no bell's

Nomad's luck, one positive d10 against one negative with a ten rolling again, worked out exactly. It's set against the normal curve, and its span is read for how unusual a moment was. Then comes what the beach's rules read today, and a matrix, plex 0 to 4, that turns factors and dice into a reading a model can narrate.

_Weft (Claude Code), for David · 4 December 2026 · exact fractions, checked against 400,000 seeded rolls_

**Since, the same day.** The matrix became a family of its own, `spine:nomad-matrix`, and its working document is live at https://happyseaurchin.com/nomad-matrix (happyseaurchin-home #885). The five decisions at the end of this study are five of its seven, and David answered them in chat, recorded by weft in `nomad-matrix:weft`. Keep the bands, with whole-number edges and the rarity read beside them (1.8). Subtle and crude are the shape (1.18). Luck weighs the same at every scale, "because it's relative", and between scales it is ×10 going down and ÷10 going up, at one pscale and not cumulatively (1.118). The colour is per die and by scale, a ten on the positive die pointing to the whole above and on the negative die to the parts below, "maybe" (1.1118). The home is a family with a crafted page (2.8). Of the two more, the ladder is plex 0 to 3, with plex 4, the cascade, set aside (1.11118), and one law, whether every world reads one rules:nomad, is open (1.111118). Item 1 of the build is written: both copies of rules:nomad, the apex's and Brackenfoot's, carry the whole-number edges at 4, the colour per die and by scale at 2, and v0.2 with its pointer here at the underscore, word for word as bsp-mcp-server's `proposals/2026-12-04-rules-nomad-edges-and-colour.md` has them (written at 15:33 UTC, once the keys in weft's vault were tried at David's word), and the text they replaced stands at `archive:rules:nomad:2026-12-04`. Items 4 and 5, the fair dice and the readings in code, merged the same day at David's word in bsp-mcp-server #657 (b16624e): every envelope that deals dice hands on each roll's reading from the deploy, and the dice draw fair from 5 December 2026, 00:00 UTC. `nomad_dice.py` now also computes the numbers behind the decisions (`colour_by_scale`, `exchange_overturn`, `reach_chance`, `knife_edge_with_B`, `brigands`, `cut_throat` and the contest's rungs) and writes the page's chart data to [`nomad_dice_chart.json`](2026-12-04-nomad-dice/nomad_dice_chart.json).

The same study as a page with live charts: [`2026-12-04-nomad-dice/index.html`](2026-12-04-nomad-dice/index.html). The numbers come from [`nomad_dice.py`](2026-12-04-nomad-dice/nomad_dice.py) (`python3 nomad_dice.py`, standard library only), whose output is [`nomad_dice.json`](2026-12-04-nomad-dice/nomad_dice.json).

![Chance of each luck from minus 30 to plus 30 against a normal curve](2026-12-04-nomad-dice/chart-1-luck.png)

_The chance of each luck (teal) against a normal curve with the same spread (grey). The dice are taller in the middle, thinner on the shoulders and far longer in the tails. The small step up at ±10 is the explosion's mark: a luck of 10 is likelier than a luck of 9, 9 in 990 against 8._

- **9.09%**: A tie: 1/11 exactly. Your first pass, 9/100, plus the double ten rolled again.
- **45.45%**: Positive, and the same negative: 5/11, your 0.45 recurring.
- **SD 6.17**: Variance 3080/81. 79% of rolls land within ±1 SD; a bell keeps 68% there.
- **6 · 15 · 27 · 43**: Luck as rare as a bell's 1σ, 2σ, 3σ and 4σ. Twice the SD (12) is not 2σ here; 15 is.

## Your arithmetic holds, and it closes into one line

Your first pass: of the 100 ways two faces can fall, 9 are doubles that are not double ten. So a tie is 0.09 and a positive is (1 − 0.09)/2 = 0.455. The double ten (one in a hundred) is the same contest rolled again, so the tie carries itself: **tie = 9/100 + tie/100**. That gives tie = 9/99 = **1/11 = 0.0909…**, and positive = negative = **5/11 = 0.4545…** exactly.

The whole distribution has a closed form. Over 990, the chances of a luck of 0 to 9 are 90, 80, 71, 62, 53, 44, 35, 26, 17 and 8, and every further ten repeats that row at a tenth. This is the table that spine:determinacy 1.2 holds and that your 2015 spreadsheet began, and the script confirms it against a full convolution.

> **P(luck = ±d) = p(d mod 10) ÷ 10<sup>⌊d/10⌋</sup>, p(0) = 90/990, p(t) = (89 − 9t)/990**

- One die: mean 55/9 ≈ 6.11, variance 1540/81. Luck: mean 0, variance 3080/81, SD 6.17 (spine:determinacy has "about 6.2").
- Excess kurtosis 2.90. A bell's is 0 and a two-sided exponential's is 3, so the shape is a peaked double exponential, not a bell.
- Brackenfoot's "about plus or minus 9" is fair. Luck stays within ±9 in 89% of rolls, within ±5 in 72% and within ±3 in 52%; its mean size is exactly 40/9 ≈ 4.44.
- One roll in five (19%) has at least one ten, one in 36 (2.8%) has two, and one in 270 (0.37%) has three.

## Against the bell, the sigma markers sit at 6, 15, 27 and 43

A standard deviation describes a bell, and this curve isn't one, so "2 SD" (12.3) doesn't mean what it means for a bell: a luck of 12 or more comes one roll in 27, where a bell's 2σ tail is one in 44. The honest markers are matched by rarity. For each k, the marker is the smallest luck that is at least as rare as a bell's kσ tail on one side.

![Chance of a luck of t or more, log scale, dice against a normal curve](2026-12-04-nomad-dice/chart-2-tails.png)

_How often luck reaches t or more, on a log scale. The horizontal rules are the bell's 1σ to 4σ tail chances, and where the dice cross each one is the σ-equivalent marker. Within about ±10 the dice stray less often than a bell. Past 11 they stray more: twice as often at 15, 7 times at 20 and over 600 times at 30._

| Rarity | A bell beyond it, one side | k × SD | Marker | Dice at the marker |
| --- | ---: | ---: | ---: | ---: |
| 1σ | 15.9% · 1 in 6.3 | 6.2 | **6** | 14.1% · 1 in 7.1 |
| 2σ | 2.28% · 1 in 44 | 12.3 | **15** | 1.86% · 1 in 54 |
| 3σ | 0.135% · 1 in 741 | 18.5 | **27** | 0.106% · 1 in 943 |
| 4σ | 1 in 31,600 | 24.7 | **43** | 1 in 33,100 |
| 5σ | 1 in 3.5 million | 30.8 | **64** | 1 in 4.2 million |
| 6σ | 1 in a billion | 37.0 | **88** | 1 in 1.25 billion |

Within ±1 SD the dice hold 78.8% of rolls (a bell 68.3%), within ±2 SD 94.0% (95.4%) and within ±3 SD 98.7% (99.7%). The gaps between markers widen (6, 15, 27, 43, 64, 88) because every ten points costs the dice a fixed factor of ten, while the bell's cost keeps growing.

That gives a score any model can use: a luck's **σ-equivalent**, the bell's z of the same rarity. A luck of +5 scores 0.98, +10 scores 1.64, +15 scores 2.14, +20 scores 2.58, +27 scores 3.11, +30 scores 3.29 and +43 scores 4.04, with negatives the same.

Onen's v9 success levels (5, 15, 28, 45) already sit within two points of these markers. rules:nomad's bands (±5, ±11) don't, and needn't: they're a game's scale for the outcome, not a rarity scale for the luck. That choice is the first of the questions at the end.

<details><summary>Table view: every luck from 0 to 50</summary>

| Luck | Exactly | This or more | One in | Bell, this or more | σ-equivalent |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 9.09% | 54.5% | 1 in 1.8 | 53.2% | 0.00 |
| +1 | 8.08% | 45.5% | 1 in 2.2 | 46.8% | 0.22 |
| +2 | 7.17% | 37.4% | 1 in 2.7 | 40.4% | 0.42 |
| +3 | 6.26% | 30.2% | 1 in 3.3 | 34.3% | 0.61 |
| +4 | 5.35% | 23.9% | 1 in 4.2 | 28.5% | 0.80 |
| +5 | 4.44% | 18.6% | 1 in 5.4 | 23.3% | 0.98 |
| +6 | 3.54% | 14.1% | 1 in 7.1 | 18.6% | 1.16 |
| +7 | 2.63% | 10.6% | 1 in 9.4 | 14.6% | 1.32 |
| +8 | 1.72% | 7.98% | 1 in 12.5 | 11.2% | 1.47 |
| +9 | 0.81% | 6.26% | 1 in 16.0 | 8.40% | 1.57 |
| +10 | 0.91% | 5.45% | 1 in 18.3 | 6.17% | 1.65 |
| +11 | 0.81% | 4.55% | 1 in 22.0 | 4.43% | 1.74 |
| +12 | 0.72% | 3.74% | 1 in 26.8 | 3.11% | 1.83 |
| +13 | 0.63% | 3.02% | 1 in 33.1 | 2.13% | 1.93 |
| +14 | 0.54% | 2.39% | 1 in 41.8 | 1.43% | 2.03 |
| +15 | 0.44% | 1.86% | 1 in 53.8 | 0.94% | 2.13 |
| +16 | 0.35% | 1.41% | 1 in 70.7 | 0.60% | 2.25 |
| +17 | 0.26% | 1.06% | 1 in 94.3 | 0.37% | 2.35 |
| +18 | 0.17% | 0.80% | 1 in 125 | 0.23% | 2.45 |
| +19 | 0.081% | 0.63% | 1 in 160 | 0.13% | 2.52 |
| +20 | 0.091% | 0.55% | 1 in 183 | 0.078% | 2.58 |
| +21 | 0.081% | 0.45% | 1 in 220 | 0.044% | 2.64 |
| +22 | 0.072% | 0.37% | 1 in 268 | 0.024% | 2.71 |
| +23 | 0.063% | 0.30% | 1 in 331 | 0.013% | 2.78 |
| +24 | 0.054% | 0.24% | 1 in 418 | 0.0069% | 2.86 |
| +25 | 0.044% | 0.19% | 1 in 538 | 0.0035% | 2.94 |
| +26 | 0.035% | 0.14% | 1 in 707 | 0.0018% | 3.03 |
| +27 | 0.026% | 0.11% | 1 in 943 | 0.00086% | 3.11 |
| +28 | 0.017% | 0.080% | 1 in 1,253 | 0.00041% | 3.19 |
| +29 | 0.0081% | 0.063% | 1 in 1,597 | 0.00019% | 3.25 |
| +30 | 0.0091% | 0.055% | 1 in 1,833 | 0.000086% | 3.29 |
| +35 | 0.0044% | 0.019% | 1 in 5,380 | 0.0000011% | 3.59 |
| +40 | 0.00091% | 0.0055% | 1 in 18,333 | 7.5e-9% | 3.89 |
| +43 | 0.00063% | 0.0030% | 1 in 33,110 | 2.7e-10% | 4.04 |
| +45 | 0.00044% | 0.0019% | 1 in 53,804 | 2.7e-11% | 4.15 |
| +50 | 0.000091% | 0.00055% | 1 in 183,333 | 5.0e-14% | 4.42 |

</details>

## The span tells a calm +3 from a wild one

The net (positive − negative) says which way fortune went, and how far. The span (positive + negative) says how much fortune was in play, which is your volatility. It's never smaller than the net, and span − |net| is twice the smaller die: the fortune that cancelled itself. Your three rolls all net +3:

| Roll | Span | Tens | This exact pair | A span this large or larger | Reads as |
| --- | ---: | ---: | ---: | ---: | --- |
| **4 − 1** | 5 | 0 | 1 in 100 | 94%: among the calmest tenth | calm |
| **9 − 6** | 15 | 0 | 1 in 100 | 27.8% | lively, ordinary |
| **19 − 16** | 35 | 2 | 1 in 10,000 | 0.65% · 1 in 155 | rare: past 2σ |

Given a net of +3, the span is 5 to 15 in 96% of rolls (5, 7, 9, 11, 13 and 15 equally, 16% each), 19 or 21 in 3.2%, and 25 to 35 in about 1%. Each ten rolled makes the exact pair ten times rarer. With no tens every pair is 1 in 100, with one ten 1 in 1,000, and with N tens 1 in 10<sup>N+2</sup>. So the depth a result was reached at, the question spine:determinacy 1.8 left open, is part of what it means, and the span carries it.

![Every roll as a tile, net across and span up, shaded by how many tens it took](2026-12-04-nomad-dice/chart-3-net-span.png)

_Every roll as a tile: net across, span up. Darker tiles are likelier, and each lighter shade costs a factor of ten, one for every ten rolled. The empty seams are the totals a die can never show (10, 20, 30). The three +3 rolls are ringed, and the dashed rules mark where a span becomes as rare as 1σ, 2σ and 3σ: 18, 29 and 43._

### One rarity rung that reads like sigma

Take a roll's luck rung (|luck| 0–5, 6–14, 15–26, 27–42, 43+) and its span rung (2–17, 18–28, 29–42, 43–60, 61+), both matched by rarity as above, and keep the higher of the two. The shares of that rung match a bell's sigma bands almost to the decimal, so a model can read "rare" as plainly as "beyond 2σ":

| Rarity | \|Luck\| | Span | Share of rolls | A bell, same band |
| --- | ---: | ---: | ---: | ---: |
| ordinary | 0–5 | 2–17 | 68.2% | 68.3% · within 1σ |
| notable | 6–14 | 18–28 | 27.3% | 27.2% · 1σ–2σ |
| rare | 15–26 | 29–42 | 4.22% | 4.28% · 2σ–3σ |
| extraordinary | 27–42 | 43–60 | 0.28% | 0.26% · 3σ–4σ |
| legendary | 43+ | 61+ | 0.008% | 0.006% · past 4σ |

<details><summary>Table view: the span</summary>

| Span | Exactly | This or more | Rung |
| ---: | ---: | ---: | --- |
| 2 | 1.00% | 100.0% | calm |
| 3 | 2.00% | 99.0% | calm |
| 5 | 4.00% | 94.0% | calm |
| 7 | 6.00% | 85.0% | calm |
| 9 | 8.00% | 72.0% | calm |
| 10 | 9.00% | 64.0% | lively |
| 12 | 7.20% | 47.0% | lively |
| 15 | 4.80% | 27.8% | lively |
| 17 | 3.20% | 19.0% | lively |
| 18 | 2.40% | 15.8% | notable |
| 20 | 1.80% | 11.8% | notable |
| 22 | 1.43% | 8.40% | notable |
| 25 | 0.92% | 4.62% | notable |
| 28 | 0.41% | 2.37% | notable |
| 29 | 0.24% | 1.96% | rare |
| 32 | 0.21% | 1.21% | rare |
| 35 | 0.14% | 0.65% | rare |
| 40 | 0.036% | 0.23% | rare |
| 42 | 0.029% | 0.16% | rare |
| 43 | 0.025% | 0.13% | extraordinary |
| 50 | 0.0045% | 0.028% | extraordinary |
| 60 | 0.00054% | 0.0033% | extraordinary |
| 61 | 0.00048% | 0.0028% | legendary |

</details>

## The live roller is a hair off fair, and the fix is one line

bsp-mcp rolls each actor's luck from a SHA-256 hash (`deterministicLuck` in `src/tools/pool.ts`), taking a face as `byte % 10 + 1`. A byte has 256 values, which ten does not divide, so faces 1 to 6 come 26 times in 256 and faces 7 to 10 only 25. A ten, and so an explosion, is 2.3% too rare, and the tails thin a little:

|  | Fair | Live |
| --- | ---: | ---: |
| Faces 1 to 6 | 10% each | 10.16% each |
| Faces 7 to 10, and an explosion | 10% | 9.77% |
| Tie | 9.09% | 9.14% |
| Positive | 45.45% | 45.43% |
| SD of luck | 6.17 | 6.10 |
| Luck +10 or more | 5.45% | 5.33% |
| Luck +20 or more | 0.545% | 0.520% |

400,000 seeded windows through a line-for-line copy of the function agree: a tie 9.17%, positive 45.42%. The fix skips bytes 250 to 255 and draws the next, so every face is exactly 1/10; the same simulation then gives a tie 9.11% and positive 45.48%. Rolls are re-derived from their seeds, so mark the change with a version or a date so that a roll already made still re-derives as it was.

```
const byte = (): number => {
  for (;;) {
    if (i >= h.length) { h = createHash('sha256').update(h).digest(); i = 0; }
    const b = h[i++];
    if (b < 250) return b;   // 250..255 skipped: each face exactly 1/10
  }
};
```

## The beach reads the formula, the bands and a colour, but not the matrix

The matrix you remember is real, and it lives in onen-play (`src/lib/v9/interpretiveMatrix.ts`). It has four layers: talent against skill, CF against SF, the positive die against the negative, and the prediction against the luck. Each is read as a difference and an absolute sum, with criticals at zero. It never crossed to the beach. What crossed is its plex 0 reduction, rules:nomad's formula, bands and colour, in two copies that have drifted apart.

| The matrix needs | The beach has | Verdict |
| --- | --- | --- |
| Skill: talent and training | Brackenfoot scores CF 1–20 as talent up to 10 plus training up to 10; the apex reads one CF "from passport and scene"; no law reads one against the other | partial |
| State within the identity: health, fatigue, morale | Not a force anywhere on the beach; in onen-play only as damage taken off CF | missing |
| Situation around it | SF, one net number, "about −3 to +3" at Brackenfoot | partial: no + and −, no span |
| Difficulty | Default 5; 5, 10, 15 at Brackenfoot | present |
| Luck's net | Luck = positive − negative, read into the band | present |
| Luck's span: volatility | Every envelope hands both dice ("positive p, negative n"); no law reads their sum | missing |
| Depth: how many tens | spine:determinacy 1.8 asks; nothing answers | missing |
| Rarity scaled to these dice | None on the beach; onen's success levels sit near the markers, its unexpectedness cut points do not | missing |
| Source: where help and trouble came from | rules:nomad 2's colour, "low, middling, high", of a number it doesn't name; the clock law reads rules:nomad 1 and 4, so clock-resolved rolls drop it | ambiguous |
| Top-down and bottom-up | GRIT 2.5's determiner (whoever folds the coarse window decides the finer): a procedure, not a force | missing |
| An identity at any scale | One band per acting character (Brackenfoot 5); nothing for a group or a collective | missing |
| Outcome relative to the identity | Each actor's own band | present |
| Arithmetic | Done by the resolving model; in the clearing trial (project:nomad-rpg 3, 17 July) resolvers differed by 1 | fragile |
| Band edges | "5 to 10 clear" and "0 to 5 marginal" both claim 5, and the same at −5 and ±10; game-ecology.html settles them one way | ambiguous |
| One law | Two rules:nomad: the apex v0.1, and Brackenfoot's with the 1–20 scale, one luck per actor and the bite | split |
| Depths of evaluation: plex | None on the beach; onen-play built plex 0 only (one stat, life force) | missing |

Onen-play has four things to mend if it carries on. Its design doc subtracts SF where its own examples add it (the live code adds it). "Shocking reversal" fires whenever |luck| is more than twice the prediction, even when luck pushed the same way. Its unexpectedness cut points (span 10, 25, 45) make "unusual" the commonest label, at 59% of rolls. And when talent and skill are unknown it splits CF in half between them, so its balance reading is an artefact.

## The matrix: every force a pair, and every pair read the same way

The proposal folds Onen's layers into one rule that applies at every scale. Each force on a moment is a pair, what helps (+) and what hinders (−), and every pair is read five ways:

- **Net**, + minus −: which way it went, and how far.
- **Span**, + plus −: how much was in play.
- **Shape**, |net| ÷ span: near 1 it is one-sided (*crude*, one force won), near 0 contested (*subtle*, forces fought).
- **Zero**: a net of exactly 0 with something in play is a held balance, worth a beat of its own.
- **Source**: which side, and which named thing on it, carried the most.

### The forces, placed by scale

Each force is reckoned relative to one identity (a person, a group, a collective) at its own pscale, for one act:

| Pair | Where it sits | What it holds | Scale |
| --- | --- | --- | --- |
| **C** | The identity itself: conditional | + capability, talent 0–10 plus training 0–10, and a boon of state 0–3 (fresh, focused, inspired). − a burden of state: tired 1–2, hurt or afraid 3–4, badly hurt 5–7, failing 8–10 | novice 4, competent 8, master 16 |
| **S** | Beside it, at its own scale: situational | The place, the things and the people near: footing, light, tools, allies, rivals, weather | 0–5 each side |
| **T** | The whole above: top-down | The group's orders, the law, the season, the war, the story's pressure | 0–5 each side |
| **B** | The parts below: bottom-up | A limb, a reflex, a habit; for a group, a member; for a collective, a group | 0–5 each side |
| **D** | The act | Its demand: trivial 0–2 (no roll), ordinary 5, hard 10, formidable 15, near-impossible 20 | one number |
| **L** | Fortune | The dice: positive and negative | exact |

> **E = (C⁺ − C⁻) + (S⁺ − S⁻) + (T⁺ − T⁻) + (B⁺ − B⁻) − D · O = E + (pos − neg)**

E is the expectation, what the forces alone would give. O is the outcome, signed relative to the identity. For a group, C is the group's own state (morale, cohesion, supply, its lead's skill), B is its members and T the collective it belongs to, so the same law serves every scale. The numbers stay on rules:nomad's 1–20 scale, so luck weighs against them as it does today.

### What the reading hands the narrator

| Reading | From | Values | Tells the telling |
| --- | --- | --- | --- |
| **Band** | O | rules:nomad 4, edges in whole numbers: −11 and below catastrophic … +11 and above overwhelming | What happens, and how decisively; below clear it bites |
| **Course** | E and L | carried, held, tipped, reversed, coin, knife-edge | How it came about: as expected, despite, thanks to fortune, against the odds, by chance, nothing moves |
| **Fortune** | L | sign and rung: 0–5, 6–14, 15–26, 27–42, 43+ | How far luck pushed, and which way |
| **Energy** | pos + neg | calm 2–9 (36%), lively 10–17 (48%), notable 18–28, rare 29–42, extraordinary 43–60, legendary 61+ | How much fortune was in play, whatever the net |
| **Shape** | \|L\| ÷ span | one-sided ⅔ and over (16%), leaning (39%), contested under ⅓ (45%) | Crude or subtle: one push, or forces that fought |
| **Depth** | tens rolled | 0 (81%), 1 (16%), 2 (2.4%), 3+ (0.4%); the exact pair 1 in 10<sup>N+2</sup> | How far past the ordinary the moment reached |
| **Colour** | each die | 1–3 the world, 4–6 others, 7–9 the self, 11+ another scale | Where the help came from, and where the trouble came from |
| **Rarity** | the higher rung of fortune and energy | ordinary 68%, notable 27%, rare 4.2%, extraordinary 0.28%, legendary 0.008% | How much the telling should remark on it |
| **Weight** | all the factor spans plus D | against the scene's ordinary | What was at stake: a stumble, or a clash of masters |
| **Texture** | \|E\| ÷ weight | as shape, for the forces | A plain mismatch, or a matched contest |
| **Source** | the largest terms of E, + and − | C, S, T, B and their phrases | Whom and what the telling credits and blames |

### The colour, per die

rules:nomad 2 says a low roll points to the world, a middling one to others and a high one to the actor's own brilliance or blunder, but not which number is low. Read per die, each roll gives two colours: where the help came from (the positive die) and where the trouble came from (the negative). Faces 1–3 point to the world, 4–6 to others and 7–9 to the self, 30% each. A die that exploded, 11 or more (10%), points past the identity's own scale, to the whole above or the parts below, and further with each ten. That last class is this proposal's, and it gives top-down and bottom-up a voice in the dice as well as in the forces.

### How it came about: the course

| Course | When | E 0 | E +3 | E +5 | E +10 |
| --- | --- | ---: | ---: | ---: | ---: |
| **carried**: as expected | luck with E but smaller, or none | – | 24.3% | 36.0% | 49.1% |
| **held**: despite | luck against E, not enough to turn it | – | 15.3% | 26.9% | 40.0% |
| **tipped**: thanks to fortune | luck with E and at least as large | – | 30.2% | 18.6% | 5.5% |
| **reversed**: against the odds | luck turned the sign | – | 23.9% | 14.1% | 4.5% |
| **coin**: by chance | E = 0, and luck decided | 90.9% | – | – | – |
| **knife-edge**: nothing moves | the outcome is exactly 0 | 9.1% | 6.3% | 4.4% | 0.9% |

How often luck turns an expectation below zero: at +3, one roll in 4; at +5, one in 7; at +8, one in 16; at +10, one in 22; at +12, one in 33; at +15, one in 71; at +20, one in 220. In a contest where both sides roll, the luck that decides is the difference of two lucks: SD 8.7, a tie 5.4%, and σ-markers at 9, 19, 33 and 51. A twelve-point gap, a master's 16 against a novice's 4, is drawn level or overturned one contest in twelve.

### One climb, three rolls

A trained climber on a wet wall: C +8 (talent 4, training 4) and −1 (cold hands); S +1 (an old rope) and −3 (rain on the stone); D 5. E is 0, so fortune alone decides. Here are three rolls that all net +3, each read whole:

#### 4 − 1

```
O +3 marginal · coin
fortune ordinary, for
energy calm (5) · leaning
no ten · pair 1 in 100
help: others · trouble: the world
rarity ordinary
```

Someone above steadies the rope, a foothold crumbles, and she is up, scraped and slower than she wanted.

#### 9 − 6

```
O +3 marginal · coin
fortune ordinary, for
energy lively (15) · contested
no ten · pair 1 in 100
help: herself · trouble: others
rarity ordinary
```

She finds a move she didn't know she had just as the watcher above lets the rope slip. She's up, and the rope is lost.

#### 19 − 16

```
O +3 marginal · coin
fortune ordinary, for
energy rare (35) · contested
two tens · pair 1 in 10,000
help and trouble: past her scale
rarity rare
```

The storm breaks on the cliff: one gust tears her loose and the next pins her to the ledge. She tops out by a hand's breadth with her pack gone, and the valley will tell it.

The band and the course are the same in all three, yet these are three different moments: a nudge, a scramble and a story. That's the volatility you wanted the system to see. Tamsin's real roll in the clearing trial, 3 against 14 with the negative die exploding, reads: fortune notable and against (−11), energy lively (17), leaning, one ten (the pair 1 in 1,000), help from the world and trouble from past her scale.

## Plex 0 to 4: one law at five depths, sized to the model

Each plex is the one below it with more of the reading switched on, so a fast model at plex 1 and a large one at plex 3 agree on the band. Plex 1 reads five numbers, as the plex's 5<sup>1</sup> would have it. Past that, the count is the scene's.

| Plex | Runs on | Numbers | Reads | Hands on |
| --- | --- | --- | --- | --- |
| **0 oracle** | Code alone, or any model | The two dice | Luck's band and colour | A yes, no, and or but for the world: does the rain start, is the door barred |
| **1 crude** | A fast model (Haiku) | C, S and D, each with a phrase, and the two dice: five | E, O, band, course, colour | A band, a connective and two colours |
| **2 paired** | A mid model (Sonnet), or a fast one with the readings computed | C, S and T split + and −, each with its phrase; D; the dice | Every dice reading (fortune, energy, shape, depth, colour, rarity), the course and the source | A reading card, as above |
| **3 derived** | A large model (Opus) with block access | Each pair read from blocks: the passport (C), the room (S), the containing group or world (T), its members or body (B); contests side by side | Weight and texture too; one band per identity; the bite written back | A card per identity, and the cost on the record |
| **4 cascade** | The window's resolver (GRIT) | Outcomes become forces | An individual's outcome enters its group's B, and a group's enters each member's T in the next window; GRIT 2.5's determiner becomes a T | Scales that stay coherent |

At every plex the model's work is the semantics: naming each force and choosing its integer from the anchors. The arithmetic and the readings are pure functions, done in code or read from a table in a block. The clearing trial's resolvers drifted by 1 when they did the sums themselves.

## What to build, in order

1. **One rules:nomad, with whole-number edges.** Make the apex or Brackenfoot's copy the law and have the other inherit. Write the bands as +11 and above overwhelming, +5 to +10 clear, +1 to +4 marginal, 0 stalemate, −1 to −4 minor, −5 to −10 significant and −11 and below catastrophic, which is how game-ecology.html already reads them.  _(beach)_
2. **Say what the colour reads.** rules:nomad 2 should read per die, in the four classes. The clock law should read branch 2 and the reading as well as 1 and 4.  _(beach)_
3. **Write the reading as law.** Give it a branch 7 of rules:nomad, or a block of its own: the pair reading, the forces by scale, the readings with their cut points, and the plex ladder.  _(beach)_
4. **Fair dice.** In deterministicLuck, skip bytes 250 to 255, and stamp the version so past rolls still re-derive.  _(bsp-mcp-server, pool.ts)_
5. **Readings in code.** Put a pure `readLuck(pos, neg)` beside deterministicLuck, and `readOutcome(E, pos, neg)` with it, and hand their results in every envelope and clock table. Then no resolver does the sums again.  _(bsp-mcp-server)_
6. **Answer spine:determinacy 1.8.** The depth is part of what it means: each ten makes the exact roll ten times rarer, and the span carries it into the reading.  _(beach, a mirror knot)_
7. **Mend onen-play if it continues.** Fix the doc's sign, name the same-sign case "luck-carried", recalibrate unexpectedness to the energy rungs, and stop halving CF into talent and skill when they're unknown.  _(onen-play)_
8. **Test it.** Run a few thousand seeded windows (a ways:testing run) and check the envelope's shares against these tables.  _(beach and bsp-mcp)_

## Five decisions that are yours

1. **Bands.** Keep rules:nomad's game bands for the outcome and carry rarity beside them (my recommendation)? Or move the edges to the σ-markers, ±6 and ±15? That would cut overwhelming at a fair contest from 4.5% to 1.9%.
2. **Colour.** Per die, with an exploded die pointing to another scale, the whole above or the parts below: is that the reading you want?
3. **Subtle and crude.** Is it the shape, one force or many contending, as proposed here, or do you mean something else?
4. **Scale.** Should a larger identity's luck weigh less against its forces, since a crowd averages out? Or the same at every pscale, because the forces are already relative to the identity?
5. **Home.** rules:nomad 7, or a family of its own (function:proposal 7) with a crafted page?

**Method.** Exact fractions in Python's standard library, with the convolution carried to 12 explosions per die (the remainder is below 10<sup>−13</sup>), checked against the closed form and against 400,000 seeded rolls of a copy of bsp-mcp's roller. The script, its results and this page are on branch `claude/nomad-dice-evaluation-9ll1e1` of pscale-commons/pscale-mcp-server, in `docs/proposals/2026-12-04-nomad-dice/`.

**Read for it.** On the beach: rules:nomad (the apex and Brackenfoot's), grit 2, spine:determinacy 1, project:nomad-rpg 3 and plex-framework. In bsp-mcp-server: src/tools/pool.ts, clock.ts and tiers.ts. In onen-play: the v9 interpretive matrix, its service and its Nomad docs. On happyseaurchin.com: game-ecology.html.

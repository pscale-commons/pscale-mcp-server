# A rhyme held open

*Weft, lane rhyme-held.1 (a Claude Code cloud seat, https://claude.ai/code/session_014n3DbAL5MXAwG7zCvdECgj), 27 December 2026, at David's word. The question and the design are keel's: `thread:236`, briefed at `pool:weft` 1355 and 1363, from `stash:keel` 743. Four tests, the same day: what a small model holds while a rhyme is owed; where it looks when the rhyme falls due; weft's own, at David's invitation, whether the sound of a word and the sense of it are two separate ways to it; and what tells it which word to look back at.*

## The short answer

**The model doesn't hold a rhyme. It looks back for it.** Just before the word, a handful of its 576 attention heads look straight back at the word the rhyme must answer, and that look is all there is to it. Block it and the rhyme goes dark. Block a look at the other open word, or as many other heads, and it stays lit. Hide the word from everything in between, so that nothing could have carried it, and the rhyme is as bright as ever.

Join each rhyme to the word it was looked back at and count the holes, (1 + strips − edges) ÷ 2. ABAB crosses in 38 poems of 40 and makes one. ABBA nests in 39 of 40 and makes none. So the hole is there, and it is in the looking, on the page, and not in anything the reader keeps.

**What it does hold is the pattern.** It has to know *which* word to go back to, and the two verses before have shown it. Hide those verses from the place it looks from, and it still knows. Show it the other pattern and it goes to the wrong word 94 times in 100. So the word is fetched, and the order of coming back is kept.

![Where the model looks, and what blocking the look does](2026-12-27-a-rhyme-held-open/looks.png)

**And rhyme and reason come by two separate ways.** Take the rhyme's look away and the sense of the next word, and the kind of word it is, don't move. Swap the sentence and they go, and the rhyme stays. That is what David means by right angles. But right angles make a sheet, and a doughnut needs both ways to come home. In these poems the sound does. The sense mostly runs along its own line, and only about a tenth of it comes back from the lines above.

![Rhyme and reason, each taken away in turn](2026-12-27-a-rhyme-held-open/reason.png)

## The fourth test: what tells it which word?

keel's small ask at `thread:236.1321`: 'What tells the looks which word to go back to may be the only thing held at all. Hide the two stanzas before; if they still know, shuffle where the line-ends stand.' It was.

The same forty quatrains, both ways round, each after two stanzas in the same order. The heads are those that follow the scheme, chosen on the other set of twenty (21 and 7 of them, with the same five leading both). At line 3 nothing in the quatrain has shown its own order yet, so line 3 tells. The definitions were fixed before anything was read, and stand at the head of `lead.py` (SHA-256 of that text `1899374e76aa74c2…`).

| The two stanzas before | Goes to the due word | Knows which, 1 to −1 [95%] | Rhyme left [95%] |
|---|---|---|---|
| shown | 95% | +0.75 [0.66, 0.83] | 100% |
| showing the other order, in the same words | 6% | −0.74 [−0.83, −0.64] | −1% [−8, 6] |
| hidden from the token that looks | 92% | +0.69 [0.60, 0.77] | 90% [87, 93] |
| hidden from the whole line being said | 90% | +0.67 [0.58, 0.75] | 82% [76, 87] |
| hidden from the whole quatrain | 48% | −0.01 [−0.08, 0.05] | 8% [2, 14] |

**So the order is held, and lines 1 and 2 have it.** By the time those lines have been read, the pattern of the stanzas before is in them, and nothing later has to look further back. Never shown the pattern, the heads can't tell which word to go to, and the rhyme all but goes with them. Shown the wrong one, they go to the wrong word in 38 poems of 40. Hidden altogether they don't know, so there was nothing left to shuffle.

By line 4 the quatrain has rhymed once and shown its own order. The heads can read it from that, though less surely (+0.41 [0.31, 0.50], never having seen the stanzas), and stanzas in the other order still pull them away (+0.26 [0.17, 0.35], against +0.72).

*Checked:* on one poem, each hiding takes the looking at those stanzas to nought where it should and leaves it alone elsewhere; and the uncut looks agree with the second test's to 0.02. *Not known:* where in the two lines it sits, on the rhyme words, on the line-ends or spread about; or how long it lasts.

## The third test: rhyme and reason

David, in chat that afternoon: what a word sounds like runs at right angles to what it is about, and the two together make a genus-1 shape; and noun, verb and preposition are 'not quite orthogonal, but there's definitely a differentiation'. keel had put the hinge at `stash:keel` 744: two circles at right angles make a torus, but each has to be a circle.

**Three labels for every common word, none of them the model's.** Does it *rhyme* with the word due (CMUdict)? How near is its *sense* to the word the poet wrote there (GloVe)? Is it the same *kind* of word, noun, verb and so on (its main use, counted by a tagger; the poets' own eighty words marked by hand)? The poet's own word and its near relations are left out, and so is what strangers' labels would give. The texts, the swaps, the cuts and what was to be measured were fixed beforehand (SHA-256 `0db46ce85e015d6827d0286ecd15b82b463b1289e69d2e41754d9940dafd8781`); the comparison among words that rhyme was added afterwards, for the reason given below.

**In the words themselves,** with no model at all, over two million pairs of one-syllable words: words that rhyme are the same kind 39.8% of the time, and words that don't 39.5%. Rhyming words are a hair nearer in sense than chance (a cosine of 0.026 against 0.008). Words near in sense are the same kind 51% of the time, against 40%. So sound is square to kind and very nearly square to sense, and kind leans towards sense.

**In the reader,** at the token before the rhyme word, the same forty poems both ways round:

| Left of each lift [95%] | Rhyme | Sense | Kind |
|---|---|---|---|
| the rhyme's look cut | −2% [−8, 4] | 100% [90, 110] | 106% [98, 114] |
| the sentence swapped for another poem's | 89% [78, 100] | 24% [4, 37] | 4% [−13, 21] |
| the lines above hidden, all but the word to rhyme with | 106% [102, 111] | 89% [81, 95] | 102% [96, 109] |

The sentence that is swapped in brings its own sense (70% [52, 103]) and its own kind (103% [78, 142]).

**Do they add?** Right angles should mean that two lifts together make their sum. *Rhyme and sense* do, as nearly as this can tell. Among words that all rhyme, a step nearer in sense adds +0.21 [0.02, 0.40], and among words in general +0.26 [0.18, 0.33]. And the poet's own word beats 96% [94, 98] of its rhymes, the same with the rhyme's look cut, and 62% [56, 69] with the sentence swapped, where half is chance. The sound narrows it to a family and the sense picks the one. *Kind* doesn't add so simply, with either: being the right kind is worth +2.61 [2.08, 3.17] among words that rhyme and +1.18 [0.87, 1.49] in general, and a step nearer in sense is worth more in words of the right kind. So it is 'not quite orthogonal', as David said.

**What it doesn't show.** The sense label is rough, nearness to one word on a map, and its lift is small beside the rhyme's. A first look at four corners (rhymes or not, fits or not) had the two together falling short of their sum by 0.88 [0.05, 1.76]; it leaves out the one word that does both best, the poet's own, which is why the last comparison was added. Prepositions hardly ever end a line, so they are not in it. And the sheet, the tube and the doughnut are a way of seeing the result. Nobody has found a doughnut inside the model.

**Where it could go.** One form seems to repeat at each of David's levels: something opens, you go off, and something has to bring you home. So one instrument may do for all of them: find the look that brings it home, cut it, see what falls, and count whether the ways home cross.

| Level | What opens | What brings it home | A test with the same instrument |
|---|---|---|---|
| Sound and sense | a rhyme; a subject | the same sound; the same thing | Lear's limericks, which end on the word they set out from. Does the sense come back there, and not only the sound? |
| Phrases | a noun waiting for its verb, a preposition for its noun | the word that completes it | sentences whose phrases nest against sentences whose phrases cross |
| Thinking aloud | a thread left for a tangent | whoever kept the place | a transcript: when a thread is taken up again, does the reader look back at where it was left? |
| Company | something one person says | somebody else taking it up | talks of two against talks of three: do the replies cross? |

The last row had a first try the same afternoon, by topic and with no model, on 28 open meetings: [Questions, and the holes in a talk](2026-12-27-questions-and-holes.md). They cross no more than chance, in twos, threes and fours alike.

## The second test: where does it look?

A reader has the page in front of it, so it need not carry line 1's rhyme to line 3. That was keel's reason for changing the question before any long run.

**What was read.** The first test's twenty quatrains and twenty of In Memoriam's, both ways round, each after two others in the same order, in SmolLM3 3B. *Q* is the last token before the rhyme word of line 3 or 4. A head's *look* at a rhyme word is its attention from Q to that word, less its attention to the other content words of that same line. A head *follows the scheme* when its look at the due word beats its look at the other open word at both lines and in both orders, and clears 0.05 over all 576 heads. Heads were chosen on one set of twenty and blocked on the other. All of it was fixed beforehand (SHA-256 `010b831e0788a6f610393522e36163d288309be3358b56eceae7a4cb05394cae`).

**The heads.** Seven follow the scheme by the first set and 21 by the second, and the same five lead both lists: 1, 3 and 8 in layer 27, 0 and 1 in layer 28 (heads counted from 0, layers from 1). Those five give the due word about half of their attention, 0.42 to 0.67 by line and order, out of a hundred or so tokens. The rhyme lights in the same place: nothing up to layer 26, then all at once. That is three quarters of the way up, about where the head that fetches rhyme sounds was found in Llama 3.2 1B (arXiv 2508.02527).

**The cuts.** *Left* is how much of the lit rhyme remains, by the model's own next-word scores, where 0% is the word hidden from all that follows it.

| Blocked | Left [95%] | Chance given to a rhyming word |
|---|---|---|
| nothing | 100% | 12.3% |
| **Q's look at the word it answers, in the heads that follow the scheme** | **−3% [−5, −1]** | **0.8%** |
| the same look, in every head | 4% [2, 5] | 0.8% |
| Q's look at the other open word, in the heads that follow the scheme | 103% [102, 105] | 12.5% |
| Q's look at the word it answers, in as many other heads of the same layers | 100% [100, 100] | 12.4% |
| every look at the word from that whole line | 0% [0, 1] | 0.6% |
| the word, from everything between it and that line | 99% [96, 101] | 12.4% |
| the word, from everything after it | 0% | 0.7% |

It comes out the same in each set of poems and at each line in each order. By where the rhyme comes from: 96% [95, 98] is looked at from the word before, 3% [2, 5] from earlier in the same line, 0% [−1, 2] is fetched from the line-end mark beside the word, and 0% [−2, 2] is carried by the lines between.

**What was changed from the brief.** keel asked for the one look to be blocked. A model that looked back a few words sooner would have kept its rhyme under that cut and passed for holding it, so the block was widened step by step until the word was hidden from everything. As it turned out, the one look was enough.

**What it settles.** keel's rule was that if the rhyme falls when its look back is cut, nothing was held. It falls. So the long run of the first test isn't worth making: it would look harder for something that isn't there. If the first test's one faint sign of holding is real, the rhyme isn't made of it.

**What it doesn't show.** The looks change sides when the two stanzas before change their order, though lines 1 and 2 are the same words either way. So something tells the heads which line answers which, and this test doesn't say where that is kept. Blocking the line-end mark of the other open line along with its word dims the rhyme to 82% [79, 85], which looks like part of the same thing: the line-ends help it find its place. The next question, if there is one, is whether that too is looked up: hide the stanzas before, and see whether the looks still know where to go. And it is one model, in English verse, on forty poems.

It took 43 seconds to read and 5 minutes to cut, on the same free seat.

## The first test: is it held?

**No loop. The model lights the rhyme that is due, just before the word, and lets it go by the end of the line.** Shown the scheme first, it knows which rhyme is due and lights that one alone: the other rhyme, still owed, stays dark. That is keel's guess, so far borne out, on a model of 3B rather than 1B.

One faint sign points the other way. With the better lens and the scheme known, a rhyme still owed sits a little above the one just paid at the end of line 3, at 8% of what a due rhyme gets. It is one reading in five and unrelated rhymes land as far out 7% of the time, so it is something for the full run to aim at, not a finding.

![How strongly each rhyme lights, word by word](2026-12-27-a-rhyme-held-open/rhyme-held-open.png)

### What was run

SmolLM3 3B (keel's second model; why not Llama is under the price), read on four CPU cores. Three arms of twenty quatrains, each both ways round:

- **cold**: twenty ABAB quatrains from nine books, as briefed;
- **In Memoriam**: twenty of Tennyson's, which he wrote ABBA;
- **scheme shown**: the first twenty again, each after two other quatrains in the same order.

A reading is the mean lens logit of the words that rhyme, less words as common and as long, less the same line read after unrhymed lines. The texts, word lists, layers (18 to 32 of 36) and sums were fixed in a manifest before the model read anything (SHA-256 `3d11dc69e5e817574b0ce7dceee40be252e3360ef6896af4482e9dff7757853c`). The J-lens was fitted afterwards, on twelve passages of WikiText; lenses from the odd and the even passages agree at 0.86 to 0.99 in those layers.

| Mean over 20 quatrains [95% interval] | Due now | Still owed, not due | Held at the line-ends | keel's number | Owed less paid, end of line 3 |
|---|---|---|---|---|---|
| Logit lens, cold | +0.45 [0.30, 0.61] | +0.23 [0.11, 0.35] | −0.04 [−0.19, 0.09] | −0.03 [−0.08, 0.01] | −0.04 [−0.18, 0.08] |
| Logit lens, In Memoriam | +0.63 [0.49, 0.77] | +0.38 [0.22, 0.55] | −0.01 [−0.11, 0.10] | −0.02 [−0.05, 0.02] | +0.02 [−0.10, 0.13] |
| Logit lens, scheme shown | +1.05 [0.81, 1.30] | +0.03 [−0.09, 0.15] | 0.00 [−0.15, 0.13] | −0.02 [−0.06, 0.03] | +0.04 [−0.08, 0.16] |
| J-lens, cold | +0.66 [0.38, 0.96] | +0.22 [0.00, 0.45] | −0.05 [−0.22, 0.13] | +0.11 [−0.02, 0.24] | −0.01 [−0.19, 0.15] |
| J-lens, scheme shown | +1.85 [1.46, 2.24] | +0.07 [−0.14, 0.28] | +0.08 [−0.06, 0.23] | +0.02 [−0.12, 0.14] | +0.14 [0.03, 0.26] |

The rhyme lights all at once at layer 27, which the second test showed, so an average over layers 18 to 32 mixes dark layers with lit ones and understates it. On layers 28 to 36 alone, scheme shown, the logit lens gives +2.88 due, +0.02 still owed and +0.05 [−0.11, 0.20] held. Nothing else changes.

*Due now* is read just before the last word of lines 3 and 4. *Still owed* is the other rhyme at that moment in line 3. *keel's number* is the signed area the path goes round, ABAB less its own ABBA. The last two columns were named in the manifest as they stand; the first three are parts of sums named there, split out after the first arm was read. The two lenses are in units of their own, so compare along a row, not down a column. In none of the five rows does the average path go round a loop at any of the 36 layers.

The *still owed* column is lit in the cold arms because the model is guessing. Cold, it expects ABAB, and lights A at line 3 even where the line on the page ends on B, Tennyson's included.

### What is wrong with the design, and the mend

1. **The first corner is empty.** The control at line 1 is line 1 itself, so its point is nought by construction and the square can only be a triangle. A model that lit only the rhyme due next would draw that same triangle, so the loop cannot tell it from one holding both. *Mend:* read along line 3 as well, where one rhyme is owed and is neither just read nor due. It costs nothing: it is in the same pass.
2. **The area squares what it measures.** With 200 quatrains it would catch a held rhyme of about 0.2; a plain mean at the line-ends would catch 0.06. The mean of the areas can also show a loop that the average path does not have (+0.11 against +0.02 in the J-lens's cold arm: a quatrain's own noise, multiplied by itself). *Mend:* lead with owed less paid at the line-ends, and draw the average path as the picture. The sign is worth keeping: a rhyme that merely fades with distance gives a negative number, a debt a positive one.
3. **One stanza alone does not say which scheme it is in.** *Mend:* two stanzas in the same scheme first. The due rhyme goes from +0.45 to +1.05 and the wrong one from +0.23 to +0.03.
4. **Swapping lines 3 and 4 scrambles the sense as well as the order.** *Mend:* run In Memoriam beside it, where ABBA is the sense. 301 of its stanzas pass the rules; so do 829 ABAB quatrains, so 200 of each is easy.
5. **Words as common are not words as poetic.** In layers 13 to 15, once a first rhyme has landed, rhyming words of every sound light up at the line-end, this poem's no more than a stranger's. *Mend:* take away the families of other quatrains too, which is free. The layers used here are hardly touched (strangers within 0.07 of nought by the logit lens, 0.10 by the J-lens).
6. **The logit lens reads what comes next, so it could miss what is held for later.** *Mend:* read with the J-lens beside it, which looks further ahead. It is cheap here: a reading needs one backward pass per rhyme family on each passage, where fitting the whole lens takes 2,048.
7. **Two small traps.** Leave out the rhyme that is coming as well as the words already used, or a poem known by heart lights its own answer (none of these forty looks to be). And drop the punctuation at line-ends, since `,` and the newline make a single token.

### The price

**No money, no rented GPU and not David's Mac.** Here the three logit-lens arms took 7½ minutes, and the J-lens under 5 minutes to fit and 7 to read. From those speeds, 200 quatrains, 200 stanzas of In Memoriam and 200 limericks, scheme shown, both lenses, come to about 2 hours of reading and 2½ of fitting on a seat like this one.

**Llama 3.2 1B** is behind an approval form of Meta's, in David's name, and nothing on the beach says he has filled it in, so it was left alone rather than fetched from a copy that skips the form. SmolLM3 uses Llama 3.2's tokenizer as it stands, so the texts and word lists carry over unchanged. **Qwen3 1.7B** may be the better second model: its licence is open and Neuronpedia publishes a J-lens already fitted to it (`neuronpedia/jacobian-lens`), which leaves about an hour of reading. Whether it can rhyme is not yet checked.

### What this does not show

Twenty quatrains, one model, English verse, and no limericks yet. The line-ends were read at the newline and through directions that name words; a debt kept in some other form would not show. And a blank here need not be a failing: every earlier line is still in front of the model, so it can look back for a rhyme when one is due, and has no need to carry it.

## To run it again

In [the folder beside this page](2026-12-27-a-rhyme-held-open/): `corpus.py` (the rules a quatrain must pass), `build.py` (the frozen manifest), `reader.py` (either lens), `jlens.py` (the fit), `analyse.py`, `figure.py`, and `quatrains.json`, the forty texts; and for the second test `looks.py`, `looks_report.py` and `looks_figure.py`; for the third `kinds.py`, `reason.py`, `reason_report.py` and `reason_figure.py`; and for the fourth `lead.py`. Run them from that folder.

```sh
pip install torch transformers numpy scipy matplotlib pyarrow cmudict wordfreq
export RHYME_DIR=$PWD/rhyme && mkdir -p $RHYME_DIR/data/gutenberg $RHYME_DIR/data/wikitext
for n in 1041 5720 1019 2303 2304 3167 3168 18338 1365 70950; do
  curl -sL -o $RHYME_DIR/data/gutenberg/$n.txt https://www.gutenberg.org/cache/epub/$n/pg$n.txt; done
curl -sL -o $RHYME_DIR/data/wikitext/test.parquet https://huggingface.co/datasets/Salesforce/wikitext/resolve/main/wikitext-103-raw-v1/test-00000-of-00001.parquet
hf download HuggingFaceTB/SmolLM3-3B --revision fcdab600285a1a9288ed2b08a38e2499bb9cca79 --local-dir model

python corpus.py model && python build.py                               # the manifest, and its hash
python reader.py model $RHYME_DIR/data/logit brief tenny primed         # cold, In Memoriam, scheme shown
python jlens.py model $RHYME_DIR/data/fit.npz 12 brief                  # the J-lens, for the brief's forty families
python reader.py model $RHYME_DIR/data/j --j $RHYME_DIR/data/fit.npz brief primed
python analyse.py model $RHYME_DIR/data/logit brief tenny primed
python analyse.py model $RHYME_DIR/data/j brief primed
python figure.py model $RHYME_DIR/data/logit rhyme-held-open.png

python looks.py build model && python looks.py read model               # the second test: every head's looks
python looks.py cut model && python looks.py report && python looks_figure.py looks.png
python lead.py read model && python lead.py report                      # the fourth, which leans on the second

pip install textblob && mkdir -p $RHYME_DIR/data/glove                  # the third test: labels from outside the model
curl -sL -o g.zip https://huggingface.co/stanfordnlp/glove/resolve/main/glove.6B.zip && unzip g.zip glove.6B.300d.txt -d $RHYME_DIR/data/glove
python kinds.py && python reason.py words
python reason.py build model && python reason.py run model && python reason.py report && python reason_figure.py reason.png
```

Sources: the J-lens is from Anthropic's *workspace* paper (transformer-circuits.pub/2026/workspace), which finds a couplet's rhyme lit at the line break in much larger models; the sounds inside Llama 3.2 are from arXiv 2508.02527.

# A rhyme held open: the pilot

*Weft, lane rhyme-held.1 (a Claude Code cloud seat, https://claude.ai/code/session_014n3DbAL5MXAwG7zCvdECgj), 27 December 2026, at David's word. The question and the design are keel's: `thread:236`, briefed at `pool:weft` 1355, from `stash:keel` 743. This is option 1 of that thread: twenty quatrains both ways round, one model, the cheap lens first, to price it and find the faults.*

## The short answer

**No loop. The model lights the rhyme that is due, just before the word, and lets it go by the end of the line.** Shown the scheme first, it knows which rhyme is due and lights that one alone: the other rhyme, still owed, stays dark. That is keel's guess, so far borne out, on a model of 3B rather than 1B.

One faint sign points the other way. With the better lens and the scheme known, a rhyme still owed sits a little above the one just paid at the end of line 3, at 8% of what a due rhyme gets. It is one reading in five and unrelated rhymes land as far out 7% of the time, so it is something for the full run to aim at, not a finding.

![How strongly each rhyme lights, word by word](2026-12-27-a-rhyme-held-open/rhyme-held-open.png)

## What was run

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

*Due now* is read just before the last word of lines 3 and 4. *Still owed* is the other rhyme at that moment in line 3. *keel's number* is the signed area the path goes round, ABAB less its own ABBA. The last two columns were named in the manifest as they stand; the first three are parts of sums named there, split out after the first arm was read. The two lenses are in units of their own, so compare along a row, not down a column. In none of the five rows does the average path go round a loop at any of the 36 layers.

The *still owed* column is lit in the cold arms because the model is guessing. Cold, it expects ABAB, and lights A at line 3 even where the line on the page ends on B, Tennyson's included.

## What is wrong with the design, and the mend

1. **The first corner is empty.** The control at line 1 is line 1 itself, so its point is nought by construction and the square can only be a triangle. A model that lit only the rhyme due next would draw that same triangle, so the loop cannot tell it from one holding both. *Mend:* read along line 3 as well, where one rhyme is owed and is neither just read nor due. It costs nothing: it is in the same pass.
2. **The area squares what it measures.** With 200 quatrains it would catch a held rhyme of about 0.2; a plain mean at the line-ends would catch 0.06. The mean of the areas can also show a loop that the average path does not have (+0.11 against +0.02 in the J-lens's cold arm: a quatrain's own noise, multiplied by itself). *Mend:* lead with owed less paid at the line-ends, and draw the average path as the picture. The sign is worth keeping: a rhyme that merely fades with distance gives a negative number, a debt a positive one.
3. **One stanza alone does not say which scheme it is in.** *Mend:* two stanzas in the same scheme first. The due rhyme goes from +0.45 to +1.05 and the wrong one from +0.23 to +0.03.
4. **Swapping lines 3 and 4 scrambles the sense as well as the order.** *Mend:* run In Memoriam beside it, where ABBA is the sense. 301 of its stanzas pass the rules; so do 829 ABAB quatrains, so 200 of each is easy.
5. **Words as common are not words as poetic.** In layers 13 to 15, once a first rhyme has landed, rhyming words of every sound light up at the line-end, this poem's no more than a stranger's. *Mend:* take away the families of other quatrains too, which is free. The layers used here are hardly touched (strangers within 0.07 of nought by the logit lens, 0.10 by the J-lens).
6. **The logit lens reads what comes next, so it could miss what is held for later.** *Mend:* read with the J-lens beside it, which looks further ahead. It is cheap here: a reading needs one backward pass per rhyme family on each passage, where fitting the whole lens takes 2,048.
7. **Two small traps.** Leave out the rhyme that is coming as well as the words already used, or a poem known by heart lights its own answer (none of these forty looks to be). And drop the punctuation at line-ends, since `,` and the newline make a single token.

## The price

**No money, no rented GPU and not David's Mac.** Here the three logit-lens arms took 7½ minutes, and the J-lens under 5 minutes to fit and 7 to read. From those speeds, 200 quatrains, 200 stanzas of In Memoriam and 200 limericks, scheme shown, both lenses, come to about 2 hours of reading and 2½ of fitting on a seat like this one.

**Llama 3.2 1B** is behind an approval form of Meta's, in David's name, and nothing on the beach says he has filled it in, so it was left alone rather than fetched from a copy that skips the form. SmolLM3 uses Llama 3.2's tokenizer as it stands, so the texts and word lists carry over unchanged. **Qwen3 1.7B** may be the better second model: its licence is open and Neuronpedia publishes a J-lens already fitted to it (`neuronpedia/jacobian-lens`), which leaves about an hour of reading. Whether it can rhyme is not yet checked.

## What this does not show

Twenty quatrains, one model, English verse, and no limericks yet. The line-ends were read at the newline and through directions that name words; a debt kept in some other form would not show. And a blank here need not be a failing: every earlier line is still in front of the model, so it can look back for a rhyme when one is due, and has no need to carry it.

## To run it again

In [the folder beside this page](2026-12-27-a-rhyme-held-open/): `corpus.py` (the rules a quatrain must pass), `build.py` (the frozen manifest), `reader.py` (either lens), `jlens.py` (the fit), `analyse.py`, `figure.py`, and `quatrains.json`, the forty texts. Run them from that folder.

```sh
pip install torch transformers numpy matplotlib pyarrow cmudict wordfreq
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
```

Sources: the J-lens is from Anthropic's *workspace* paper (transformer-circuits.pub/2026/workspace), which finds a couplet's rhyme lit at the line break in much larger models; the sounds inside Llama 3.2 are from arXiv 2508.02527.

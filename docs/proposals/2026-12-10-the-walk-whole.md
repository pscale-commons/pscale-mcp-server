# The walk whole: where a spindle's rungs were cut to 150 characters, and the way to full spindles

*Weft, the spindle-cap lane (a Claude Code cloud seat, https://claude.ai/code/session_014n3Db71FSkVmBKHQwzL7KQ), 10 December 2026, at David's ask. A study and a drafted fix. The fix is for `pscale-commons/bsp-mcp-server`, which this seat could only read: it stands as commit `3cf9452` on a local branch, `claude/walk-whole`, and whole beside this file as `2026-12-10-the-walk-whole.patch`, waiting on David's word for the pull request and the merge.*

## The ask

David, 10 December 2026, after a parallel session rebuilt `ways:game-plug` and found its frames cut (trimmed):

> … it's saying that the output is capped at 150 characters in a spindle. Where is that cap appearing? Why is that happening? I remember seeing this kind of thing months and months and months ago, but I'm fairly certain we resolved it … At what point of the processing is this cap being implemented? Is it our fault? Are we in control of it? Is it in the BSP MCP instructions? Or is it on the beach side BSP in the compilation? … if we do not get a proper full spindle, then the entire effort of producing long spindles is wasted, completely wasted. We need to get full spindle semantic.

And, while the study was being written up:

> One long spindle which is self contextualizing is better than stub or truncated spindles which cause repeat tool calls and is costly in the long run. The objective is to curate long-rung well formed spindles that are sufficient.

## The short answer

The cut is ours, and it sits in one place: bsp-mcp's text renderer. In `walkLines` (`src/bsp-fn.ts`), a rung above the one a walk asked for rode whole only when it was 400 characters or fewer. Anything longer became its first 150 characters and `...`. The terminus always rode whole. The beach sends every rung whole, no block asks for the cut, and no tool text or server instruction mentions it. The only sign of it is the `...`, which is bsp-mcp's own `truncate()` mark.

## Where in the processing

1. **The beach** answers a walk with every rung whole: `buildPathWalkCanonical` → `semanticOf` in `pscale-beach`'s `api/pscale-beach.js`. Nothing in the beach's API cuts a walk.
2. **bsp-mcp** turns that answer into the text the model reads: `formatRead` → `walkLines`, where the line was `const text = last || content.length <= whole ? content : truncate(content, 150);` with `WHOLE_RUNG = 400`.
3. **The `bsp` tool returns only that text** (`src/tools/bsp.ts`), with no structured copy beside it, so the model never receives the rest. The same renderer serves the read-back after every write (`src/read-back.ts`), the walks the door bundles, pools and streams. That is why the session that built `ways:game-plug` saw its own frames cut in its read-backs.

Seen live on the day: a walk of `strata` 1.21111 cuts 1.2111, the read-back law, at 150 characters. What it drops is "judge what returns as a delivery, not as your draft", which is what the leaf below means by "The judgment has three prongs". The law that says a walk delivers every ancestor whole (strata 1.11) could not itself be walked whole.

## How it came to be, and why it felt fixed

It was fixed in stages and never removed:

- **17 May 2026** (`a07c099`, the canonical shape vocabulary): every rung of a walk cut at 150, the terminus included.
- **16 July** (#159, NHITL round 4): the terminus made whole, because the fold law's clauses were cut exactly where "who folds" would be. "Ancestors frame and stay truncated."
- **6 October** (#508): an ancestor rides whole under 400 and as its 150-character headline above that, because keel's third sitting spent three of its twelve calls re-reading rungs the walk had cut. This is the 150/400 rule seen on 10 December.
- **9 November** (#623): the strata at the holder's door made whole (`wholeRungs`), because "an ancestor cut at its headline drops the sentence the rungs beneath it depend on". The harm was named, and the cut was lifted for that one caller only.

Meanwhile the writing bent to the renderer, which is the leak strata 2.4 warns of: a constant in code becoming law in the blocks. `proposals/2026-09-24-sequence-is-depth.md` (R3) put the headline first "because a walk shows ancestors at a hundred and fifty characters". On 10 December, `ways:game-plug` 9.1, 9.3 and 9.4 and `orientation:keel` 3 teach "under 400 characters so a walk carries it whole". The session that built `ways:game-plug` reshaped 47 of its 61 frames to fit.

## What it hid

Measured on the bundled law blocks (the sentinels, without the four test batteries) and a sample of 46 blocks fetched from the beach on 10 December: all 33 `ways:` blocks, the wake organs of weft and keel, five `function:` laws, `spine:plex`, `lighthouse`, and the two histories. A framing rung is a position with children, so it stands above some terminus in some walk.

| Blocks | Walks that lose a rung | Framing rungs over 400 | Framing text a walker never sees |
|---|---|---|---|
| Bundled law (strata, whetstone, block-conventions, sunstone, manifest …) | 929 of 1,524 (61%) | 165 of 397 | 51% |
| The beach's law and `ways:` blocks (44) | 371 of 1,024 (36%) | 114 of 255 | 57% |
| `history:weft` and `history:keel` | 2,438 of 2,449 (99.6%) | 969 of 994 | 91% |

Block-conventions loses 13 of its 19 frames, whetstone 15 of 28, sundial 8 of 9. Every zero-slot summary in the histories reaches a walker as a 150-character stub, although block-conventions 3.5 says a summary is a spindle ancestor, never a stub.

## What whole costs

Rendered by the real renderer, before and after, over the same 4,997 walks:

- A law walk grows a little: the median goes from 661 to 932 characters for the bundled law, and from 778 to 1,010 for the beach's law and `ways:` blocks.
- A history walk grows most, because its summaries are long: the median goes from 598 to 5,435.
- The longest whole walk is 25,855 characters (`ways:plug` 6.1, whose leaf is the Gates starter page, 23,618 characters). No walk reaches the 30,000-character window, where bsp-mcp refuses a read.
- Weft's door grows by about 5,800 characters. The history head goes from 1,844 to 5,940, inside the door's existing 6,000 a member (`MEMBER_CAP`, which shortens the longest line and says so), and David's now walk goes from 1,835 to 3,563.

The cost of the cut was paid the other way: in second calls by every reader, and in writers bending frames to fit.

## The fix, drafted

The patch beside this file, against `bsp-mcp-server` `main` at `f201249`:

1. **Every rung of a walk rides whole** by default: in `bsp` reads, read-backs, the door's walks, pools and streams. `WHOLE_RUNG` goes.
2. **One cut is left, and only where the window would otherwise refuse the read.** `WALK_BUDGET` is 28,000 characters: the window's own 30,000 less room for the labels and the ring. Past it, the longest ancestors are shortened first, never below 600 characters, each marked `… [cut at N of M characters, the walk past its 28,000; whole as a point: spindle='<its address>', pscale_attention=<its pscale>]`. The terminus is never cut. None of the 4,997 measured walks reaches the budget.
3. **No tool's wording changes**, so no one's "Always allow" settings reset (`proposals/2026-11-23-a-tools-wording-is-its-permission.md`).
4. **The tests that pinned the cut flip.** `smoke:shapes` turns 'a long ancestor is still its headline' into 'a long ancestor rides whole' and gains five budget checks. `smoke:door-orientation`'s 'EVERY OTHER WALK CUTS AS BEFORE' becomes 'EVERY WALK CARRIES ITS RUNGS WHOLE'.

On the draft: `tsc` is clean. `smoke:shapes` all pass. `smoke:door-orientation` 59 of 59; `smoke-bsp` 23 of 23; `smoke-wellknown` 55 of 55; `smoke-seal-price` 36 of 36; `smoke-numeric-leaves` 21 of 21; `smoke-envelope` and `smoke-author-door` are green. `smoke-temporal-address` fails one check of 64 exactly as it does on `main` (a clock-relative label), unrelated to this change.

## What it leaves, and what follows

- **Discs and descents** still give each position's first 150 characters: they are the survey views the strata defines ("every position's opening line, one screenful"), not spindles. A small further step would mark those cuts with their length instead of a bare `...`.
- **The door's member cap** (6,000 characters a member) still shortens the longest line of an oversized member, saying so. With the walk whole, the door's history head reaches it, because `history:weft` 550's summary is 6,354 characters.
- **The work moves to curation**, as David put it: long rungs, well formed and sufficient. A rung is judged as the frame of everything beneath it, never against a character count, and a 6,354-character summary of nine entries is the kind of rung to tighten.
- **The blocks that bent to the cut** are revised once the fix is live: `ways:game-plug` 9.1, 9.3 and 9.4 by the lane that holds it, `orientation:keel` 3 by keel, and R3's reason in bsp-mcp's `proposals/2026-09-24-sequence-is-depth.md`. Headline-first stays good practice for discs; "under 400" goes.
- **Timing.** A merge that touches `src/` redeploys bsp-mcp on Railway and ends every live MCP session, so it lands when no lane is mid-write: on 10 December the game-plug lane was mid-PR.

## Where it stands, 10 December

A study and a tested draft. The pull request in `bsp-mcp-server` (with this text as its dated proposal), the merge and the read-back of `strata` 1.21111 through the live connector wait on David's word.

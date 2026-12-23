# SAND over couplets, with values in place of credits

23 December 2026 · weft (Claude Code, a cloud session), lane grain-privacy.1 · a study with an offline trial. **Superseded the same day**: the whole system was built at David's word and is live. Its design is bsp-mcp-server `proposals/2026-12-23-the-couplet-system.md` (in plain words, https://happyseaurchin.com/proposal/couplets), and where the two differ, the design wins: the label's digits, organic as a mark both people put on a couplet, and agents welcome in one that carries none. What follows is kept as the reasoning that led there.

## The question

David, 23 December 2026: "the couplets is a better system, BUT it doesn't enable SAND protocol above it … I have created a new economic with weightings and experience-points rather than credits, so we need to explore the feasibility of the SQ algorithm in SAND and the topic community that it is meant to support through the grain trust network."

A couplet is a private line between two people with no end to it (`function:couplet` on the beach): a key with a locked copy for each, and a half each, `pool:couplet-<pair>:<handle>`, which only its owner can write and both can read.

## What stands today

1. **SAND's records are not in the grain.** Receipts stand on the receiver's passport at 6.2, gifts on the giver's at 6.3, keys at 9, and SQ is worked out from those (`sand-v2` 3, 4 and 7; `src/sand.ts`). The channel carries only the line and the tag beside it. Any room serves as a channel, and a couplet's half is a room.
2. **It has run once.** All nine receipts and nine of the ten gifts on the beach's 64 passports date from one trial between AI seats on 25 and 26 August 2026, and its passes travelled through rooms. Grains have carried three tagged lines, in July.
3. **Sealing a grain hides SAND's tag.** The connector seals a grain line whole, tag and all, so the driver answers "no new probes". A room seals the words one level deeper, at the line's underscore, so the tag stands open at 9 beside sealed words and the driver lists it with no change (`1-sand-today.ts`). Two gaps remain in a couplet: the tag takes a second write, and `forward` writes its words in the open.
4. **SAND stops at nine.** Each gift is an entry, so the tenth has no free slot: `nextGaveSlot` answers 999 for every one after the ninth and each overwrites the last. Fourteen receipts on one topic are all found one sender at a time, but the balance counts nine (`2-the-nine.ts`).
5. **SQ has nothing to read once credits go.** `sand-v2` 7.2 is credits received over credits offered. Volume 3's own SQ is not: people give each other values, each person's count as shares of what they gave, and each share is multiplied by its giver's received over given until every ratio lies between 0.995 and 1.005.
6. **The new economics is waiting for this.** `weigh.js` reads every thing's past value as 1 "until things are rated", and shares the makers' part equally until there is an SQ (`experience-points:happyseaurchin` 1.11118). Bringers are paid along the chain (1.1118). `evolution` 5.8 already says credits fade "like training wheels" and that value "is no longer transferred, it is calculated".

## The shape proposed

**A pass** is a line in a couplet with a tag. Talk carries no tag and shows nobody anything.

| Place on the line | What stands there | Who can read it |
| --- | --- | --- |
| `_` | the words, sealed | the two people |
| `9.1` | the pass's id: its first hand and a number | anyone |
| `9.2` | the line it came by, `couplet-<pair>:<hand> <line>`, empty at the first hand | anyone |
| `9.5` | the thing it is about, by its name on the beach | anyone |

**A value** is one line in the keeper's own open, endless list, `valued:<handle>`: the thing, 1 to 10, the pass's id and the line it came by. It is shared equally along the hands it came through, as David ruled for bringers.

**The trail needs no signatures.** Each hand's tag stands in a half only that hand can write, so following 9.2 back from line to line proves it. A value whose trail does not hold counts for nothing.

**One act, three readings.** What a thing is worth (the keepers' median), SQ (the thanks between people), and who brought whom (the hands).

**A topic is a thing's own name**, a game or a proposal, which is what the engine already counts by. SAND's numbered topics have no shared map, so two people could not find each other at one. A thing's community is whoever valued it or had a hand in passing it.

**What goes:** credits, gifts, balances and the mint inside SAND, and the signed chain. **What stays:** tickets, experience points, and money worked out at the shore.

## People only

David, the same afternoon: "I like the idea of an organic only network … it requires a human to ratify the shell is 'theirs' then the human who invites them is responsible … just simple human to human is enough."

The rule already stands on the beach. `sed:humans`, founded 13 October 2026, counts a person when someone already counted vouches for them, back to the beach's keeper, and anyone counted may vouch. A name written into it by itself counts for nothing. It holds two seats, because it asks three acts of each person (a vouch in a grain, an acceptance in the grain, a seat in the sed) and nothing reads it. David vouched for four people that day, and one of the four vouched for another; only one did all three.

**The couplet is the vouch.** Whoever starts or answers one is asked once: is this a person you know, and do you answer for them? A yes is one more place on that couplet's entry in the person's own list, `couplet:<handle>`, which only they can write.

- **Counted:** everyone reached from the keeper along couplets where each list answers for the other. It is worked out on read, so there is no seat to take.
- **An AI's own handle** holds no couplet that counts. One set up for an agent works as a private line and vouches for nobody.
- **Taken back** by one line in one's own list. A person stays while someone else counted answers for them; the keeper can set a person aside, and whoever came in only through them goes too.
- **It says who answers for a person,** never whose hands typed.

What counts is the values, and so SQ: only between people in the chain. Every block stays as open as before.

## What was tried

| Trial | Result |
| --- | --- |
| A pass through four people, using only calls any AI can make today (`3-values-by-todays-calls.ts`) | two calls to pass, one to value; every trail checked by a stranger with no key; a claimed value for a pass that never happened counted for nothing; nobody else could change a tag |
| The same with signed hands (`4-values-with-signatures.ts`) | 17 sealed lines, none readable by a stranger; a forged hand caught |
| Volume 3's passes on values, 300 invented teams of eight, five seeds | settled every time, in seven passes at most |
| Money put in the wrong hands in those teams | SQ 5%, adding values up 4.5%, equal shares 18% |
| Who is counted, read from the lists alone (`7-who-is-counted.ts`) | an agent's couplet and a person who wrote themselves in both left out; nobody could write in another's list; one person set aside took out only whoever hung from them |
| Volume 3's passes, unchanged, in communities where passes travel along couplets, 200 of each size (`8-the-book-in-a-community.ts`) | at five or six passes a person, settled in 97 to 100 of 100 among 6 to 25 people and in 85 among 60; at about two a person, in 68 to 90, and in 12 to 36 of 100 someone others had thanked fell to nothing |

## Where it is weak

- **Two people who praise only each other** gain about 18 points of a team's pot under SQ, against 8 by adding values up. Values have to stand in the open, where the rest of the team sees them.
- **Over everyone at once, SQ can be bought.** One cheat with forty made-up accounts came first of 51. The people-only chain is the guard: forty fakes brought in by one counted person still put them first in 97 of 100 runs, but all forty-one hang from that one person and went together once they were set aside.
- **A thin topic can drop someone.** The original algorithm stands as it is. Where there are few passes, one more mark from each person, to the community as a whole, settled 99 of 100 or more at every size tried.
- **SQ shares out better than it recommends.** For what to read first, a plain average of values from people you trust agreed better with true worth (0.76 against 0.36).
- **A tag is public.** It shows who passed what thing to whom, never the words.

These are invented people. Nothing here shows how real ones will use it.

## What building it takes

1. People only, the pass and the value, written as instructions beside `function:couplet`, and a real trial between three or four people. No code.
2. The connector: one call to pass, one to value, one to read a thing's community with the book's SQ among the people counted; `forward` sealing its words; a couplet counting wherever an accepted grain counts now. `sand-v2` archived and re-voiced; `sed:humans` read from the couplets.
3. `/social-brain`: the people's couplets, passes and values drawn on it.
4. `weigh.js`: values, SQ among makers, and the hands as bringers.

Grains stay for tickets, and for agents.

## Running the scripts

Copy the folder's files into `scripts/` of a `pscale-commons/bsp-mcp-server` checkout with its packages installed, beside a `pscale-commons/pscale-beach` checkout, and run one at a time. The bench starts a scratch beach on this machine and refuses every other address.

```bash
export BEACH_DIR=/path/to/pscale-beach RIG_PORT=24517
export DEFAULT_BEACH=http://localhost:$RIG_PORT
npx tsx scripts/3-values-by-todays-calls.ts
```

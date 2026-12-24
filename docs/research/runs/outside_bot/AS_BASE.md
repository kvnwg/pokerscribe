# Should the outside bot's file B be our base?

24 December 2026, $0. **Status: part 1 is read at 3,000 of 6,000 sessions; the other half is being played.** The final word needs fcpa6.

**So far B holds up at our weak tables: 0.78 ± 0.42 bb/100 behind R4 over the three kinds.** That rules out "No" by part 1. Whether it is "Yes, as it is" or
"Only with the council on top" is still open there: two of the three lower bounds are just below -2.

B runs again, on the session that has its source. Its file was gone there too and was fetched again with the same script, all checksums right.
The short run (seed 1,316,640) had no illegal move and no unusable answer. The attackers' check on B passed: with `?suits=on` all 7,647
decisions had exactly the seat's chances, with `?suits=off` all 1,155.

## Needs a decision

| What stops it | What would free it |
| --- | --- |
| **fcpa6 plays R+ before the flop**, and R+'s file (5.9 GB) isn't here. With another file there its figures can't be set beside the exam's | R+'s file and card tables, or only its play before the flop, which is all that fcpa6 reads of it. wide-T doesn't need it |

## Found on the way

**Our adapter can't see when B has no stored answer.** In one and the same match, against five calling stations, the author's program counted
34% of B's decisions without one (`results/bench-station.txt`). Ours counted 0 of 211,955 (`results/station.json`). So "always with a stored
answer", in `full_size/RESULTS.md` and in the exam's `first/RESULTS.md`, **isn't shown**. Their scores aren't touched.

**Why, now read in the source: its server never says so.** (`sharingan-1/search/src/bp.rs`, `dist`; `arena/bench/src/bp.rs`, `fallback_action`.)
"fallback" is only for a hand it can't follow. If the situation just isn't in the file, it plays a **simple rule** and still says "blueprint". The rule
deals 400 random endings and compares its chance to win with the price: fold, call, or bet about the pot.

- **How to see it from outside.** The rule gives one move, with chance 1. A stored answer lists every move of the menu, those with chance 0
  too. So exactly one listed chance means "not stored". The adapter counts that now ("blueprint: not stored"), with a test.
- **The count is right.** One of B among five calling stations again, 5,000 deals: 34.08% without a stored answer. The author's program said 34.16%.
- **At our weak kinds it hardly happens:** 0.1 to 0.4% of the decisions in the short run. There B plays from its file.
- **For the attackers' shortcut.** The rule's random endings depend on the exact cards, suits too. So where nothing is stored, `?suits=on` need not be
  exact. In the check it always was.

## The reading, fixed before the first real session

B minus R4 at the weak tables, both seeds together. fcpa6: what it wins from B minus what it wins from R+, on the same deals.

| Word | When |
| --- | --- |
| **"Yes, as it is"** | At each weak kind the lower 95% bound of B minus R4 is above -2, and fcpa6 wins at most 10 more from B than from R+ (estimate). It would probably pass the exam by itself |
| **"Only with the council on top"** | Worse than that at some kind, but the average over the three kinds is above -8, and the same fcpa6 condition. (The council wins 11 to 14 there, on any file) |
| **"No"** | The average is below -8, or fcpa6 wins more than 10 more by 2 errors |
| Open | Anything else, and what is missing |

The rule is code: `as_base/read.py`, with tests. **One thing to know about the second word:** the council itself doesn't pass the attackers' limit
today. Without memory fcpa6 wins 14.9 ± 2.7 more from it, and 10 are allowed (#351).

## Part 1: weaker players

**Half time, 3,000 sessions a kind and seed** (18,000 in all), B minus R4, bb/100. R4 played 18,000 sessions at each table in the exam.

| Kind | Seed 1,316,710 | Seed 1,316,711 | Both | Lower 95% bound (bar: above -2) |
| --- | --- | --- | --- | --- |
| formula | -1.68 ± 0.94 | -0.38 ± 0.93 | -1.03 ± 0.66 | -2.33 |
| amateur | +0.98 ± 1.07 | -0.95 ± 1.09 | +0.02 ± 0.76 | -1.48 |
| learned | -0.72 ± 1.07 | -1.93 ± 1.06 | -1.32 ± 0.75 | -2.79 |
| **Together** | | | **-0.78 ± 0.42** | (bar for the average: above -8) |

No illegal move, no unusable answer. B had no stored answer in 0.28%, 0.25% and 0.17% of its decisions. L4096, the file with limps, is 2 to 6 ahead
of B at every table, as it is ahead of R4.

**How it is played.** B sits in the version's seat at the exam's tables: seeds 1,316,710 and 1,316,711, sessions from 0, 300 hands, and the exam's own
card streams (4, 5 and 6). 6,000 sessions a kind and seed, at least 3,000. The exam kept R4's first 1,000 sessions of each table one by one. Only
those can be paired with B's, the others are compared by their averages.

The short run before it uses 1,316,640, a tuning seed that this bot has used before. `exam play` refuses 1,316,931 to 1,316,950, because
they are outside the exam's ranges.

## Part 2: attackers

**Not played.** The adapter is ready: every hand is asked once in a situation, and the answers are kept. On the stand-in it gave exactly the
seat's chances at every decision. The same check on B comes first (`outside-lbr6 check`).

| Expected speed on 4 cores | Questions a deal, on the stand-in | Deals an hour, if B needs 0.6 ms a question |
| --- | --- | --- |
| fcpa6, one question for hands that differ only in the names of suits | 24,500 (20 deals) | about 1,000: 5,000 in a night |
| fcpa6, every hand by itself | 102,000 (one deal) | about 240 |
| wide-T, with the shortcut | 123,000 (one deal) | about 200: too few to read |

Not B's own figures: the stand-in bets differently. The shortcut holds only if B treats suits alike, and the check tests that too. **One
question a card group** would be faster still. Whether B's program tells its groups is the first thing to look up in its source.

## Part 3: our own reader of B's file

An outline from `WHY_AND_WHAT_NOW.md`, not checked against the source again. The days are guesses.

| Order | To write | Days |
| --- | --- | --- |
| 1 | Open the file as it is: find a situation by its scrambled key, read its chances (one byte each) | 1 |
| 2 | Their numbering of situations: which bets are in the tree, and how a hand's history becomes a key | 1 |
| 3 | Their card groups, 200 a street, in our format | 1 |
| 4 | Their reading of bets that aren't in the tree, and their rule for a missing answer | 1 |
| 5 | The proof: the same chances as their program on a million questions, then the match of #346 again, the same to the last digit | 1 |
| 6 | A name for it in our programs, so that the exam, the attackers and the council can use it | 0.5 to 1 |
| **Together** | | **5 to 6 days, $0**, then an exam: **$2 to $4** |

The proof comes piece by piece: after steps 1 to 3 every hand without strange bets must already agree. If it doesn't, stop there.

**What the exam then needs:**

- **Strangers: nothing new to train.** B stops being one. But R4 and our second stranger both sort cards differently from B and from each other,
  so for a version built on B they are two full-size strangers. Today's exam measures "stranger" against R+'s card tables. For B it
  would have to be measured against B's: the owner's decision.
- **BR6 can't run.** It trains inside the whole tree, 114 GB for B. The exam's rule for another tree already says that fcpa6 and wide-T
  decide then. But only BR6 found the planted hole `cut`. The audit's plan names the learned attacker (ABR6) in its place, once that has passed its own check.
- **The machine:** 28.3 GB more disk, and the file in memory.

**What can never be done with this file:**

- Train it further. The numbers that needs aren't in it and aren't published.
- Repair a hole in it. We can only play over it, with the council or with search.
- Search on the flop, or BR6, as they work today.
- Other stacks than 100 big blinds, antes, straddles or rake: it never saw them.
- Be the exam's stranger again. Its author's bigger files are its relatives.

## The kit

`as_base/weak.sh` (part 1) and `as_base/attack.sh` (part 2) play in parts, inside the lock of `offline.sh`, and go on after a stop. `as_base/read.py` reads
both. Once B's program is built as in `README.md`, "Steps":

```bash
R=docs/research/runs/outside_bot; (cd engine && cargo build --release -p exam -p outside); $R/serve.sh ~/outside 8391 --no-search &
$R/as_base/weak.sh ~/outside 8391 ~/try 50 1316640 50                # speed, and no illegal move
$R/offline.sh ~/outside engine/target/release/outside-lbr6 check "127.0.0.1:8391?suits=on" 400 1316933
$R/as_base/weak.sh ~/outside 8391 ~/weak                             # part 1
$R/as_base/attack.sh ~/outside "127.0.0.1:8391?suits=on" ~/attack fcpa6 "blueprint:R_PLUS.bps?tables=K200&read=never-all-in+near-all-in"
python3 -I $R/as_base/read.py ~/weak                                 # and the folder of the exam's raw files, once they are in
```

# Should the outside bot's file B be our base?

24 December 2026, $0. **Status: part 1 is read. Of part 2 only the speed is measured, so the final word is still open.**

**B holds up at our weak tables: 0.68 ± 0.32 bb/100 behind R4 over the three kinds.** So part 1 doesn't say "No". It says **"Only with the council on
top"**, and only just: one of the three bounds, at the learned players, is -2.59, and "Yes, as it is" needs -2. That word stands only if
fcpa6 wins at most 10 more from B than from R+, which nobody has measured.

B runs again, on the session that has its source. Its file was gone there too and was fetched again with the same script, all checksums right.
The short run (seed 1,316,640) had no illegal move and no unusable answer. The attackers' check on B passed: with `?suits=on` all 7,647
decisions had exactly the seat's chances, with `?suits=off` all 1,155.

## Needs a decision

| What stops it | What would free it |
| --- | --- |
| **fcpa6 plays R+ before the flop**, and R+'s file (5.9 GB) isn't here. The speed is no longer the problem (part 2). With another file there its figures can't be set beside the exam's | R+'s file and card tables, or only its play before the flop, which is all that fcpa6 reads of it. wide-T doesn't need it |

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
- **At our weak kinds it hardly happens:** 0.29% (formula), 0.25% (amateur) and 0.17% (learned) of the decisions. There B plays from its file.
  With the amateurs, the 0.19% of hands with such a decision cost B 3.0 bb/100 in all. That is about 16 big blinds a hand. Such hands
  may just be expensive ones, so this doesn't show that the rule plays them badly, but it is the first place to look.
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

**All 6,000 sessions a kind and seed** (36,000 in all, 10.8 million hands), B minus R4, bb/100. R4 played 18,000 sessions at each table in the exam.

| Kind | Seed 1,316,710 | Seed 1,316,711 | Both | Lower 95% bound (bar: above -2) |
| --- | --- | --- | --- | --- |
| formula | -1.14 ± 0.71 | +0.41 ± 0.71 | -0.36 ± 0.50 | -1.35 |
| amateur | +0.18 ± 0.81 | -0.65 ± 0.84 | -0.23 ± 0.58 | -1.38 |
| learned | -1.03 ± 0.82 | -1.87 ± 0.82 | -1.45 ± 0.58 | **-2.59** |
| **Together** | | | **-0.68 ± 0.32** | (bar for the average: above -8) |

At half time it was -0.78 ± 0.42. No illegal move, no unusable answer. L4096, the file with limps, is 2.8 to 6.0 ahead of B at every table. Raw
results: `as_base/results/`.

**How it is played.** B sits in the version's seat at the exam's tables: seeds 1,316,710 and 1,316,711, sessions from 0, 300 hands, and the exam's own
card streams (4, 5 and 6). 6,000 sessions a kind and seed, at least 3,000. The exam kept R4's first 1,000 sessions of each table one by one. Only
those can be paired with B's, the others are compared by their averages.

The short run before it uses 1,316,640, a tuning seed that this bot has used before. `exam play` refuses 1,316,931 to 1,316,950, because
they are outside the exam's ranges.

## Part 2: attackers

**Only the speed is measured**, on the tuning seed 1,316,640. What the attackers won there is far too few deals to read. The check on B passed
(top of the page). fcpa6 played a lab file of ours before the flop instead of R+, so its number of questions may shift a little.

| With `?suits=on` | Sample | Questions a deal | Time a question, here | Time a deal, 4 cores |
| --- | --- | --- | --- | --- |
| fcpa6 | 400 deals | 1,665 | 0.27 ms | 0.44 s |
| wide-T | 40 deals | 12,600 | 0.18 ms | 2.3 s |

The time is the wall clock divided by the questions, several asked at once, the attacker's own work included. The stand-in had suggested 24,500 and
123,000 questions a deal: B's tree has far fewer.

| How long it would take | Here, 4 cores, $0 | The 64-core machine, estimate |
| --- | --- | --- |
| fcpa6, 5,000 deals | 37 minutes | |
| fcpa6, 20,000 deals | 2.5 hours | about 10 minutes |
| **fcpa6, 100,000 deals** (the promotion size) | 12 hours | **about 50 minutes** |
| wide-T, 20,000 deals | 13 hours | about 1.3 hours |
| wide-T, 22,000 deals (the promotion size) | 14 hours | about 1.4 hours |
| wide-T, 100,000 deals | 65 hours | about 6.4 hours |

The estimate takes 55,000 answers a second: that machine got 2.09 million answers from B in 38 seconds at the exam's turned tables, beside our own
seats' work. Loading and warming up come on top, and the attackers haven't been run there against B.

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

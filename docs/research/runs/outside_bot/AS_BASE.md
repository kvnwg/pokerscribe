# Should the outside bot's file B be our base?

24 December 2026, $0. **Status: nothing is measured yet. The answer is open.** The programs are built and tested on a stand-in, B's
file is on the machine with the right checksum, but B itself doesn't run here yet.

## Needs a decision

| What stops it | What would free it |
| --- | --- |
| **B's program can't be built here.** This session may read our own repository only. Its request to add B's (`markokraemer/poker-sharingan`) was refused by the session's permission check, and it didn't go around that | Somebody allows that repository for the session. Then part 1 can start after a build and the short run |
| **fcpa6 plays R+ before the flop**, and R+'s file (5.9 GB) isn't here. With another file there its figures can't be set beside the exam's | R+'s file and card tables, or only its play before the flop, which is all that fcpa6 reads of it. wide-T doesn't need it |

## Found on the way

**Our adapter can't see when B has no stored answer.** In one and the same match, against five calling stations, the author's program counted
34% of B's decisions without one (`results/bench-station.txt`). Ours counted 0 of 211,955 (`results/station.json`): the answer's `source` says
"blueprint" either way. So "it had a stored answer every time", in `full_size/RESULTS.md`, **isn't shown** (the exam's page says so by now).
Their scores aren't touched. The new code splits B's result by how it answered, but it first has to be told where B says so.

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

**Not played.** B sits in the version's seat at the exam's tables: seeds 1,316,710 and 1,316,711, sessions from 0, 300 hands, and the exam's own
card streams (4, 5 and 6). 6,000 sessions a kind and seed, at least 3,000. The exam kept R4's first 1,000 sessions of each table one by one. Only
those can be paired with B's, the others are compared by their averages. That is enough: 6,000 sessions leave an error of about 0.5 a
kind, so "yes" needs B no more than 1 behind R4 at each kind.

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

**A night's reading is coarse.** From the exam's raw files, fcpa6 against ours, minus R+ on the same deals:

| Deals from 0 on | R4 | L4096 |
| --- | --- | --- |
| 1,000 | -8.7 ± 12.2 | -4.3 ± 15.2 |
| 5,000 | +0.7 ± 5.6 | +3.3 ± 6.7 |
| All (25,000 and 100,000) | -2.6 ± 2.5 | **+8.0 ± 1.5** |

The exam refused L4096 for that last figure, and 5,000 deals don't show it. For B the error is probably 7 or more. So "no" by fcpa6 needs an estimate
of about +24, and a "yes" from one night says little. An error of 3 needs some 25,000 deals, about 25 hours. The exam itself would use more.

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

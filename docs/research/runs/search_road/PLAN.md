# The test: does full search on `big-tree` win against strangers?

**Final, 26 December 2026, 01:42 UTC, before the first counted hand.** The independent reviewer read it (`REVIEW_2_PLAN.md` on `claude/weak-seats-1`); the three lines asked for there are in. $0, free machines with 4 cores. It adopts nothing and changes no gate. ± is one standard error, bb/100.

**Read on 26 December 2026 at 09:00:02 UTC: YES.** `outside` +2.25 ± 0.47, `full` minus `river` +1.07 ± 0.52, no brake tripped. The results stand in `README.md`, what the programs printed in `results/`. The weak rows ended at 500, 450 and 450 table numbers and were cut to 450. Below, the plan as it was.

**In one sentence:** our best file plays its hands, and on the flop, turn and river of a pot of two it works its move out anew; how much more does it win than the file alone, against players who learned with other card groups?

`big-tree` itself plays here, in its small form: 0.99 GB, every number the same. The manager passed on the owner's yes to a locked copy for the test machines (26 December, 00:07 UTC; the fingerprint is in `../lab_machine/files.json`). The council isn't in this test.

## Who plays

| | |
| --- | --- |
| **`big-tree`** | Our best file: tree `six-mwi`, 200 card groups, 1,438.5 million rounds |
| **B** | The outside bot's file in its small form, 200 card groups. Somebody else's program, tree, sizes and card groups. In plain play it is 1.23 ± 0.10 ahead of `big-tree` |
| **O** | A stranger of our own making (`other.bps`): `big-tree`'s tree, its own 60 card groups, 40 minutes of training. A weaker player |
| **A** | A coarse lab file (`base.bps`): the same tree, 60 other card groups, 40 minutes |
| **`full`** | Search on the flop, turn and river in pots of two. Leaf values on the spot, no tables: `98/16/s60` on the flop (98 turn and river cards, 16 partners a hand, 60 classes of hands made for the flop), `48/400/s200` on the turn (all 48 river cards, 400 partners, 200 classes), the river to its end. The solves stop at 0.4% of the pot. 20% blind guess |
| **`river`** | Search on the river alone, the kind that failed in the exam on R4. It explains, it decides nothing |

Both searchers sit on the same file and are priced on the same hands.

**How it is counted:** by `../exam/thinker/README.md`. The searcher plays its hands. Wherever its mix of moves differs from its file's, both are played out 1,000 times with the file in the seat. The sum is on average exactly what search wins. The figure is "all hands averaged"; the plain chips on the same cards stand
beside it as a check. The unit of the error is a table number (20 hands).

| Row | In the seat | The five others | Seed | What for | Hands |
| --- | --- | --- | --- | --- | --- |
| `outside` | `big-tree` | B | 1,318,932 | **decides** | 40,000 (2,000 table numbers) |
| `strangers` | `big-tree` | O | 1,318,931 | a brake | 20,000 |
| `formula`, `amateur`, `learned` | `big-tree` | weak players, tuning seed 1,316,700 | 1,318,934 to 936 | a brake | 20,000 each |
| `copies` | `big-tree` | itself | 1,318,933 | explains | 6,000 |
| `coarse` | A | B | 1,318,937 | explains: a coarse file | 20,000 |
| `fine-other` | B | O | 1,318,938 | explains: the same search on somebody else's file | 20,000 |
| `fcpa6`, `wide-t` | five times `big-tree` | the usual attacker, alone, who knows the bot he sits with, search and all | 1,318,940 and 1,318,941 | a first look, explains | 10,000 and 1,000 |
| `slow-turn` | `big-tree` | B | 1,318,942 | explains: `full` with the turn solved to its end, beside `full` on the same hands | 4,000 |
| `told` | `big-tree` | B | 1,318,932, the hands of `outside` | explains: `full`, but told the others' true chances (below) | 12,000 (numbers 1,400 to 1,999) |
| `guess` | `big-tree` | B | 1,318,939 | explains, last: other blind shares (0.05, 0.5, and 0.2 with 0.6 after an odd size) beside `full` on the same hands | 6,000 |

**The turn's setting.** On big-tree itself, 38 practice hands among copies (the manager's machine, seed 1,318,951), a hand takes 1.76 core seconds with `48/400/s200` and 1.52 with the coarser `48/16/s60`. A strict judge says that `48/400/s200` gives up 1.1 ± 0.2% of the pot on the turn, 0.5 more than the full solve, and `48/16/s60` 0.8 more (the reviewer, 6 turns of another file). So the finer one plays.
The turn solved to its end took me 2.49 a hand (140 other hands, a busy machine); `slow-turn` shows what the shortcut costs at the table. `programs/settings_rule.md` has the whole story.

**Who plays what.** The settings, sizes and pieces stand in `programs/parts.sh`; one command a machine, `programs/helper.sh`.

| Part | Rows | Machine |
| --- | --- | --- |
| `outside`, numbers 0 to 699 | `outside` | `claude/exam-four-1` |
| `outside`, 700 to 1,399 | `outside` | `claude/better-reading-1` |
| `outside`, 1,400 to 1,999 | `outside` | this branch |
| `weak` | `formula`, `amateur`, `learned`, turn about | the manager's |
| `files` | `fine-other`, `coarse`, turn about; `big-tree`'s file isn't needed | `claude/many-cores-1` |
| `strangers` | `strangers` | the first that is free, this branch otherwise |
| `told` | `told` | this branch, after its third |
| `explain`, `attackers` | `slow-turn`, `guess`; `copies`, `wide-t`, `fcpa6` | whoever is free after that |

No new piece starts after 08:50 UTC. Rows that take turns are cut to the same number of tables. If `strangers` is short by then, it is read as long as it is, with its error.

**Before the first counted hand:** 320 practice hands at `outside` (seed 1,318,952; the same hands on every machine, `helper.sh` plays them by itself). The spread of a hand must be under 1.0 big blind, `odd` must be 0, and the plain chips must lie within 3 errors of the forks. If one of the three fails, the start waits.

**The practice, 01:58 UTC: passed.** 320 hands: spread 0.68, `odd` 0 for both searchers, the forks 1.7 errors from the plain chips (river search 1.0). The program that checks doesn't print what search won, and nobody looked. A hand took 4.4 s of thinking and a decision 8.7 s, on a machine that ran the engine's tests at the same time; the longest fork took 86 s.
So a third of this table takes 2.5 to 4 hours, not two.

**The row `told`** (added at 02:06 UTC, before any of its hands and before any counted hand was looked at). The searcher is `full`, but it reads the others' moves by the outside bot's own chances, not by our file's, and needs no blind guess. Nobody has that at a real table. It plays the same hands as `outside`, so the two are compared hand by hand. It can't change the
verdict. It says what to do after it: if `full` isn't good enough and `told` is clearly ahead of it, the guess of the others' hands is what has to be repaired. If `told` isn't above zero either, thinking on the flop and turn has nothing to win here, however good the guess. The option (`told=NAME`, `engine/crates/search/src/over.rs`) was a patch of its own while the deciding
rows played, so their engine stayed untouched. It went into the branch's engine at 06:05 UTC. With the option unnamed that engine plays 60 practice hands (seed 1,318,953) exactly as the deciding rows' engine did, all 16 forks and every figure, so a second half would be played by the same bot.

**The size of `outside`:** in practice hands among copies the win of a hand spreads by 0.4 to 1.2 big blinds. At 0.7 an error of 0.35 needs 40,000 hands. By the times among copies that is about 20 core hours; by the practice among the outside bot it is 30 to 50, 2.5 to 4 hours on three machines.

## How it is read (written before any counted hand)

Only `full` is judged. The rows are opened once, when `outside` has its full length, or at 09:00 UTC with the table numbers it has by then. (Added at 04:27 UTC, before any was opened: all five together at 09:00 UTC, also when `outside` is full earlier. `programs/verdict.py` refuses before that.)

**Made plain at 03:12 UTC, while every counted row was still closed:** `outside` will be complete hours before the brakes. The rows are opened **together, when all five judged rows have ended**, which is 09:00 UTC at the latest. Opening earlier would only make the brakes blunter. The five points are read by `programs/verdict.py`, which the manager wrote at 03:06, before anybody
had opened a row. I compared it with this rule point by point: it reads all of them as they are meant, the order too (no, then the river, then neither, then the brakes). It checks `odd` and the chips of the five judged rows; the rows that explain get the same check when they are read.

1. **Yes, search wins against strangers:** at `outside`, `full` is at least 2.5 errors above zero **and** at least +1, and none of the four brakes (`strangers` and the three weak kinds) is 2.5 errors below zero.
2. **No, stop this form of the road:** `outside` is 2.5 errors below zero, or `outside` plus 2 errors is under +1. Less than +1 isn't worth a searcher.
3. **The flop and the turn must earn it:** if `full` minus `river` at `outside` isn't above zero, there is no reason to pay for more than the river, and the road ends there too.
4. **Neither:** `outside` is played once more, as many hands on fresh table numbers. Both halves together are then read at 2.8 errors instead of 2.5, and the floor of +1 holds there too. After that it is a no. There is no third time.
5. **A brake that trips** (2.5 errors below zero) holds the yes back. That table is played once more, as many hands on fresh table numbers, and both halves together are read at 2.8 errors. Still below: no yes, and the page names the kind that beats us. Otherwise the yes stands.

`outside` decides alone because it is the only strong stranger here. That was the independent reviewer's advice (`REVIEW_1.md` on `claude/weak-seats-1`). `strangers` learned for 40 minutes: winning from it is easy.

**The brakes are blunt.** With a spread of 0.7, `strangers` and each weak kind have an error of about 0.5 and trip below about -1.2. So "no brake tripped" means "no big loss", not "no loss". With four brakes one trips by luck in 2 to 3 of 100 tests; that is what the second look is for.

**What this rule does, reckoned:** with an error of 0.35 a search that truly wins 2 gets its yes nearly always, 1.5 in 92 of 100 on the first reading (99 with the second), 1 in 50 (62). One that truly wins nothing gets a yes in fewer than 1 of 100, and a no at once in 81.

**Before it is read:** `odd` must be 0 in every row (the bot, asked about all its hands at once, says the same for the one it holds). The plain chips on the same cards must lie within 3 errors of the forks. If not, the instrument is looked at first and nothing is read as a result.

**What it can't say, whatever comes out:**

- Little about attackers (`fcpa6` and `wide-t` get short rows here, to see their price and a first figure), and nothing about the council with search under it. Both are steps of their own (`README.md`, section 4).
- Two kinds of strangers are two. The exam has more, and it judges.
- `strangers` is `big-tree`'s own tree with other card groups: a stranger in the cards, a relative in the sizes. `outside` is a stranger in everything, so where the two differ, `outside` is the one to believe.
- The exam's judging seeds aren't touched, and nothing here was tuned on a counted row. The setting was chosen by `programs/settings_rule.md` on practice flops.

## What the page must print beside the verdict (written at 04:26 UTC, all rows still closed)

A fresh session read this plan and `verdict.py` without any row (`REVIEW.md` on `claude/exam-thinker-review-1`, last part): its answer isn't wrong anywhere. It asked for four things on the page. The rule stays as it is.

1. **A yes is a yes about one stranger.** The page won't say "wins against strangers" but "wins against the outside bot". Beside it stands the quick thinker's +3.13 ± 0.37 at the same table with the same file. That bot costs almost no thinking and is known to be bad elsewhere. If `full` wins less than that, the page says so.
2. **The brakes may be blunter than reckoned above:** the reviewer saw a spread of 1.0 to 1.8 at weak tables on lab files, not 0.7, and the weak rows are shorter than planned. The page prints for each brake the figure less two errors, and names each weak kind for which a loss of 2 (what the exam refuses) isn't ruled out.
3. **The check against the plain chips is rough.** The chips' error at `outside` is about 3.5, so only a gap of about 10 would be seen. What speaks for the counting is the exact and large checks of `claude/exam-thinker-1` and its reviewer, not this one.
4. **`full` less `river` is printed with its error.** The rule asks only that it is above zero. If the two were equally good, that would happen half the time.

## Reading the rows

`programs/verdict.py` for the five judged rows. `programs/explain.py` for everything else (written at 07:30 UTC on 26 December, all counted rows still closed; it refuses before 09:00 UTC too): every row by street, `told` minus `full` and `slow-turn` minus `full` on the same hands, the quick thinker beside `full`, and the thinking time. A row whose instrument fails is named there and not read. `programs/practice_read.py` is for practice hands.

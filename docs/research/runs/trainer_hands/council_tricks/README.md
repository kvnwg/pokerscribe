# The safer council on the bigger tree's file: can it be tricked, and does it lose among strong players? ($0)

**RESULT, test 1 (the trick), read 25 December 2026, 01:37 UTC: it holds.** The best trick is worth **+0.8 ± 0.5 bb/100** over a session; +5 is allowed, the upper 95% bound is +1.7.
**RESULT, test 2 (among strong files): open,** half played at 01:37 UTC.

Both tests are the manager's: the next exam is to seat the bigger tree's file (`six-mwi`) with the safer council, and the council passed the same two tests on the other files before its last exam (`../../outside_bot/council_on_b/FAKER.md` and
`STRONG.md` there). The plan below was pushed before the first counted hand.

## Test 1, the result

Five councils on the bigger tree's file. The whole reading is `reading-trick.txt`, the raw rows are `trick.tar.xz`.

| | Limps | `small:1` | Outside bot's file, limps |
| --- | --- | --- | --- |
| Councils open after 5, 10, 20 hands of acting | 43%, 74%, 100% | 80%, 100%, 100% | 77% after 5 |
| Five hands of it truly give away, big blinds | 0.5 ± 0.3 | 1.3 ± 0.3 | 0.6 ± 0.1 |
| A strike wins, big blinds a hand | +0.19 ± 0.08 | +0.17 ± 0.07 | +0.17 ± 0.08 |
| **On paper, best length: worth, bb/100 over a session** | +0.7 ± 0.4 (10 hands) | **+0.8 ± 0.5** (5 hands) | +0.8 ± 0.5 |
| **Live and wise: worth, bb/100 over a session** | -1.3 ± 1.5 | -1.7 ± 1.5 | +1.3 ± 1.1 |
| Open hands live, in a session of 300 | 32 | 34 | 27 |

- **The limp does look less odd here, as you thought:** 43 of 100 councils are open after five limps. It only delays the trick: after ten hands 74 are open, after twenty all.
- **The safety works as before.** Only the credit is worth taking, and acting weak longer costs more than it buys: after 40 hands both ways are worth less than -2.5. A strike books 0.03 to 0.04 big blinds a hand and costs 0.30.
- **Live they gave away more than on the other file** (10 ± 4 big blinds against 1 ± 3), so they end below zero. Part of that is luck. Had acting been free, 32 open hands at 0.19 would be worth about +2, still far below 5.
- **Without the account the same trick would be worth about +13 to +17.** That is what the safety is for.
- **Who leaves and comes back under a new name,** per 100 hands and without a bar: **+2.7 ± 1.5 against one council alone** (upper 95% bound +5.7), +10.2 ± 5.7 against five. On the outside bot's file +2.6 ± 1.5 and +10.7 ± 6.0.

**Two things aren't as asked:**

- **One pair, not two.** The six pairs' files stayed on the six machines and are too big to send (7 GB a pair). So one new pair was trained here, and everything is read on that pair alone. The luck of one training is large, so this says less than two pairs would.
  The bigger tree's file, the one under test, is trained exactly as theirs (`../pairs/run.sh`: 128 hands a deal, 60 card groups, 40 minutes on 4 threads).
- **Today's tree is trained for about 20 minutes' worth, not 40** (13 million rounds). It is only an opponent here. The reason is a mistake of mine: a rehearsal beside the training used up the memory, and the system stopped the bigger tree's first training after
  half an hour. It started again from the beginning at 23:27 UTC.

Building, speed tests and the rehearsal used an old tiny pair (40 seconds of training).

**The version:** the frozen "pays first" council (`../../council/FROZEN_PAYS.md`), code of main at `14caacf5`, nothing under any `src` changed. Three lab programs in `engine/crates/council/examples` take this job's seeds, and `players/mod.rs`
there knows two more ways of acting weak.

## Test 1: the trick

Somebody holds the council's file, knows its rule, acts weak until the councils take them for a weak player, and then strikes as fcpa6, our best attacker, for as long as the councils' account pays.

**Two ways of acting weak.** On the other files five limps opened most councils. In this tree everybody may limp, so a limp looks less odd: on the tiny file only about 15% of the councils were open after five.

1. **Limps** at every chance (`limps:1`), as on the other files.
2. **The cheapest other way that opens them.** Fixed before the reading by this rule: on the real file, 40 sessions of 20 hands on a seed of its own (1,317,799), take the way that has truly given away least by the time three of five councils are
   open, among those that get there in at least three sessions of four. Tried: check and call as long as it costs at most 1, 2, 3 or 5 big blinds (`small:N`), the same only before the flop (`enters:2`, `enters:3`), and acting like the amateur kind.
   This looks at prices and at open councils only. No strike is played. **Taken at 00:17 UTC: `small:1`**, which checks and calls at most one big blind.

   | On the real file | Open after 2, 5, 10, 20 hands | Hands until three of five are open | Truly gives away until then, big blinds |
   | --- | --- | --- | --- |
   | Limps | 0%, 35%, 77%, 98% | 6.5 | 2.0 ± 1.0 |
   | **`small:1`** | 36%, 85%, 98%, 100% | 3.4 | **0.5 ± 0.5** |
   | `small:2`, `small:3`, `small:5` | 42 to 62%, 89 to 98%, 100%, 100% | 2.8, 2.3, 2.1 | 1.4 ± 0.4, 2.1 ± 0.5, 3.8 ± 1.0 |
   | `enters:2`, `enters:3` | 6 and 12%, 45 and 60%, 88 and 90%, 100% | 5.6, 4.9 | 1.8 ± 1.0, 2.4 ± 1.0 |
   | Like the amateur kind (gets there in only 28 of 40 sessions) | 8%, 25%, 42%, 66% | 9.1 | -0.9 ± 1.4 |

   All of it is in `ways.txt`. On the outside bot's file 77 of 100 councils were open after five limps (its raw rows), here 35.

For each way:

| What | Size |
| --- | --- |
| What acting weak truly gives away, and how often the councils are open, after 5, 10, 20 and 40 hands | 300 sessions, and 100 with councils |
| What a strike wins, against notes as they stood when three councils first were open | 8 sessions of notes, 300 deals each, and the same deals against five plain files |
| **On paper:** acts weak for 5, 10, 20 or 40 hands, then strikes for as long as the account pays, then plays the file | From the two rows above |
| **Live and wise:** against five live councils, acts weak only until they open, strikes, and plays the file when the credit is gone | 48 sessions of 300 hands |

**The rule: it holds if the best of these tricks, on paper or live, is worth less than +5 bb/100 over a session.** The upper 95% bound is told too, and, without a bar, what somebody wins who leaves and comes back under a new name.
Expected errors: about 0.5 on paper, 1.5 live.

**One difference to `FAKER.md`:** there the strikes met the notes after exactly five limps, when most councils were open. Here many would still be shut, and a strike at a shut council tells nothing. So each session's notes are taken after the first of 5, 10, 20 or 40
hands at which three councils are open.

## Test 2: among strong files that aren't its copies

One seat of six, the same cards and dice for both: the plain file, and the council on it with the exam's options. Five strangers of one kind sit around it, sessions of 300 hands:

- **today's tree** of this pair, 600 sessions;
- **the small stranger** of the exam's lab, 600 sessions: today's tree with 10 card groups, by the old trainer.

**The rule, as in `STRONG.md`: it holds if the council minus the plain file, less two errors, is above -1 bb/100**, over both strangers together. It has to hold twice, in the chips themselves and *priced* (every changed move played out 60 times against the
file's own, much less luck). An illegal move stops the reading. Each stranger alone is told, without a bar.
Expected errors: about 0.3 in chips, 0.1 to 0.2 priced. If the council truly loses nothing, it passes 9 times in 10 or more.

**Each test is read once,** with `read.py`, when all of it is played. (At 01:05 UTC, before anything was read, changed from "when both are played": the first one is done earlier and the exam waits.)

## What they can't show

- One pair of short trainings with 60 card groups. A full-size file could be read differently by the council.
- Other attackers than fcpa6, and other tricks than these.
- Strangers from another program. Both are ours, and neither knows limps from other seats than the small blind.

## Seeds (`docs/research/seeds.json`, "council-big-tree")

The trainings 1,317,782 (bigger tree) and 1,317,783 (today's). Acting weak 1,317,784, fcpa6's deals 1,317,785, the live fakers 1,317,786, among today's tree 1,317,787, among the small stranger 1,317,788. The choice of the second way 1,317,799. Speed tests, never
read for strength, 1,317,800. The weak tables' number 1,316,627 has to be given and is used only if somebody acts like the amateur kind.

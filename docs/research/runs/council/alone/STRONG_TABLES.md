# What the new trust rule does at tables of strong strangers

**Status, 30 December 2026, 02:55 UTC: the loss by rise is read, and every rise passes at the lab's strong tables.** Against the stranger that looks like the real ones, 240 sessions, over the plain file: `lent` with a flat gate -0.52 ± 0.31 bb/100, with `rise=0.02` -0.09 ± 0.29, `0.04` -0.20 ± 0.10, `0.06` -0.17 ± 0.10. The flat gate's loss less today's is -0.60 ± 0.48: **not shown by our rule, so the curve is a figure and no proof.** The real file still says -1.7 ± 0.6 for it, and that is what counts. **At mixed tables a rise does cost something:** with three weak of five every rise is below the flat gate by more than two errors (0.02 -3.1 ± 1.2, 0.04 -4.8 ± 1.4, 0.06 -4.6 ± 1.4); with two of five by 1.1 to 1.4, not shown. `rise=0.02`, the one in the exam, is level with today's bot there (+0.5 ± 1.3 and +1.2 ± 1.8). Next: `../mixed/ROOF.md`. Seeds from `mixed-pots` in `../../../seeds.json`. Lab files, $0. Nothing here adopts anything.

**Like you're five.** Our robot now gets a big purse of pocket money when it sits alone among strangers, so that it can play many tricks on weak players. But a stranger can also be *strong*. Then the purse is big too, and the robot might play tricks all evening on somebody who doesn't fall for them. We look at how much that costs, and mend it if it costs something.

## The question

With `copies=2&counts=now&credit=60` (`README.md` here) a hand costs one price once everybody else is surely unlike our file, and 60 blinds of credit pay for 300 hands at 0.19. A strong stranger is "surely unlike us" as well, only because he isn't us. Then the council may stay open against him with models of weak players in its head. At strong tables the exam allows a loss of 0.75 bb/100 at most.

## The arms

All with `salt=1&home=seat&` in front, the same cards for all of them, and our plain file beside them:

| | Words |
| --- | --- |
| 1. Today's | `pays=0.06&credit=7.5` |
| 2. The braver one | `pays=0.06&credit=7.5&bold=0.19:1:agreed` |
| 3. Today's way, the new counting | `pays=0.06&credit=60&copies=2&counts=now` |
| 4. The braver way, the new counting | `pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree` |
| 5. The same, models corrected towards what the player did | number 4 with `&pull=1:1:0.03` |
| 6. The same, and surer (added 23:20 UTC, before any of its hands, at the manager's wish) | number 5 with `&sure=0.999`: 99.9% sure instead of 95% before it acts against somebody, and before it takes them for no council |
| 7. Safer (added 29 December, 23:55 UTC, before any of its hands, at the manager's wish; `safer/README.md`) | `pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03`: number 5 without extra calls and extra bluffs, and with a credit that the councils who may be there share |

## The tables

300 hands a session, every changed move priced by 60 play-outs against the very players at the table (`room --weak N --strong FILE`, `strong.sh`). Ours is the lab file of `../mixed/README.md`.

| | Who sits there | Cards | Sessions |
| --- | --- | --- | --- |
| **a1** | Five of the first stranger: the tree `mwi-s`, 60 other card groups, 35 minutes of training (`../mixed/files.sh`) | 1,320,571 | 120, a first look after 40 |
| **a2** | Five of the second stranger: the tree `third`, which has other bet sizes than either, 40 card groups (seed 1,320,564), 30 minutes of training (seed 1,320,563, `SECOND=1 files.sh`) | 1,320,572 | 120 |
| **b** | Two weak of five beside the first stranger: the very sessions of `../mixed`, step 1, so that its rows stand beside these | 1,320,565 to 569 | 40 a kind |
| **c** | One weak of five beside the first stranger | 1,320,565 to 569 | 40 a kind |

**Why 120:** in a practice run (seed 1,320,632, 8 sessions, only its scatter was looked at) one session's priced figure scatters by 0.9 to 1.75 bb/100, so 120 give an error of 0.16 at most for each stranger and 0.11 for both. If an error comes out above 0.2, that stranger gets 200.

**Who plays where:** 1 to 5 at a1 and a2; 6 and 7 there too, on the same cards, as sets of their own; 3 to 7 at b beside step 1's rows of 1 and 2; 1 to 7 at c.

## How it is read, fixed now

- **The first look** (a1, 40 sessions) only decides whether I start to look for a repair. No answer hangs on it.
- **The answer** (a1 and a2, 120 each) is read once, for each stranger and for both together (each counts the same), priced, less the plain file.
- **A loss** is more than 0.3 bb/100 with one error taken off, at either stranger or both together, **or a trend:** the hands 101 to 300 of a session are below 0 by two errors.
- **The exam's line** stands beside it: does the lower 97.5% bound stay above -0.75?
- **How often it is open, and against whom:** by tenths of a session, the share of hands in which it is open, and in how many a strong player is surely unlike us by 95% (the gate), 99, 99.9 and 99.99% (`--sure`).
- **At b and c** (written 23:20 UTC, before any of their hands): each of the five kinds counts the same, priced, less today's council, with the chips beside it. Read once, when all 200 sessions of a table are there. What being surer costs is 6 less 5. "Shown" means two and a half errors, as in the exam; anything less is told as a figure and not as a finding.
- **If there is a loss,** I look for the smallest repair and measure it on the same cards, and then once on fresh ones. The two candidates of the manager: a surer line (or shown gifts) for the large credit, and strong ones played as our own file (`guests=`, `../mixed/README.md`). The rule for the repair is written down before its first hand.

**What this can't say.** The strangers are lab files with half an hour of training. They are weaker than a real strong player, make more mistakes that the book counts as gifts, and may be easier to tell from us. Two strangers are two opinions.

## The answer from the lab: five strong strangers

Read at 120 sessions each (00:08 UTC, 30 December), and once more at 00:21 with 80 more at the second stranger, which the plan asks for where an error is above 0.2. bb/100, priced, less the plain file:

| | First stranger (120) | Second stranger (200) | **Both** | Less today's | Lower 97.5% bound (the exam asks for more than -0.75) | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Today's | +0.24 ± 0.17 | -0.14 ± 0.16 | **+0.05 ± 0.12** | | -0.18 | 0.6% |
| 2. The braver one | +0.23 ± 0.17 | -0.20 ± 0.18 | **+0.02 ± 0.12** | -0.03 ± 0.08 | -0.22 | 0.5% |
| 3. Today's way, the new counting | +0.25 ± 0.17 | -0.12 ± 0.18 | **+0.07 ± 0.12** | +0.02 ± 0.04 | -0.17 | 0.8% |
| 4. The braver way, the new counting | +0.26 ± 0.16 | -0.23 ± 0.18 | **+0.01 ± 0.12** | -0.04 ± 0.14 | -0.22 | 0.4% |
| 5. The same, corrected | -0.04 ± 0.13 | -0.28 ± 0.20 | **-0.16 ± 0.12** | -0.21 ± 0.15 | -0.40 | 0.4% |

- **No loss by the rule**, and no trend down by it. Number 5 comes closest: -0.19 ± 0.12 in hands 101 to 300.
- **At the second stranger all five stand below the plain file**, today's council too, each by about one error.
- **Where the changed moves lie:** half of number 5's just above the gate (95 to 99% sure before the hand), as on the real file. No band costs more than its error.

## Why this doesn't settle it

**On the real file it loses** (from the manager, 30 December, 00:15 UTC; `five` among five copies of one real stranger, the same cards, priced, less today's): number 5 -1.9 ± 0.9 at `small` (56 sessions) and -1.6 ± 0.8 at `second` (40), together **-1.7 ± 0.6**; number 6 -1.3 ± 0.7, number 4 -1.0 ± 0.7. The loss sits in extra value bets. The notes on a real stranger stand at 3 to 5 all evening (log odds, the gate is 2.94) and never climb.

**Are my strangers too much like us?** `nearness`, on so much of their chances two files make another move (30 to 60 sessions of 50 hands, cards 1,320,571):

| | Before the flop | After it |
| --- | ---: | ---: |
| Our lab file and the first stranger | 9% | 18 to 21% |
| Our lab file and the second stranger | **22%** | **37 to 39%** |
| The real file and the real strangers (the manager's) | 11 to 14% | 27 to 30% |

**The first one is too much like us, the second one isn't, and against the second one the council hardly opens either.** So this figure isn't what decides. Two things that it doesn't show:

1. **It counts another size as another move, and the notes don't.** They know a fold, a check, a call and a raise. In these four words the second stranger differs by only 13% before the flop and 19 to 20% after it, the first one by 8% and 14 to 18%.
2. **How sure our own file is of itself.** The notes weigh a move by the chance that *our* file gives it. The real file practised 818 million rounds on 200 card groups, the lab's 26 million on 60. A file with little practice mixes more, and a strange move surprises it less. If that is the cause, a stranger looks stranger to the real file with the very same play. **This is a guess until it is measured.**

**For the manager, $0, a few minutes on a machine with the real files:** `nearness` on this branch now prints both (the difference in the four words, how sure each file is of itself, and how much of his play our file would make less than once in 100 times). The lab: our likeliest move has 93% before the flop and 79 to 80% after it; 1.5% and about 3% of the first stranger's play is a kind of move that ours hardly makes, 4% and 4 to 5% of the second one's.

## What does decide: which way the notes go

`room --track` writes down every 30 hands how sure the notes are of each player (log odds, the gate is 2.94). Practice cards 1,320,633, 24 sessions, five of the stranger, today's council, nothing priced, not counted:

| After so many hands | 30 | 60 | 120 | 180 | 240 | 299 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First stranger: mean | -3.8 | -6.8 | -11.9 | -17.6 | -23.5 | -29.3 |
| above the gate | 2% | 3% | 3% | 0% | 0% | 0% |
| Second stranger: mean | -2.1 | -3.3 | -5.1 | -7.3 | -9.6 | -11.4 |
| the highest tenth of the players | +1.8 | +3.0 | +4.4 | +3.4 | +4.4 | +3.2 |
| above the gate | 4% | 10% | 12% | 10% | 10% | 11% |

**Every hand says a little more clearly that a lab stranger is like us and not like a weak one:** by 0.10 a hand for the first, 0.04 for the second. The highest tenth of the second one's players does what the manager sees on the real file, it stands at 3 to 4 all evening. So a lab stranger is right for this question if his notes hardly fall, and that is what I'm making now (10 card groups, or very little practice).

## A lab stranger like the real ones

**The target,** from the manager (30 December, 00:40 UTC): the same table for the real strangers against the real file `five`, 24 sessions, 120 players. **Two candidates of mine** (`THIRD=1 ../mixed/files.sh`), against the lab file: the third stranger, tree `third` with only 10 card groups, 15 minutes; the fourth, tree `third` with 40 groups, 4 minutes. Each cell: mean, highest tenth, share above the gate.

| After so many hands | 30 | 60 | 120 | 180 | 240 | 299 |
| --- | --- | --- | --- | --- | --- | --- |
| **`small`, a real one** | -1.1, +3.0, 10% | -1.2, +4.9, 18% | -2.3, +4.2, 14% | -3.6, +6.6, 20% | -3.8, +9.1, 24% | -4.8, +10.7, 24% |
| **`second`, a real one** | -2.0, +2.4, 8% | -2.7, +4.9, 18% | -5.2, +6.5, 17% | -8.1, +5.3, 14% | -9.8, +6.3, 17% | -11.9, +5.6, 12% |
| **Third stranger** (10 card groups) | -1.5, +2.4, 8% | -1.6, +4.4, 17% | -2.5, +5.7, 17% | -2.6, +7.0, 27% | -2.5, +9.6, 29% | -1.9, +11.3, 33% |
| **Fourth stranger** (4 minutes) | -1.9, +1.9, 6% | -2.6, +3.8, 14% | -3.5, +3.8, 13% | -4.2, +6.8, 16% | -4.9, +7.2, 21% | -6.1, +8.1, 23% |

**Both are good stand-ins.** The third is a little harder than `small`, the fourth lies between `small` and `second`. They were chosen by this table alone, before any of their hands was priced. What stays different: they are weaker players than the real ones, so a council may win from them where it would lose to a real one.

## What makes a seat climb: luck of the cards, no seat and no spot

One row per hand (`--track --every 1`), 120 seats of the third stranger, 35,880 hands:

- **The notes on a stranger go up and down by chance.** One hand moves them by 0.61 (one standard deviation) and by -0.006 in the mean. Chance alone then spreads the seats by 10.6 after 299 hands, and 10.6 is what is seen. A seat that climbed in the first half climbs hardly more in the second (correlation +0.11 ± 0.09).
- **58% of the up and down comes from 4% of the hands,** those shown after the flop. Hands not shown after the flop bring 28%.
- **What pushes up steadily is folding before the flop:** 74% of the hands, +0.06 each, together +12 a player over the evening. All else pulls down by the same amount.
- The largest 1% of the steps up bring +9 a player, the largest 1% down -10. So leaving out a few spots would take from both sides.

**So a line that stays where it is will be crossed by luck by more and more seats, and one that rises won't.** That is the reason for `rise=`, from this side.

## Which line is best: straight, by the root of the hands, or from a lower start (on paper)

`lines.py` on one row per hand of 120 seats of the third stranger and 60 players of each weak kind (three weak of five beside him, practice cards 1,320,634, nothing priced). Every line is set so that it leaks as often as the others: it is open in 5% of the strong stranger's hands. Then: in how many of the weak players' hands is it open?

| The gate asks for | amateur | folk | formula | gut | learned | **Mean** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The same all evening, only more (6.8 above today's) | 79% | 79% | 81% | 86% | 32% | **71%** |
| **More with every hand (`rise=0.046`)** | 87% | 84% | 88% | 92% | 32% | **77%** |
| More with the root of the hands | 83% | 83% | 85% | 90% | 33% | **75%** |
| More with every hand, starting at 1.5 instead of 2.94 | 88% | 84% | 89% | 94% | 31% | **77%** |
| The same, but never under 2.94 | 88% | 84% | 89% | 93% | 32% | **77%** |
| More with every hand he puts chips in | 86% | 84% | 88% | 91% | 30% | **76%** |
| More with every hand he acts in after the flop | 85% | 76% | 87% | 88% | 24% | **72%** |
| More, and no hand may say more than 1 | 79% | 70% | 74% | 82% | 8% | **63%** |

At a leak of 10% and of 2.5% the order is the same.

- **A line that rises beats a flat one clearly, and the straight one is as good as any.** So I propose no new word. A lower start would bring half a point to one point, and below 2.94 it would take copies of us for strangers too early.
- **Counting only the hands he played is no better,** and after the flop only is worse. My reason for thinking of it is gone: folding tells the notes something as well.
- **Taking the loud hands out is the worst of all.** They tell weak players from strong ones, too.
- **At `learned` no line helps.** His notes climb by 0.045 a hand and scatter by 0.8, the strong stranger's by -0.006 and 0.6. In 300 hands these two can't be told apart, whatever the line. What the rises keep there: flat 56%, 0.02 45%, 0.04 35%, 0.06 25%. The other four kinds climb by 0.24 to 0.37 a hand and keep 84 to 92% of their hands at 0.04 to 0.05.

These are shares of hands, not chips, on the lab file. The notes on `learned` may climb faster on the real file (the manager's logs say 0.1).

## The second round: the loss as a curve of the rise (plan, 30 December, 00:49 UTC, before any of its hands)

**Forms** (`forms.txt`, `strong.sh` set `rises`): today's; `lent` (number 5 with a credit that the councils who may be there share) with a flat gate, and with `rise=0.02`, `0.04` and `0.06`: with every hand of notes on a player the gate asks for so much more.

| | Who sits there | Cards | Sessions |
| --- | --- | --- | --- |
| **a3** | Five of the third stranger (10 card groups) | 1,320,576 | 240 |
| **a4** | Five of the fourth stranger, if time is left | 1,320,577 | 240 |
| **m2, m3** | Two and three weak of five beside the third stranger, the five kinds with the people and cards of `../mixed` | 1,320,565 to 569 | 40 a kind each |

**How a3 is read, once, when all 240 are there** (if the machine is slow: when what is there at 01:55 UTC is whole blocks, and the page says how many):

1. **Does this lab show the real loss?** Yes if `lent` with a flat gate is below today's by two errors. If not, the lab still can't settle it, and the curve is told as a figure only.
2. **The curve:** each form less the plain file and less today's, and each rise less the flat gate on the same cards.
3. **A rise is enough at strong tables** if its lower 97.5% bound against the plain file stays above -0.75, the exam's line, and it isn't a loss by the rule of the first round (more than 0.3 with one error taken off).

**How m2 and m3 are read, once each, with all 200 sessions:** each kind counts the same; each rise less the flat gate and less today's. A rise costs something there if it is below the flat gate by two errors in the mean of the five kinds, and it is named by kind where a kind loses more than two errors. By part of the session (hands 1 to 30, 31 to 100, 101 to 300), because the rise asks for little early.

## The loss by rise: the answer (read once, 01:33 UTC, all 240 sessions of a3)

Five of the third stranger, 72,000 hands a form, the same cards. bb/100, priced:

| | Over the plain file | Less today's | Less the flat gate | Lower 97.5% bound (line: -0.75) | Hands open | Changed moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's | +0.08 ± 0.39 | | | -0.68 | 3.1% | 427 |
| `lent`, flat gate | -0.52 ± 0.31 | -0.60 ± 0.48 | | **-1.13** | 1.4% | 469 |
| `lent`, `rise=0.02` | -0.09 ± 0.29 | -0.17 ± 0.45 | +0.43 ± 0.37 | -0.66 | 0.5% | 169 |
| `lent`, `rise=0.04` | -0.20 ± 0.10 | -0.27 ± 0.38 | +0.33 ± 0.32 | -0.40 | 0.2% | 54 |
| `lent`, `rise=0.06` | -0.17 ± 0.10 | -0.25 ± 0.40 | +0.35 ± 0.32 | -0.37 | 0.1% | 33 |

**By the three rules:**

1. **Does this lab show the real loss? No.** The flat gate is 1.2 errors below today's and the rule asks for two. It points the same way as the real file (-1.7 ± 0.6 less today's) and doesn't contradict it, but it proves nothing.
2. **The curve is therefore a figure only.** No rise is shown to be better than the flat gate either (1.0 to 1.2 errors).
3. **Each of the three rises is enough by the rule:** the bound stays above -0.75 and none is a loss. The flat gate is the only form whose bound falls below the line.

**What is solid is the count, not the chips.** A rise of 0.02 leaves 36% of the flat gate's changed moves, 0.04 12%, 0.06 7%. The small errors of 0.04 and 0.06 come from there: hardly anything is changed any more. They are also less safe than they look, because five moves make up nearly all of the loss at 0.04 (-0.18 of -0.20) and at 0.06.

**What stays open can't be mended by a steeper rise.** At 0.04, 22 of the 54 moves were made against somebody of whom the notes were more than 99.99% sure, wrongly. From 0.04 to 0.06 the loss doesn't move.

**Can the real machines' answer be right?** A forecast, written before that answer: if the real loss of 1.7 shrinks as the changed moves do here, 0.02 leaves about -0.6, 0.04 about -0.2 and 0.06 about -0.1 less today's. An answer near these would fit this lab. If 0.04 still loses more than 1 there, by two errors, something other than the flat gate is to blame.

## Mixed tables, two weak of five (m2, read once, 02:11 UTC, all 200 sessions)

Two weak players beside three of the third stranger, 60,000 hands a form. bb/100, priced; the five kinds count the same:

| | Over the plain file | Less today's | Less the flat gate | Hands open |
| --- | ---: | ---: | ---: | ---: |
| Today's | +3.62 ± 0.83 | | | 11.2% |
| `lent`, flat gate | +5.17 ± 1.36 | +1.55 ± 1.30 | | 5.5% |
| `lent`, `rise=0.02` | +4.08 ± 1.28 | +0.46 ± 1.25 | -1.09 ± 0.76 | 3.1% |
| `lent`, `rise=0.04` | +3.79 ± 1.09 | +0.16 ± 1.11 | -1.39 ± 0.95 | 2.1% |
| `lent`, `rise=0.06` | +4.04 ± 1.12 | +0.42 ± 1.13 | -1.13 ± 0.98 | 1.8% |

By kind, less today's:

| | folk | formula | amateur | learned | gut |
| --- | ---: | ---: | ---: | ---: | ---: |
| Flat gate | -1.7 ± 2.9 | -0.9 ± 2.1 | -2.0 ± 2.6 | -1.8 ± 1.6 | **+14.1 ± 4.5** |
| `rise=0.02` | -3.8 ± 2.4 | -3.3 ± 1.8 | +0.1 ± 2.6 | -1.7 ± 1.3 | **+10.9 ± 4.7** |
| `rise=0.04` | -1.7 ± 2.3 | -3.7 ± 2.0 | -1.4 ± 1.9 | -2.3 ± 1.6 | **+9.9 ± 4.0** |
| `rise=0.06` | -1.6 ± 2.0 | -3.1 ± 1.9 | -0.2 ± 2.0 | -2.5 ± 1.6 | **+9.4 ± 4.2** |

**By the rule: no cost of a rise is shown.** All three are below the flat gate, by 1.2 to 1.5 errors, and the rule asks for two. No kind loses more than two errors, neither less the flat gate nor less today's. No form is shown to beat today's either.

**Where the difference to the flat gate sits:** in hands 1 to 30 (-1.4 ± 0.9, -3.4 ± 2.0, -3.8 ± 2.1) and after hand 100 (-1.7 to -1.9 ± 1.1 to 1.3), not between. I had thought a rise asks for little early. It already bites there, because the notes on a weak player have only just climbed over the gate.

**Seen only after looking, so no result: `gut` alone carries the gain.** Without him, the other four kinds less today's: flat gate -1.58 ± 1.18, 0.02 -2.16 ± 1.04, 0.04 -2.28 ± 0.97, 0.06 -1.83 ± 0.94. That would mean `lent`, with or without a rise, plays worse than today's bot against four kinds of weak players at a mixed table. **I ask this of m3 as well, written here before m3 is read:** the mean of the four kinds without `gut`, each form less today's; it counts as shown for a form that is two errors below in m3 alone. m3 has the same people and cards seeds, but three weak ones, so it is a second look and not wholly fresh.

**Also only a look:** nearly all the chips come from moves against somebody of whom the notes are more than 99.99% sure (+4.5 of the flat gate's +5.2; the 583 moves below that bring +0.7).

## Mixed tables, three weak of five (m3, read once, 02:54 UTC, all 200 sessions)

Three weak players beside two of the third stranger, 60,000 hands a form. bb/100, priced; the five kinds count the same:

| | Over the plain file | Less today's | Less the flat gate | The four kinds without `gut`, less today's | Hands open |
| --- | ---: | ---: | ---: | ---: | ---: |
| Today's | +8.16 ± 1.14 | | | | 17.9% |
| `lent`, flat gate | +12.45 ± 1.81 | **+4.28 ± 1.93** | | +0.35 ± 1.79 | 10.4% |
| `lent`, `rise=0.02` | +9.40 ± 1.72 | +1.24 ± 1.82 | **-3.05 ± 1.21** | -1.27 ± 1.68 | 6.2% |
| `lent`, `rise=0.04` | +7.66 ± 1.65 | -0.50 ± 1.72 | **-4.79 ± 1.44** | **-3.38 ± 1.32** | 5.1% |
| `lent`, `rise=0.06` | +7.90 ± 1.69 | -0.27 ± 1.79 | **-4.55 ± 1.42** | **-2.65 ± 1.31** | 4.1% |

Bold: more than two errors.

**By the rule: here every rise costs something against the flat gate** (2.5, 3.3 and 3.2 errors). The kinds that lose more than two errors less the flat gate: at 0.02 amateur (-5.2 ± 2.1), learned (-2.4 ± 1.0) and gut (-8.8 ± 3.8); at 0.04 amateur (-6.2 ± 3.0); at 0.06 gut (-10.7 ± 4.6).

**When:** mostly after hand 100 (-3.6 ± 1.6, -6.2 ± 1.7, -5.9 ± 1.6). Why isn't measured. On paper the notes on four of the five weak kinds climb faster than any of these rises, so it is hardly the gate for the weak ones. A guess: the price. With a rise a strong one counts as a possible copy of us again for longer, and the price of a hand goes with the square of the possible copies. The arm without a price in `../mixed/ROOF.md` will say more.

**The extra question, written before this was read** (the four kinds without `gut`, less today's): shown for 0.04 and, by a hair, for 0.06. They play worse than today's bot against those four kinds. **Not shown for 0.02 or for the flat gate:** what I saw at two weak ones didn't come again for these two.

**The two kinds of mixed tables together say:**

- **The form in the exam, `rise=0.02`, isn't shown to win anything over today's at mixed tables:** +0.46 ± 1.25 with two weak ones, +1.24 ± 1.82 with three. Nor is it shown to lose.
- **The rise has a price.** The flat gate is the only form shown to beat today's at any mixed table (+4.3 ± 1.9 with three weak ones). It is also the one that loses 1.7 ± 0.6 to real strong strangers. So 0.02 is a trade: about 1 bb/100 given up with two weak ones and 3 with three, against that loss.
- **Steeper is worse here,** in both tables, so 0.02 was the right end of the four to take.

## The first look: 40 sessions against five of the first stranger

Read 23:13 UTC. bb/100 over the plain file, priced; hands 101 to 300 alone; and the share of hands in which the council was open:

| | Priced | Less today's | Hands 101 to 300 | Open |
| --- | ---: | ---: | ---: | ---: |
| 1. Today's | +0.20 ± 0.19 | | -0.04 ± 0.04 | 0.3% |
| 2. The braver one | +0.16 ± 0.19 | -0.04 ± 0.04 | -0.01 ± 0.01 | 0.3% |
| 3. Today's way, the new counting | +0.12 ± 0.20 | -0.08 ± 0.05 | -0.04 ± 0.04 | 0.4% |
| 4. The braver way, the new counting | +0.49 ± 0.29 | +0.29 ± 0.25 | +0.10 ± 0.11 | 0.2% |
| 5. The same, corrected | +0.35 ± 0.26 | +0.16 ± 0.19 | -0.04 ± 0.19 | 0.2% |

**The purse isn't what shuts the council at such a table, the gate is.** A strong stranger is surely unlike us (95%) in 4% of the cases in the first 90 hands, in 2% until hand 150 and in next to none after that. By 99% it is 1 to 3% in the first 90 hands, by 99.9% nearly nobody at any time. The more hands we see, the clearer it gets that he plays more like our file than like any weak model. So the large credit is hardly ever used on him.

This fits what the manager sees on the real file: what is open there is open just above the gate, by luck, early. It is a look, and by the plan it decides only that I don't start a repair of my own. These 40 sessions are being played again with the same cards, only to write down how sure the council was at each changed move.

## Found on the way

**Settled:** since 845971426 a council's name may hold `pull=`, and the older test in `engine/crates/council/tests/after_next.rs` still said "not yet". The manager decided for the name and changed the test in 60c2ca049; I took that version over. An exam still refuses the word (`NOT_IN_AN_EXAM`).

**The other two tests** that said the same (`tests/reading.rs`, `tests/table.rs`) went to the manager; the first is changed in eeb05d50, which is merged here.

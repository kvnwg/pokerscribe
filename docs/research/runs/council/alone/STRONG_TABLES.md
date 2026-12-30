# What the new trust rule does at tables of strong strangers

**Status, 30 December 2026, 00:10 UTC: 120 sessions against each of two strong strangers: no form shows a loss, and the exam's line holds for all five.** The second stranger's errors are above 0.2, so by the plan it gets 80 more sessions before the answer is given. Then come numbers 6 and 7 and the mixed tables. Seeds from `mixed-pots` in `../../../seeds.json`. Lab files, $0. Nothing here adopts anything.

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

## Five strong strangers, 120 sessions each

Read 00:08 UTC, 30 December. bb/100, priced, less the plain file:

| | First stranger | Second stranger | **Both** | Less today's | Lower 97.5% bound (the exam asks for more than -0.75) | Open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1. Today's | +0.24 ± 0.17 | +0.11 ± 0.20 | **+0.18 ± 0.13** | | -0.08 | 0.6% |
| 2. The braver one | +0.23 ± 0.17 | +0.02 ± 0.23 | **+0.13 ± 0.14** | -0.05 ± 0.12 | -0.15 | 0.5% |
| 3. Today's way, the new counting | +0.25 ± 0.17 | +0.19 ± 0.23 | **+0.22 ± 0.14** | +0.05 ± 0.07 | -0.06 | 0.8% |
| 4. The braver way, the new counting | +0.26 ± 0.16 | -0.02 ± 0.23 | **+0.12 ± 0.14** | -0.06 ± 0.17 | -0.16 | 0.4% |
| 5. The same, corrected | -0.04 ± 0.13 | -0.20 ± 0.24 | **-0.12 ± 0.14** | -0.30 ± 0.17 | -0.39 | 0.4% |

- **No loss by the rule** at either stranger or both together, and no trend down in hands 101 to 300 (between -0.06 ± 0.13 and +0.21 ± 0.17).
- **Number 5 is the lowest at both strangers.** That isn't shown to be more than chance.
- **Where the changed moves lie:** the most of them just above the gate (95 to 99% sure before the hand), as the manager found on the real file. But here they cost nothing that can be seen, in no band. A few lie below it: there the hand itself pushed the council over the gate.
- **The second stranger is taken for "surely not us" more often:** 9 to 11% of the seats between hand 31 and hand 210, 6 to 7% by 99%, and 2 to 4% even by 99.9%. The first one 1 to 4%, and nearly never by 99.9%. So how often this happens depends on the stranger.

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

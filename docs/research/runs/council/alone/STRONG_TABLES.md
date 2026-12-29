# What the new trust rule does at tables of strong strangers

**Status, 29 December 2026, 22:55 UTC: the plan, before any counted hand.** Seeds from `mixed-pots` in `../../../seeds.json`. Lab files, $0. Nothing here adopts anything.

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

## The tables

300 hands a session, every changed move priced by 60 play-outs against the very players at the table (`room --weak N --strong FILE`, `strong.sh`). Ours is the lab file of `../mixed/README.md`.

| | Who sits there | Cards | Sessions |
| --- | --- | --- | --- |
| **a1** | Five of the first stranger: the tree `mwi-s`, 60 other card groups, 35 minutes of training (`../mixed/files.sh`) | 1,320,571 | 120, a first look after 40 |
| **a2** | Five of the second stranger: the tree `third`, which has other bet sizes than either, 40 card groups (seed 1,320,564), 30 minutes of training (seed 1,320,563, `SECOND=1 files.sh`) | 1,320,572 | 120 |
| **b** | Two weak of five beside the first stranger: the very sessions of `../mixed`, step 1, so that its rows stand beside these | 1,320,565 to 569 | 40 a kind |
| **c** | One weak of five beside the first stranger | 1,320,565 to 569 | 40 a kind |

**Why 120:** in a practice run (seed 1,320,632, 8 sessions, only its scatter was looked at) one session's priced figure scatters by 0.9 to 1.75 bb/100, so 120 give an error of 0.16 at most for each stranger and 0.11 for both. If an error comes out above 0.2, that stranger gets 200.

## How it is read, fixed now

- **The first look** (a1, 40 sessions) only decides whether I start to look for a repair. No answer hangs on it.
- **The answer** (a1 and a2, 120 each) is read once, for each stranger and for both together (each counts the same), priced, less the plain file.
- **A loss** is more than 0.3 bb/100 with one error taken off, at either stranger or both together, **or a trend:** the hands 101 to 300 of a session are below 0 by two errors.
- **The exam's line** stands beside it: does the lower 97.5% bound stay above -0.75?
- **How often it is open, and against whom:** by tenths of a session, the share of hands in which it is open, and in how many a strong player is surely unlike us by 95% (the gate), 99, 99.9 and 99.99% (`--sure`).
- **If there is a loss,** I look for the smallest repair and measure it on the same cards, and then once on fresh ones. The two candidates of the manager: a surer line (or shown gifts) for the large credit, and strong ones played as our own file (`guests=`, `../mixed/README.md`). The rule for the repair is written down before its first hand.

**What this can't say.** The strangers are lab files with half an hour of training. They are weaker than a real strong player, make more mistakes that the book counts as gifts, and may be easier to tell from us. Two strangers are two opinions.

## Found on the way

**A test fails since 845971426, and I left it alone.** That commit lets an agent's name ask for fitted models (`pull=` in `WEIGHED`, `engine/crates/council/src/agent.rs`), and its own new test wants that (`tests/copies.rs`). The older test `the_versions_after_the_next` (`engine/crates/council/tests/after_next.rs`, last line) says that no name may. Both can't hold. It fails the same way at the manager's newest commit, aa9dbe4e, by its text (I ran it on this branch only). If `pull=` in a name is meant, that last line has to say so; it stays out of the exam either way (`NOT_IN_AN_EXAM`).

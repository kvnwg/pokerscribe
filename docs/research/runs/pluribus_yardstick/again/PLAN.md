# The yardstick again: how far is our new whole bot ahead of a bot by Pluribus's recipe?

**Written 28 December 2026, before the first counted hand.** One rented job, about 2.4 hours and $3.60, never more than $4.50. It adopts nothing, changes no gate and switches nothing. ± is one standard error, bb/100.

**Status, 13:48 UTC: ready to launch.** No counted hand has been played. It waits for one thing: the exam closes its candidate's word ("The launch", below).

**Like you're five.** Pluribus is a famous poker robot that nobody can buy. So we built a robot after its published recipe and never change it: that is the yardstick. Our old thinking bot was a little worse than it when they met, and better against strangers. Now our bot has a new book and a helper that watches weak players. This job lets the two meet again, and says how much further we have come.

## Who plays

| | |
| --- | --- |
| **Our new bot** | Tonight's exam candidate: the file `four-flopturn`, today's council, thinking on every street after the flop. Its full name is made by the exam's own program from the exam's own settings and stands in `ours.json` (today with `GO`). Before a launch the two are held against each other, so they can't differ |
| **The yardstick** | Frozen, word for word `YARD` of `../programs/match.sh`, on the small form of `big-tree`. It has no council and never learns about anybody |

**Known so far, all on the file `big-tree`** (`../results/`): our thinking bot of 26 December without the council was 1.4 ± 0.6 behind the yardstick when they met, and 3.34 ± 0.82 ahead of it among five of the outside bot.

**Today's best bot isn't here.** It would cost a third more at the outside bot's table and the weak ones. Tonight's exam measures our new bot against it on far more hands, so "today's best against the yardstick" is this job's figure less the exam's.

## The rows

| Row | Who sits where | Hands | Seed |
| --- | --- | ---: | ---: |
| `ours-among-yards` | One of ours among five yardsticks | 240,000 | 1,320,201 |
| `yard-among-ours` | One yardstick among five of ours | 240,000 | 1,320,202 |
| `outside` | Ours, then the yardstick, among five of the outside bot, on the same hands | 225,000 | 1,320,203 |
| `formula`, `amateur`, `learned` | Ours, then the yardstick, among five weak players of each kind, on the same hands | 36,000 each | 1,320,204 to 206 |

- **Every row plays sessions of 300 hands,** as in the exam: a new table each time, and the council's notes begin anew. A session is the unit of the error.
- **The weak players** are invented people from the tuning range (seed 1,316,638, sessions from 500,000 on). Nobody has met them. Never the held-out tables, never the exam's judging people.
- **How a hand is counted** is the exam's way (`engine/crates/exam/src/forks.rs`): wherever a bot's mix of moves differs from the plain file's, both moves are played out 300 times and the difference is counted, not the luck of the cards. Pots that are small on the flop are looked at only now and then, and count for more then (under 10 big blinds; under 20 at the weak tables).
- **Every row has a cheap twin** (`...-files`): the plain files alone in the same chairs, on the same cards and then on four times as many. Nobody thinks there, so a hand costs about a thirtieth. The twin shows how lucky the files alone were on the row's cards, and that luck is taken off the row's figure, as much of it as the two have in common (the slope of the row on its twin). The mean stays the same, the luck gets less.

## The rule, written before the first counted hand

1. **It is read once,** by `read.py`, when the job is over. Nobody opens a counted row before that. `play.py` and the machine's page say only how many hands are there.
2. **Three questions, each our new bot minus the yardstick:**
   1. Face to face: half of (what ours wins among five yardsticks, less what one yardstick wins among five of ours).
   2. Among five of the outside bot.
   3. The weak tables: the mean of the three kinds, each counting the same.
3. **"Ahead" or "behind" from 2.8 errors on.** Otherwise "not told apart", with two errors to either side.
4. **A row cut by the clock** is read up to its first missing session. If `ours-among-yards`, `yard-among-ours` or `outside` has less than half of its hands, nothing is read. A weak kind with less than half is left out, and the page says so. A twin that isn't longer than its row isn't used.
5. **The instrument:** `odd` must be 0, and the plain chips must lie within 3 errors of the count. If not, the page says so before any figure.
6. **Then the real Pluribus,** as on 26 December: the sum of guesses in `../programs/estimate.py` stays as it is, the real one 2.40 ± 1.27 ahead of the yardstick. The new figures less that, for each question. It is an estimate and no result.

**What it can't say:** anything about the real Pluribus beyond that sum of guesses, or about people. Face to face is half a meeting of relatives: both files come from our own trainer.

## Before the first counted hand, on the machine

The job stops by itself if one of these fails:

- Every file and every card table is held against its sha256, by the kit.
- **The yardstick plays its digits of 26 December** (`../programs/d_practice.txt`), at least 6 of 8 to the last digit. Two may differ, because the rented processor is of another kind than ours.
- Practice hands of every row but `outside` (seeds 1,320,216 to 1,320,220, never counted): `odd` 0, and the chips near the count.

## Size, time and price

| Part | Minutes | Ended after |
| --- | ---: | ---: |
| Start and end of the machine | 13 | |
| Build and checks | 9 | 27 |
| Face to face | 75 | 90 |
| The outside bot | 27 | 35 |
| Weak tables | 18 | 25 |
| Reading | 1 | 5 |
| **Together** | **143, $3.61** | **cap $4.50** |

**Seconds a hand, measured here on small files** (a core of ours; a rented one does about 1.6 times as much): 0.8 to 0.9 where the two meet, 0.7 at the outside bot's table, 0.7 to 1.0 at the weak ones, 0.03 in a twin.

**The errors to expect:**

| Question | Wished | Expected |
| --- | ---: | ---: |
| Face to face | 0.25 | 0.25 to 0.5 |
| The outside bot | 0.35 | 0.3 to 0.4 |
| Weak tables together | 1.0 | 0.8 to 1.1 |

The lower figures come from the real rows of 26 December and a guess for the two files' difference, the upper ones from small files, whose mixes are far wilder than a real file's. A few very large hands make most of the error, so a few hundred practice hands can't say it better. The 90 minutes that were wished for would give errors about a quarter larger. This plan takes the 2.5 hours instead.

## What is saved, and what it may cost

| Saved | Possible cost | How it shows |
| --- | --- | --- |
| No mend against very big raises before the flop, on either side, as in tonight's exam | Our bot with its mend may play up to about 0.7 less at weak tables (measured for `five`'s mend, 0.71 ± 0.16). It isn't in these figures | Each file's mend has its own test |
| Small pots only now and then. The council then takes part of its notes from hands played without thinking | The exam allows a tilt of up to 0.75 at `learned` for this (its rule 14c) | Not here. It is the exam's own way, so the two fit |
| The errors above are partly guessed from small files | They may come out larger | The reading prints them |
| `outside` isn't practised on the machine before it counts | A fault shows only in the reading | `odd` and the chips; its practice passed here with a small stand-in |

## What was checked here, at $0

All on small files of our own (3 million rounds, 5 and 10 card groups) and on practice seeds:

| Check | What it showed |
| --- | --- |
| The yardstick's code came over from its own branch, which was never merged | Its own tests: 6 of 6 |
| Today's engine against the engine of 26 December, the same yardstick and the same old thinking bot | Every number that both finished is the same to the last digit: 2 each where one sits among five of the other, 1 among five files, 1 at `formula`. **On the full `big-tree` file it isn't checked yet**, the file isn't here. The job does that first and stops if it fails |
| One bot among five of another, now also on two different files and with a council that keeps notes | The count and the plain chips agree on small games, and among five of itself a bot wins nothing: 38 of 38 tests of `forks` pass |
| The twin | Where ours sits among yardsticks it takes about 30% off the error, at the outside bot's table about 10%. Where the yardstick sits among five of ours it takes nothing off on small files, and does no harm |
| The programs | 13 of 13 tests: the names, the seeds, a stop in the middle, nothing played twice, made-up rows with a known answer are read right |
| `lab.py price` | 143 minutes, $3.61, inside the cap |
| `lab.py try`, the whole job in small | Every step ran and passed (13:31 to 13:36 UTC). The check and the step `outside` played. `faces` and `weak` found their practice hands already there from the check and played nothing again, as they should. The last step read the practice, not a verdict: that part is tried on made-up rows only. All 12 rows, `odd` 0 everywhere, the chips near the count. An earlier try ran out of memory here with ten rows at once; the check now plays them one after the other |

## Before the launch, with the real files ($0, somebody who has them)

`bash docs/research/runs/pluribus_yardstick/again/measure.sh BIG.bps BIG_CARDS FOUR.bps FOUR_CARDS ["plcp:FILE?tables=DIR"]`, perhaps 20 to 30 minutes on 4 cores (a guess). Practice seeds only. Its page, `~/yardstick-measure/page.txt`, says:

- **The old digits.** On a machine like ours all 8 must be the same. The rented job allows 2 of 8 to differ, only because its processor is of another kind. If fewer than 8 agree here, don't launch.
- **The seconds a hand and the minutes of each step.** If face to face needs more than 90 minutes, the outside bot more than 35 or the weak tables more than 25, the numbers in `table.py` go down before the first counted hand, the weak tables first.

## The launch

As every job of `../../lab_machine/LAUNCH.md`, with `--job docs/research/runs/pluribus_yardstick/again`. **Nothing starts before the exam has closed its candidate's word:**

1. After `deal_four.py close GO` (or `G`), the launched commit must hold the exam's settings as they are then (merge its branch).
2. If the word is `G`: `python3 docs/research/runs/pluribus_yardstick/again/bots.py write`, and commit. With `GO` nothing is to be done.
3. `lab.py` asks `bots.py same` by itself and refuses otherwise. If the exam gives its bots a mend after all, it refuses too.

## The files

`table.py` the rows, `bots.py` and `ours.json` the names, `play.py` the queue, `read.py` the one reading, `again.sh` the steps, `plan.json` the job for `../../lab_machine/`. Tests: `tools/exam/tests/test_yardstick_again.py`.

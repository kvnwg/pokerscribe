# Does the ruler read too high at the weak tables?

Asked by the manager, 07:32 UTC on 30 December 2026. **Luck, as far as the rows can tell.** In the second reading the ruler stood 4.4 ± 2.0 (A) and 4.6 ± 1.9 (B) above the plain chips of the same sessions. No other run in the repository leans that way, and the ruler's one inexact step is far too small to make it. All figures are bb/100 with one standard error, ruler less chips.

## 1. Every run that holds both counts at weak tables

| Run | Sessions of 300 hands | `formula` | `amateur` | `learned` | All three |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The braver exam**, A and B together | 1,500 | +5.93 ± 3.09 | +1.14 ± 1.94 | +6.47 ± 3.78 | **+4.51 ± 1.75** |
| The exam of `five`, its three bots together | 1,336 | +0.56 ± 1.78 | +1.52 ± 1.94 | -0.50 ± 2.19 | +0.53 ± 1.14 |
| The exam of `four`, its three bots together | 5,336 | +0.00 ± 0.92 | +0.32 ± 0.95 | +1.23 ± 1.12 | +0.52 ± 0.58 |
| The thinker's trial, part 6 | 9,000 | +0.76 ± 0.75 | -0.58 ± 0.91 | -0.89 ± 0.99 | -0.24 ± 0.51 |
| The council's room, both jobs together | 1,200 | -0.24 ± 1.46 | +0.02 ± 1.63 | -0.76 ± 1.55 | -0.32 ± 0.89 |

The checks with a quick bot say the same: `check-weak` +0.07 ± 0.58, -0.16 ± 0.58 and +0.73 ± 0.61 in the three exams, and 40,000 sessions of the sharp bot -0.14 ± 0.21.

**The runs with two bots in one chair** (what the braver exam does) are few: the ruler's proof at `formula` (-2.17 ± 6.58), and the review of 27 December (-1.9 ± 2.9, -5.7 ± 3.4, -2.4 ± 3.0, for a bot that is behind by 15 to 37). So the rows alone say little about that way. Part 3 does.

**What isn't independent:**

- A and B sit on the same cards and against the same bot of today: their gaps differ by only -0.23 ± 1.70. They are one piece of news, not two.
- The bots of one exam share their cards, so I put them together session by session first.
- The rented job and the lines of `council/alone` share 1,680 sessions' cards. They are pooled by session too. For the room, "the ruler" is the room's own price of each changed move: another program, the same idea.
- The three exams and the checks share no cards (`ruler/cards.py`). The three kinds of part 6 were dealt the same cards, with other people at the table.

**Does the ruler stretch a lead, whichever way it points?** The gap as a share of the lead: +1.1 ± 1.6 parts in 100 for the exam's ruler in all runs before the braver weak tables, -1.2 ± 2.7 for the room, and 15.6 ± 6.1 for the braver exam alone.

## 2. Where

The braver rows keep no single hands, so they can't be split. The rows of `five`'s and `four`'s exams do:

| Hands | All three kinds |
| --- | ---: |
| 1 to 30 | -0.06 ± 0.14 |
| 31 to 100 | -0.19 ± 0.23 |
| 101 to 300 | +0.74 ± 0.45 |
| Over before the flop, or no turn there | -0.12 ± 0.13 |
| Pot on the flop under 5 blinds (counted 4 times and more) | +0.26 ± 0.29 |
| 5 to 10 blinds (2 to 4 times) | +0.01 ± 0.31 |
| 10 to 20 (up to twice) | +0.35 ± 0.17 |
| 20 and more (all looked at) | +0.14 ± 0.18 |

The largest is 2.1 errors among eight. In the room, by hand number: -0.10 ± 0.21, +0.01 ± 0.40, -0.23 ± 0.74. **Nothing stands out.**

Not answered from rows: the street of the first changed move (no row holds it beside its chips), and play-outs by the council itself (there are none: after a changed move the plain file always plays on, and the council's later moves are counted as changes of their own, which adds up exactly).

One lean does show, but at a table that no exam has: against the `gut` people the room's price is 9.6 ± 3.3 **below** the chips. They have moods that a hand carries into the next, and I take it that this is it: no price of single hands sees what we win by that. `forks.rs` has a test for exactly this missing term. The exam's three kinds carry nothing over.

## 3. What the code can explain

I read the whole way of the braver exam (`forks.rs`: `Plays::Apart`, `by_itself`, `whole_from`, `moves_of_two`, `river_of_two`). Each hand's weight, the coin, the two sessions and the file's hand under both cancel exactly. **One step isn't exact:** a river of two against a weak player is worked out with his bets sorted into three sizes (`SIZES`, `engine/crates/exam/src/truth.rs`).

- The review of 27 December measured it on the same rivers: at `learned` it reads 3 parts in 100 of the river's lead too high (+48 ± 10 on 1,545), at the other two nothing that matters.
- A leads by 3.3 on the river at `learned`. Three parts in 100 of that is **0.1**, and 0.03 over the three kinds. The gap is 4.4.
- The whole river brings A 4.6 at `formula`, 5.2 at `amateur` and 3.3 at `learned`. To make the gap, nearly all of it would have to be wrong.

**A direct look, with cheap made-up bots** (`ruler/beside.rs`, printed in `ruler/long.txt`): two bots with books of their own, in one chair, small pots looked at now and then, as in the braver exam.

| Rivers | Pair at | Sessions of 100 hands | Ruler | Chips | Ruler less chips |
| --- | --- | ---: | ---: | ---: | ---: |
| fork by fork | `formula` | 4,000 | +49.71 ± 1.41 | +48.82 ± 1.92 | +0.89 ± 2.11 |
| | `amateur` | 4,000 | -26.43 ± 1.37 | -24.22 ± 2.22 | -2.21 ± 2.38 |
| | `learned` | 4,000 | +24.22 ± 1.39 | +26.37 ± 2.04 | -2.15 ± 2.34 |
| | the second pair, all three kinds | 4,000 each | | | -1.22 ± 1.31 |
| whole | both pairs, all three kinds | 300 each | | | +1.02 ± 3.36 |

As a share of the lead: +2.6 ± 3.3 parts in 100 fork by fork (the braver exam's gap was 15.6). **So one chair, own books and small pots don't make the gap.** The part with whole rivers is too short to say much alone (+18 ± 12 parts in 100), and I stopped it for a more urgent check. For whole rivers I lean on the tests of 27 December, which hold them against the forks on the same rivers and see a few parts in 100 of the river at most.

## 4. What to claim

- **The ruler stays.** No change of mine is asked for. If somebody touches it anyway: `SIZES` from 3 to 12 takes away the 3 parts in 100 at `learned`.
- I looked at this gap because it was large, so it had to look worse than it is. Two and a half errors come up by luck about once in 80 looks, and the reading had more than a dozen.
- **For a page that wants to be careful:** give both. A leads at the weak tables by the ruler, and by +27.3 ± 2.1 in plain chips; B by +17.1 ± 1.9. The win stands either way.
- For the next exam: keep the single hands at the weak tables (leave `--each no` out). Then a gap can be split at once.

Programs: `ruler/` (`get.sh` unpacks the rows, `runs.py`, `room.py`, `where.py` and `cards.py` print the figures above; `beside.rs` is the look with made-up bots, to be put at the end of a copy of `engine/crates/exam/tests/forks.rs`).

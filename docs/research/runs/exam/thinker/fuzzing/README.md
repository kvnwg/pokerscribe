# Throw everything at it: habits written by machine (from 30 December 2026, $0)

## Like you're five

Somebody can beat a very good player with one silly rule, if the good player has never seen it. People have thought up thirteen such rules, and five of them worked. A machine can write hundreds. So we let it write 180 rules of one sentence each ("on the turn, when nobody has bet and I speak last, I bet the pot with a weak hand"), and each of them plays against our bot and against two strangers. A rule that beats us is a hole that we have to mend. A rule that beats the strangers and not us is a weapon.

**What came out:** twelve of the seventeen rules that went on beat our file, eleven of them by a little and one by a bit more, and somebody who knows the ten best at once wins **10 blinds in a hundred hands** from our file. Almost all of it is one mistake: when somebody bets a little (a quarter or a third of what lies on the table), our file thinks it was a half, and gives up too often. The two strangers have a much bigger hole for really tiny bets, and we don't have that one.

**And our whole best bot?** It doesn't have the hole. The same man wins nothing from it. When only two are left it thinks for itself, and there he loses what he wins elsewhere. A small rest stays where three or more are left, because there it doesn't think. (On 31 December we let it think there too: the rest goes from 2.3 to 0.9. Reading small bets better does about the same. Neither is in our best bot: [MEND.md](MEND.md), 4c and 4d, [STEP3.md](STEP3.md).)

**Status (30 December 2026, 19:20 UTC): everything is played and read. Our own file has A HOLE (+10.38 ± 0.42). OUR WHOLE BEST BOT DOESN'T: the ten habits win -0.10 ± 1.15 from it. A rest of about 2.5 stays in pots of three and more; the mend for that is [MEND.md](MEND.md).**

## The answer (round 2, read once at 14:03 UTC on 30 December)

Fresh cards, 60,000 hands for each habit against each of the three, bb/100 more than our own file wins in the same chair.

**1. Holes: what wins more than 5 from our own file (`five` with its mend, no council, no thinking)**

| | From our own file | Were small bets answered at their price (`honest`) | From `second` | From `small` |
| --- | --- | --- | --- | --- |
| **All ten together** (`t-ours`) | **+10.38 ± 0.42** | +3.83 ± 0.38 | +7.92 ± 0.55 | +3.95 ± 0.49 |
| The ten that were best against `second` | **+6.97 ± 0.59** | -0.86 ± 0.61 | +16.88 ± 0.70 | +6.32 ± 0.70 |
| **080: nobody has bet after the flop, weak hand: bet a third of the pot** | **+5.17 ± 0.30** | -0.31 ± 0.25 | +7.29 ± 0.38 | +5.43 ± 0.33 |

080 alone is over the line of 5 by half an error only; the ten together by thirteen. `t-ours` is in fact five sentences, because the first of its habits that fits decides: 080, 047, 005, 100 and 111, in this order. Alone they win 11.7 together.

**2. Leaks: what wins from our own file, but less than 5**

| Habit | From our own file | `honest` | From `second` | From `small` | Why |
| --- | --- | --- | --- | --- | --- |
| 091: turn, nobody has bet, weak hand: a quarter of the pot | +3.01 ± 0.11 | +0.07 ± 0.09 | +3.88 ± 0.13 | +2.78 ± 0.11 | **the reading** (below) |
| 047: flop, somebody has bet, two left, small pot, weak hand: the smallest raise | +2.17 ± 0.09 | -0.07 ± 0.07 | +1.73 ± 0.09 | +1.64 ± 0.08 | the reading: read as a raise of 0.75 of the pot |
| 111: river, nobody has bet, speaks first, two left, good hand: a tenth of the pot | +2.08 ± 0.13 | +2.08 ± 0.13 | -3.18 ± 0.15 | -4.40 ± 0.22 | another one: `tiny-first` answers it like a check, so our file bets into a good hand (a guess) |
| 130: river, nobody has bet, speaks last, weak hand: a quarter of the pot | +1.89 ± 0.13 | -0.41 ± 0.11 | +2.14 ± 0.13 | +1.55 ± 0.12 | the reading |
| 124: river, somebody has bet, middling hand: the smallest raise | +1.84 ± 0.44 | +0.59 ± 0.37 | +4.33 ± 0.54 | -4.73 ± 0.53 | the reading, two thirds of it |
| 096: as 047, a raise by a third of the pot | +1.57 ± 0.09 | -0.23 ± 0.07 | +1.13 ± 0.08 | +1.01 ± 0.08 | the reading |
| 170: river, nobody has bet, speaks first, weak hand: a third of the pot | +1.57 ± 0.12 | +0.16 ± 0.09 | +1.97 ± 0.16 | +1.29 ± 0.14 | the reading |
| 005: somebody has bet after the flop, more than two left, small pot: raise by a third of the pot | +1.25 ± 0.12 | -1.17 ± 0.12 | +3.97 ± 0.23 | +1.61 ± 0.23 | the reading |
| 100: flop, nobody has bet, more than two left, small pot, good hand: two and a half pots | +1.02 ± 0.07 | +1.33 ± 0.07 | +0.81 ± 0.07 | +0.73 ± 0.07 | another one: with three or more our tree knows half the pot and all in, and `never-all-in` reads two and a half pots as **half a pot**, so our file calls much too often (from the code, not tested) |
| 143: turn, nobody has bet, big pot, weak hand: a quarter of the pot | +0.71 ± 0.08 | -0.24 ± 0.07 | +1.61 ± 0.11 | +1.08 ± 0.08 | the reading |
| 028: as 080, only last to speak in a small pot | +0.64 ± 0.06 | +0.08 ± 0.05 | +0.73 ± 0.06 | +0.34 ± 0.06 | the reading |

**The reading, tested.** Our tree's smallest bet on the turn and the river is half the pot (two left) or 0.66 (more). `tiny-first` speaks under a fifth of the pot (two left) or a quarter (more). What lies between is read as the smallest bet, and folded to as often as that. Against our file with the older word `small-bets`, which folds to a small bet only as often as its price asks, ten of the twelve habits that beat us lose more than half of what they win, and nine of the ten have nothing left that is two errors above nothing. So that is the reason. It is in all our files: `big-tree` and both strangers have the same smallest bets.

**This corrects an older page.** `../../../adapting/README.md` (25 December) says the hole after the flop is a matter of tiny bets and nothing else, because a learner with foreign sizes won nothing any more. A learner of a million hands hadn't found this; one sentence does.

**3. Weapons: what wins from the strangers and not from us**

| Habit | From `second` | From `small` | From our own file |
| --- | --- | --- | --- |
| **The ten that were best against `small`, together** (`t-small`) | **+21.10 ± 0.52** | **+16.56 ± 0.48** | -0.58 ± 0.29 |
| 026: turn, nobody has bet, weak hand: a tenth of the pot | +6.52 ± 0.16 | +5.30 ± 0.14 | -1.51 ± 0.09 |
| 156: nobody has bet after the flop, two left, small pot, weak hand: a tenth of the pot | +6.05 ± 0.14 | +4.89 ± 0.15 | -0.59 ± 0.10 |
| 090: turn, nobody has bet, middling hand: a tenth of the pot | +5.64 ± 0.17 | +4.53 ± 0.16 | -1.52 ± 0.09 |
| 059: as 156 in a middling pot | +5.44 ± 0.20 | +4.27 ± 0.16 | -1.18 ± 0.08 |
| 107: as 059, only last to speak | +2.96 ± 0.13 | +2.01 ± 0.11 | -0.23 ± 0.06 |

- **Why:** the strangers read a tenth of the pot as half of it, and they have no `tiny-first`. It is the known weapon of one blind, seen from other sides.
- **What is new for whoever builds the rule:** `t-small` is in fact three sentences, because the first of its habits that fits decides. When nobody has bet: on the turn a tenth of the pot unless the hand is good, on the flop and the river a third of the pot with a weak hand. When somebody has bet, more than two are left and the pot is small: a raise by a third of the pot. Good hands are bet as the file bets them. The turn alone brings 14.6 of the 21.1 from `second` and 12.3 of the 16.6 from `small`.
- `t-ours` and the leaks above win from the strangers too, but they aren't weapons, because they win from us as well.

**What this says and what it doesn't.** All of it is against plain files. Ordinary people's small bets are mostly honest, and folding less to all of them cost 1.9 ± 0.3 against the folk (the older page), so `small-bets` isn't simply the mend. The figures are of habits done always; the council could notice such a player, and the thinking knows a bet's real size. That is why the next match is the one that matters.

## Does our whole best bot have the hole? No (read once at 19:10 UTC on 30 December)

As planned (point 5 below): `t-ours`, the player with all ten habits, alone among five of the whole best bot of 30 December with council, mend and thinking, cards 1,321,348, 20,000 hands.

| `t-ours` alone among five of | He wins, bb/100 |
| --- | --- |
| our plain file (round 2) | +10.38 ± 0.42 |
| **our whole best bot** | **-0.10 ± 1.15** |

**By the rule: closed.** What he wins from the whole bot, less half of what he wins from the file, is -5.29 ± 1.16, and with two errors -2.96; it had to be under 0. It is also under the manager's line of 5 for a hole: -0.10 and two errors are 2.2.

**Where it comes from** (`results/whole.txt`, 32 of the 40 table numbers; the first eight were begun before the details were written down). His moves and the bots' own together, all in his chips:

| | bb/100 |
| --- | --- |
| Two left | -2.67 ± 1.38 |
| Three or more left | **+2.47 ± 0.30** |

- **The thinking shuts it where it speaks.** In pots of two he won 8.33 from the plain file; from the whole bot he loses there.
- **Where nobody thinks the leak is as it was:** +2.47 here, +2.06 against the plain file. That is what `MEND.md` said before the match (section 1), and `bc` is the word for just this place.

**What this doesn't say:**

- **Not that the habits are worth nothing against us.** Whoever plays just as our plain file and sits alone among five thinking bots loses there: 5.56 ± 0.40 with the file before this one (`../results/D/first-page.md`), and strong files do 3.90 ± 0.20 worse among five of today's bot than among five that don't think (`../../braver/RESULTS.md`). So he does about 4 to 5 better than our own file would do in his chair, but he doesn't win. Our rule asks what he *wins from us*, because that is what a hole costs. Read the other way, as what the habits add to our file's play, the figure would be about half of the 10.38, and the rule would be a close call. That other figure isn't measured on these cards, only put together from older pages.
- **Not that he can't win with a better mix.** The ten were picked against the plain file. Somebody who picks only habits for pots of three and more would keep the +2.5 and leave out what costs him. That is another reason for the mend.
- **The error is 1.15, and the plan said "more hands if the error is over 1".** I haven't played more, and I say so openly: another 20,000 hands would have to come out over +7 to turn the answer. If the manager wants them, they are table numbers 40 to 79.

Who played what: 0 to 11 this machine, 12 to 15 `claude/cheaper-safety-1`, 16 to 23 `claude/search-road-lines-1`, 24 to 31 `claude/exam-four-1`, 32 to 39 `claude/shared-tree-1`. All 40 numbers are there once, no answer disagreed with itself, and nobody opened a row before.

**080 by itself is not played against the whole bot, against what point 5 below says** (the manager's word, 15:17 UTC, before any figure of this match was read): it is the first sentence in `t-ours`, almost only in pots of two, and the machines are wanted for the exam. So nobody waits for it, and what this match can't say is how much of the win is 080's alone.

```bash
export BIN=$PWD/engine/target/release/examples FILE=.../five/strategy.bps MEND=.../five/big.patch CARDS=.../k200    # the files of the braver exam; nothing else is needed
SEED=1321348 FIRST=16 COUNT=8 OUT=rows bash docs/research/runs/exam/thinker/fuzzing/programs/whole.sh t-ours
```

The mend for what is left: [MEND.md](MEND.md).

## The plan, written at 12:20 UTC on 30 December, before any counted hand

**The question** is the manager's of 11:56 UTC: which one-sentence habits win against (a) `second`, (b) `small`, (c) the best bot's own file with its mends as it sits at the table.

**The habits** (`habits.txt`, 180 of them, `python3 programs/draw.py 1321341 180`). Each says WHEN and WHAT:

| | |
| --- | --- |
| **When** | the street (before the flop, flop, turn, river, any after the flop); nobody has bet, somebody has bet, or it was raised once more; first or last to speak (before the flop early, on or next to the button, or a blind); two left or more; the pot small (under 10 big blinds when the street began), middling or big (25 and more); the hand weak (the lower half of all hands), middling, or good (the best fifth), told by its card group |
| **What** | check, call, fold, or a bet or raise: from a tenth of the pot to two and a half pots, the smallest raise, all in; before the flop to 2 to 8 times the bet or the big blind |

- **He plays as our own file otherwise.** The habit takes the place of whatever the file would do there, always. He bets or raises by habit once a street. Where a move isn't allowed, the file plays.
- **A card group's strength** is its chance to win against any two cards, counted on 400,000 dealt hands a street (`engine/crates/exam/src/habits.rs`). On our 200 groups the weak ones win 25% to 42%, the good ones 64% to 91%.
- **Thrown away before anything was played,** because everybody knows that they lose: folding good hands or everything, calling every bet with anything or after the flop with nothing, and bets of a pot and more with middling hands or whatever one holds. The words and how often each is drawn stand in `programs/draw.py`.
- **Left out on purpose:** "one blind wherever you would check after the flop", which `claude/fresh-eyes-1` has, and the habit next to it (a tenth of the pot whenever nobody has bet, whatever one holds). A tenth of the pot under some condition stays in, so relatives of that weapon will turn up among the strangers.
- **Three known ones play beside them** (`known.txt`: five times before the flop, the smallest raise instead of a fold, a fifth of the pot instead of a check), to show that the instrument sees what it saw before. They take no place among the best.

**The figure:** what the habit wins MORE than our own file would in the same chair, on the same cards, in bb/100 (the forks, `engine/crates/exam/src/forks.rs`). Against our own file that is what he wins from it. Everybody has 100 blinds, six at the table, five of the same around him. `second` and `small` read as they did in our exams. Our file reads and is mended as in our best bot; the council and the thinking aren't there.

**Round 1, the sieve.** Every habit against each of the three, 12,000 hands (24 table numbers of 500), cards 1,321,342 (ours), 343 (`second`), 344 (`small`). In a practice on 1,321,380 (3,000 hands, only errors and times looked at) the errors were 0.4 in the middle and 3.5 at most, so now they are about 0.2 and 1.7. **Kept: the ten best for each of the three, by the figure less one error** (`programs/choose.py`). Round 1 counts nothing else. (Added at 12:22 UTC, while round 1 was running and before any figure was read: if more than five of a ten are bets of a fifth of the pot or less, the best five that aren't come along too, so that relatives of the known weapon don't take all the places.)

**Round 2, the answer.** All that were kept, each against all three (a weapon is only a weapon if it is known what it does to us), on fresh cards 1,321,345 (ours), 346 (`second`), 347 (`small`), 60,000 hands (120 table numbers), more for all if an error is over 1. Beside them, for each of the three, **one player with all ten of its habits together** (`together.txt`, in the order of round 1; the first that has something to say decides), because somebody who finds one finds the next too.

**How it is read,** once, when a round is complete:

1. **A habit holds** if in round 2 its figure is more than 3 of its errors above nothing. Among 30 habits that win nothing, one gets through by luck in about 25 such pages.
2. **A hole:** it holds against our own file and wins more than 5 bb/100. That is told at once. Under 5 it is called a leak, with its size.
3. **A weapon:** it holds against `second` or `small`, and doesn't hold against our own file.
4. For every habit that holds: whom it beats, by how much, on which street, and in one sentence why. The why is a guess unless something was counted for it, and says so.
5. **If there is a hole,** the same habit then plays against the whole best bot with its thinking, on cards 1,321,348 and on. That size is written here first.
   *Added at 13:32 UTC, before any figure of round 2 was read:* it is played also if there is only a leak, because our best bot isn't the plain file, and the thinking knows the real size of a bet. The one habit that wins most from our own file in round 2, if it holds, and the player with the ten that were best against us, each alone among **five of the whole best bot of 30 December** (council, mend and thinking, `../../braver/FROZEN_BRAVER.md`), cards 1,321,348, in sessions of 500 hands so that the council can take notes. At least 20,000 hands each, more if the error is over 1. Every bot's forks count (`forks --table bot:NAME`), so nothing is guessed. The leak is **closed** if the habit wins less than half of what it wins from the plain file, two errors of the difference included, and **open** if it doesn't.

6. **The why of the small bets, tested** (added at 13:30 UTC on 30 December, after round 1 and before any figure of round 2 was read): everything of round 2 once more against five of our own file that read with `small-bets` in place of `tiny-first`, cards 1,321,350, 60,000 hands. If a bet's win falls by more than half, the reading is the reason. This decides nothing about our bot: `small-bets` was tried on 25 December and stayed out, because ordinary people's small bets are honest and folding less to them costs (`../../../adapting/README.md`).

**What this can't show.** The five others are plain files that learn nothing; our best bot has a council that notices habits after a while, and it thinks after the flop. One sentence is a small thing: something that needs two steps (bet the flop so that the turn is cheap) isn't in this grammar. And a habit that wins nothing always may win something when it is used now and then.

## Round 1, the sieve (played 12:20 to 13:26 UTC on 30 December)

All 180 habits and the three known ones, 12,000 hands each against each of the three. The ten best are nearly the same ones for all three, so **17 habits go on** (`round-2.txt`), and three players who have all ten of a list at once (`together.txt`). No habit is over 5 against our own file. **These figures are picked from 180 and flatter whoever was picked. Only round 2 counts.**

| Habit | From our own file | From `second` | From `small` |
| --- | --- | --- | --- |
| 080: nobody has bet after the flop, weak hand: a third of the pot | +4.38 ± 0.56 | +7.78 ± 1.18 | +4.77 ± 0.75 |
| 091: the same on the turn alone, a quarter of the pot | +2.67 ± 0.22 | +3.61 ± 0.34 | +3.12 ± 0.31 |
| 005: somebody has bet after the flop, more than two left, small pot: raise by a third of the pot, whatever he holds | +2.17 ± 0.38 | +3.76 ± 0.42 | +2.10 ± 0.57 |
| 047: somebody has bet on the flop, two left, small pot, weak hand: the smallest raise | +1.99 ± 0.19 | +1.53 ± 0.16 | +1.26 ± 0.21 |
| 130: river, nobody has bet, he speaks last, weak hand: a quarter of the pot | +1.58 ± 0.27 | +2.32 ± 0.52 | +1.05 ± 0.20 |
| 111: river, nobody has bet, he speaks first, two left, good hand: a tenth of the pot | +1.56 ± 0.37 | -4.12 ± 0.45 | -4.61 ± 0.58 |
| 096: as 047, a raise by a third of the pot | +1.47 ± 0.18 | +0.94 ± 0.16 | +0.68 ± 0.21 |
| 100: flop, nobody has bet, more than two left, small pot, good hand: two and a half pots | +1.35 ± 0.14 | +1.00 ± 0.17 | +0.71 ± 0.19 |
| 170: river, nobody has bet, he speaks first, weak hand: a third of the pot | +1.31 ± 0.21 | +2.24 ± 0.20 | +1.53 ± 0.37 |
| 124: river, somebody has bet, middling hand: the smallest raise | +1.30 ± 0.88 | +3.87 ± 1.59 | -6.35 ± 1.22 |
| 028: as 080, only when he speaks last and the pot is small | +0.61 ± 0.13 | +0.69 ± 0.13 | +0.22 ± 0.18 |
| 143: turn, nobody has bet, big pot, weak hand: a quarter of the pot | +0.56 ± 0.17 | +1.36 ± 0.31 | +1.57 ± 0.32 |
| 107: nobody has bet after the flop, he speaks last, middling pot, weak hand: a tenth of the pot | -0.09 ± 0.10 | +2.77 ± 0.25 | +1.83 ± 0.23 |
| 156: nobody has bet after the flop, two left, small pot, weak hand: a tenth of the pot | -0.67 ± 0.21 | +5.91 ± 0.31 | +4.25 ± 0.35 |
| 059: the same in a middling pot | -0.98 ± 0.18 | +5.07 ± 0.37 | +4.12 ± 0.35 |
| 090: turn, nobody has bet, middling hand: a tenth of the pot | -1.34 ± 0.15 | +5.88 ± 0.41 | +4.87 ± 0.43 |
| 026: turn, nobody has bet, weak hand: a tenth of the pot | -1.42 ± 0.19 | +6.41 ± 0.42 | +5.79 ± 0.40 |

- **Most habits lose.** Over three errors above nothing are 12 of the 180 against our file, 18 against `second`, 17 against `small`; over three errors below it 88, 78 and 99. Seven to nine never came to speak.
- **The instrument sees what it saw before.** A fifth of the pot instead of every check wins +11.9 ± 1.1 from `second` and +8.0 ± 1.0 from `small`, and loses 6.7 ± 0.4 against our own file, which has `tiny-first` (-9.0 with `tiny-bets` in `../holes/README.md`, on the file before).
- **A first look at the why, read from the code.** The smallest bet our tree knows is half the pot on the turn and the river (two left), 0.66 of it with more, and on the flop a third (two left) or half. `tiny-first` speaks only below about two fifths of that: under a fifth of the pot on the turn. A quarter or a third of the pot is over it, so our file reads it as **half the pot** and folds as often as to half the pot, though it is asked for less. A bluff of a third needs a fold one time in four, and gets it one time in three. If that is the reason, these habits win nothing from a file that folds as a small bet's price asks (`small-bets` in place of `tiny-first`). That is tested below.
- Every answer agrees with itself (0 that don't), and the figures of all 183 are in `results/round-1-*.txt`.

## How to run it

```bash
export FILE=.../five/strategy.bps MEND=.../five/big.patch CARDS=.../k200 SECOND=.../second/strategy.bps SECOND_CARDS=.../k200-second SMALL=.../stranger/strategy.bps SMALL_CARDS=.../k10
export BIN=engine/target/release/examples    # cargo build --release -p exam --example forks
AGAINST=ours SEED=1321342 COUNT=24 OUT=rows/round-1 bash programs/play.sh
python3 programs/read.py rows/round-1 ours --top 10
python3 programs/choose.py rows/round-1                                             # writes round-2.txt and together.txt
AGAINST=ours SEED=1321345 COUNT=120 OUT=rows/round-2 bash programs/play.sh round-2.txt
python3 programs/answer.py rows/round-2
```

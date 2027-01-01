# By hand: whoever is one of our five files pays each hand of ours by itself

**Plan and rule, 1 January 2027, 13:05 UTC, before the first counted hand.** $0. It changes no bot; what says yes here goes into the whole evenings ([`evenings/`](evenings/README.md)).

**Like you're five.** On the flop our bot has about a thousand possible hands. To think quickly it sorts them into 60 boxes, about twenty hands in each, and gives every box one price. That is good enough as long as it is careful. But the more it trusts its five playbooks, the more it hangs on these prices, and a wrong price on a box makes twenty hands go wrong at once. Now every hand gets a price of its own. It takes hardly more time, because the playbooks' moves are known before the thinking starts: the prices are worked out once.

## Why

- The five files' own best move wins +3.5 bb/100 on the flop over today's thinking, one move at a time; leaning on the same files at three quarters wins +0.6 to +0.7, and with the whole trust nothing at all or less ([FLOP.md](FLOP.md)).
- Looked at once more on those rows, which are read (exploring, it counts for nothing), the whole trust loses for two reasons. The bigger one was a hole that has nothing to do with prices: where the solve says nothing, every move was made as often as any other ("Two mends", below). Without it the whole trust wins about +0.8, as much as three quarters.
- The other one is how the end of the round is priced: about twenty hands share a class, each hand meets sixteen partners drawn by lot, and the other player's hands are guessed anew at each of his moves. Other classes alone (by the cards in place of the strength) don't help: the whole trust with them wins -0.49 ± 0.74 over today's thinking on 443 drawn decisions.

## What is new: `lean-ends=hand` (also for one round: `lean-ends=hand:flop`)

- **One throw at the start of the round.** With the chance of the trust the other player is one of the five files for the whole round: he comes with that file's hands, plays its moves, and goes on as it does to the end of the hand. With the rest he is free, with today's guess of his hands. Until now the throw was made anew at each of his moves. (In the papers' words: a restricted Nash answer whose mixture stands at the root.)
- **Every hand by itself.** What a file does after the round hangs on nothing that the solve looks for. So one number is enough for each end of the round, each hand of ours and each of our four ways to go on: its share of the pot against all his hands there, counted as often as the files bring them. It is worked out once, before the solve, on the same drawn cards as today's tables, with no classes, no drawn partners and the shared cards taken off exactly. On the turn all 48 rivers are played, so there it is exact.
- **The luck of the drawn cards is taken off.** How often each hand has the better one over all cards to come is known exactly. What it won on the drawn cards by having it more often than that is taken off again, hand by hand.
- The free player's part stays as it is: classes, tables and his four ways.
- **Beside it, for the case that the two rounds want different trust:** `lean-share=0.5:flop` gives a round a trust of its own.
- **Code:** [`by_hand.rs`](../../../../engine/crates/search/src/by_hand.rs), [`flop.rs`](../../../../engine/crates/search/src/flop.rs) (`Beside`), [`lean.rs`](../../../../engine/crates/search/src/lean.rs) (`Lean::there`). Off unless named. **Tests:** every hand against all pairs of hands worked out one by one; against small files played on move by move on all rivers; a hand that is checked down gets its exact share whatever cards were drawn; with no trust the old solve to nine digits, with the whole trust a best answer to him; the whole searcher never falls back on the file.
- **Time:** a flop decision takes 3.3 s of one thread by hand and 2.8 s as MORE_TRUST.md has it (four at a time on the manager's machine, 173 and 443 decisions; the slowest 13 s). A clock on a quiet machine comes before any exam.

**A first look (exploring on read flop rows at the outside bot's table, 173 decisions drawn where more trust changes the most; nothing counts), bb/100:**

| by hand | over today's thinking | over half the trust, he goes on as our file does (FLOP.md's b) | over three quarters, the same (MORE_TRUST.md's) |
| --- | ---: | ---: | ---: |
| half | +1.44 ± 0.57 | +0.83 ± 0.40 | +0.79 ± 0.64 |
| three quarters | +1.08 ± 0.73 | +0.47 ± 0.56 | +0.42 ± 0.61 |
| all | +1.63 ± 1.22 | +1.02 ± 1.11 | +0.98 ± 1.07 |

## Two mends that came up on the way (exploring on the read rows of [FLOP.md](FLOP.md), nothing counts)

- **`lean-blank=today`: where leaning says nothing, today's thinking answers.** If the other one makes a move that no file ever makes with any hand, nobody whom the solve expects comes there, no move of ours ever looks better than another, and the solve hands back every move with the same chance: fold, call and raise by lot. Today's bot is kept from most of that by its brake; the forms without a brake played it out. On the flop that was 12 of 14,418 decisions at three quarters with the word for the round's end, and it cost them 0.10 ± 0.04 bb/100; with the whole trust 232 decisions and 1.18 ± 0.18. On the river (2,808 read decisions of [OWN_LEAN.md](OWN_LEAN.md) at `second`) 4 decisions and 0.18 at three quarters, 79 and 1.11 with the whole trust. Now the same round is thought through once more without leaning, and that answer is played. **This is a plain repair, with its own test; it goes into every form below and into the next version, whatever they say.** The jobs that already play (`trust-*`, `known-*`) were started before it and have the hole inside.
- **`lean-least=0.05`: what a solve makes only now and then with a hand isn't made.** Most of that is left over from its first rounds. On the same rows the moves under 5 in 100 cost three quarters with the word 0.10, those under 10 in 100 0.14, and today's thinking 0.02 and 0.04 (on the river at three quarters 0.10 and 0.14). Dropping everything but the one move that is made the most wins more still, but that is the choice that [KNOWN.md](KNOWN.md) found open to whoever knows it; so no more than 10 in 100 is asked about.

## What is played ([`hand.sh`](hand.sh))

Decisions in pots of two, one at a time, five of the outside bot, of `second` and of `small`, every move paid by 1,000 played-out deals against whoever really sits there, our plain file playing on afterwards. All forms lean on `five`, `near`, `elder`, `other` and `coarse`, and none has a brake. None of the five sits at a table.

| Form (all with `lean-blank=today`) | Trust | On the flop | On the turn |
| --- | --- | --- | --- |
| **a**, as [MORE_TRUST.md](MORE_TRUST.md) has it, the one to beat | 0.75 | he goes on from the end as our file does (`lean-ends=on`) | he picks freely |
| b | 0.5 | by hand | by hand |
| **c** | 0.75 | by hand | by hand |
| d | 0.9 | by hand | by hand |
| a to d without the moves under 5 and under 10 in 100 | | worked out from the same rows | the same |
| the files' own move, looks | | played outright with a mean lead of at least 0, 0.25, 0.5 and 1 blind | the same |

- The flop: 24,000 fresh hands a table, eighteen blocks of 4,000; seeds 1,323,721 (the outside bot), 722 (`second`), 723 (`small`). The turn: 36,000 a table, twelve blocks of 9,000; seeds 1,323,724 to 726. Practice 30 above.

## The rule (each round read once by itself, when all its blocks are there: [`hand_read.py`](hand_read.py))

"Clearly more" is ahead by 2.5 errors at the three tables together and behind at none by 2.

1. **By hand:** c goes on in a's place if it is clearly more than a. Then b is held against whichever of the two stands, and then d, by the same words.
2. **Rare moves:** the form that goes on leaves out its moves under 5 in 100 if that is clearly more, and those under 10 in 100 if that is clearly more.
3. **Then the whole evenings:** the form sits in the second set ([`evenings/`](evenings/README.md), "everything"), together with the page before the flop if there is one, straight against f. It gets no evenings of its own: which form is better is said far more exactly by the rows above than evenings can say it, and what evenings are for, whether the whole hand is won too, is asked of everything together. If that set says no, `trust-flop` with the repair stays the candidate, if MORE_TRUST.md's rule has passed it.
4. **What somebody wins who knows it by heart** is asked on both rounds with KNOWN.md's ruler and lines ([`known.sh`](known.sh), `SET=hand`), and on the river about the second mend ([`brake.sh`](brake.sh), `SET=mend`); and the attacker of [ATTACKER.md](ATTACKER.md) is asked about the form that goes on.

**Point 4 in figures (added at 13:24 UTC, before a counted hand of it, and with no block of points 1 and 2 finished).** It doesn't wait for points 1 and 2: all four forms are in the same rows, so a machine that is free can begin.

- **The flop and the turn** ([`known.sh`](known.sh), `SET=hand`): a to d, 3,200 hands a table on the flop and 6,400 on the turn, every fifth round of two, other hands than KNOWN.md's (its table numbers 4 to 11, and 4 to 19). Errors of about 0.2 and 0.5. Read once by `python3 -B -I known_read.py FOLDER set=hand`, by MORE_TRUST.md's lines on [KNOWN.md](KNOWN.md): what he wins more than from today's thinking on the flop, on the turn and on the river (three quarters without the brake: -6.17 ± 0.41) added up; less 2 errors not over 0 is no more open than today, over 0 by 2 errors goes to the owner, over +5 by 2 errors goes into no exam.
- **The river's rare moves** ([`brake.sh`](brake.sh), `SET=mend`): three quarters of the trust without the brake; that with the repair; and that without the moves under 5, 10 and 20 in 100. 20,000 fresh hands a table (hands 100,000 to 119,999 of [BRAKE.md](BRAKE.md)'s seeds). On the river the form leaves out its moves under the limit that wins the most, if that wins clearly more than the repair alone; if none does, none are left out. What he who knows wins more from it is added to the sum above. Read once by `known_read.py FOLDER set=mend`. **Changed at 17:30 UTC on 1 January 2027, before a row of it was read:** eleven of its twelve blocks are there, and the twelfth, the outside bot's last 5,000 hands, began at 17:18 UTC on a slow machine. The second set waits for nothing else, so the river is read now with 15,000 hands at the outside bot's table, and the twelfth block is left out whatever it says.
- `lean-least=` can name its rounds (`lean-least=0.05:flop`), since each round has its own answer.

**What becomes of the plans beside it.** [FLOP.md](FLOP.md)'s rule 4 (half the trust, `lean-ends=files`) and [ENDS.md](ENDS.md) ask the same question with the classes. By hand is the better way to ask it, and the machines' hours go there first; their blocks come after these, and if by hand says yes on a round, that round's blocks are left out, unread.

**What I expect (the manager):** on the flop c less a +0.4 (before the look above I had written +1 to +1.5), on the turn +0.3; rare moves under 5 in 100 +0.1 on both. In whole evenings two thirds of that.

**Added at 15:57 UTC on 1 January 2027, after the flop was read and before a row of the turn was: three quarters is the most trust that goes on, and nine tenths stays a look.** [LEANING.md](../real_strong/LEANING.md) was read at 15:51 UTC: on the turn real strong players' moves are foretold best with 0.69 ± 0.03 of our five books in the mix, on the river with 0.67. Nine tenths is more than they are, whatever our test files pay for it (on the flop they pay 0.52 ± 0.14 for the step from c to d, and this line gives that away). For the flop the same question is asked at the real hands next ([LEANING.md](../real_strong/LEANING.md), "And on the flop?"): only if the books' part there is at least 0.8, and by 2 errors over 0.75, does d go on on the flop after all. So on the turn b and c are held against a, by the same words as before.

## What came out on the flop

**Read once, 1 January 2027, 15:55:55 UTC: BY HAND GOES ON, and it is the biggest step that the flop has seen.** 24,000 hands a table, 14,255 decisions, one at a time, bb/100 over today's thinking:

| Form | Outside bot | `second` | `small` | Together | Other moves in 100 hands |
| --- | ---: | ---: | ---: | ---: | ---: |
| a: three quarters, as in MORE_TRUST.md, with the mend | +0.57 ± 0.22 | +1.42 ± 0.34 | +0.50 ± 0.38 | **+0.83 ± 0.19** | 6.1 |
| b: half, by hand | +0.87 ± 0.22 | +1.04 ± 0.22 | +1.38 ± 0.27 | **+1.10 ± 0.14** | 4.9 |
| **c: three quarters, by hand** | +1.31 ± 0.24 | +2.06 ± 0.31 | +2.46 ± 0.43 | **+1.94 ± 0.19** | 6.3 |
| **... without its moves under 10 in 100** | +1.38 ± 0.25 | +2.17 ± 0.32 | +2.70 ± 0.43 | **+2.08 ± 0.20** | 6.3 |
| d: nine tenths, by hand | +1.59 ± 0.33 | +2.84 ± 0.39 | +2.96 ± 0.51 | +2.47 ± 0.24 | 7.5 |
| the files' own move, any lead (a look) | +2.58 ± 0.39 | +4.44 ± 0.44 | +4.17 ± 0.47 | +3.73 ± 0.25 | 7.5 |
| ... half a blind ahead or more (a look) | +2.22 ± 0.38 | +3.73 ± 0.43 | +3.26 ± 0.46 | +3.07 ± 0.24 | 3.0 |

| One form less another | Outside bot | `second` | `small` | Together |
| --- | ---: | ---: | ---: | ---: |
| **c less a** | +0.74 ± 0.23 | +0.64 ± 0.23 | +1.97 ± 0.28 | **+1.12 ± 0.14** |
| b less a | +0.30 ± 0.24 | -0.37 ± 0.28 | +0.89 ± 0.30 | +0.27 ± 0.16 |
| c less b | +0.44 ± 0.14 | +1.02 ± 0.23 | +1.08 ± 0.30 | +0.85 ± 0.13 |
| d less c | +0.28 ± 0.19 | +0.77 ± 0.24 | +0.50 ± 0.31 | +0.52 ± 0.14 |
| c without the moves under 5 in 100, less c | +0.07 ± 0.01 | +0.08 ± 0.02 | +0.17 ± 0.02 | +0.11 ± 0.01 |
| c without those under 10 in 100, less c | +0.07 ± 0.02 | +0.11 ± 0.03 | +0.24 ± 0.04 | +0.14 ± 0.02 |

- **By the rule** c goes on in a's place (8 errors, ahead everywhere), b doesn't take c's, and d would take c's. The line added above holds d back. Rare moves under 5 and under 10 in 100 are both clearly better left out, so the form for the flop is **`lean-ends=hand:flop` at three quarters with `lean-least=0.1:flop`**.
- I had expected c less a to be +0.4. Two things are in it that these rows don't tell apart: the prices hand by hand, and that he is one of the files for the whole round. In a he follows them at each of his moves with a chance of three quarters, so over three moves only with four tenths; half by hand (b) wins about what three quarters do there.
- It now wins more than half of what the files' own move wins (+2.08 of +3.73), and it mixes its moves, which that one doesn't.
- [FLOP.md](FLOP.md)'s rule 4 (half the trust, `lean-ends=files`) is left out unread: its blocks that hadn't begun are off the list.

## What came out on the turn

**Read once, 1 January 2027, 17:28:04 UTC: BY HAND GOES ON HERE TOO.** 36,000 hands a table, 14,970 decisions, one at a time, bb/100 over today's thinking:

| Form | Outside bot | `second` | `small` | Together | Other moves in 100 hands |
| --- | ---: | ---: | ---: | ---: | ---: |
| a: three quarters, as in MORE_TRUST.md, with the mend | +0.19 ± 0.45 | +1.24 ± 0.48 | +1.15 ± 0.42 | **+0.86 ± 0.26** | 3.4 |
| b: half, by hand | +0.24 ± 0.30 | +1.68 ± 0.40 | +1.02 ± 0.34 | +0.98 ± 0.20 | 2.8 |
| **c: three quarters, by hand** | +0.41 ± 0.43 | +1.97 ± 0.50 | +1.98 ± 0.43 | **+1.46 ± 0.26** | 3.6 |
| **... without its moves under 10 in 100** | +0.51 ± 0.44 | +2.13 ± 0.51 | +2.16 ± 0.43 | **+1.60 ± 0.27** | 3.6 |
| d: nine tenths, by hand | +0.59 ± 0.54 | +2.36 ± 0.67 | +2.49 ± 0.51 | +1.82 ± 0.33 | 4.5 |
| the files' own move, any lead (a look) | +1.02 ± 0.53 | +1.51 ± 0.68 | +3.40 ± 0.47 | +1.98 ± 0.33 | 4.9 |

c less a **+0.60 ± 0.15** (+0.23 ± 0.25, +0.73 ± 0.28, +0.83 ± 0.24), b less a +0.12 ± 0.18, d less c +0.36 ± 0.20: by the rule c goes on, b and d don't. Rare moves left out: under 5 in 100 +0.11 ± 0.01, under 10 in 100 +0.14 ± 0.02, both yes. [ENDS.md](ENDS.md)'s blocks stay unread, and those that hadn't begun are off the list. With our solve this close to the files' own move, little more can be won on the turn from files like these.

## What came out of the river's rare moves

**Read once, 17:30:14 UTC (eleven blocks, as said above).** What we win more without the rare moves than with the repair alone, and what he who knows wins more from it:

| Left out | Outside bot | `second` | `small` | The three alike | He who knows, over today's bot |
| --- | ---: | ---: | ---: | ---: | ---: |
| nothing (the repair alone) | | | | | -6.65 ± 0.40 |
| under 5 in 100 | +0.20 ± 0.02 | +0.11 ± 0.02 | +0.31 ± 0.02 | +0.21 ± 0.01 | -5.94 ± 0.40 |
| **under 10 in 100** | +0.27 ± 0.03 | +0.12 ± 0.03 | +0.49 ± 0.03 | **+0.29 ± 0.02** | **-4.61 ± 0.40** |
| under 20 in 100 | +0.40 ± 0.06 | +0.16 ± 0.07 | +0.70 ± 0.06 | +0.42 ± 0.04 | -0.83 ± 0.39 |

**By the rule above it would be 20 in 100, the limit that wins the most. I take 10 in 100, and say so:** the last step wins 0.13 more and gives somebody who knows us 3.8 more, and the engine has one limit for all three rounds, which on the flop and the turn was asked up to 10. It is the safer of the two and gives away about an eighth of a blind.

## Who knows it by heart (point 4)

**Read once, 1 January 2027, 17:59:25 UTC: three quarters by hand is no more open than today's bot, nine tenths is.** What he wins more than from today's thinking, bb/100, the three tables alike:

| Form | Flop (3,200 hands a table) | Turn (6,400) | River | **The three rounds** |
| --- | ---: | ---: | ---: | ---: |
| a: three quarters, as in MORE_TRUST.md, with the mend | -3.41 ± 0.48 | -2.24 ± 0.69 | -6.17 ± 0.41 | **-11.83 ± 0.94** |
| b: half, by hand | -6.55 ± 0.60 | -5.04 ± 0.74 | | -17.75 ± 1.04 |
| **c: three quarters, by hand** | -4.59 ± 0.52 | -1.98 ± 0.72 | -6.17 ± 0.41 | **-12.74 ± 0.98** |
| d: nine tenths, by hand | +3.24 ± 0.69 | +7.22 ± 1.16 | | +4.28 ± 1.41 |

Without the river's moves under 10 in 100 it is -11.2 instead of -12.7. What he wins more once the rare moves of the flop and the turn are left out too wasn't measured; on the river it was 2.0. So there is room.

**So the form for the exam** is three quarters of the trust without the brake on all three streets, by hand on the flop and the turn, with the repairs, without the moves under 10 in 100. One move at a time it is ahead of MORE_TRUST.md's form by 1.25 on the flop, 0.74 on the turn and 0.29 on the river. Whether that adds up in whole evenings is the [second set](evenings/README.md)'s question, on the machines since 17:32 UTC.

## What it can't say

- All three tables are files. A strong stranger who thinks gives less, perhaps nothing ([FREE.md](FREE.md)); the evenings' fourth and fifth tables are there for that.
- Part of what the files know about strangers is bets that the strangers' files never learned to answer ([HELPS.md](../strong_map/library/HELPS.md) says so of the hand before the flop).
- The moves are paid with our plain file playing on afterwards. A form that counts on thinking again on the next card looks a little worse here than it is.

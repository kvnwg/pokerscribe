# Many bet sizes before the flop, one shared tree after it

**For Kevin, in plain words (26 December 2026, 00:00 UTC):**

- **The question:** the best free bot beats ours only because it bets sizes ours never learned, nearly all of them before the flop. Can ours learn many more sizes without becoming too big to train?
- **The idea:** today every way of betting before the flop has its own copy of everything that comes after. That is why more sizes made the last attempt too big and too slow. Here, two hands that reach the flop with the same players, the same last raiser and about the same money left use **one** copy.
- **What stood in the way:** the program refused this idea as soon as players may just call the big blind (limp), and our best bot's tree has such hands. **That is solved and tested.**
- **Does it pay on paper? Yes.** With sharing, a tree that knows two more re-raise sizes and two more flop bets needs **34% less** memory than today's tree without them, and trains at about the same speed.
- **One size is dear:** a second opening bet (2 big blinds beside 2.5) costs 15 times as much memory as all the other new sizes together.
- **Is it stronger? Not known yet.** The lab trains tonight. First figures by about 12:00 UTC on 26 December. It costs $0, and nothing is bought.

The plan of the lab and its rule, written before any hand: `PLAN.md`.

## 1. Limps: what stood in the way

| | |
| --- | --- |
| **Why it was refused** | In today's tree limped hands already meet at the flop when the money and the players are the same. They then **forget who raised last**. The sharing needs exactly that, so the program said no (`ShareError::Merged`) |
| **The way out** | When a tree is built for sharing, all lines with the same money, the same players **and the same last raiser** meet in one subtree, limped or not. Nothing is lost: the sharing would have given them one copy anyway |
| **With sharing off** | Nothing changes. The old trees come out the same, point by point. The old tests still pass, but for the two that asked for the refusal: they now ask for the new behaviour |
| **What had to change** | Only how the tree is built (`TableTree::build_for_sharing`, `TableGame::for_sharing`). Training, playing, saved states, the exported file and its small form already look up a decision by its group. They needed no change |

**What the tests show** (new: `engine/crates/abstract_game/tests/shared_limps.rs`, `engine/crates/blueprint/tests/shared_limps.rs`):

- **The groups are right.** Two walks go through the new tree and through the full tree, where every line stands alone, step by step. At every place both name the same group, the same player to act, the same street and the same bets, and everybody in a group has the same players in, the same last raiser and money in the same band. Tested with 4 seats, and with 6 seats at 12 big blinds.
- **Training on the new tree gives the same file as on the full tree, bit for bit.** With the old trainer, with the new one, and with the new one at 128 hands a deal.
- **Stopping and going on, and the small file form, know shared files.** The file plays the same after both.
- **A tree that forgets the raiser is still refused,** so nobody can share a wrong one by accident.

## 2. The fast trainer with a shared tree

- **It knows one, without a change.** It reads and writes by group.
- **No update is lost.** The worry was that several cores write to the same shared place at the same time. The trainer locks each group while it adds. Tested: with 4 threads, with and without its private copies, the sum of all updates is exact.
- **Speed** (this container, 4 cores, 60 card groups, 25 seconds each, a download ran beside it, so roughly):

| Tree | Rounds a second | Memory after 50 seconds |
| --- | --- | --- |
| Today's | 11,200 | 4.6 GB |
| Today's, shared | 12,000 | 4.1 GB |
| Shared, with more re-raises and flop bets (`rich`) | 10,900 | 4.9 GB |

- **It is right: held against the old trainer on a small shared game** (3 players, 20 big blinds, two opens, two re-raises, limps). The fast trainer's file wins 2.1 ± 0.8 bb/100 from the old one's, so it is at least as good. A file from a hundredth of its rounds loses 47.5 ± 1.0, so the match can tell. It is a test now.

## 3. Sizes on paper

Counted by `engine/crates/abstract_game/examples/shared_sizes.rs`. **Places** are billions of numbers to train, at 200 card groups as in `big-tree`. **At 12 bytes a place, the 8.25 of today's tree are the 99 GB of its full-size training.**

| Tree | Places without sharing | **Places shared** | Against today's 8.25 | Lines that share one copy, on average |
| --- | --- | --- | --- | --- |
| **Today's** (open 2.5, re-raise 3 times, next one 2.25 times) | **8.25** | **5.20** | -37% | 1.7 |
| `wide`, the last attempt | 11.38 | 5.81 | -30% | 2.1 |
| Today's + flop bets of 0.5 and 1 pot | 8.45 | 5.25 | -36% | 1.7 |
| + a second re-raise, 1.25 pots | 9.97 | 5.38 | -35% | 2.0 |
| **+ a second fourth bet, 1.1 pots (`rich`)** | 10.56 | **5.44** | **-34%** | 2.1 |
| **+ a second open, to 2 (`rich2`)** | 21.79 | **9.15** | +11% | 2.8 |
| Today's + only the second open | 15.76 | 8.68 | +5% | 2.1 |
| `rich2` + the smallest re-raise (without the flop bets) | 47.00 | Not built | | |
| `rich2` + the smallest re-raise and one of 2 pots (same) | 48.61 | Not built | | |

- **Re-raises, fourth bets and flop bets are nearly free once the tree is shared:** 0.24 billion places for all of them. Without sharing they cost 2.3 billion.
- **A second open is dear, even shared: 3.7 billion places.** Pots opened to 2 and to 2.5 differ by about a quarter in money left against the pot. In pots with three to six players that often puts them on two sides of a border between bands, so they can't share.
- **Coarser bands save little:** with 6 bands instead of 13, `rich` goes from 5.44 to 5.26 and `rich2` from 9.15 to 8.45. So the finer 13 stay, the ones that passed L1.
- **The smallest re-raise doubles the tree itself** to 110 million decision points before sharing, 123 million in the sharing form. The map of the tree alone would take about 4 GB, and my counter stopped there. Left out for now.
- **Large opens (3.5, 5, 6) are left out.** Knowing them brought +0.09 among strong files and cost 1.38 at the weak tables (`../outside_bot/FOREIGN_AT_WEAK_TABLES.md`). Sharing doesn't change how the file reads such a bet, so I see no reason why that loss would go away. An own test can ask later.

### What the saved third could buy (asked by the manager, 00:45 UTC)

`rich` at 200 card groups is 5.44 billion places: 0.24 before the flop, **0.13 on the flop**, 1.12 on the turn, **3.95 on the river**. Today's full size has room for 8.25.

| `rich` with | Places | Room left of 8.25 |
| --- | --- | --- |
| 200 card groups everywhere | 5.44 | 2.81 |
| **1,000 on the flop** (what design B wanted) | **5.96** | 2.29 |
| 1,000 on the flop, 500 on the turn | 7.64 | 0.61 |
| 1,000 on the flop, 300 on the river | 7.93 | 0.32 |
| The second open instead (`rich2`), 200 everywhere | 9.15 | None, 0.90 too many |

- **More card groups on the flop are cheap: five times as many cost 0.52 billion places.** Few decisions lie there.
- **The second open and more card groups don't both fit** on today's machine (128 GB).
- **What they would bring isn't known.** In our own early tests more card groups didn't show against attackers (Phase 5), and heads-up 200 beat 50 by 3.6. New card tables would be needed, and an own lab test before anybody pays for them.

**What two of these sizes promised before** (measured by letting the outside bot's file answer them): the open to 2 +0.63 among strong files and +0.18 at weak tables, the re-raise of 1.25 pots +0.79 and -0.05.

## 4. Can search walk a shared tree? Yes

Asked by the manager. Tried on 26 December at 00:55 UTC with the search helper's branch (`claude/search-road-1` at 15d156152) merged into this one in a copy: its own tests of the leaf values worked out on the spot (`engine/crates/search/tests/live.rs`), with their small game (4 seats, 20 big blinds) replaced by the same game with limps and a shared tree.

- **What a pair of hands is worth from a turn or river start is what walking the file's own tree gives,** also in the shared tree. So the leaf values are right.
- **The searcher and the search laid over a file give the same answers, digit for digit,** on the flop, the turn and the river. Both read the players' ranges through the shared file.
- **Nothing is missing in the code.** Every flop start of a shared tree keeps its own chips and endings. Only the stored answers are shared, and those are looked up by group.
- One line of the seven tests fails with it: "the search's answer must differ from the file's" at the test's one chosen hand. It fails in the test's own, unshared game too, as soon as that is trained 10 times longer. So it is about the hand, not about sharing.
- **Not tried yet:** a full search with a six-seat lab file.
- The two branches merge without a conflict in the code, only in `docs/research/seeds.json`.

## 5. Which shared tree would I train at full size?

Asked by the manager at 05:47 UTC on 26 December, **written before any row of the lab test was opened.** Three findings of the night came in: the bigger tree `wide` is 1.26 ± 0.11 ahead of today's among strangers once it is trained four times as long (`../next_tree/longer/`, branch `claude/next-tree-1`). A learner who may bet any size wins 389 from five of our file with large raises before the flop, and 257 with foreign sizes after it. And ordinary people who bet one big blind whenever they would check turn our file's +22 into -9 (both `../adapting/`, branch `claude/people-kind-1`).

**What each new size costs on top of `rich`** (5.44 billion places at 200 card groups):

| Size | Places shared | More than `rich` | Without sharing |
| --- | --- | --- | --- |
| A re-raise of 2 pots (to about 6 times the bet) | 5.50 | **+0.06** | +0.65 |
| A first raise to 6 beside 2.5 | 5.94 | **+0.50** | +1.88 |
| Both | 6.01 | +0.57 | +2.65 |
| A bet of one big blind, heads-up, on the flop only | 5.49 | **+0.05** | +0.67 |
| The same, heads-up, on all three streets | 7.09 | +1.65 | +6.99 |
| Only with three players and more, on the flop | 18.63 | +13.19 | +31.14 |
| Only with three players and more, on the river | 15.19 | +9.75 | +16.92 |
| Heads-up and with more players, on every street | Can't be built: 1.6 billion decision points | | +579 |
| **All of it (`rich6`): 6, 2 pots, one big blind heads-up on all three streets** | **7.80** | **+2.36** | +12.25 |
| **`rich6` and the second open, to 2** | **12.51** | +7.07 | +34.58 |
| `rich6` with `wide`'s raises after the flop, 0.4 and 1 pot instead of 0.75 | 9.35 | +3.91 | +17.38 |

**For 110 GB in all: `rich6`. That is `rich` + a first raise to 6 + a re-raise of 2 pots + a bet of one big blind heads-up on every street.** 7.80 billion places are 94 GB, about 107 GB in all (estimated: `big-tree`'s 99 GB were 110.8). Without sharing the same tree has 22.8 billion places, 274 GB.

- **It knows the three moves that the learner used most:** the large first raise, the large re-raise, and the bet that costs almost nothing. How much of the hole that closes isn't measured yet.
- **What stays open: the tiny bet with three players and more.** Nobody can build that tree. The free answer is a reading rule: a tiny bet is read as a check (step M of `../adapting/PLAN.md`, being tested there).
- **The first raise to 6 is the one doubtful piece.** Knowing it cost the outside bot's file 1.38 ± 0.09 at the weak tables, because our deaf file calls people who raise large with too much (`../outside_bot/FOREIGN_AT_WEAK_TABLES.md`). Against somebody who has understood us the same deafness is a hole of hundreds. **So this tree needs its own lab test at the weak tables before it is bought.** Neither `rich` nor `rich2` has the 6, so tonight's test can't say.
- **Left out: the second open, to 2.** It costs 4.7 billion places here, twice as much as everything above together.
- **Also left out: `wide`'s raises after the flop.** With them it is about 125 GB in all, too close to the 128 GB of today's machine.

**For 230 GB in all: `rich6` and the second open, to 2.** 12.51 billion places are 150 GB, about 170 GB in all (estimated). `wide`'s raises after the flop would fit as well (about 15 billion places, 200 GB, estimated and not counted). This is the machine that the plain `wide` needs too, with 11.38 billion places and far fewer sizes.

**What I would do first: the 110 GB tree.** It trains on today's machine, it is smaller than `big-tree`, and it holds every size that the night's findings asked for, but for the tiny bet among three and more. The second open is worth +0.63 ± 0.18 among five of the outside bot (`../outside_bot/FOREIGN_AT_WEAK_TABLES.md`), so it is the next thing to add, not the first.

## Limits of this page

- **Sharing has a price that the lab must measure.** Lines that share a copy forget how the pot came about. L1 (16 December) saw no loss by 12 readings, but in another tree, without limps, and with the old trainer.
- The speed table is rough. The trainings of the lab give the real figures.

## Seeds

Block 1,319,041 to 1,319,120, `shared-tree` in `docs/research/seeds.json`, registered here on 25 December 2026 before the first counted hand. Machine M (1 to 5) has S = 1,319,041 + 12 (M - 1): trainings S to S+5, deals among strong files S+6, cards at weak tables S+7, fcpa6 S+8, wide-T S+9, S+10 and S+11 held. Practice and speed, never counted: 1,319,111 to 1,319,120. No held-out table, no sealed people.

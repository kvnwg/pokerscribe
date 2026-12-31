# What the fifth plan gives a clever cheat

**Status, 30 December 2026, 19:10 UTC: IT FAILS AT B's PRICE, narrowly and by one cheat of three.** With the price `pays=0.28` in place of 0.19 it holds, by count, and **the dearer price leaves the plan +6.2 ± 2.4 over B at the weak tables, enough by a hair (2.54 errors, 2.5 asked; read once, 19:10 UTC)**. Since the evening of 30 December the council that plans ahead ([PLANNING_BUILD.md](PLANNING_BUILD.md)) takes this plan's place: on top of it the fifth plan brings too little. The manager's order of 14:31 UTC, $0, lab files, this machine. Seeds 1,321,761 to 1,321,780 (practice 1,321,779 and 1,321,780).

| An evening of 300 hands brings him, bb/100 (upper end) | From B | With the fifth plan | More | By the rule |
| --- | ---: | ---: | ---: | --- |
| **One of ours among four of the other file:** the perfect cheat | -0.5 (+1.7) | +1.3 (+3.3) | +1.8 ± 0.8 | holds |
| the wild one | +0.1 (+2.9) | +2.7 (**+5.8**) | **+2.5 ± 1.3** | **fails**: at most 5 and at most 2 |
| the clever one | -1.9 (+0.2) | -2.0 (+0.2) | -0.1 ± 0.9 | holds |
| **One of ours among four plain files of ours:** perfect | +0.2 (+2.8) | +1.6 (+4.7) | +1.4 ± 0.9 | holds |
| wild | +2.4 (+5.6) | +3.4 (**+6.5**) | +1.1 ± 1.1 | **fails** by the upper end; so does B itself |
| clever | -0.2 (+1.9) | +0.6 (+2.7) | +0.8 ± 0.8 | holds |
| **Five of ours:** perfect (he strikes in 3 hands of 100) | +1.7 | +1.7 | +0.1 ± 0.6 | holds |
| clever (7 of 100) | +2.2 | 0.0 | -2.5 ± 1.5 | holds |

(1,200 deals for each cheat at each of the two tables with one of ours, 800 at five of ours. Among four strong players he strikes in 10.5% of the hands. [reading.txt](fifth_cheat/reading.txt).)

- **What it means:** in five of the six boxes with one of ours he takes a little more than from B, on average about 1.3 bb/100 an evening. That is the same thing as on 26 December: a braver picture pays the pretender a little. At five of ours nothing is lost.
- **How sure:** the wild cheat's +2.5 stands only 0.5 above the line, with an error of 1.3. So the rows don't prove that he gets more than 2. They don't clear the plan either, and the rule asks for that.

## Which price makes it hold

What he takes in a hand (g) doesn't depend on the price. The price decides **how often** the council may be open to him. So it can be counted from the same rows, with the account's own rule and the evenings that gave B its 10.5% ([price.py](fifth_cheat/price.py), [price.txt](fifth_cheat/price.txt); at 0.19 it gives 10.5% again).

| `pays=` | He strikes in | Highest upper end of the six (at most 5) | Most more than from B (at most 2) | |
| ---: | ---: | ---: | ---: | --- |
| 0.19 | 10.5% | +6.7 | +2.6 | fails |
| 0.23 | 9.0% | +5.6 | +2.1 | fails |
| 0.25 | 8.2% | +5.1 | +1.9 | misses by 0.1 |
| **0.28** | **7.4%** | **+4.6** | **+1.7** | **holds** |
| 0.30 | 6.9% | +4.3 | +1.6 | holds, with more room |

- **What it costs at the weak tables: between nothing and half of the +10.4 that the plan brings; not settled** (17:15 UTC). The purse does run dry there, against my first guess. By count (every hand that stays shut is worth an average one) it is about 5; played, it doesn't show yet. The fifth plan's own cards, 16 sessions each at the folk, `formula`, `amateur` and `learned`:

| `pays=` | Hands in which the council stays shut that were open at 0.19 | By count | Played, less 0.19, mean of the four |
| ---: | ---: | ---: | ---: |
| 0.25 | 8 of 100 | about -3 bb/100 | +1.9 ± 3.7 |
| 0.30 | 14 of 100 | about -6 | +1.1 ± 3.9 |

- **What settled it:** the plan at 0.28 on all 64 sessions a table on which B has played ([dear.sh](fifth_cheat/dear.sh), 17:12 to 18:29 UTC, [dear.py](fifth_cheat/dear.py), [dear.txt](fifth_cheat/dear.txt)). Read once, at the end: at 0.28 it goes on if it is ahead of B (at 0.19) by 2.5 errors in the mean of the four and not behind by more than one error at the folk, the bar that it passed at 0.19.

| bb/100 more than B at 0.19 | Mean of the four | Folk | Formula | Amateur | Learned |
| --- | ---: | ---: | ---: | ---: | ---: |
| the plan at 0.19 | +10.4 ± 2.4 | +5.8 ± 4.9 | +19.3 ± 5.7 | +11.6 ± 5.1 | +5.1 ± 3.7 |
| **the plan at 0.28** | **+6.2 ± 2.4** | +3.5 ± 5.4 | +8.6 ± 5.7 | +11.7 ± 4.7 | +0.8 ± 3.1 |

- **By the rule it goes on, by a hair:** 2.54 errors. The dearer price costs -4.3 ± 1.8 of the plan's win, so it was between nothing and half, as the count said, and nearer to half. In real chips +4.3 ± 3.4 over B.
- **The weak spot:** the price is picked on the same rows that failed. Whoever wants to take it for the real file should strike once more on fresh cards there.

**How often he meets an open council among four strong players:** with both forms in 10.5% of the hands (B 10.4 to 10.7%, the plan 10.4 to 10.7%), for the gate, the price and the purse are the same. What keeps him out is that B takes strong strangers for copies of itself and pays for all of them. If it is told that it sits alone, the gate is open to him in 96% of the hands and he can strike in 70 to 91% (32 evenings of this lab, [told.txt](fifth_cheat/told.txt)): then every figure of the table is seven to nine times as big. So the plan must not go together with telling it that.

**What this can't say:** one of ours among **weak** players, where he meets an open council nearly all evening (this machine could tell it only to ± 13; it needs free machines); and the whole bot with its thinking.

**Two things decided on the way:** the first look at 15:58 UTC (400 deals a cheat; [first-reading.txt](fifth_cheat/first-reading.txt)) couldn't tell for B or for the plan, so the few hands beside weak players (c) were dropped at 15:59 and the strong tables got 12 sessions in place of 8. The rule stayed as it was.

**The question.** B with our own file as a fifth plan in its play-outs (`plans=file`) wins +10.4 ± 2.4 more at the weak tables of the lab ([PLANNING.md](PLANNING.md)). On 26 December the same idea stopped at the cheat: he took a little more, so it had to pay a dearer price, and that ate the gain. How is it with B?

**Like you're five.** Somebody pretends to be a bad player until our robot gets brave, and then plays as well as he can. Does the braver picture in the robot's head make that trick pay more?

## How it is measured

- **g, what one hand with an open council is worth to him:** what he wins from the table with our council in the chair, less what he wins from the same table with our plain file there, on the same deals. An account that always covers the hand, as in every strike before (`credit=900`). B and B with `plans=file` get the same deals and the same notes.
- **He is** the perfect cheat (he has our file and reads our notes exactly), the wild one (he bluffs wildly until the gate opens, `storms:100`, then strikes like the perfect one), and the clever one with a file of his own. The attacker is `trap-all`, the best one so far.
- **An evening:** g times the share of the 300 hands in which the gate is open to him and the account covers the price, by hand-by-hand notes and bookings of whole evenings, plus what the strike itself is booked. The price is 0.19, the purse 60, as in B.
- **Tables:** (a) one of ours among four strong ones; (b) five of ours; (c) beside it, one of ours among weak players, where he meets an open council nearly all evening.
- **Lab files:** ours is the tree `six-mwi` with 60 card groups. The strong strangers and the clever cheat's own file: the same tree with 30 other card groups, seven minutes of practice. That is a weak "strong" player, so (a) also gets a table of four plain files of ours.

## The rule (the manager's, before any hand)

1. **One of ours at the table:** an evening gives him at most **5 bb/100, upper end included** (1.96 errors), and at most **2 more than from B** by the middle figure.
2. **Five of ours:** at most **2 more than from B**, one error included.
3. If it fails only by its price: which `pays=` makes it hold, and what that costs at the weak tables (the rows of `fifth/`).
4. `ahead=12:2` waits until the shares are read.

**What this machine can say in an hour, worked out before (practice deals):** a deal of six hands spreads by about 4 blinds a hand, so 1,000 deals tell g to 0.13. Where he meets an open council in a tenth of the hands, that is ± 1.3 bb/100 an evening: enough. Among weak players he meets it nearly always, so there it is ± 13: no answer, only a warning if it is very bad. That table needs free machines.

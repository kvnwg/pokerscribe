# What the fifth plan gives a clever cheat

**Status, 30 December 2026, 15:13 UTC: the rule and the sizes are fixed, no counted hand has been played yet.** The manager's order of 14:31 UTC, $0, lab files, this machine. Seeds 1,321,761 to 1,321,780 (practice 1,321,779 and 1,321,780).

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

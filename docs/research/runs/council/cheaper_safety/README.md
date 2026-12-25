# Can the council be kept safe at a lower cost? ($0, on the lab file)

**Status, 25 December 2026, 21:02 UTC: hands are being played.** It adopts nothing and changes no gate.

**First numbers, from a file that was still being written (3,341 of 4,800 open hands, V2's words, `trap6`; the full count replaces them):**

| | |
| --- | --- |
| Hands with a bill | 26% of the open hands |
| How much one bill jumps (its standard deviation) | **21.8 blinds** without a guess taken out, **20.8** with one at each of our decisions |
| Its mean | +3.2 and +4.3 blinds a bill, +0.85 ± 0.21 and +1.13 ± 0.19 an open hand |
| What `trap6` really wins more than from five plain files, same cards | +0.94 ± 0.24 an open hand |
| Largest bills | +141 and -167 blinds |

- **The bill is right on average, but it is far too loud.** Taking a guess out hardly calms it: what jumps is who wins a pot of 60 to 200 blinds after a move that we changed two streets earlier.
- **The overshoot is the whole trouble.** On paper, five councils that shut as soon as the bills have used up the credit lose +11 bb/100 with a credit of only 1 (upper bound about +20). All of that is what the last bill goes below zero.
- Next: the bill at the weak tables, and a rule that opens only while the account also covers the usual overshoot.

**The question.** Is there a way of charging that is just as safe against somebody who plans a whole session around our council, and leaves more hands open at weak tables than the flat price a hand does?

**The one principle.** Only a ratio counts: what an attacker wins for each blind charged, against what we win from weak players for each blind charged. A rule that charges both less in the same proportion gains nothing.

## The plan, written before any figure

**What is measured,** hand by hand and council by council, on both sides:

1. **Attackers:** `trap6`, `fcpa6`, `off6` and wide-T, each against five councils whose notes say "not like us" (somebody acted weak before, as in `../room_safety/`), and against five plain files on the same cards.
2. **Weak players:** the five kinds, with the related models sitting out (`formula` without G, `amateur` without R, `learned` without T and D, `gut` and `folk` with all). The council plays there **without any price**, only with its notes and its gate, so that every rule of charging can be worked out afterwards on the same hands.
3. **For every hand:** the charge of the flat price; whether everybody still in was covered at one of our decisions, so that the council could act; the moves it changed, with seat, street, kind, size, pot and who was still in; what each change was worth, played out against the very players; and **the bill**, below.

**The rules of charging that are compared:**

| | Rule | Charged |
| --- | --- | --- |
| A | The flat price, as now | Everybody whom the council is open against, every hand |
| B | Only hands in which the council could act | Who was still in then |
| C | Only changed moves | Who was still in then |
| D | A price by class: seat, number of players, street, kind of change, size of the pot | As B or C |
| **E** | **A bill afterwards** | What our being open has really won for this player in this hand, estimated without bias |

**The bill (idea 4).** The players never see our cards. So for one and the same course of a hand we can ask of all the cards we could have held: how likely was this course with the council, how likely with the plain file, and what would the player have won? Call the first two `c(h)` and `f(h)`, and the win `u(h)`. Then

> bill = sum over our hands h of (c(h) - f(h)) x u(h), divided by the sum of c(h)

is on average exactly what the player wins more because our council played and not our file, whoever the player is and whatever they know. It needs no model of the player and no cards but those shown at the end. **If the council wins from a player, the bill is below 0 and pays into the account.** An attacker can't have that.
Its weak points, to be measured: how much it jumps, and lines that the file plays and the council never does (there it knows nothing).

**Equal safety** means: the planner's upper bound (`../planner/read.py` on `claude/outside-base-1`) is not above today's council's at 0.06, which is +10.9 bb/100. A second column asks for under +5.

**The bar for a second step:** a rule promises at least +3 bb/100 over the flat price at equal safety, in the plain mean of the five kinds. Otherwise this page ends with a "no".

## Seeds

`cheaper-safety`, 1,318,841 to 1,318,880 (`docs/research/seeds.json`): acting weak 1,318,841, the strikes 1,318,842, the payers 1,318,843, the weak tables' cards 1,318,851 to 1,318,855 (formula, amateur, learned, gut, folk); held for a second step 1,318,861 to 1,318,868; practice, never counted, 1,318,879 and 1,318,880.
Weak players: 1,316,671 of the exam's tuning range and the folk's open tables 1,317,849, as in `../planner/`; who acts weak acts like 1,316,627.

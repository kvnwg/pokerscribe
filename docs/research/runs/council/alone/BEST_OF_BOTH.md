# The best of both: can one council have B's safety and most of A's wins?

**Status, 30 December 2026, 11:20 UTC: answered on paper, NO, and not built. $0, no hand played.** Booked money doesn't tell a cheat from a weak player: the cheat is booked more than they are. Sums: [`best_of_both/paper.py`](best_of_both/paper.py), every line of them: [`best_of_both/paper.txt`](best_of_both/paper.txt).

**Like you're five.** Our careful robot could do two more tricks, but only with sweets that a player has already given away. We thought: a robber must then first lose some sweets. But the way he robs looks to our robot like giving sweets away. So he fills his own jar faster than the honest beginners fill theirs, and he gets the tricks sooner than they do.

## The question

From the manager, 30 December, 10:53 UTC. B is `trim-rise-0.02`, A is `lent-rise-0.02` ([`forms.txt`](forms.txt)). A wins 10 bb/100 more than B from the exam's three weak kinds, and the clever stranger and the wild bluffer take 21 from A and nothing from B. A has two habits that B lacks: extra bluffs, and bet sizes that not all kinds of model agree on. The idea: these two only while the **booked** part of the account, without the loan and less what such hands have cost, covers the price for everybody still in.

**The rules, fixed by the manager before any sum:** if less than 3 of the 10 can come back, stop. The bar for a played form: at least 3 bb/100 over B in the mean of the three kinds and 2.5 errors; no attacker takes more than 2 bb/100 more than from B by the best guess, and his upper end stays under 5.

**After the fact:** I looked at the rows while I set up the sums. No row that exists holds both A's moves and what each player had booked before the hand, so the two sides are joined by kind and by part of the evening, not hand by hand.

## The answer

bb/100. "Comes back" is of the 10. "The cheats keep" is what the two habits still give each of them in an evening of 300 hands by his best plan, and in brackets with one standard error more.

| Price of a hand, blinds | Comes back | The clever stranger keeps | The wild bluffer keeps | The perfect cheat who only limps keeps |
| ---: | ---: | ---: | ---: | ---: |
| 0.06 | +4.5 ± 0.3 | +21.9 (+27.9) | +23.1 (+25.0) | +13.3 (+15.0) |
| **0.19, as A and B pay now** | **+2.1 ± 0.2** | **+21.4 (+27.2)** | **+20.4 (+22.1)** | **+12.2 (+13.7)** |
| 0.5 | +1.0 ± 0.1 | +19.4 (+25.1) | +8.0 (+8.7) | +5.2 (+5.9) |
| 1 | +0.5 ± 0.1 | +14.4 (+19.2) | +3.6 (+3.9) | +2.4 (+2.7) |
| 2 | +0.3 ± 0.0 | +8.4 (+11.4) | +1.7 (+1.8) | +1.1 (+1.2) |
| 4 | +0.1 ± 0.0 | +4.4 (+5.9) | +0.8 (+0.8) | +0.5 (+0.6) |

- **At the usual price 2 of the 10 come back, and nearly all of the 21 stays.** That is under the 3, so by the rule it stops here.
- **Why.** A player at the weak tables is booked 0.09 (`learned`), 0.12 (`formula`) or 0.15 (`amateur`) blinds a hand. **The clever stranger's own strike is booked 0.318 ± 0.018, the perfect cheat's 0.266 ± 0.016.** A hand costs 0.19. So a cheat can strike in nearly every hand and never runs out, while the weak players cover about one hand in five.
- **The account isn't wrong about him, it measures something else.** It books what his moves would lose if everybody played on by our file. He slowplays big hands, which is a mistake against our file (he is booked as much with our plain file in the chair). Against A's bluffs and odd sizes the same moves win. So "a cheat would have to lose first" doesn't hold: his attack is his payment.

## Does another way of charging save it?

The table charges every open hand, as the council does, and asks that all who are still in at our first decision have booked enough. Two readings are kinder to the idea:

- **Only players who are still in at our first decision pay.** At 0.19 a hand +2.8 ± 0.2 comes back; if only one of them has to have booked enough, as if every such move were made against one player, +4.7 ± 0.2. The cheats keep no less than above.
- **Only a hand in which A really bluffs more or bets another size is charged.** Then a price can be much higher:

| Price of such a hand, blinds | Comes back | The clever stranger keeps | The wild bluffer keeps | The perfect cheat who only limps keeps |
| ---: | ---: | ---: | ---: | ---: |
| 0.19 | +6.6 to +8.1 | +22.0 | +22 | +12.7 |
| 2 | +3.4 to +5.5 | +21.0 to +21.5 | +9.9 to +15.2 | +6.5 to +9.8 |
| 5 | +2.0 to +3.9 | +17.7 to +20.7 | +4.6 to +10.4 | +3.0 to +6.8 |
| 8 | +1.5 to +3.1 | +13.6 to +19.7 | +2.8 to +7.4 | +1.8 to +4.8 |
| 20 | +0.5 to +1.5 | +5.9 to +13.5 | +0.9 to +2.7 | +0.6 to +1.8 |

"Comes back": first if all must have booked, then if only one must. "Keeps": first if he meets such a move in 11.5 of 100 hands, then in 3.

**No price does both.** Wherever 3 or more can come back, the clever stranger keeps at least 13 and the wild bluffer nearly 3, and the bar allows 2. If every open hand is charged, the reason needs no table: somebody who is booked two to three times as much as a weak player can pay for at least as many hands. To give 3 of the 10 back is then to give him at least 3 of every 10 of his 21, and that is 6.

**My choice, to be seen:** if "what such hands have cost" means only the hands with such a move, 6.6 of the 10 come back at 0.19 and the rule to stop at 3 doesn't bite. I stopped all the same, because the cheats then keep all of their 21, and no higher price mends that.

So the words `bluffs=earned&sizes=earned` aren't built, and nothing is played: the strikes would be A's and B's own rows again, since an open council with a full account plays A's moves and one with an empty account plays B's.

## How sure

- **The strikes and the bookings of the cheats are real rows of the real file:** the clever stranger's 96 sessions ([`../bold/real_cheat/`](../bold/real_cheat/REAL_FILES_RESULTS.md)), the perfect cheat's after limping and after bluffing wildly ([`safer/`](safer/README.md), [`storms/`](storms/README.md)). A less B: +0.229 ± 0.031, +0.159 ± 0.020 and +0.248 ± 0.020 blinds a hand.
- **What comes back is the softer half.** Who had booked what comes from 48 evenings a kind on the lab file, scaled to what the real file's 336 to 368 evenings booked. A's lead over B by part of the evening is from those real evenings (formula +17.8 ± 2.2, amateur -2.3 ± 1.9, learned +13.9 ± 1.4; the exam says +15.1, +0.6, +14.2). The errors above hold only the luck of the 48 evenings.
- **In the second table** how often A does such a move is a lab figure: 8 of 100 hands at weak tables, and against a cheat between 3 (my guess for one of ours alone) and 11.5 (what five of ours together do).
- **What the clever stranger is booked** in his own evenings, when he isn't striking, is 0.35 blinds a hand, or 0.76 if he buys, and he wins more that way (48 evenings against our plain file). That is why even a high price hardly stops him. It is one stranger with one file.
- The wild bluffer's ten hands in the mask are booked, their cost isn't taken off him: his evening is a little less than the table says.

## What could still tell them apart

Not measured, only an idea: book a move by what it loses against **what we really do**, not against our file. Then the cheat's trap, which wins against A's bluffs, would be booked as his gain and shut A's habits, and a beginner's mistakes would stay mistakes. It needs play-outs in which we go on as the council, so a hand's booking would cost a good deal more time.

Seeds 1,321,221 to 1,321,260 (`best-of-both`) are registered; none was used.

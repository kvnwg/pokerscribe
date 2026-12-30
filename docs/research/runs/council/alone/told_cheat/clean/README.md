# The clean purse: a told council that a cheat can't fill by striking

**Status, 30 December 2026, 14:59 UTC: DROPPED for a better idea, the upper line ([`../upper/`](../upper/README.md)), before its rule was read to the end. It is no clear NO.** 96 of 240 sessions of our side; 80 evenings of `trap-all`; the bookkeeper beside one of two strangers. $0, one container. The rule below was written at 13:58 UTC, before any hand of this page was played or counted. It adopts nothing.

**A correction.** At 14:42 UTC this page said that a purse that holds keeps +2 to +3 over B untold, and "leans to NO". That figure was from the first 72 sessions, though the headline spoke of 84, and the manager dropped the purse on it. With the next two tables (24 sessions; three weak ones of the folk, where the told form wins 25, and three of `formula`) it is about +5, which is what was asked:

| Purse (price : credit) | A cheat may strike in (`trap-all`; the bookkeeper) | It costs us | Left over B untold |
| --- | ---: | ---: | ---: |
| 0.19 : 5, debts | 36%; 46% (43% allowed) | 7.8 ± 2.3 | +5.2 ± 2.4 |
| 0.25 : 10, debts | 35%; 43% | 7.3 ± 2.1 | +5.8 ± 2.3 |
| 0.30 : 15, debts | 34%; 41% | 7.4 ± 2.0 | +5.6 ± 2.4 |
| 0.38 : 15 | 33%; 40% | 7.1 ± 2.2 | +6.0 ± 2.2 |
| endless, holds nobody back | 97% | 0 | +13.0 ± 3.3 |

So **a clean purse keeps somewhat less than half of the gain, about +5, with an error as big as the question.** Nothing in the order's own grid holds against the bookkeeper too; those that do are outside it and were picked out of many, so they look a little better than they are.

What stands, whatever the last figure would have been:

- **The purse can't tell a cheat from a weak player.** A gift that counts is made to us while we play our file. Real weak players hardly make any: 0.00 to 0.02 blinds a hand. `trap-all` makes 0.012 ± 0.009, and the bookkeeper, who plays for it, 0.044 ± 0.015, at no loss that we can see (-0.011 ± 0.047 a hand). So every purse is only a cap on the number of hands, the same for both.
- **After the credit is gone nearly nothing is left:** gifts of 0.01 a hand pay for one open hand in twenty. So in an evening longer than 300 hands the gain runs out.
- The word `clean=` stays in the engine, off, with its tests: the upper line uses its split book-keeping.

**What does tell them apart, found in the same rows: how sure the notes get.** Read off after the fact, so it got its own rule and its own attacker, in [`../upper/`](../upper/README.md):

| How much surer the notes get of a player, a hand (after 100 hands; lowest twentieth, middle, highest twentieth) | |
| --- | ---: |
| `trap-all` among strangers (80 evenings) | 0.8, 0.9, 1.1 |
| Real weak players at the mixed tables, by kind | 0.0 to 0.1, 0.1 to 0.3, 0.2 to 0.9 |

Somebody who strikes isn't a little unlike us, he is wildly unlike us, more than weak players are. The gate has only a lower line. **An upper line** would shut the told door to whoever is over it when a hand starts (B's door stays as it is). On the 84 sessions:

| The told door is shut above | It costs us | Left over B untold |
| --- | ---: | ---: |
| 6 + 0.7 a hand | 0.4 ± 0.7 | +12.6 ± 3.4 |
| 6 + 0.5 a hand | 3.7 ± 1.2 | +9.3 ± 3.1 |
| 6 + 0.4 a hand | 4.3 ± 1.7 | +8.7 ± 3.0 |

`trap-all` as he is would be shut out after about 20 hands. **But he can adapt:** strike less often, or only where it is worth the most, and play our file in between. How much he keeps then is not measured, and it decides everything.

[`../README.md`](../README.md): the told form gives a clever cheat 6.6 bb/100 more an evening than our best bot does, and no smaller purse stops him ([`../purse/`](../purse/README.md)), because he fills it himself: his wild play is booked as a gift of 0.14 blinds a hand.
But what he "gives" in a hand in which our council is open against him isn't a gift. It is the strike.

## The word `clean=CREDIT:PRICE[:debts]`

Only with `shared=off`, `door=X` and `counts=now`; off by default. Two purses for each player:

- **The purse of B** (our best bot, which isn't told that it sits alone) belongs to the second door. It is B's own to the letter: all gifts, B's credit, B's price, and it is charged only in the hands in which B's door was open (when the hand started, or at one of our decisions). So the form is open wherever B would be, for a whole evening.
- **The clean purse** belongs to the told door. It is charged PRICE in every hand in which only the told door was open: when the hand started, or at one of our decisions.
  - **Clean gifts only.** As ordered: in a hand in which the council was open against him by either door, only those of his moves count that he makes after we have folded; in all other hands every move of his. *Changed below, before our side was read: only gifts made to us while we play the file.*
  - **CREDIT is for the names that sit there in the first hand of our session.** A name that comes later starts with nothing.
  - Like B's purse it never falls below zero, so bad luck is forgotten; with `debts` it may.

## A change, 30 December, 14:13 UTC, before any hand of our side was read: which gifts count

The first half of his side (40 evenings among one of the two strangers) says that the purse as ordered can't hold him, whatever it costs us:

| `trap-all` at our plain file, booked a hand | |
| --- | ---: |
| with all his moves | +0.168 |
| with those after our own fold | **+0.157** |
| so with those before it | +0.011 ± 0.013 |

**Nearly all his "gifts" are made after our cards are gone.** They aren't his strikes: he plays against the strangers, whose files he knows, and our file takes that for bad play. We get nothing from them. So with the gifts counted as ordered he may strike in 65 to 90% of the hands, for every price and credit of the grid. 43% is the limit.

**So the clean purse counts the other half:** a gift counts only if it was made **to us while we played our file**. That is: a move that he makes before we fold, in a hand in which the council was open at none of our decisions. What he does after our fold never counts, and a hand in which we were open to him counts nothing.
He can fill the purse only by really losing chips to our file, and the price is above what a strike is worth. Everything else stays as ordered, and so does the rule below. The variants stand beside it in his.py.

## The rule

**His side.** g is what a strike is worth a hand ([`../README.md`](../README.md), "The answer"), s the share of his 300 hands in which the clean purse is charged for him. B's own hands (10.5%) come on top for both forms, so what the new form gives him more than B is **100 x s x g**.

1. **A purse holds** if that is at most 5 bb/100 for both cheats, by the middle g and by the upper one: the clever cheat 0.076 (upper 0.115), the perfect one with his own two figures. So s may be at most 0.05 / 0.115 = 43%.
2. s is worked out purse by purse from evenings of `trap-all` among the lab's strangers, 40 beside each of two, on new cards, with both kinds of gifts kept hand by hand. The gate opens after 9 hands. He may keep his name or take a new one every 110, 60, 30 or 17 hands; a new name has no clean credit. The largest s counts.
3. **Stricter than the order: the bookkeeper.** `trap-all` doesn't care what is booked. Somebody who knows the purse plays for it: `books:trap-all:0.6` counts a booked blind as 0.6 blinds won (0.115 / 0.19). In the hands in which he fills the purse he wins d less than `trap-all` on the same cards. So for him it is 100 x (s x g - (1 - s) x d), d not below 0. A purse has to hold against him too.

**Our side.** The mixed sessions of [`../purse/`](../purse/README.md) (240 sessions, the same cards), one arm with B's own purse and a clean one that never runs dry. From its book every purse is worked out: which hands it wouldn't have covered, and what the council's own moves there were worth. What is left over B untold stands beside it.

4. **The grid:** price 0.12, 0.15, 0.19; credit 5, 10, 15, 20, 30; with and without debts. If none holds, prices 0.25, 0.30, 0.38 and credit 0 are looked at too and called what they are: outside the order's grid.
5. **Chosen: of all that hold, the one that costs us least;** within one error of it the one with the smaller credit.
6. **Then the chosen one is played** on the same 240 sessions beside the endless purse and beside B untold, to check the sum; and at five weak ones (`formula`, `amateur`, `learned`, 16 sessions each) beside B untold: it may be open in at most 2 of 100 hands fewer than B, by session, error included (1.96).
7. **NO at once** if the chosen one keeps less than +5 bb/100 over B untold at the mixed tables.

Cards: his evenings 1,320,593 to 1,320,595, ours 1,320,592 again (the same sessions on purpose), five weak ones 1,320,596, practice 1,320,631 to 1,320,640.

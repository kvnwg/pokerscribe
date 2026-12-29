# Trust more when we sit alone: a price that goes by the square ($0 so far)

**Status, 29 December 2026, 22:40 UTC: the rule is built and off in every named council (`copies=2`). The paper says what a cheat takes from it. What it wins at the weak tables is being played.** Nothing here adopts anything, and how safe is safe enough is for the owner to say.

**Like you're five.** Our robot plays tricks on weak players, and because one of them could be a cheat, it has pocket money: when the money is gone, the tricks stop. If five of our robots sit at one table, a cheat could rob all five, so each of them has to be careful with its money. But if our robot sits there alone, the pocket money hardly stops the cheat (the cheat is so busy with the weak players that our book thinks it is paying all the time), and it stops a lot of good tricks. So: as long as the others could be robots like us, be stingy. Once we know that we are alone, be generous.

## Why

From the rented rows (`../bold/rented/RESULTS.md`, the real file, `trap-all`, the worst cheat found so far):

| A cheat who knows everything takes, bb/100 (upper bound) | Five of ours | One of ours alone |
| --- | ---: | ---: |
| Today's council | +13.6 (+22.3) | +9.3 (+16.5) |
| V2 (`agreed` at 0.19, credit 5) | +10.2 (+14.9) | +18.1 (+27.6) |
| ... with a credit of 30 | +20.5 (+27.1) | +22.0 (+33.2) |

- **Alone, 80 to 99% of the hands are open to the cheat whatever the account says.** At weak tables the cheat's best moves against the weak players look like gifts to our file, so the book pays for it. Only a price of 0.5 a hand and more would help, and that would take most of our win.
- **What the account costs us there is large.** With a credit of 60 instead of 7.5 the candidate wins 19.0 ± 1.9 bb/100 more in the mean of the five weak kinds.
- **With five of ours the account is what protects us.** There a large credit costs as much as it wins.

So the two cases need two prices, and the council can tell them apart: it knows at every hand how many of the others may still be councils (`sharing` in `engine/crates/council/src/agent.rs`).

## The rule

`copies=X`: a hand costs the price times (the number of councils that may share what a player gives) **to the power X**. Until now X was 1. With `copies=2` a hand costs 25 prices beside four unknown players, 4 prices if one other may be a council, and one price if we are surely alone. With `counts=now` what was used before is counted anew at every look, so the first hands of an evening aren't paid 25 times for good (`../cheaper_safety/README.md`, rule F). The credit is 60 blinds.

**Why it is safe with several of ours.** If n of us sit there, each of the n knows that there are at least n (nobody is ruled out who is one), so each may use at most the part 1/n² of what a player gave and of the credit, and together we use at most 1/n of it. The plain price allowed all of it.

On paper (`../bold/safety/paper.py`, the best plan of a whole session, `trap-all`'s strikes, the same rows as above):

| bb/100 (upper bound) | Five of ours | One alone |
| --- | ---: | ---: |
| Today's council | +13.6 (+22.3) | +9.3 (+16.5) |
| **`agreed` at 0.19, `copies=2&counts=now`, credit 60** | **+5.0 (+6.5)** | +22.6 (+34.0) |
| ... credit 30 | +2.8 (+4.0) | +22.0 (+33.2) |
| **Today's careful way at 0.06, `copies=2&counts=now`, credit 60** | **+6.0 (+8.9)** | +9.6 (+17.0) |
| ... credit 30 | +3.5 (+5.5) | |

For five of ours the paper takes `pays=0.95` (25 x 0.19 / 5) and 0.30. A test shows that five councils at `pays=0.02&copies=2` play the very hands of five at `pays=0.1` (`engine/crates/council/tests/copies.rs`).

**So there are two different offers:**

1. **As careful as today, for more:** today's way of listening with the new counting. With five of ours a cheat takes less than half of what it takes today, alone the same.
2. **Braver, for much more:** the `agreed` way (with fitted models or without) with the new counting. With five of ours safer than today. Alone the cheat takes about 23 instead of 9.

What each wins at the weak tables decides, and what the cheat takes from the fitted form (nobody has measured it).

## Do five of ours go on counting five?

The rule leans on it: a council that takes its mates for strangers would think that it sits alone. The braver a council plays, the less it plays like our file. Measured on the notes of the strikes (`lost.py`, `lost.txt`; the real file, `trap-all`'s and `trap6`'s warm-ups, somebody acting weak beside five open councils):

| After so many hands of the braver way (`agreed`, with fitted models) | Mates taken for strangers | Fewest that anybody counted | The mean of 1/m² instead of 0.040 |
| --- | ---: | ---: | ---: |
| 10 | 0 to 4% | 3 | 0.040 to 0.044 |
| 40 | 3 to 4% | 4 | 0.043 to 0.044 |
| 100 | 5 to 8% | 3 | 0.045 to 0.048 |

**Nobody ever counted one or two.** A council that has lost a mate or two asks 16 or 9 prices instead of 25, so on average a hand costs 10 to 20% less than the paper reckons with after 100 hands. That lifts the +5.0 of the table above to somewhere under +6. Sessions of 300 hands weren't looked at.

## What may hide something

- **One alone:** the bookings of the strikes are lent from five councils, and only 8 sessions a kind were struck (errors of 0.04 to 0.06 a hand). More are being played.
- **Two, three or four of ours at one table** were never struck. The proof above says that together they use at most a half, a third or a quarter of what was given, so they lie between the two columns.
- **When does the council know that it is alone?** Only when everybody else is surely unlike our file (95%). A strong stranger may take long to be ruled out, and until then hands are dear.
- **A cheat who sits down with four real strangers** meets the "alone" case. That is the case of an ordinary table, and the second column is its price.
- **Somebody who comes back under a new name** gets the credit of 60 again. Alone that costs little more than the column says, because nearly every hand is open there anyway.
- **Mixed tables** (some weak, some strong) are another page's: there the gate shuts the council, not the account.

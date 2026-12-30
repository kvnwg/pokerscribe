# Trust more when we sit alone: a price that goes by the square ($0 so far)

**Status, 30 December 2026, 02:35 UTC: answered. `lent-rise-0.02` wins 31.4 ± 1.5 bb/100 more than today's council at three weak kinds and is level with it among strong strangers (-0.10 ± 0.11, 1,904 sessions). It sits in an exam since 02:30 UTC ([`../../exam/braver/PLAN.md`](../../exam/braver/PLAN.md)), beside a more careful form that gives a cheat less ([`safer/README.md`](safer/README.md), `trim-rise-0.02`, +21.8 ± 1.2).** On the way: the plain rule took strong strangers for weak ones; a gate that climbs with every hand (`rise=`) mends that. Nothing here adopts anything, and how safe is safe enough is for the owner to say.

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

## What it wins at the weak tables: a first look

The real file `five`, 8 sessions of 300 hands a kind (16 at `formula`), on the cards of the first rented job, so that its forms stand beside these (`python3 read.py weak`; rows in `rows/weak/`). bb/100, each changed move priced against the very players, one standard error:

| | Over the plain file | Less today's council |
| --- | ---: | ---: |
| Today's council | +16.5 ± 3.6 | |
| Bravest form of the first rented job (`bold-fitted`) | +40.5 ± 6.2 | +24.0 ± 5.7 |
| **`alone-fitted`:** 0.19 a hand, credit 60, `copies=2`, models fitted to the player | **+50.6 ± 7.4** | **+34.1 ± 7.0** |
| `alone-fitted-30`: the same with a credit of 30 | +47.2 ± 7.9 | +30.7 ± 7.5 |
| `alone-agreed`: the same without fitted models | +44.8 ± 7.8 | +28.3 ± 6.9 |
| `alone-today`: today's careful way at 0.06, with the new counting | +20.6 ± 3.6 | +4.1 ± 1.6 |

By kind, `alone-fitted` less today's: `formula` +35 ± 11, `amateur` +23 ± 15, `learned` +41 ± 14, `gut` +63 ± 21, `folk` (copies of real people) +9 ± 16.

**These cards flatter.** `bold-fitted` has +24.0 here and +14.8 ± 0.9 in the rented job's 400 sessions a kind. What the new counting adds to it is +10.1 ± 6.2. So the best guess for `alone-fitted` is **about 25 more than today's council**, not 34. The careful way gains little from the new counting: what wins is the braver way of listening to the models, and the new counting lets the council play it in more hands.

## Among strong players

A credit of 60 blinds could keep the council open all evening against a strong stranger, who is surely unlike us too. Two looks, five strong strangers at the table:

- **The real file** among five copies of `small`, then of `second` (`strong_real.sh`, `python3 read.py strong`): `alone-fitted` less today's council -1.0 ± 0.7 (16 sessions) and +0.3 ± 1.1 (8 sessions). Not settled.
- **A lab file** among five lab strangers ([`STRONG_TABLES.md`](STRONG_TABLES.md), 40 sessions): +0.16 ± 0.19 less today's. No loss, and the council is open in only 0.2 to 0.4% of the hands: the more it sees of a strong player, the clearer it gets that he plays more like our file than like any weak model.

**Where the council is open among strong ones, it is so by luck, early, just above its line** (`sure.sh`, `sure.py`; `alone-agreed`, 13 sessions among five of `small`): of 93 open decisions 73 stood below 99%, 90 below 99.9%.

**So a stricter line is a cheap mend: `sure=X`.** The council acts against a player, and takes him for no council, only once it is that sure. At the weak tables little is won just above the usual line (8 sessions a kind, what the changed moves were worth by how sure the council was):

| bb/100 | 95 to 99% | 99 to 99.9% | More |
| --- | ---: | ---: | ---: |
| `formula` | +3.6 ± 2.0 | +1.4 ± 1.7 | +51.1 |
| `amateur` | -1.1 ± 2.0 | 0.0 ± 0.7 | +19.0 |
| `learned` | +1.8 ± 2.6 | +5.6 ± 3.8 | +47.9 |
| `folk` | -3.8 ± 2.3 | +4.6 ± 5.0 | +14.7 |

99% costs about nothing there, 99.9% perhaps 3 bb/100. Both are played on the same cards at the weak and strong tables now (`surer.sh`, `line.sh`).

## A gate that rises with every hand (`rise=X`)

**What strong strangers showed** (real file, rounds 0 to 7 and the first look, 56 sessions beside `small` and 40 beside `second`, `strong_real.sh` and `strong_more.sh`, priced, less today's council): `alone-fitted` **-1.7 ± 0.6 bb/100** (-1.9 ± 0.9 and -1.6 ± 0.8), `alone-agreed` -1.0 ± 0.7, `alone-fitted` with `sure=0.999` -1.3 ± 0.7. That is a loss, and it would fail an exam. It comes from about two changed moves an evening, most of them extra value bets against one player, all through the evening.

**Why a lab doesn't show it** (`STRONG_TABLES.md`: no loss, ± 0.14): by `nearness` (`../bold/real_cheat/`) the real file and the real strangers make another move on 11 to 14% of the chances before the flop and on 27 to 30% after it. Two files from the lab differ by 5% and 16%, so there the council is hardly ever open.

**The cause.** The gate asks whether a player is unlike our file. A strong stranger is, only because he isn't us. How sure the notes are, in the logarithm of the odds (the gate is 2.94), at the hands at which the council was open:

| Hands of the evening | 0 to 50 | 50 to 100 | 100 to 150 | 150 to 200 | 200 to 300 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `learned`, the weak kind that grows slowest: a tenth below, half below | 3.4, 4.9 | 3.9, 8.0 | 6.2, 13.2 | 11.5, 18.3 | 14.5, 26.3 |
| `formula` | 4.1, 6.1 | 5.2, 13.2 | 14.2, 24.8 | 21.4, 38.6 | 34.2, 56.0 |
| The strong stranger `small`: half below, nine tenths below | 3.2, 5.1 | 3.0, 8.8 | 3.9, 7.0 | 3.1, 3.4 | 3.4, 5.4 |

Against weak players the notes climb by 0.1 to 0.25 with every hand. Against a strong one they hover just above the line. So the line should climb too: with `rise=0.02` the council must be surer by 0.02 for every hand that it has notes on a player for. Tried on those logs, it keeps 95 to 99% of the open decisions at the weak tables, worth the same, and 18% at the strong one.

**How it will be read, written at 00:17 UTC on 30 December, before any hand with `rise=` was looked at.** Forms: `lent` and `safer`, each as it is and with `rise=0.02` (`forms.txt`), and later the same for whatever `safer/README.md` finds.

1. **Strong tables.** Priced, less today's council on the same cards, `small` and `second` counting the same. A form may go to an exam only if its figure less two errors is above -0.75 bb/100. Rounds 0 to 13 on the manager's machine are a first look. **The answer is read once, from rounds 14 to 133, which four free machines play** (`strong_free/`).
2. **Weak tables.** `rise=0.02` must keep at least 90 of 100 parts of what the same form wins over today's council in the mean of the five kinds, on the same cards.
3. If 0.02 fails 1 and keeps 2, 0.03 is played. If no `rise` passes both, the new trust rule doesn't go to an exam as it is.

**Two steeper rises, added at 00:50 UTC, before any hand with `rise=` from the free machines was looked at.** Why:

- `room --track` on the real strangers (24 sessions each, seed 1,320,451 from session 5,000, today's council, not counted): after 299 hands 24% of the seats of `small` and 12% of `second` stand above the gate, and the highest tenth of `small` is at +10.7 and climbing. A helper showed that chance alone does that ([`STRONG_TABLES.md`](https://github.com/kvnwg/pokerscribe/blob/claude/mixed-pots-1/docs/research/runs/council/alone/STRONG_TABLES.md) on his branch): the notes on a strong stranger walk up and down by luck, 0.6 a hand, and the longer the evening the more seats walk over a fixed line.
- For such a walk the right line climbs by half of what the slowest weak player climbs (0.1 a hand): about 0.05.
- On the logs (four weak kinds, 24 sessions each; the strangers from `--track`):

| The gate climbs by | 0 | 0.02 | 0.04 | 0.06 | 0.08 |
| --- | ---: | ---: | ---: | ---: | ---: |
| open decisions kept at the weak tables | 100% | 97% | 93% | 87% | 79% |
| of them at `learned`, whose notes climb slowest | 100% | 95% | 86% | 71% | 53% |
| seats of `small` above the gate | 18.6% | 10.1% | 5.0% | 2.2% | 0.9% |
| seats of `second` above the gate | 15.0% | 8.8% | 5.2% | 2.6% | 1.2% |

**So the rule becomes** (it takes the place of 2 and 3 above): on the same cards `lent` with 0.02, 0.04 and 0.06 at `formula`, `amateur` and `learned`, and at both strangers beside today's council. Taken is **the steepest rise that keeps at least 90 of 100 parts of what `lent` with 0.02 wins over today's in the mean of the three kinds.** It goes to the exam only if its strong figure (less today's, both strangers counting the same) is above -0.33 in the middle and above -0.75 with two errors taken off. -0.33 comes from the exam's own plan: with a true loss of 0.4 it still passes 9 times in 10.

**What if the one taken loses too much?** Added at 01:27 UTC, with a third of the weak rows seen (0.04 keeps 88 ± 5 of 100 parts, 0.06 keeps 74 ± 5) and before any strong row with 0.04 or 0.06 was looked at. Then the next steeper one is held against the same strong bar, and the first that holds it goes to the exam, if it still leads today's council by at least 10 in the mean of the three kinds and by at least 2 at `amateur`. If none holds it, `lent` doesn't go. The exam plays on fresh cards, so choosing here can't make a bad form pass there.

**When it is read,** written at 01:57 UTC, when the exam's kit was ready earlier than planned: once, at the moment when the last strike on `trim` is in (`safer/README.md`), at the latest at 02:20 UTC. Until then the strong rows are only counted: 608 sessions of `small` and 496 of `second` hold today's council and all three rises.

**Read at 02:23 UTC. `lent` with a rise of 0.02 is taken, and it holds the strong bar.** All priced, bb/100 less today's council, on the same cards:

| | `formula` | `amateur` | `learned` | the three together | keeps, of 100 | `small` | `second` | both strangers |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `lent`, flat | | | | | | -0.31 ± 0.37 | -0.35 ± 0.28 | -0.33 ± 0.23 |
| **0.02** | **+50.0 ± 2.9** | **+8.9 ± 2.9** | **+35.4 ± 1.8** | **+31.4 ± 1.5** | 100 | -0.35 ± 0.17 | +0.14 ± 0.15 | **-0.10 ± 0.11** |
| 0.04 | +45.8 ± 2.8 | +8.7 ± 2.9 | +28.6 ± 1.7 | +27.7 ± 1.4 | 88 ± 3 | -0.35 ± 0.18 | +0.22 ± 0.17 | -0.07 ± 0.12 |
| 0.06 | +43.1 ± 2.8 | +7.1 ± 2.8 | +21.3 ± 1.6 | +23.8 ± 1.4 | 76 ± 3 | -0.35 ± 0.17 | +0.27 ± 0.17 | -0.04 ± 0.12 |

- Weak tables: 336 evenings of 300 hands at `formula`, 216 at `amateur`, 368 at `learned`. In plain chips the three together: +32.7 ± 1.9, +28.6 ± 1.9, +24.4 ± 1.8.
- Strong tables: only rounds 14 to 133, which nobody had looked at: 960 and 944 sessions with 0.02, 872 and 744 with the steeper ones, 296 and 240 flat. With two errors off 0.02 stands at -0.33, and -0.75 is asked for.
- 0.04 keeps 88 of 100 parts and 90 were asked for, so it isn't taken. A steeper gate would have saved nothing that these hands can show: at the strangers all three rises lie within a tenth of each other. That `small` costs a little (two errors) and `second` doesn't stays with each of them.
- **The rows that came in after the reading** (the machines stopped for the exam at 02:30 UTC) change nothing: `python3 choice.py` prints everything from `rows.tar.xz`, 0.02 at +31.9 ± 1.3 with 328 evenings at `amateur`, 0.04 at 89 ± 2 of 100 parts; at the strangers with all rounds, also those that had been looked at, 0.02 at -0.14 ± 0.11 (2,120 sessions).

A gate that asks for more can't help a cheat: he has to act weak for longer to stay in.

## How it could be broken, and two mends that are being tried

A helper played the thief and looked for ways to get more out of the rule ([`BREAK_IT.md`](BREAK_IT.md); on paper, `trap-all`'s strikes, bb/100 more than from plain files):

- **The count of councils can't be cheated,** as far as this shows: two or three of ours beside weak players rule out a mate in 0 to 2% of the hands.
- **Two of ours together lose about as much as one alone** (+21.5, today +16.8). Five lose +5.0, three +13.2.
- **New names are the hole.** Somebody who leaves and comes back under a new name lives on the credit alone: +56 with five of ours, where today's council gives +26. **The mend: the credit is shared as well** (`lent=1`: 60 blinds alone, 30 if two of ours may be there, 12 if five). Then +10, and every table with two of ours or more loses less than today in an evening.
- Two friends who hand each other presents (+55) and a cheat who buys trust before the flop (+7 with five of ours, +23.5 at today's council) exist today as well.

**A safer way of playing** ([`safer/README.md`](safer/README.md)). Another helper took both sides apart, move by move (`../worth_price/README.md`). Calls where the file folds and extra bluffs win us 5 of 49 bb/100, and give the worst cheat 37 of 81. In the old frame that didn't matter, because the price decided. Alone, with a full account, it does. So the rule is played without these two (`calls=off&bluffs=off`), with the shared credit, at the weak tables and against the cheat, tonight on 13 free machines.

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
- **When does the council know that it is alone?** Only when everybody else is surely unlike our file (95%). A strong stranger is hardly ever ruled out, and while he sits there hands are dear.
- **A cheat who sits down with four real strangers** meets the "alone" case. That is the case of an ordinary table, and the second column is its price.
- **Somebody who comes back under a new name** gets the credit of 60 again. Alone that costs little more than the column says, because nearly every hand is open there anyway.
- **Mixed tables** (some weak, some strong) are another page's: there the gate shuts the council, not the account.

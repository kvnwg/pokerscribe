# Reading weak players better: the details

`README.md` has the answer. Here is every step in the order it was done, 25 December 2026. `PLAN.md` has what was fixed beforehand.

## Bits of the known ones

How many bits a decision each loses against the truth, the player's own strategy. The three weak kinds together, 40 sessions a kind, the notes after 30, 100 and 300 hands taken together. Fewer is better. `known.txt` has every measure, kind and number of hands.

| Bits lost | Chips (`../room`) | A: the move | B: with the cards known | C: both | D: B against a bet | E: B after the flop | F: B by the pot |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The truth | +259 | 0 | 0 | 0 | 0 | 0 | 0 |
| The right maker, other people | +207 | 0.023 | 0.127 | 0.264 | 0.146 | 0.090 | 0.119 |
| Our four kinds, their average | +102 | 0.068 | 0.317 | 0.595 | 0.365 | 0.296 | 0.354 |
| The pot, weighed by fit | +71 | 0.058 | 0.291 | 0.548 | 0.332 | 0.315 | 0.368 |
| **The pot less the average** | -30 | -0.010 ± 0.001 | -0.026 ± 0.003 | -0.047 ± 0.006 | -0.033 ± 0.004 | +0.019 ± 0.005 | +0.014 ± 0.007 |

**Over all decisions the pot foretells better than the average, and still wins less.** Only after the flop, or weighed by the size of the pot, does it foretell worse. Most decisions are before the flop and small. The chips are won on the flop and later.

**The measure is F**, the bits with the cards known, each decision counted by the size of the pot. The rule written beforehand picks it. So does the second rule, written when eight known ones had been played: of 69 pairs that differ clearly in chips it puts 63 in the right order, the others 58 to 62 (`order.txt`).

## Chips of the known ones

`room`, without any caution, priced, 40 sessions a kind, the players and cards of the other session on our own lab file. Its figures come out again: 259, 207, 102 and 71 there.

| bb/100 more than the plain file | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| The truth | +433 | +208 | +114 | **+252 ± 9** |
| The right maker | +420 | +114 | +111 | **+215 ± 10** |
| The average: each kind has its own plan | +160 | +52 | +86 | **+99 ± 6** |
| **Control: the average's belief, one plan for all, as in the pot** | +116 | +43 | +65 | **+74 ± 5** |
| The pot: weighed by fit, one plan for all | +124 | +25 | +70 | **+73 ± 7** |
| G alone (300 invented) | +140 | -9 | +39 | +57 ± 6 |
| T alone (16 learned types) | +134 | -86 | +91 | +47 ± 9 |
| R alone (200 amateurs) | +55 | +21 | -180 | -35 ± 9 |
| D alone (16 doubles) | -142 | -264 | -227 | **-211 ± 14** |

**Weighing by fit isn't what costs the pot its chips.** With the average's belief it wins the same (+1 ± 7 between the two). The average wins 26 ± 8 more because each kind plays on by its own plan and all must like the move on average.

**The average is a caution of its own.** At the amateur kind the four alone win -9, -86, +21 and -264, and together +52.

**Bits don't show everything.** D has good bits and loses the most chips. Nearly all of it goes with raises before the flop and with bets of three pots and more, to which it thinks people fold. When the plain file plays, such spots hardly ever come up, so its sessions can't show the mistake. That is why the last choice is made by chips, on our own players.

## The candidates at our own practice players, in bits

Fresh players of our own four makers, none of them in the council's library, 20 sessions a maker, the related kind of model taken away. This is where the numbers are learned, so it proves nothing about the exam's players. `practice-soft.txt`, `practice-fitted.txt`.

| Bits lost, F, less than the average's (0.466) | Between the kinds: no weight | By fit, 15 / (15 + hands) |
| --- | --- | --- |
| Softer weights within a kind | -0.023 ± 0.003 | **-0.064 ± 0.005** |
| Only a floor of 0.1 under every move | -0.072 ± 0.009 | -0.104 ± 0.010 |
| **Fitted models, pull 1, floor 0.1** | -0.144 ± 0.013 | **-0.156 ± 0.013** |

**Fitted models save about a third of the lost bits, softer weights about a seventh.** Once the models are fitted, the weights hardly matter. A part of the gain is only a floor: our models say "never" too often.

## The candidates at our own practice players, in chips

The same players, 40 sessions a maker, no caution, the related kind of model taken away, priced. More than the plain average of the kinds:

| bb/100 | G | T | D | R | Together |
| --- | --- | --- | --- | --- | --- |
| The average itself, over the plain file | +135 | +65 | +31 | +25 | **+64 ± 8** |
| Softer weights within a kind (15) | -16 ± 19 | +12 ± 11 | -4 ± 6 | +16 ± 18 | **+2 ± 7** |
| The same, and a little between the kinds (15, 5) | -52 ± 24 | +15 ± 11 | +2 ± 7 | +45 ± 22 | **+3 ± 9** |
| **Fitted models: pull 1, floor 0.1** | **+95 ± 20** | -9 ± 13 | +21 ± 6 | +24 ± 23 | **+33 ± 8.5** |
| The same with a floor of 0.05 | +83 ± 24 | +9 ± 13 | +7 ± 7 | +28 ± 24 | +32 ± 9 |
| The same with floor 0.1 and weights 15, 5 | +38 ± 24 | -3 ± 14 | +24 ± 6 | +17 ± 21 | +19 ± 9 |
| No corrections, only the floor of 0.1 | -83 ± 24 | -14 ± 11 | +28 ± 6 | -147 ± 18 | -54 ± 8 |
| More between the kinds (15, 15), the fewest bits | -219 ± 26 | | | | |
| (0.1, 0.1) | -193 ± 31 | | | | |
| (15, 40) | -286 ± 33 | | | | |

**Fitted models win about half as much again as the average, +97 against +64.** It is the corrections that do it: the floor alone, which looked good in bits, loses chips.

**Softer weights win no chips.** And weighing the kinds by their fit costs a lot at the first maker. Nearly all of it is raises of three pots and more, to which one kind of model thinks that people fold. Such raises never come up in what the notes saw, so no fit warns of them.
The plain average guards against it, because the other kinds don't believe it.

## The candidates at the exam's tuning players, in bits

Fresh players of the exam's three weak kinds (tuning range), 40 sessions a kind, read once with the numbers fixed before. F, the notes after 30, 100 and 300 hands together. `candidates.txt` has the rest.

| Bits lost, F | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| The right maker, other people | 0.166 | 0.180 | 0.001 | 0.116 |
| **Without the related kind of model** | | | | |
| The average | 0.604 | 0.450 | 0.431 | 0.495 |
| Softer weights (15, 5) | +0.004 ± 0.003 | -0.018 ± 0.003 | -0.052 ± 0.005 | **-0.022 ± 0.002** |
| Fitted models, floor 0.1 | -0.069 ± 0.010 | 0.000 ± 0.007 | -0.145 ± 0.021 | **-0.071 ± 0.008** |
| **With all four kinds** | | | | |
| The average | 0.510 | 0.398 | 0.160 | 0.356 |
| Softer weights (15, 5) | -0.016 ± 0.005 | -0.012 ± 0.003 | -0.030 ± 0.003 | **-0.020 ± 0.002** |
| Fitted models, floor 0.1 | -0.009 ± 0.007 | +0.013 ± 0.006 | -0.003 ± 0.008 | 0.000 ± 0.004 |

**Both pass in bits without the related kind.** The fitted models close about a fifth of the gap to the right maker, less than at our own practice players. **With all four kinds they foretell no better than the average.** Softer weights save a little everywhere.

## The first candidates at the exam's tuning players, in chips

The players and cards of the known ones, 40 sessions a kind, **without the related kind of model**, no caution, priced:

| bb/100 over the plain file | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| The average | +162 ± 11 | -2 ± 10 | +40 ± 11 | **+67 ± 6** |
| Fitted models, floor 0.1 | +120 ± 14 | -89 ± 14 | +57 ± 11 | **+29 ± 8** |
| The lead of the fitted models | -42 ± 12 | -87 ± 14 | +16 ± 13 | **-37 ± 7.5** |

**They fail, by five errors, with fewer bits.** So the measure missed something: in the plain file's sessions people hardly ever face the raises that the council makes. In sessions that the council plays itself, the floor of 0.1 makes the fitted models worse than the average at the amateur kind, and a
floor of 0.01 makes them better (`PLAN.md`, "The second round").

## The second candidate at fresh players, in chips

Tuning seed 1,316,694, 40 sessions a kind, **without the related kind of model**, priced. `pull=1:1:0.03`, chosen at our own players.

| bb/100 over the plain file | Formula | Amateur | Learned | Together | The lead |
| --- | --- | --- | --- | --- | --- |
| No caution: the average | +178 ± 12 | -32 ± 9 | +40 ± 10 | +62 ± 6 | |
| **No caution: fitted models** | +182 ± 13 | -4 ± 15 | +68 ± 9 | **+82 ± 7** | **+19.8 ± 6.5** |
| The usual caution: the average | +76 ± 7 | +5 ± 7 | +14 ± 4 | +32 ± 4 | |
| **The usual caution: fitted models** | +98 ± 8 | +13 ± 8 | +31 ± 4 | **+47 ± 4** | **+15.3 ± 3.8** |
| With the account: the average | +59 ± 8 | +3 ± 6 | +11 ± 4 | +24 ± 3 | |
| With the account: fitted models | +69 ± 8 | +10 ± 7 | +11 ± 3 | +30 ± 4 | +5.9 ± 3.2 |

The lead without caution decides, and it asked for 2.5 errors: it has 3.0.

**The repeat, 80 new sessions a kind, without caution, fails:**

| bb/100 over the plain file | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| The average | +163 | -5 | +50 | +69 ± 5 |
| Fitted models | +185 | -9 | +54 | +77 ± 5 |
| **The lead** | +22 ± 11 | -4 ± 10 | +5 ± 7 | **+7.5 ± 5.3** |

That is 1.4 errors and it needed 2.5. The first 40 sessions aren't counted in it.

**The question with caution, 80 sessions a kind that nobody had read** (120 to 199), the rule written before. Both figures pass:

| bb/100 over the plain file | Formula | Amateur | Learned | Together | The lead |
| --- | --- | --- | --- | --- | --- |
| The usual caution: the average | +71 ± 5 | +17 ± 5 | +21 ± 3 | +36 ± 3 | |
| **The usual caution: fitted models** | +95 ± 6 | +21 ± 5 | +29 ± 3 | **+48 ± 3** | **+11.8 ± 3.0** |
| With the account: the average | +46 ± 4 | +11 ± 4 | +9 ± 2 | +22 ± 2 | |
| **With the account: fitted models** | +63 ± 7 | +12 ± 3 | +15 ± 2 | **+30 ± 3** | **+7.7 ± 2.5** |

**When in a session the lead comes** (without the related kind, together):

| The lead, bb/100 | Hands 1 to 30 | 31 to 100 | 101 to 300 |
| --- | --- | --- | --- |
| No caution, sessions 0 to 39 | -2 ± 23 | -11 ± 14 | +34 ± 8 |
| No caution, sessions 40 to 119 | -23 ± 17 | -5 ± 11 | +17 ± 6 |
| **The usual caution, sessions 120 to 199** | 0 ± 6 | +6 ± 6 | **+15.7 ± 3.7** |
| With the account, sessions 120 to 199 | 0 ± 6 | +8 ± 6 | +8.8 ± 3.0 |

The last column was seen in the first two lines and predicted for the third before it was read. With caution the first 100 hands lose nothing, so the fitting needn't start later.

## The second candidate with all four kinds of model

The same players and cards as in the first test (sessions 0 to 39), so the two can be compared.

| bb/100 over the plain file | Formula | Amateur | Learned | Together | The lead |
| --- | --- | --- | --- | --- | --- |
| No caution: the average | +178 ± 13 | +51 ± 9 | +81 ± 9 | +103 ± 6 | |
| No caution: fitted models | +180 ± 13 | +38 ± 10 | +108 ± 10 | +109 ± 6 | +5.2 ± 7.1 |
| The usual caution: the average | +87 ± 9 | +36 ± 6 | +51 ± 6 | +58 ± 4 | |
| The usual caution: fitted models | +90 ± 7 | +19 ± 8 | +68 ± 7 | +59 ± 4 | +0.9 ± 4.0 |
| With the account: the average | +60 ± 8 | +21 ± 5 | +31 ± 5 | +37 ± 4 | |
| With the account: fitted models | +61 ± 8 | +13 ± 6 | +50 ± 6 | +41 ± 4 | +3.7 ± 3.0 |

**What a kind is worth that knows the maker:** the average with all four, less the average without the related one, on the same cards.

| bb/100 | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| No caution | 0 ± 14 | +83 ± 11 | +41 ± 11 | **+41 ± 7** |
| The usual caution | +11 ± 7 | +31 ± 6 | +37 ± 6 | **+27 ± 4** |
| With the account | +1 ± 6 | +18 ± 6 | +21 ± 5 | **+13 ± 3** |

At the formula players our 300 invented ones (G) add next to nothing to the three others. There the corrections win the most.

**Bits, in sessions that the average plays** (24 a maker, players 1,316,693, after 30 and 300 hands, `final-bits.txt`). P counts only decisions while we are in the hand.

| Bits lost | F | P |
| --- | --- | --- |
| The right maker | 0.104 | 0.108 |
| Without the related kind: the average | 0.495 | 0.473 |
| Without the related kind: fitted, floor 0.03 | -0.044 ± 0.011 | -0.041 ± 0.014 |
| Without the related kind: fitted, floor 0.1 | -0.064 ± 0.012 | -0.051 ± 0.015 |
| All four kinds: the average | 0.367 | 0.339 |
| All four kinds: fitted, floor 0.03 | -0.011 ± 0.004 | -0.005 ± 0.005 |
| All four kinds: fitted, floor 0.1 | +0.005 ± 0.006 | +0.018 ± 0.008 |

## One reading at the blind kind, `gut`

All four kinds of model, 80 sessions, the players and cards of the other session. The candidate was fixed before. A hint only.

| bb/100 over the plain file | The average | Fitted models | The lead | The lead in chips won |
| --- | --- | --- | --- | --- |
| The usual caution | +93 ± 7 | +94 ± 8 | +0.9 ± 8.3 | -5 ± 11 |
| With the account | +62 ± 7 | +77 ± 7 | +14.2 ± 7.4 | +11 ± 9 |

By hands of the session, the usual caution: +34 ± 14, +16 ± 16 and -9 ± 10. So the lead doesn't come late here, as it did at the three kinds.

## A fault in the measure, found and mended (05:20 UTC)

Our amateur models say of some moves that they never happen. When one did, both of the model's numbers were the smallest that is written down, and `bits.py` took their ratio, 1, as the chance of the rest of the hand. So a model that was wrong was praised for it. Now such a model has no say in the rest of the
hand, and if nobody is left who has, the rest counts for nothing. A test covers it. **All tables here are worked out anew.** The known ones hardly moved (the average from 0.348 to 0.354, the right maker from 0.117 to 0.119), and no choice changed. The learned kind moved most, because there the amateurs are often wrong.

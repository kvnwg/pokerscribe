# Reading weak players better

**Not final. The known ones are there in bits and in chips, the candidates in bits at the exam's tuning players and in chips only at our own practice players, 25 December 2026, 04:45 UTC.** `PLAN.md` has what was fixed beforehand. $0.

## Bits of the known ones

How many bits a decision each loses against the truth, the player's own strategy. The three weak kinds together, 40 sessions a kind, the notes after 30, 100 and 300 hands taken together. Fewer is better. `known.txt` has every measure, kind and number of hands.

| Bits lost | Chips (`../room`) | A: the move | B: with the cards known | C: both | D: B against a bet | E: B after the flop | F: B by the pot |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The truth | +259 | 0 | 0 | 0 | 0 | 0 | 0 |
| The right maker, other people | +207 | 0.028 | 0.126 | 0.263 | 0.146 | 0.087 | 0.117 |
| Our four kinds, their average | +102 | 0.067 | 0.316 | 0.594 | 0.365 | 0.295 | 0.348 |
| The pot, weighed by fit | +71 | 0.060 | 0.290 | 0.547 | 0.332 | 0.315 | 0.367 |
| **The pot less the average** | -30 | -0.008 ± 0.002 | -0.026 ± 0.003 | -0.047 ± 0.006 | -0.033 ± 0.004 | +0.020 ± 0.005 | +0.019 ± 0.007 |

**Over all decisions the pot foretells better than the average, and still wins less.** Only after the flop, or weighed by the size of the pot, does it foretell worse. Most decisions are before the flop and small. The chips are won on the flop and later.

**The measure is F**, the bits with the cards known, each decision counted by the size of the pot. The rule written beforehand picks it. So does the second rule, written when eight known ones had been played: of 69 pairs that differ clearly in chips it puts 62 in the right order, the others 58 to 60 (`order.txt`).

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

| Bits lost, F, less than the average's (0.460) | Between the kinds: no weight | By fit, 15 / (15 + hands) |
| --- | --- | --- |
| The average as it is | 0 | -0.037 ± 0.004 |
| Softer weights within a kind | -0.022 ± 0.003 | **-0.058 ± 0.005** |
| Only a floor of 0.1 under every move | -0.073 ± 0.009 | -0.098 ± 0.010 |
| **Fitted models, pull 1, floor 0.1** | -0.143 ± 0.013 | **-0.150 ± 0.013** |

**Fitted models save about a third of the lost bits, softer weights about an eighth.** Once the models are fitted, the weights hardly matter. A part of the gain is only a floor: our models say "never" too often.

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
| The right maker, other people | 0.164 | 0.174 | 0.001 | 0.113 |
| **Without the related kind of model** | | | | |
| The average | 0.602 | 0.450 | 0.389 | 0.480 |
| Softer weights (15, 5) | +0.006 ± 0.003 | -0.018 ± 0.003 | -0.028 ± 0.009 | -0.014 ± 0.003 |
| **Fitted models** | -0.067 ± 0.010 | 0.000 ± 0.007 | -0.103 ± 0.015 | **-0.057 ± 0.007** |
| **With all four kinds** | | | | |
| The average | 0.509 | 0.398 | 0.146 | 0.351 |
| Softer weights (15, 5) | -0.016 ± 0.005 | -0.012 ± 0.003 | -0.019 ± 0.004 | **-0.015 ± 0.002** |
| Fitted models | -0.008 ± 0.007 | +0.014 ± 0.006 | +0.011 ± 0.008 | +0.006 ± 0.004 |

**The fitted models pass in bits, by 8.7 errors, without the related kind.** They close about a sixth of the gap to the right maker, less than at our own practice players. **With all four kinds they foretell no better than the average.** Softer weights save a little everywhere, but
are 2.2 errors worse at the formula kind, which the rule doesn't allow.

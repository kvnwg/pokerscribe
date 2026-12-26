# Do real people call our huge bets as often as our models think?

25 December 2026, $0, one free container. **No. Against bets of more than one and a half pots, real people stay in about 10 times in 100 less often than the average of our four kinds believes: -0.097 ± 0.006, 15.8 errors (read once, 15:22 UTC). The more the bet, the worse: against more than six pots people stay in 10 times in 100, and our models think 22.** Two kinds of model are nearly right: the doubles (D) and the single people (P). At big bets the invented players (G) are wrong most of all. The rule was written before any figure: `PLAN.md`.

**Making the forecast right doesn't win more chips.** A correction learned from half of the people is right about the other half: nothing is left of the gap over 1.5 pots. But V1b with it won 7.5 ± 2.8 bb/100 less at the exam's formula players, so it stops by its own rule (step 4). Nothing is adopted here, and nothing goes on the list for the version after next.

| Bet, in pots, after the flop | Cases | People stayed in | Our four kinds think | Difference | D alone | P alone |
| --- | --- | --- | --- | --- | --- | --- |
| up to 0.6 | 3,000 | 0.54 | 0.58 | -0.04 ± 0.01 | 0.50 | 0.52 |
| 0.6 to 1 | 3,000 | 0.41 | 0.48 | -0.07 ± 0.01 | 0.39 | 0.41 |
| 1 to 1.5 | 3,000 | 0.31 | 0.41 | -0.10 ± 0.01 | 0.30 | 0.30 |
| **1.5 to 3** | 3,000 | **0.26** | **0.34** | **-0.08 ± 0.01** | 0.24 | 0.25 |
| **3 to 6** | 1,845 | **0.19** | **0.28** | **-0.09 ± 0.01** | 0.16 | 0.20 |
| **more than 6** | 537 | **0.10** | **0.22** | **-0.12 ± 0.01** | 0.08 | 0.13 |

**What it means for the council.** It thinks that its huge bets are paid off more often than they are. A quarter to two fifths of its gain is booked in bets of more than 1.5 pots after the flop, so this belief matters. At the exam's amateurs, who fold to such bets even more, V1b's bets of more than three pots already **lose** 9.1 ± 1.8 bb/100.

## Step 1: what people do

1,921,183 recorded hands with six players, 6,669 tables, 42,898 people, five sites, no IPN folder. After the flop somebody faced a bet 1.6 million times (`count.txt` has every table, with errors):

| Bet, in pots | Cases | Fold | Call | Raise | Two still in | Three or more | Enters under 20% of hands | 20 to 30% | More |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | *stay in* | *stay in* | *stay in* | *stay in* | *stay in* |
| up to 0.6 | 795,749 | 0.47 | 0.40 | 0.13 | 0.59 | 0.37 | 0.47 | 0.51 | 0.58 |
| 0.6 to 1 | 722,601 | 0.58 | 0.32 | 0.10 | 0.45 | 0.29 | 0.35 | 0.40 | 0.47 |
| 1 to 1.5 | 48,641 | 0.70 | 0.26 | 0.04 | 0.36 | 0.15 | 0.25 | 0.28 | 0.34 |
| 1.5 to 3 | 22,273 | 0.75 | 0.23 | 0.03 | 0.29 | 0.13 | 0.22 | 0.24 | 0.29 |
| 3 to 6 | 3,605 | 0.82 | 0.17 | 0.01 | 0.21 | 0.10 | 0.15 | 0.17 | 0.22 |
| more than 6 | 932 | 0.90 | 0.10 | 0.01 | 0.10 | 0.13 | 0.12 | 0.08 | 0.12 |

- **Loose people call more, but only up to six pots.** Above that everybody folds nine times in ten. There the cells are small, with errors of 0.01 to 0.02.
- **On the river people fold to huge bets most of all:** they stay in 0.19 of the time against 1.5 to 3 pots, 0.12 against 3 to 6, and 0.06 against more. On the flop it is 0.27, 0.21 and 0.15.
- **One cell has too few cases** for a reading: more than six pots on the turn, 136 cases.

## Step 2: what our models foretell there

14,382 of these bets, faced by 6,144 people from whom P hasn't learned. Each kind has seen up to 60 earlier hands of the player at that table; half of the players had 19 or more.

| Bet, in pots | Seen | G, invented | T, learned types | D, doubles | R, amateurs | P, single people | Four kinds | With P too |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| up to 0.6 | 0.542 | 0.615 | 0.515 | 0.503 | 0.697 | 0.523 | 0.583 | 0.571 |
| 0.6 to 1 | 0.413 | 0.502 | 0.400 | 0.392 | 0.628 | 0.409 | 0.481 | 0.466 |
| 1 to 1.5 | 0.305 | 0.462 | 0.332 | 0.295 | 0.530 | 0.300 | 0.405 | 0.384 |
| 1.5 to 3 | 0.257 | 0.439 | 0.344 | 0.235 | 0.336 | 0.254 | 0.339 | 0.322 |
| 3 to 6 | 0.188 | 0.393 | 0.334 | 0.159 | 0.234 | 0.195 | 0.280 | 0.263 |
| more than 6 | 0.103 | 0.313 | 0.289 | 0.075 | 0.209 | 0.131 | 0.221 | 0.203 |

- **The rule:** seen less foretold over the three classes of more than 1.5 pots, -0.0973 ± 0.0061. It asked for 0.05 and 2.5 errors. **Clear.** The stricter reading takes off what the control has too (-0.016) and leaves -0.081. **Clear as well.**
- **It isn't only about huge bets.** The four kinds expect too many calls at every size, 4 in 100 too many even at small bets. But it grows with the bet: in odds, people stay in 0.85 times as often as foretold against small bets, 0.67 times against 1.5 to 3 pots, 0.60 times against 3 to 6, and 0.40 times against more.
- **G hardly looks at the size.** Its players go from 0.62 to 0.31, people from 0.54 to 0.10. They are invented, and nobody ever checked them against bets of this size. **T stops looking at one and a half pots:** 0.34, 0.33, 0.29. **R is far too fond of small bets.**
- **On the river it is worst:** 14 in 100 too many calls foretold against 1.5 to 3 pots, 18 in 100 against 3 to 6. On the flop it is 5 and 4.
- **Notes help, but not enough.** Without them the gap is -0.122 instead of -0.097.
- **D and P have an advantage here.** Both have learned from people of these same five sites. P has never seen the people asked about, but D may have.

## Step 3: how much of the gain hangs on it

Lab file, 80 sessions of 300 hands at each kind of table, without the kinds of model related to the players. bb/100 over the plain file, priced. In brackets the share of the whole gain (`gain.txt`):

| | Formula | Amateur | Learned | `gut` | Folk, open people |
| --- | --- | --- | --- | --- | --- |
| **Today's council: whole gain** | +20.5 ± 2.4 | +6.4 ± 2.2 | +8.1 ± 1.5 | +32.9 ± 3.8 | +21.1 ± 2.8 |
| from our bets of more than 1.5 pots | +8.0 ± 1.7 (39%) | -0.9 ± 1.7 | +4.2 ± 1.0 (53%) | +9.3 ± 1.7 (28%) | +8.0 ± 1.4 (38%) |
| the same, only after the flop | +5.1 ± 1.6 (25%) | -1.9 ± 1.6 | +3.1 ± 1.0 (39%) | +8.1 ± 1.5 (25%) | +6.5 ± 1.3 (30%) |
| from more than 3 pots | +3.3 ± 1.3 (16%) | -1.8 ± 1.1 | +3.1 ± 0.9 (39%) | +2.8 ± 1.1 (9%) | +4.6 ± 1.1 (22%) |
| **V1b: whole gain** | +29.4 ± 4.2 | +1.1 ± 2.9 | +6.7 ± 1.6 | +54.2 ± 6.0 | +32.9 ± 4.0 |
| from our bets of more than 1.5 pots | +12.9 ± 3.2 (44%) | **-7.7 ± 2.2** | +4.0 ± 1.2 (60%) | +22.0 ± 3.1 (41%) | +13.7 ± 3.1 (42%) |
| the same, only after the flop | +9.4 ± 3.0 (32%) | **-7.4 ± 1.9** | +2.6 ± 1.1 (39%) | +16.9 ± 2.5 (31%) | +11.6 ± 2.9 (35%) |
| from more than 3 pots | +8.2 ± 2.5 (28%) | **-9.1 ± 1.8** | +3.2 ± 1.1 (47%) | +18.7 ± 2.7 (34%) | +11.8 ± 2.9 (36%) |

- **Before the flop an ordinary raise to three big blinds is already "two pots".** So the rows after the flop are the ones to set beside step 2.
- **V1b hangs on huge bets more than today's council does.** From more than three pots it takes 28 to 47% of its gain, today's council 9 to 39%.
- **At the amateurs V1b's huge bets lose.** Most of it is one move: it bets a good hand huge where the file checks, -5.0 ± 1.1 (`moves.txt`). These players call only with better hands. Without that V1b would be near +10 there and not at +1. That sum is only where the chips are booked.
- **At the folk, who are the most like real people, huge bets do win.** The folk stay in against big bets nearly as real people do: 0.34 (1 to 1.5 pots), 0.30 (1.5 to 3) and 0.13 (more than six), from the `say` study's rows, with about 100 cases each. So the wrong belief doesn't make such bets lose everywhere. My reading was that it makes them come too often. Step 4 tested it, and at the folk it isn't borne out.
- **A share says where chips are booked, not what is lost if those bets go.**

## Step 4: a correction that makes the forecast right

**The correction (`shy=`, off by default, only for trials).** After the flop, against a bet, a model stays in less often than it says, the more so the worse its hand is on this board. How much is a number for each of the six sizes of bet. It is the same for every player.

**Learned on half of the people** (7,318 cases of 3,089 people, `learned.txt`). Six numbers of its own for each kind lost fewer bits there than the same six for all (-0.0325 against -0.0283 a decision), so that form went on. D needs next to nothing. G and T need a lot at huge bets, R at small ones too.

**Checked once on the other half** (7,064 cases of 3,055 people, `check.txt`, 15:53 UTC). **It holds.**

| Bet, in pots | People stayed in | Four kinds, as they are | With the correction | What is left |
| --- | --- | --- | --- | --- |
| up to 0.6 | 0.547 | 0.587 | 0.545 | +0.002 ± 0.013 |
| 0.6 to 1 | 0.437 | 0.477 | 0.396 | +0.041 ± 0.015 |
| 1 to 1.5 | 0.297 | 0.403 | 0.314 | -0.016 ± 0.014 |
| 1.5 to 3 | 0.267 | 0.343 | 0.258 | +0.009 ± 0.013 |
| 3 to 6 | 0.177 | 0.284 | 0.199 | -0.022 ± 0.013 |
| more than 6 | 0.105 | 0.220 | 0.092 | +0.013 ± 0.019 |

- **The rule's figure over 1.5 pots goes from -0.0997 ± 0.0088 to 0.0000 ± 0.0086.** The bar was 0.03.
- **0.0326 ± 0.0035 fewer bits a decision,** 9.3 errors. The bar was 2.5.
- **One number for three streets is too simple.** Over 1.5 pots it is now 3.5 in 100 too shy on the flop, 2.5 in 100 too bold on the turn, and still 7 in 100 too bold on the river (before: 5.5, 11.6 and 15.9, all too bold).

### The one run in chips: stopped

V1b with the correction less V1b, on the same cards, 120 sessions of 300 hands a table, priced, lab file (`chips.txt`, read once, 16:28 UTC):

| Table | With the correction less without | In our bets of more than 3 pots, all streets | Such bets, without and with |
| --- | --- | --- | --- |
| Formula | **-7.53 ± 2.78** | -5.78 ± 2.44 | 751, 552 |
| Amateur | +5.20 ± 2.40 | +5.21 ± 1.34 | 1,031, 634 |
| Folk, open people | -2.61 ± 3.28 | -4.56 ± 2.02 | 1,380, 904 |
| **Together** | **-1.65 ± 1.64** | | |

**The rule says stop:** behind by 2.7 errors at formula, 2.5 were the limit. It isn't played again in another shape here.

**Both sides had V1b's first weighing of bluffs** (by the average of the kinds). Main has weighed them by the kind that sees the least since commit `5903579d0`. So this is a fair comparison of `shy=`, but its V1b isn't quite the one that would be bought. Step 3's V1b had the first weighing too.

Thinking time: 3% more at formula, 10% more at amateur, 19% more at the folk (23 to 28 ms a move).

**Beside it, played after the stop and without power to lift it** (`beside.txt`, read once, 16:59 UTC; why so late: `PLAN.md`, last part). The learned table, and all tables with all four kinds of model sitting, as in the exam:

| | Formula | Amateur | Learned | Folk, open people | Plain mean |
| --- | --- | --- | --- | --- | --- |
| Without the related kinds | -7.53 ± 2.78 | +5.20 ± 2.40 | -1.51 ± 1.46 | -2.61 ± 3.28 | -1.61 ± 1.28 |
| All four kinds, as in the exam | -5.77 ± 2.50 | +3.43 ± 2.56 | **-4.27 ± 1.69** | -2.61 ± 3.28 | -2.30 ± 1.28 |

It says the same. In the exam's seating the correction helps only at the amateurs, and there not surely. The folk's figure is the same in both rows, because its table always had all four kinds. No safe price was measured, because no version is left to give one to.

**A look afterwards, deciding nothing** (`chips.txt`, bets of more than three pots after the flop):

- **It does what it was made for.** After the flop there are about half as many bets of more than three pots, or fewer: 462 become 234 at formula, 637 become 262 at amateur, 954 become 437 at the folk.
- **But it doesn't pick out the bad ones.** On the flop the bets that are left win as much apiece as all of them did before: +8.7 bb after +9.2 at formula, -3.0 after -2.8 at amateur, +2.3 after +1.7 at the folk. On the turn and the river there are too few to say. So it takes away chips where huge bets win and gives them back where they lose.
- **At the folk huge bets won without the correction too,** +8.9 bb/100 after the flop, and half as many won 4.4 ± 2.0 less. About 2 of it came back elsewhere, most of it in smaller bets. So my guess in step 3, that the wrong belief makes such bets come too often, isn't borne out there.
- **It is the second time.** The say (`../say/README.md`) also knew better how often huge bets are called, made fewer of them, and won less, there at our own invented players.
- **What may be behind it, untested:** V1b bluffs only where all kinds agree. If people fold more, a good hand has less reason to bet huge and a bad hand has more. The correction may take away the first without giving the second.
- **The next look is in `../huge_bets/`:** what the council believed that its huge bets would win, and what they won. At the folk people stay in against them as often as believed.

## Can the way itself be trusted?

It failed its own control at first, and two faults were mended before step 2 was read (`PLAN.md`, `control.txt`).

- **Hands that our own practice players played went down the same path.** What they did less what their true strategies say there: +0.002, +0.003, +0.002 and +0.001 at the four makers, with errors of 0.004 to 0.007. So the counting, the drawing and the asking are right.
- **R is right about its own players,** to 0.4 in 100. **G expects its own to stay in 3 in 100 too often,** even with notes. That is the council's way of asking twelve of a few hundred models, and it is a third of the gap at most.

**What this can't say.**

- The correction is one number for three streets, and on the flop it goes too far. Whether a finer one would win more isn't known. The guard at formula speaks against trying it soon.
- These are people of July 2009, on five sites, who mostly faced other people's bets. They had no reason to think that a program bets.
- Nobody looked at who bet, with which cards, or whether it was their last chips. Against another kind of huge bet people may call more or less.
- The people who were asked about are strangers to P, not surely to T and D.

## To see it again

`run.sh` plays step 3, `chips.sh` step 4's run in chips. Steps 1 and 2, with the archive in ZIP and everything else outside the repo:

```
python3 -I pull.py ZIP LINES && LC_ALL=C sort -t'|' -k1,3 -u LINES/part-*.txt > LINES/hands.txt
big count LINES/hands.txt OUT && python3 read.py count OUT
python3 read.py draw OUT OUT/cases.txt && big ask LINES/hands.txt OUT/cases.txt OUT/asked.csv && python3 read.py ask OUT OUT/asked.csv -0.016
python3 read.py halves OUT LEARN CHECK && big learn LINES/hands.txt LEARN OUT/curves.csv && python3 read.py learned OUT OUT/curves.csv
big ask LINES/hands.txt CHECK OUT/check.csv --shy WORDS && python3 read.py check OUT OUT/asked.csv OUT/check.csv
SHY=WORDS bash chips.sh LAB PROGRAMS CHIPS && python3 read.py chips CHIPS && python3 read.py streets CHIPS
WHICH=beside SHY=WORDS bash chips.sh LAB PROGRAMS CHIPS && python3 read.py beside CHIPS
```

`big` is `engine/crates/council/examples/big.rs`, and its head says how the control is played. No line, no case and no hash of a person is in the repo. `rows.tgz` has step 3's rows, `rows-chips.tgz` step 4's.

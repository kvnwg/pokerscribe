# Alone, which moves? What each kind of move brings, and what a cheat makes of it, when the purse is never empty ($0, lab file)

**Status, 30 December 2026, 01:05 UTC: the edge is counted anew. The first one (23:59 UTC) was wrong about the calls. Being played now: cheats who know the new form.** After the fact: the rows had been seen when the question came. Nothing here adopts anything.

**The question** (the manager, 29 December, 23:40 UTC): with `pays=0.19&credit=60&copies=2&counts=now` one of ours alone has money nearly all evening. So it gets a move's whole gain, and a perfect cheat gets that move's whole strike. Which moves should go?

**Like you're five.** Our robot does six kinds of tricks. Now that its purse is always full, we ask of each trick only: how much does it win from weak players, and how much would a clever cheat win from it? Bluffing wins little and costs much, so it goes. Betting another size than our book does is the cheat's favourite: if the robot does that only when all four of its advisers say yes, the cheat gets much less. Calling when our book folds looked like a bad trick too, but it isn't: whoever folds is out of the hand, and can do no trick any more.

## The edge

729 forms (each of six kinds of move by the average of the models, only where all four agree, or never) and the 576 of `README.md` (without accounts its three frames are one). bb/100, one standard error.
Win: the seven weak tables, every hand open, on the 280 sessions of the council that goes by the average. Take: the worst of five strikes at five open councils, by five, so for one of ours; `trap-all` is the fifth. **A hand that a form folds is over on both sides.** Rows: `results/alone.txt`; `python3 paper.py alone ROWS LOGS`.

In every row folds, checks and extra value bets go by the average. **Bold: on the edge**, so nothing else wins more and gives less.

| Calls where the file folds | Extra bluffs | Another size | Wins | At the exam's three | The worst cheat takes | Wins less than `agreed` | The cheat takes less | Keeps of the win / of the cheat's part |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **average** | **average** | **average** | +44.1 ± 2.0 | +30.3 ± 2.3 | +29.5 ± 4.5 | +1.5 ± 0.6 | +10.7 ± 1.4 | 104% / 157% |
| **average** | **all agree** | **average** (**`agreed` as it is**) | +42.6 ± 2.1 | +24.1 ± 2.2 | +18.8 ± 3.8 | | | 100% / 100% |
| **average** | **never** | **average** | +41.2 ± 2.1 | +21.5 ± 2.3 | +15.8 ± 3.8 | -1.3 ± 0.2 | -3.0 ± 0.6 | 97% / 84% |
| **average** | **all agree** | **all agree** | +35.1 ± 1.7 | +18.8 ± 1.7 | +10.7 ± 2.2 | -7.5 ± 1.0 | -11.8 ± 1.8 | 82% / 57% |
| **average** | **never** | **all agree** | **+33.7 ± 1.7** | +15.9 ± 1.7 | **+7.2 ± 2.5** | -8.9 ± 0.9 | -14.8 ± 2.0 | **79% / 39%** |
| **all agree** | **never** | **all agree** | +27.1 ± 1.4 | +13.5 ± 1.6 | +5.1 ± 2.5 | -15.5 ± 1.3 | -17.2 ± 2.5 | 64% / 27% |
| **never** | **never** | **all agree** | +24.6 ± 1.4 | +11.9 ± 1.5 | +3.0 ± 1.5 | -18.0 ± 1.4 | -18.5 ± 2.8 | 58% / 16% |
| all agree | all agree | average | +35.3 ± 1.8 | +21.5 ± 2.1 | +16.4 ± 3.7 | -7.2 ± 0.9 | -2.3 ± 1.0 | 83% / 88% |
| all agree | never | average | +33.7 ± 1.9 | +18.7 ± 2.1 | +13.5 ± 3.6 | -8.9 ± 1.0 | -5.3 ± 1.0 | 79% / 72% |
| never | all agree | average (`calls=off`) | +33.3 ± 1.7 | +20.3 ± 2.0 | +15.2 ± 3.7 | -9.2 ± 1.0 | -3.6 ± 1.3 | 78% / 81% |
| never | never | average (both off) | +31.2 ± 1.8 | +17.1 ± 1.9 | +12.2 ± 3.6 | -11.4 ± 1.1 | -6.6 ± 1.4 | 73% / 65% |
| all agree | all agree | all agree | +28.9 | | +8.1 ± 2.3 | -13.6 ± 1.3 | | 68% / 43% |
| Today's careful way: everything only where all agree | | | +14.0 ± 0.9 | +9.4 ± 1.0 | +3.6 ± 1.7 | -28.6 ± 1.8 | -17.0 ± 3.6 | 33% / 19% |

- **Keep the calls.** They open the door to the later streets. A form that gives them up, wholly or where not all agree, loses 7 to 9 bb/100, and another form always does better for the same cheat.
- **Bluffs off is nearly free:** 97% of the win, 84% of the cheat's part.
- **Another size only where all agree is the best trade there is:** with no bluffs 79% of the win for 39% of the cheat's part. Words: `agree=off&bluffs=off&sizes=agree`. **None of the three forms that are being played on the real file is this one** (all three take calls away).
- **A rule that halves the cheat's part and costs less than a fifth of the win** (the manager's bar): none quite; this one costs 21% and takes 61% away.
- **The new accounts hardly matter.** With `pays=0.19&credit=60&copies=2&counts=now` counted out hand by hand, every form keeps 92% or more of its win: `agreed` +39.7, this one +31.7, today's careful way +12.9.

## What was wrong the first time

The first paper took each decision by itself. Where a form folds and the logged council called, the hand is over, but the paper went on counting the moves of the later streets.

| bb/100 less than `agreed` | The first paper | Counted anew | The real file, really played (`../alone/safer/README.md`) |
| --- | ---: | ---: | ---: |
| No extra calls | -1.2 ± 0.6 | -9.2 ± 1.0 | -11.5 ± 1.5 |
| No extra bluffs | -1.5 ± 0.2 | -1.3 ± 0.2 | -1.2 ± 1.2 |
| Neither | -3.3 ± 0.7 | -11.4 ± 1.1 | -12.7 ± 1.5 |

**So the lab file wasn't wrong about the calls, my sum was.** An extra call earns little on the spot and opens the door to the bets and folds of the next streets, which earn much more. For the same reason "a call where the file folds wins +3.3" in `README.md` is only what the call wins by itself.

**The new sum beside really played hands** (lab file, formula and amateur, the same 80 sessions, `pays=0.19&credit=60&copies=2&counts=now`; `results/alone-played.txt`):

| bb/100 less than `agreed` | Played, priced | On paper |
| --- | ---: | ---: |
| Both off | -6.0 ± 3.1 | -8.9 ± 1.3 |
| Both off, sizes if all agree | -6.6 ± 4.0 | -13.5 ± 2.1 |
| Calls and sizes if all agree, no bluffs | -5.8 ± 3.7 | -11.2 ± 1.8 |
| Today's careful way | -12.2 ± 4.7 | -17.0 ± 2.7 |

It agrees within the errors, and leans to the dark side where moves are left out: after another move the hand goes on, only otherwise, and the paper can't follow it there.

## The words

`calls=agree` and `sizes=on|off|agree` are new and off in every named council; they are built like `bluffs=agree`. `sizes` stands in `NOT_IN_AN_EXAM`, and an exam's page can't ask for `calls=agree` either.

| Form | Words behind `pays=0.19&credit=60&copies=2&counts=now&agree=off` |
| --- | --- |
| Both off | `bluffs=off&calls=off` (no new word) |
| Calls and other sizes only where all agree, no bluffs | `bluffs=off&calls=agree&sizes=agree` |
| No calls, no bluffs, other sizes only where all agree | `bluffs=off&calls=off&sizes=agree` |
| **All calls, no bluffs, other sizes only where all agree** | `bluffs=off&sizes=agree` |

With `bold=...:agreed` the braver way always has `bluffs=agree`, whatever `bluffs` says; `calls` and `sizes` go for both ways.

## What this can't say yet

1. **The cheat here played its best against `agreed`.** Against another form it would play otherwise, so the takes of the other forms may be too low. First looks at half the deals point that way (both forms without calls, `trap-all`). `bluffs=off&sizes=agree` is being struck by cheats who know it.
2. **After another move that isn't a fold the paper stays on the logged council's path.** Only playing tells the rest.
3. **A fifth of five.** The strikes were at five open councils. That one alone gives a fifth agrees with the first rented job (+1.031 blinds from five, about +20 bb/100 from one alone), but it wasn't played here.
4. The lab file, not `five`. Four of the seven tables are our own kinds of model (`G` alone brings a third of the mean); the exam's three stand by themselves for that reason.

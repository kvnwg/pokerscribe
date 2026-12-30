# Alone, which moves? What each kind of move brings, and what a cheat makes of it, when the purse is never empty ($0, lab file)

**Status, 30 December 2026, 01:00 UTC: THE WIN SIDE OF THE EDGE BELOW IS WRONG FOR CALLS. Don't choose by it.** It is being counted anew. After the fact, and nothing here adopts anything.

**What was wrong.** The paper takes each decision by itself. If a form folds where the logged council called, the hand is over, and the moves on later streets never come. The paper went on counting them. With those later moves taken out (the 280 sessions in which the council that goes by the average was logged):

| bb/100 less than `agreed`, seven tables | The paper below | Later moves of folded hands gone | The real file, really played (`../alone/safer/README.md`) |
| --- | ---: | ---: | ---: |
| No extra calls | -1.2 ± 0.6 | **-9.2 ± 1.0** | -11.5 ± 1.5 |
| No extra bluffs | -1.5 ± 0.2 | -1.3 ± 0.2 | -1.2 ± 1.2 |
| Neither | -3.3 ± 0.7 | **-11.4 ± 1.1** | -12.7 ± 1.5 |

**So the lab file wasn't wrong about the calls, my sum was.** An extra call earns little on the spot (3 bb/100) and opens the door to the bets and folds of the next streets, which earn three times as much. The same holds for `README.md` beside this: "a call where the file folds wins +3.3" is what the call wins by itself. The cheat's side has the same flaw the other way round: with fewer calls a cheat takes less than it says there.

**The question** (the manager, 29 December, 23:40 UTC): with `pays=0.19&credit=60&copies=2&counts=now` one of ours alone has money nearly all evening. So it gets a move's whole gain, and a perfect cheat gets that move's whole strike. Which moves should go?

**Like you're five.** Our robot does six kinds of tricks. Now that its purse is always full, we ask of each trick only: how much does it win from weak players, and how much would a clever cheat win from it? Two kinds (calling when our book folds, and bluffing) win little and cost much. A third one is bigger: betting another size than our book does. If the robot does that only when all four of its advisers say yes, the cheat gets very little.

## The edge

729 forms (each of six kinds of move by the average of the models, only where all four agree, or never) and the 576 of `README.md` (without accounts its three frames are one). A form stands here if no other one wins more and gives less; those that give less than today's careful way are left out. bb/100, one standard error.
Win: the seven weak tables, 560 sessions, every hand open. Take: the worst of four strikes at five open councils, by five, so for one of ours. Rows: `results/alone.txt`; `python3 paper.py alone ROWS LOGS`.

| Calls where the file folds | Extra bluffs | Another size | Wins | At the exam's three | The worst cheat takes | Wins less than `agreed` | The cheat takes less | Keeps of the win / of the cheat's part |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| average | average | average | +49.5 ± 1.8 | +35.1 ± 1.7 | +23.8 ± 3.7 | +0.1 ± 0.3 | +6.4 ± 1.1 | 100% / 137% |
| **average** | **all agree** | **average** (**`agreed` as it is**) | +49.4 ± 1.8 | +30.4 ± 1.7 | +17.4 ± 3.1 | | | 100% / 100% |
| all agree | all agree | average | +49.0 ± 1.8 | +29.7 ± 1.8 | +15.2 ± 2.9 | -0.4 ± 0.3 | -2.2 ± 0.7 | 99% / 87% |
| average | never | average (**`bluffs=off`**) | +47.6 ± 1.8 | +27.3 ± 1.7 | +14.3 ± 3.1 | -1.8 ± 0.2 | -3.1 ± 0.6 | 96% / 82% |
| never | all agree | average (**`calls=off`**) | +47.1 ± 1.7 | +28.9 ± 1.8 | +13.1 ± 2.8 | -2.3 ± 0.5 | -4.3 ± 1.0 | 95% / 75% |
| all agree | never | average | +47.0 ± 1.8 | +26.3 ± 1.7 | +11.9 ± 2.9 | -2.4 ± 0.3 | -5.4 ± 1.1 | 95% / 69% |
| never | never | average (**both off**) | +44.8 ± 1.7 | +25.2 ± 1.7 | +9.8 ± 2.8 | -4.6 ± 0.5 | -7.6 ± 1.3 | 91% / 56% |
| all agree | all agree | all agree | +40.0 ± 1.5 | +23.8 ± 1.5 | +8.1 ± 2.4 | -9.4 ± 0.8 | -9.3 ± 1.8 | 81% / 47% |
| never | all agree | all agree | +38.1 ± 1.4 | +23.0 ± 1.5 | +6.4 ± 2.0 | -11.3 ± 0.9 | -11.4 ± 1.7 | 77% / 37% |
| **all agree** | **never** | **all agree** | **+38.0 ± 1.5** | +20.4 ± 1.4 | **+4.9 ± 2.4** | -11.4 ± 0.8 | -12.5 ± 1.9 | **77% / 28%** |
| **never** | **never** | **all agree** | **+35.8 ± 1.4** | +19.3 ± 1.4 | **+3.1 ± 1.5** | -13.6 ± 0.9 | -14.6 ± 1.8 | **72% / 18%** |
| Today's careful way, for comparison: everything only where all agree | | | +21.2 ± 1.0 | +13.7 ± 0.9 | +3.8 ± 1.7 | -28.2 ± 1.4 | -14.6 ± 2.9 | 43% / 22% |

In every row folds, checks and extra value bets go by the average.

- **Both off** keeps 91% of the win and leaves the cheat 56%: not quite half.
- **The next step is worth more: another size only where all four agree.** With calls and bluffs off it keeps 72% of the win and leaves the cheat 18%. That is as little as today's careful way gives, for 14.6 bb/100 more at the weak tables.
- **Half the cheat's part for less than a fifth of the win** is just reached: calls, bluffs and other sizes only where all agree (81% / 47%).
- **The hedge, the pot and the street don't help here.** Of the 576 only the two that are in the 729 too (`agreed`, and calls and bluffs where all agree) are on the edge above today's careful way.
- **The new accounts hardly matter.** With `pays=0.19&credit=60&copies=2&counts=now` counted out hand by hand, every form keeps 93% or more of its win: `agreed` +46.1, both off +41.9, the last two rows +35.9 and +33.8, today's careful way +19.8.

## The words

`calls=agree` and `sizes=on|off|agree` are new and off in every named council; they are built like `bluffs=agree`. `sizes` stands in `NOT_IN_AN_EXAM`, and an exam's page can't ask for `calls=agree` either.

| Form | Words behind `pays=0.19&credit=60&copies=2&counts=now&agree=off` |
| --- | --- |
| Both off | `bluffs=off&calls=off` (no new word) |
| Calls and other sizes only where all agree, no bluffs | `bluffs=off&calls=agree&sizes=agree` |
| **No calls, no bluffs, other sizes only where all agree** | `bluffs=off&calls=off&sizes=agree` |

With `bold=...:agreed` the braver way always has `bluffs=agree`, whatever `bluffs` says; `calls` and `sizes` go for both ways.

## What this can't say yet

1. **The cheat here played its best against `agreed`.** Against a form with fewer moves it would play otherwise, so the takes of the other forms are a little too low. The best forms are being played against directly.
2. **`trap-all` isn't among the four.** On the real file it takes the most. Being played now.
3. **A fifth of five.** The strikes were at five open councils. That one alone gives a fifth agrees with the first rented job (+1.031 blinds from five, about +20 bb/100 from one alone), but it wasn't played here.
4. The lab file, not `five`. Four of the seven tables are our own kinds of model (`G` alone brings a third of the mean); the exam's three stand by themselves for that reason.

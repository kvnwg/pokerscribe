# Alone, which moves? What each kind of move brings, and what a cheat makes of it, when the purse is never empty ($0, lab file)

**Status, 30 December 2026, 01:59 UTC: answered on the lab file, and the paper is ready for the real one ("The real file").** After the fact: the rows had been seen when the question came. Nothing here adopts anything.

**The answer:** leave out the extra bluffs, keep the extra calls, and bet another size than the file only where all four models agree (`agree=off&bluffs=off&sizes=agree`, `trim`). On the lab file it keeps 79% of what `agreed` wins from weak players. A cheat who knows the form and strikes it takes 6.2 ± 3.8 or 7.1 ± 2.8 bb/100 from one of ours, in place of 18.8 ± 3.8 or 17.4 ± 3.1.

**Taken back:** the first edge (23:59 UTC on the 29th) was wrong about the calls; "the lab file wasn't wrong", said after that, wasn't shown then (it is since 03:20 UTC); and for forms without calls the paper's takes are too low. All three stand below.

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

- **Keep the calls.** They open the door to the later streets. A form that gives them up, wholly or where not all agree, loses 7 to 9 bb/100, and another form always does better for the same cheat. **But most of that is won from `G`, our own kind of model.** At the exam's three tables no calls cost 3.7 ± 0.7, and there `bluffs=off&sizes=agree` wins as much as both off (-6.5 ± 1.1 and -6.6 ± 0.9 less than `agreed`, new accounts); what speaks for it there is only that the cheat takes less.
- **Bluffs off is nearly free:** 97% of the win, 84% of the cheat's part.
- **Another size only where all agree is the best trade there is:** with no bluffs 79% of the win for 39% of the cheat's part. Words: `agree=off&bluffs=off&sizes=agree`. It is the manager's candidate B on the real file now, `trim` (`../alone/safer/README.md`).
- **A rule that halves the cheat's part and costs less than a fifth of the win** (the manager's bar): none quite; this one costs 21% and takes 61% away.
- **The new accounts hardly matter.** With `pays=0.19&credit=60&copies=2&counts=now` counted out hand by hand, every form keeps 92% or more of its win: `agreed` +39.7, this one +31.7, today's careful way +12.9.

## What was wrong the first time

The first paper took each decision by itself. Where a form folds and the logged council called, the hand is over, but the paper went on counting the moves of the later streets.

| bb/100 less than `agreed` | The first paper | Counted anew | The real file, really played (`../alone/safer/README.md`) |
| --- | ---: | ---: | ---: |
| No extra calls | -1.2 ± 0.6 | -9.2 ± 1.0 | -11.5 ± 1.5 |
| No extra bluffs | -1.5 ± 0.2 | -1.3 ± 0.2 | -1.2 ± 1.2 |
| Neither | -3.3 ± 0.7 | -11.4 ± 1.1 | -12.7 ± 1.5 |

The first sum was wrong, whatever the real file says: it paid a form for moves in hands that this form had already folded. An extra call earns little on the spot and opens the door to the bets and folds of the next streets, which earn much more. For the same reason "a call where the file folds wins +3.3" in `README.md` is only what the call wins by itself.

**Taken back at 01:44 UTC: "the lab file wasn't wrong".** The last two columns aren't the same tables. Mine are seven (our four kinds of model, and `formula`, `amateur`, `learned`), the real run's are five (`formula`, `amateur`, `learned`, `gut`, `folk`). On the three that both have, "neither" costs on the lab file -6.6 ± 0.9 on the new paper, -3.8 ± 0.7 on the old one and **-5.3 ± 2.1 really played**. So the likeness of -11.4 and -12.7 proves nothing, and the played hands can't even tell the old paper from the new one. The lab file is being played on the real run's own cards, kinds and forms.

**How that will be read, written at 02:00 UTC before any of its sums was looked at:** once, when the run stops (about 03:20 UTC), whole rounds of all five kinds only. The figure is "neither calls nor bluffs" less `agreed`, both with `lent=1&pull=1:1:0.03`, priced, in the mean of the five kinds; the real file has -12.7 ± 1.5. The lab file is a fair stand-in about the calls if the two are within two errors of each other, and isn't if they are further apart. If the error of the difference is above 3, it stays open.

**Read once at 03:20 UTC, 48 sessions a kind: the lab file is a fair stand-in about the calls.** Its figure is -11.5 ± 2.2, the real file's -12.7 ± 1.5, so they are 1.2 ± 2.7 apart. bb/100, priced (`results/lab-on-real-cards.txt`):

| The mean of the five kinds, less `agreed` | The lab file | The real file |
| --- | ---: | ---: |
| Neither calls nor bluffs | -11.5 ± 2.2 | -12.7 ± 1.5 |
| No extra bluffs | -1.6 ± 2.0 | -1.2 ± 1.2 |
| `trim` (no extra bluffs, sizes if all agree) | -5.4 ± 2.5 | |

- **So what I took back at 01:45 UTC holds after all, but only now with a reason:** the first sum was wrong, the lab file wasn't.
- By kind, neither calls nor bluffs: `formula` -18.8 ± 4.8, `amateur` -6.4 ± 4.3, `learned` -15.9 ± 3.4, `gut` -4.2 ± 7.6, `folk` -12.0 ± 3.3.
- `trim` keeps 90% of what `agreed` wins over the plain file at these five kinds (+48.1 ± 3.0 of +53.4 ± 3.0). The paper said 79% at its seven tables, where `G` weighs heavily. It costs most at `learned` (-22.7 ± 4.2).

**The new sum beside really played hands** (lab file, `formula`, `amateur`, `learned`, the same 120 sessions, `pays=0.19&credit=60&copies=2&counts=now`; `results/alone-played.txt`):

| bb/100 less than `agreed` | Played, priced | On paper | Played less paper, hand by hand |
| --- | ---: | ---: | ---: |
| Both off | -5.3 ± 2.1 | -6.6 ± 0.9 | +1.3 ± 2.0 |
| Both off, sizes if all agree | -6.4 ± 2.8 | -10.4 ± 1.5 | +4.0 ± 2.6 |
| Calls and sizes if all agree, no bluffs | -5.3 ± 2.6 | -8.8 ± 1.2 | +3.4 ± 2.5 |
| Today's careful way | -8.6 ± 3.3 | -12.6 ± 1.9 | +3.9 ± 2.9 |

It agrees within the errors, and leans to the dark side where moves are left out: after another move the hand goes on, only otherwise, and the paper can't follow it there.

**The engine makes the moves that the paper gives a form:** in the logs of the strikes on three forms (both off; both off with sizes if all agree; bluffs off with sizes if all agree) 22,973 of 22,974 decisions are the same, 4,708 of the 4,709 with a move of the council among them.

## The real file

**What the paper needs, and `which.sh` packs:** logs of the council that goes by the average (`agree=off`, a price of next to nothing, a purse of 900), so that every candidate move is in them.

| Side | Logs | Machines |
| --- | --- | --- |
| Win | `room` at a weak table, with `--worth 240` (every hand open; `gut` and `folk` have moods and can't be opened, so there the price stands in) | one a kind: `formula`, `amateur`, `learned`, then `gut`, `folk` |
| Take | `robbed` with `trap-all` and `trap6` against five open councils of the `agreed` way, and `strike` with plain files on the same deals | `early`, `late`, then `gives-early`, `gives-late` |

One command a machine, the same one goes on after a stop:

```
bash docs/research/runs/council/worth_price/which.sh formula FILE CARDS BIN $(($(date +%s) + 5000))
```

- FILE is the file in its small form, CARDS its card groups, BIN the folder with `examples/` (built from this commit or later: `room --log` and `robbed` used to stop at `pull=` with `log=on`, now they don't). `MORE` (usually `&pull=1:1:0.03`) and `GATE` (usually `&rise=0.02`) are the words of the council that is asked about. `SMALL=1` is a try of a few minutes; on the lab file `formula`, `gut` and `early` ran that way from end to end.
- What has to be kept is `~/which/pack`. By the small tries a round of 8 sessions packs to about 0.3 MB and a strike to about 0.1 MB, so a machine stays under 20 MB. How long the real file takes I can't measure here; the script starts nothing new after the hour it is given, and every finished piece counts.
- **It makes its own notes** (same seed as `../alone/safer/strikes.sh`). Those of `strikes.sh` can't be used again: they don't say how surprised each kind of model was, and a log asks for that.
- Order if there are only five machines: `formula`, `amateur`, `learned`, `early`, `late`.
- Read with `python3 docs/research/runs/council/worth_price/paper.py real FOLDER...` (the `pack` folders of all machines). It prints the named forms, then the edge of all 1,305, each with its error, its difference from `agreed`, and every table and strike by itself.

**How to read its takes.** The cheat plays its best against `agreed`. Struck directly, a form with fewer moves gave more than the paper said (lab file, one of ours, bb/100):

| The cheat | The form it knows and strikes | Ways of acting weak, of 16 | Takes | The paper said, same deals | Less than `agreed`, same deals |
| --- | --- | ---: | ---: | ---: | ---: |
| `trap-all` | `agreed` | 16 | +18.8 ± 3.8 |  |  |
| `trap-all` | Both off | 5 | +13.2 ± 6.4 | +7.4 ± 7.4 | -0.0 ± 2.4 |
| `trap-all` | Both off, sizes if all agree | 8 | +13.0 ± 5.1 | +3.5 ± 5.6 | -5.2 ± 3.9 |
| `trap-all` | **All calls, no bluffs, sizes if all agree (`trim`)** | 16 | +6.2 ± 3.8 | +4.0 ± 3.4 | -12.5 ± 2.9 |
| `trap6` | `agreed` | 16 | +17.4 ± 3.1 |  |  |
| `trap6` | **All calls, no bluffs, sizes if all agree (`trim`)** | 16 | +7.1 ± 2.8 | +7.2 ± 2.5 | -10.3 ± 1.9 |

- **`trim` holds against a cheat who knows it:** a third of what it takes from `agreed` (`trap-all`) and two fifths (`trap6`), about as the paper said.
- For the two forms without calls the paper was too low, by 5.7 ± 2.7 and 9.5 ± 3.9: they save the cheat's part much less than the edge says, and cost more of the win.

What a cheat learns about our cards from a move of the council ("told") doesn't shrink with the number of moves. So the paper can say which forms are worth striking, and only a direct strike says what a form gives.

**What would have shown the wrong sum beforehand** (question 3). Two figures, both free, before anything is chosen by a paper:

1. **The share of a form's win on paper that lies in hands the form has already folded.** It has to be nothing. In my first paper it was 24% of what `calls=off&bluffs=off` won. This one needs no new hands and finds the fault at once.
2. **One form really played, kind by kind, on the lab file and on the real one, on the same cards.** The form should be the one that takes most away (`calls=off&bluffs=off`). The lab file is a fair stand-in if this one difference is the same on both within two errors, on the same kinds. It takes about 100 sessions a kind; my 40 a kind were too few to tell.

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

1. **The cheat here played its best against `agreed`,** so the takes of the other forms are too low ("How to read its takes").
2. **After another move that isn't a fold the paper stays on the logged council's path.** Only playing tells the rest.
3. **A fifth of five.** The strikes were at five open councils. That one alone gives a fifth agrees with the first rented job (+1.031 blinds from five, about +20 bb/100 from one alone), but it wasn't played here.
4. The lab file, not `five` ("What was wrong the first time"). Four of the seven tables are our own kinds of model (`G` alone brings a third of the mean); the exam's three stand by themselves for that reason.

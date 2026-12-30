# The prices of the braver councils: the second rented job

**Not launched, dropped 30 December 2026, 00:20 UTC; free machines played it (`../../alone/safer/README.md`).** An idea test: it adopts nothing, changes no gate, and doesn't say how safe is safe enough. That is the owner's.

**Like you're five.** The first job showed two things: our robot wins more from weak players if it dares more, and the pocket money that should stop a cheat hardly helps where one robot of ours sits alone among strangers. So there is a new rule (`../../alone/README.md`): be stingy while the others could be robots like us, be generous once we know that we are alone. This job plays the new rule with the real robot against five kinds of weak players, and lets the cheat strike in every case that the rule leans on.

| | |
| --- | --- |
| Expected | **about 1 hour 48 minutes, $2.72** (92 minutes of playing; the rest is up, build, down) |
| Cap | $4.50, at most three hours |
| Machine, file | c4a-highcpu-64, Spot; `five` in its small form: the same as in `../rented/` |

## The three questions

**1. Which form wins how much?** Seven forms (`forms.txt`) at the first job's tables: five kinds of weak players, 400 sessions a kind, the same cards. In order of importance: `alone-fitted`, `alone-agreed`, `alone-today` (the new rule with the `agreed` way with and without fitted models, and with today's careful way; credit 60), `alone-fitted-30` (credit 30), `alone-average-fitted`, `V2-fitted-0.19` (the old rule), `alone-today-fitted`. The plain file plays again, and the reading stops if it does anything else than in the first job.

**2. What does a strike win from several of ours?** After `small:1` and after `gives:6`, 16 sessions of 300 deals, by `trap6` and `trap-all`.

- **`fitted`, the council that corrects its models as it plays.** It can be taught, so it is struck *early*, at the first count of hands at which the councils are open, as in the first job, and *late*, after 100 hands of acting weak. `agreed` is struck late too, as the control. `fcpa6` strikes as well after `small:1`, and so does the best strike of a new search if that is another one.
- **`averagefitted` and `todayfitted`,** the ways of two of the forms: early only.
- **Two of ours at one table,** `fitted` and `agreed`, with three plain files beside them: early, after `gives:6`. Nobody has struck that case, and the new rule leans on it.

**3. One of ours alone among weak players** (`formula`, `amateur`, `learned`): `fitted` with 32 sessions a kind, 24 more for `today` and `agreed` (so they have 32 too), 16 for the other two. Attackers: `trap6`, `fcpa6`, `trap-all`. **What the account books the attacker during the strike is measured now.** The first job had to lend that figure from five of ours.

## The reading, written before the launch

1. **The worst strike of a way** is the one with the highest middle, over early and late, both ways to look weak, and every attacker. For today's and `agreed` the first job's strikes count too. **The price** is its worth and two errors, divided by the number of ours at the table.
2. **For one of ours alone:** the worst attacker of `lone` over the three kinds together, and by each kind.
3. **On paper** (`../safety/paper.py`) the best plan of a cheat against each form at its own price: with five of ours, with two (where struck), and with one alone. Middle and upper bound. With `copies=2` a hand costs all of ours together the price times the square of their number.
4. **"As safe as today's"** means: neither the middle nor the upper bound is higher than against today's council at 0.06, with five **and** alone, on the same sums.
5. **The end is a menu for the owner:** for each form what it wins over today's at the five kinds, beside what a cheat takes from five, from two and from one alone. The owner chooses.
6. All seven forms are read by the first job's screen as well: ahead of today's by 2.5 errors over the three kinds, and at none of the three does the difference less two errors reach -2.

`sums.py` does steps 1 to 5. It was written before the launch too. It gives the first job's figures from the first job's rows, and the figures of `../../alone/README.md` come out of the same sums.

## What this can't show

- **The forms were chosen after the first job's answers, and play on its cards.** That makes the comparisons sharp, but it is no second proof. Whatever is chosen needs fresh cards in an exam.
- **Today's council and the two ways with early strikes only** weren't struck late. If time helps the cheat there, it isn't seen.
- **A cheat who shapes the notes on purpose,** to teach the fitted models something false, isn't here: late notes come from 100 hands of the two simple ways to look weak.
- **Two of ours:** the notes come from a table with five of ours, where three then give their chairs to our plain file. What paying costs there is lent from five plain files. Three and four of ours aren't struck.
- **When a council knows that it is alone** isn't measured here by itself. The forms' wins hold it, because they are played as fielded.
- The best strike comes from a search of 8 sessions. The file plays without the mend for very big raises and without the thinking, as in the first job.
- At one kind the error of a form's lead was between 1 and 3 bb/100 in the first job.

## What was asked for later and isn't in it

- **`alone-fitted-sure` (`sure=0.999`):** the wish was read when the job had been announced as ready, so the job stayed as it is, and `alone-today-fitted` is still in it. The word isn't in the launch commit's programs.
- **The forms among five strong strangers:** left out. Two more large files and their card tables would have to be delivered and built, and that path of the queue has never been tried. It is played elsewhere.

## Trade-offs

Nothing is trained and nothing is adopted, so no choice here costs the bot any strength. If the time runs out, the forms' last sessions are what is missing.

**Seeds:** no new ones. The first job's blocks are played on by new conditions: notes 1,320,361, search 1,320,362, prices 1,320,363, alone 1,320,368 and 1,320,369 (sessions 8 to 31 are new there), and the forms' cards of `../fielded/`. The folk's sealed people are played by nobody.

## Launch (the manager, on the owner's Mac)

**The commit is `4b3f807569cb6736fa1009649bac7c52c0774283`** (`f912096ff` was an earlier plan and isn't launched). The run is `bold-prices`. Everything else stands in the kit's `LAUNCH.md`:

```bash
cd ~/pokerscribe && git -c gc.auto=0 -c maintenance.auto=false fetch origin claude/bold-rented-1 && git switch --detach 4b3f807569cb6736fa1009649bac7c52c0774283 && git status --short
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/council/bold/prices commands      # steps 2 to 7; step 1 is the line above
```

`steps.txt` shows which pieces are whole and never a figure. After ten minutes of playing the first `...: whole` must stand there. Stop it for `IT FAILED TWICE` at more than two pieces in the first half hour, or for no new line in 20 minutes.

## Reading (any helper, $0)

```bash
R=docs/research/runs/council/bold; python3 docs/research/runs/lab_machine/lab.py --job $R/prices rows ~/bold-prices/results ~/bold-prices/rows
python3 $R/prices/play.py gather ~/bold-prices/rows/rows ~/bold-prices/all; A=~/bold-prices/all      # puts the first job's rows beside the new ones; it says what is missing
python3 $R/prices/read.py strikes $A/safety/strikes/1320363-300; python3 $R/prices/read.py lone $A/safety/lone      # the search: 1320362-100
python3 $R/fielded/read.py $A/together $A/forms.txt; python3 $R/prices/sums.py $A      # the screen; the prices, the plans and the menu
```

**The `notes-*` archives must come home with the others:** the reader needs their `.odds`.

## How it plays

`play.py` is the first job's program with another queue: 16 workers with 4 cores, small pieces, each whole one to the bucket at once, a failed one once more at the end. **The order:** one piece of everything, then the strikes and one of ours alone, last the forms. `run.sh` calls the safety worker's own script with more ways (`ways.txt`), has a step of its own for the notes, and seats two of ours where a way ends with `two`. Neither worker's scripts were changed. **Two programs were:** `strike --councils 2` and `lone --books 1`; without these words they do what they did.

| Part | Size | Our core minutes | Of the machine |
| --- | --- | ---: | ---: |
| Notes and the search | 7 kinds of notes; 8 attackers, 8 sessions of 100 deals, and the same at plain files | 270 | 3 |
| The strikes at several of ours | 27 of 16 sessions with 300 deals | 2,860 | 28 |
| One of ours alone | 112 sessions at each of three kinds | 2,690 | 26 |
| The seven forms | 400 sessions at each of five kinds | 3,310 | 32 |
| **Together** | | **9,140** | **89** |

One of our core minutes is reckoned as 0.62 of the machine's, as the first job was measured. If the search finds a new best strike, its prices take about 7 minutes more.

## Tried here in miniature

29 December 2026, 23:09 to 23:26 UTC, 4 cores, $0, by `lab.py try`: the kit's own steps with a lab file and practice cards.

- **20 pieces, one of every kind but the best new strike, all whole at the first go.** The queue's earlier plan was rehearsed at 22:26 UTC and showed a mistake of mine: the "late" notes were taken after 5 hands instead of 100. It was mended and has a test. A new best strike was played there with one named by hand, and came out whole.
- **The two changed programs do what they did:** `lone` wrote the same rows with and without `--books`, and `strike` the same rows and bookings as the first job's miniature at the plain file.
- **The rows go beside the first job's and into every reader,** `sums.py` too (with some of the first job's real folders lent, because the miniature has no payers).
- **Tests:** `tools/council/tests/test_bold_prices.py`, and of the engine `copies` and `pays`.
- **Not seen yet:** the real file with these pieces on the big machine. The times are reckoned from the first job's.

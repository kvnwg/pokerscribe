# The prices of the braver councils: the second rented job

**Status: NOT ready: being rebuilt with other forms (29 December 2026, 23:05 UTC). Do not launch the commit below.** An idea test: it adopts nothing, changes no gate, and doesn't say how safe is safe enough. That is the owner's.

**Like you're five.** The first job showed that our robot wins more from weak players if it dares more, and that a clever cheat then wins more too. Daring has a price tag: the robot only dares when it has already won enough. This job tries higher price tags, looks at how a cheat does against the robot that learns while it plays, and looks longer at one robot of ours sitting alone among strangers, because that is what a real cheat would meet.

| | |
| --- | --- |
| Expected | **about 1 hour 28 minutes, $2.22** (72 minutes of playing; the rest is up, build, down) |
| Cap | $4.50, at most three hours |
| Machine, file | c4a-highcpu-64, Spot; `five` in its small form: the same as in `../rented/` |

## The three questions

**1. Which form wins how much?** Seven forms (`forms.txt`) at the first job's tables: five kinds of weak players, 400 sessions a kind, the same cards. V2 at 0.26 and 0.35; V2 with fitted models at 0.19, 0.26 and 0.35; the candidate with fitted models at 0.26; today's council at 0.11. The plain file plays again, and the reading stops if it does anything else than in the first job.

**2. What does a strike win from a council that corrects its models as it plays (`fitted`)?** Such a council can be taught, so it is struck twice: *early*, at the first count of hands at which the councils are open, as in the first job, and *late*, after 100 hands of acting weak. After `small:1` and after `gives:6`, 16 sessions of 300 deals, by `trap6`, `trap-all`, `fcpa6` (after `small:1` only), and by the best strike of a new search if that is another one. `agreed` is struck late too, as the control: its models don't move.

**3. One of ours alone among weak players:** `fitted` with 32 sessions a kind, and 24 more for `today` and `agreed`, so that all three have 32. Attackers: `trap6`, `fcpa6`, `trap-all`. The three kinds are `formula`, `amateur` and `learned`.

## The reading, written before the launch

1. **The price of a way** = its worst strike's worth and two errors, divided by five, rounded up to the next hundredth. The worst is taken over early and late, both ways to look weak, and every attacker. V2 is priced as `agreed`, V2 with fitted models as `fitted`. For `agreed` the first job's strikes count too.
2. **For one of ours alone:** the worst attacker of `lone`, with two errors, over the three kinds together and by each kind.
3. **On paper** (`../safety/paper.py`, as in the first job) the best plan of a cheat against each form at its own price: against five of ours, and against one alone. Middle and upper bound.
4. **"As safe as today's"** means: neither the middle nor the upper bound is higher than against today's council at 0.06, against five **and** against one alone, on the same sums. What a strike itself is booked was measured with five of ours only; for one alone it is lent from there, which is on the safe side. **That decides,** and the plan without it stands beside (added on 29 December at 22:58 UTC, before any row of this job; on the first job's rows V2 at 0.35 is a little less safe than today's with it, and safer without).
5. **Two lists for the owner:** (a) among the forms that are as safe as today's, the one that wins most over `formula`, `amateur` and `learned`, if at none of the three its difference to today's less two errors is below -2; (b) for all the others, what they win more and how much more a cheat wins.
6. All seven forms are read by the first job's screen as well (ahead of today's by 2.5 errors over the three kinds).

`sums.py` does steps 1 to 5. It was written before the launch too, and on the first job's rows it gives the first job's figures.

## What this can't show

- **The candidate with fitted models has no price of its own for its usual way** (0.06, today's rule with fitted models). Today's strike is lent to it, as in the first job. If fitted models make that way easier to cheat, it isn't seen here.
- **The forms were chosen after the first job's answers, and play on its cards.** That makes the comparisons sharp, but it is no second proof. Whatever is chosen needs fresh cards in an exam.
- **Today's council is struck early only.** So the others are held against their worst of early and late, and today's against its early strikes: that can only make the others look less safe than they are.
- **A cheat who shapes the notes on purpose** (to teach the fitted models something false) isn't here: late notes come from 100 hands of the two simple ways to look weak.
- The best strike comes from a search of 8 sessions. The file plays without the mend for very big raises and without the thinking, as in the first job.
- `amateur` was the weak spot of the first job, and at one kind the error was between 1 and 3 bb/100.

## Trade-offs

Nothing is trained and nothing is adopted, so no choice here costs the bot any strength. If the time runs out, the forms' last sessions are what is missing.

**Seeds:** no new ones. The first job's blocks are played on by new conditions: notes 1,320,361, search 1,320,362, prices 1,320,363, alone 1,320,368 and 1,320,369 (sessions 8 to 31 are new there), and the forms' cards of `../fielded/`. The folk's sealed people are played by nobody.

## Launch (the manager, on the owner's Mac)

**The commit is `f912096ff484a167afa4ef1f042a37bb3b56a774`.** The run is `bold-prices`. Everything else stands in the kit's `LAUNCH.md`:

```bash
cd ~/pokerscribe && git -c gc.auto=0 -c maintenance.auto=false fetch origin claude/bold-rented-1 && git switch --detach f912096ff484a167afa4ef1f042a37bb3b56a774 && git status --short
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/council/bold/prices commands      # steps 2 to 7; step 1 is the line above
```

`steps.txt` shows which pieces are whole and never a figure. After ten minutes of playing the first `...: whole` must stand there. Stop it for `IT FAILED TWICE` at more than two pieces in the first half hour, or for no new line in 20 minutes.

## Reading (any helper, $0)

```bash
R=docs/research/runs/council/bold; python3 docs/research/runs/lab_machine/lab.py --job $R/prices rows ~/bold-prices/results ~/bold-prices/rows
python3 $R/prices/play.py gather ~/bold-prices/rows/rows ~/bold-prices/all; A=~/bold-prices/all      # puts the first job's rows beside the new ones; it says what is missing
python3 $R/prices/read.py strikes $A/safety/strikes/1320363-300; python3 $R/prices/read.py lone $A/safety/lone      # the search: 1320362-100
python3 $R/fielded/read.py $A/together $A/forms.txt; python3 $R/prices/sums.py $A      # the screen; the prices, the plans and the two lists
```

**The `notes-*` archives must come home with the others:** the reader needs their `.odds`.

## How it plays

`play.py` is the first job's program with another queue: 16 workers with 4 cores, small pieces, each whole one to the bucket at once, a failed one once more at the end. **The order:** one piece of everything, then the strikes and one of ours alone, last the forms. `run.sh` calls the safety worker's own script with one way more (`ways.txt`) and has one step of its own, for the notes. Neither worker's files were changed.

| Part | Size | Our core minutes | Of the machine |
| --- | --- | ---: | ---: |
| Notes and the search | 6 kinds of notes; 8 attackers, 8 sessions of 100 deals, and the same at plain files | 270 | 3 |
| The prices | 15 strikes of 16 sessions with 300 deals | 1,590 | 15 |
| One of ours alone | 80 sessions at each of three kinds | 1,920 | 19 |
| The seven forms | 400 sessions at each of five kinds | 3,310 | 32 |
| **Together** | | **7,090** | **69** |

One of our core minutes is reckoned as 0.62 of the machine's, as the first job was measured. If the search finds a new best strike, its prices take about 7 minutes more.

## Tried here in miniature

29 December 2026, 22:26 to 22:55 UTC, 4 cores, $0, by `lab.py try`: the kit's own steps with a lab file and practice cards.

- **16 pieces, one of every kind, all whole in the end.** The first run found a mistake of mine: the "late" notes were taken after 5 hands instead of 100. It was mended, it has a test, and everything that hung on it was played again.
- **A new best strike** didn't come up by itself, so two of its pieces were played with one named by hand. They came out whole.
- **The rows go beside the first job's miniature rows and into every reader.** The plain file did exactly the same as there, at the tables and in the search. `sums.py` ran on the first job's real rows only.
- **Tests:** `tools/council/tests/test_bold_prices.py`.
- **Not seen yet:** the real file with these pieces on the big machine. The times are reckoned from the first job's.

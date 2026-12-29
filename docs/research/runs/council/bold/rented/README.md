# The braver council on the real file: one rented job

**Status: played on 29 December 2026, 1 hour 18 minutes, $1.98. The answers: `RESULTS.md`.** This page is the plan as it was launched. Nothing here adopts anything, changes a gate, or says how safe is safe enough.

**Like you're five.** Two helpers are testing whether our robot may dare more against weak players: does it win, and can a clever cheat use it? They play with a small practice copy of the robot on slow computers. This job asks the same two questions with the real robot on one big rented computer, for about two and a half hours. It also asks a third one: does it help if every stranger gets more trust at the start?

| | |
| --- | --- |
| Expected | **about 2 hours and 32 minutes, $3.83** |
| Cap | $4.50 (the three hours that a job of this kind may take) |
| Machine | c4a-highcpu-64, Spot, by the lab kit (`../../../lab_machine/`) |
| File | `five` in its small form (`one-tree-1`, sha256 `8853ca44...`, 200 card groups) |

## The three questions, and how each is read

**1. Who wins more by cheating: against today's council, the candidate or V2?** The plan, the seeds and the reading are `../safety/README.md`'s.

- **The strikes:** what somebody who knows everything wins a hand from five councils that are open to them, more than from five plain files on the same deals. That gives each way its price: the worst strike's worth and two errors, divided by five. The question is whether 0.19 for `agreed` still holds on the real file.
- **The plans:** what paying the entrance costs (600 sessions), and from it, on paper, the best plan for a whole session. **"As safe as today's" means that neither the middle nor the upper bound of the best plan is higher than against today's council.**
- **Live sessions:** the planner against councils that really keep accounts. They can only show a big surprise and decide nothing.

**2. Which form of the council wins as it is really fielded?** The plan and the rule are `../fielded/PLAN.md`'s: six forms, all four kinds of model seated, five kinds of weak players, **400 sessions a kind instead of 200**. A form passes if it is ahead of today's council by 2.5 errors over `formula`, `amateur` and `learned`, and at none of the three does the difference less two errors reach -2 or below. With six forms this is a screen, no test.

**3. What does a larger credit buy?** The candidate with 7.5, 15, 30 and 60 blinds, V2 with 5, 15 and 30, at the same five kinds, on the first 80 sessions' cards of question 2 (200 were planned, and the time didn't allow it). The smallest credit of each is played there already, so it isn't played twice. **It shows only what more trust wins from weak players.** What it costs against a cheat comes from question 1's plans on paper (`paper.py credit`). A larger credit is worth a next step only if it is ahead of its own smallest one by 2.5 errors over the five kinds, and if the paper says what it costs. With 80 sessions a kind the error over the five kinds is about 1.5 bb/100 or a little more, reckoned from the first look (2.2 with 40), so a gain below 4 will stay unclear.

## Launch (the manager, on the owner's Mac)

**The commit is `f1bb1e3f5ab2cc4a1d53bd1342448d22fda36a0e`.** The run is `bold-real`. Everything else stands in the kit's `LAUNCH.md`, with this job's names in it:

```bash
cd ~/pokerscribe && git -c gc.auto=0 -c maintenance.auto=false fetch origin claude/bold-rented-1 && git switch --detach f1bb1e3f5ab2cc4a1d53bd1342448d22fda36a0e && git status --short
python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/council/bold/rented commands      # steps 2 to 7; step 1 is the line above
```

**The machine's page shows no figure:** `steps.txt` says which pieces are whole and how many minutes each took. After ten minutes the first lines of the form `...: whole` must stand there. Stop it for `IT FAILED TWICE` at more than two pieces in the first half hour, or for no new line in 20 minutes.

## Reading (any helper, $0)

```bash
R=docs/research/runs/council/bold; python3 docs/research/runs/lab_machine/lab.py --job $R/rented rows ~/bold-real/results ~/bold-real/rows
python3 $R/rented/play.py gather ~/bold-real/rows/rows ~/bold-real/all; A=~/bold-real/all        # it says what is missing
python3 $R/safety/read.py strikes $A/safety/strikes/1320363-300; python3 $R/safety/read.py strikes $A/safety/strikes/1320363-200      # the prices; the search is 1320362-100, wide-T 1320362-50
python3 $R/safety/read.py lone $A/safety/lone; python3 $R/safety/read.py live $A/safety/live
python3 $R/safety/paper.py plan $A/safety/pay/five today,pays=0.06,strike=X/E ...               # as ../safety/README.md, steps 3 and 4
python3 $R/fielded/read.py $A/forms                                                             # question 2
python3 $R/fielded/read.py $A/together $A/less-agreed-7.5.txt; python3 $R/fielded/read.py $A/together $A/less-V2-5.txt; python3 $R/fielded/read.py $A/together $A/less-today.txt      # question 3
```

`gather` stops if the plain file didn't do exactly the same in questions 2 and 3: then their cards weren't the same.

## How it plays

- **One queue of small pieces,** 16 workers with 4 cores each. Every piece is one call of the two workers' own scripts in a folder of its own, with their forms, seeds and rules. Nothing of theirs was changed.
- **A finished piece goes to the bucket at once.** After a stop only what is missing is played. A piece that fails is played once more at the end.
- **The order:** a first piece of each table, so that what can't be played shows early; then the safety, then the forms, last the credits. If the clock runs out, whole pieces count: the credits are cut first, then the last sessions of the forms.
- **The strikes choose for themselves,** by the safety plan's rule: the best of the six new strikes in the search is priced on fresh deals. Which one it was lies in the rows and not on the page. (On the lab file it was `trap-half`.) If the councils never open in some sessions, a way to look weak has fewer sessions of notes, and only those are struck, as in the lab (`stabs:6` had 6 of 8 there).

## The time

The six forms: from the manager's own looks at this very file (8 sessions of all six forms: 9 core minutes at `amateur` and `formula`, 6 at `learned`, 15 at `gut`, 19 at the folk). The safety's programs: from speed tests on a lab file here (practice seeds, times only). **A rented core is reckoned to need 1.2 minutes for one of ours when all 64 are busy.** The last exam found it as fast as ours, so the job may end sooner.

| Part, in the order of the queue | Size | Core minutes | Of the machine |
| --- | --- | ---: | ---: |
| Up, build, down | | | 16 |
| Notes, the search for a better strike | 9 attackers, 8 sessions of notes, 100 deals (wide-T 50), then the best three after four other ways to look weak | 540 | 10 |
| The prices | `today` and `agreed` 16 sessions of 300 deals, `average` and `plain` 8 of 200 | 1,410 | 26 |
| What paying costs | 600 sessions at five files, 100 a kind for one alone | 360 | 7 |
| Live | 40 sessions for each council, at five councils and as one of ours at three kinds | 760 | 14 |
| One of ours alone | 8 sessions of 300 deals a kind and way | 380 | 7 |
| The six forms | 400 sessions at each of five kinds | 2,900 | 54 |
| The credits | 80 sessions at each of five kinds | 500 | 10 |
| Starts of programs, the last pieces | | | 8 |
| **Together** | | **6,860** | **152 minutes, $3.83** |

**That is more than the hour and a half that was hoped for.** The credits were cut from 200 sessions a kind to 80, so that 27 minutes are left under the cap. The first 200 sessions of the forms come before the second 200 and before the credits, so a job that ends early still leaves something readable. Without the credits, ended by hand once `forms-folk-19` is whole, it costs about 25 cents less.

## What is different from the two plans

| | Why, and what it may hide |
| --- | --- |
| **The free check** is the first look on main (`../README.md`), at 40 sessions a kind | It had one kind of model fewer at the related tables |
| **Without the mend for very big raises and without the thinking** | The mend isn't needed here: the first look played without it too. Today's best bot has both, so its exam has to say the last word |
| **The strikes read tiny bets without `tiny-first`** | So does the safety worker's script, and the prices it is compared with. The tables of questions 2 and 3 read them as today's bot does |
| **The same cards as the lab files' runs** | The real file is another bot, so they may be used again. But the two answers on the same cards aren't two independent proofs |
| **wide-T plays in the search only,** beside the two usual strikes | It is slow. If it is the best there, its price is missing |
| **Only the best new strike is priced,** after `small:1` and `gives:6` | If the best way to look weak is one of the other three, its price is missing. The search shows it |
| **`free` has no price** | Neither plan asks for it, and neither form uses it |

**Seeds:** those of `bold-safety` and `bold-fielded` (`docs/research/seeds.json`), nothing new. The folk's sealed people are played by nobody.

## Tried here in miniature

29 December 2026, 19:46 to 20:33 UTC, 4 cores, $0, by `lab.py try`: the kit's own steps, with a lab file of `five`'s tree (60 card groups, seven minutes of training) and practice seeds. The notes and the strikes at one of ours alone have only one seed each in the safety worker's script, so those cards were dealt here too, to a file that nobody reads.

- **23 pieces, one or two of every kind, and all came out whole.** The programs were built from nothing in 3 minutes.
- **A stop:** a trial that was ended in the middle went on with what was missing. Then three finished strikes were taken away: only those were played again, and they came back the same to the last digit. After this trial only the reckoned minutes and the number of the credits' sessions were changed.
- **The rows go into both workers' readers** (`strikes`, `lone`, `live`, `paper.py plan`, the forms and the three credit tables). The figures of so few hands say nothing and aren't shown.
- **The plain file did exactly the same beside the six forms and beside the credits,** so the two parts may be compared.
- **Tests:** `tools/council/tests/test_bold_rented.py`, with toy scripts: a failure comes twice and stops nothing else, nothing is played twice, only notes that are there are struck.
- **Not seen yet:** the real file and the big machine with this queue. Its times are reckoned. The last exam ran on that machine by a queue of the same kind.

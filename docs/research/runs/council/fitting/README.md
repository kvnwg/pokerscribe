**THE ANSWER: yes, but only just. The version after the next one starts from V2 with models fitted to each player.** Read once, 26 December 2026, 02:03 UTC, on 1,650 fresh sessions of 300 hands. The fitting wins **+1.9 ± 0.75 bb/100** more over the five kinds, 2.59 errors where 2.5 were asked (95%: +0.5 to +3.4). It is behind at no kind. It pays its own higher price for an open hand, 0.23 instead of 0.20.

**Don't expect much from it. Most of the lead comes from one kind, `gut`,** and at the exam's three kinds it is +0.8 ± 0.7, which could be nothing. **It gives no reason to buy anything now.**

# Does fitting the models to each player help the next council?

V2 with `pull=1:1:0.03` (V2F) against V2 alone. V2 pays 0.20 and V2F 0.23. The plan, the rule, the sizes and the seeds, all written before the first counted hand: `PLAN.md`. $0, offline, nothing here adopts anything.

## The figures

Priced: every move that isn't the file's is played out 60 times against the players at the table. bb/100 with one error, by session.

| | Formula | Amateur | Learned | `gut` | Folk | **The five** | The exam's three |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sessions | 360 | 360 | 210 | 450 | 270 | 1,650 | 930 |
| V2 over the plain file | +19.7 ± 1.7 | +5.6 ± 1.5 | +5.0 ± 1.0 | +54.4 ± 2.8 | +24.6 ± 2.3 | +21.9 ± 0.9 | +10.1 ± 0.8 |
| V2F over the plain file | +20.5 ± 1.8 | +7.1 ± 1.5 | +5.1 ± 0.9 | +61.2 ± 2.9 | +25.2 ± 2.0 | +23.8 ± 0.9 | +10.9 ± 0.8 |
| **V2F less V2 (decides)** | +0.8 ± 1.4 | +1.5 ± 1.4 | +0.0 ± 0.9 | +6.7 ± 2.4 | +0.7 ± 1.8 | **+1.9 ± 0.75** | +0.8 ± 0.7 |
| V2F less V2, chips really won | +2.7 ± 1.6 | +2.2 ± 1.9 | -0.4 ± 1.5 | +7.0 ± 3.5 | -2.6 ± 2.9 | +1.8 ± 1.1 | +1.5 ± 1.0 |

- **The rule** asked for 2.5 errors over the five kinds, and for no kind behind by 2.5 errors. Both hold. The first one holds by a hair: a slightly different draw of cards would have said no.
- **`gut` carries 70% of the lead.** The four other kinds alone make +0.7 ± 0.7, one error. That split was not planned, so it is a hint. `gut` is the kind that is least like our models, and that is where correcting a model should help most.
- **The size:** the test was built to find a lead of +3.5. It found about half of that. The same step on the page before (X2 less X1, other cards) read +1.6 ± 1.5, so the two agree.

## What follows for the version after the next one

1. **It starts from V2F: `salt=1&home=seat&pays=...&credit=5&agree=off&bluffs=agree&pull=1:1:0.03`, at a price from its own strikes on the real file.** 0.23 is this lab file's answer and no price to copy. `gives:6` belongs among the strikes (step 1).
2. **It doesn't open the way into the exam.** V2 fails there at the amateurs (7.0 ± 2.2 behind today's council at equal safety, `docs/research/MANAGER.md` on main, from `two_files`). The fitting gives +1.5 ± 1.4 back there.
3. **So the council's line can rest as it does.** When search stands on `big-tree` and the council comes back, V2F is the form to put beside it.
4. **It thinks longer:** the notes on everybody's moves took 36 ms on average instead of 17 with the fitting on, and 95% of the decisions were done in 19 ms instead of 14 (X2 against X1, one thread, `../after_next/README.md`). V2 against V2F wasn't timed.

**Not tested, and needed before it is ever bought:** somebody who knows the council and cheats it on purpose (the trick on paper), and the planner's whole sessions against V2F. Fitted models learn from the player, so a clever fake is the danger. The strikes show that it does cost more.

## Step 1: the fitting does ask for a higher price

What five open councils lose a hand, on this lab file, by session with 300 deals each:

| How they acted weak, attacker | Sessions | V2 | V2F | V2F less V2, same deals |
| --- | --- | --- | --- | --- |
| `small:1`, `fcpa6` | 16 | 0.40 ± 0.06 | 0.42 ± 0.07 | +0.02 ± 0.04 |
| `small:1`, `trap6` | 16 | 0.77 ± 0.09 | 0.83 ± 0.09 | +0.06 ± 0.05 |
| `gives:6`, `trap6` | 8 | 0.91 ± 0.11 | 0.98 ± 0.11 | +0.07 ± 0.04 |

- **V2F pays three cents more than V2: 0.23.** That is the rule of `PLAN.md`, after a mistake in my program was put right (told there).
- **A warning about V2 itself: on this file 0.20 looks too cheap.** By the planner's bound V2 needs about 0.24 against somebody who acts weak as always (`small:1`) and about 0.29 against somebody who limps and gives up (`gives:6`). The 0.20 came from a strike of 0.62 ± 0.08 on the planner's file. This is a small lab file, 8 to 16 sessions, and the two ways of acting weak differ by one error only, so it is a warning and no result. **Before V2 or V2F is bought, it needs strikes on the real file, and `gives:6` belongs among them.**

## How it was played

- **Both parts were played on this machine** on one lab file (`big-tree`'s tree, 60 card groups), 75 tables, 25 December 22:59 to 26 December 02:03 UTC. Part 1 has 3 of the 15 rounds, part 2 has 12, with other cards and other players. No table failed, and no move was illegal. The two-hour limit of a background run cut it once; the table that was cut was played again from its start.
- **A second machine played part 2 as well, but at 0.20:** its run began before the strikes asked for 0.23. By the plan such tables are never read. They lie in `second_machine_020/`, still unread.
- **To play it again:** `bash run.sh OUT build train strikes tables`, then the same with `PART=2` and `tables`. The rows are in `rows.tar.xz` (unpacked: `python3 read.py tables FOLDER`), what the programs printed is in `readings/`.

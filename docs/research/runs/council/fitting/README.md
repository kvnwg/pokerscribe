READY FOR A SECOND MACHINE (25 December 2026, 23:00 UTC, with a new price). **V2F now plays at 0.23. Tables already played at 0.20 don't count: please start again with the command below, in its new folder.** If nobody starts by about 23:45 UTC, part 2 runs here.

# Does fitting the models to each player help the next council?

V2 with `pull=1:1:0.03` (V2F) against V2 alone. V2 pays 0.20 and V2F 0.23. The plan, the rule, the sizes and the seeds: `PLAN.md`. $0, offline, nothing here adopts anything. **Nothing at the tables has been read.**

## Step 1: the fitting does ask for a higher price

What five open councils lose a hand, on this lab file, by session with 300 deals each:

| How they acted weak, attacker | Sessions | V2 | V2F | V2F less V2, same deals |
| --- | --- | --- | --- | --- |
| `small:1`, `fcpa6` | 16 | 0.40 ± 0.06 | 0.42 ± 0.07 | +0.02 ± 0.04 |
| `small:1`, `trap6` | 16 | 0.77 ± 0.09 | 0.83 ± 0.09 | +0.06 ± 0.05 |
| `gives:6`, `trap6` | 8 | 0.91 ± 0.11 | 0.98 ± 0.11 | +0.07 ± 0.04 |

- **V2F pays three cents more than V2: 0.23.** That is the rule of `PLAN.md`, after a mistake in my program was put right (told there).
- **A warning about V2 itself: on this file 0.20 looks too cheap.** By the planner's bound V2 needs about 0.24 against somebody who acts weak as always (`small:1`) and about 0.29 against somebody who limps and gives up (`gives:6`). The 0.20 came from a strike of 0.62 ± 0.08 on the planner's file. This is a small lab file, 8 to 16 sessions, and the two ways of acting weak differ by one error only, so it is a warning and no result. **Before V2 or V2F is bought, it needs strikes on the real file, and `gives:6` belongs among them.**

## Part 2: the one command

For a machine with 4 cores and 15 GB, nothing heavy beside it, about 2 hours 20 minutes. It builds its programs itself. `FILE` is the lab file with its words, with whole paths, as in `../next_version/exam_kinds_2/`:

```
git fetch origin claude/people-kind-1 && git worktree add --detach $HOME/fitting-23-code origin/claude/people-kind-1
FILE='/WHERE/K-3600.bps?tables=/WHERE/ITS-CARD-GROUPS&map=1' PART=2 bash $HOME/fitting-23-code/docs/research/runs/council/fitting/run.sh $HOME/fitting-23 build tables
```

- **K-3600 is good.** Every difference is taken on one file, so another file or tree on the second machine adds a little noise and nothing else. A file of `big-tree`'s tree would be closer to our best bot, but it takes 50 minutes to train: `... run.sh $HOME/fitting-23 build train tables`, without `FILE`.
- The same command goes on after a stop. `$HOME/fitting-23/steps.txt` gets a line for each finished table, 60 in all.
- **Then** please put `$HOME/fitting-23/chips/*.csv`, `chips/*.txt` and `steps.txt` into `docs/research/runs/council/fitting/part2/` on a branch of yours, say which file it was, and don't read the figures. They are read once, together with part 1.
- **A third machine isn't needed.** It would save about half an hour.

## What runs here

Part 1: the strikes are done, and 3 of the 15 rounds of tables follow, about 35 minutes. If no second machine has started by then, part 2 runs here too, until about 02:15 UTC.

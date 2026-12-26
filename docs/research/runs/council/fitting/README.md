**NOT READ YET (26 December 2026, 00:05 UTC). The second machine's 60 tables can't be used: they were played with V2F at 0.20,** because that run began before the strikes asked for 0.23. They lie in `second_machine_020/`, unread. Part 2 has been running here at 0.23 since 23:37 UTC and ends at about 02:00 UTC. Then both parts are read once. Nothing is needed from another machine.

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

## What runs here

- **Part 1 is in:** the strikes, and 3 of the 15 rounds of tables (23:36 UTC, nothing failed, unread).
- **Part 2, 12 rounds,** on the same machine with the same lab file (`big-tree`'s tree, 60 card groups), its own cards and its own players. Started at 23:37 UTC.
- To play it again: `bash run.sh OUT build train strikes tables`, then the same with `PART=2` and `tables`. The same command goes on after a stop.

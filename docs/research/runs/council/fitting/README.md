READY FOR A SECOND MACHINE (25 December 2026, 20:35 UTC). Part 2 can start at once, it waits for nothing.

# Does fitting the models to each player help the next council?

V2 with `pull=1:1:0.03` against V2 alone, both at 0.20. The plan, the rule, the sizes and the seeds: `PLAN.md`. $0, offline, nothing here adopts anything. **No counted figure has been read.**

## Part 2: the one command

For a machine with 4 cores and 15 GB, nothing heavy beside it, about 2 hours 20 minutes. It builds its programs itself. `FILE` is the lab file with its words, with whole paths, as in `../next_version/exam_kinds_2/`:

```
git fetch origin claude/people-kind-1 && git worktree add --detach $HOME/fitting-code origin/claude/people-kind-1
FILE='/WHERE/K-3600.bps?tables=/WHERE/ITS-CARD-GROUPS&map=1' PART=2 bash $HOME/fitting-code/docs/research/runs/council/fitting/run.sh $HOME/fitting build tables
```

- **K-3600 is good.** Every difference is taken on one file, so another file or tree on the second machine adds a little noise and nothing else. A file of `big-tree`'s tree would be closer to our best bot, but it takes 50 minutes to train: `... run.sh $HOME/fitting build train tables`, without `FILE`.
- The same command goes on after a stop. `$HOME/fitting/steps.txt` gets a line for each finished table, 60 in all.
- **Then** please put `$HOME/fitting/chips/*.csv`, `chips/*.txt` and `steps.txt` into `docs/research/runs/council/fitting/part2/` on a branch of yours, say which file it was, and don't read the figures. They are read once, together with part 1.
- **A third machine isn't needed.** It would save about half an hour.

## What runs here

Part 1, on this machine: the strikes (does the fitting need a higher price?), about 2 hours 20 minutes, and then 3 of the 15 rounds of tables, about 35 minutes. Both parts should be in at about 23:30 UTC.

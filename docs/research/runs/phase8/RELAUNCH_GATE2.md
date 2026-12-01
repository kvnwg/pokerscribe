# Phase 8 gate, part 2 (G4): relaunch brief after the crash at tables-8551-heldout

A brief for a local Claude Code session on Kevin's Mac, in `~/pokerscribe`, for when Kevin and
the manager session decide to finish part 2. Kevin pastes everything below the line as one
message. `LAUNCH_GATE2.md` is the first launch's brief: its rules hold here too, and its
sections 4 (watch), 5 (on finish) and 6 (report) are used as they are.

The first launch (run `six-lean-1-gate2`, 1 Dec 2026) measured the sizing match, the arena's
match and its repeat, and the four held-out tables on seed 8501. It stopped at
`tables-8551-heldout`: `tools/compare.py` crashed there on every start ("the hand is over:
nobody is to act"), and the machine was stopped at about $1.79; Kevin then ran `cleanup --yes`
(leftovers showed only the Slumbot run and the bucket). The cause was in the
simulator's replay of the hand in the engine, and is fixed on main (`experiments.md`, "The
gate, part 2 (G4): the crash at tables-8551-heldout"). The fix changes no hand of a run that
finished, so the results in the bucket stand; the relaunch keeps them and runs only the steps
that are left. No setting changes: the same settings file, the same run name, the same cap
($40, of which about $1.79 is spent).

---

You are relaunching part 2 of the Phase 8 gate (cloud, capped at $40 in all for this part,
about $1.79 of it spent), which stopped at its step `tables-8551-heldout`, then watching it and
reporting its result. The code that crashed is fixed on main. The job keeps the results it has
(they are in the bucket as artifacts) and runs only the steps that are left: the four held-out
tables on seed 8551, one B0 among five of the file, and the tables `stations` and `mixed`.

**Rules**: those of `docs/research/runs/phase8/LAUNCH_GATE2.md`, "Rules, for the whole
session", all of them. Also: never delete anything in the bucket; the results there are part 2's
measurements and are not run again.

**1. Pull.** `cd ~/pokerscribe && git checkout main && git pull --ff-only`, then
`git status --short` must print nothing and `grep -c "class HandOver" tools/simulate.py` must
print 1. Not so: stop and ask Kevin (the fix isn't on main yet).

**2. Checks.** Every command uses `S=$HOME/.config/pokerscribe/cloud-phase8-gate2.env` and
`--settings "$S"`, written out each time (see `LAUNCH_GATE2.md`, section 2). Don't change the
settings file.
- `grep -x 'BUDGET_USD=40' $HOME/.config/pokerscribe/cloud-phase8-gate2.env` prints one line.
- `python -m tools.cloud --settings "$S" artifacts` lists the run's artifacts. It must hold
  `g4-job.json`, `g4-plan.json`, `g4-bindings.json`, `g4-pokerscribe_engine.abi3.so`,
  `g4-b0-size.json`, `g4-b0-gate.json`, `g4-b0-repeat.json` and the four
  `g4-tables-8501-<table>.json` (heldout, regulars, switchers, wildcards), and no
  `g4-tables-8551-*`. Anything else: stop and ask Kevin.
- `python -m tools.cloud --settings "$S" leftovers`: Kevin ran `cleanup --yes` after the
  crash, so this run's machine `ps-six-lean-1-gate2` and its disk are expected to be gone. If
  they are still listed, section 3 starts with `cleanup --yes`. Otherwise as `LAUNCH_GATE2.md`
  says (the Slumbot run's machine may be live; anything else: stop and ask Kevin).
- `python -m tools.cloud --settings "$S" check` ends with "all checks passed", with the quota
  lines `LAUNCH_GATE2.md` names.

**3. Relaunch.** `launch` doesn't start a run whose machine still exists, and `resume` would
start the old machine with the old code. Only if `leftovers` still listed
`ps-six-lean-1-gate2`:
```
python -m tools.cloud --settings "$S" cleanup --yes         # deletes the stopped machine and its disk; the bucket stays
```
Then, in every case:
```
python -m tools.cloud --settings "$S" launch --dry-run
```
The dry run must show the same machine and disk as the first launch, a new bundle, and a cap
that buys about 25 h (the $1.79 spent counts against the $40). Then
`python -m tools.cloud --settings "$S" launch` (it may say it clears the run's earlier state),
and ask Kevin to run the recovery loop in a second Terminal window, as in `LAUNCH_GATE2.md`,
section 3, appending to the same log (`tee -a ~/phase8/gate2-recover.log`).

**4. Watch** as `LAUNCH_GATE2.md`, section 4 says, with these differences:
- after the boot and the build (15 to 25 minutes) and `reusing strategy-1024000000.bps`, the
  job says `"event":"resumed"`, not `"started"`, and its progress starts at the 8 steps it
  has (of 15), not 0;
- there is no `cargo build` of the bindings: the job reuses `g4-pokerscribe_engine.abi3.so`
  after checking its sha256;
- the next step is `tables-8551-heldout`, then the other three tables on 8551, `b0-one`,
  `tables-8501-stations` and `tables-8501-mixed`, a few minutes each;
- a table's line may say "N with the hand over in the engine": that is the fixed case, counted,
  not an error.

Stop and ask Kevin if the job says "refused", runs `b0-size`, `b0-gate`, `b0-repeat` or a
`tables-8501-<heldout|regulars|switchers|wildcards>` step again, or crashes at any step.

**5. On finish and 6. Report**: as `LAUNCH_GATE2.md` says, with the report covering both
launches (the first one's incident at `tables-8551-heldout` with its time, both launch and end
times, the cost of both together from the final `watch`).

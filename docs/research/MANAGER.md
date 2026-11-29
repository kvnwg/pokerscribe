# Manager state

The manager session's working notes: who does what, the standing rules, and what is open. A
new manager session starts here instead of from the old session's history. Keep it short:
history belongs in `experiments.md`, not here. Updated 29 Nov 2026.

## Standing rules (Kevin)

- The manager starts, verifies and merges the work of the other sessions. Sessions open PRs and
  don't merge them. Small decisions are the manager's; crucial ones are Kevin's: money beyond what
  he approved, changing B0 beyond bug fixes, gates or rules in `README.md`, rule 4, anything that
  can't be undone.
- Sessions are titled "Phase X - N". Model Opus 5.5, never Fable. Effort (28 Nov 2026): xhigh
  for solver and engine code and experiment design, high for normal coding, medium for write-ups,
  docs and routine checks.
- Cloud commands (launch, stop, cleanup) run on Kevin's Mac. Settings stay in
  `~/.config/pokerscribe/cloud.env`, never in the repo (this repo is public).

## Using tokens well

- Sessions message the manager when they finish; the check-in (every 4 hours) is a safety net.
  Don't read other sessions' event logs unless one looks stuck.
- Results go into files in the repo (`docs/research/runs/...`), not pasted between sessions.
- Briefs are narrow: one task, the files to read, what done looks like. Long jobs run in the
  background with no polling. CI runs the full suite; run it locally only for risky changes.
- When a phase ends, the manager updates this file and Kevin can start a fresh manager session
  from it.

## Now

- **Phase 6 is done** (27 Nov 2026): the gate passed (it512M beat it1M by +147.68 ± 3.89 and B0
  by +16.3 ± 4.1, z +4.00). Cloud cost $4.67; only the checkpoint bucket is left (about $0.41 a
  month). Raw results in `runs/phase6/calibration/`; the entry is "Phase 6: the calibration
  run and the gate" in `experiments.md` (PR 47).
- **Phase 7, first gate condition passed** (29 Nov 2026): search beat it512M by +20.88 ± 3.94
  bb/100 on AIVAT (z +5.30), repeated at z +5.07, LBR wins about 185 bb/100 less. Run: 17 h,
  $24.72 of $30. `runs/phase7/results/`. Peak memory 40.3 GB.
- **Merged 29 Nov:** preflop search of off-menu raises (PR 58, off by default), leaf tables side
  by side plus f16 as an option (PR 60), the Slumbot plan and checks job (PR 61), the Phase 8
  plan, six-max build and calibration job (PRs 59, 62 to 65). Kevin's decisions that day: rule 4
  rewritten to platform authorization (PR 56); Slumbot pass bar "not behind" (z > -2.5); 40k
  hands; preflop judged by LBR b56_14 (z <= -2.5, repeated); a no-worse bar for changes that
  only save memory or time; Phase 8 gate in Phase 6's shape; six-lean first; caps $26 (checks),
  $35 (Slumbot), $20 (Phase 8 calibration). Manager's: same-play rule for no-harm checks;
  trainer.json; 350 GB disk; G3 option A.
- **Phase 7 checks run done** (29 Nov, $25.64, stopped at the $26 cap during f16): reproduce,
  layout and preflop read, exit 0; preflop stays off; f16 unfinished, not judged
  (`experiments.md`, "the bundled checks run, the result"). Machine deleted, bucket kept (holds
  `decision.json` and the parts Brief 2 reuses).
- **Next:** Kevin asked Google for CPUS_ALL_REGIONS 72 so the Phase 8 calibration (64, $20,
  `runs/phase8/LAUNCH.md`) and Brief 2 (Slumbot, 8 CPUs, 74 h, $35) can run together; with 64
  they run one after the other. Kevin may email Eric Jackson first.
- **Next after Phase 7:** GTO Wizard Benchmark (Kevin gets a new API key then; final exam only),
  the Phase 8 full run (cap $55, needs its own brief and Kevin's cap). Later: value networks,
  finer blueprint, speed and memory for the app (after Phase 8). Kevin's product idea:
  post-game coaching grounded in the engine.
- **Sessions:** Phase 7 - 8 (Slumbot job) and Phase 8 - 1 (six-max) are idle, waiting on
  reports. Kevin wants short, plain-English messages, one step at a time on his Mac (zsh), code
  blocks with code only, and is in Eastern time.
- **Open, not started:** a safe re-solving comparison; huge pages for six-max
  (`runs/phase6/calibration/huge-pages.md`); two small cloud-tool notes from the PR 46 review
  (the max run duration on a poll where the status can't be read; a `_NOT_FOUND` match on the
  listing). Reader bugs wait for Kevin's saved reads (his reads repository doesn't exist yet).

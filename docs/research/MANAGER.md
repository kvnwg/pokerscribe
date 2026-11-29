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
- **Phase 7, first gate condition passed** (29 Nov 2026). The cloud run (17 h, $24.72 of the
  $30 cap, no crash) is done and cleaned up; only the bucket is left (about $0.86 a month, kept
  for the leaf tables). Search beat it512M by +20.88 ± 3.94 bb/100 on AIVAT (z +5.30; plain
  +19.71 ± 5.72), the repeat on seeds 7701 on gave z +5.07, and LBR won about 185 bb/100 less
  against search in both settings. With off-menu bets LBR still wins +236.5. Results in
  `runs/phase7/results/`, entry "Phase 7: the gate run" in `experiments.md`. Peak memory
  40.3 GB, so search can't run on Kevin's 8 GB Mac as built. "Phase 7 - 6" is building preflop
  search of off-menu raises (code only, no cloud).
- **New goal (29 Nov 2026, `README.md` "Decisions, 29 Nov 2026"):** the finished agent runs from
  a zip on Kevin's 8 GB Mac. Every gate now also reports download size, peak memory and decision
  time on such a Mac; first step is search whose leaf values fit (rollouts or smaller tables).
- **Phase 7 later work:** the Slumbot match, the GTO Wizard
  Benchmark (README "Decisions" for self-improvement, finer blueprint, value networks, safe
  exploitation). The stale branch `claude/phase7-plan-200bb-aivat-wip` can be deleted (the
  sessions' proxy refuses deletes).
- **Open, not started:** a safe re-solving comparison; huge pages for six-max
  (`runs/phase6/calibration/huge-pages.md`); two small cloud-tool notes from the PR 46 review
  (the max run duration on a poll where the status can't be read; a `_NOT_FOUND` match on the
  listing). Reader bugs wait for Kevin's saved reads (his reads repository doesn't exist yet).

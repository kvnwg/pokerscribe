# Manager state

The manager session's working notes: who does what, the standing rules, and what is open. A
new manager session starts here instead of from the old session's history. Keep it short:
history belongs in `experiments.md`, not here. Updated 2 Dec 2026.

## Standing rules (Kevin)

- The manager starts, verifies and merges the work of the other sessions. Sessions open PRs and
  don't merge them. Small decisions are the manager's; crucial ones are Kevin's: money beyond what
  he approved, changing B0 beyond bug fixes, gates or rules in `README.md`, rule 4, anything that
  can't be undone.
- Sessions are titled "Phase X - N". Model Opus 5.5, never Fable. Effort (28 Nov 2026): xhigh
  for solver and engine code and experiment design, high for normal coding, medium for write-ups,
  docs and routine checks.
- **Before approving any paid launch** (Kevin, 1 Dec 2026, after Phase 8's G4): check the four
  quality safeguards in `CLAUDE.md` (trade-offs listed with costs, free check against the
  tuning tables and off-menu bets done, coverage stated, independent review for more than $10).
  Anything missing: no launch. Anything over the 2 bb/100 line or of unknown cost: ask Kevin.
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

## Now (2 Dec 2026)

- **Mark names** (Kevin, 1 Dec): Mark 0 B0; Mark 1 heads-up blueprint it512M; Mark 2 heads-up
  search S; Mark 3 six-max 1,024M blueprint; Mark 4 six-max search (8b); Mark 5 value networks
  (Phase 9); Mark 6 the Phase 10 features; Mark 7 (planned, Kevin 1 Dec) a blueprint upgrade:
  more bet sizes, longer training, and the value network retrained to match. Kevin has a private explainer page of them
  (an Artifact, 1 Dec).
- **Done before:** Phase 6 gate (it512M, PR 47); Phase 7 first condition (+20.88 ± 3.94 AIVAT,
  repeated); Phase 7 checks run ($25.64); Phase 8 calibration ($6.75, PR 74). Details in
  `experiments.md`.
- **Phase 8 gate part 1 passed** (30 Nov, $8.05; PR 80; `runs/phase8/results/gate1/`).
- **Phase 8 gate part 2 (G4) FAILED** (1 Dec, relaunch $2.30 after the HandOver fix, PR 85):
  arena +2.54 ± 3.20 and +8.40 ± 3.15; held-out tables pooled -37.9 and -40.4 bb/100. Mark 3 is
  not promoted; B0 stays. Diagnosis (PR 97): no bug. About a quarter of the loss is the lean
  menu misreading bots' raises as all in; the rest is the strategy against bots B0 exploits.
  Fix direction (more sizes, search, opponent model) is Kevin's call, later.
- **Quality safeguards** (Kevin, 1 Dec, PR 108, `CLAUDE.md`): trade-offs listed with costs
  (over 2 bb/100 or unknown goes to Kevin), a free check on the tuning tables and off-menu
  bets before paying, coverage stated, an independent review over $10. Check before any launch.
- **Phase 9 Stage 1 running** (p9-data, launched 1 Dec 21:13 UTC, cap $30; recover window on
  Kevin's Mac). The harvest uses 8 of 64 cores (32-deal blocks, one-thread search), about
  5.5 h; central end about 2 Dec 12:35 UTC, about $23. Decision point: the data job's "done";
  over about $24.5 then, stop and train later under a small new cap. Phase 9 - 1 is making the
  harvest block size settable.
- **Slumbot match running** (Brief 2, recover window on Kevin's Mac, 8 CPUs, cap $35): ends
  about 2 Dec 13:00 UTC. Then Brief 2 steps 5 and 6 and a results PR.
- **Waiting on Kevin:** A1 release profile (CI about 4 min slower; PR 101); the $3 variance
  check (PR 93 merged); the two Phase 8 checks (about $7.25, PR 96 merged, free version being
  redone under the new rule); A2 sequential gates (PR 94, 8 sacrifices). The A3 $12 check is
  dropped (it would really cost $21 to $36). Mark 4's hard 10 s limit is tight for multiway
  search, but convergence alone no longer rules it out (Kevin, 2 Dec): V1 and three-way search
  are compared by strength under the deadline, plan and cost to Kevin first.
- **Latency objective** (Kevin, 2 Dec 2026; `docs/research/README.md`, "Decision latency"):
  hard 10 s for every promoted agent, condition D the gate, stress conditions diagnostic, no
  percentile targets until strength against latency is measured. L1 harness built at $0.
- **Remind Kevin Thursday 3 Dec** to resubmit the C4A quota request (denied 1 Dec).
- **GTO Wizard Benchmark** (code PR 69): after Slumbot; needs Kevin's approval of the $20 cap
  and a new key put in Secret Manager from his own Terminal (never in chat).
- **Phase 10 approved** (1 Dec, PR 79; `runs/phase10/README.md`): builds F0 to F6 at $0, cloud
  caps approved step by step. Phase 10 - 2 builds F0 (my answers to its six questions: floor
  rounding, NashConv / 2 as pot share, bb 10 judged and 2 reported, per-cell raked tables with
  memory stated and unraked files byte-identical, blueprint rake in F0, three stack options).
  Phase 10 - 3 builds F2 (opponent model) in parallel. Deep-stack note: six-max 200bb is
  already in D6; 400bb heads-up skipped; full-ring 9-max, bounty and satellite tournaments are
  not planned.
- **Phase 8b - 1** writes the six-max search plan (Mark 4), $0. **Phase 7 - 10** does the two
  cloud-tool fixes from the PR 46 review.
- **Sessions idle until needed:** Phase 7 - 8 (Slumbot steps), Phase 9 - 1 (Stage 1). Kevin
  wants short, plain-English messages, one step at a time on his Mac (zsh, 8 GB M3), full
  commands with `--settings $HOME/.config/pokerscribe/...env`, code blocks with code only,
  Eastern time.
- **Rule 4 stands** (1 Dec): Kevin asked once to remove it; the manager declined to help with
  cheating or detection evasion either way and kept the rule; it is Kevin's to rewrite if a
  legitimate use needs it.
- **Held for later as Mark 7** (Kevin, 1 Dec): to look at once Kevin has tested everything
  else, not before; budget a value-network retrain with it. More bet sizes (est. +1 to +5 bb/100 before search) and
  training six-max past 1,024M (est. +1 to +2 at 4,096M; G2's gains shrink about 2.5x per 4x).
  Faster, lower-variance testing: approved at $0 (1 Dec), Phase 1 - 2 building it.
- **Open, not started:** a safe re-solving comparison; huge pages for six-max
  (`runs/phase6/calibration/huge-pages.md`). Reader bugs wait for Kevin's saved reads.

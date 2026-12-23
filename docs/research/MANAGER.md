# Manager state

The manager session's working notes: who does what, the standing rules, and what is open. A
new manager session starts here instead of from the old session's history. Keep it short:
history belongs in `experiments.md`, not here. Updated 2 Dec 2026, 20:15 UTC.

## Standing rules (Kevin)

- The manager starts, verifies and merges the work of the other sessions. Sessions open PRs and
  don't merge them. Small decisions are the manager's; crucial ones are Kevin's: money beyond what
  he approved, changing B0 beyond bug fixes, gates or rules in `README.md`, rule 4, anything that
  can't be undone.
- Sessions are titled "Phase X - N". Model Opus 5.6 (Kevin, 22 Dec 2026), never
  Fable. Effort (28 Nov 2026): xhigh
  for solver and engine code and experiment design, high for normal coding, medium for write-ups,
  docs and routine checks.
- **Before approving any paid launch** (Kevin, 1 Dec 2026, after Phase 8's G4): check the four
  quality safeguards in `CLAUDE.md` (trade-offs listed with costs, free check against the
  tuning tables and off-menu bets done, coverage stated, independent review for more than $10).
  Anything missing: no launch. Anything over the 2 bb/100 line or of unknown cost: ask Kevin.
- **No idle waits on the manager** (Kevin, 14 Dec 2026, "every day is valuable"). On 12 Dec two
  crossover runners stopped at a pre-registered step to ask the manager, who watched only PRs, and
  the test lost about a day. So: (1) every check-in lists the manager's child sessions
  (`list_sessions` with `children`) and answers anything in `needs_action` or `need_input`,
  not only the PRs; (2) every brief says that a step already in the written plan needs no OK,
  and that workers stop only for something outside the plan or anything paid; (3) a worker
  that finishes a step and is idle gets its next step the same day.
- **Watchers, not memory** (Kevin, 15 Dec 2026). On 14 Dec six finished design B parts sat green
  for about 14 hours because the manager's turn ended with nothing set to wake it. So the
  manager never ends a turn without a background PR watcher running: a script that polls open
  PRs every 5 minutes and exits (which wakes the manager) as soon as one turns CI green and
  mergeable, conflicts or fails. On waking, the manager acts on it, then relaunches the watcher
  before ending the turn. An hourly scheduled check-in into the manager session, when allowed,
  backs it up: it lists child sessions and answers anything waiting.
- **Keep a working container awake** (added 23 Dec 2026). A cloud session's container is suspended
  minutes after its turn ends if no background task of the session is open, and everything it was
  running stops, detached scripts too. A scheduled message does not count. It cost the limp review 6
  hours and S0.3 (#292) 8 h 40 min in one day. So every brief for a long job says: keep one
  background wait open until the job ends or fails, re-armed each time it runs out (2 hours at most).
  The manager checks this in the last events of every quiet worker at each heartbeat, not only
  whether the worker asked something.
- **Act on the recommendation; don't ask for free work** (Kevin, 18 Dec 2026: "why are u
  asking me instead of just doing what u reccomend"). Free work ($0) that changes no gate, rule,
  B0 or money is started on the manager's recommendation without asking Kevin first, and
  reported after. Kevin is still asked before any spending beyond the pre-authorized small runs,
  any change to a gate, rule or B0, rule 4, and anything that can't be undone. Put the go-ahead
  in each new worker's first brief: workers may not start new work on a manager message alone.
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

## Latest (23 Dec 2026)

- **Kevin's decisions**: larger formal tests (fcpa6 100,000, wide-T 22,000, strength 150,000 hands a
  table; thresholds unchanged, prospective only; `CLAUDE.md`, ground rules); the 2,048M repeat, cap $2; sessions on Opus 5.6; N1's gate chain.
- **The 2,048M repeat failed narrowly** (22 Dec, 20:16 to 20:28 UTC, about $0.30): +0.79 ± 0.33, z
  +2.40 against the 2.5 bar. Nearly all of the gain is at one table (stations). `experiments.md`.
- **Mark 3's 4,096M passed its fresh formal test** (23 Dec, about $0.60 of the $3 cap): +1.93 ± 0.39,
  repeat +1.55 ± 0.39, De fcpa6 +0.00 ± 1.27, wide-T +0.78 ± 3.52. **It is S1b's base candidate**, in
  place of R+. It is behind R+ against maniacs in all four readings (pooled -2.35 ± 0.68): reported to
  Kevin, doesn't block. Its search needs new leaf tables (R+'s took 4.35 h, about $10).
- **Spend about $66.9** of the $2,000 (the search test about $8.0).
- **The search test is done: S_off gains on R+** (23 Dec, cap $15; way (B) of
  `runs/s1b/searcher_check/PLAN.md`). Figures, checks and cost: `RESULTS_RPLUS.md` there. It goes forward
  only once LBR6 on S_off is read; S_fix is not chosen. A win among copies of R+ isn't proof against
  strong files with other card tables: a free lab test of that is running, its result comes separately.
- **Waiting for Kevin: the base file.** The plan's next two runs, leaf tables (proposed cap $10) and the
  exploiters ($17), are not launched. They are bought once, on the file he chooses, each with its own cap.
- **Still to add to the repo:** the search test's raw results and `read.json`, on Kevin's Mac and in the
  run's bucket (sha256 in `RESULTS_RPLUS.md`). R+'s leaf tables are deleted on 12 Jan 2027, as agreed.
- **The remedies screen reported** (#302, lab scale, $0; the manager recomputed its main figures from the
  raw reports). A pot-size raise in pots of three or more (MW) closes the limp hole by the registered
  rule: X3 +6.87 ± 0.58 to +2.10 ± 0.58; with L2's limps (L2W) +0.09 ± 0.55. It helps the no-limp tree
  too (SW, -2.55 ± 0.95). Open: whether it holds against raises of other sizes, a second hole in pots
  limped and then raised (isolation sizes, MI, cut it), and strength (nothing separates the arms at
  64M). Follow-ups at $0 run to about the night of 24 Dec.
- **The formal retest of Route L's 4,096M is dropped** by the design lane's rule (#299, section 8: not if
  the raise is the repair). Next would be a training of the repaired tree (about $12, more than $10, so a
  free check and an independent review first), only after those follow-ups and with Kevin's cap.
- **#302 stays a draft** until the manager says so: it changes engine sources that the search test's
  later configurations (`leaf`, `exploiters`) pin; they are made again when their file is known.
- **Waiting for Kevin** (22 Dec): four proposed gate changes (`GATE_PROPOSALS_2026-12-22.md`, none adopted).
- **The re-check** (`RECHECK_2026-12-22.md`), with an outside review: the architecture stands. The
  judged searcher ran a multiway setting later found defective, so the finished agent's strength is
  open; S_off is the baseline searcher from now on. Limp decision: L2 at full scale is held.
- **Running** (all $0): the limp review's lanes (#297 to #303), the search test's
  follow-up in the lab (other card tables), S0.3 (#292), L3's free check (#271), N1 (#305).
- The weekly usage limit ran out on 20 Dec and stopped every session for about 2.5 days: few workers
  at once, and usage is checked at every heartbeat.

## Earlier (18 Dec 2026, evening ET)

- **Kevin's decision (18 Dec 2026, evening ET)**: apply the AIVAT speed-up
  (`docs/research/runs/speed/aivat_lazy_groups.diff`, #291) to the frozen
  `engine/crates/arena/src/aivat.rs` now, on evidence that every output stays identical to the
  bit; a worker applies it and reruns the identity checks before merging. Pre-registrations
  written after it cite the new sha256; completed and running ones keep the old.
- **Merged today**: #291 (faster matches: `--aivat off`, 7 to 10 times faster plain matches),
  #289 (S0.4: the Li and Huang certificate holds at full depth but not for our depth-limited
  search, so it stays off; S1b's plan unchanged), #287 (N1's pre-registration and harness; its
  screen runs on), #290 (ABR6: the lab ranking passes, 3-player Leduc fails 3 of 5; the manager
  reads that as the S0.2 gate, so ABR6 does not join the exploiter condition until a registered
  fix passes), #293 (N0's 3-player Leduc sampling fix: no method reached the target; N0 stays
  at three of four, N1 needs no rerun; the manager recommends parking a different learner until
  the ladder reaches multiway games).
- **Weekly usage limit**: at its warning level until Tue 22 Dec 18:00 UTC. The spot bank (S0.3,
  #292) and N1 are paused until then; both had been sleep-polling every 10 minutes in one long
  turn, so workers are told to wait in the background instead. The ABR6 fix starts then in a
  fresh session (the old worker wouldn't start it on a manager message).
- **Seed clash**: S0.3's allocation overlapped S0.4's (both took 1,300,831 onward from the same
  main; both used 1,300,831 to 1,300,836). S0.4 merged first, so S0.3 moves to a fresh block and
  reruns its training, harvests and stage 1; the registry test stays as is. New briefs assign
  each worker its seed block.

## Earlier (18 Dec 2026)

- **Route L's exploiter gap explained** (#282, $0): limping itself, not merging. Lab trees with
  merged limps (M) and with every limp unmerged (E) both give LBR6 about +7.3 bb/100 more than
  the small-blind-only tree (S) in flops of three or more (z +12.6 and +13.0); M minus E -0.18 ±
  0.59. 98% of it is in unraised limped pots, which `Limp::Merged` never merges; limping trees
  see 3+ player flops in 16% of hands against 4%; LBR6 in the big blind takes most of it; more
  training does not remove it. Unmerging would not fix it. Open for Kevin, after the remedies
  below: whether limps outside the small blind stay, and whether to pay for a full-scale LBR6 by
  line on L4096 and R+.
- **Limp remedies at lab scale** (#284, running, $0, the same worker): does limping make the
  lab trees stronger at the tuning tables, two or three restricted limp rules (strength and
  LBR6 by line), and search in limped multiway pots if feasible.
- **AIVAT for limp menus** (#283, $0): the control (S) and `limp: merged` (M) pass every rule;
  `limp: everyone` (E) fails one (E-X2r, z +3.39). Recommendation for Kevin, held until the
  limps decision: extend AIVAT's scope to lab blueprints with `limp: merged`; a real-file check
  (sized in `runs/variance/limps/README.md`, section 8) before any gate on a real merged-limp
  file decides on it. Also found: in the lab a match with AIVAT takes 7 to 9 times as long as
  without it, so per unit of precision it cost 3.6 to 4.3 times the plain figure's CPU; the
  first AIVAT-decided run times it on and off, and plain-figure matches may be paying for AIVAT
  they don't use (`--aivat off`). Not measured on real files yet.
- **N0** (#285, $0): 2-player Kuhn passes (Addendum 7, the uniform-magnet arm read at 8L); three
  of four games pass. 3-player Leduc fails with no bug: sampled self-play learns rarely reached
  sets too slowly. A new worker develops a sampling fix (`claude/n0-leduc3p-sampling`, about 2
  days, $0).
- **Kevin's decisions (18 Dec 2026)**: the L3 change detector firing on stable bots (3.6% of
  FC-T's streams) is recorded as a finding, not a stop (17 Dec); the neural ladder moves on to
  N1 with N0 read at three of four games, 3-player Leduc's fix continuing in parallel, and N1
  rerun if that fix changes arm (a) for two-player games.
- **Running** (all $0): L3 FC-B (#271, 13 of 28 sessions on 18 Dec), limp remedies (#284), the
  3-player Leduc sampling fix, N1 (`claude/n1-heads-up-short-stacks`).
- **Spend unchanged at about $58** of the $2,000.

## Earlier (17 Dec 2026)

- **Route L ended at 4,096M by M4** (17 Dec, training done 11:30 UTC, the machine deleted 11:47,
  about **$10.57** of $180): merged limps ahead of Mark 3 at matched iterations (x4 +4.61 ±
  0.45) and L4096 +7.52 ± 0.71 over R+ at the tables, but both exploiter conditions fail
  (fcpa6 De +9.27 ± 3.38, wide-T +11.89 ± 8.64 against R+) and g0 is +0.18 ± 0.47.
  `experiments.md`, "S1b Route L: A0 and the training run". By the plan: L4096 kept and
  reported, no BR6, A1 to Kevin as the fallback; what comes next is Kevin's decision. The final
  run (final reading and leaf build, #278 and #280) is built and reviewed but has no F to read
  under the plan; its cap question waits on that decision.
- **Spend about $58** of the $2,000 (A0 $0.45, Route L $10.57).

- **Route L's free check passed** (16 Dec 2026, 23:24 UTC, under `free_check/plan.json`'s
  amendment 5, Kevin's decision (c1)); the prep merged as #261.
- **Decision 4 (Kevin, 17 Dec 2026): the per-dollar part of the curve rule is kept**, the plan's
  default: Route L runs `route-l.json` with `BUDGET_USD=180`.
- **A0 done** (17 Dec 2026, 05:49 to 06:07 UTC, one c4a-highcpu-64 Spot machine in
  us-central1-a, no preemption): 2,460 shards, no failed attempt, no warning; **about $0.45** of
  its $4.80 cap. The job's end line: "2,048M: a candidate pending a repeat" (the figures are not
  read here yet). R+'s sha256 checked (`0b20bc0bfff9...`); M2048 `858274c15eaf...`, M4096
  `6941478ef58a...`. Its 7,390 result files are 3.9 GB in the bucket, not the brief's "tens of
  MB": the 60 `s1b-bp2-r-*.rows` files (3.7 GB) are the exploiter rows Route L pairs deal by
  deal. With Kevin's OK the Mac got everything else (7,328 files, 160 MB, `~/s1b-bp2/a0/`); the
  rows stay in the bucket. Its service account has no delete role; the Mac's `recover` loop
  deleted the machine, and `leftovers` then listed only the bucket.
- **Route L launched** (17 Dec 2026, about 07:02 UTC, from Kevin's Mac; auto mode would not let
  the manager start a $180 run, so Kevin pasted the launch). c4a-highmem-64 Spot in
  us-central1-a, $2.3621 an hour, cap $180 (about 76 hours). Training from about 07:11 UTC; at
  49M iterations 294,000 a second, 24.8 GB resident, the first checkpoint saved in 105 s and
  uploaded in 642 s. The 30-minute calibration's line is to be read.
- At launch: Mark 3's three files in the bucket at their sizes; Mark 3's checkpoints in the
  bucket are two of 30 Nov 2026 (`00000012` and `00000013`, 8.78 GB each), so A1's 4,096M
  checkpoint is still not verified. `~/phase8/six-lean-1` on the Mac is empty now (on 15 Dec it
  held the 1,024M file); the Mac had 1.1 to 1.9 GB free.
- **Spend about $47.35** of the $2,000, plus Route L while it runs. Caps approved and not yet
  spent: Route L $180 (running), the next run (final reading and leaf tables) $30.

## Earlier (15 Dec 2026)

- **Route L approved** (Kevin, 15 Dec 2026): `six-lean` with merged limps, k200, at full scale
  (PLAN.md, #237). Limps go on the tree, merged. Caps: **$180** for training (the plan's stop
  rules apply; expected stop about $60 at 16,384M; early stop about $16 if merged limps are
  shown worse at 4,096M) and **$30** for the final reading and the leaf tables. A0 was to run
  on Kevin's Mac ($0 cloud), but the Mac has about 1 GB free and only Mark 3's 1,024M file, so
  **A0 runs on a cloud machine** (decision 3's default: c4a-highcpu-64, about 1.5 hours, about
  $2.3, **cap $4.80**, a small run; `route_l/LAUNCH.md` steps 2 to 6, the Mac path its
  appendix). Launch only after the $0 prep (PLAN.md section 11, the free check passing) and the
  independent fresh-session review are done and answered.
- **Storage after Route L** (outside the caps): the bucket keeps two 88 GB checkpoints and five
  or six 14.7 GB stage files, about 250 to 265 GB, about $5 a month. The stage files are the next
  run's input; the checkpoints are decided 30 days after Route L ends (the date goes here then),
  as the judged run's tables were.
- Route L's free check (Kevin, 15 Dec 2026): to launch sooner, its training may run on the
  cloud as a paid run (his explicit waiver of safeguard 2's "$0" for this check only; the
  check's content, seeds, pins and pre-registered readings are unchanged). The cap goes to
  him before launch.
- Kept tables from the judged run (119.1 GB): Kevin agreed on 15 Dec to let them go; they are
  deleted on 12 Jan 2027 as scheduled.
- Route L's free check, training on the cloud (15 Dec, path P32, two c4a-highcpu-32 Spot, caps
  $4.80 and $3.20): both arms reached 1,024M with no restart; Vlm about $1.06, C about $0.72,
  plus about $0.45 to read the stage files out. **Spend about $46.90** of the $2,000.
- Caps approved and not yet spent: Route L $180, the next run $30, A0 $4.80 (a small run).

## Earlier (13 Dec 2026)

- **r0_search judged run done and read once** (S1b.0 (b) on R0-P; `experiments.md`, 13 Dec
  entry; `runs/s1b/r0_search/judged_results/`): G = S - R+ +8.72 +/- 1.23, H = S - B0 -5.91 +/-
  1.55, **falls short** of +1.5; f 0.65 [0.43, 1.01]; S_pf adds nothing (-0.75 +/- 0.56);
  stations is the big loss (H -51.3, mostly R+'s own -57.6). Complete: 3,851 of 3,851 shards,
  30,000 hands at every table. Nothing promoted.
- **Caps and costs**: Kevin's cap $26 (10 Dec). Build $9.85 against $8.40 (over by $1.45: the
  stopped machine's disk billed 17 h; GCE's time limit does not stop disk charges). Recovery
  $0.05 against $0.50 (Kevin's OK, 12 Dec; two helper VMs read the build's last four files and
  its preflop `.err` off the stopped disk; then the VM, disk and the SSH key in project metadata
  removed). Play $11.18 against $15.80 ($26 minus $9.90, rounded down). Judged run about $21.08.
- **Spend so far about $44.67** of the $2,000 (about $23.59 before the judged run, pilot
  included). List-price estimates; billing lags.
- **#246 merged** (12 Dec): uploads each file once, small results first; the build run had
  uploaded the 117.8 GB leaf twice and missed its deadline.
- **Kept tables** (119.1 GB) are in the bucket until 12 Jan 2027, then deleted unless (b) on R0-P
  is approved (Kevin's call). The bucket holds about 255 GB, about $5.10 a month.
- **Kevin's decisions 10 to 12 Dec**: the judged run at 30,000 hands, cap $26, route B; the
  build run's Spot price kept at $1.4459; the recovery plan and its $0.50 cap.
- **In flight**: design B (#241 game design, #242 interfaces for ten parallel parts, #245 its
  review; merge after #242's fixes, then start the ten part-workers); the crossover ladder
  (#240, runs at $0, synthesis awaited before any paid cap goes to Kevin); L3 (#239 design
  review, #244 opponent adaptation on S_pf, free check). The lab key went to the L3 worker by
  send_message only, with Kevin's OK (never in the repo).
- **Mac**: Kevin's Mac has not reconnected to this session since the worker restart.

## Earlier (10 Dec 2026)

- **Budget**: Kevin raised the project budget from $100 to $2,000 (10 Dec); each paid run's cap
  still goes to him, with the four safeguards. Spend so far about $23.59 (the r0_search pilot
  $1.87 on 9 Dec, cap $4.80).
- **Merged since 7 Dec**: #221 to #227, #229 (S1b launch prep: q, j, r, s approved by Kevin
  8 Dec, t declined), #231 (r0_search seeds moved to 1,301,821 to 1,301,845), #233 (option B:
  Pass, S_pf +0.92 +/- 0.34 pooled; S_pf carried forward as the (b) searcher).
- **Kevin's decisions**: 8 Dec j, r, s; 9 Dec S_pf adopted with p1, p3, p5 at their current
  settings (P1l not adopted).
- **Held**: #228 (S1b engine part) and #230 (S_pf trade-offs) wait for the r0_search pin-test fix.
- **Next**: r0_search judged run (priced from the pilot, Kevin's cap); a stronger-blueprint plan
  in parallel. The lab_n key went to workers by send_message only, with Kevin's OK (never in
  the repo).
- **Reminders**: the 4-hourly check-in and the 19 Dec cloud-quota reminder were deleted 9 Dec so
  Kevin's Mac could attach (Remote Control). Kevin's cloud quota (C4A 96 in us-central1, all
  regions 104) was refused 5 Dec; worth retrying.

## Earlier (7 Dec 2026, 03:45 UTC)

- **E1b done** (PR #219, $0): the no-pruning bank for S1b.0's case-B comparisons. Proposed counts
  (Kevin to confirm with the S1b note): LBR6-wide-T 6,000 deals, 3 runs an arm (10 at sigma's
  upper end). Worker archived.
- **Limps Stage 2 done** (PR #220, $0): (c) inconclusive (M minus S +0.75 +/- 0.78), (b) k5 can't
  tell; nothing changes. Kevin's list: `runs/phase8b/s1a/limps_approx/results/stage2/kevin_list.md`.
  Worker archived.
- **S1b worker**: S_pf T at 106/140 (21:37 UTC 6 Dec), stations shards rerun one at a time after
  memory kills (seeded, results unchanged); decision note about 07:00 to 08:00 UTC 7 Dec. With it:
  (b)'s selection rule and Te, E1b's counts, limps list.
- **Usage**: Kevin allows up to 95% of the weekly Claude allowance (6 Dec). 83% at 15:09 UTC 6 Dec;
  resets Tue 8 Dec 1 pm ET. Helpers stop at 93%.

## Now (3 Dec 2026, 20:35 UTC)

- **Priority (Kevin, 3 Dec):** the strategy engine. Camera, OCR and image-recognition work is
  suspended and preserved (ROADMAP.md top, CAPTURE_REQUIREMENTS.md banner, CLAUDE.md "Reader
  work"). Draft PRs #156 and #164 hold the last camera work, unmerged; both camera workers
  archived.
- **S1a repair screen done** (3 Dec, 19:34 UTC; $1.17 of $9.50; 76/76 steps, 0 restarts; machine
  deleted, bucket kept). N +21.79 tables, LBR6 -13.4; L screened out; P tables -0.41, LBR6 -11.0
  (safeguard 1 flags); NP +21.15, LBR6 -23.8. Mark 3 sha matches. Write-up: the repair-screen
  worker (session_01UoYu8qN2EdEWSJmho21SHu).
- **Kevin's decision (3 Dec): Option A, N plus P into S1b**, robustness over marginal gains on
  practice opponents. Conditions: P ablated on its own; every opponent type reported
  separately; all available exploiters; fresh-seed repeats; the 2.5 SE bar kept; any
  opponent-specific regression over 2 bb/100 investigated; P not promoted permanently unless
  its robustness gain justifies its cost. "Proceed with S1b."
- **Small paid runs (Kevin, 3 Dec, approved wording in CLAUDE.md):** $5 or less and within
  3 h are pre-authorized within the $100; short plan; dry run only for new or changed
  pipelines; report result and cost after; no subdividing.
- **Spend against the budget ($100 until 10 Dec, now $2,000; from 2 Dec):** variance $0.61, k200 bench $0.42, S1a screen
  $1.17, BR6 on Mark 3 $3.32 (4 Dec, cap $4.80), menu and bucket job on Mark 3 $2.56 (4 Dec),
  (b)'s cloud tries $0.24 (s1b-b-lab-n, refused at equivalence: VM Python 3.11) and $2.65
  (s1b-b-lab-n-2, equivalence passed, stopped at 111.6 GB of 128 GB: rayon pools and malloc
  arenas, 190 to 250 GB projected) and $6.54 (s1b-b-lab-n-3, c4a-highmem-64, cap $6.95
  reached 5 Dec 03:27 UTC after 60 of 252 shards, about 3x slow from rayon contention; the
  other 192 run in the S4/S5 worker's container at $0). (b) total $9.43 of the $9.84 Kevin
  approved; 5 Dec 06:40 UTC Kevin approved a fourth run (remaining 192 shards, one rayon thread
  per shard, cap $10.00), so (b)'s approved total is about $19.43. Then about $4.21 (s1b-b-lab-n-4, c4a-standard-64 Spot, cap $5.34: 188 of 188 shards, trainer exit 0, 0 restarts, done 5 Dec 17:47 UTC; results downloaded, machine and disk deleted 6 Dec). (b) cloud total about $13.64 of $19.43. Total about $21.72; left about $78.28. Nothing running. (b) merged and read 6 Dec (PR #218). Keep lab_n (lab_n.bps, .leaf): it can't be rebuilt bit for bit (4-thread training), and its durable copies are Kevin's Mac and the encrypted branch s1b-b-lab-n-files; keep both until S1b is closed. k10 rebuilds bit for bit and can go. Bucket
  storage about $2.69/month, outside these figures (125 GiB, 5 Dec: six-lean-1 70.6 GB,
  hu-phase7-512m 22.8, hu-blueprint-1 20.3, p9-data 13.6, the rest about 8; all kept, review
  if it passes about $10/month or when Phase 9 ends). Quota request (C4A 96, all regions 104)
  rejected 5 Dec; not blocking, every planned run fits one 64-CPU machine; retry about
  19 Dec.
- **5 Dec (manager):** Kevin's Mac run of R0-P against B0: -18.3 +- 2.5 training (3 Dec
  -19.4), held-out -14.9 +- 3.5; S1b.0 goes to Kevin as a decision note after S_pf is read.
  3(b) menus Q_re and Q_op fail (tables -6.8, -7.3); t1 and the B16/B32 calibration run at $0.
  3(a) preflop search passes (preflop over fcpa 85.0 to 28.5, tables +0.4 +- 0.3); S_pf
  registered (#209, amended #212), option A at $0; option B ($16) to Kevin only if A passes.
  C (f16 leaf values) passed the no-worse bar (#211). The lab_n key went to the S1b worker for
  S_pf's runs.
- **Menu and bucket job on Mark 3 (4 Dec, done, $2.56):** 300 spots (t2, r3, r2 100 each),
  complete, Mark 3 sha matches, 712 artifacts on Kevin's Mac (`~/s1b-menu/results`, sha256.txt),
  machine deleted, only the bucket left. Menu error 0.121 +- 0.027 bb/100; bucket error
  0.259 +- 0.064 bb/100, under the fixed bar of 1, so (d)(ii) is not built. Both measure turn and
  river only. LBR6-wide-T against Mark 3 +320.3 +- 17.5 bb/100 (2,000 deals). Write-up: the S1b
  worker. Tool bug found: `artifacts --download` re-fetches every .jsonl (not only stages.jsonl)
  and starts gcloud once a file; `gcloud storage cp --no-clobber` on the prefix took seconds.
- **Kevin, 4 Dec (about 05:15 UTC):** (b)'s judged runs move to a rented c4a-highcpu-64, about
  $5, starting now rather than after Tuesday. The S4/S5 worker (session_01UoYu8sR7a3M5MM3D3nFdXg)
  writes CLOUD.md and LAUNCH.md, with a dry run and a one-shard equivalence check; over $5 or
  3 h comes back to Kevin. Also approved: a free Mac run of R0-P (Mark 3 + N) against B0 on the
  tables, brief by the S1b worker (runs/s1b/mac_r0p/MAC.md).
- **4 Dec, overnight (manager):** C leaf-load pilot passed, C's judged check goes ($0, N_V 600,
  N_L 1,000); B's check stops at the rule (N_V 17,040 over the 2,400 cap, 11% power), no spend,
  B counts as over 2 bb/100 (#200). (b)'s cloud digest leaves out LBR6's by_size value and
  over_fcpa sums (summation order, 6e-15 relative); fixed-order sum is a later engine fix.
  (b)'s lab files go to the Mac encrypted on a temporary branch if Kevin agrees (repo is public;
  releases refused from this session type). Limps Stage 2 paused to Tue 8 Dec: idle containers
  are reclaimed before M' checkpoints.
- **Usage mode (Kevin, 4 Dec, "sure"):** workers report once when done and otherwise stay quiet;
  manager check-ins every 12 h; the no-pruning bank worker paused until Tuesday's reset.
- **BR6 on Mark 3 (4 Dec, done 01:09 UTC):** purified minus Mark 3 +254.04 +- 1.23 bb/100
  (z +206), BR6 against Mark 3 about +5. K5 fails: P is REFER (not permanent). Taken to Kevin
  with the recommendation to drop P from S1b's default; S1b worker writing the entry (#188).
- **Kevin, 4 Dec (on P and L):** before discarding L and P for good, assess whether their ideas
  are worth salvaging; verify that N doesn't break real all-ins or the bot's own shoves; cheap
  experiments and existing data first, only on a compelling evidence-backed case; discard if
  unlikely to matter against other priorities; no sunk-cost work. Manager's reading: P is off
  S1b's default (K5 failed), S1b goes on with Mark 3 + N; salvage worker
  session_01UoYu8odz7rjq5oThji7jDs ($0) reports N's check and a verdict on L and P
  (`runs/phase8b/s1a/SALVAGE.md`). A salvaged idea re-enters only through the screen and gates.
- **Salvage verdict (4 Dec, #192, $0):** N verified (real all-ins still read as all-in; the bot's
  own play unchanged, 234 shoves bit for bit). One misread found and fixed as an opt-in rule,
  near-all-in (a committing raise above the menu's largest other raise reads as all-in; 9 of
  13,603 raises change). Manager's decision: frozen anchors unchanged; agents built from now
  (C first) use never-all-in+near-all-in, left out together in N's leave-one-out. L discarded
  (its sound idea is search's). P discarded, thresholding included (real mixing, not noise;
  noise-targeted needs reach data the file lacks).
- **Kevin approved S1b's amendment (3 Dec, #167):** P's keep/drop/refer rule, per-table reports,
  investigations over -2, repeats, 2.5 SE unchanged; anchor R0; Te fcpa6 10, wide-T and wide-H
  20, plus the equal-budget reading; about $9 to $25 added to S1b. ABR6 joins D if checked.
- **Manager decisions on #162 (3 Dec):** lab bank files not kept (regenerable at $0); no-pruning
  bank E1b running (#169); wide-T 6,000 deals a run at the 20 margin for new plans.
- **S1b worker** (session_01UoYu8os2waDcRhif69JwNX, xhigh): readiness map, the conditions as a
  gate amendment, the unblocked $0 steps; paid steps come back as plans.
- **Limps - 2** (session_01UoYu8qRX5Qi8RUvzKfYLGV, $0): P1 material (repeat z 3.30), about +3
  bb/100 in limped pots, stations the biggest share. Full Stage 1 plus a Stage 2 plan ($0,
  12 to 15 container-hours) due about 01:00 to 02:00 UTC 4 Dec; Stage 2 waits for approval.
- **Waiting on Kevin:** #162 (S0 E1/E2 lab bank, three items). Cloud quota resubmit on 5 Dec
  (trigger set).
- **Authorization:** AUTHORIZATION.md stays not operative; the manager's position is recorded
  there as stable. Kevin asked not to reopen it; raise only if a requested task depends on it.

## Earlier (2 Dec 2026, evening)

- **Plan:** `ROADMAP.md`, approved by Kevin 2 Dec with $100; each paid run's cap still goes to
  him. Order: S0-min, S1a (repair Mark 3, $0), S1b.0 (cheap comparisons), S1b (first paid run).
  Kevin's pace expectation: a strong six-max bot with search in weeks, not months; say plainly
  when something pushes it out.
- **Kevin's decisions, 2 Dec** (ROADMAP S0.1 "AIVAT approved" and section 13):
  - AIVAT decides six-max gates for blueprint agents in the validated configurations; frozen
    estimator (sha256s in `runs/variance/README.md` section 4), plain figure beside it,
    savings measured (`runs/variance/SAVINGS.md`), other agents validated first.
  - Dense layout with the full average: adopted on four conditions (equivalence, BR6 and
    LBR6-wide-T, memory headroom, resume bit for bit); k200 speed bench approved at $1 cap.
    No other paid run.
  - Limps: off; A, B or D not chosen until the limp-alternatives study reports.
  - New rule: storage, averaging, compression, serialization changes pass BR6 and LBR6-wide-T
    (CLAUDE.md).
- **Done 2 Dec:** Slumbot passed (+12.5 ± 8.4); Phase 9 Stage 1 O1 passed ($21.41; Stages 2, 3
  paused); variance validation passed ($0.61); merged #130 to #139, #141 to #143 (#143 the
  two-player preflop search, part (c)); #144 to #146. The k200 dense bench ran ($0.42): 1.92
  times the index on training alone to 64M, falling by segment; peak 29.1 GB; 35 GB saves take
  41 to 45 s (`BENCH_RESULT.md`). Its bucket folder was deleted (Kevin, 3 Dec).
- **Workers:**
  - Phase 8b - 1 (S1a worker): item 3, the dense full-average conditions (D training, then
    BR6 and LBR6-wide-T against the free check's runs; branch `claude/s1a-dense-full-average`),
    then the $1 bench brief (not launched), then #29 range floors.
  - S1a limps (session_01UoYu8qqqojaFKPyA68ksDJ): cheaper limp routes and the EV lost, $0,
    pre-registered, lab arms S, L, F, M, P; Mac brief
    `MAC_LIMPS.md` (about 3 to 4 Mac hours, one 1-hour lab training there).
  - S0 - 2: #140, the Mac brief for Mark 3 (loss split, spot bank, LBR6), rewritten as plain
    Terminal steps; merge when green, then walk Kevin through it.
  - S0 - 1: idle until the S0-min training smoke test is ready (after S1a's layout).
- **Kevin's Mac:** no Claude Code there (`claude` not found); briefs are plain Terminal steps,
  every command starting `cd ~/pokerscribe && `. 18 GB free disk after cleanup (2 Dec); Mark 3
  at `~/phase8/six-lean-1/strategy-1024000000.bps`. Results come back as zips.
- **Known flake:** cfr `four_threads_converge_on_leduc` (ES linear pruning 2.82e-2 against
  2.5e-2). Cause: at threshold -10,000 with linear weighting ending at 400k, Leduc freezes out
  in 2 to 3% of seeds; no fixed threshold that prunes avoids it. Cause (found 3 Dec, $0): the
  threshold sits inside the regret noise of actions the equilibrium plays, so they freeze;
  not stale averages. Fix: importance-weighted pruning (mode 2: unpruned traversals weight the
  would-be-pruned regrets by 1/(1-p)), off by default; 200 seeds max 1.50e-2, none over. The
  Phase 8b worker's cfr PR adds it. Until it merges, re-run the failed job once.
- **For S1a training:** the trainer has the same pruning code. At lab scale it hardly fires; a
  late-run turn freeze is a tail risk at 1,024M and beyond. Kevin decides before the paid run
  whether to train with importance-weighted pruning; a $0 lab A/B (a threshold that fires, BR6
  on both) comes first.
- **Kevin's decisions, 3 Dec:**
  - #94 (sequential gates) adopted, prospectively, compatible with EVALUATION.md: deal-level
    looks for fixed files (case A), run-level looks for training methods (case B), not stacked
    uncorrected. Applied in rule 1, `CLAUDE.md` and ROADMAP 2.1, with the optional non-binding
    futility stop (z < 0 at looks 2 and 3; Kevin, 3 Dec). Merged 3 Dec (#94).
  - #119: the latency tools kept, the 10 s gate removed for research; speed is reported for
    every major version. Merged 3 Dec (#119).
  - #117 closed: rule 4 stays, and AUTHORIZATION.md is built on it.
  - Limps: full limp support stays off for the next major training run (#153 merged). Not a
    finding that limps have no value (#153 confounds benefit with a bigger tree's
    undertraining). Limps - 2 (session_01UoYu8qRX5Qi8RUvzKfYLGV, `claude/limps-approx`, $0)
    researches cheap approximate limp handling; every comparison reports overall, limped and
    unlimped hands, weak opponents, exploiters, training-seed variance, memory, CPU-hours and
    strength per dollar, under EVALUATION.md. No permanent decision before MAC_LIMPS.md runs.
  - Priorities: strength, strength per dollar, statistical reliability, resistance to
    exploitation, computational efficiency, simplicity.
  - Camera: one plan, `CAPTURE_REQUIREMENTS.md` (R1 to R16), consolidated in #155 (merged);
    `CAMERA.md` is a pointer. Next: simulator blur and S3 (#156, Camera - 1); the first iPhone
    run waits on Kevin's Mac and phone.
  - S1a repair screen approved (Kevin, 3 Dec): never_all_in, last_node and purification on
    Mark 3, each alone and together, a screen only; run on the cloud. Worker S1a - repair screen
    (session_01UoYu8qN2EdEWSJmho21SHu) writes the plan, the free check and the cost; the cap
    goes to Kevin before launch.
  - Pruning: **none in S1b** (Kevin, 3 Dec; T29, ROADMAP section 13 item 30). The audit (#158,
    `runs/phase8b/cfr_pruning/AUDIT.md`): about 2% saved at -3M on a stop-rule-length run; the
    larger savings at higher lines lost on BR6 in the one lab screen.
  - Statistics: EVALUATION.md is proposed (#151), and the lab reference bank E1 is running
    (S0 - 2).
- **Waiting on Kevin:** GTO Wizard Benchmark parked. Cloud quota: asked 3 Dec for C4A 128
  (us-central1) and 144 all regions; declined (new billing history, wait 48 h). Remind him once,
  Saturday 5 Dec evening, to resubmit at C4A 96 / 104 all regions. Until then, one 64-core
  machine at a time.
- **Rule 4 stands.** Reader bugs wait for Kevin's saved reads.

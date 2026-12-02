# S1a: the memory layout's cloud no-worse run, the plan, and its free check (2 Dec 2026)

For Manager Fred. ROADMAP 4.1 item 4 and its gate row (PR #118's `docs/research/ROADMAP.md`,
section 3: "`six-lean` trained in the new layout to Mark 3's iterations against Mark 3"). **Not
launched; nothing paid.** The run waits for Kevin's approval of #118 and of its cap ($10,
proposed in ROADMAP 4.1). Everything here is a proposal until then.

**The free check changed the plan.** The schedule first written (snapshots from 320M, every
64M) failed the free check's stop rule at lab scale: LBR6 won +5.0 ± 1.8 bb/100 more against
its image than against the index file (two seeds, z +2.78; a second index run, the control,
+0.6 ± 1.7), systematic though neither seed's reading reached the declared z +2.5. The
snapshots must reach back into the start of the run. The plan below takes them from 64M, every
64M (16 snapshots), the schedule a rule declared before the confirmation chose: on fresh deals
LBR6 won +0.6 ± 2.5 more against its image than against the control. "The free check", below.

## What is judged, and by what bar

Pluribus's memory layout (PR #132, `training.dense`) trains exactly as the index does where the
algorithm is unchanged (proved bit for bit). What it changes is the strategy after the flop: the
mean of snapshots of the current strategy instead of the full average. That is a change to
play, so it is judged on Kevin's no-worse bar for efficiency changes (CLAUDE.md, 29 Nov 2026),
never as a claim of strength: in paired play against the previous version, x - 2.5 SE > -2.0
bb/100; LBR doesn't win more against it (paired); the result repeats on fresh seeds. ROADMAP
adds the seven training tables, paired, on the same bar.

## The run

Two `tools/cloud` runs on c4a-highcpu-64 Spot, as Phase 8's were (`runs/phase8/cloud.env.example`
settings, Hyperdisk Balanced at 1,000 MiB/s, `PREEMPTION_NOTICE_SECONDS=120`, with a 250 GB
disk: `cloud-dense.env.example` next to this file).

1. **Training, `s1a-dense-1`** (no new code): `trainer-dense.json` next to this file, which is
   `runs/phase8/trainer.json` (Mark 3's own: seed 1, 64 threads, linear every 7M to 280M,
   pruning from 140M at -3M with 0.95, floor -3.1M, huge pages on, stages from 16M doubling)
   with `"dense": {"first_snapshot": 64000000, "snapshot_every": 64000000}` and `until`
   1,024M. Its file `strategy-1024000000.bps` is the candidate C. Only the layout differs from
   Mark 3's run.
2. **Measurement, `s1a-dense-1-checks`**: `tools/phase8_checks/job.py` with a new kind,
   `layout` (to build, $0, below), on C against Mark 3 (the `six-lean-1` run's
   `strategy-1024000000.bps`, sha256 `0b20bc0b...7445`, 5,881,958,696 bytes, checked before
   anything is measured), both put on the machine by `REUSE_ARTIFACTS`.

### F and E: snapshots from 64M, every 64M (16 snapshots)

- **Reach back to the start.** The free check's lab run (the cloud's spec scaled by 1/16) took
  a snapshot every 2M, so any schedule could be read from it. On the same deals, LBR6's excess
  over the index file fell from +33.6 bb/100 with one snapshot (the current strategy) to +9.1
  with 5 and +4.0 with 12 starting after the discounting (the first plan's image), then to
  about +1 with 16 from 4M and about 0 with 32 from 2M. More snapshots over the same late span
  did not help (24 from 18M against 12 from 20M: -0.06 ± 1.24); starting early did (32 from
  2M against 24 from 18M: -4.23 ± 1.39, z -3.04). Why is not tested; a guess: late in the run,
  pruning keeps the current strategy at rarely reached sets nearly fixed from one snapshot to
  the next, so late snapshots repeat each other, and only the early ones (before pruning,
  during the discounting) mix them, as the full average does.
- **The rule chose 64M.** Two schedules matching cloud ones were declared before their reading
  (`free_check/declared2.md`): F = E = 4M in the lab (64M here, 16 snapshots) and F = E = 8M
  (128M here, 8 snapshots), with the rule "the cheapest whose reading on fresh deals has LBR6
  winning at most as much against it as against the control, within one SE". On the fresh
  deals F = E = 8M read +3.66 ± 2.55 and fails; F = E = 4M read +0.61 ± 2.53 and passes. Both
  seeds pooled: +1.1 ± 1.8 against the control, -3.3 ± 1.0 against the first plan's image.
- **Pluribus agrees.** It began snapshots 800 minutes into an 8-day run (7%) and took one every
  200 minutes, about 54. This schedule begins at 6.25% of the run; 16 snapshots. (The first
  plan read Pluribus's ratios against its discounting phase; its start as a share of the run
  is the reading the free check supports.)
- **The cost of each**: a stop of about 45 s (a checkpoint save of 11.88 GB, about 23 s; the
  snapshot's export and its write of 5.9 GB), so 16 cost about 12 minutes ($0.31); 94 GB of
  disk and of bucket. Each later stage averages the snapshots before it, reading them back: 26
  files, 153 GB over the run's seven stages, about 2.5 minutes at the disk's 1,000 MiB/s.
- **If a safer one is wanted**: F = E = 32M (32 snapshots, the lab's best, LBR6 level with the
  control) costs 94 GB more disk and bucket and 12 minutes more of stops (about $0.35), the
  disk at 350 GB as Phase 8's. Not proposed: the rule chose 64M, and its residual (+1.1 ± 1.8)
  is within the noise.

### The comparison, paired, against Mark 3 at equal iterations

| Condition | How | Size, seeds | Rule |
| --- | --- | --- | --- |
| Arena (judged) | `blueprint table-match`: C at one seat among five Mark 3, duplicate, shared randomness, all-in equity (the plain figure; AIVAT beside, ROADMAP 2.1) | 1,000,000 deals; seed 1,301,101; repeat 1,301,151 | x - 2.5 SE > -2.0 in the run and in the repeat |
| LBR6 (judged) | `lbr6 --settings fcpa6` against C and against Mark 3 on the same deals (LBR6's preflop played by the file it faces); Δ = what LBR6 wins against C minus against Mark 3, paired by deal, on A6 (all-in equity beside) | 100,000 deals a file; seed 1,301,102; repeat 1,301,152 | fails if Δ ≥ +2.5 SE(Δ) in the run or the repeat (the wording of the A3 and f16 checks) |
| The seven training tables (judged) | `tools/compare.py blueprint:C --base blueprint:Mark3`, each table on its own seed (its own decks), "replayed 6 times", pooled | 150,000 hands a table; seeds 1,301,110 to 1,301,116; repeat 1,301,160 to 1,301,166 | pooled x - 2.5 SE > -2.0 in the run and in the repeat |
| LBR6-wide-T (reported) | as LBR6, setting `wide-t` (off-menu sizes, the training grid) | 20,000 deals a file; seed 1,301,103 | reported |
| BR6 (reported) | `blueprint respond --seat 0 --iterations 3,200M` against each file, valued on 1M hands (both files share one abstract game, so the values compare) | seeds 1,301,104 (training), 1,301,105 (value) | reported |

C passes if every judged condition passes and repeats. The seeds are the registry's
(`docs/research/seeds.json`: `s1a-layout-gate`, `s1a-layout-gate-repeat`), checked by
`tools/seeds.py check`.

**Power.** Sized from the free check's paired spreads (sd a deal or a hand, below).

- Arena: sd about 260 bb/100 a deal in the lab, about 300 in Phase 8: 1M deals give an SE of
  0.26 to 0.3, so C passes at a true edge above about -1.25, and with near certainty if it is
  as good as Mark 3.
- LBR6: the paired sd is about 360 a deal, so 100,000 deals give SE(Δ) about 1.14 and the rule
  fails at a reading of +2.85. At a true Δ of 0 a reading fails with chance 0.6%; at the
  lab's residual for this schedule (+1.1 against the control, if it carries over to k200)
  with chance 6%, so about 12% that the run or the repeat fails. The first plan's schedule
  (+5 in the lab) would have failed nearly surely.
- Tables: the paired sd is about 490 bb/100 a hand (the seven pooled), so 150,000 hands a
  table (1.05M pooled) give an SE of 0.48: C passes when the pooled reading is above about
  -0.8, and a C as good as Mark 3 passes a reading with chance 95% (90% the run and the
  repeat). 6,000 a table, the lab's size, would not have the power.

**What x includes.** C and Mark 3 are two training runs on 64 threads, which never repeat
exactly, so x holds the layout's effect plus the run-to-run difference between two trainings of
the same spec. The free check measured that difference with a second index run of the lab spec
(A, against the first, I): in the arena -0.50 ± 0.40 bb/100 (400,000 deals), and LBR6 won +0.6
± 1.7 more against A than against I (two seeds). Both within the noise.

### Cost (estimate)

| Part | Time | Cost at $1.53 an hour |
| --- | ---: | ---: |
| Training run: boot, build, tables (0.35 h); 1,024M iterations (Mark 3's run took 1.03 h of training; the k10 lab trains 1.5 to 1.6 times faster in the new layout, not measured at k200, so 0.65 to 1.05 h); 16 snapshot stops and 7 stage exports (0.3 h) | 1.3 to 1.7 h | $2.0 to $2.6 |
| Measurement run: boot, build with the bindings and `lbr6`, the two files (0.4 h); arena, run and repeat (5 minutes); LBR6 fcpa6, run and repeat (5 to 10 minutes); LBR6-wide-T (0.2 h, a placeholder from S0.2's projection); BR6, one seat a file (0.35 h); the tables, 2.1M hands with the repeat (0.3 to 0.6 h; the lab played 125 hands a second on 4 cores) | 1.4 to 1.8 h | $2.2 to $2.8 |
| Bucket: 16 snapshots and 7 stage files (135 GB) for a month | | about $2.7 a month |
| **In all** | **2.7 to 3.5 h** | **$4.2 to $5.4, and the bucket; cap $10** |

The training run may also be run alone first: it needs no new code, and its file can be
measured whenever the job is built.

### Memory, measured against the model

| | Index (Mark 3's run, measured) | New layout (model; the lab measured the model exactly) |
| --- | ---: | ---: |
| Training at 1,024M | 10.57 GB resident (8.5 GB of table: 145M of 1,385M information sets met, 10.5%) | 12.04 GB of arrays and records, plus the process's base (about 2 GB with the k200 tables): about 14 GB |
| Peak, with an export | 31.3 GB at the 1,024M stage | about the same: the file (5.9 GB) and the weights (11 GB) come on top in both; the snapshots are read back in pieces of 4M slots |
| Checkpoint | about 6.8 GB at 1,024M and 8.7 GB at 4,096M (estimates: the sizes weren't logged; 47 bytes a met set, the k10 lab's index checkpoint) | 11.88 GB, whatever the run reached |

So at Mark 3's scale the new layout does not save memory: about 3.5 GB more in training, the
same peak. The free check's lab runs show the same at 64M: the index had met 15.6% of the
sets and held 1.10 GB at the end against the new layout's 1.32 (peaks with the export 1.72 and
2.37 GB). The index costs 51 to 52 bytes a met information set (measured), the dense arrays
8.7 bytes for every set of the game, so dense saves memory only once a run meets more than
about a sixth of the game; `six-lean` met 10.5% at 1,024M and 13.3% at 4,096M. PR #132's
README compared the dense model (12.04 GB) with the index's 32.6 GB peak, which included an
export; that comparison is corrected there by this change. What the layout gives `six-lean` is
speed (+46 to +63% on the k10 lab) and a memory known in advance. For R1's tree (7 to 8 times
the slots) it matters which is smaller, and that depends on huge pages: on the cloud's machines
the kernel backs all memory with huge pages ("always"), so each 2 MiB page of the dense arrays
(about 1,300 k200 decision points) is resident as soon as any of them is reached, and the
arrays are resident whole. With small pages (4 KiB, about 2.5 decision points), the memory
would follow the decision points play reaches, Pluribus's "regrets only where play reaches".
Measuring that needs the arrays marked `MADV_NOHUGEPAGE` when huge pages are off (a small
change, bit for bit; today "off" only leaves them unmarked). Proposed as a separate $0 step
before R1 is sized, not part of this run.

### The 30-second warning at k200

- A checkpoint in the new layout is the whole arrays: 11.88 GB at k200 from the first save on.
  Mark 3's run saved at about 0.5 GB/s on this disk (its longest save 16.3 s, for about 8.7 GB
  by the estimate above), so a save takes about 23 s.
- With `PREEMPTION_NOTICE_SECONDS=120` (Phase 8's setting) the supervisor stops the trainer 2
  minutes before the shutdown: the save and the upload (11.88 GB) have about 2.5 minutes, which
  is enough. If the notice doesn't come (it uses `gcloud beta`, not tried on C4A), the 30
  seconds fit the save, barely, and not the upload.
- **If a save doesn't finish**: checkpoints and strategy files are written under a temporary
  name and renamed when whole (`cfr` checkpoint, `StrategyFile::save`), so the previous
  checkpoint stays whole. The stopped machine starts again and resumes from the newest whole
  checkpoint on its disk (or the bucket's, if newer). The new layout saves at every stage and
  every snapshot, so the work lost is at most one interval (64M iterations, about 3 minutes,
  under $0.10) plus the restart (about 10 minutes). A snapshot due at that checkpoint but not
  yet written is written when the run resumes (`catch_up`; tested bit for bit, PR #132). The
  free check met a stop of this kind in the container: its second index run was stopped by
  SIGTERM at 12,956,388 iterations, saved, and resumed from that checkpoint.
- **A machine lost with its disk**: a new machine resumes from the bucket's last checkpoint and
  gets the snapshots back from the bucket (the supervisor's artifacts, tested end to end in PR
  #132). A snapshot that never reached the bucket is left out of the mean and named
  (`snapshots_missing` in the stage lines); the measurement job reports it, and C is judged as
  exported. If more than one is missing, the job stops before measuring and asks.

## The four safeguards

1. **Trade-offs** (safeguard 1; ROADMAP section 7, T13). The snapshot mean replaces the full
   average after the flop. The free check's reading at lab scale, for this schedule: LBR6 wins
   +1.1 ± 1.8 bb/100 more than against the control (+1.7 ± 1.8 more than against I, about 4%
   of the 38 it wins against I), and the arena and the tables see nothing; the first plan's
   schedule cost +5.0 ± 1.8. So the estimated cost to play: 0 to 3 bb/100 against LBR6, none
   seen against the blueprints and the tables; the run measures it. Also traded, each small:
   Mark 3 is compared as it is rather than against a fresh index run trained beside C (saves
   about $2; x then includes the run-to-run difference, measured above); BR6 on one seat
   (reported only); LBR6-wide-T reported, not judged (ROADMAP's row).
2. **The free small check** (safeguard 2; ROADMAP section 8's row): below. It stopped the first
   plan and chose this one.
3. **Coverage** (safeguard 3): five Mark 3 in the arena (no bets off the menu); LBR6 fcpa6 (pot
   and all in after the flop, one step ahead); the seven training tables (rule bots: stations,
   nits, tags, lags, maniacs, fish247 and a mix; bets of half to 0.9 pot, limps, so many
   decisions off the tree); LBR6-wide-T (off-menu sizes, reported); BR6 (multi-street, on the
   menu, reported). Not covered: the development tables (by design: this is not a promotion of
   strength), adaptive opponents, people. The free check showed which reading binds: the arena
   and the tables could not tell even the current strategy alone from the index file; LBR6
   could.
4. **Independent review** (safeguard 4): needed only for a paid plan over $10. This one is
   estimated at $4.2 to $5.4 with a cap of $10, so none is needed unless the cap is raised.

## What is left to build before a launch ($0)

- `tools/phase8_checks/job.py`, kind `layout`: the candidate from another run's artifacts; the
  arena with the no-worse rule; LBR6 fcpa6 against both files, paired by deal, with its rule;
  the seven training tables, each on its own seed, with the no-worse rule; LBR6-wide-T and BR6
  reported; the repeat; `lbr6` built on the machine. Tests as the job's others (a fake engine).
  About half a day.
- A test for `cloud-dense.env.example` like those for Phase 8's env files
  (`tools/cloud/tests/test_units.py`). A scratch copy of `test_phase8_settings_example` passes
  on it now: no problems once the cap is set, $1.53 an hour, 213 of 250 GB of disk, room for
  the 16 snapshots and 7 stage files.
- A launch brief.

## The free check (2 Dec 2026, $0, this container)

Scripts, declarations, logs and results: `free_check/` (its README). Lab: `six-lean`, six
players, 100bb, the k10 tables, the cloud's spec scaled by 1/16 (linear to 17.5M, pruning from
8.75M, the same thresholds and floor), 4 threads, seed 1. Three runs to 64M: the new layout
with a snapshot every 2M from 2M (so any schedule can be read from it, by a scratch tool that
averages any subset as the trainer does; on all 32 it gives the trainer's own file byte for
byte), the index (I), and a second index run of the same spec (A, the control for the
run-to-run difference). Readings declared before any 64M result (`free_check/declared.md`).
The first plan's candidate C was the image of F = 320M, E = 64M: 12 snapshots, 20M to 64M.

**Training.**

| | New layout | Index (I) | Index again (A) |
| --- | ---: | ---: | ---: |
| Iterations a second, 4 threads | 26,459 | 16,200 | 18,287, then 15,706 |
| Information sets held at 64M | the layout's 75.5M | 11.77M (15.6%) | 11.80M (15.6%) |
| Resident at the end; peak with the export | 1.32 GB; 2.37 GB | 1.10 GB; 1.72 GB | 0.99 GB; 1.64 GB |
| Export at 64M | 16.5 s (31 snapshots read back) | 1.9 s | 1.9 s |

A was stopped at 12,956,388 iterations by the container's 2-hour limit on a background command
(SIGTERM; it saved) and resumed from that checkpoint.

**The first plan's candidate C** (declared readings 1 to 3):

| Reading | Result | Declared rule |
| --- | --- | --- |
| Arena, C among five I, 400,000 deals | +0.44 ± 0.41 bb/100 (x - 2.5 SE -0.59; AIVAT +0.42 ± 0.28); repeat -0.16 ± 0.41 (-1.18; AIVAT +0.15 ± 0.28); control A: -0.50 ± 0.40 (-1.51) | passes |
| LBR6 fcpa6, 20,000 deals a file, A6, against C minus against I | +3.99 ± 2.53 (z +1.58); repeat +6.03 ± 2.57 (z +2.35); pooled +5.01 ± 1.80 (z +2.78). Control A minus I: -0.52 ± 2.46, +1.67 ± 2.46, pooled +0.57 ± 1.74. LBR6 wins 35.7 and 39.6 against I | each reading passes (z < 2.5); systematic |
| The seven tables, 6,000 hands a table, C against I | pooled +2.15 ± 2.40 (z +0.90); no table below z -0.22 (paired sd 491 a hand) | not powered at this size (x - 2.5 SE -3.83); nothing seen |

The stop rule (ROADMAP section 8, declared) stops a launch when "anything systematic shows".
LBR6's excess on both seeds, with the control flat, is systematic: the first plan does not
launch.

**The schedules** (declared reading 6, reported; and the post-hoc ones of
`free_check/declared2.md`): LBR6 fcpa6 against each, minus against I, on the same 20,000 deals
(seed 1,301,905; the fresh seed 1,301,906 where given), and the arena among five I (200,000
deals; C's is 400,000 on its own seed).

| Snapshots after the flop | Count | LBR6 minus I | on fresh deals | Arena |
| --- | ---: | ---: | ---: | ---: |
| 64M only (the current strategy) | 1 | +33.62 ± 2.66 | | +1.17 ± 0.62 |
| 32M to 64M, every 8M | 5 | +9.09 ± 2.55 | | +0.71 ± 0.59 |
| 8M to 64M, every 8M (post hoc) | 8 | +4.67 ± 2.57 | +5.33 ± 2.63 | -0.08 ± 0.59 |
| 20M to 64M, every 4M (C) | 12 | +3.99 ± 2.53 | +6.03 ± 2.57 | +0.44 ± 0.41 |
| 4M to 64M, every 4M (post hoc; chosen) | 16 | +1.10 ± 2.53 | +2.29 ± 2.57 | +0.24 ± 0.59 |
| 32M to 64M, every 2M | 17 | +6.03 ± 2.51 | | +0.71 ± 0.58 |
| 18M to 64M, every 2M | 24 | +3.93 ± 2.51 | | +0.41 ± 0.58 |
| 2M to 64M, every 2M (the trainer's file) | 32 | -0.30 ± 2.49 | +1.04 ± 2.57 | -0.01 ± 0.59 |
| A, the control (the full average) | | -0.52 ± 2.46 | +1.67 ± 2.46 | -0.50 ± 0.40 |

Between files on the same deals the noise is smaller (the files are alike): 18M every 2M minus
C -0.06 ± 1.24; 2M every 2M minus 18M every 2M -4.23 ± 1.39 (z -3.04); 4M every 4M minus C
-2.89 ± 1.45, and on the fresh deals -3.75 ± 1.36 (both seeds -3.32 ± 0.99, z -3.34).

**The chosen schedule's other readings** (declared2.md, part 3, reported): the tables on C's
seeds (the same decks), {{F4E4_TABLES}}. BR6 and LBR6-wide-T, against I, C, A and it:
{{BR6_WIDET}}.

**What it means for the cloud run.** The arena and the tables cannot see the schedule; LBR6
can, and the first plan's would likely have failed it (+5 bb/100 against a fail point near
+2.9 at 100,000 deals). The chosen F = E = 64M read level with the control on fresh deals. The
lab is 1/16 of the run's length and a tenth of its tables' size, so the cloud run is the test;
the lab only chose the schedule and the sizes.

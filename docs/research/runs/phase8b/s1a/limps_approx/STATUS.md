# S1a limps-approx, Stage 2: done (6 Dec 2026)

**Done at 21:53Z on 6 Dec.** (c) is INCONCLUSIVE and (b) CAN'T TELL. The write-up is
`../LIMP_APPROX.md`, sections 16 to 18, and the results entry is in `experiments.md`. Nothing is
running or scheduled. The log below is how it got here.

**Now (6 Dec 09:54Z):** resumed on Kevin's word through the manager (usage allowed up to 95% of
the week). Every file in `results/stage2_files.sha256` checked OK. Both drivers were started
again, and M' is training from 0. The sections below are from the pause and still apply; the
resume steps are the ones to follow after any stop.

**6 Dec 15:07Z:** M' is trained: 8, 16, 45, 64, 120 and 180M, 73,813 CPU seconds in all, every
session in `results/train.jsonl`. Its sha256s are added to `results/stage2_files.sha256`. There
were no restarts, with a watch armed the whole time (it wakes the session on each new step and
every 30 minutes). (c)'s runs have started (`c2/S2_180_S64` at 15:06Z).

**6 Dec 15:35Z, (c)'s primary reading: INCONCLUSIVE.** The four 180M files' class A against S64
(pooled, 1,301,311) were S180 +3.28 ± 0.71 and S'180 +1.89 ± 0.93 (arm S), and M180 +3.70 ± 0.94
and M'180 +2.96 ± 0.91 (arm M). That gives Δ = +0.75, SE 0.78 (pooled t, 2 df), lower 97.5%
bound -2.63 and upper 95% bound +3.04. There's no PASS, so there's no re-read on 1,301,371.
The figures are in `results/stage2/c_primary.json`. The rest of (c)'s runs, then (b), go on as
pre-registered.

**6 Dec 16:25Z, (c)'s table runs are done** (the summaries are in `results/stage2/`, bb/100,
training tables pooled):
- P2' (M'180 against S'180): T +0.97 ± 1.25, so rule 2's first half isn't met. A +1.37 ± 0.84;
  B -0.40 ± 0.92, within 2 SE; G +2.38 ± 0.93 (z 2.56).
- X' (S'180 against S'64): A +3.60 ± 0.73 and G +3.02 ± 0.80, the extra's +3.28 and +2.78
  again.
- P1' (M'180 against S'64): A +5.43 ± 0.91.
- Training noise, paired by deal: P2' minus P2 is A +1.53 ± 1.11 and T +2.43 ± 1.66. X' minus
  X is A +0.33 ± 0.97 and B -2.10 ± 0.97.

**6 Dec 16:44Z, LBR6-wide-T** (4,000 deals on 1,301,341, all-in equity, paired by deal; rule 7
flags a 95% upper bound over +20):
- M'180 against S'180: De -9.6 ± 12.2 (upper +14.4), not flagged.
- S'180 against S'64: De +12.5 ± 7.7 (upper +27.6), flagged. Stage 1's S180 against S64 read
  +4.8 ± 7.8.
- Against Stage 1's S64: S'64 +15.6 ± 11.5, S'180 +28.1 ± 11.9, M'180 +18.6 ± 11.9, all three
  flagged on the letter. S'64 is a second training of S64's own spec, so most of that is
  training noise.

**6 Dec 16:44Z, the arena** (20,000 deals on 1,301,351, all-in equity, the same deals as Stage
1's): S'64 +198.0 ± 6.6, S'180 +180.5 ± 6.2, M'180 +196.4 ± 6.6 and `route:S'64;M'180;all`
+201.2 ± 6.5. Stage 1 had S180 +179.7 and M180 +202.3. Over the two trainings, M minus S at 180M
is +19.2, SE 3.0 (pooled t, 2 df, descriptive: the runs share deals). Stage 1's single pair
gave +22.5 ± 9.1. `results/stage2/c_arena.json`.

**(c) is done** (`c2/done` at 16:44:14Z). (b) started at once: the k5 tables, then M5 to 180M
(about 5.7 h), then its runs.

**6 Dec 21:10Z, M5 is trained** (k5 tables built at 16:44Z, settings checked against k10's;
sha256s for the tables and M5's files added to `results/stage2_files.sha256`). It took 62,644 CPU
seconds over six sessions (M': 73,813), peaked at 4.8 GB resident (M': 6.0 GB) and wrote a
0.57 GB file (M180: 0.93 GB). The trainer's own slot count is 65.0M against M's 95.9M. (b)'s
runs started at 21:09Z (`b2/M5_S64`).

Paused at 08:35Z on 4 Dec by Kevin's decision (option (a), through the manager), to save his
weekly Claude usage. Resume after the reset on Tue 8 Dec 2026 (13:00 ET), with the 10-minute
watch (step 4 below). The rules are the two pre-registrations in `experiments.md`: "S1a: cheap
approximate limp handling, Stage 2(c) second trainings" and "... Stage 2(b) a coarse patch".
Nothing in them changes.

## Why it stopped

Restarts 5 to 9 (`results/steps.jsonl`) each came within about 1 to 10 minutes of the session
going idle. While a watch woke the session every 10 minutes, the container stayed up for about
3.5 hours (01:10 to about 04:40Z). It was reclaimed within minutes of the watch stopping. With
checks every 2 hours, M' was reclaimed twice before its first
checkpoint (10 minutes in) and started from zero each time. That is an environment matter, not a
fault in the code. Checkpoints have been every 10 minutes since the sixth restart (#185).

## Done

S' (seed 1,301,301, `S2.json` = Stage 1's `S.json` with that training seed) to 64M, 120M and
180M. The files are in the session's scratchpad, `$SP/lab/S2/strategy-{64,120,180}000000.bps`
(0.32 GB each), sha256s in `results/stage2_files.sha256`.

CPU seconds (`results/train.jsonl`): 120M 16,149 and 180M 16,838. For 64M only the last session's
1,713 are logged: the sessions before restarts 4 to 7 aren't (S's own 64M took 19,395).

Nothing else of Stage 2 has run: no M', no tables, LBR6, arena, k5 or audit.

## Left

- (c): M' (seed 1,301,302) to 8, 16, 45, 64, 120 and 180M (M took about 5.6 h at 4 threads).
  Then the runs in `run_stage2c.sh`: five on the seven training tables (two with their twins),
  LBR6-wide-T on three files, and the arena.
- (b), after `c2/done`: the k5 tables, M5 to 180M, then the runs in `run_stage2b.sh`.
- Then the analysis, including (c)'s re-read on 1,301,371 if the primary reading passes. That
  step is not in the driver and has to be added. Then the write-up and one report to the manager.

About 20 hours of container time in all, if there are no restarts. $0.

## What the drivers need (container only)

Paths are relative to `$SP/lab`, the k10 tables absolute; all are in `results/stage2_files.sha256`:
- `S/strategy-64000000.bps` (S64, Stage 1): the reference of (c)'s primary reading and of (b).
- `M/strategy-180000000.bps` (M180, Stage 1): (b)'s Δb repeat and the audit.
- `S2/*.bps`, the specs (`S.json`, `M.json`, `S2.json`, `M2.json`), `train_lab.py` (copied from
  this folder), `blueprint-bin` (the trainer).
- `/root/abstraction/k10/{flop,turn,river}.abs`.
- `$SP/venv` with the `pokerscribe_engine` bindings, and `engine/target/release/lbr6` and
  `abstraction-build`.

If one is gone:
- **k10 tables**: `engine/target/release/abstraction-build build --out /root/abstraction/k10
  --buckets 10` (seed 1, default settings). Its build log's checksums must be river
  `dcea9e9f1c2c1500`, turn `b472b71710cced64`, flop `2e5a07f7749f10bd`.
- **`blueprint-bin`**: build `blueprint` at c7ea95c (`results/commit.txt`) in a worktree
  (`cargo build --release -p blueprint`) and copy it to `$SP/lab/blueprint-bin`. If its sha256
  isn't `8c296c67...`, write that down as a deviation.
- **The venv and the binaries**: `python3 -m venv $SP/venv`, then
  `$SP/venv/bin/pip install -r requirements-dev.txt ./engine/crates/py`, and
  `cargo build --release --bin lbr6 --bin abstraction-build` in `engine/`, as `python.yml` does.
- **S' files**: run `run_stage2c.sh` again. It retrains them from `S2.json` (about 3 h), and the
  new files get new sha256s.
- **S64 or M180**: stop and tell the manager. The pre-registered pairing with Stage 1's rows
  (`results/rows/`) is against these exact files. A new training of the same spec isn't
  guaranteed to give the same file at 4 threads.

## Resume steps

1. `SP=<the scratchpad>`, then `cd $SP/lab && sha256sum -c <repo>/docs/research/runs/phase8b/s1a/limps_approx/results/stage2_files.sha256`.
   Restore what fails, as above.
2. Copy `train_lab.py` from this folder to `$SP/lab/`. Remove `$SP/lab/M2` if it has no
   `checkpoint.ckpt`. Append a `resumed` step to `$SP/s1a/steps.jsonl`. If the scratchpad is new,
   seed it with `results/steps.jsonl` and `results/train.jsonl` first.
3. Start both drivers from the repo root:
   `SP=$SP setsid nohup bash docs/research/runs/phase8b/s1a/limps_approx/run_stage2c.sh >> $SP/s1a/stage2c.log 2>&1 < /dev/null &`,
   then the same with `run_stage2b.sh` and `stage2b.log`. The (b) driver waits for `c2/done`.
   Every step skips what is already there.
4. Keep the session awake while anything trains or runs: a Monitor that prints each new
   checkpoint and each new line of `steps.jsonl`, and exits if a driver dies before its `done`.
   Re-arm it every 30 minutes. After a restart: log it with what was lost (from the newest
   checkpoint's time), remove a run's directory if it has no checkpoint, start both drivers again.
5. When `c2/done` and `b2/done` are both logged: analyse per the pre-registrations, write up
   (`experiments.md`, a Stage 2 section in `LIMP_APPROX.md`, compact rows with `compact.py`),
   and send the manager the one report.

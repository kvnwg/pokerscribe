# Handover: the bigger tree's full-size training

Written 24 December 2026, 00:15 UTC, for the session that goes on. Nothing is launched and nothing is spent. Delete this page
when the work is finished.

## Where it stands

| Part of the brief | State |
| --- | --- |
| 1. The tree in the real code, with tests | Done, PR #336 (`claude/big-tree-1`). Its checks were still running when this was written |
| 2. The plan | Draft, PR #337 (`claude/big-tree-2`). Blanks below |
| 3. The free check | Running in the first session's container, see below |
| 4. The job, its settings, `LAUNCH.md`, the dry run with a stop | **Not started. This is the next session's work**, on a branch of its own (`claude/big-tree-3`) |

**The first session still does one thing:** it waits for the free check, because the trained files (0.3 and 1 GB) exist only
there. It writes the results into `free_check/README.md` and the plan, pushes to `claude/big-tree-2`, and stops. Trainings end
about 01:20 UTC, the first results come about 01:45, the test of smaller numbers (now with wide-T and BR6) about 05:30. If nothing is pushed by 07:00, its
container is gone: train S and MWI again (specs in `free_check/README.md`, 80 minutes) and run `free_check/run.sh`.

## The job (part 4): what to build it from

- **Copy the shape of `tools/fast_trainer/job.py`** (check the sources, build, measure the speed, write `points.json`, one training
  with `strategies.at`, matches in shards, summary). Don't change that folder: its own run may be under way. Left out here:
  today's trainer, the ties, the factor, the attackers, BR6 and the verdict.
- **New in the config:** menu `six-mwi`, `compact_scale` 25 (if the free check passes it), `"streamed_export": true` (without it writing
  a file needs 47 GB more and doesn't fit), saving points at 30, 60, 120 and 240 minutes of the measured speed x 0.9, rounded to
  250,000 iterations and never changed by a restart, checkpoints every 30 minutes.
- **After training:** each of the four files against R+, both ways round, 1 million deals. It decides nothing.
- **Settings** from `docs/research/runs/fast_trainer/full_size/cloud-fast64.env.example`: Spot c4a-highcpu-64, disk 340 GB, budget
  $12, `TERMINATION_ACTION=DELETE`, `DELETE_WHEN_FINISHED=true`, `KEEP_CHECKPOINTS=1`. The trainer's `log.jsonl` must be in
  `ARTIFACT_PATTERNS`, or a Spot stop loses its seconds. A checkpoint is 99 GB: 1.7 minutes to write, about 22 to upload.
- **Dry run:** `dry_run/rehearse.py` there does nearly all of it: change the job's name and the menu (`six-test`).
- Seeds: training 1,317,230, matches 1,317,231 to 1,317,238.

## Blanks in the plan

- V, M and F come from run fast64 (the plan's first table says what each changes). If fast64 fails, this run doesn't happen.
- The free check, the number scale and the search test come from `free_check/`.
- Two trade-offs are newer than the owner's approval and go to the owner with the launch: no small re-raises, and the number
  scale if the lab finds a cost.
- **The manager's signal:** when the plan is complete except for V, M and F, take #337 out of draft. The manager then starts the
  independent review.

## Good to know

- Main isn't formatted with rustfmt. Run `rustfmt --edition 2021` on your own files only, never `cargo fmt --all`.
- Search tables need `--lanes 16` for this searcher; the default of 7 is refused when it plays.
- The exam already knows files of another tree: `"br6"` holds the reason instead of `true`, as for L4096 in
  `tools/exam/make_config.py`.
- `tools/s1b_bp2/read.py`, `aivat.rs`, `luck.rs`, the judging and sealed seeds and the held-out tables stay untouched.

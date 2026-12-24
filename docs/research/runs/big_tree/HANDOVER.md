# Handover: the bigger tree's full-size training

Written 24 December 2026, 00:55 UTC. Nothing is launched and nothing is spent. This page is deleted when the work is finished; it
is here in case the session's container is lost.

| Part of the brief | State |
| --- | --- |
| 1. The tree in the real code, with tests | Done, PR #336 (`claude/big-tree-1`) |
| 2. The plan | Draft, PR #337 (`claude/big-tree-2`). Blanks below |
| 3. The free check | Running in the session's container. First results about 01:45 UTC, the rest about 05:30 |
| 4. The job, its settings, `LAUNCH.md`, the dry run with a stop | Built and rehearsed, draft PR #343 (`claude/big-tree-3`) |

**If nothing new is pushed by 07:00 UTC**, the container is gone with the free check's trained files. Train S and MWI again (specs in
`free_check/README.md`, 80 minutes), run `free_check/run.sh`, then `free_check/read.py`.

**What is left:**

- Write the free check's results into `free_check/README.md` and the plan: the tables, the number scale, the search test.
- If scale 25 fails, change `SCALE` in `tools/big_tree/make_config.py`, write `big-tree.json` again, and follow the plan's table of
  alternatives.
- M (memory) and N (the fewest rounds that tie R+) come from run fast64, by way of the manager. The plan's first table says what
  each changes. If fast64 fails, this run doesn't happen.
- When the plan is complete except for M and N, take #337 out of draft. That is the manager's signal for the independent review.
- Two trade-offs are newer than the owner's approval and go to the owner with the launch: no small re-raises, and the number scale if
  the lab finds a cost.

**Good to know**

- Main isn't formatted with rustfmt. Run `rustfmt --edition 2021` on your own files only, never `cargo fmt --all`.
- Search tables need `--lanes 16` for this searcher; the default of 7 is refused when it plays.
- The exam already knows files of another tree: `"br6"` holds the reason instead of `true`, as for L4096 in
  `tools/exam/make_config.py`.

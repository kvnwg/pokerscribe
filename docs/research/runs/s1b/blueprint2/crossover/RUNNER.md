# The crossover ladder: what a runner does

For a Claude Code cloud session that the manager starts on `kvnwg/pokerscribe` to run one or more
parts of `PREREG.md` (the parts: C_a, C_b, C_c, Vre_a, Vre_b, Vre_c, Vlm_a, Vlm_b, Vlm_c). $0: this
container only. A runner trains and reads; it never analyzes, reads results early, changes a
script or a seed, or pools anything. The crossover worker merges every part's results and runs
`analyze.py` once.

## Steps

1. **The branch.** In the repository's root:

   ```bash
   git fetch origin claude/s1b-blueprint2-crossover && git checkout -B claude/s1b-crossover-PART origin/claude/s1b-blueprint2-crossover
   ```

   with PART the part's name in lower case and a dash (`vre-a` for Vre_a). Check that
   `docs/research/runs/s1b/blueprint2/crossover/plan.json` has R's `checkpoint_sha256` (not
   `null`); if it is `null`, wait and fetch again.

2. **Setup** (about 5 minutes, idempotent; it ends with `setup ok`):

   ```bash
   bash docs/research/runs/s1b/blueprint2/crossover/setup.sh
   ```

   A `STOP:` line means a binary or table differs from `plan.json`: report it and stop.

3. **The part, detached** (so that a harness limit on a tool call never kills it):

   ```bash
   setsid nohup bash docs/research/runs/s1b/blueprint2/crossover/part.sh RUN 2048000000 > /root/xo/part-RUN.log 2>&1 < /dev/null &
   ```

   with RUN the part's name as written (`Vre_a`). It trains R on one thread first (about 2.5
   hours, beside the run's first stages), then the run in doublings, reading it at 64M, 256M,
   512M, 1,024M and 2,048M as each file appears (the extension to 2,048M was decided on 10 Dec:
   `PREREG.md`, "The rungs"). Nothing else may run in the container meanwhile. A part started
   earlier with `part.sh RUN` (top 1,024M) continues with `part.sh RUN 2048000000` when it ends:
   every finished step is kept.

4. **Keep the container alive.** An idle session's container is reclaimed. Run a tracked
   background task for as long as the part runs, for example a Bash call with
   `run_in_background: true` and a timeout of 7,200,000 ms:

   ```bash
   while pgrep -f "part.sh RUN" > /dev/null; do sleep 240; done
   ```

   Each such task ends after 2 hours at most; when it ends, start it again at once. Never end a
   turn without one running while the part runs. Never leave a tool call waiting on an approval
   (a message to another session, for example) while the part runs: the keepalive can't be
   restarted until it is answered, and the container that ran C_a was reclaimed that way on
   10 Dec, 12 hours lost.

5. **Push the results** every few hours and when the part is done: commit
   `docs/research/runs/s1b/blueprint2/crossover/results/RUN/` only (never `results/R/`, never a
   file from `/root/xo`) on your branch and push it (`git push -u origin claude/s1b-crossover-PART`).
   The commit message names the part and the last step in `results/RUN/steps.jsonl`.

6. **A restart.** If the container restarts, run steps 2 and 3 again: every finished stage and
   reading is kept, a training resumes from its last checkpoint, and a reading cut short plays
   again from its start. Add nothing by hand to `results/`.

7. **A stop.** `part.sh` prints `STOP:` and exits on a binary, spec or table that differs from
   `plan.json`, R's checkpoint differing from `plan.json` (then delete `/root/xo/runs/R` and run
   step 3 once more; a second difference is reported), a failed training or reading, an illegal
   action in LBR6, or a strategy file that changed after training. Push what is there and report
   the line in the session's final reply.

8. **Done** when `/root/xo/part-RUN.log` ends with `part RUN to 2048000000 done`: push (step 5)
   and say so in the session's final reply. Push too when `results/RUN/steps.jsonl` shows
   `read-1024000000 done`, so the 1,024M readings arrive without waiting for the extension.

## Expected time (4 cores, 15 GB)

| Part | To 1,024M with its readings | To 2,048M with its readings |
| --- | ---: | ---: |
| C_a, C_b, C_c | about 16.5 h | about 28.5 h |
| Vre_a, Vre_b, Vre_c | about 23.5 h (peaks at about 10.7 GB) | about 42 h |
| Vlm_a, Vlm_b, Vlm_c | about 22.5 h | about 42 h |

Two parts never share a container at once (memory and the speed record). Parts given to one
container run one after the other.

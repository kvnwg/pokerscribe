# The three builds (2 Dec 2026)

Each in `engine/`, on the candidates `mixed.jsonl` (`mix.py`, 16 a stratum from each of the five
lineups of `harvest.log`), 4 threads a solve. Logs: `build1.log`, `build2.log`, `build3.log`
(one line a solve: seconds since the start, the spot, the solver and its seconds, teacher error,
value drift, tolerance, the recorded loss and the verdict).

1. All nine strata, stopped by hand during `limp-read` on the turn: its first candidate ended
   at 3,018 seconds, the second (a pot of 2.5 big blinds with 99 behind) ran 90 minutes on the
   4 cores without ending.

   ```
   target/release/bank build --candidates mixed.jsonl \
       --quotas all-in-read:r2=8,off-tree:r2=8,limp-read:r2=4,all-in-read:t2=6,off-tree:t2=6,limp-read:t2=3,all-in-read:r3=6,off-tree:r3=6,limp-read:r3=3 \
       --tries 40 --threads 4 --out build1
   ```

2. Without `limp-read:t2=3`, stopped by hand during `limp-read` on three-way rivers: its first
   candidate (a pot of 17.2 big blinds) ended marginal at 6,920 seconds, 763 seconds and 128M
   iterations, drift 5.8% of the pot; the second (3.5 big blinds, 99 behind) had started.

3. Without `limp-read:t2=3` and `limp-read:r3=3`, run to its end (6,081 seconds; the binary at
   the branch's merge of main with PR #133). Its output is `data/spot_bank/`.

   ```
   target/release/bank build --candidates mixed.jsonl \
       --quotas all-in-read:r2=8,off-tree:r2=8,limp-read:r2=4,all-in-read:t2=6,off-tree:t2=6,all-in-read:r3=6,off-tree:r3=6 \
       --tries 40 --threads 4 --out build3
   ```

Runs 2 and 3 gave the same teacher error, drift, loss and verdict as the run before on every
spot they shared (38 with run 1, 55 with run 2). Run 2's binary was built before the merge of PR
#133 (the batched MCCFR fix) and run 3's after it: the bank reads the current strategy where the
hero decides alone, so the fix changes none of its references.

# S1a free check: what is read, declared before any 64M result (2026-12-02T10:21:39Z)

Lab: six-lean, 6 players, 100bb, k10 tables. Three runs to 64M iterations on 4 threads, seed 1,
the cloud spec scaled by 1/16: linear [437,500, 17.5M], pruning from 8.75M (threshold -3M,
0.95), floor -3.1M. dense: snapshots every 2M from 2M (so any schedule can be read from one run).

Main candidate C: the dense run with the declared schedule F = 20M, E = 4M (12 snapshots, 20M to
64M; the cloud's F = 320M, E = 64M scaled). Built by the scratch mean (bit for bit the trainer's
export, checked on the 16M lab run). Incumbent I: the index run at 64M. Control A: a second
index run (same spec, 4 threads), A among five I.

Readings (seeds of the allocation s1a-layout-free-check):
1. Arena: C at one seat among five I, duplicate, shared randomness, all-in equity (AIVAT
   beside), 400,000 deals, seed 1301901; repeat on seed 1301902. No-worse reading:
   x - 2.5 SE > -2.0. Control: A among five I, 400,000 deals, seed 1301903.
2. LBR6 fcpa6 against C, I and A, 20,000 deals each, seed 1301905 (paired by deal; repeat
   1301906). C fails if LBR6 wins more against C than against I at z >= +2.5 (A6 figure, all-in
   equity beside).
3. The seven training tables (tools/compare.py, C in the app's seat against I in the same seat,
   "replayed 6 times"), 6,000 hands a table, each table its own seed 1301910 + k (k = 0..6 in
   the order mixed, stations, nits, tags, lags, maniacs, fish247), pooled.
4. BR6 (reported): blueprint respond, 256M iterations, every seat, seed 1301907, valued on
   1M hands from seed 1301908, against I, C and A.
5. LBR6-wide-T (reported): 3,000 deals against C and I, seed 1301909.
6. Schedule variants (reported, never the verdict): F,E in {64M only (the current strategy),
   (32M, 8M), (32M, 2M), (18M, 2M), (2M, 2M)} among five I, 200,000 deals each, seed 1301904,
   and LBR6 fcpa6 on seed 1301905.

Stop rule (ROADMAP section 8, free check): the launch stops if the arena's x - 2.5 SE is below
-2.0 by a clear margin, the tables lose clearly (pooled z below -2, or below -2.5 on one), LBR6
wins more at z >= +2.5, or anything systematic shows.

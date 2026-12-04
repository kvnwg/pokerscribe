# The lab P check: results (4 Dec 2026)

S1b - 1 for Manager Fred. The check pre-registered in `../README.md` (3 Dec 2026) ran in full at
$0 in this session's container (4 cores): training 20:46 to 21:36 UTC on 3 Dec, the readings
until 01:59 UTC on 4 Dec, restarted twice after container restarts (`run.sh` skips finished
steps; no partial output was read). `summarize.py` wrote `summary.txt` and `summary.json`
here; this file restates them and adds the notes below.

By the time it finished, Kevin had already taken P off S1b's default (4 Dec 2026,
`../../AMENDMENT_P_OFF.md`), on BR6 at R0's scale (`../../br6_mark3/results/README.md`). Nothing
here changes that decision. These figures are the record of P at lab scale for the $0 worker
that assesses whether anything in L or P is worth salvaging.

## Files

- B, the lab file: 64M iterations, `six-lean`, 100bb, no pruning, sha256
  `0eb60d91109910686077af9f04a46960add4e2c775818d59bf78597f562f63d8`.
- P, its purification: sha256 `8ae9451dcb65ad7e1364459f446490fc9dbc5a2f4e54088227c23199cdcaaa76`.
  Purification changed 8,015,053 of the 11,857,756 visited information sets, mean moved 0.230.
- N and NP: B and P read with `never-all-in`.
- Binaries: `binaries_sha256.txt` (commit 67c9ddf).

## Results

| Reading | Figure (bb/100) | Flag |
| --- | --- | --- |
| BR6(P) - BR6(B), 1,000,000 hands each | +348.24 ± 2.53 (B +3.84 ± 1.21, P +352.08 ± 2.23), z +137 | **F1 raised** |
| LBR6 fcpa6, R(P) = against B minus against P, 100,000 deals paired | -30.29 ± 1.32, z -22.9 (A6 -29.96 ± 1.10) | **F2 raised** |
| LBR6 fcpa6, R(P \| N) = against N minus against NP | -33.68 ± 1.33, z -25.2 (A6 -33.52 ± 1.11) | **F2 raised** |
| LBR6-wide-T, R(P), 12,000 deals paired | -4.46 ± 5.58, z -0.80 (A6 +0.09 ± 4.36) | |
| LBR6-wide-T, R(P \| N) | -26.31 ± 6.18, z -4.26 (A6 -24.63 ± 5.20) | **F3 raised** |
| Training tables, P against B, pooled (60,000 hands a table, replayed 6 times) | +0.65 ± 0.68 | |
| Training tables, NP against N, pooled | +1.09 ± 0.74 | |
| Arena, P at one seat among five B, 400,000 deals | +3.48 ± 0.41 (AIVAT +3.44 ± 0.30); x - 2.5 SE = +2.45 | F4 not raised |
| Arena, NP among five N | +3.48 ± 0.41, the same hands (note 1) | F4 not raised |

Per table, P against B and NP against N (`summary.txt` has the bounds):

| Table | P - B | NP - N |
| --- | ---: | ---: |
| mixed | -0.81 ± 1.65 | -2.35 ± 1.80 |
| stations | +7.60 ± 3.02 | +12.14 ± 3.30 |
| nits | -5.67 ± 0.74 | -6.38 ± 0.79 |
| tags | -4.82 ± 0.97 | -5.85 ± 1.09 |
| lags | -1.81 ± 1.45 | -1.54 ± 1.60 |
| maniacs | +9.38 ± 2.26 | +13.67 ± 2.43 |
| fish247 | +0.70 ± 1.53 | -2.06 ± 1.46 |

- **F5**, per-table triggers (listed, not investigated, as registered): mixed, nits, tags, lags
  and fish247 in both comparisons. Nits and tags are clear of noise (z about -5 to -8): P plays
  worse against tight tables and better against loose ones (stations, maniacs), and the pool
  of seven nets to about zero.
- **The rehearsal of the amendment's first stage** (one run, lab scale, never P's verdict):
  K1 fails (R = -26.31 ± 6.18 on wide-T), K2 holds (+2.45), K3 fails (pooled T - 2.5 SE
  = -0.75, and nits and tags each have t + 1.96 SE < -2), K4 fails. The rule would have said
  **DROP**, the same direction as BR6 at R0's scale and Kevin's decision.

## Notes

1. **The two arenas play the same hands.** Their figures agree to every digit, and the reports
   show the read rule was parsed (`never-all-in` on both files in the NP-N run). `never-all-in`
   only changes how a raise that isn't all in is mapped onto the menu
   (`engine/crates/blueprint/src/table_play.rs`). In the arena every seat plays the same menu,
   so the off-tree share is 0.0 and no raise is ever mapped. N can't change a decision there,
   so NP among N is P among B. This is expected, not a fault. N's effect shows only against
   play off the menu (LBR6, the tables).
2. **F6, integrity.** The registered conditions are clean: no illegal action in any LBR6 run or
   arena, no unexplained LBR6 action, and every LBR6 file's deal rows give its
   report's figure. `summarize.py` lists two more things under F6, both beyond the registered
   definition:
   - compare.py's `problems` labels on every table run. These are its sanity labels for jams
     100bb deep before the flop with hands such as Q7o or 94s, which the lab blueprints make
     on both sides of each comparison. They're a property of a 64M lab file, not a fault in
     the run.
   - decisions the engine couldn't replay: at most 9 of about 171,000 asked at a table (P
     against B, maniacs), 0 at most tables. Every table's replayed figure agrees with the one
     rebuilt from its deck sums.
3. **Wide-T's R(P) and R(P | N) disagree** (-4.46 ± 5.58 against -26.31 ± 6.18). N lowers
   what wide-T wins against B by 32.6 but against P by only 10.8, so with N in place, P's cost
   shows. The registered reading takes either one at -2.5 SE, so F3 is raised.
4. **Cost**: $0. The scratch directory keeps the strategy files and the big deal rows.

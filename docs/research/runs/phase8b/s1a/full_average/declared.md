# The dense layout with the full average: what is read, and the tolerances (declared 2 Dec 2026)

Written before the lab run below was started, for Kevin's conditions (b) and (c) on the dense
layout with the full average everywhere (ROADMAP section 13, "Decided by Kevin, 2 Dec 2026",
item 1). $0, this container's 4 cores. Conditions (a) (equivalence, exact) and (d) (checkpoint
recovery, exact) are the tests in `engine/crates/blueprint/tests/dense.rs` and need no
tolerance.

## The run

- **D**: the free check's index spec (`runs/phase8b/s1a/free_check/`, I's `index.json`) with
  `"dense": {}`, nothing else changed: `six-lean`, 100 big blinds, six players, k10, seed 1,
  4 threads, the cloud trainer's settings scaled by 1/16 (integer regrets, the floor, linear
  weighting to 17.5M, pruning from 8.75M). Trained to 64M iterations by `blueprint train`, as
  I and A were (`dense.json`, `train.sh`), with the code of this PR.
- **References** (the free check's, not rerun): I and A, two index runs of the same spec
  (`strategy-64000000.bps`, SHA-256 `40a587ea...7a20` and `6b2cbf1a...bbdf`), their BR6 and I's
  LBR6-wide-T rows.

With 4 threads a run is not repeatable to the bit (the threads' order differs), so D is
compared with I and A as I and A are compared with each other. On one thread D's file would
be I's byte for byte (condition (a)).

**Binaries and seeds.** D is trained and read with this PR's `blueprint` and `lbr6` (the free
check's build can't read D's spec: its `dense` needed the snapshot settings). Checked before
D's run: this PR's `lbr6` gives I's first 200 rows of `lbr6-widet-I-1301909.csv` exactly
(every column), and `respond`'s code hasn't changed since the free check's build (cfr's one
change since then is for games of one player). The seeds are the free check's (its allocation
`s1a-layout-free-check`, 1,301,907 to 1,301,909), used again on purpose so D is read on I's
deals; training seed 1 as I and A.

## Condition (b): BR6 and LBR6-wide-T

1. **BR6** on D with the free check's settings: `blueprint respond`, 256M iterations, 4 threads,
   seed 1,301,907, 1M valuation hands, valuation seed 1,301,908 (I: +3.89 ± 1.19 bb/100; A:
   +5.51 ± 1.19; I minus A -1.61 ± 1.68).
   **Tolerance**: D passes if |BR6(D) - BR6(I)| ≤ 2.5 × sqrt(SE(D)² + SE(I)²) and
   |BR6(D) - BR6(A)| ≤ 2.5 × sqrt(SE(D)² + SE(A)²), each SE the reading's own `std_err`.
   With SEs near 1.2 the bar is about ±4.2 bb/100. (The snapshot mean read +43.27 ± 1.98.)
2. **LBR6-wide-T** on D: `lbr6 --settings wide-t --deals 3000 --seed 1301909 --threads 4`, the
   deals I was read on. Paired by deal with I's rows (`eval/lbr6-widet-I-1301909.csv`, SHA-256
   `26377316...3a98`), on A6, the per-deal difference of A6 over hands, its mean and SE as the
   free check's `summarize_free.py` computes them.
   **Tolerance**: D passes if |D minus I| ≤ 2.5 SE of the paired difference. (The snapshot
   mean read C minus I +25.3 ± 9.9, z +2.56.)

Both must pass. If either fails, it is reported as it is, nothing is rerun on other seeds, and
the $10 no-worse run goes back to Kevin as his decision says.

## Condition (c): memory

Measured on D's run: the resident memory at the end of training (`log.jsonl`'s
`resident_bytes`) and the peak with the export (`train`'s `peak_resident_bytes`), with I's
(1.10 GB; 1.72 GB) beside them.

- **The model** (`blueprint size --players 6 --stack 100 --menu six-lean --buckets 10`, this
  PR): the dense arrays at k10 are 2.09 GB (12 bytes a slot over the whole tree's 160.4M slots,
  and 24 bytes a decision point), an upper bound reached when every page is written; the
  base is the rest of the process, taken from I as its resident memory less its arrays and
  index (`table_bytes`).
- **Tolerance**: the model holds if D's resident memory at the end of training is at most the
  model's arrays plus I's base, plus 10%. The share of the arrays resident is reported.
- **Projected to k200** (`--buckets 200`): 35.46 GB of arrays (2.94 billion slots), plus the
  base at Mark 3's scale, plus the export's file (5.88 GB) and weights (8 bytes an information
  set, 11.08 GB) at the peak; the margin on the 128 GB machine is stated from that peak. A
  projection, not a measurement: the $1 benchmark at k200 measures it.

Also reported, not judged: D's iterations a second against I's and A's (4 threads, this
container, nothing else running), and the checkpoint's size.

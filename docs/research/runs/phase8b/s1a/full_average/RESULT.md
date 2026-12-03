# The dense layout with the full average: the result (2 Dec 2026)

Kevin's four conditions (ROADMAP section 13, "Decided by Kevin, 2 Dec 2026", item 1) on the
dense layout with the full average everywhere. $0, this container's 4 cores. The readings and
their tolerances were written in `declared.md` and committed (b3031d4) before D was trained.
**All four conditions pass**, so by Kevin's decision the $10 no-worse run is skipped.

| Condition | What was asked | Result |
| --- | --- | --- |
| (a) Equivalence | Every regret and strategy sum bit for bit on representative configurations | **Passes, exact**: 2, 3 and 6 players; the cloud trainer's settings and floats; limps off and on; the test bucketer's counts and k200's; and `six-lean` at full size with built k10 tables (100 big blinds without limps, 50 with them). The file and weights are byte for byte the same too (`tests/dense.rs`) |
| (b) BR6 and LBR6-wide-T | Within the tolerances written before the run | **Passes**: BR6 D minus I +0.64 and D minus A -0.97, the bar about ±4.2. LBR6-wide-T D minus I +22.8 ± 9.9 (z +2.30), the bar 2.5 SE. See "A control" below |
| (c) Memory | Measured against the model at k10, projected to k200, margin on 128 GB | **Passes**: 2.44 GB resident at the end, the limit 2.85 GB. Projected to k200: about 37.5 GB in training and 54.5 GB at an export's peak, a margin of about 73.5 GB |
| (d) Checkpoint recovery | Stopped and resumed, bit for bit | **Passes, exact**: 3 and 6 players with limps, two stops; and the trainer itself on built tables (`tests/dense.rs`) |

## The run

D is the free check's index spec with `"dense": {}`, trained to 64M iterations on 4 threads by
this PR's `blueprint train` (`train.sh`, `dense.json`). The binaries were copied before the run;
SHA-256 `0467c1d4...de6c` (`blueprint`) and `d83c111b...56dc` (`lbr6`). D's strategy file has
SHA-256 `aa3fdce6...97fb0`. The references are the free check's two index runs I and A, not run
again. With 4 threads a run is not repeatable to the bit, so D differs from I as A does.

## (b) The readings

| Reading | D | I | A | D minus I | D minus A | Bar |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BR6, bb/100 | +4.54 ± 1.20 | +3.89 ± 1.19 | +5.51 ± 1.19 | +0.64 | -0.97 | ±4.23, ±4.22 |
| LBR6-wide-T, A6, bb/100 (3,000 deals) | +334.8 ± 11.3 | +312.1 ± 11.0 | +340.5 ± 11.9 | +22.8 ± 9.9 (paired), z +2.30 | -5.6 ± 11.1, z -0.50 (post hoc) | 2.5 SE |

BR6: 256M iterations of the best response on 4 threads, seed 1,301,907, 1M valuation hands with
seed 1,301,908, as I's and A's. LBR6-wide-T: seed 1,301,909, the deals I was read on, paired by
deal. Both pass as declared.

**A control (post hoc, not in the declaration).** LBR6-wide-T's D minus I, +22.8, is about the
snapshot mean's +25.3 in the free check (C minus I), yet D runs the index's own algorithm. The
paired SE counts only the deals, not the training. So A, the second index run, was read on the
same deals afterwards, with this PR's `lbr6`, seed 1,301,909.

| Paired by deal, A6, bb/100 | Difference | z |
| --- | ---: | ---: |
| A minus I (two index runs, the same spec) | +28.4 ± 10.8 | +2.62 |
| D minus I | +22.8 ± 9.9 | +2.30 |
| D minus A | -5.6 ± 11.1 | -0.50 |
| C minus I (the snapshot mean, the free check's) | +25.3 ± 9.9 | +2.56 |
| C minus A | -3.1 ± 11.1 | -0.28 |
| C minus D | +2.5 ± 10.5 | +0.24 |

Two index runs of the same spec differ on LBR6-wide-T by z +2.62 on these deals, as far as D
does from I. Two runs on 4 threads differ in training (the threads' order), and LBR6-wide-T
moves with that difference about as much as with the deals; the paired SE counts only the
deals. I was a low draw: D, A and C read within 6 bb/100 of each other.

What follows:

- **D's pass stands as declared.** It is also no further from the index than the index's own
  second run is.
- **The free check's LBR6-wide-T reading of the snapshot mean is not evidence.** Its C minus I
  (z +2.56) is inside the spread of two index runs (C minus A -3.1 ± 11.1). The snapshot mean
  was dropped on BR6, which is unchanged: +43.27 ± 1.98, against +3.89 to +5.51 for I, A and
  D, with BR6's own SE near 1.2 and its three index-layout readings within 1.7 of each other.
  `NO_WORSE.md`'s "lesson for the gates" is corrected there (2 Dec 2026, after this reading).
- **For Kevin's new rule (item 3), a proposal.** An LBR6-wide-T tolerance against a single
  reference run is too tight: an identical algorithm fails it about as often as not at this
  size. The bar should compare the candidate with two reference runs of the old layout, as
  BR6's did here: pass if the candidate is no further from either than the two are from each
  other, plus 2.5 paired SE. Or it should read more deals and add the reference runs' spread
  to the SE. This is the manager's and Kevin's to set; nothing here used it.

## (c) Memory

| | D (dense) | I (index) |
| --- | ---: | ---: |
| Resident at the end of training | 2.44 GB | 1.10 GB |
| Peak in training (VmHWM, read every 30 s) | 2.44 GB | |
| Peak with the export | 3.09 GB | 1.72 GB |
| Checkpoint | 1.92 GB | 0.56 GB |

- **The model** (`blueprint size`, `size_k10.json`): 2.09 GB of arrays (12 bytes a slot over
  160.4M slots and 24 bytes a decision point). I's base, its resident memory less its arrays
  and index, is 0.50 GB.
- **The limit**: (2.09 + 0.50) × 1.10 = 2.85 GB. D's 2.44 GB passes.
- **Arrays resident**: 93% of the model's (1.94 GB). The rest were pages never written.
- **The export adds 0.65 GB**, against the model's 0.92 GB (the file and 8 bytes an information
  set). The weights of sets never met are pages never written.
- **Projected to k200** (`size_k200.json`):
  - 35.46 GB of arrays (2.94 billion slots).
  - Mark 3's base, 2.08 GB: its resident memory less its arrays and index at 4,096M.
  - So about 37.5 GB in training.
  - An export adds the file (5.88 GB) and the weights (11.08 GB) at most, so the peak is about
    54.5 GB.
  - **The margin on the 128 GB machine is about 73.5 GB**, 57% of it.
  - Against the index: Mark 3 was resident at 11.65 GB, with a 32.6 GB peak at an export. So
    at k200 the dense layout with the full average takes about 26 GB more in training and 22
    GB more at the peak.
  - A projection, not a measurement: the $1 bench (`BENCH.md`) measures it.
- **With everyone's limps** (`limp: everyone`, `size_k200_limps.json`): 259.49 GB of arrays at
  k200, more than the 128 GB machine; 15.32 GB at k10 (`size_k10_limps.json`).

## Reported, not judged

- **Speed**: 25,240 iterations a second on 4 threads, against I's 16,200 and A's 15,706: 1.56
  and 1.61 times as fast. 2,538 s for the 64M iterations, against 3,952 s for I.
- **Checkpoint**: 1.92 GB, the model's `dense_checkpoint_file`, whatever was reached; I's was
  0.56 GB. A save took 2.9 s here.
- **The export**: 1.04 s, against I's 1.86 s.

## Files

- `results/`:
  - D's session line and stage line: `train.jsonl`, `log.jsonl`, `stages.jsonl`.
  - Memory: `mem.jsonl`.
  - Readings: `br6-D.json`, `lbr6-widet-D-1301909.json` and `.csv`, A's control
    `lbr6-widet-A-1301909.json` and `.csv`, and I's rows `lbr6-widet-I-1301909.csv` (the free
    check's, SHA-256 `26377316...3a98`).
  - The model: `size_*.json`.
  - The summary: `summary.json`, from `summarize.py`.
- `check/`: the `lbr6` check on I's first 200 rows (identical).

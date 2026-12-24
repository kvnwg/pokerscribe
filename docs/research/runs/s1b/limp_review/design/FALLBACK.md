# Item 7: the Mark 3 fallback (19 Dec 2026, $0)

**Outcome (22 Dec):** the 2,048M repeat this file planned ran and failed, +0.79 ± 0.33, z 2.40
against the 2.5 bar (#307). This file's forecast (P about 0.7 at 60,000 hands, about 0.9 at
120,000) took the first reading as the truth, and that reading had been read because it cleared a
bar; `SYNTHESIS.md`, section 1, records the lesson. Mark 3's 4,096M was then tested again on
fresh deals at the new sizes and passed all four conditions (23 Dec, #311): it is S1b's base
candidate, not 2,048M. Its wide-T excess read +0.78 ± 3.52, so the drift with training argued below
(about +5 a doubling, +10 at 4,096M) is not supported at full scale. That leaves
evaluation noise, the main cause named below, as the better explanation of the split.

Mark 3 is the current blueprint's training run. R+ is its 1,024M file (the comparator), and A0
read its 2,048M and 4,096M files on 17 Dec. This asks which of them is the cheapest stronger
fallback if limps are not adopted, and why 4,096M failed the wide-T exploiter while 2,048M passed.
All figures are from the repository (`fallback.py`, output in `results/fallback.txt`); no new
data was taken.

## In plain words

- **2,048M is still "a candidate pending a repeat".** It beat R+ by +1.73 ± 0.51 bb/100 and
  passed both exploiters, but the rule needs the strength result to repeat on fresh decks, and
  that repeat was never run.
- **The repeat is the cheapest stronger fallback by far.** It is one strength reading, under $1
  of cloud time, and it passes with a probability of about 0.7 at A0's size (60,000 hands a
  table), or about 0.9 at twice that size.
- **4,096M did not really do worse than 2,048M on wide-T.** The gap between the two readings
  (+5.98) is about one standard error. If both files were equally exploitable, one passing and the
  other failing would happen about 4 times in 10. Most of the split is luck in the exploiter's
  6,000 deals.
- **But there is probably a real drift underneath.** In the lab, every tree gets more exploitable
  by off-menu bet sizes as it trains (the control rose from 307 to 335 bb/100 over the
  crossover's ladder), and A0's two readings fit a rise of about +5 a doubling. The menu-only
  exploiter (fcpa6) did not move at all. So training longer makes the file stronger at the tables
  (+0.92 ± 0.46 from 2,048M to 4,096M) while off-menu sizes find a little more.
- **What this means for any longer file**: at 6,000 deals, a file whose true wide-T excess is
  about 10 passes only about a third of the time if it is one of Mark 3's (0.33), and about a
  fifth of the time if it has limps (0.21), whose readings are noisier (item 6's planning figures,
  the lbr6_power lane's `results/power.txt`). Any blueprint trained to 4,096M or beyond, limps or
  not, will meet this.

## 1. The 2,048M status, from the records

- A0's rule (`../../blueprint2/PLAN.md`, section 6): 4,096M is the base candidate if d4 and its
  repeat d4' both clear 2.5 SE and both exploiters' bounds are under Te; "otherwise 2,048M if d2
  >= 2.5 SE(d2) and the guards hold. It has no repeat in A0, so it is reported as a candidate
  pending one."
- A0's end line (`experiments.md`, "S1b Route L: A0 and the training run"; `MANAGER.md`, 17 Dec):
  "2,048M: a candidate pending a repeat". R+ stays the comparator.
- No repeat has run since (no later entry in `experiments.md`, no spend in `MANAGER.md` after
  Route L's $10.57). **Status: pending.**

## 2. Is the repeat the cheapest stronger fallback?

**Its cost.** A0 read 11 conditions (2,460 shards: three strength comparisons of 700 shards each,
nine exploiter readings, two arena runs) in 18 minutes on one c4a-highcpu-64, about **$0.45**
with the boot and builds. The repeat is one strength comparison, 700 shards at A0's size or 1,400
at twice the size. Charging it all of A0's machine time gives an upper bound of $0.45; the boot
and builds (10 to 25 minutes on A0's launch brief) dominate either way. **Estimate $0.3 to $0.6;
a cap of $2 covers a slow boot and a Spot restart.**

**Its pass probability** (bar: d2' >= 2.5 SE on fresh decks):

| Model | 60,000 hands a table (SE about 0.51) | 120,000 (SE about 0.36) |
| --- | ---: | ---: |
| (a) the true gap is +1.73 | 0.81 | 0.99 |
| (b) the true gap uncertain around +1.73 ± 0.51 | 0.74 | 0.91 |
| (c) the gap estimated from d4, d4' and g instead: +1.63 ± 0.50 | 0.69 | 0.88 |

If the repeat's SE comes out like d4's (0.60) rather than d2's, (b) falls to 0.61. **Headline:
about 0.7 at A0's size, about 0.9 at twice it.** Doubling the hands costs about $0.1 more.

**Against the other fallbacks:**

| Fallback | Expected gain over R+ at the tables | Cost to a usable candidate | Status |
| --- | --- | --- | --- |
| 2,048M, repeat only | about +1.7 | under $1 (cap $2) | pending a repeat |
| 4,096M | about +2.6 | none for strength (d4 and d4' passed) | **failed wide-T** (bound 23.24); can't be re-read under the rules |
| A1: Mark 3 on to 8,192M and beyond | about +0.9 more a doubling, shrinking | $19 to $60 (`PLAN.md`) | needs Mark 3's 4,096M checkpoint (not verified); would meet the same wide-T drift |
| L4096 (Route L) | +7.52 | none for strength | failed both exploiters |

So yes: **the 2,048M repeat is the cheapest stronger fallback**, by a factor of 20 or more in
cost. It is a small gain (+1.7) for a near-certain small price.

**Two caveats.**

- To become the base for search, 2,048M also needs its own leaf tables: about 4.4 hours on a
  c4a-highcpu-64, about $7 (Mark 3's judged build, `../../blueprint2/PLAN.md`, section 4). That
  is a separate run after the repeat passes.
- Whether its +1.7 survives search on top is not measured (the plan's "alpha").

## 3. Why 4,096M failed wide-T while 2,048M passed

The readings (A0, all on the same 6,000 deals of seed 1,302,969, bb/100):

| File | wide-T De | Bound (< 20) | fcpa6 De | Tables over R+ |
| --- | --- | ---: | --- | --- |
| 2,048M | +4.34 ± 5.81 | 15.73, pass | +1.19 ± 2.50 | +1.73 ± 0.51 |
| 4,096M | +10.32 ± 6.59 | 23.24, **fail** | +1.25 ± 2.84 | +2.65 ± 0.60 (repeat +2.46 ± 0.64) |

All three files (R+, 2,048M, 4,096M) come from one training run, Mark 3.

**The candidates, weighed:**

| Candidate | Verdict | Why |
| --- | --- | --- |
| Evaluation noise | **the main cause of the split** | The paired gap between the two files is +5.98, with an SE of 4.5 to 6.6 (the deal-level correlation, 0.79 to 0.90, is solved from the published SEs; the rows themselves are on Kevin's Mac and in the bucket). z +0.9 to +1.3. If both files had the same true excess (7.0, the precision-weighted mean), one would pass and the other fail about 43% of the time. |
| Real deterioration | **probably a real drift, of moderate size** | The lab's control (six-lean, three runs) rose under LBR6-wide-T from 307 to 323 bb/100 between 64M and 256M (+8 a doubling), then more slowly (+4 a doubling to 2,048M). Full scale's 1,024M to 4,096M sits around lab 56M to 223M on the crossover's mapping (t1). That slope predicts +8 at 2,048M and +16 at 4,096M; A0 measured +4.3 and +10.3, each within one SE below, and fits about +5 a doubling. fcpa6 is flat (+1.19, +1.25), so the drift is in the sizes off the menu. The crossover found the same split by street: most of what wide-T wins over fcpa is preflop sizes (C: 98.6 of 202 at 1,024M). |
| Training variance | **not the cause of the split; a limit on generalizing** | Both files are one run, so seed-to-seed variance cannot separate them. It does mean another seed's 4,096M could pass or fail: the crossover's arm means over three runs (SE 1 to 5) imply a run-to-run sd of the wide-T figure of about 2 to 9 bb/100, its evaluation noise included. |
| Something else: the reading's power | **the reason the noise decides** | At 6,000 deals (SE about 6.2), a file passes only if its reading is below about 7.8. A file with a true excess of 0 passes 90% of the time; 7, 55%; 10, 35%; 15, 12%. On item 6's planning figures (the same model; SE 6.6 for Mark 3's files): 86%, 51%, 33%, 11%; for limped files (SE 8.6): 64%, 32%, 21%, 8%. With drift of about +5 a doubling, this gate fails most files trained two or more doublings past R+, whatever their tree. Item 6's tables are the reference for deal counts; this row is stated because it changes how to read A0. |

**The strongest explanation**: a real but moderate rise in off-menu (mostly preflop)
exploitability as the abstract strategy sharpens with training, read through an exploiter
condition whose 6,000 deals cannot tell +4 from +10. The 4,096M file is stronger at the tables
(g = +0.92 ± 0.46) and not shown more exploitable than 2,048M (z about +1); the gate's pass and
fail are not evidence that 2,048M is the more robust file.

**What would settle it**, at $0 for compute:

- A0's lbr6 reports by street for w4 and w2 are in its summary files on Kevin's Mac
  (`~/s1b-bp2/a0/`, 160 MB). If the 4,096M excess over 2,048M sits preflop, the
  translation-drift explanation holds at full scale. This is an administrative dependency (the
  files are not in the repository), recorded once here.
- The paired rows (in the bucket) give the exact SE of w4 - w2.

**What it changes, said once**: under the rules as they stand, 4,096M cannot be re-read (a gate
already read is not reinterpreted), and 2,048M's pass stands. Choosing 2,048M over 4,096M as the
fallback trades +0.9 bb/100 of measured strength for a robustness difference that is not
measured. That trade is Kevin's to see; it changes no rule.

## 4. The paid repeat: a plan for Kevin (not launched)

The pass probability is at least 0.5 and the cost is under $5, so by section 2.5 of the
pre-registration a plan is written. **Nothing is launched.**

- **Objective**: complete A0's 2,048M candidacy: Mark 3's 2,048M against R+ on fresh decks.
- **Method**: A0's pipeline (`tools/s1b_bp2/job.py`, the frozen reader), one strength condition
  only:
  - `compare`, M2048 against R, the seven tuning tables, duplicate deals, "replayed 6 times";
  - **120,000 hands a table** (recommended; pass probability about 0.9) or A0's 60,000 (about
    0.7), fixed before launch;
  - table i on a fresh seed, 1,316,324 + i (this lane's block, registered in an amendment
    before launch); no held-out table.
  - **Rule**: 2,048M becomes the base candidate if d2' >= 2.5 SE(d2'); otherwise R+ stays the
    comparator. The exploiter conditions are read once and are not repeated (A0 passed them).
- **Machine**: one c4a-highcpu-64 Spot, as A0 (Mark 3's two files and the k200 tables, 128 GB is
  ample).
- **Cost**: $0.3 to $0.6 expected; **cap $2**. Under the small-run rule ($5 or less, under 3
  hours); it needs no review, but the brief reserves the launch to Kevin.
- **Code at $0 before launch**: `read.py` and `make_config.py` have the rules m2, m4, doubling,
  last, a0 and final; a repeat needs a small new rule (`a0r`: one condition, the bar above) and
  its config, with tests. A0's pipeline is validated, so the dry run is the local stand-in that
  `make_config.py a0-local` already supports, on the new config.
- **Then, only if it passes**: the leaf tables for search on 2,048M (about $7, a separate plan),
  and S1b's gate judges the agent. Not a promotion by itself.

**Recommendation**: run it, at 120,000 hands. It is the cheapest strength the project can buy
now, and it keeps a stronger base ready whatever the limp decision is. It does not compete with
item 8: a limp-tree base would replace it only by beating it.

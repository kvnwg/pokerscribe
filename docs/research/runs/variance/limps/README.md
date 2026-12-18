# AIVAT for limp menus: the lab validation (18 Dec 2026, $0)

The separate validation the AIVAT approval asks for before AIVAT decides anything on a menu
with limps (`ROADMAP.md`, S0.1, "AIVAT approved": "a menu with limps ... small checks on lab
files at $0 where they show the point"). Pre-registered in `PREREG.md` (committed at 96b3a3b,
before any training or hand); trained, played and read in this container, no cloud spend.

## 1. The result

**Arm S (the small blind completes; the validated control) passes. Arm M (`limp: merged`,
Route L's rule) passes. Arm E (everyone may limp, unmerged) fails one rule.** Read once, by
`../validate.py` unchanged, on 5M deals an arm (15M in all):

| Arm | Limp rule | Rules failed | Limps reached (agreement / identical lineup) | AIVAT minus main, 4 agreement matches pooled | Deals AIVAT needs (of main's) | Verdict |
| --- | --- | ---: | --- | ---: | ---: | --- |
| S | small blind (control) | 0 | none, as required (0 / 0) | +0.23 ± 0.15 | 0.46 | **passes** |
| M | merged | 0 | 38.8% / 46.2% of hands; 27.6% / 38.5% reach a flop | +0.21 ± 0.16 | 0.50 | **passes** |
| E | everyone, unmerged | 1 | 37.9% / 44.5%; 26.7% / 37.0% reach a flop | +0.45 ± 0.16 | 0.50 | **fails** (E-X2r) |

E's failure: E-X2r (agreement, 16M among five 4M, shared randomness off, seed 1,300,967),
AIVAT minus main **+1.16 ± 0.34 bb/100, z +3.39** (the bar is |z| < 3). Every other rule of E
passed, its repeat of that lineup (E-X2) too (-0.13 ± 0.34).

What the estimator was: `engine/crates/arena/src/aivat.rs` sha256 `aad5ab6d...8c63` and
`luck.rs` `3f2d9f63...f715` (commit b3ac14b), checked on main at d8c92fd before the work and by
`run.sh` before the training and again before the first hand. Neither file was changed. AIVAT
ran on the merged-limp graph as frozen: it never reads the abstract tree, only the agents'
probabilities and answers, and every match had 0 unexplained and 0 unknown decisions.

**Also found** (sections 5 and 6): AIVAT minus main leaned positive in all three arms, the
control included, about 0.2 to 0.4 bb/100 on edges of 27 to 42 bb/100; a repeat on fresh seeds,
planned before its hands, did not find it again (+0.02 ± 0.09, z +0.25), so by the reading
fixed beforehand it was chance plus E-X2r. And in the lab a match with AIVAT took 7 to 9 times
as long as without it, so here it cost more CPU than the deals it saved.

## 2. What was run

`PREREG.md` has the design; in short:

- **Lab blueprints**, `six_max_lab` (169 preflop buckets, 9 postflop), six-max, 100bb, menu
  `six-lean` with its limp rule replaced: S `six-lean` as it is, M `spec:limp=merged`, E
  `spec:limp=all`. Trained to 1M, 4M and 16M iterations on 4 threads, seeds 1,300,941 to
  1,300,943, at commit 96b3a3b (binary sha256 `56c21407...`). Training took 707 s, 1,222 s
  and 1,192 s (peaks 1.6, 4.1 and 6.7 GB); the files are 0.29, 0.86 and 2.14 GB. Their
  sha256s are in `files.sha256`, committed (c8083c5) before any hand.
- **Matches**, each arm (the local part's six of 2 Dec): X1 and X1r, identical (16M among five
  16M, 500,000 deals); X2 and X2r, agreement, shared randomness off; X3 and X3r, agreement, on
  (16M among five 4M, 1,000,000 deals). Duplicate play, the measured agent first.
- **Limp counts** (100,000 deals of each lineup) and **timing** (100,000 deals, AIVAT on, then
  the same match off).
- Played 06:54 to 08:54 UTC at c8083c5; the rules and the summary written by `run.sh`
  (`result-S.md`, `result-M.md`, `result-E.md`, `summary.md`); every match's report and log in
  `validation/`.

## 3. The rules, arm by arm

Every match, from `result-*.md` (bb/100; z in brackets):

| Match | Kind | S: AIVAT minus main | M: AIVAT minus main | E: AIVAT minus main |
| --- | --- | ---: | ---: | ---: |
| X1 | identical | +0.11 ± 0.42 (+0.26) | +0.45 ± 0.45 (+1.00) | +0.11 ± 0.44 (+0.26) |
| X2 | agreement, off | +0.40 ± 0.31 (+1.28) | +0.45 ± 0.35 (+1.30) | -0.13 ± 0.34 (-0.37) |
| X3 | agreement, on | +0.30 ± 0.27 (+1.10) | +0.09 ± 0.30 (+0.29) | +0.31 ± 0.30 (+1.05) |
| X1r | identical | -0.04 ± 0.42 (-0.11) | -0.34 ± 0.45 (-0.76) | -0.03 ± 0.44 (-0.06) |
| X2r | agreement, off | +0.02 ± 0.31 (+0.06) | -0.11 ± 0.35 (-0.30) | **+1.16 ± 0.34 (+3.39)** |
| X3r | agreement, on | +0.20 ± 0.27 (+0.73) | +0.38 ± 0.30 (+1.29) | +0.47 ± 0.30 (+1.57) |

- **Identical agents**: AIVAT within 3 SE of 0 in all six matches (largest |z| 1.0).
- **AIVAT minus the real chips**: within 3 SE everywhere; largest z +2.49 (M-X2).
- **The SEs**: batch z mean squares 0.60 to 1.16 (band 0.45 to 1.84), all 18 matches.
- **Decisions**: 0 unexplained, 0 unknown, 0 illegal, in all 18.
- **Limps reached**: M and E far over both bars (5% of hands with a limp the small-blind rule
  doesn't allow, 2% reaching a flop); S had none, as the control must. Limps were raised in
  14% to 15% of hands in M and E, and 5.4% to 6.9% of hands reached a multiway flop after a limp.
- **Error rates** (`PREREG.md`, section 5): an unbiased AIVAT fails some rule of an arm at
  most about 4.4% of the time, and one of M and E at most about 8.6%.

## 4. Reported beside the rules

From `summary.md`:

| | S | M | E |
| --- | ---: | ---: | ---: |
| Agreement edge (main, 16M among five 4M) | +26.4 to +26.9 | +41.8 to +42.6 | +41.1 to +42.4 |
| AIVAT minus main, 4 agreement matches pooled | +0.23 ± 0.15 | +0.21 ± 0.16 | +0.45 ± 0.16 |
| Bias bound, \|d\| + 3 SE (agreement) | 0.67 | 0.69 | 0.92 |
| AIVAT minus main, all 6 matches pooled | +0.19 ± 0.13 | +0.18 ± 0.14 | +0.36 ± 0.14 |
| Deals AIVAT needs (of main's), agreement | 0.458 | 0.501 | 0.501 |
| ... identical | 0.40 | 0.44 | 0.45 |
| Smallest bias confined to limp hands the pooled figure shows at 3 SE | | 1.24 bb/100 of those hands | 1.26 |
| AIVAT on, hands a second (4 threads) | 14,320 | 11,516 | 12,876 |
| AIVAT off | 133,333 | 92,308 | 92,308 |
| Time with AIVAT, as a multiple of without | 9.3 | 8.0 | 7.2 |
| Wall-clock a 1M-deal match (AIVAT on) | 356 to 417 s | 408 to 489 s | 412 to 455 s |

With limps AIVAT keeps most of its precision: it needs about half of main's deals for the same
SE (0.46 in the control, 0.50 with limps, 0.41 to 0.45 on the real files of 2 Dec).

## 5. Looking for the cause (exploratory, after the verdict)

Everything here was looked at after the verdict and changes none.

**E-X2r itself.** Main +41.07, real chips +41.19, AIVAT +42.24: main and the real chips agree
(-0.12 ± 0.95) and AIVAT sits above both, because the corrections it subtracts came out
negative, mostly the action ones: own preflop -0.38 ± 0.16 (z -2.4) and others' postflop
-0.45 ± 0.17 (z -2.6); no correction alone is far out. Its pair, E-X2 (same lineup and
setting, another seed), was -0.13 ± 0.34.

**A lean in every arm.** AIVAT minus main was positive in 13 of the 18 matches and pooled
positive in each arm, the control too. Pooled over the 12 agreement matches **+0.29 ± 0.09
bb/100 (z +3.3)**; over all 18, +0.24 ± 0.08 (z +3.0); over the 6 identical ones +0.04 ±
0.18. That is 0.5% to 1% of the agreement edge. By correction (from the rows, all 12 agreement
matches pooled; AIVAT is the real chips minus these, so a negative part raises AIVAT):

| Part | Deal | Flop | Turn | River | Own preflop | Own postflop | Others' preflop | Others' postflop |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mean | 0.000 | -0.053 | -0.073 | -0.145 | -0.053 | **-0.144** | +0.031 | -0.086 |
| SE | 0.000 | 0.113 | 0.099 | 0.150 | 0.042 | 0.050 | 0.044 | 0.051 |
| z | | -0.5 | -0.7 | -1.0 | -1.3 | **-2.9** | +0.7 | -1.7 |

The largest is the measured agent's own postflop actions (z -2.9 of 8 parts looked at, so
about p 0.03 after the multiple look; arm S alone -0.21 ± 0.09). Each correction averages 0
by construction if the action is drawn from the probabilities reported and the values don't
depend on the draw. What was checked, and holds (the same review as `../README.md`, section 1,
"A real bias in six-max AIVAT: none found"): `blueprint::seat` draws with `View::pick` from
exactly the weights it reports (`max(p, 0)` both ways); its answers depend only on the view;
all-in equity's sampled boards are seeded by the deal and unbiased by design; no decision was
unexplained or unknown. Nothing in the harness explains it.

**Against the earlier evidence.** The local part of 2 Dec (lab files, edge +27): six-max
agreement pooled +0.13 ± 0.15, the same sign, not significant. The cloud part on the real
files: -0.041 ± 0.039 over 36M deals, but on edges of 2.6 to 7 bb/100 (about 5.5 on
average). If the lean scaled with the edge, it would have been about +0.03 to +0.05 there; the
cloud part read about 2 SE below that. So the real files weigh weakly against a lean of this
kind, without ruling it out; no earlier run could have seen it clearly.

**What it would have meant if real** (written before the repeat). A bias of under 1% of the edge, toward the side that wins: a
+5 bb/100 edge read as about +5.04. It moves a gate's z by about 1% of itself (2.50 to about
2.52), so it could tip only a result already on the bar; with identical agents it is nothing.
It would still have been a departure from what the estimator should do (exactly 0).

**The repeat on fresh seeds: no clear repeat.** Planned and committed (`EXPLORE.md`, 3a1f663)
before any of its hands, with its reading fixed: 12 more agreement matches, 4 an arm (16M among
five 4M, 1,000,000 deals each, shared randomness off, on, off, on; seeds 1,300,981 to
1,300,992, registered as `s0-1-aivat-limps-explore`), the same files, binary and estimator
(hashes checked by `explore.sh` before the first hand). Played 09:03 to 10:34 UTC, about 7.5
minutes a match. From `explore/result.md` (bb/100, AIVAT minus main, inverse variance):

| Pooled | Matches | Repeat | First run | Both |
| --- | ---: | ---: | ---: | ---: |
| Arm S | 4 + 4 | +0.03 ± 0.15 (z +0.21) | +0.23 ± 0.15 (+1.60) | +0.13 ± 0.10 (+1.28) |
| Arm M | 4 + 4 | +0.05 ± 0.16 (+0.30) | +0.21 ± 0.16 (+1.30) | +0.13 ± 0.11 (+1.14) |
| Arm E | 4 + 4 | -0.01 ± 0.16 (-0.09) | +0.45 ± 0.16 (+2.80) | +0.21 ± 0.11 (+1.91) |
| All arms | 12 + 12 | **+0.02 ± 0.09 (z +0.25)** | +0.29 ± 0.09 (+3.27) | +0.16 ± 0.06 (+2.49) |

No repeat match was beyond 1.6 SE (largest M-R3, +0.54 ± 0.35). The reading fixed beforehand
was a pooled z of +2 or more for a repeat; it came to +0.25, so **no clear repeat**, and the
first run's lean is read as chance plus E-X2r. Two remarks beside that reading: a real lean of
the first run's size (+0.29) would have put the repeat about 3 SE above where it landed, so the
repeat rules out a lean that large; and the first run without E-X2r was still +0.23 ± 0.09
(z +2.5), so E-X2r wasn't all of it, which fits a pooling chosen after seeing the results. The
"both" column mixes that selected run with the clean one and is reported only because the plan
said it would be; the repeat alone is the clean read. Nothing here changes a verdict.

## 6. AIVAT's cost

In the lab, a match with AIVAT took 7.2 to 9.3 times as long as the same match without it
(100,000 deals on 4 threads, nothing else running). It needs about half the deals, so per
unit of precision it cost about 3.6 to 4.3 times the CPU of the plain figure here. The
approval's note that it "costs no hand or a second" meant that every arena match already
computes it; it was never timed against the same match without it. On the real files a
hand costs more (lookups in files 17 to 20 times bigger than these), but the
Phase 8 gate's 245,000 hands a second with AIVAT on 64 vCPUs, about 3,800 a vCPU, is close to
the lab's 2,900 to 3,600 a thread with it, which suggests AIVAT's work is most of the time
there too. `../SAVINGS.md` (no AIVAT-decided run yet) expects 2.2 to 2.4 times fewer deals
"less whatever AIVAT's own compute costs a deal"; on these figures that cost can be larger
than the saving. Two things follow, both for the real files and both measured by one timing
pair: the first AIVAT-decided run should time AIVAT on and off before anyone counts on the
saving (a note is added to `../SAVINGS.md`), and a match read on the plain figure may be
paying for AIVAT it doesn't use (`blueprint table-match` computes it unless given `--aivat
off`; in the lab, off was 7 to 9 times faster; on the real files not measured).

## 7. Recommendation (Kevin's decision)

Following the reading stated before the result (`PREREG.md`, section 9):

1. **`limp: everyone` (unmerged): no extension.** It failed; AIVAT stays reported only, never
   deciding, for that menu. Nothing is changed and run again on these seeds; a new attempt
   would be a new pre-registration (and no real file with that rule exists).
2. **`limp: merged`: extend AIVAT's scope to lab blueprints with `limp: merged`** (six-max,
   `six-lean`, 100bb, duplicate play, shared randomness off or on, the agent first, the plain
   figure beside it), as arm M passed every rule with limps in 39% to 46% of its hands.
3. **Route L's real files: not on this alone.** A gate on a real merged-limp file (L4096 or a
   successor) should not decide on AIVAT until the real-file check of section 8 passes, for
   two reasons: the precedent of 2 Dec (the lab part let the cloud part go ahead, not a
   gate); and the cost of section 6, which on these figures may cancel the saving and is
   cheapest to measure in the same run. The check would also read the bias on the real files
   directly, at a precision (bound 0.3 bb/100) the lab can't reach. Route L has
   ended (M4), so nothing waits on this now: the check is worth running when a gate on
   merged-limp files is planned, and could be that gate's first step. Whether limps outside
   the small blind stay at all is Kevin's open decision after the limped-pot diagnosis
   (`docs/research/runs/s1b/blueprint2/route_l/diagnosis/`); if they go, neither this
   extension nor the check is needed.
4. **The lean: nothing to do.** It was seen in the control too, so it was never about limps,
   and the repeat on fresh seeds didn't find it (+0.02 ± 0.09). No finding against the frozen
   estimator is recorded and no audit is suggested; E-X2r stays E's failure as read.

## 8. The real-file check (sized, not launched)

The cloud part of 2 Dec again, on Route L's files: L4096 and L1024 (14,664,264,888 and
14,664,264,887 bytes, in the project's bucket) and R+ (Phase 8's 1,024M, 5,881,958,696 bytes,
`0b20bc0b...`). Not reachable from this container; not launched.

| # | Check | Match | Shared randomness | Deals |
| --- | --- | --- | --- | ---: |
| C1 | identical | L4096 among five L4096 | off | 10 x 300,000 |
| C2 | agreement | L4096 among five L1024 | off | 10 x 600,000 |
| C3 | agreement, mixed menus | L4096 among five R+ (the comparison Route L's gates made) | off | 10 x 600,000 |
| C4 | agreement | L4096 among five L1024 | on | 10 x 600,000 |
| C1r to C4r | repeats, fresh seeds | as above | as above | as above |
| T | timing | one C2 match, AIVAT on then off | off | 2 x 300,000 |

The same rules as 2 Dec (3 SE a check, batch z mean square 0.58 to 1.56 over the 80 matches,
bias bound 0.3 bb/100 over C2 to C4 and repeats, 0 unexplained or unknown decisions). C3 also
covers what the lab didn't: a merged-limp file among files whose menu has no limps.

- **Size**: 42.6M deals, about 256M hands, as the cloud part's 252M.
- **Time**: the cloud part played its 252M hands in about 820 s on a c4a-highcpu-64 and spent
  470 s loading 5.9 GB files. Merged limps ran at 0.80 of the control's speed with AIVAT in the
  lab, and these files are 2.5 times bigger: about 1,050 s of play and 1,200 s of loading, plus
  the start (machine, build, about 35 GB of files from the bucket), about 0.35 h. About
  **1 to 1.2 hours** in all; peak memory about 32 GB of the machine's 128.
- **Cost**: at $1.579 an hour (Spot, with its address and disk): **about $1.60 to $1.90; a $4
  cap** covers a restart. The cloud part came in at $0.61 against a $1.30 estimate, so this is
  likely high.
- **What it needs first**: a config for `tools/variance_cloud/job.py` (files, checks, seeds
  from a new registered block, REUSE_ARTIFACTS naming Route L's run and Phase 8's), the timing
  pair added to the job, a pre-registration with the frozen hashes, and a dry run (the job with
  a new config and a timing step counts as modified). It fits the small-paid-run rule ($5 or
  less, under 3 hours); whether and when to run it is Kevin's call.

## 9. What is Kevin's

- Whether to approve the extension of item 7.2 (lab blueprints, `limp: merged`).
- Whether and when to fund the real-file check (about $2, cap $4) before a gate on
  merged-limp files decides on AIVAT, or to judge the lab enough.

## Files

- `PREREG.md`, `limps.json`, `plan-S.json`, `plan-M.json`, `plan-E.json`, `run.sh`,
  `summarize.py`: the design and the scripts (`PREREG.md`, "Files").
- `files.sha256`, `train/`: the lab files' hashes and training logs (the files stay off the
  repo).
- `validation/`: each match's report and log, and `runs.jsonl`; `coverage/`, `timing/`.
- `result-S.md`, `result-M.md`, `result-E.md`: the rules; `summary.md`: the reported figures.
- `EXPLORE.md`, `explore.sh`, `explore.py`, `explore/`: the exploratory repeat (each match's
  report and log, `runs.jsonl`, and `result.md`, the output of `explore.py`).
- Tests: `app/tests/test_aivat_limps.py`; the limp classifier's tests in
  `engine/crates/blueprint/examples/six_max_lab.rs`.

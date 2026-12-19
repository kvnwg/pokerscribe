# Limp review, design lane: pre-registration (19 Dec 2026)

Items 7, 8 and 9 of the manager's brief of 19 Dec 2026 (the independent review of the S1b limp
decision), and item 10 later. Lane branch `claude/limp-review-design`. All $0: one cloud
session's container (4 vCPUs, 15 GB), no cloud spend, nothing launched. Nothing here changes a
promotion gate, a rule, B0 or the LBR6 gates.

Committed and pushed before any benchmark run or any figure below is computed.

## 1. What is new data and what is not

- **New data**: only the co-training benchmark (section 3). It is timing and memory, not
  strength or exploitability.
- **Not new data**: items 7, 8 and 9 re-use figures already published in the repository
  (A0's and Route L's records in `experiments.md`, the crossover, the diagnosis, the remedies,
  `PLAN.md`). Those figures are already public, so this lane cannot pre-register them blind.
  The methods are fixed here anyway (section 2), so the conclusions cannot be steered after the
  arithmetic is done.
- **Not available in the repository**: A0's per-hand and per-line rows. A0 ran on 17 Dec at
  05:49 UTC, before `lbr6 --by-line` existed (added for the diagnosis later that day). Its
  summary files are on Kevin's Mac and its exploiter rows (3.7 GB) in the bucket. Item 7 says
  which conclusion would need them and does not pretend otherwise.

## 2. Item 7's methods, fixed before computing

1. **Status of 2,048M**: quote the records (`experiments.md`, A0 entry; `MANAGER.md`) as they
   stand.
2. **Pass probability of the strength repeat** d2' (Mark 3's 2,048M minus R+, fresh decks, the
   bar z >= 2.5). Two models, both reported:
   - (a) the true gap equals d2 = +1.73, SE 0.51 (optimistic);
   - (b) the posterior predictive: true gap ~ N(1.73, 0.51²), so d2' ~ N(1.73, 2 x 0.51²);
   - (c) the same as (b) with d2 replaced by the independent estimate from d4 and d4' minus g
     (all three in the repository).
   The headline is the lowest of the three.
3. **The cost of the repeat**: from A0's shard count (2,460 shards, $0.45, 18 minutes) and its
   config (`route_l/a0.json`), by the share of shards and an upper bound that charges all of
   A0's machine time to the repeat.
4. **Why 4,096M failed wide-T and 2,048M passed**: the four candidates (training variance,
   evaluation noise, real deterioration, something else) are weighed by:
   - the paired difference w4 - w2 and its SE, bounded over the deal-level correlation, since
     the rows are not here (the correlation is solved from the published SEs where possible);
   - the probability that a file with a given true De passes the wide-T bar at 6,000 deals;
   - the lab's trend of LBR6-wide-T with training (the crossover's C, 3 runs, 64M to 2,048M),
     mapped to full scale by the crossover's assumption t1 (18.4 N);
   - fcpa6 at both files (the same deals for f4, f2 and fr).
5. **A paid repeat** is planned (not launched) only if (2) gives a pass probability of at least
   0.5 and the plan costs no more than $5 (the small-run rule), with its cap written for Kevin.

## 3. Item 8's benchmark: training two arms at once on one machine

**Question.** Is training two arms of the full-scale design (S and L2) concurrently on one
machine cheaper in compute than training them one after the other?

**Arms** (the crossover's lab spec, the full-scale layout: `six-lean`, 6 players, 100bb, k10,
`"dense": {}` (the full average), no pruning, linear weighting [437,500, 17,500,000], regret
floor -3,100,000, compact scale 100):

- **S_b**: the small blind may complete only (Mark 3's and R+'s rule), training seed 1,316,321;
- **L2_b**: `limp: limited:co+btn+sb:2`, training seed 1,316,322.

**Phase 1, warm-up** (four threads, one arm at a time): each arm from 0 to 8M and then 16M.
Phase 1's 8M-to-16M session speeds set phase 2's increments (below) and are reported, nothing
else. If `limited:co+btn+sb:2` is refused with `dense`, L2_b uses the index layout and the
benchmark is reported as dense S against index L2, a stated deviation.

**Phase 2, measured.** Each condition starts both arms from fresh copies of their 16M run
folders:

| Condition | What runs |
| --- | --- |
| Q1 | S_b alone, 4 threads |
| Q2 | L2_b alone, 4 threads |
| Q3 | S_b and L2_b at once, 2 threads each |
| Q4 | S_b and L2_b at once, 4 threads each (8 threads on 4 vCPUs) |

- **Increments**: S_b trains 16M to 24M. L2_b trains 16M to 16M + 8M x v1(L2)/v1(S), rounded
  to 0.1M, where v1 is phase 1's 8M-to-16M speed. So alone they take about the same time, and
  at once they finish close together.
- **Order**: Q1, Q2, Q3, Q4, Q4, Q3, Q2, Q1 (each twice, mirrored against drift). Nothing else
  runs in the container during phase 2.
- **Per run**: the trainer's session line (iterations a second, seconds, peak and resident
  bytes, longest save, export seconds), wall time, CPU seconds.

**Measures:**

- v_alone(X): X's iterations a second in Q1 or Q2.
- **Efficiency** E(Qk) = v_Qk(S)/v_alone(S) + v_Qk(L2)/v_alone(L2), over the matching pair of
  runs. E = 1 means no gain or loss from training together.
- **Makespan ratio** M(Qk) = (wall until both finish in Qk) / (wall of Q1 + wall of Q2).
- Memory: the sum of the two peaks at once against the larger alone; checkpoint and export
  seconds at once against alone.

**Rule** (read once, after the eighth run):

- **Cheaper together**: E(Q3) >= 1.05 in both repeats.
- **Costlier together**: E(Q3) <= 0.95 in both repeats.
- **No measurable difference**: otherwise.
- Q4 is reported beside, as the oversubscribed case.

**Limits, stated now**: 4 x86 vCPUs here against 64 Arm vCPUs at full scale; a k10 table of a
few GB against 35 to 40 GB at k200. The full-scale cost (item 8) comes from the full-scale logs
(Route L, Mark 3's dense bench, A0, `PLAN.md`) by stated arithmetic. The lab benchmark only says
whether co-training has a large contention cost or gain on a memory-bound MCCFR at all.

**The dry run** (seed 1,316,323): S_b's spec to 200,000 iterations with dense, the same for
L2_b, and a resume from the result with 2 threads. Deleted, never read.

## 4. Seeds

`s1b-limp-review-design`, 1,316,321 to 1,316,360, registered in `docs/research/seeds.json`
before any use:

- 1,316,321: S_b's training; 1,316,322: L2_b's training;
- 1,316,323: the dry run (deleted, never read);
- 1,316,324 to 1,316,360: held for item 8's and item 10's free experiments, each named in an
  amendment here before use.

## 5. Items 8, 9 and 10

Items 8 and 9 are design and arithmetic on published figures (section 1). Item 8's draft is
finalized after the other lanes report. Item 10, the synthesis, is written when the manager says
the lanes are in. Neither changes a rule or a gate; anything paid goes to Kevin as a plan with a
cap.

## Amendment 1 (19 Dec 2026, before any use of these seeds)

Item 7's planned repeat (`FALLBACK.md`, section 4; not launched) reserves 1,316,324 to 1,316,330:
table i of the seven tuning tables on 1,316,324 + i. They are used only if Kevin launches it.
1,316,331 to 1,316,360 stay held for items 8 and 10.

## Amendment 2 (19 Dec 2026, before any x4 row exists)

Item 9's step 2, Route L's x4 split, is fixed in `x4_split.py`'s notes ("THE SPLIT"), committed
before the replay runs: each hand's recorded replayed-6 figure goes whole to the first decision
where L4096 and Mark 3's 4,096M part; the parts are `part`, `tree`, `group` and `who` as
written there; L2's share is kept / (kept + lost) over the limp groups. It reads Route L's
existing x4 shards (seed 1,302,961 and the next six, Route L's allocation): no new hands, no
new seeds. The script's round-trip test uses this lane's dry-run seed, 1,316,323, on rule-engine
variants or lab files, and its figures are never read. The split is a diagnosis: it changes no
agent, rule or gate.

# Where `search lbr6` spends its time against the searcher, and $0 ways to cut the gate's cost (8 Dec 2026)

A worker for Manager Fred. **$0: everything here ran in this session's container (4 cores of
an Intel Xeon); nothing was rented, paid or launched, D0 included.** The manager asked on
8 Dec for the profile that PLAN.md's option 7 recommended, and for any other $0 way to cut the
gate's cost without weakening what it tests, each saving a trade-off with its risk in bb/100.
bb/100 throughout, ± one standard error. The letters continue PLAN.md's safeguard 1 table
(rows a to p); q to v are new and are added there.

## In short

- **The searcher's re-solves for LBR6's questions are the cost.** The exploiters reading C
  are 4,731 of the gate's 5,327 CPU-hours (89%, PLAN.md). In 40 deals of LBR6-wide-T against
  S at k10, 79% of the CPU is the searcher answering LBR6's range questions and 9.5% its own
  decisions. Of its 1,007 solves, at most 202 (its searched decisions) serve a move it really
  makes: at least 80% only value bets that LBR6 weighed and didn't make. The two-player turn
  and river solves are 70% of all the CPU, and the exploitability checks that stop them 13%.
- **Nothing that could be shared isn't.** One solve already answers every hand at a public
  state (`tests/six_multi.rs`, the `solves` count), and LBR6 asks about each of its bet sizes
  once. Option 7 hoped for sharing across the range; that is already how it works. What is left
  is the number of public states LBR6 visits, which is what it tests, and the cost of a solve,
  which is C.
- **The largest $0 saving changes no condition: run the strength conditions first (q).** A
  strength reading that fails fails the gate whatever the exploiters show. In two launches,
  the exploiters run only if all six strength readings pass: a failed gate then costs $40.97
  instead of $252.52, and at a true edge of +10 the expected cost is $96.88 (62% less), or
  $69.29 with the paired sizing, with no change to any size, seed, bar or verdict. **Built**
  (the manager's yes, 8 Dec): `LAUNCH.md`'s C1 and C2.
- **The others change a registered size or the deciding figure, so they were Kevin's**: the
  paired sizing (j, $105), a Neyman split of the unpaired sides (r, $86), a control variate on
  j (s, $16 more), and A6 as the deciding figure (t, $69 unpaired, $29 on top of j). **Kevin
  approved j, r and s and declined t** (8 Dec 2026, on the manager's recommendation): j, r and
  s are built (`make_config --exploiters paired|neyman|control`, `read.estimate`), and
  `LAUNCH.md`'s C2 takes the cheapest of the three at A's measured figures (the manager's
  rule, `--exploiters cheapest`): s at the planning figures. A6 stays reported beside all-in
  equity.
- **Exact engineering**: keeping each player's current strategy between the solver's two
  passes (u) is **built** (8 Dec, PR #228, held with the engine part): bit for bit, it cuts C's CPU on LBR6 by 2.6% on fcpa6 and
  5.0% on wide-T (40 deals each, old and new binaries interleaved), less than the 8% first
  estimated. Build flags for the c4a core (v) are exact too, with a gain still unmeasured: no
  ARM machine at $0.
- **Ruled out**: `mcache` and start-up (measured: no effect, negligible); thinning the
  exploitability checks, fewer iterations or a clock (they change C); fewer bet sizes or
  exploiters (they weaken the test); a sequential reading of the exploiters (read once);
  c4a-standard-64 (the shards don't fit).
- **A price correction, not a saving**: fcpa6 against S costs 0.60 of wide-T's CPU a deal here
  (40 deals each); the plan prices it at wide-T's (row n). At 0.6 the registered gate is
  $222.70, not $252.52. The bench measures both.

## The profile

### How

The lab file `lab_n.bps` at k10 with its leaf and preflop leaf tables (the dry run's copies,
sha256s in `../b_lab/PREREG_N.md` and `PREREG_PF.md`), the release binary at 38601a51 (PR
#226's head), and the gate's specs on the lab file: S as the lab's E ran it
(`read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=...&map=1`),
S_pf the same with `preflop=two`, and R the blueprint with `read=never-all-in`. The gate's seeds
(1,302,202 wide-T, 1,302,201 fcpa6, fcpa6 with `--play` R0-P's preflop), deals from 0. The call
graph is from a build with frame pointers (`-C force-frame-pointers=yes`, line tables), whose
deal rows are those of the release binary, under `perf record -F 49 -g` (45,149 samples).
`profile/run.sh` repeats everything; `profile/results/` has every report, its deal rows, the
CPU line of each run (`cpu.jsonl`) and the call graph's summaries.

### The cost a deal

| Run (k10) | Deals | CPU seconds | A deal | Solves | Searched | Multiway | LBR6's questions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| wide-T on S | 40 | 920 | 23.0 | 1,007 | 202 | 25 | 20,888 |
| fcpa6 on S | 40 | 555 | 13.9 | 327 | 425 | 25 | 131 |
| wide-T on R | 40 | 17.6 | 0.34 | | | | 21,111 |
| fcpa6 on R | 40 | 4.9 | about 0.01 | | | | 172 |
| wide-T on S_pf, `mcache=32` | 6 | 59.5 | 9.2 | 98 | 32 | 6 | 3,116 |
| the same, `mcache=4096` | 6 | 60.7 | 9.4 | 98 | 32 | 6 | 3,116 |
| fcpa6 on S_pf, `mcache=32` | 6 | 20.2 | 2.7 | 23 | 23 | 4 | 8 |
| the same, `mcache=4096` | 6 | 20.2 | 2.7 | 23 | 23 | 4 | 8 |
| wide-T on S_pf, 1 deal | 1 | 8.8 | | 16 | 8 | 4 | 466 |

A deal's figure leaves out about 4 CPU seconds of start-up (1 deal took 8.8, 6 took 59.5).
The time a deal is heavy-tailed: 6 deals had 16 solves a deal, 40 had 25.2, the lab's 12,000
had 29.3 (`../b_lab/results_n/`). The cloud's measured rate is 32 CPU seconds a deal of
wide-T against S on a c4a core (`../b_lab/cloud/CLOUD.md`, the fourth launch), the plan's
basis. This container's 23 is consistent with it (about 14% fewer solves a deal, and this
core's speed against a c4a's was never measured). Prices stay on the plan's rates; the bench
measures Mark 3's.

- **`mcache`** (the multiway cache, 32 rounds against 4,096): the same deal rows and the same
  counts, and the same CPU within 2%. Not a lever (it bounds memory, row d).
- **Start-up**: about 4 seconds, against a 1.5-hour shard. Not a lever.
- **fcpa6 against S** costs 0.60 of wide-T's CPU a deal (13.9 against 23.0, 40 deals each):
  few questions (131), the cost being the searcher's own decisions (425 searched). Row n's
  "priced at wide-T's rate" overstates it, by about $30 at the registered sizing.
- **The cost ratio** of a C deal to a blueprint deal is about 68 for wide-T here (23 against
  0.34) and over 1,000 for fcpa6. The plan's model has 160 (32 against 0.2).

### Where the time goes

LBR6-wide-T on S, 40 deals; shares of all samples, inclusive (a function and what it calls),
from `profile/results/wt40.children.txt`. Lines overlap where one part calls another.

| Part | Share |
| --- | ---: |
| The searcher answering LBR6's range questions (`Search6::action_prob_for_range`) | 79.3% |
| The searcher's own decisions (`Search6::action_probs`) | 9.5% |
| LBR6's own walk, outside the searcher (`Lbr6::walk`, its own time) | 1.5% |
| Two-player turn and river solves (`solve_late_street`, `subgame::cfr::solve_as`) | 69.7% |
| of which the CFR passes (`subgame::cfr::Solver::run`) | 54.7% |
| of which the exploitability checks (`Solver::exploitability`) | 13.4% |
| Multiway solves (`cfr::batched`, `MultiGame`) | 11.6% |
| of which Mark 3's rollouts from their leaves (`StrategyRollout::play_counted`) | 10.1% |
| Flop solves (`search::flop::solve_until`) | 7.2% |
| Mark 3's play inside the searcher (`TableBlueprint::probs_of`; ranges, rollouts, preflop) | 9.5% |

The functions with the most time of their own (`wt40.self.txt`): `subgame`'s
`Game::terminal_values` 25.7%, `regret_match` 17.2%, `Update::walk` 10.1%, `Game::meets` 7.6%,
the flop's terminal values 6.2%, the exploitability check's `Policy::probs` 4.9%, the flop's
`equity_sums` 4.5%, Mark 3's `read` 2.3%, `Deal::from_seed` 2.1%.

### What it means

- **The exploiters' cost is the public states LBR6 visits times the cost of a solve at each.**
  LBR6-wide-T weighs seven bet sizes at each of its decisions after the flop, and each
  off-menu size is a new public state that the searcher solves again (`six.rs`, an off-menu
  bet is added and the round solved again). Fewer states means fewer sizes: a weaker test.
  Cheaper solves means another C (fewer iterations, looser stop targets, a work cap or a
  clock): the gate would test something else. What remains is the same solves, faster.
- **The kernels are the standard fast ones.** The showdown values are one sorted sweep a
  run-out, the fold values inclusion and exclusion over the cards, regret matching runs on
  `[action][combo]` rows that vectorize. No exact speed-up of 2x is hiding in them.
- **The exploitability checks can't be thinned.** A solve stops at the first check under its
  street's target (flop 0.01, turn 0.02, river 0.005 of the pot, checked every `max(it/8, 4)`
  iterations: `flop.rs`, `subgame/src/cfr.rs`, `next_check_after`). Fewer checks stop later,
  which changes C's play. Only a bit-for-bit faster check would be allowed.
- **One exact candidate (u).** Each iteration walks the tree once per player, and each walk
  computes the current strategy at every node of both players (`NodeData::current`, regret
  matching, 17% of the time on its own). In the second player's walk, its own nodes' strategies
  come from the same regrets as in the first walk (a walk updates only the walking player's
  regrets, and a node's strategy is taken before its own update), so they could be kept from
  the first: up to half of regret matching, about 8% of C's CPU under LBR6, bit for bit by
  construction, for one more f64 array a node the size of its regrets. **Built** (8 Dec), and
  measured at 2.6% (fcpa6) and 5.0% (wide-T) of C's CPU, with the same deal rows: halving the
  regret matching saves less than half its share (row u).

## The savings

The gate at edge 10, [REG] 6,000, S, the plan's central rates (the lab's times 2), from
`profile/price.py` on make_config's projection (`profile/results/price.txt`). The registered
gate is **$252.52**; the exploiters are $211.56 of it.

| | Saving | The gate, central | Risk to what the gate tests, bb/100 | What it needs | Decides |
| --- | --- | ---: | --- | --- | --- |
| q | **Strength first**: launch 1 the six strength readings (both runs) and the reported rows; launch 2 the exploiters, only if all six pass | $40.97 when a strength reading fails; expected $96.88 at a true +10, $226.22 at +13.44, $246.72 at +15, $254.26 at +20 (one more boot) | **0**: the same conditions, sizes, seeds, bars and verdict. When a strength reading fails the gate has failed, and C's exploiter figures are then not measured | **built** (8 Dec): `make_config --part` (strength, exploiters), `read.py` reading C1 alone (NEXT or FAIL) and C1 with C2 as the one gate, tested against the whole gate file by file, and the dry run; one more boot ($1.76) and a second launch's wait | the manager (yes, 8 Dec) |
| j | Paired sizing | $147.26 at a paired fcpa6 sd of 410, $159.09 at 470 | 0 bias; the same power if the bench's paired sds (8 × 15 deals) hold, less if they understate | **built** (`--exploiters paired`) | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation |
| r | Neyman split, unpaired: C's side at 0.53 (fcpa6) and 0.59 (wide) of the registered deals, R0's at 9.5 and 9.4 times from deal 0, the same SE (make_config's sizing at the lab's rates times 2, a cost ratio of 321) | $166.55 | 0 bias: C's mean minus R0's; the SE of two independent sides, or the larger one with the sides' covariance on their common deals where it is below 0. A wrong cost or sd ratio costs efficiency only: split at a ratio of 160, wide-T costs 0.684 of equal sides' at a true 68, against 0.673 at the best split | **built** (`--exploiters neyman`): make_config sizes the sides from the bench's sds and rates (`--sd-from`), read.py's `estimate` | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation |
| s | A control variate on j: C and R0 paired on C's deals, R0 alone on more, β = ρ sd_c / sd_r0 fixed in the config; the deals split by r's rule (C 0.39 to 0.43 of the registered deals, R0 3.5 to 4.0 times), not a fixed 6 times | $130.64 ($136.40 at fcpa6's paired sd 470) | 0 bias for any fixed β; a new estimator, its SE from the gate's own deals, within 15% of its spread over 400 simulated gates in the tests (written before they ran) | **built** (`--exploiters control`); paired (β 1) where R0's extra deals wouldn't pay | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation; the manager's rule (the cheapest of j, r and s at A's figures) picks it at the planning figures |
| t | A6 as the deciding figure, all-in equity beside it | $183.75 unpaired; $117.85 with j | No bias by construction if the searcher's range answers are its play, now tested exactly. Measured: A6 minus all-in equity against S, wide-T, k10, 12,000 deals, **−1.29 ± 3.40**; against the lab's blueprint R **−7.27 ± 3.83** (z −1.90). Not measured for fcpa6 or wide-H on a searcher: **unknown, over the line** | a validation against the searcher at sizes fixed first (CLAUDE.md's AIVAT rule asks one of any variance reduction on a search agent); the gate already computes A6 | **declined** by Kevin, 8 Dec 2026: A6 stays reported |
| u | Exact: each player's current strategy kept between the solver's two walks | **measured**: C's CPU a deal 0.974 of before on fcpa6, 0.950 on wide-T (wide-H at wide-T's); with q, $245.55 when the exploiters run (q alone $254.28) | 0: the same solves bit for bit (36 fingerprints from the code before, reuse on and off, the same deal rows on 40 deals of each exploiter) | **built** (8 Dec, `subgame/src/cfr.rs`, in PR #228, held with the engine part); peak memory about 4% higher (`profile/results/u/`) | the manager (yes, 8 Dec) |
| v | Exact: the image built for the c4a core (`-C target-cpu=neoverse-v2`) or profile-guided | unknown | 0 if the deal rows match bit for bit (Rust fuses no floating-point operations unasked, so these flags change no result) | the image's build; both binaries timed on one shard at D0 or the bench. **Not measured at $0**: this container is x86_64 and no ARM machine is attached. Its exactness on aarch64 was shown in emulation (A1: generic and `neoverse-v2` builds under qemu give the 40 answer-key fingerprints bit for bit), but emulation says nothing about speed | the manager |

**Combinations** (central, u at the planning 8%): j + u $138.81; s + u $123.68; with t
(declined) j + t $117.85, r + t $125.99. **With q and the measured u** (the last table of `profile/results/price.txt`, and
PLAN.md's summary for Kevin), each is paid only when all six strength readings pass; a failed
gate costs $40.97 on every row:

| | Passes | Expected at +10 | Expected at +13.44 |
| --- | ---: | ---: | ---: |
| q | $254.28 | $96.88 | $226.22 |
| q + u | $245.55 | $94.60 | $218.64 |
| q + u + j | $144.64 | $68.14 | $131.00 |
| q + u + r | $163.31 | $73.04 | $147.21 |
| **q + u + s** (the rule's pick at the planning figures) | **$128.74** | **$63.98** | **$117.20** |
| q + u + s, fcpa6's paired sd 470 | $134.36 | $65.45 | $122.08 |

**How likely q saves.** At edge 10 a strength reading passes with chance Φ(e / 2.99 − 2.5) at
a true edge e, so all six pass with 0.0001 at +5, 0.26 at +10, 0.87 at +13.44 ((b)'s lab gain,
before any transfer to Mark 3) and 0.96 at +15. The gate's whole pass chance is those times
0.80 (PLAN.md, "The gate's power, as a whole"). [R0S]'s transfer factor says which applies.

**Recommendation, and what was decided.** q and u are built (8 Dec): q saves the most where
the gate is most likely to fail, and neither changes what the gate tests. Kevin approved j, r
and s and declined t (8 Dec, on the manager's recommendation); all three are built, and C2
takes the cheapest of the three at A's measured figures (the manager's rule): s at the
planning sds. v at D0, which runs anyway.

### Ruled out

- **`mcache` and start-up**: measured above; no effect on time, and negligible.
- **Thinning the exploitability checks, fewer iterations, a work cap or a clock**: each changes
  where C's solves stop, so the gate would test another agent.
- **Fewer LBR6 bet sizes, fewer exploiters, no exploiter repeat, a smaller Te**: they weaken
  the test, and they are Kevin's registered values (PLAN.md, option 5).
- **Sharing solves across the hands of LBR6's range**: already done (one solve a public state
  for every hand).
- **Sharing LBR6's questions across a deal's six replays**: each replay seats LBR6 elsewhere, so
  the public states differ.
- **Reading the exploiters group-sequentially**: CLAUDE.md reads the exploiter condition once.
- **c4a-standard-64** (256 GB, about $1.71 an hour Spot against $2.25, from the 27 Nov prices):
  it pays only if 48 or more exploiter shards fit beside the 124 GB mapped and the 52 GB spare,
  so at most 1.67 GB a shard; the lab's E shards peaked at 1.55 to 3.32 GB (CLOUD.md).

## A6 against the searcher: what is now tested

A6 (`engine/crates/lbr6/src/a6.rs`) scores an LBR6 showdown against every hand the opponent
could have held, weighted by its strategy's chance of each of its actions with that hand,
which LBR6 reads through `action_prob_for_range`. It has no bias if those answers are the
opponent's play. For a searcher that was argued, not tested. Three new tests (in PR #228, the
engine part, held while r0_search's configs pin the engine),
`what_lbr6_reads_of_it_is_what_it_plays_hand_by_hand` in `engine/crates/search/tests/six.rs`
(S's pots of two and Mark 3's decisions), `six_multi.rs` (multiway rounds searched) and
`six_preflop.rs` (S_pf), play hands out with bets of any size mixed in (LBR6's are off the
menu) and at every decision compare the range answer for each action any hand plays, and
for a fold facing a bet, with each hand's own probabilities, alternating which of the two
runs the round's solve. They agree to 1e-12: exactly in multiway rounds and in searched pots
of two, and within 1.1e-16 where Mark 3 plays (its range path rounds apart from its play).
What remains for t is statistical: A6 minus all-in equity against the searcher, for each
exploiter, at a size fixed before, as runs/s0/lbr6.md did for blueprints.

## Files

- `profile/run.sh`, `profile/runone.py`: the runs above, from the lab file, the k10 tables and
  a binary.
- `profile/price.py`: the gate re-priced (`python3 profile/price.py CONFIG 0.974 0.950`,
  CONFIG a gate config from make_config at the plan's defaults, the two figures u's measured
  CPU ratios); its output in `profile/results/price.txt`.
- `profile/u40.sh`, `profile/results/u/`: row u's speed and exactness, 40 deals of each
  exploiter from the binaries before and after (`s40.log`: wall, CPU, peak memory).
- `profile/results/`: every run's report and deal rows, `cpu.jsonl`, and the call graph's
  summaries (`wt40.children.txt`, `wt40.self.txt`).

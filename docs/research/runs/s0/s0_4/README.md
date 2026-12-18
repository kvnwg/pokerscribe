# S0.4: keep-or-revert on small games (18 Dec 2026, $0)

The roadmap's S0.4 (`ROADMAP.md`, section 4.5, and section 1's line on Li and Huang): implement
the certificate of Li and Huang, "Safe Subgame Resolving in Multiplayer Games" (arXiv
2611.25981), from the paper (never its code), use it as a keep-or-revert check on 3-player Kuhn
and 3-player Leduc with 2-player controls, and count false accepts and false rejects, separately
for full-depth and for our depth-limited resolving. Pre-registered in `PREREG.md`; code
`engine/crates/keeprevert`; results in `results/`.

## In plain words

When our search re-solves part of the game, it may make the whole strategy easier to exploit.
The paper gives a number, computed after the re-solve, that is meant to be an upper limit on how
much more exploitable the strategy got. The check keeps the new strategy if that limit is small
(here at most 0.02 chips) and goes back to the blueprint otherwise. We tested whether the limit
really holds, by computing the true change exactly on small games where that is possible.

- **When the re-solve runs to the end of the game, the limit held every time.** On 11,600
  re-solves over 3-player and 2-player Kuhn and Leduc, with eight blueprints of very different
  quality, the true rise in exploitability was never above the limit. So the check never kept a
  harmful update. Its price: it also threw away many harmless ones (a fifth to a half of them,
  depending on the game and the resolver), and the updates it kept carried only a small part of
  what re-solving gained for the resolving player (10% on 3-player Leduc, 50% on 2-player Leduc).
- **Our depth-limited search cannot use it.** A depth-limited search stops at a leaf (the next
  card here) and lets each player choose among four ways to continue. Computed the only way such
  a search could compute it, inside that limited game, the limit was broken on 158 of 496
  depth-limited updates, by up to 0.92 chips, and 11 harmful updates were kept. The reason: an
  opponent restricted to four continuations finds much less to exploit than a real opponent
  would, so the check believes the opponents lost almost nothing when they did. The paper itself
  calls depth-limited resolving its main open problem; this run shows the gap is real, not
  theoretical.
- **Computed exactly instead** (which needs the whole game, so a real search cannot do it), the
  limit holds for depth-limited updates too, but it rejects nearly all of them: 3 of 168 kept on
  3-player Leduc.
- **A small search agent** (exploratory, no verdict): one seat re-solving every round, the
  others on the blueprint. On the strongest lab blueprints it made the strategy more
  exploitable on every seat (up to 4 times the blueprint's NashConv on 3-player Leduc) for a
  tiny gain of its own; on weak blueprints it mostly repaired them. The check, applied step by
  step, softened the damage but did not remove it.
- **What it means for search on the S1b blueprint**: the check stays off real hands for every
  depth-limited solve in our search (two-player and multiway, every street before the river). It could at most apply where our search solves to the end of the hand
  (rivers), and even there "valid on toy games" is necessary, not sufficient, and the check
  would give up much of search's gain. Section 1's rule stands: we never call our search "safe".
  Details and Kevin's decisions at the end.

## What was run

Everything as pre-registered (`PREREG.md`, committed at a3bc890 before any code that counts);
code `engine/crates/keeprevert` (13 tests in CI, among them the paper's hand-worked Examples 1,
2 and 3 and Theorem 1 with Corollaries 1 to 4 on 160 random small games), the registered run at
4c99687, the analysis `analyze.py` committed (e237ebb) before any result was read and run once.

- **Games**: `kuhn3` and `leduc3` (primary), `kuhn2` and `leduc2` (controls), all zero-sum, so
  the structural tax and the leak are 0 up to rounding (checked below).
- **Blueprints** (eight a game, trained here): vanilla CFR 10, 100 and 1,000 iterations;
  ES-MCCFR 10^4 and 10^6 iterations (seeds 1,300,831 to 1,300,838); CFR 1,000 on a card
  abstraction, lifted; CFR 1,000 mixed with 5% and 20% uniform. Their NashConv runs from 0.001
  (`kuhn2` es1e6) to 3.46 (`leduc3` cfr10), `results/analysis.md`, "Blueprints".
- **Roots**: Kuhn, every public state with a decision to come; Leduc, every round-2 start (R2)
  and every round-1 public state with a decision to come (R1; in `leduc3`, fewer than two raises
  so far). Only roots the blueprint reaches.
- **Arms** (each an update of one resolving player's strategy at one root):
  - FD-BR: the paper's resolver, the resolver's best response inside the subgame.
  - FD-U: our unsafe re-solve at full depth, the subgame solved for every player by Linear CFR
    (1,000 iterations on Kuhn, 500 on Leduc) from the players' blueprint ranges with our 0.1%
    prune.
  - DL-U: our depth-limited re-solve of round 1, leaves at the public card and, in `leduc3`,
    right after the round's second raise; four continuations a leaf (the blueprint and the
    blueprint biased toward fold, call or raise); every player in the hand picks in `leduc3`,
    the resolver's opponent only in `leduc2`; exact leaf values.
  - DL-BR: a stress arm, the resolver's best response in the depth-limited game.
- **Truth**: exact NashConv (NC) and Gap of the whole game before and after each update, by the
  `cfr` crate's walks.
- **Certificates**: the exact one on every update (every quantity on the full-depth subgame);
  for DL-U and DL-BR also the local one (every quantity in the depth-limited game, the only way
  a depth-limited search could compute it while playing).
- **Counts**: tau = 0.02 chips. Harmful: Delta NC > tau. Kept: bound at most tau. False accept:
  kept and harmful. False reject: not kept and not harmful. Violation: Delta NC above the bound
  (by more than 1e-9). The primary bound is B_NC = sum of the opponents' deficits plus the leak
  (Corollary 4) against Delta NC; B_cache, B_thm and B_dir (Theorem 1 and its corollaries)
  against Delta Gap are secondary.

## Checks

| Check | Largest |
| --- | ---: |
| Resolver's gain, from the subgame against the whole game | 4.3e-13 |
| Leak (Lambda), exact | 6.2e-15 |
| Structural tax (Theta), exact | 0 |
| Blueprint values, depth-limited game against the exact game | 3.6e-14 |
| Resolver's gain, depth-limited game against the exact game | 4.2e-15 |

Mutation checks during development: zeroing the deficits, or weighting entry sets by full
instead of counterfactual reach, each made the Theorem 1 test fail (and the second also the
end-to-end test), so the tests can see these mistakes.

## Result: full depth

**Verdict (pre-registered wording): valid for full-depth.** The exact certificate on all 11,600
updates of every arm in all four games (the depth-limited arms' updates included): 0 violations
of B_NC against Delta NC, and 0 of B_cache, B_thm and B_dir against Delta Gap. So no false
accept at tau.

| Game, arm (exact certificate) | Updates | Harmful | Kept | False accepts (95% CI of the rate) | False rejects / harmless | Share of the resolver's gain kept |
| --- | ---: | ---: | ---: | --- | --- | ---: |
| kuhn3 FD-BR | 168 | 103 | 39 | 0 [0, 0.035] | 26 / 65 (0.40) | |
| kuhn3 FD-U | 168 | 50 | 69 | 0 [0, 0.071] | 49 / 118 (0.42) | 15% |
| leduc3 FD-BR | 4,776 | 356 | 3,187 | 0 [0, 0.010] | 1,233 / 4,420 (0.28) | |
| leduc3 FD-U | 4,776 | 68 | 3,784 | 0 [0, 0.053] | 924 / 4,708 (0.20) | 10% |
| kuhn2 FD-BR | 48 | 42 | 2 | 0 [0, 0.084] | 4 / 6 | |
| kuhn2 FD-U | 48 | 13 | 27 | 0 [0, 0.247] | 8 / 35 (0.23) | 48% |
| leduc2 FD-BR | 560 | 286 | 137 | 0 [0, 0.013] | 137 / 274 (0.50) | |
| leduc2 FD-U | 560 | 20 | 422 | 0 [0, 0.168] | 118 / 540 (0.22) | 50% |

The share of the resolver's gain kept (exploratory, after the verdicts): the resolver's realized
gain summed over the kept updates, over the same sum over all updates. On 3-player Leduc the
check keeps 79% of the FD-U updates but they carry 10% of the gain: the kept updates are
mostly the ones that gained little (mean gain 0.0003 kept against 0.0024 over all).

What the full-depth arms did to NC (descriptive): FD-U lowers it on average on Leduc (mean
Delta NC -0.0030 on `leduc3`, 1.4% of updates harmful; -0.0224 on `leduc2`, 3.6%); FD-BR, the
paper's resolver, raises it most (mean +0.035 on `leduc3`, +0.175 on `leduc2`, largest +3.48).

## Result: depth-limited

**Verdict (pre-registered wording): not valid for our depth-limited search.** The local
certificate on the 496 DL-U and DL-BR updates (260 harmful): 158 violations, largest excess
0.92 chips, and 11 false accepts at tau.

| Game, arm (local certificate) | Updates | Harmful | Kept | False accepts (rate, 95% CI) | Violations | Largest excess | Largest Delta NC kept |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| leduc3 DL-U | 168 | 84 | 21 | 3 (0.036 [0.007, 0.101]) | 38 | 0.124 | 0.132 |
| leduc3 DL-BR | 168 | 119 | 10 | 1 (0.008 [0, 0.046]) | 71 | 0.852 | 0.023 |
| leduc2 DL-U | 80 | 17 | 42 | 5 (0.294 [0.103, 0.560]) | 16 | 0.561 | 0.041 |
| leduc2 DL-BR | 80 | 40 | 22 | 2 (0.050 [0.006, 0.169]) | 33 | 0.920 | 0.061 |

The same updates under the exact certificate: 0 violations, and few kept (11 of 336 on
`leduc3`, 19 of 160 on `leduc2`).

| Game, arm (exact certificate) | Updates | Harmful | Kept | False rejects / harmless | Mean exact B_NC | Mean local B_NC |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| leduc3 DL-U | 168 | 84 | 3 | 81 / 84 (0.96) | 0.514 | 0.161 |
| leduc3 DL-BR | 168 | 119 | 2 | 47 / 49 (0.96) | 0.635 | 0.228 |
| leduc2 DL-U | 80 | 17 | 13 | 50 / 63 (0.79) | 0.261 | 0.066 |
| leduc2 DL-BR | 80 | 40 | 6 | 34 / 40 (0.85) | 0.457 | 0.179 |

The local certificate was below the exact one on every one of the 496 updates. At round 1's
start (the agent's own first step below), the local certificate violated its bound on 6 of 24
DL-U updates in `leduc3` and 8 of 16 in `leduc2`; in `leduc2` it kept 7 of those 16, 3 of them
harmful.

**Why the local certificate fails.** The bound is the sum of the opponents' deficits: for each
opponent and each of its information sets at the subgame's start, how much more its best
response inside the subgame gets against the new strategy than the blueprint promised it. Inside
the depth-limited game, an opponent's best response can only choose among four continuations at
each leaf (and in `leduc3` at the second-raise leaf), so it misses most of what a real best
response would find past the leaf, and the deficits come out too small. Examples: `leduc3` DL-BR
on mix20, root "c", resolver 0: exact deficits [0, 0.943, 1.328], local [0, 0.159, 0.410],
Delta NC 1.27; `leduc2` DL-BR on cfr1000, root "r", resolver 1: exact 1.23, local 0.28, Delta
NC 1.20. The largest false accept: `leduc3` DL-U on cfr1000, root "cr", resolver 0, Delta NC
0.132 with a local B_NC of 0.014 (exact 0.174). The violations are spread over roots and
blueprints (`leduc3`: root "c" 20, "cc" 15, the round's start 15, "cr" 13, the rest fewer), so
this is the mechanism, not one odd spot. Only 2 of `leduc3`'s violations came from an opponent
whose local deficit was 0 while its exact one was above tau; in the rest the local deficits were
positive but too small.

## Sensitivity (no verdict)

Counts of the primary pairing at other tolerances (`results/analysis.md`, "Sensitivity"):

| tau | leduc3 FD-U exact: kept, FA | leduc3 DL-U local: kept, FA | leduc2 DL-U local: kept, FA | leduc3 DL-U exact: kept, FA |
| ---: | --- | --- | --- | --- |
| 0 | 40, 0 | 0, 0 | 5, 0 | 0, 0 |
| 0.005 | 2,769, 0 | 7, 1 | 17, 0 | 0, 0 |
| 0.02 | 3,784, 0 | 21, 3 | 42, 5 | 3, 0 |
| 0.05 | 4,411, 0 | 54, 4 | 52, 3 | 12, 0 |

No tolerance makes the local certificate a bound: its violations do not depend on tau.

## Exploratory: the search agent at lab scale (section 10, no verdict)

One seat plays a search agent (round 1 re-solved depth-limited from its start, every round-2
start re-solved at full depth on the ranges round 1 as played gives), the others the blueprint;
eight blueprints, every seat: 16 agents on `leduc2`, 24 on `leduc3`. Exact NashConv and each
opponent's best-response gain, against the agent and against the blueprint (the toy version of
the roadmap's "every exploiter against the search agent and against its own blueprint"); the
same agent gated (each step kept only if its certificate, local for round 1 and exact for
round 2, is at most tau). Full table: `results/agent_summary.md` (`agent_summary.py`).

- **The agent repairs weak blueprints and damages strong ones.** On the two strongest
  blueprints (CFR 1,000 and ES-MCCFR 10^6), NashConv rose on all 10 seats: on `leduc3` CFR 1,000
  from 0.070 to 0.19 to 0.29, and the best opponent's best-response gain against the agent was
  1.5 to 8 times its gain against the blueprint (`leduc2`: 7 to 12 times), while the agent's own
  seat gained 0.0005 to 0.010 chips. On the other six blueprints it lowered NashConv on 12 of 12
  seats in `leduc2` and 12 of 18 in `leduc3` (the abstraction blueprint got worse on all three
  `leduc3` seats).
- **Gating step by step softens it but does not stop it.** On the strongest blueprints the gated
  agent's NashConv still rose on all 10 seats, by 0.007 to 0.048, and the best opponent still
  gained 1.2 to 2.6 times as much as against the blueprint on `leduc3` (1.5 to 5.8 on `leduc2`):
  each step stays within tau, but `leduc3` has up to 192 round-2 steps a seat and their small
  rises add up. Over all agents the gated one kept about 40% of the seat's own gain (41% on
  `leduc2`, 40% on `leduc3`). Round 1's local certificate was above tau on all 24 `leduc3`
  seats, so the gated agent never kept round 1 there (7 of 16 on `leduc2`).
- **The step bounds add up as the paper says**: the agent's whole rise of NashConv stayed within
  the sum of its steps' exact certificates on all 40 agents (Corollary 4 with 7), and also within
  the sum with round 1's local certificate, which is loose here because the round-2 sums are.

Run: `results/run.log` (`leduc2` 6 s, `leduc3` 25 minutes of 4 cores, at 0818bac).

## Run notes

- `results/run.log`: the registered run at 4c99687 on 4 cores: `kuhn2` 1 s, `kuhn3` 2 s,
  `leduc2` 8 s, `leduc3` about 45 minutes in two parts. The container restarted during `leduc3`
  at 1,200 of 2,080 roots; the run was resumed with the same binary (built from 4c99687), which
  kept the 1,222 roots already complete (their lines kept as written) and ran the other 858.
  Resuming does not change the output: a fresh run and a resumed run of the same roots were
  byte-identical apart from timings, checked before the registered run (the entry-set sums use
  an ordered map since 4c99687 for exactly this).
- An earlier start of the registered run (before 4c99687) was deleted unread when that
  nondeterminism (the last bit of a deficit) was found, and everything was rerun.
- The smoke run (`kuhn3`, CFR 50 iterations, 54 lines in 0.1 s) was deleted unread.
- `results/<game>.jsonl`: one line an update (its arm, root, resolver, the truth and both
  certificates); `<game>_blueprints.jsonl`: the blueprints; `analysis.md` and `analysis.json`:
  `analyze.py`'s output; `agent_<game>.jsonl` and `agent_summary.md`: the exploratory agent.

## Limits

- **Toy games**: exact leaf values (no rollout or network noise), no rake (Theta = 0), no card
  abstraction inside the search, two rounds and small trees; our real searches cut much deeper
  trees with estimated leaves. A "valid" here is necessary, not sufficient, for real hands; "not
  valid" is enough to keep the local check off them (`PREREG.md`, section 7).
- **The depth-limited game** is ours (four biased continuations, leaves at the card), built like
  Phase 7's and S1b's searches but smaller. Another leaf rule (more continuations, a value
  network) could do better or worse; nothing here suggests a version with a few continuations
  that would be a bound.
- **Not run**: the paper's gadget resolvers, a raked game, six-max (out of scope at $0:
  `PREREG.md`, section 10).

## What it means for search on the S1b blueprint

- **The keep-or-revert check does not go onto real hands for any depth-limited solve in our
  search**: the two-player search's solves before the river (Phase 7's leaves), multiway turns
  (a leaf at the river's card) and any solve that stops before the end of the hand. The local certificate,
  the only one such a search could compute while playing, is shown not to be a bound for our
  kind of depth-limited resolving, and would have kept harmful updates (one raised NashConv by
  0.13 chips on a blueprint whose whole NashConv was 0.07).
- **Rivers** are full depth in our search, the case where the certificate held here. It could
  be computed on a river (the opponents' best responses inside the river subgame and the
  blueprint's values at its start), but before it goes onto real hands it would need: a raked
  version (Theta is positive under rake, never tested here), a check with the search's own
  abstraction and sampling noise, and a measure of what it costs, since here it kept only 10%
  to 50% of the resolver's gain. That cost in bb/100 is unknown, so under the quality
  safeguards it would go to Kevin before adoption.
- **For the search agent's robustness**, S0.4's other question, the exploratory agent above
  shows on toy games what the roadmap feared: on the strongest lab blueprints the ungated agent
  raised NashConv on every seat (on `leduc3` CFR 1,000, from 0.070 to as much as 0.29) and the
  best opponent's exploitation of it rose up to 8 times (12 on `leduc2`), for a gain of at most
  0.01 chips of its own; gating each step at tau cut the rise without removing it. Weaker
  blueprints were mostly repaired. Phase 7's heads-up search went the other way on real hands
  (LBR won less against it), and whether S1b's blueprint behaves like the strong or the weak lab
  blueprints is not known. So the roadmap's six-max measures (every exploiter against the
  search agent and against its blueprint, LBR6 against the searcher) have to be read, not
  assumed; they remain the way to see it at scale.
- **Nothing changes for S1b's plan**: the roadmap already makes the check conditional on this
  result ("the keep-or-revert check only if S0.4 shows it valid for this search"), so the
  leave-one-out row for the check simply has nothing to leave out. Section 1's rule stands: we
  never call our search "safe".
- **Kevin's decisions** (no money or gate involved): whether to try a river-only check (a raked
  lab version first, $0), and whether to open a research item on a certificate valid for
  depth-limited resolving (for example an opponent best response not confined to the leaf's
  continuations, or a bound on the values past the leaf). Neither is started.

## Files

- `PREREG.md`: the pre-registration.
- `analyze.py`: the registered analysis (run once); `agent_summary.py`: the exploratory agent's
  summary.
- `results/`: the outputs and logs above.
- `engine/crates/keeprevert`: the certificate, the updates, the runs and their tests
  (`README.md` there); the `s0_4` binary (`count`, `run`, `agent`).

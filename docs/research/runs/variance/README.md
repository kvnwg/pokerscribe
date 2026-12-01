# Variance: fewer hands for the same SE (1 Dec 2026)

Brief (Manager Fred, approved by Kevin at $0 on 1 Dec 2026): make paired comparisons need fewer
hands for the same standard error, without ever biasing a result. In order: find why six-max
AIVAT disagreed with the plain figure in the Phase 8 gate; measure what each tool cuts,
heads-up and six-max, and propose the cheapest combination; write a pre-registered validation
and run its local part. Everything here is offline, on our own agents (rule 4). Nothing was
spent; no gate, test or past result was changed.

## Summary

_Written once the runs are in._

## 1. Why six-max AIVAT disagreed with the plain figure

The Phase 8 gate, part 1, checked AIVAT on the real `six-lean` files before reading it
(`runs/phase8/README.md`, "AIVAT on six-max blueprints"): identical agents (64M among five
64M, 20,000 deals) within 2 SE of 0, and agreement (256M among five 64M, 50,000 deals),
AIVAT minus the plain figure deal by deal, within 2 SE of 0. Identical passed (-1.25 ± 1.62);
agreement failed, -2.33 ± 1.10, z -2.11. The gate then read the plain figure, as
pre-registered. ("Plain figure" in Phase 8 is the arena's main figure: duplicate play with
all-in equity. Below it is "main".)

Three possible causes, each tested:

### A real bias in six-max AIVAT: none found

**The code**, read for what could differ from heads-up (`engine/crates/arena/src/aivat.rs`).
Each correction is `v(after x)` minus the average of `v` over the outcomes, so it averages 0
whatever `v` is, provided the chances are the real ones and `v` doesn't depend on the outcome.
Checked one by one:

- Dead cards: the deck for the board cards leaves out every hole card, folded ones too
  (`Outcomes::new`), as the deal really is. Leaving folded cards in would be a six-max-only
  bias; it isn't there.
- Side pots and ties: paid by contribution level, as the engine pays (tested against it).
- The showdown tables cached per hand (`Showdowns`): built once per board size with the seats
  still in at the time; a later call with fewer seats in uses the same boards' shares for
  the smaller group, so the value doesn't depend on when the table was built.
- The preflop values: 2,000 boards drawn uniformly (Lemire's method in `below`, a partial
  Fisher-Yates) from a seed of the deal's own, independent of the agents' random numbers.
- The agents: `blueprint::seat` draws with `View::pick` from exactly the probabilities it
  reports (quantized in the file, but the same numbers both ways); its answers depend only on
  the view. 0 unexplained and 0 unknown decisions in every gate match.
- The deal's correction: in duplicate play the measured agent holds every seat of a deal
  once, and the deal's value is zero-sum, so its correction adds up to exactly 0 over a deal's
  rotations, heads-up and six-max alike (now a test, `arena/tests/rows.rs`). A mistake there
  could not show in a duplicate match, so it can't be the cause.

**The data, at 20 times the check's size.** _Written once the runs are in._

### A wrong SE: no

The SE of AIVAT minus main comes from one sample per deal (deals are independent: each has its
own seed). Across the 11 gate matches (`gate1_check.md`, from the gate's own reports) the z of
AIVAT minus main has a mean square of 0.90 (11 degrees of freedom, P = 0.54): the SEs are not
understated (an SE too small by a factor f would give about f squared). In the local runs the
z of 20 to 40 batches of deals have a mean square near 1 too (below), and the per-deal
differences have moderate tails (excess kurtosis 2 to 10), which at 20,000 deals and more
leaves the normal approximation sound.

### Chance: yes

- The failed match is the same lineup as G2's 256M step (256M among five 64M), which the gate
  played on two other seeds with 96,000 deals each: AIVAT minus main +0.33 ± 0.80 and +0.46 ±
  0.79. The three pooled: -0.17 ± 0.50.
- All 11 gate matches pooled: -0.22 ± 0.26 bb/100 (z -0.87).
- An unbiased AIVAT fails a 2 SE check 4.6% of the time, and one of two such checks 8.9% of
  the time. A |z| of 2.11 or more happens 3.5% of the time.

So the check failed by chance, at a bar (2 SE, one match of 50,000 deals) that gave about a 1
in 11 chance of failing an unbiased estimator and could only catch a bias of about 2 bb/100.
Nothing in the code needed fixing. The fix is the check: the validation below, which judges
each check at 3 SE rather than 2, fails an unbiased AIVAT less than 1 time in 10 over all of
a part's checks (about what Phase 8's two checks did), and rules out a bias of 0.3 bb/100 on
the real files, where Phase 8's could only see one of about 2. Two tests now pin what was
read by hand: `arena/tests/rows.rs` (AIVAT is the real chips less its corrections, and the
deal's correction adds up to 0 over a duplicate deal) and the slow
`six_max_aivat_has_no_bias_on_table_blueprints_at_scale` (identical and agreement checks on
trained table blueprints, 60,000 deals each, every night). The validation's local part ran
here; its cloud part waits for approval.

## 2. What each tool cuts

_Written once the runs are in._

## 3. The validation (pre-registered)

Written and committed before any of its matches was played (the exploratory runs of section
2 used seeds 9101 to 9199; the validation's are 9501 on, never used before). It replaces, for
every later gate, the Phase 8 check in section 1, and is built to be stricter where that
check was weak: it rules out much smaller biases (its runs are 10 to 120 times larger),
while failing an unbiased estimator less often per check (3 SE per rule, not 2).

**What it validates.** The arena's AIVAT exactly as committed in this PR (check-down values,
minimum-defense, the answers of agents that give them, 2,000 boards before the flop), on
duplicate play, for the agent at the lineup's first place, with shared randomness off and
on (section 2: on cuts the hands by about 30% more). The control variates of section 2 are
not part of it. With identical agents and shared randomness every replay of a deal is the
same hand and every figure is exactly 0, which tests nothing, so the identical checks are
played without it.

**The rules, per check** (a check is a match, or a set of matches pooled deal by deal):

| Check | Passes if |
| --- | --- |
| Played as planned | Seed, deals, shared randomness, table size and stack as in the plan; the files by their sha256 |
| Identical agents | AIVAT within 3 SE of 0, and AIVAT minus main within 3 SE of 0 |
| Agreement | AIVAT minus main and AIVAT minus the real chips, deal by deal, each within 3 SE of 0 |
| The SEs | The z of AIVAT minus main over independent batches of deals have a mean square inside the chi-squared 99.8% band (local: 40 batches a match, 0.45 to 1.84; cloud: the 80 matches, 0.58 to 1.56) |
| Decisions | No unexplained decision; no unknown decision for a blueprint agent |
| Bias bound (cloud) | AIVAT minus main pooled over every agreement match and repeat: |d| + 3 SE at most 0.3 bb/100 |
| Repeat | Each check passes again on fresh seeds |

The validation passes when every rule of every check passes. If one fails, AIVAT stays
reported only, the cause is looked for, and nothing is changed and run again on these seeds.

How often it fails an unbiased AIVAT: each z rule 0.27%, each SE rule 0.2%. Over the local
part's 12 matches (2 z rules and 1 SE rule each) at most about 8.5% (less, as the two z rules
of a match are correlated); over the cloud part's 8 checks (2 z rules each), its SE rule and
its bias bound about 4.7%. What it can catch: the cloud part's pooled bias bound has an SE of
about 0.04 bb/100 (36M deals), so a bias of 0.3 bb/100 fails it for certain and one of 0.15
fails its z rule about 3 times in 4. Phase 8's check (50,000 deals, SE 1.10) caught a bias of
2.2 bb/100 half the time.

The bound, 0.3 bb/100: a quarter of AIVAT's SE at the size the Phase 8 gate sized for an edge of
3 bb/100 (46,000 deals, SE about 1.2), so a bias inside it moves a gate's z by at most 0.25.

### The local part (this PR): the lab blueprints

`six_max_lab` files (section 2): six-max `bp/` (1M, 4M, 16M) and heads-up `hu/` (rich menu,
200bb; 1M, 4M, 16M), trained here with seed 1 (six-max on 3 threads, heads-up on 4;
multithreaded training doesn't repeat bit for bit, so `validation/files.sha256` records the
files played). Matches as in `local.json`, run by `validate_local.sh` and read by
`validate.py`:

| # | Check | Match | Shared randomness | Deals | Seed |
| --- | --- | --- | --- | ---: | ---: |
| L1 | Identical, six-max | 16M among five 16M | off | 500,000 | 9501 |
| L2 | Agreement, six-max | 16M among five 4M | off | 1,000,000 | 9502 |
| L3 | Agreement, six-max | 16M among five 4M | on | 1,000,000 | 9503 |
| L1r, L2r, L3r | Repeats | as L1 to L3 | as L1 to L3 | as L1 to L3 | 9511, 9512, 9513 |
| H1 | Identical, heads-up | 16M against 16M | off | 1,000,000 | 9521 |
| H2 | Agreement, heads-up | 16M against 4M | off | 1,000,000 | 9522 |
| H3 | Agreement, heads-up | 16M against 4M | on | 1,000,000 | 9523 |
| H1r, H2r, H3r | Repeats | as H1 to H3 | as H1 to H3 | as H1 to H3 | 9531, 9532, 9533 |

The local part checks the machinery on the real `six-lean` tree with blueprint agents; it
can't stand for the Phase 8 files themselves, whose strategies differ. So passing it lets the
cloud part go ahead; it doesn't by itself let a gate read AIVAT.

### The cloud part (not run: waits for approval and a cap)

On the Phase 8 files (`six-lean-1`: 64M, 256M, 1,024M, checked by the sha256 of
`runs/phase8/results/gate1/gate-summary.md`), with `blueprint table-match` built from this PR
(for `minus_actual` and `--rows`). Each check is 10 matches of its own seed, pooled deal by
deal, so the SE rule gets independent z:

| # | Check | Match | Shared randomness | Deals | Seeds |
| --- | --- | --- | --- | ---: | --- |
| C1 | Identical | 1,024M among five 1,024M | off | 10 x 300,000 | 9601 to 9610 |
| C2 | Agreement, the lineup that failed | 256M among five 64M | off | 10 x 600,000 | 9611 to 9620 |
| C3 | Agreement, the certified step | 1,024M among five 256M | off | 10 x 600,000 | 9621 to 9630 |
| C4 | Agreement, shared randomness | 256M among five 64M | on | 10 x 600,000 | 9631 to 9640 |
| C1r to C4r | Repeats | as above | as above | as above | 9651 to 9690 |

Size: 42M deals, 252M hands: about 17 minutes of matches at the gate's 245,000 hands a
second, 80 file loads of about 7 seconds (9 minutes), and the tools/cloud start (machine,
build, files from the bucket). About 50 minutes on one c4a-highcpu-64 Spot machine, about
$1.30 at the gate's $1.54 an hour; a cap of $3 would cover a restart. C2 against C4 also
measures shared randomness's cut on the real files.

If both parts pass, gate SEs may come from AIVAT for six-max blueprint files of this trainer,
shared randomness off or on (the plain figure always beside it), as the 28 Nov 2026 decision
allows. Any other kind of agent (the six-max search agent of Phase 8b, B0) needs its own
identical and agreement checks before a gate reads AIVAT on it.

## Files

- `gate1_check.py`, `gate1_check.md`: the 11 Phase 8 gate matches, AIVAT minus main.
- `explore.sh`, `explore/`: the exploratory runs (seeds 9101 on), their reports and
  `tools/variance.py`'s tables.
- `local.json`, `validate.py`, `validate_local.sh`, `validation/`: the validation's local part.
- `tools/variance.py`: every estimator's SE and the checks, from a match's rows.
- Engine: `arena::run_match_rows` and `--rows` in `arena` and `blueprint table-match` (every
  hand of one agent: real chips, main, AIVAT and AIVAT's corrections by kind,
  `arena::PART_NAMES`); `blueprint/examples/six_max_lab.rs` (the lab blueprints).
- Tests: `arena/tests/rows.rs`; `blueprint/tests/table_arena.rs`,
  `six_max_aivat_has_no_bias_on_table_blueprints_at_scale` (slow, nightly).

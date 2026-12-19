# Variance: fewer hands for the same SE (1 Dec 2026)

Brief (Manager Fred, approved by Kevin at $0 on 1 Dec 2026): make paired comparisons need fewer
hands for the same standard error, without ever biasing a result. In order: find why six-max
AIVAT disagreed with the plain figure in the Phase 8 gate; measure what each tool cuts,
heads-up and six-max, and propose the cheapest combination; write a pre-registered validation
and run its local part. Everything here is offline, on our own agents (rule 4). Nothing was
spent; no gate, test or past result was changed.

## Summary

- **Why six-max AIVAT disagreed with the plain figure in the Phase 8 gate: chance, not a
  bias.** Nothing in the code differs from heads-up in a way that could bias it. The same
  lineup on the gate's own two other seeds agrees (+0.33 ± 0.80 and +0.46 ± 0.79; the three
  pooled -0.17 ± 0.50), and the 11 gate matches together pool to -0.22 ± 0.26 with a z mean
  square of 0.90. The check that failed (2 SE, one match of 50,000 deals) fails an unbiased
  AIVAT about 1 time in 11 and could only see a bias of about 2 bb/100. The fix is a stronger
  check (section 3); two new tests pin what was read by hand.
- **What each tool cuts** (hands at equal SE, six-max and heads-up): AIVAT 0.48 and 0.48 of
  main; shared randomness a further 0.70 and 0.80 (lab); duplicate deals 0.67 and 0.59 of plain
  play; all-in equity 0.66 and 0.92; cross-fitted control variates 0.92 to 0.96 and 0.87 to
  0.88 of AIVAT; seat rotation nothing measurable.
- **Proposed: read AIVAT on duplicate play with shared randomness, main beside it.** It costs
  no hand and no second. A six-max gate at an edge of 3 bb/100 goes from 480,000 hands (80,000
  deals) to about 161,000 (27,000 deals); heads-up from 680,000 to about 544,000. Six-max: not
  for any gate until both parts of the validation pass. Heads-up gates already read AIVAT (28
  Nov 2026); shared randomness there is checked on the lab files only, so it is Kevin's call.
- **The validation**, pre-registered (commit 3fe7626) before any of its matches. **The local
  part passes**: 12 matches on lab blueprints, six-max and heads-up, identical and agreement,
  shared randomness off and on, each repeated on fresh seeds, 0 rules failed (section 3). The
  cloud part (the Phase 8 files, 42M deals, about 50 minutes and $1.30, cap $3 suggested) waits
  for approval; until it passes no gate reads AIVAT on six-max.
- **Closed by the validation**: 2 of the 8 independent exploratory matches had batches more
  spread than chance (p 0.008 and 0.004), with no mechanism found. The validation's 12 matches,
  on fresh seeds, gave batch z mean squares of 0.67 to 1.45 (mean 1.01): it did not recur.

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

**The data, at 20 times the check's size.** The validation's local part (section 3) played
the same checks on the lab blueprints at 1,000,000 deals a match. Six-max agreement, AIVAT
minus main: +0.12 ± 0.31 and +0.75 ± 0.31 (shared randomness off, the run and its repeat),
-0.11 ± 0.27 and -0.09 ± 0.27 (on); pooled +0.13 ± 0.15, an SE 7 times smaller than Phase 8's
check had. Identical agents: -0.51 ± 0.42 and -0.03 ± 0.42. Nothing six-max-specific shows.
These are lab files, not Phase 8's; the cloud part checks those.

### A wrong SE: no

The SE of AIVAT minus main comes from one sample per deal, and deals are independent: every
number of a deal comes from its own seed (checked here: a match's rows are the same bit for
bit on 1 thread and on 4, and a 20,000-deal match equals the first 20,000 deals of the
200,000-deal match on the same seed). Across the 11 gate matches (`gate1_check.md`, from the
gate's own reports) the z of AIVAT minus main has a mean square of 0.90 (11 degrees of
freedom, P = 0.54): the SEs are not understated (an SE too small by a factor f would give
about f squared). The per-deal differences have heavy tails (excess kurtosis 2 to 40 in the
lab runs), but at 20,000 deals and more their mean is close to normal.

One exploratory finding stays open. In 2 of the 8 independent exploratory matches the
batches of AIVAT minus main were more spread than random orders of the same deals give
(permutation p 0.008 and 0.004 at 10 batches, `explore/order_check.md`), and so were the real
chips and main, so it is not AIVAT's alone. Over the 8 together p is 0.02, for a statistic
chosen after seeing the first. With no way in the code for deals to depend on each other it
reads as chance; the validation's SE rule, fixed in advance, was the test. Its 12 matches
(40 batches each, fresh seeds) gave batch z mean squares of 0.67 to 1.45, mean 1.01, all inside
the band: the spread did not come back.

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
here and passes; its cloud part waits for approval.

## 2. What each tool cuts

Two sources:

- **The gates' own reports** (`hands.py`, `hands.md`): the sd of one hand for plain play,
  duplicate in real chips, main and AIVAT, on the real files. Six-max: the Phase 8 gate,
  part 1 (11 matches, 5.6M hands, 100bb). Heads-up: the Phase 7 gate (search against the
  blueprint at 200bb, 31 matches, 124,000 hands).
- **Every hand of exploratory matches** (`explore.sh`, `explore2.sh`, `explore3.sh`;
  `explore/variance.md` from `tools/variance.py`), for what a report can't show: AIVAT's
  corrections by kind, control variates, seat rotation, shared randomness, AIVAT without
  duplicate play. Played on lab blueprints (`six_max_lab`: the real `six-lean` tree at 100bb
  and the `rich` menu heads-up at 200bb, but 9 buckets a street; 1M, 4M and 16M iterations,
  seed 1) and on the arena's bots, 200,000 deals a six-max match and 500,000 heads-up. The lab
  files play much wilder than the real ones (they go all in far more often: all-in equity
  leaves 0.14 to 0.19 of plain play's hands there, 0.66 on the real files), so what carries
  over from the lab is a tool's ratio on top of main, not the hands.

Below, a ratio is hands at equal SE (below 1, fewer); "main" is the arena's main figure, the
one Phase 8's gate read.

| Tool | Six-max | Heads-up | Source |
| --- | --- | --- | --- |
| Seat rotation (each seat equally often) | 0.03% to 0.4% of one hand's variance lies between the seats: no measurable cut. It is there so the seats are balanced (no bias), not for the SE | 0.00% to 0.01%: none | lab rows |
| Duplicate deals (every rotation of a deal), real chips, over plain play | 0.67 (lab 0.70 to 0.77) | 0.59 | reports |
| All-in equity, duplicate to main | 0.66 | 0.92 | reports |
| **AIVAT**, main to AIVAT | **0.48** (0.43 to 0.55 by match; lab 0.45 to 0.54) | **0.48** (0.34 to 0.63 by match; lab 0.40 to 0.51) | reports |
| AIVAT by kind, the board cards (main to "duplicate+cards") | 0.89 to 0.94 | 0.85 | lab rows |
| ... and the agent's own actions | 0.68 to 0.77 | 0.62 to 0.67 | lab rows |
| ... and the others' actions (all of AIVAT) | 0.45 to 0.54 | 0.40 to 0.51 | lab rows |
| ... the deal's correction, in plain play | 1.00: none (check-down values see only the blinds) | 1.00: none | lab rows |
| Duplicate on top of AIVAT (plain play with AIVAT to duplicate with AIVAT) | 0.54 to 0.62 on the blueprints (0.40 with shared randomness) | 0.66 to 0.74 | lab rows |
| **Shared randomness**, the same deals with it on | **0.70** on AIVAT, 0.72 on main | **0.80** on AIVAT, 0.80 on main | lab rows |
| Control variates, cross-fitted, the best set (AIVAT's kinds and all-in equity), over AIVAT | 0.92 to 0.96 (blueprints), 0.92 to 0.93 (bots) | 0.87 to 0.88 | lab rows |
| Control variate main plus b (AIVAT minus main) | 1.00 (b about 0.97: AIVAT is already the best mix) | 1.00 (b 0.96 to 1.00) | lab rows |

The Python simulator for the rule engine (`tools/compare.py`, Phase 1) already uses its
best combination: duplicate deals, 6 replays that redeal the opponents, and luck where nobody
can bet again, at 0.42 of classic play's SE six-max (0.18 of the hands) and 0.38 heads-up
(0.14), for 1.17 and 1.41 times the CPU. B0 is shelved, so nothing was measured again there.

### The cheapest combination

**Read AIVAT on duplicate play with shared randomness, main beside it.** Neither costs a
hand or a second: every arena match already scores every hand with AIVAT (the Phase 8 gate
matches ran at 245,000 hands a second with it), and shared randomness is a switch
(`--shared-randomness on`). Reading AIVAT halves a six-max gate's hands; shared randomness
takes about 30% off what is left six-max and 20% heads-up (lab; the cloud part measures it
on the real six-max files). Hands for a 2.5 SE gate, on the real files' sd (`hands.md`),
shared randomness at the lab's ratio:

| Gate | Edge 3 bb/100 | 5 | 10 | 20 |
| --- | ---: | ---: | ---: | ---: |
| Six-max now (main) | 480,000 | 173,000 | 43,000 | 10,800 |
| Six-max, AIVAT | 229,000 | 83,000 | 20,600 | 5,200 |
| Six-max, AIVAT and shared randomness | 161,000 | 58,000 | 14,500 | 3,600 |
| Heads-up now (AIVAT, Phase 7) | 680,000 | 245,000 | 61,000 | 15,300 |
| Heads-up, AIVAT and shared randomness | 544,000 | 196,000 | 49,000 | 12,200 |
| (Heads-up on main, before 28 Nov 2026) | 1,411,000 | 508,000 | 127,000 | 31,700 |

Six-max hands divide by 6 for deals (each deal is played in 6 rotations), heads-up by 2. A
six-max gate at an edge of 3 bb/100 goes from 80,000 deals to 27,000, a third.

Not proposed:

- **Control variates**: 4% to 8% fewer hands than AIVAT six-max, 12% to 13% heads-up, for
  a fitted step that would need its own validation (weights fitted on other deals or
  frozen). Not worth it now; heads-up they are the next step if its gates grow costly.
  `tools/variance.py` keeps them measured.
- **AIVAT without duplicate play**: duplicate still cuts AIVAT's hands by a quarter to a
  half.
- **Seat rotation as a variance tool**: it has no measurable effect on the SE (it stays, for
  balance).

The lever left is AIVAT's value function. Its values are check-downs: the chips in the pot
shared by showdown equity, which knows nothing of the betting to come. That is why the deal's
own correction does nothing (1.00 in plain play) and why the others' actions, valued by the
answers the agents give, carry most of the cut. A value from the agents' own play (the
blueprint's expected values, or Phase 9's value networks) would correct the deal and every
action by what it is really worth. It changes AIVAT's v, so it would need the same validation
again; a project of its own, not measured here.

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

**Result: the local part passes** (`validation/result.md`, read by `validate.py` as committed;
0 of its rules failed). AIVAT minus main within 3 SE in all 12 matches (largest |z| 2.39, L2r);
AIVAT minus the real chips likewise (largest 1.79); batch z mean squares 0.67 to 1.45; no
unexplained or unknown decision. Pooled, AIVAT minus main: six-max agreement +0.13 ± 0.15,
heads-up agreement -0.58 ± 0.53, identical six-max -0.27 ± 0.30 and heads-up -1.16 ± 0.82. The
bias bounds (reported, not judged locally): 1.10 and 0.67 bb/100 six-max, 3.2 and 2.5
heads-up; the 0.3 bound is the cloud part's, on 36M deals. On fresh seeds the exploratory cuts
held: AIVAT's SE 0.64 to 0.69 of main's six-max and 0.63 to 0.67 heads-up, and shared
randomness 0.69 of the hands six-max (L3 against L2) and 0.82 heads-up (H3 against H2).

### The cloud part (run 2 Dec 2026: passed)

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

Ready to launch (not launched): `cloud.json` holds this plan as data, and
`tools/variance_cloud/job.py` plays it on a tools/cloud machine, checks the files by their
sha256 first, and judges every rule above from the `table-match` reports alone: pooling each
match's deals, mean and SE gives the deal-by-deal figures exactly (checked against the local
part's rows to 9 digits). `cloud-validation.env.example` has the settings and the $3 cap;
`LAUNCH_CLOUD.md` is Kevin's brief (the checks before launch, what to download, and what a
pass and a fail look like).

If both parts pass, gate SEs may come from AIVAT for six-max blueprint files of this trainer,
shared randomness off or on (the plain figure always beside it), as the 28 Nov 2026 decision
allows. Any other kind of agent (the six-max search agent of Phase 8b, B0) needs its own
identical and agreement checks before a gate reads AIVAT on it.

## 4. Approved (Kevin, 2 Dec 2026)

Both parts passed; the cloud part on the Phase 8 files: bias -0.041 ± 0.039 bb/100 over 36M
deals, batch z mean square 1.001, AIVAT needing 0.41 to 0.45 of the deals; $0.61 of the $3 cap
(`cloud/variance-result.md`, the job's own report, with every match's JSON beside it). 80 matches in
1,292 s (470 s of it loading files), peak memory 12.7 GB. Kevin approved AIVAT as a deciding figure for
promotion gates within the validated configurations, as a measurement improvement. The terms
are in `ROADMAP.md`, S0.1, "AIVAT approved"; in short:

- the estimator is frozen as validated, at commit b3ac14bc9a654c7413b4191000f3ee1b3ae70358:
  - `engine/crates/arena/src/aivat.rs` sha256
    `aad5ab6d868c57a6b0a15883cd65263ee759a40e2d4d5b358b9d3a1bea4c8d63`
  - `engine/crates/arena/src/luck.rs` sha256
    `3f2d9f6393ea1d33660bed587a1befef9a822c58e1b94745551f6519d33cf715`
- every AIVAT-decided pre-registration writes both hashes before any hand;
- the plain figure is reported beside it;
- these validation files stay unchanged;
- search agents, B0, a new value function and other formats or menus are validated separately
  first;
- the savings are measured on every run that uses it (`SAVINGS.md`).

### Addendum, 18 Dec 2026: the faster `aivat.rs`, the same output to the bit

Kevin approved (18 Dec 2026, evening ET) replacing the frozen `aivat.rs` with the version of
`../speed/README.md`, section 5 (`../speed/aivat_lazy_groups.diff`), applied in PR #296. It
changes how the showdown tables are computed (one set of boards a deal and street for every set
of players still in; a group of seats' shares made when a pot asks for it), not what they are:
every figure is the same to the bit.

- `engine/crates/arena/src/aivat.rs` sha256 is now
  `bb41ce68744361ec365f6aef8dad690c0c51482a1aae1635b5112805aff46d72` (the one above until
  PR #296).
- `engine/crates/arena/src/luck.rs` is unchanged:
  `3f2d9f6393ea1d33660bed587a1befef9a822c58e1b94745551f6519d33cf715`.

The evidence (`../speed/applied/`, $0, a cloud session's container, main's file against the new
one): `cargo test --release` in `engine/` passes on both (1,084 tests on main's file, the same
1,084 and the tie-share check on the new one), the pinned AIVAT-on hashes included (bots and small
trained blueprints, heads-up to six-max, raked, antes, one to four threads); the 100,000-deal
AIVAT-on reports on the lab blueprints S and M equal main's in all 129 figures, and every hand's
AIVAT score and corrections (600,000 hands an arm) have the same sha256; two six-max bot matches
give equal reports; and 43,639 shares from three-, five- or six-way ties equal the old loop's to
the bit.

So the validation above, and the limps validation (`limps/`), carry over to the new file
unchanged: it gives the same estimate on every hand. Pre-registrations written after this cite
the new hash. Completed and running experiments keep the old one (their commits pin the file):
`limps/PREREG.md`, `limps/limps.json` and `limps/run.sh` stay as they are, so `run.sh`
reproduces that run only at its own commit. The validation files of this folder stay unchanged.

## Files

- `gate1_check.py`, `gate1_check.md`: the 11 Phase 8 gate matches, AIVAT minus main.
- `limps/`: the separate validation for limp menus (18 Dec 2026, lab, $0): `limps/README.md`.
- `explore.sh`, `explore/`: the exploratory runs (seeds 9101 on), their reports and
  `tools/variance.py`'s tables.
- `local.json`, `validate.py`, `validate_local.sh`, `validation/`: the validation's local part.
- `cloud.json`, `cloud-validation.env.example`, `LAUNCH_CLOUD.md`, and
  `tools/variance_cloud/` (the job and its tests, on a fake engine): the cloud part, ready.
- `tools/variance.py`: every estimator's SE and the checks, from a match's rows.
- Engine: `arena::run_match_rows` and `--rows` in `arena` and `blueprint table-match` (every
  hand of one agent: real chips, main, AIVAT and AIVAT's corrections by kind,
  `arena::PART_NAMES`); `blueprint/examples/six_max_lab.rs` (the lab blueprints).
- Tests: `arena/tests/rows.rs`; `blueprint/tests/table_arena.rs`,
  `six_max_aivat_has_no_bias_on_table_blueprints_at_scale` (slow, nightly).

# Strategy experiments

Every strategy option is a key in `app.poker.advice.TUNING`. The defaults are the frozen
baseline in `baseline_tuning.json` (a test checks that they match). An option becomes a
default only with credible paired evidence:

- an improvement of at least 2.5 standard errors on the default mixed table, and
- no significant loss on the fish247 table (bots like the ones on 247 Free Poker), and
- for stack-depth options, also no significant loss with tournament-like stacks, and
- from Phase 1 on, no significant loss on any held-out table (`heldout`, `regulars`,
  `switchers`, `wildcards`), which no option may be tuned on.

Whoever changes a default writes the new baseline to `baseline_tuning.json` and adds the
evidence here.

## How the numbers were made

`python tools/compare.py '<overrides>' <hands> --tables <tables> [--stacks even|uneven|tourney] [--profiles]`

**Replaying a run from before 23 Dec 2026** needs `--shared-cards` (`tools/compare.py` and
`tools/battery.py`): those runs dealt every table of one seed the same cards, and the commands
below don't name the option. New runs never use it: each table now has its own cards.

Every row under Results was made before Phase 1, with what is now `--method classic`, whose
raw difference gives exactly those numbers again (a test pins two runs). From Phase 1 on the
default is duplicate deals with the luck adjustment and replays; see "Phase 1" below.

- Paired simulation, seed 101: both variants get the same cards, the same stacks and the
  same bot decisions. The hand is played with the base variant. When the other variant
  would act differently somewhere, the hand is replayed with it. The difference and its
  standard error (SE) come from the per-hand differences.
- 6-max, blinds 1/2. Stacks:
  - `even`: everyone 100 big blinds.
  - `uneven`: bots 15 to 250, the app 100.
  - `tourney`: bots 8 to 70, the app 8 to 150.
  - Short bots (15bb or less) go all in instead of raising small.
- `--profiles`: the app learns each bot's style from the hands, as in watch mode. It uses
  `profiles.update` on every action it can see and `profiles.annotate` before `advise`, so
  the profile-based exploits are measured, not assumed.
- Win rates are in big blinds per 100 hands (bb/100). "Differ" counts the hands where the
  two variants acted differently. Only those hands carry the difference.
- No run had any always-wrong instruction. The simulator's checks found none:
  - folding when checking is free;
  - a bet or raise with no amount;
  - a deep weak all-in;
  - a weak all-in at 25bb or more while a big stack is in;
  - folding the nuts on the river.

## Results

| Option | Stacks | Table | Hands | Differ | Difference (bb/100) | Decision |
|---|---|---|---|---|---|---|
| `push_chart` | tourney | mixed | 2000 | 22 | +3.0 ± 2.0 | off |
| | tourney | stations | 2000 | 19 | -0.4 ± 2.1 | |
| | tourney | maniacs | 1000 | 5 | -0.4 ± 1.5 | |
| | tourney | fish247 | 1000 | 8 | +0.1 ± 2.0 | |
| `reshove` | tourney | mixed | 1000 | 3 | -2.8 ± 3.6 | off |
| | tourney | fish247 | 1000 | 1 | -0.8 ± 0.8 | |
| `bully` | uneven | mixed | 1000 | 3 | +0.6 ± 0.7 | off |
| `commit: 1.0` | even | mixed | 1500 | 2 | -1.4 ± 1.4 | off |
| | even | stations | 1500 | 0 | 0.0 | |
| `semibluff_turn: "combo"` | even | mixed | 1500 | 6 | -1.0 ± 1.0 | see below |
| | even | fish247 | 1500 | 13 | +1.2 ± 1.5 | |
| `semibluff_turn: "never"` | even | mixed | 1500 | 7 | -1.3 ± 1.0 | off |
| | even | fish247 | 1500 | 20 | -0.9 ± 1.9 | |
| `ev_sizing` (time-limited maths, see note) | even | mixed | 1000 | 41 | +5.3 ± 11.2 | see below |
| | even | fish247 | 1000 | 65 | +2.4 ± 2.3 | |
| `ev_sizing`, with profiles | even | mixed | 3000 | 149 | +5.0 ± 6.0 | off |
| | even | fish247 | 3000 | 204 | -1.1 ± 7.7 | |
| `semibluff_turn: "combo"`, with profiles | even | mixed | 2000 | 4 | -0.8 ± 0.9 | off |
| | even | fish247 | 2000 | 0 | 0.0 | |
| `push_chart` (26 Nov, seed 101) | tourney | mixed | 20000 | 243 | +0.6 ± 0.6 | off |
| | tourney | fish247 | 20000 | 229 | -0.2 ± 0.6 | |
| | tourney | stations | 20000 | 191 | +0.3 ± 0.7 | |
| | tourney | maniacs | 20000 | 153 | +0.7 ± 0.6 | |
| `committed_raise: 0.25` (26 Nov, seed 101, `--short-raise`) | tourney | mixed | 20000 | 343 | +0.7 ± 1.0 | off |
| | tourney | fish247 | 20000 | 90 | -0.2 ± 0.5 | |
| | tourney | stations | 20000 | 85 | -0.8 ± 0.5 | |
| | tourney | maniacs | 20000 | 399 | +0.6 ± 1.2 | |

Note on the first `ev_sizing` run: its sizing maths used a time limit, not a fixed number
of samples, so that run was not exactly repeatable. The simulator now fixes the sample
count for it too (`variant` in tools/simulate.py). The profile runs above it use that.

`committed_raise` (added 26 Nov after Kevin's K9 hand: a 247 bot raised to 30 of its 100 at
5/10): facing one raise from a committed short stack, decide on the whole effective stack against
the push-or-fold range for the raiser's seat. Measured with `--short-raise` (short bots raise small
instead of moving all in, as that 247 bot did); without it the simulator never makes the spot (0 of
2000 hands differ). Neither it nor `push_chart` (Kevin's Q8 offsuit with 5 big blinds) is
significant over 20000 hands; `committed_raise` leans negative against stations (1.6 SE), whose
short raises are tighter than the charts assume. Both stay off. One "folded the best possible
hand" appeared on the stations table in both runs; it is B0's (the base variant's count).

Not run, so they stay off: `eff_push`, `commit` with tournament stacks, `commit_draws`,
`geometric`, `river_ip_call_share`, `balanced_river`, `bucket_sizing` / `small_bet_from`,
`oop_lead`, and `bully` with tournament stacks. They were stopped by the instruction to
finish only the runs in flight.

## Decisions

Nothing met the evidence rule, so every default stays at the baseline. Each option is
still there as an experiment flag in TUNING, with its own tests.

- **`ev_sizing`**: off.
  - It picks bet and raise sizes by expected value, with fold equity. This was the user's
    request that big raises scare opponents off.
  - Results: +5.0 ± 6.0 on mixed and -1.1 ± 7.7 on fish247 (3000 hands each, with
    profiles). That is under 1 SE either way.
  - Sizing changes about 5 to 7% of hands, and those hands swing a lot, so a credible
    answer needs far more hands, roughly 30000 per table.
- **`semibluff_turn: "combo"`**: off.
  - On the turn it semi-bluffs only with 12 or more outs, or against a player who folds a
    lot. It is short of the bar on mixed: -1.0 ± 1.0 and -0.8 ± 0.9.
  - On fish247 it was +1.2 ± 1.5 without profiles. With profiles nothing differs, because
    the 247-style bots are all labelled stations.
  - The user's spot is covered by the bug fix that does stay on: no semi-bluffs into a
    player labelled a station, on any street. After about a dozen hands each, the 247
    bots carry that label.
- **Bug fixes kept** (not strategy changes):
  - no semi-bluffs into a player labelled a station;
  - the reason names the draw and its chance to hit, for example "flush draw (about 1 in
    5 to hit on the river)".
- **Stack-depth options** stay off: `push_chart`, `reshove`, `bully`, `commit`. They
  change very few hands at these stacks (1 to 22 per 1000 to 2000), and none reached 2.5
  SE. `reshove` and `commit` were slightly negative.

## Profiles check

150 hands on the mixed table with `--profiles`. Each bot ended up with a label that
matches how it actually plays:

| Bot | Learned label | VPIP | PFR |
|---|---|---|---|
| station | station | 45% | 7% |
| nit | nit | 13% | 9% |
| tag | nit | 14% | 10% |
| lag | tag | 18% | 13% |
| maniac | maniac | 53% | 33% |

The simulator's "tag" and "lag" bots play tighter than their names. Their VPIP setting
applies only when nobody has raised; against raises they mostly fold. So the labels follow
their real frequencies, which is what the advice should react to.

Over 2000 to 3000 hands the labels were:

- station, nit and tag right;
- the lag bot labelled tag (VPIP 28%, PFR 20 to 21%), just under the lag line once the
  small-sample prior is counted;
- the maniac labelled lag (VPIP 49%), just under the 50% maniac line;
- all five fish247 bots labelled station (VPIP 32 to 34%, PFR 4 to 5%).

## Phase 1: comparing with less luck (26 Nov 2026)

The roadmap's Phase 1 gate: the standard error (SE) per comparison at least halved. What was
built, what was measured, and the decision.

### What was built

- **Duplicate deals** (`--method duplicate`): each deck is played six times with the players
  moved one seat on each time, so the app and every bot hold each seat's cards from that
  seat's position once.
- **A seed per bot decision** (also `--method keyed`, without the rotation): a bot's n-th
  decision on a street draws the same random numbers in both variants, whatever happened
  before it.
- **Luck adjustment** (`tools/luck.py`, after AIVAT): each board card's luck is taken out of
  the hand's result. The value of a moment is exact (the simulator knows every hole card)
  and mixes two values: what the app wins if the hand is checked down, and the same as if
  everyone still in had also put in their chips behind. The mix weights (by street and SPR
  band) were fitted once on seed 505 training hands and frozen. Each correction averages
  exactly zero, so the adjustment is unbiased (tests check this card by card).
- **Replays from where the variants part** (`--resample 6`): each hand where they differ is
  played five more times from that decision with fresh bot random numbers and board cards
  (the same for both), and the six results are averaged. Unbiased, since which hands get
  replayed depends only on what happened before they part.
- Standard errors count a deck's six hands as one unit; `--jobs N` splits a run over
  processes with identical results; `--save` keeps every hand's numbers.

### The gate

Rule, written in `runs/phase1_gate.sh` before each run: for 8 comparisons, r = SE of the new
way over SE of the classic raw difference, 3000 hands each, fresh seeds. Pass if the
geometric mean of r is at most 0.5, no r is above 0.75, and the new way takes at most 1.25
times as long. The estimator was improved twice, each time fixed before the seed it was
judged on.

| Comparison | Run 1: seed 303, checked down | Run 2: seed 404, frozen weights | Run 3: seed 404, with replays |
|---|---|---|---|
| `ev_sizing`, mixed | 0.90 | 0.68 | 0.49 |
| `ev_sizing`, fish247 | 0.58 | 0.94 | 0.78 |
| `bet_size: 0.5` | 0.80 | 0.90 | 0.57 |
| `semibluff_turn: "never"` | 1.09 | 0.43 | 0.48 |
| `texture_sizing` | 0.47 | 1.51 | 1.01 |
| `push_chart`, tourney | 0.33 | 0.43 | 0.42 |
| `stab: 0.0` | 0.38 | 1.05 | 1.29 |
| `commit: 1.0` | no hand differs | no hand differs | no hand differs |
| **Geometric mean** | **0.60** | **0.77** | **0.66** |
| Largest | 1.09 | 1.51 | 1.29 |
| Time, new / classic | 0.90 | 1.05 | 1.05 |

**All three runs fail.** Runs 2 and 3 are the same seed-404 runs (made with the replays),
so they share one time ratio. Full tables: `runs/phase1_gate/summary.md` and
`runs/phase1_gate_404/summary.md`.

### What the numbers say

1. **Ratios across methods are too noisy to settle this at 3000 hands.** The difference is
   zero in 94 to 99.5% of hands, and the five biggest hands carry 80 to 90% of the variance,
   so an SE from one run can easily be off by half. `texture_sizing` went from 0.47 on one
   seed to 1.51 on the other. Duplicate and classic deals play different hands, so their
   ratio carries that noise twice.
2. **On the same hands the gain is steady**: SE as a share of the raw SE, duplicate runs.

   | Seed | Checked down | Frozen weights | With replays |
   |---|---|---|---|
   | 303 | 0.75 | 0.71 | (not run) |
   | 404 | 0.72 | 0.70 | 0.60 |

   0.60 means 2.8 times fewer hands for the same precision. It is largest where the money
   goes in before the river (`push_chart`: 0.32) and smallest where it does not
   (`stab: 0.0`, 18 hands differ: little or no gain).
3. **Seat rotation and keyed bots show no measurable effect on paired comparisons**:
   duplicate raw over classic raw has a geometric mean of 0.80 on seed 303 and 1.11 on seed
   404. In hindsight that fits: both variants already get the same cards, which is what
   rotation is for. The six hands of a deck are not correlated either (clustered and
   independent SEs agree within 8%).
4. **The plain checked-down adjustment can add variance.** In seed 303's classic runs it
   made four of eight SEs bigger. Example (hand 2742, `bet_size: 0.5`): the base variant
   went all in on the turn as a 72% favourite (adjusted to its equity, +42 bb); the other
   bet small, the flush card came, and it called off its stack after it. Both lost 100 bb,
   but only the first loss was corrected. The all-in value mix fixes part of this.
5. **Where the variance left is** (`runs/phase1_variance_split.py`, seed 303, 1200 hands,
   each differing hand replayed 6 times from where the variants part):

   | Comparison | After the split, raw | After the split, luck-adjusted | Fixed before the split, luck-adjusted |
   |---|---|---|---|
   | `ev_sizing`, fish247 | 50% | 13% | 87% |
   | `bet_size: 0.5`, mixed | 53% | 51% | 49% |
   | `ev_sizing`, mixed | 85% | 88% | 12% |

   "After the split" is board cards and bot random choices still to come; the replays
   shrink it. "Fixed before the split" is above all the bots' hole cards, which decide how
   they answer each bet (on fish247, where the bots are nearly deterministic, that is almost
   everything). Neither the luck adjustment nor the replays can touch it.

### Decision

- **The Phase 1 gate is not passed. Phase 2 does not start.** Runs 1 to 3 failed; run 4
  (below) fails on one of its three conditions.
- After run 3, AIVAT's imaginary observations for the bots were built and the replays were
  made to redeal the opponents' cards (next sections). Run 4 used the redeal.
- Comparisons now default to the run 4 method: duplicate deals, 6 replays from the split
  that redeal the opponents, and luck only where nobody can bet again. It is unbiased
  (checked on large runs later: Phase 1 check, the replays against the raw difference), has
  about 0.4 of the classic SE, and costs about 1.2 times the CPU. Use the "replayed 6
  times" figure, and `--jobs 4`. `--method classic` rebuilds every earlier row.
- Bug fixed on the way: treys gives a royal flush class 0, so a royal flush on the board
  looked like the player's own improvement over it (`hands.category` now returns 1 for
  every straight flush; regression test in `test_poker_math.py`).

### The opponents' cards (after run 3)

What was left after run 3 was mostly the bots' hole cards (point 5 above). Two tools go
after it. Both condition on everything up to the split, so they only touch the 1 to 6% of
hands where the variants differ.

**Imaginary observations** (`tools/hidden.py`, AIVAT's method for players whose strategy is
known). Used when the variants part heads-up after the flop:

- The opponent's class: the pairs it could hold, given everything before the split. They
  are the hands with which `bot_decide`, run again with the recorded seeds, makes exactly
  its moves. Given the split they are equally likely (a uniform deal, and a bot's move is a
  function of its cards once its random numbers are fixed).
- After the split the bot's random numbers are fresh. So each of its moves has a known
  probability for each hand in its class: `move_probs`, worked out from `bot_decide`. It
  matches 4,000 seeded runs of the bot (mean z squared 0.94).
- Each variant's result is replaced by:
  - the average result over the class hands still consistent at the end,
  - minus a correction at each of the opponent's moves and at each board card: the value
    of what happened minus the expected value.
  
  Each correction averages zero, so the estimate is unbiased whatever value is used.
- Checked exactly (`app/tests/test_hidden.py` and exhaustive scripts): deal every class hand
  to the opponent, and every runout still to come. The average estimate then equals the
  average result to 10^-15, for splits on the river, the turn and the flop (7,992 deals),
  and also with arbitrary value weights.
- Where it helps and where it doesn't:
  - Strong where the bots play by their cards: fish247, 0.44 of the raw SE against 0.84
    for replays alone (seed 303).
  - Weak where the money goes in later (the mixed table). Its values are checked-down
    values, which can't foresee the stacks going in after a card or a bet, so a late swing
    lands in one correction. Fitting value weights helped little, even in sample.

**Redealt replays** (`compare.py --redeal`):

- What changes: the replays from the split also deal each bot still in a fresh hand drawn
  from its class (all live bots together, no card twice).
- Why it's unbiased: given the split, every assignment is equally likely, and the hand up
  to the split comes out exactly the same (a test checks it). So each replay is a fresh draw
  of the rest of the hand, opponents' cards included, and the average keeps the expected
  value.
- It needs no value function, works for multiway and preflop splits, and costs no more than
  the replays.
- Why this isn't the same as playing more hands: it averages over the opponents' cards only
  in the hands that differ, which are the only ones that carry the difference.

Exploration on seeds 303 and 404 (1500 hands each), same hands, SE as a share of the raw
SE (`runs/phase1_redeal/summary.md`):

| Estimate | Geometric mean (14 cells) | Largest cell |
|---|---|---|
| Replays (run 3), raw | 0.65 | 1.04 |
| Replays, luck-adjusted | 0.61 | 1.02 |
| Redealt replays, raw | 0.46 | 0.97 |
| Redealt replays, luck-adjusted | 0.39 | 1.00 |
| Redealt replays, luck only where nobody can bet again | 0.39 | 1.22 |

- The last one was chosen for run 4. Pooled over the two seeds per comparison it was the
  best: about 0.39 overall, worst comparison about 0.77 (`semibluff_turn: "never"`).
- The full luck adjustment blew up on one comparison (`stab: 0.0`, seed 303: 0.98 of raw).
  Correcting one variant's board luck but not the other's breaks the cancellation that
  common cards give. Even exact corrections can do that, as `texture_sizing` on seed 303
  shows.
- On top of the redeal, the hidden-cards estimate did not help consistently.

### Gate run 4

Rule (`runs/phase1_gate4.sh`, committed before any hand on its seeds was played):

- The new way: redealt replays with luck only where nobody can bet again, on seeds 606 and
  707.
- The old way: classic raw, on seeds 303, 404, 606 and 707.
- r is the ratio of their sd per hand, pooled over seeds. A single 3000-hand run's SE can
  be off by half, which is why the sd is pooled.
- The same three conditions as before: geometric mean at most 0.5, no r above 0.75, CPU per
  hand at most 1.25 times classic.

| Comparison | Hands, new / old | New way (bb/100) | Old way (bb/100) | r |
|---|---|---|---|---|
| `stab: 0.0` | 6000 / 12000 | -0.5 ± 0.4 | -5.2 ± 2.3 | 0.12 |
| `push_chart`, tourney | 6000 / 12000 | -0.0 ± 0.2 | -0.3 ± 0.9 | 0.17 |
| `ev_sizing`, fish247 | 6000 / 12000 | +2.5 ± 1.4 | +2.8 ± 2.9 | 0.35 |
| `ev_sizing`, mixed | 6000 / 12000 | +2.0 ± 1.3 | +1.1 ± 2.4 | 0.39 |
| `bet_size: 0.5` | 6000 / 12000 | -2.3 ± 1.3 | -3.5 ± 2.3 | 0.40 |
| `texture_sizing` | 6000 / 12000 | -1.9 ± 1.1 | -0.8 ± 1.6 | 0.51 |
| `semibluff_turn: "never"` | 6000 / 12000 | -2.5 ± 1.1 | -3.1 ± 0.9 | 0.80 |
| `commit: 1.0` | 6000 / 12000 | +1.3 ± 1.1 | -0.1 ± 0.4 | 2.02 |

Geometric mean of r: **0.42** (passes, at most 0.5). CPU per hand: **1.17** times classic
(passes, at most 1.25). Largest r: **2.02** (fails, at most 0.75). **Run 4 fails**, on the
third condition only.

- `commit: 1.0` changes almost nothing:
  - Of 12000 old-way hands, 7 differ and 2 differ in the result (-39 and +26 bb).
  - Of 6000 new-way hands, 4 differ and 2 differ by more than 3 bb (+16 and +65).
  - Both SEs come from those few hands, so their ratio carries almost no information.
  - The rule left out only comparisons in which no hand differs, so it counts.
- `semibluff_turn: "never"`: about 1 hand in 130 differs (47 of 6000 new, 86 of 12000 old).
  What's left is how much the true effect varies from hand to hand given the split. No
  method that conditions on the split can take that out.
- On the six comparisons where many hands differ, the SE is 0.12 to 0.51 of classic: more
  than halved everywhere except `texture_sizing` (0.51).
- Even with `commit` left out, `semibluff_turn: "never"` (0.80) fails the third condition;
  its exploration cells gave 0.76 and 0.77, so that is not chance.
- So the gate as written is not passed, and Phase 2 does not start.
- Read as "halved on average", it is passed (0.42, 5.7 times fewer hands for the same
  precision).
- Which reading counts, or whether to change the rule (for example, judge only comparisons
  in which at least 1% of hands differ, or drop the per-comparison condition), is Kevin's
  decision, to be written down before any further gate run.
- Share of hands that differ in run 4 (new / old): `ev_sizing` fish247 5.6% / 5.1%,
  `bet_size: 0.5` 4.1% / 4.2%, `texture_sizing` 4.1% / 4.2%, `ev_sizing` mixed 3.9% / 4.0%,
  `push_chart` 1.4% / 1.1%, `semibluff_turn: "never"` 0.8% / 0.7%, `stab: 0.0` 0.5% / 0.7%,
  `commit: 1.0` 0.07% / 0.06%.
- A 1% cutoff would set aside three comparisons. Two are the failing ones; the third,
  `stab: 0.0`, passes anyway (0.12). Any such rule is chosen after seeing run 4, so it should
  be confirmed by a run on fresh seeds before Phase 2.

**Decision (Kevin, 26 Nov 2026, after run 4):** judge only comparisons in which at least 1%
of hands play differently, and confirm on fresh seeds.

### Gate run 5

Rule (`runs/phase1_gate5.sh`, committed before any hand on its seeds was played):

- The new way: as in run 4, on seeds 808 and 909 (never used before).
- The old way: classic raw, pooled over seeds 303, 404, 606, 707, 808 and 909.
- Judged: the comparisons in which at least 1% of the new way's hands differ (seeds 808 and
  909 together).
- Pass:
  - geometric mean of r over those at most 0.5;
  - none of them above 0.75;
  - CPU per hand at most 1.25 times classic, over all eight comparisons.
- If run 5 passes, the Phase 1 gate is passed. Run 4 would also pass this rule (0.34; largest
  0.51; CPU 1.17), but it was used to choose the rule, so it doesn't count.

Result (`runs/phase1_gate5/`, `summary.md`). Hands: 6000 new way (seeds 808 and 909), 18000
old way (seeds 303 to 909).

| Comparison | Hands that differ, new | New way (bb/100) | Old way (bb/100) | r |
|---|---|---|---|---|
| `push_chart`, tourney | 1.07% | -0.1 ± 0.2 | -0.6 ± 0.7 | 0.153 |
| `ev_sizing`, fish247 | 5.55% | +3.6 ± 1.6 | +1.6 ± 2.2 | 0.434 |
| `ev_sizing`, mixed | 4.27% | +0.5 ± 1.9 | +1.1 ± 1.9 | 0.583 |
| `bet_size: 0.5` | 4.45% | -2.5 ± 2.2 | -3.3 ± 1.7 | 0.734 |
| `texture_sizing` | 4.45% | -3.0 ± 1.6 | -0.9 ± 1.3 | 0.751 |
| Not judged (under 1%): `stab: 0.0` | 0.87% | -2.9 ± 1.2 | -5.3 ± 1.8 | 0.381 |
| Not judged: `semibluff_turn: "never"` | 0.78% | -1.6 ± 0.8 | -2.3 ± 0.8 | 0.572 |
| Not judged: `commit: 1.0` | 0.12% | +0.8 ± 1.1 | -0.4 ± 0.4 | 1.453 |

Geometric mean of r over the five judged: **0.46** (passes, at most 0.5). CPU per hand:
**1.24** times classic (passes, at most 1.25). Largest judged r: **0.7507**, `texture_sizing`
(fails, at most 0.75). **Run 5 fails**, on the third condition, by 0.0007. `summary.md` shows
it rounded to 0.75.

- `bet_size: 0.5` (0.734) is just under the bar too.
- Nothing in the method changed between runs 4 and 5, yet the same comparisons moved a lot:
  `bet_size: 0.5` from 0.40 to 0.73, `texture_sizing` from 0.51 to 0.75, `ev_sizing` on mixed
  from 0.39 to 0.58. An sd estimated from 6000 hands with a few large results is itself noisy.

How much one run moves by chance (`runs/phase1_gate5_noise.py`, output in
`phase1_gate5/noise.md`). It was worked out after run 5's result was seen, so it describes the
runs and tests nothing.

| Comparison | Run 4 | Run 5 | Both pooled | 95% of runs like run 5 |
|---|---|---|---|---|
| `push_chart`, tourney | 0.17 | 0.15 | 0.16 | 0.12 to 0.20 |
| `ev_sizing`, fish247 | 0.35 | 0.43 | 0.41 | 0.30 to 0.56 |
| `ev_sizing`, mixed | 0.39 | 0.58 | 0.50 | 0.33 to 0.72 |
| `bet_size: 0.5` | 0.40 | 0.73 | 0.61 | 0.42 to 0.83 |
| `texture_sizing` | 0.51 | 0.75 | 0.65 | 0.43 to 0.95 |

- Pooled: the new way's 12000 hands of runs 4 and 5 (seeds 606, 707, 808 and 909) over the
  old way's 18000.
- Last column: 2000 runs of run 5's size drawn with replacement from the pooled hands, with
  the same decks for every comparison, as fresh seeds would give.
- In those draws run 5's rule passes its two r conditions 67% of the time: the geometric
  mean in 93%, the largest r in 69% (`texture_sizing` is above 0.75 in 24% of draws,
  `bet_size: 0.5` in 11%). The CPU condition comes on top: 1.17 in run 4 and 1.24 in run 5,
  against 1.25.
- So if the pooled numbers are about right, a run like this fails about one time in three
  by chance alone.
- Pooled, the geometric mean over the five is 0.42, and 0.53 without `push_chart`.
  `push_chart` changes all-in decisions before the flop, after which nobody can bet, so the
  luck of every board card comes out exactly. On `bet_size: 0.5` and `texture_sizing` the SE
  is about 0.6 to 0.65 of classic, not halved.
- Even so, the new way needs less CPU for the same precision in every judged comparison: r
  squared times that comparison's CPU ratio is 0.02 (`push_chart`) to 0.73
  (`texture_sizing`) in run 5. It is unbiased (see above, and the Phase 1 check near the end),
  so it stays the default in `tools/compare.py`.
- **So the gate as written is not passed, and Phase 2 does not start.**
- What next (another run decided in advance, a different rule, or starting Phase 2 without a
  pass) is Kevin's decision, to be written down here before anything more is run for the
  gate.

**Decision (Kevin, 26 Nov 2026, after run 5): good enough.**

- The gate is not passed as written. Phase 1 is closed on Kevin's call, not on a pass.
- The comparison of `river_solver` against B0 (the rest of Phase 2's gate) may go ahead.
- The new way stays the default for comparisons.
- Known limit: on changes like `bet_size: 0.5` and `texture_sizing` the SE is about 0.6 to
  0.65 of classic, so such comparisons need about 2.5 times fewer hands than classic, not 4.

### Held-out opponents

In `tools/simulate.py` (`HELD_OUT`); no strategy option may be tuned on them.

| Style | What it does that the tuning bots never do |
|---|---|
| overbettor | bets 1.1 to 1.8 times the pot (the tuning bots bet half to 0.9) |
| minbettor | bets a quarter to a third of the pot, often |
| trapper | checks strong hands 70% of the time and raises when someone bets |
| mimic | plays like a nit before the flop (and gets labelled one) and like a lag after it |
| switcher | a calling station for 30 hands, then a maniac for 30, each bot out of step |
| regular | set to the HandHQ population's action shares (below) |
| wildcard | each bot has its own random style, drawn once from a fixed seed |

Tables: `heldout` (one each of the first five), `regulars`, `switchers`, `wildcards`.

The regular against the HandHQ shares in `DATASET.md` (all table sizes), 500 hands:

| Share | HandHQ | regular |
|---|---|---|
| Preflop decisions that raise / call / fold | 14 / 14 / 69% | 13 / 12 / 73% |
| Checked to after the flop: bets | 36% | 37% |
| Facing a bet after the flop: fold / call / raise | 53 / 37 / 10% | 64 / 35 / 1% |

The bot model can't get closer on the last row: it folds whenever its strength is below the
price plus 10 points, and raises only strong hands. It is a population average, not a clone
of any player. Clones of real HandHQ players need the built dataset, which is not in this
workspace.

### Weakness report

`tools/weakness.py` replays each of the app's decisions with every other move: fold, check
or call, a small and a big bet or raise, and all in where that is a real option. Each replay
uses the same cards and bot numbers, with the app's own advice after it. Spots (street, what
the app faced, its move) are ranked by the luck-adjusted bb/100 a different move would have
gained, minus 1.5 SE. Preflop folds first in or facing one raise are replayed one in ten and
counted ten times. About half a second a hand on one core; `--jobs` splits it with identical
results.

Planted flaws (`--check-flaws`), mixed table, seed 11, 1200 hands. The cost is the flawed
copy minus the app on the same deals, luck-adjusted (negative means the flaw loses):

| Flaw | Cost (bb/100) | Rank of its spot |
|---|---|---|
| `limps`: limps instead of raising when first in | +11.7 ± 10.3 | 4 |
| `folds_river_bets`: folds every river bet without two pair or better | -14.1 ± 14.1 | 8 |
| `never_bets_river`: never bets the river when checked to | -20.1 ± 12.7 | 11 |
| `folds_to_3bets`: folds to every re-raise without the top 2% | -6.2 ± 12.0 | 17 |
| `overbets`: bets 1.5 times the pot after the flop | +20.5 ± 11.8 | not listed |
| `calls_river_bets`: calls every river bet | +12.7 ± 17.0 | not listed |

- **The success test (90% of planted flaws in the top ten) is not met: 2 of 6.**
- At this size it is not a fair test yet. No flaw's cost is significant, and two
  (overbetting, calling every river bet) may win against these bots, which bluff a lot and
  call by hand strength. A flaw that costs nothing can't be found by results. The costs
  carry about ±12 bb/100 at 1200 hands, so a fair test needs roughly ten times the hands
  (`--jobs`, on a machine with more cores).
- Two seeds of the plain baseline (11 and 12) share 5 of their top 10 spots, 4 of them with
  the same better move.
- What both seeds list for B0, as candidates for experiments (not changes):
  - raise instead of folding or checking when players limped in front;
  - raise instead of folding to a river bet (the bots fold to raises);
  - the turn facing a bet when it folds.

Baseline B0 on the held-out table (`heldout`, seed 11, 1200 hands): +42.0 ± 26.9 bb/100
raw, +38.0 ± 18.0 luck-adjusted (mixed table, seeds 11 and 12: +31.3 ± 24.9 and
+29.3 ± 22.1 luck-adjusted). Its top items there are different: raising instead of folding
to turn and flop bets, and betting small instead of checking the turn and river with a pair.
That fits the held-out bots, which bet small, overbet or fold to raises more than the
tuning bots.

### Not done in Phase 1

- Clones of individual HandHQ players (the built dataset is on another machine).
- An exploiter bot that plays against the app (local best response proper). The weakness
  report only tries other moves for the app.
- A correction for the luck of the hole-card deal, which matters for one variant's win rate,
  not for paired comparisons.
- The keyed-only runs for seed 404 were dropped to save time: cross-method ratios are too
  noisy at this size to say anything (point 1 above).
- A heads-up simulator mode (`--players 2`, each deal played twice with the seats swapped),
  which the new roadmap's Phase 1 adds, with the check that B0 plays heads-up. Added later:
  see "Phase 1: the heads-up mode" below.

## Phase 2 groundwork: river solver (26 Nov 2026)

Nothing the advice does has changed, so no strategy comparison was needed. The solving
algorithm itself comes in a later session. See `SOLVER.md`.

One paired run checked that nothing changes:
`tools/compare.py '{"river_solver": true}' 150 --tables mixed` (seed 101). Result: 0 of
150 hands differ, +0.0 ± 0.0 bb/100. With the stub, the switch falls back to the rules
every time.

- **New switch `river_solver`: off.** When it's on, heads-up river decisions use the
  solver's strategy if it answers within its time budget (300 ms of the 400 ms target).
  Otherwise the rules decide: the solver isn't written yet, it fails, it is too slow, the
  hero faces a raise, or the stacks weren't read reliably. Like every option, it needs the
  B0 bar (2.5 SE, no significant loss to any table, repeated on fresh seeds) before it can
  become a default.
- **`baseline_tuning.json`**: `"river_solver": false` was added (only added to, nothing
  edited). B0 plays exactly as before, and the test that the defaults match the file still
  holds.
- **Built and tested** (`app/solver/`):
  - `RiverSpot`;
  - the betting tree;
  - fast river ranking;
  - `RiverStrategy`;
  - an exact exploitability checker;
  - the timing harness;
  - the label format;
  - the bridge from the advice;
  - two scripts, `tools/solver_timing.py` and `tools/label_river.py`.
- **Checks that pass now**:
  - ranking orders every combo exactly as treys does on 30 boards (flush, straight-flush,
    quads, full-house and wheel boards included). It takes about 0.5 ms for all 1,081
    combos of a board.
  - the exploitability checker gives exactly 0 for the closed-form half-street
    equilibrium at bet sizes 0.5, 0.75, 1 and 2 times the pot. It gives the hand-worked
    losses for two mistakes:
    - a caller who always folds: 725/19 chips in a pot of 100;
    - a bettor who never bluffs: 75/19.
  - on a small game with card clashes, it matches brute force over every pure
    counter-strategy. It takes about 5 ms on a spot with medium ranges.
- **Waiting for the solver**: the answer-key tests (bluff share s/(1+2s), call share
  1/(1+s) and the game value, at four bet sizes) are skipped until `solve_river` stops
  raising `NotImplementedError`. There are no timing numbers yet.

## Phase 2: river solver and push-or-fold (26 Nov 2026)

`solve_river` now works. The `river_solver` switch is still off, and nothing was compared
against B0 in simulation: that waits for Phase 1. Raw numbers:
`runs/phase2_solver.log`, made by `runs/phase2_solver.py`.

### Method: Discounted CFR, not CFR+

Both are in `app/solver/cfr.py` and share one loop. Median (worst) exploitability in % of
the pot over 12 benchmark spots per range size, at equal iterations:

| Ranges | Method | 50 | 100 | 200 | 400 |
|---|---|---|---|---|---|
| narrow | Discounted CFR | 0.42 (1.99) | 0.15 (0.64) | 0.05 (0.18) | 0.01 (0.06) |
| narrow | CFR+ | 0.98 (4.35) | 0.34 (1.58) | 0.13 (0.62) | 0.04 (0.27) |
| medium | Discounted CFR | 0.45 (1.71) | 0.15 (0.44) | 0.05 (0.17) | 0.02 (0.07) |
| medium | CFR+ | 0.82 (2.95) | 0.34 (1.14) | 0.13 (0.47) | 0.05 (0.19) |
| wide | Discounted CFR | 0.42 (1.39) | 0.16 (0.38) | 0.05 (0.15) | 0.01 (0.06) |
| wide | CFR+ | 0.82 (3.31) | 0.34 (1.22) | 0.13 (0.45) | 0.05 (0.20) |

Discounted CFR is about 3 times closer at every count, so it is the default. An iteration
costs the same for both. CFR+ is kept as `method="cfr+"`. On the tiny half-street game
CFR+ is the quicker one early on (0.02% against 0.07% at 100 iterations), but that game
is solved in milliseconds either way.

### Answer keys: The Mathematics of Poker's half-street game

Pot 100. "Test" is how the tests run it: it stops once exploitability is under 0.1% of the
pot, after 64 to 128 iterations and about 10 ms. "Long" is 20,000 iterations.

| Bet | Quantity | Book | Solver (test) | Solver (long) |
|---|---|---|---|---|
| 0.5 pot | bluff share s/(1+2s) | 0.2500 | 0.2513 | 0.2500 |
| | call share 1/(1+s) | 0.6667 | 0.6704 | 0.6667 |
| | bettor's value | 21.0526 | 21.0524 | 21.0526 |
| 0.75 pot | bluff share | 0.3000 | 0.3024 | 0.3000 |
| | call share | 0.5714 | 0.5719 | 0.5714 |
| | bettor's value | 22.5564 | 22.5563 | 22.5564 |
| 1 pot | bluff share | 0.3333 | 0.3341 | 0.3333 |
| | call share | 0.5000 | 0.5030 | 0.5000 |
| | bettor's value | 23.6842 | 23.6840 | 23.6842 |
| 2 pots | bluff share | 0.4000 | 0.3999 | 0.4000 |
| | call share | 0.3333 | 0.3349 | 0.3334 |
| | bettor's value | 26.3158 | 26.3158 | 26.3158 |

Value hands bet 100% in every row. Tolerances in the tests, unchanged from the groundwork
session: frequencies within 0.02, exploitability at most 0.2% of the pot, value within 0.4
chips. The largest frequency error at the test setting is 0.004. All five answer-key tests
passed on the solver's first run; neither a book number nor a tolerance was changed.

### Exploitability falls toward zero

Exploitability in % of the pot (the solver's own number equals the independent checker's
to 9 decimals):

| Spot | Method | 10 | 30 | 100 | 300 | 1000 | 3000 |
|---|---|---|---|---|---|---|---|
| half-street, pot bet | Discounted CFR | 3.287 | 0.224 | 0.074 | 0.017 | 0.0061 | 0.0019 |
| | CFR+ | 1.109 | 0.117 | 0.018 | 0.011 | 0.0026 | 0.0018 |
| two ranges, default sizes | Discounted CFR | 6.762 | 1.531 | 0.097 | 0.0074 | 0.0006 | 0.0001 |
| | CFR+ | 9.568 | 2.622 | 0.340 | 0.041 | 0.0040 | 0.0005 |
| benchmark spot | Discounted CFR | 10.749 | 1.757 | 0.252 | 0.046 | 0.0073 | 0.0011 |
| | CFR+ | 10.494 | 3.026 | 0.503 | 0.107 | 0.023 | 0.0045 |

The test (`test_solver_cfr.py`) asserts, for all six rows, that exploitability at 10, 100
and 1000 iterations strictly falls, by at least a factor of 3 each time, and is under 0.1%
of the pot at 1000.

### Push-or-fold, heads-up, 5 to 15 big blinds

`app/solver/pushfold.py` solves the game on exact all-in equities for all 169 x 169
starting hands, with card removal. `tools/build_preflop_equity.py` builds that table in
101 s by going through 134,459 boards that stand for all 2,598,960. Checks on the table:

- AA against KK is 0.819460505, the same to 9 decimals as enumerating all 1,712,304
  boards combo by combo;
- the per-board counting matches the slow pair-by-pair way, ranked by treys;
- five matchups agree with the app's sampling equity engine.

Published results to compare against:

- **Chart**: HoldemResources, "HeadsUp Push/Fold Nash Equilibrium", no ante: for each
  hand, the highest stack at which it is pushed or called
  (https://www.holdemresources.net/hune). Same game and same stack definition as ours.
- **Book**: the two jam shares this repo already quotes from The Mathematics of Poker
  (about 62% at 8 big blinds, 58% at 10). The book's own table isn't online.
- **Second table**: PokerStrategy's shares per stack
  (https://www.pokerstrategy.com/strategy/sit-and-go/1779/).

| Stack | Jam: chart | Jam: solver | Jam: book | Call: chart | Call: solver | SB result (bb/hand) | Hands that differ from the chart |
|---|---|---|---|---|---|---|---|
| 5 | 72.2% | 71.5% | | 62.3% | 62.1% | +0.056 | 96o (the solver mixes it, 17% jam) |
| 8 | 62.3% | 61.9% | 62% | 45.4% | 45.0% | -0.004 | 84s, 43s (the solver folds both) |
| 10 | 58.4% | 58.3% | 58% | 37.3% | 37.4% | -0.045 | none |
| 12 | 53.2% | 53.2% | | 33.0% | 33.0% | -0.083 | none |
| 15 | 45.7% | 45.7% | | 28.8% | 28.5% | -0.127 | none |

Solver exploitability is under 0.000001 bb a hand at every stack, in 200 to 300 iterations
and about 20 ms. Tolerances in the tests:

- shares within 1.5 points of the chart (the largest gap is 0.7);
- book shares within 1 point;
- a hand may differ from the chart only where its two actions are worth within 0.01 bb of
  each other.

**The three hands that differ: the solver is right, and nothing was changed.** The
reasoning:

1. The chart and the solver describe the same game. Played in our game, the chart's
   strategy can be exploited for at most 0.00009 bb a hand, and its value for the small
   blind matches ours to 4 decimals at every stack. So the equities and the rules agree.
2. The chart gives one cutoff per hand. Some suited hands switch between jam and fold
   several times as the stack changes. The page notes this for 63s, 53s and 43s only.
   Solving every half big blind from 7.5 to 10.5 shows 84s going jam, fold, jam, fold,
   fold, jam, fold. From 8 to 10 it is worth within 0.006 bb of folding, and its sign
   depends on which hand the big blind has just added to its calls. The chart's 10.1 is
   the highest stack where 84s is a jam, not a promise for every stack below.
3. At 8 big blinds, jamming 84s against the chart's own calling range loses 0.013 bb
   compared with folding, and 43s loses 0.015. Against the equilibrium calling range they
   lose 0.0015 and 0.0028. So folding is correct there, by a hair.
4. 96o at 5 big blinds is a mixed hand at the edge of its cutoff (jamming and folding are
   worth the same to 0.0003 bb).

The second table differs from the chart itself at short stacks (at 5 big blinds it lists
74.1% and 68.6% against the chart's 72.2% and 62.3%), so it isn't the same calculation. At
15 big blinds it agrees with both (45.7% and 28.4%). It also says the small blind's result
is positive under 7.5 big blinds and about -0.1 at 15 to 20, which matches the last column.

### Decision time

Budget 300 ms for the solver, target 400 ms for the decision. 200 benchmark spots per
range size (`tools/solver_timing.py --ranges all`). The solver stops when its answer is
under 0.1% of the pot or when the budget is nearly spent, so the time passes almost by
construction. What tells spots apart is how exploitable the answer still is at that point.

| Ranges (combos) | Time p50 | Time p95 | Time max | Exploitability p50 | p95 | max | Over 1% |
|---|---|---|---|---|---|---|---|
| narrow (about 120 v 180) | 100 ms | 290 ms | 291 ms | 0.06% | 0.10% | 0.15% | 0 of 200 |
| medium (about 290 v 350) | 141 ms | 290 ms | 291 ms | 0.07% | 0.14% | 0.23% | 0 of 200 |
| wide (about 500 v 550) | 288 ms | 290 ms | 299 ms | 0.08% | 0.31% | 0.53% | 0 of 200 |

The whole decision through `advise()` (the switch turned on inside the measuring script
only), on 150 random heads-up river spots: p50 155 ms, p95 313 ms, max 317 ms, none over
400 ms. The solver's answer was used in all 150.

No spot misses the bar of 1% of the pot. The weakest are wide ranges with stacks of 8
pots: more combos make each iteration slower (about 2 ms against 0.6 ms), and the deeper
tree needs more iterations, so only about 125 fit in the budget. In about 1 run in 600 on
this machine a single slow moment pushed a solve a few ms past 300; the advice then uses
the rules for that decision.

### Not done, on purpose

- The switch stays off; no B0 comparison (after Phase 1).
- Ranges in the advice are still the placeholder (Phase 3). Facing a raise still uses the
  rules. (Both done since: the next section.)
- The push-or-fold solver isn't wired into the advice. The `push_chart` option still
  uses its hand-typed table.

## Phase 2: the river solver against B0 (26 Nov 2026)

Phase 1 was closed by Kevin's decision (Phase 1, gate run 5), so the rest of Phase 2's gate
can run: `river_solver` must beat B0 by 2.5 SE.

**Read this with the merge in mind.** This was run on a branch, with the solver as it was
before the two sections below it: both players' ranges were the "medium" preset, and
simulations used this section's fixed 300 iterations. At the merge with main the next
sections' work came in: ranges from the betting, and `river_solver_fixed_work`, which
replaced `SOLVER_ITERATIONS`. So the result below is for that older solver, and running
`runs/phase2_solver_b0.sh` again now gives different numbers. The new roadmap (replaced the
same day) doesn't ask for this comparison.

### Simulations repeat exactly

In the app the solver stops on its 300 ms budget, so how far it gets depends on the machine.
In a 300-hand probe on the mixed table (seed 7, one process on a cloud core), the budget
stopped 12 of its 17 calls, at 246 to 326 iterations (median 278). The other 5 reached 0.1%
of the pot first. So comparisons with the switch on would change from run to run, between
one process and `--jobs`, and with how many runs share the machine.

- Simulations (`tools/simulate.py`, `SOLVER_ITERATIONS`) now give the solver a fixed 300
  iterations in place of the budget. It still stops early at 0.1% of the pot, and it never
  falls back to the rules for being slow. 300 is about what the budget allows on a cloud
  core; a faster machine gets further in the app.
- The app is unchanged: the budget still decides there (`app/poker/advice.py`,
  `SOLVER_ITERATIONS` is None). With the switch off nothing changes anywhere.
- Test (`app/tests/test_solver_simulation.py`): 36 hands in which the solver changes a
  decision give the same results twice, with a 1 ms budget, and split over two processes.
  Before the change, the 1 ms budget changed them.

### The comparison: rule

`runs/phase2_solver_b0.sh`, committed before any hand on its seeds was played:

- Each run: `tools/compare.py '{"river_solver": true}' 3000 --tables <table> --seed <seed>`
  with the defaults (Phase 1's way: duplicate decks, 6 replays from the split with the bots
  redealt, luck only where nobody can bet again; even stacks; no profiles).
- The estimate: the "replayed 6 times" figure, pooled over a stage's seeds, SE with decks
  as units.
- Stage 1: mixed, seeds 1111, 2222, 3333 and 4444 (12000 hands). Passes if `river_solver`
  minus B0 is at least 2.5 SE.
- Stage 2, only if stage 1 passes: fish247 and the four held-out tables, seeds 1111 and
  2222 (6000 hands each). Passes if none loses significantly, taken here as -2 SE or less.
- Stages 3 and 4, only if 1 and 2 pass: the same on fresh seeds (5555 to 8888 for mixed,
  5555 and 6666 for the others).
- The B0 bar is met only if all four pass. Even then the switch stays off until Kevin
  decides, since it changes what the app tells him at the table. If a stage fails, the
  later ones aren't run and the switch stays off.
- Chosen from a pilot on seed 7 (600 hands, mixed, already used for the probe): +15.0 ±
  12.4 bb/100 with 9 hands that differ. Projected SE at 12000 hands: about 2.8 bb/100.

All figures below are `river_solver` minus B0, "replayed 6 times", in bb/100
(`runs/phase2_solver_b0/`, one `stage<n>.md` per stage). No run had any always-wrong
instruction.

### Stage 1: mixed (passes)

| Seed | Hands that differ | river_solver minus B0 |
|---|---|---|
| 1111 | 77 | +12.8 ± 4.8 |
| 2222 | 57 | -0.9 ± 2.9 |
| 3333 | 59 | +8.1 ± 4.5 |
| 4444 | 60 | +3.2 ± 3.3 |
| **Pooled, 12000 hands** | **253 (2.1%)** | **+5.8 ± 2.0, that is 2.94 SE** |

The four seeds spread a bit more than their SEs suggest (Cochran's Q 7.0 on 3 degrees of
freedom, p about 0.07), so the SE may be a little small. Stage 3, on fresh seeds, checks
that.

### Stage 2: fish247 and the held-out tables (passes)

6000 hands each, seeds 1111 and 2222:

| Table | Hands that differ | river_solver minus B0 | In SE |
|---|---|---|---|
| fish247 | 205 (3.4%) | +1.6 ± 2.9 | +0.55 |
| heldout | 169 (2.8%) | +1.0 ± 2.9 | +0.33 |
| regulars | 109 (1.8%) | +5.0 ± 2.1 | +2.44 |
| switchers | 121 (2.0%) | +3.9 ± 3.5 | +1.12 |
| wildcards | 148 (2.5%) | +2.4 ± 3.6 | +0.66 |

None loses significantly (the bar was -2 SE). All five are ahead, none by 2.5 SE.

### Stage 3: mixed on fresh seeds (fails)

| Seed | Hands that differ | river_solver minus B0 |
|---|---|---|
| 5555 | 72 | +8.5 ± 5.2 |
| 6666 | 86 | -2.5 ± 4.5 |
| 7777 | 68 | +2.9 ± 2.8 |
| 8888 | 65 | -1.1 ± 4.8 |
| **Pooled, 12000 hands** | **291 (2.4%)** | **+2.0 ± 2.2, that is 0.88 SE** |

**Stage 1 did not repeat, so `river_solver` does not meet the B0 bar and stays off.** As
the rule says, stage 4 was not run. B0 is unchanged.

- The two stages don't contradict each other: they are 1.3 SE apart. Stage 1 was probably
  on the lucky side, which is what the repeat on fresh seeds is for.
- Described, not a test (pooling wasn't in the rule): all eight mixed seeds together, 24000
  hands, give +3.9 ± 1.5 (2.6 SE, 95% range about +1 to +7), and no table lost in stage 2.
  So the solver probably gains a little on the river against these bots, but the rule's
  repeat didn't confirm it.
- A likely limit: the solver assumes both players hold the "medium" preset range
  (`app/solver/bridge.py`), whatever they did before the river. The opponent model
  (Phase 3) is what would give it real ranges.
- Another try needs a new rule, written down before its seeds are played (for example more
  hands, or once the solver has real ranges). That is Kevin's call.

## Phase 2: river ranges from the betting, and facing a raise (26 Nov 2026)

Two things the river solver lacked: it was given the same top 25% of hands for both players
whatever had happened, and it left a raise of your bet to the rules. Both are done. The
`river_solver` switch is still off, B0 is untouched, and nothing was compared against B0:
that waits for Phase 1. Raw numbers: `runs/phase2_ranges.log`, made by
`runs/phase2_ranges.py`. How it works: `SOLVER.md`.

### What was built

- `app/poker/history.py`: `BettingRecord` keeps who bet how much on each round of the hand
  being watched. `app/poker/profiles.py` feeds it every read and puts the result on the
  river state.
- `app/solver/ranges.py`: `river_ranges` turns that record, the seats and what the app has
  learned about the opponent into weighted ranges for both players.
- `app/solver/bridge.py`: a raise of the hero's bet is solved (fold, call or all in). The
  bets already made are the only sizes on offer where they were made. Three safeguards
  (below).
- `BetSizes`: `reraises`, `allin_within` and `exact`.
- 69 more tests than before. Full suite: 623 passed, 1 skipped, and the 6 known failures
  of this container (4 need fonts, 2 need a screen).

### How the ranges were measured

The simulator is only used here to deal hands and to see which cards the bots really hold.
The app's seat plays the frozen baseline with the switch off, so this is not a strategy
comparison. For every hand that reaches the river heads-up with the app to act, the real
two cards are looked up in each guess of the range:

- **in range**: how often the real hand is in the range at all;
- **bits**: log2 of (the probability the range gives the real hand / the probability with
  no information), with 5% of the weight spread evenly so a miss costs a lot, not
  everything. 0 = knowing nothing; each bit halves the field.

Seed 31 is where the settings were looked at. Seed 77 was held out and run once, after
the settings were frozen. 6000 hands per table, with `--profiles`. Seed 31 is in brackets.

**The opponent's range.**

| Table | Guess | Real hand in range | Combos | Bits |
|---|---|---|---|---|
| mixed (366 hands) | placeholder, top 25% | 59.0% (70.1%) | 274 | -0.63 (0.05) |
| | pot size only | 73.8% (75.0%) | 402 | -0.44 (-0.41) |
| | recorded betting | 72.1% (73.9%) | 377 | -0.39 (-0.38) |
| | recorded betting + profile | 89.1% (91.5%) | 465 | 0.54 (0.62) |
| fish247 (440 hands) | placeholder, top 25% | 81.1% (79.9%) | 270 | 0.76 (0.68) |
| | pot size only | 91.6% (90.9%) | 435 | 0.55 (0.45) |
| | recorded betting | 87.5% (88.5%) | 406 | 0.40 (0.41) |
| | recorded betting + profile | 98.0% (95.8%) | 463 | 1.28 (1.01) |

**The app's own range**, as the opponent should see it (the profile isn't used for it).

| Table | Guess | Real hand in range | Combos | Bits |
|---|---|---|---|---|
| mixed | placeholder, top 25% | 59.3% (57.7%) | 274 | -0.62 (-0.73) |
| | pot size only | 83.3% (80.5%) | 404 | 0.50 (0.45) |
| | recorded betting | 86.6% (80.8%) | 376 | 1.16 (0.75) |
| fish247 | placeholder, top 25% | 57.5% (51.9%) | 270 | -0.72 (-1.09) |
| | pot size only | 91.4% (88.1%) | 460 | 0.91 (0.81) |
| | recorded betting | 96.6% (93.6%) | 445 | 1.58 (1.33) |

What the tables say:

- **The full guess is clearly better than the placeholder, on hands it had never seen.**
  "Recorded betting + profile" is what the advice gets while watching. The opponent's real
  hand is in it 89% and 98% of the time, against 59% and 81%, and it scores 1.17 and 0.52
  bits more. The standard errors of the in-range shares are about 1 to 3 points (366 and
  440 hands). The bits have no standard errors.
- **Without the profile the betting record does little for the opponent's range.** It is
  about level with the pot-size guess. On the fish247 table both score fewer bits than
  the placeholder (0.40 and 0.55 against 0.76), though they hold the real hand more often:
  they are wider than they need to be. The difference between the last two rows is the
  profile: these bots are far from the typical player the defaults assume (the station
  plays 45% of hands, the maniac about 50%, the 247-style fish 33% while raising 5%). So
  for the first hands of a session, before the profiles know the players, expect the
  weaker row.
- **The app's own range gains the most from the record**, because the app does play by the
  charts: its hand is in the range 87% and 97% of the time, against 59% and 58%.

How the model got here, all on seed 31:

1. The first version was worse than the placeholder: the opponent's real hand in range
   54% to 62% of the time, against 68% to 77% (1500 hands). Three causes, each found by
   looking at which step lost the real hand, each fixed:
   - ranges were cut to the 400 heaviest combos, which chopped wide ranges in half. The
     solver was timed on bigger ranges (about 0.15% to 0.27% of the pot from an
     equilibrium with ranges of 800 combos, 0.34% to 0.9% with 1000; side measurements,
     not in the log), and the cap is now 700;
   - a caller's hands before the flop came straight from the charts, far too few for
     loose players, and limping then calling a raise wasn't a case at all. Opponents'
     ranges are now as wide as their style is loose;
   - a flop bet by the player who raised before the flop was read like any bet. It comes
     from many more hands.
2. Of the 44 misses then left on the mixed table, 24 were lost at the preflop step,
   mostly against the maniac bot, which the profiles label "lag" (see "Profiles check"
   above). The ranges now use the counted shares of hands played and raised, not only the
   label. Mixed table: 87.9% to 91.5% in range, 0.40 to 0.62 bits. fish247: 95.4% to
   95.8%, 0.73 to 1.01 bits.
3. The settings are standard poker reasoning and none was fitted to a bot. But seed 31
   was looked at many times, so only seed 77 counts as a test.

### Facing a raise, and three safeguards

The bridge now builds the spot from the start of the river with the bets already made in
it, at their real sizes, and finds the hero's node: "b100 r300" for a bet of 100 raised to
300. Testing it on real states turned up a fault that also affected facing a plain bet.

**The fault.** Three of a kind, facing a half-pot bet, got "fold 25%, call 25%, raise 25%,
raise 25%". The tree offered the opponent several bet sizes. In the solution the opponent
used other sizes and never the one that was really made, so the answer to that bet was
never worked out against anything, and a strategy that was never worked out is an even
split.

**The fixes.**

- The bets and raises already made are the only sizes offered where they were made. The
  question is what to do now that this bet happened.
- If under 0.2% of the opponent's range makes this bet in the solution anyway, the solver
  has no answer, and the rules decide.
- If the hero's own hand gets to this spot under 5% of the time in the solution (it was
  played differently earlier than the solver would have), its mix there means little. The
  instruction is then the best action for that hand against the opponent's solved
  strategy.
- An answer more than 1% of the pot from an equilibrium is not used. The rules decide.

**How it was checked.** The simulator's bots next to never raise a river bet: 2 real cases
in 24,000 hands (both on seed 31, both answered). So each river bet the app made was
answered by a made-up raise the size of the pot, and the solver was asked what to do.
Seed 77:

| | mixed | fish247 |
|---|---|---|
| River bets by the app | 78 | 106 |
| Answered | 76 (fold 30, call 41, all in 5) | 103 (fold 58, call 36, all in 9) |
| No answer (the solution has no hands for that raise) | 2 | 3 |
| Solver time p50 / p95 / max | 265 / 290 / 300 ms | 246 / 290 / 295 ms |
| Distance from an equilibrium, % of the pot, p50 / p95 / max | 0.08 / 0.35 / 0.54 | 0.07 / 0.27 / 0.82 |

This shows the machinery answers in time and near an equilibrium. It says nothing about
whether folding or calling was right: a made-up raise isn't one the opponent chose, and
nothing was played out.

### All in only up to six pots

The first cost run found about one solver answer in six over the 1% bar: 12 of 80
decisions on the mixed table and 16 of 80 on fish247 (seed 31). All were limped pots: 2
big blinds in the middle and 100 behind. All in was always one of the choices, and there
it is a bet of 40 pots. The same spots solved for 300 ms with all in on offer and with it
left out (seed 31, the first 150 river decisions of each table, at most 25 per row):

| Stack, in pots | Spots | With all in: median % of the pot | Over 1% | Without: median | Over 1% |
|---|---|---|---|---|---|
| up to 1 | 12 | 0.04 | 0 of 12 | 0.04 | 0 of 12 |
| 1 to 2 | 21 | 0.07 | 0 of 21 | 0.05 | 0 of 21 |
| 2 to 3 | 17 | 0.05 | 0 of 17 | 0.06 | 0 of 17 |
| 3 to 4 | 11 | 0.06 | 0 of 11 | 0.06 | 0 of 11 |
| 4 to 6 | 22 | 0.13 | 0 of 22 | 0.08 | 0 of 22 |
| 6 to 10 | 30 | 0.20 | 0 of 25 | 0.08 | 0 of 25 |
| 10 to 20 | 102 | 0.56 | 2 of 25 | 0.06 | 0 of 25 |
| over 20 | 85 | 2.67 | 22 of 25 | 0.10 | 1 of 25 |

So `BetSizes.allin_within`: all in is a choice of its own only where it is a bet of at
most that many pots (for a raise, pots after calling). The bridge uses 6. A bet that was
really made is in the tree at any size. After the change, on seed 31: 0 of 400 answers
over the bar.

### Cost of a decision

The whole decision through `advise()`, with the switch turned on inside the measuring
script only. The first 200 heads-up river decisions of each table, seed 77:

| | mixed | fish247 |
|---|---|---|
| Time p50 / p95 / max (target 400 ms) | 292 / 298 / 322 ms | 294 / 299 / 332 ms |
| Answered by the solver | 197 of 200 | 199 of 200 |
| Left to the rules: the solver over its 300 ms | 1 | 0 |
| Left to the rules: over 1% of the pot | 0 | 0 |
| Left to the rules: no answer for that bet | 2 | 0 |
| Left to the rules: not counted by the script | 0 | 1 |
| Answered with the best action for a hand the solution never brings there | 4 | 1 |
| Distance from an equilibrium, % of the pot, p50 / p95 / max | 0.08 / 0.26 / 0.61 | 0.09 / 0.24 / 0.53 |
| Combos in the two ranges together, p50 / max | 871 / 1401 | 1047 / 1394 |

The one decision the script has no reason for is most likely a solve that the advice's
own clock, which starts a little earlier, put just past 300 ms (that table's slowest
decision took 332 ms).

The ranges are bigger than the placeholder's (about 870 to 1050 combos together against
550), so the solver now uses its whole 300 ms on most decisions: p50 went from 155 ms to
about 293 ms. p95 stays under 400 ms.

### What this doesn't show

- Whether the solver's play wins more than the rules. That is the B0 comparison after
  Phase 1. Run it with `--profiles`: without them the simulator keeps no betting record
  and the ranges are only guessed from the pot.
- Real opponents. The cards looked up here are bots' cards.
- Real river raises: 2 in 24,000 hands.
- Hands with three or more players on the river: the rules still decide those.

## Phase 2: the same answer every run, and time by pot size (26 Nov 2026)

**Read this with the new roadmap in mind.** The roadmap was replaced the same day
(`README.md`), while this section and the one above were being built for the old one.
Where they say the comparison against B0 "waits for Phase 1": the new roadmap doesn't ask
for that comparison. Phase 2 is now the reference the Rust solver must match, and the
switch stays off. The measurements themselves stand.

The two smaller jobs left after the ranges. The `river_solver` switch is still off, B0
plays as before, and nothing was compared against B0. Raw numbers:
`runs/phase2_budget.log`, made by `runs/phase2_budget.py` (seed 77, 6000 hands a table,
the first 200 heads-up river decisions of each; the simulator only deals the hands).
Both settings below were chosen on seed 31.

### The same answer every run

By the clock, the same spot gets a different number of iterations on every run, so a
simulator run with the solver on could not be repeated, and two variants could not be
compared hand for hand.

- **New setting `river_solver_fixed_work`: off.** `tools/simulate.py` turns it on for
  every variant, the way it already fixes the number of equity samples. The solver then
  has no clock. It runs the iterations its 300 ms buys on the reference machine
  (`reference_iterations`): 300 / (0.064 + 0.00007 x combos of both players x ends of the
  hand in the tree), a fit on 272 spots from seed 31 (within 11% for half of them, 24% for
  nine in ten). The early stop is the same as by the clock. Nothing is ever "late".
- **`baseline_tuning.json`**: `"river_solver_fixed_work": false` was added (only added to,
  nothing edited). With `river_solver` off the setting is never read.

| Check | mixed | fish247 |
|---|---|---|
| The same spot solved twice gives the same strategy, bit for bit | 200 of 200 | 200 of 200 |
| A fresh process gives the same strategy | 60 of 60 | 60 of 60 |
| `advise()` twice in the simulator's mode gives the same instruction | 60 of 60 | 60 of 60 |
| Within 1% of the pot of an equilibrium | 200 of 200 | 200 of 200 |
| Iterations, fixed work / by the clock on this machine, p10 / p50 / p90 | 0.85 / 1.04 / 1.21 | 0.79 / 0.96 / 1.28 |
| The same action as by the clock | 197 of 197 | 200 of 200 |

So the simulator's solver is the app's solver to within about a fifth of the work either
way, and it picked the same action every time. On a faster or slower machine than this
one the app itself gets more or fewer iterations than the simulator assumes. Bit for bit
holds on one machine; another machine's maths library may round differently.

### Time by pot size

The solver stopped early once its answer was within 0.1% of the pot, whatever the pot.
Measured on seed 31: pots over 50 big blinds were done in about 40 ms and then stopped,
while pots of 2 to 3 big blinds, a quarter of all river spots, used the whole 300 ms. And
giving the big pots a longer limit changed nothing (the same answer at 100 ms and at
1200 ms), because the early stop ended them, not the clock.

So the early stop now follows the pot (`solve.target_for`): a hundredth of a big blind,
the same accuracy in chips for every pot. That is 0.1% of a pot of 10 big blinds, 0.4% of
2.5 and 0.02% of 50, and never looser than 0.5% of the pot or tighter than 0.01%. The 300
ms limit is unchanged. Each spot solved under both rules:

| Pot, big blinds | Spots | Old: time p50 | Old: % of pot | Old: big blinds | New: time p50 | New: % of pot | New: big blinds |
|---|---|---|---|---|---|---|---|
| mixed, up to 3 | 35 | 288 ms | 0.077 | 0.0019 | 144 ms | 0.242 | 0.0056 |
| 3 to 8 | 60 | 288 ms | 0.088 | 0.0083 | 263 ms | 0.114 | 0.0096 |
| 8 to 20 | 40 | 288 ms | 0.112 | 0.0158 | 288 ms | 0.103 | 0.0156 |
| 20 to 50 | 46 | 139 ms | 0.060 | 0.0211 | 289 ms | 0.023 | 0.0097 |
| over 50 | 19 | 71 ms | 0.067 | 0.0437 | 209 ms | 0.009 | 0.0065 |
| fish247, up to 3 | 68 | 288 ms | 0.081 | 0.0022 | 139 ms | 0.219 | 0.0055 |
| 3 to 8 | 49 | 268 ms | 0.089 | 0.0072 | 271 ms | 0.101 | 0.0082 |
| 8 to 20 | 48 | 288 ms | 0.098 | 0.0153 | 288 ms | 0.102 | 0.0158 |
| 20 to 50 | 24 | 188 ms | 0.058 | 0.0223 | 288 ms | 0.023 | 0.0115 |
| over 50 | 11 | 76 ms | 0.061 | 0.0427 | 213 ms | 0.010 | 0.0071 |

"% of pot" is the median distance from an equilibrium, "big blinds" the mean.

| All 200 spots | mixed, old | mixed, new | fish247, old | fish247, new |
|---|---|---|---|---|
| Time, mean | 219 ms | 227 ms | 239 ms | 222 ms |
| Time, p95 | 289 ms | 290 ms | 290 ms | 290 ms |
| From an equilibrium, big blinds, mean | 0.0150 | 0.0098 | 0.0112 | 0.0095 |
| The same, worst spot | 0.0777 | 0.0466 | 0.0805 | 0.0859 |
| Over 1% of the pot | 0 | 0 | 0 | 0 |

- The smallest pots answer in half the time (288 ms to about 140) and end up about 3
  times further from an equilibrium, which is still half a hundredth of a big blind.
- Pots over 20 big blinds are solved 2 to 6 times closer, with the time they used to
  leave unused.
- Over all spots the mean distance in chips falls by a third on the mixed table and by
  15% on fish247, for about the same total time. The worst single spot on fish247 did not
  improve.
- The whole decision through `advise()`: p50 285 and 257 ms, p95 296 and 296 ms, max 303
  and 304 ms. 197 and 200 of 200 answered by the solver.

Keep the size of this in view: these are hundredths of a big blind. What the solver loses
by guessing the ranges wrong is far bigger. This change spends the same time better; it
is not a reason to expect better play on its own.

Not done: a longer limit than 300 ms for the biggest pots. It would break the 400 ms rule
(pots over 50 big blinds are about 1 river decision in 12), and the early stop, not the
clock, was what ended those solves.

## Phase 2: the Python solver as a reference (26 Nov 2026)

Not a strategy experiment: nothing was compared for strength, and the app and B0 are
untouched. Under the new roadmap the Python river solver is the reference the Rust solver
must match, so this measures how far it can be trusted. Script and raw output:
`runs/phase2_reference.py`, `runs/phase2_reference.log`. Write-up: `RIVER_SOLVER.md`.

**What was made.** 20 river spots with the Python solver's answer to each, in
`data/reference_spots/python_solver/` (formats of `data/SPOT_FORMAT.md`): 12 with an answer
worked out by hand, 4 realistic ones written as ranges, 4 with the ranges the app builds
from a betting line. Each solved with no clock to 0.001% of the pot.

**Results.**

| Check | Result |
| --- | --- |
| Known answers (half-street game at 8 sizes and shapes: bluff share s/(1+2s), call share 1/(1+s), value) | Shares within 0.0002, values within 0.0001 chips of a pot of 100 |
| Known values of the 4 trivial spots (0, 0, 100, 50) | Within 0.001 chips |
| Exploitability of the 20 saved answers | 0.0001% to 0.0010% of the pot, so each true value is known to within 0.002 chips |
| The same 20 spots in the app's 300 ms | 0.02% to 0.08% of the pot, in 2 to 290 ms |
| Time to 0.5% / 0.1% / 0.01% of the pot | Median 5 / 12 / 61 ms, slowest 131 / 382 / 1,366 ms |
| Against TexasSolver's 30 river keys | Bounds meet on all 30. Values differ by 0.09 chips on average, 0.31 at most (r01, where the true value is 100 and TexasSolver says 100.307) |
| The Rust solver (`engine/crates/subgame`) on the 20 spots, default target 0.3% | No problems. Value within 0.38 chips of the reference on every spot, bounds meet on all 20 |
| The Rust solver at a 0.01% target | No problems. Value within 0.016 chips, known bluff and call shares within half a point |
| Push-or-fold at 5, 8, 10, 12, 15 big blinds | 11 to 21 ms, exploitability under 0.000001 big blinds a hand, shares within 0.7 points of the published chart |

**Two things learned.**

- Frequencies move far more than values. At 0.3% of the pot from an equilibrium the Rust
  solver's call share on py05 (a quarter-pot bet) is 7 points from the known one, while its
  value is 0.1 chips off. So a solver is checked by value and bounds, and the known shares
  are only asked of a tight solve.
- The last decimals are expensive: the 2-pot bet (py04) needs 2,048 iterations for 0.01%
  and 32,768 for 0.001%.

**Decision.** The reference set stays as the check for the Rust solver and what follows it
(`python -m tools.reference_spots rust`). Nothing to switch on.

## Slumbot harness check (26 Nov 2026)

A test of `tools/slumbot`, not a strategy experiment. The check/call bot played 200 hands
against Slumbot through its public API, 100 in each seat. It never folds and never bets.

`python -m tools.slumbot play --hands 200 --log docs/research/runs/slumbot/checkcall_200.jsonl --bot checkcall`

- **Rules.** Heads-up, blinds 50/100, 200bb stacks reset every hand. Requests were sent at most
  once a second: 1,138 in 19 minutes.
- **Result checks.** None of the hands was aborted. We recomputed every result from the parsed
  action string and the cards, and all 200 match Slumbot's `winnings`. That includes 191
  showdowns, checked with treys, and 9 hands where Slumbot folded its small blind.

| Measure | bb/100 | Hands |
|---|---|---|
| Raw | -257.8 ± 83.5 | 200 |
| Baseline (Slumbot's luck-adjusted figure) | -206.5 ± 88.8 | 200 |
| As big blind | -219.5 ± 129.4 | 100 |
| As small blind | -296.0 ± 106.1 | 100 |

For a B0 benchmark, the per-hand standard deviation here is about 12 bb. Reaching ± 10 bb/100
would take roughly 14,000 hands, about 22 hours at this pace. The baseline figure didn't cut the
variance for check/call, because that bot plays nothing like Slumbot. It should help more for B0.

## Phase 1 check: the replays against the raw difference (26 Nov 2026)

Kevin's Phase 1 brief asks for a large run showing that the luck-reduced mean matches the raw
mean within its SE. The luck adjustment had such tests, card by card. The default "replayed 6
times" figure (replays from the split that redeal the opponents) only had an argument. This
section checks it. Scripts and one output file per test: `runs/phase1_replay_explore/`
(`run.sh` rebuilds them) and `runs/phase1_replay_check.sh`.

**On the gate runs' hands** (runs 4 and 5, seeds 606 to 909, 12000 hands per comparison,
bb/100):

| Comparison | Raw | Replayed 6 times | Replayed minus raw |
|---|---|---|---|
| `push_chart`, tourney | -0.8 ± 0.8 | -0.1 ± 0.1 | +0.7 ± 0.8 (+0.9 SE) |
| `ev_sizing`, fish247 | +4.6 ± 2.4 | +3.0 ± 1.1 | -1.6 ± 2.1 (-0.8 SE) |
| `ev_sizing`, mixed | -0.4 ± 2.0 | +1.3 ± 1.2 | +1.7 ± 2.0 (+0.8 SE) |
| `bet_size: 0.5` | +6.7 ± 2.6 | -2.4 ± 1.3 | -9.2 ± 2.4 (-3.8 SE) |
| `texture_sizing` | +0.9 ± 1.8 | -2.5 ± 1.0 | -3.4 ± 1.7 (-1.9 SE) |
| `stab: 0.0` | -2.3 ± 1.4 | -1.7 ± 0.6 | +0.6 ± 1.1 (+0.6 SE) |
| `semibluff_turn: "never"` | -0.2 ± 1.0 | -2.1 ± 0.7 | -1.9 ± 1.2 (-1.5 SE) |
| `commit: 1.0` | +1.2 ± 1.4 | +1.1 ± 0.8 | -0.2 ± 1.3 (-0.1 SE) |

The luck adjustment alone (no replays) is within 1.7 SE of raw on all eight. `bet_size: 0.5`
fails the check by a wide margin, so it was looked at play by play.

**`bet_size: 0.5`, every play kept** (`record.py`: for each of the 513 hands that differ, the
original pair, 5 replays with the bots' real cards and 5 redealt):

- On every hand that differs (here and on the 8 new seeds below): the replays repeat the
  betting before the split exactly, with real or redealt cards; the bots' real hands are in
  their classes; and replaying the real hands through the redeal code gives the same results
  (salts 1 and 2).
- The gap comes from a few big pots. In 9 hands the original deal had the half-pot bet 62 to
  137 bb ahead, and none went the other way; the replays' big swings go both ways. Hand 2980
  of seed 909 is one: a station holding A-K folds to a 2/3-pot bet on A-J-2 but calls half
  pot, then calls down against a set (+89.5 bb). The half-pot bet really does win there; the
  question is only how often such hands come up.
- If the replays keep the expected value, the original deal is just one of a hand's six
  exchangeable plays. Picking at random which one counts as the original (per hand) puts the
  observed gap in the bottom 0.03% (real-card replays) and below every one of 4000 draws
  (redealt).

**Where the real hands sit within their classes** (1885 live bots in hands that differ, on
the gate seeds and the 8 new seeds below): their rank by preflop strength is 0.50 and by
strength at the split 0.51 (0.5 expected). In the band that folds to the 2/3-pot bet but
calls half pot (first answer after the split, same random numbers) there are 46 real hands
against 42.8 expected. They beat the app at showdown on the original board 361 times against
356 expected. Subgroups move by up to 2.7 SE in both directions (heads-up high, multiway low
on the new seeds), about what this many looks give by chance.

**On 8 new seeds** (41 to 48, 24000 hands, 1020 that differ):

| Estimate of `bet_size: 0.5` | bb/100 |
|---|---|
| Raw | -2.1 ± 1.6 |
| Replays with the bots' real cards | -2.4 ± 1.2 |
| Redealt replays (the default, before the luck adjustment) | -4.1 ± 0.9 |
| Classic, gate run 5's 18000 separate hands | -3.3 ± 1.7 |

- Real-card replays against the original deals: -0.09 ± 0.27 bb per hand that differs
  (relabelling p 0.38). Redealt replays: -0.56 ± 0.34 (p 0.04).
- The exact test of the redeal: one extra redealt hand per hand, replayed with the same 5
  salts as the real cards. If the redeal draws from the right hands, the two are
  interchangeable, so the sign of their difference is a coin flip whatever the tails look
  like. Real minus redealt: +0.005 ± 0.24 bb per hand, p 0.98 (two-sided). On the gate seeds
  it was +0.95 ± 0.44, p 0.03.

**The confirming check** (`runs/phase1_replay_check.sh`, its rule committed before any hand
on its seeds was played). Seeds 51 to 66, 48000 hands, 2210 that differ. For each of those
hands, three arms replayed with salts 1 to 5: the bots' real cards and two redealt draws. The
test is the exact relabelling one, one-sided. The rule: p under 0.01 means biased, p over 0.10
means no sign of a bias.

| Estimate of `bet_size: 0.5` | bb/100 |
|---|---|
| Raw (the original deals) | -3.6 ± 1.2 |
| Replays with the bots' real cards | -3.9 ± 0.8 |
| Redealt replays | -3.4 ± 0.6 |

Real arm minus redealt arms: -0.5 bb/100, z -0.6, p 0.73. **No sign of a bias on new hands.**
Raw minus redealt: -0.2 ± 1.2 bb/100.

**So:**

- The gap on the gate runs' hands was the raw figure's luck, not the replays': a few big pots
  the half-pot bet happened to win, which the replays average out. The new seeds and the
  classic method agree with the replayed figure. On its own that draw was unusual (about 1 in
  3000, or 1 in 400 allowing for the eight comparisons).
- With a few big pots deciding it, the raw figure can move further than its ± suggests. That
  is one more reason to read the "replayed 6 times" figure.
- The redeal stays the default. Gate runs 4 and 5 measured SE ratios, which a gap in the
  mean doesn't touch. The `river_solver` comparison used the replayed figure. Both stand.
- For Kevin's brief (item 2): on 48000 new hands the redealt replays' mean matches the raw
  mean (-0.2 ± 1.2 bb/100 apart) with about half the SE (0.61 against 1.16, before the luck
  adjustment).
- Also seen on the way: half-pot value bets lose to B0's two thirds of the pot by about 3.5
  bb/100 on mixed. B0 isn't tuned any more, so nothing changes.

## Rust engine link: the `rust_solver` switch and the cost of the call (26 Nov 2026)

Not a strategy experiment: nothing the advice does has changed. The Python app and the Rust
engine are now connected in two places. See `SOLVER.md`, "The Rust backend", and
`engine/crates/py/README.md`.

- **New switch `rust_solver`: off.** It only chooses who solves a river spot that
  `river_solver` (also off) already sends to the solver: the Rust program `subgame-solve`
  through `app/solver/rust_backend.py`, or the Python solver as before. When the program
  is missing or fails, the Python solver answers.
- **`baseline_tuning.json`**: `"rust_solver": false` was added (only added to, nothing
  edited). The test that the defaults match the file still holds.
- **Paired runs checked that nothing changes** (`tools/compare.py`, table mixed, seed
  101, no program built, so the Python solver answers). Log:
  `runs/rust_solver_switch_check.log`.
  - `{"rust_solver": true}` against the baseline, 150 hands: 0 hands differ.
  - `{"river_solver": true, "rust_solver": true}` against `{"river_solver": true}`
    (`--base`), 1,000 hands: 0 hands differ. So with the program missing, the Rust switch
    leaves the river solver's play exactly as it was. (The simulator runs the solver
    with fixed work, so this repeats.)
  - Also in the log, because they were run: each of those two solver variants against
    the baseline over 150 hands. Both give the same line, +11.7 ± 8.3 bb/100 from 3
    hands that differ. That is 1.4 standard errors on 150 hands. It was run to see the
    two lines agree and says nothing about `river_solver` against B0 (for that, see
    "Phase 2: the river solver against B0").
  - Those runs used the comparison tool as it was before the Phase 1 tools arrived
    (`--method classic` today). Run again with the tool as it is now (duplicate decks,
    hands that differ replayed 6 times): 0 of 150 and 0 of 1,002 hands differ.
- **Not compared against B0**, and not to be turned on: `river_solver` itself has not
  passed the B0 bar. The backend was written and tested against a stand-in that follows
  the program's command line and file formats. `subgame-solve` reached the repo the same
  day, and the backend works with it as written (below).

### Bet sizes the SPOT format can't say

The SPOT format's bet sizes are `bets`, `raises` and `allin`. The river solver's sizes
got three more options today (`reraises`, `allin_within`, `exact`), which the format
doesn't describe and the advice uses on every spot. The backend says them with the
format's three keys wherever that gives exactly the same tree, and sends everything else
to the Python solver without a call.

Counted on the advice's own spots: every heads-up river decision of the app's seat in
6,000 simulated hands (table mixed, seed 77), collected as `runs/phase2_budget.py`
collects them.

| | Spots |
| --- | --- |
| Heads-up river decisions | 394 |
| Written as a SPOT, same tree | 302 (77%) |
| Can't be written, the Python solver's | 92 (23%) |

All 92 have stacks of 12.6 to 17.7 pots. There, all in is within six pots as a raise of
the pot-sized bet but not as a raise of the half-pot bet (the line is at 12.5 and 19
pots), and one list of raise sizes can't say both. No decision in the sample faced a
raise. The fix belongs on the Rust side: `subgame-solve` reading the three options, then
`EXTENDED_SIZES = True` in `rust_backend.py`.

### Against the real program

`runs/rust_solver_real.py` (log `runs/rust_solver_real.log`): the same 394 river spots,
each solved by the Python solver and by `subgame-solve` through the backend, by the
clock and with the advice's settings. Then every decision through `advise()` with
`rust_solver` off and on, both switches on in the measuring script only.

| | Python solver | `subgame-solve` |
| --- | --- | --- |
| Answered | 394 | 302, none failed (92 can't be written) |
| The solve call, p50 / p95 / max | 287 / 290 / 303 ms | 56 / 154 / 228 ms |
| Of that, solving / everything else, p50 | 287 ms / none | 44 ms / 15 ms |
| From an equilibrium, % of the pot, p50 / p95 / max | 0.10 / 0.35 / 0.74 | 0.06 / 0.40 / 0.50 |
| Answers over 1% of the pot | 0 | 0 |
| The whole decision through `advise()`, p50 / p95 / max | 294 / 299 / 441 ms | 79 / 297 / 311 ms |
| Decisions the solver answered | 388 of 394 | 389 of 394 |

- What the backend had taken on trust held: the target is in percent of the pot,
  `--time-ms` limits the solving, and a size over the stack becomes all in (every one of
  the 302 answers came back for exactly the spot's tree).
- The program's own exploitability is the Python checker's: the largest difference is
  0.00003% of the pot.
- The median decision drops from 294 ms to 79 ms. The p95 stays at 297 ms because the 92
  spots that can't be written are still the Python solver's.
- The advice would act the same on both answers in 289 of 297 spots where both have one
  for the hero's hand. The other 8 are close mixes (call 58%, fold 42% against 50%, 50%;
  all 8 are in the log). Through `advise()`: the same instruction on 384 of 394.
- One paired run in the simulator, with the program built:
  `tools/compare.py '{"river_solver": true, "rust_solver": true}' 1000 --tables mixed
  --base '{"river_solver": true}'` (seed 101): 1 of 1,000 hands differs, -0.1 ± 0.1
  bb/100, and a second run gives the same line. With the comparison tool as it is now
  (duplicate decks, replays): 1 of 1,002 hands differs, -0.9 ± 0.9 bb/100 replayed 6
  times. This compares the two solvers on the same spots, not either of them with B0.
  Log: `runs/rust_solver_switch_check.log`.

### What the call costs

Each decision that goes to the Rust program pays for starting it, writing the spot and
reading the answer back. `tools/rust_solver_overhead.py --advice-hands 6000
--advice-spots 400`, 5 calls a spot, in a Linux cloud container (Intel Xeon at 2.10 GHz,
4 cores). Run twice: with the real program (`--binary`; overhead is the whole call less
the solving time the program reports) and with a stand-in that does no solving
(`tools/replay_solve.rs`). Log: `runs/rust_solver_overhead.log`.

| Spots | Combos, both ranges | Real program: p50 | p95 | max | Stand-in: p50 | p95 | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| narrow ranges, 40 | 219 to 340 | 8.6 ms | 12.2 ms | 29.5 ms | 5.7 ms | 7.2 ms | 17.3 ms |
| medium ranges, 40 | 462 to 685 | 13.3 ms | 17.8 ms | 33.1 ms | 10.2 ms | 16.4 ms | 37.7 ms |
| wide ranges, 40 | 909 to 1,145 | 19.3 ms | 26.6 ms | 35.1 ms | 13.4 ms | 20.7 ms | 35.9 ms |
| the advice's spots, 302 | 110 to 1,401 (median 833) | 16.8 ms | 26.4 ms | 36.0 ms | 11.7 ms | 19.7 ms | 28.4 ms |

- On the advice's spots: about 17 ms a call that is not solving, 26 ms at p95, which is
  6.6% of the 400 ms decision budget.
- Starting the program is 1.5 ms of it. Reading the answer in Python is the largest part
  (7 to 9 ms at the median on the advice's spots).
- The backend keeps 40 ms of the solver's 300 ms back for this, so the program gets
  260 ms. The largest overhead measured in any run is 37.7 ms.
- Not in these numbers: a Mac.

## Phase 1: the heads-up mode (26 Nov 2026)

The last part of Kevin's Phase 1 brief: a heads-up mode (`--players 2`) in the simulator and
the comparisons, B0 playing heads-up without always-wrong instructions, six-max play not
changed at all, and the gate (SE at least halved) for heads-up too.

### What was built

- **`tools/simulate.py --players 2`**: the app against one of the table's five bots at a
  time: the first of each deal's seat shuffle, so a different one from deal to deal.
  - Heads-up rules: the button posts the small blind and acts first before the flop; the big
    blind acts first on the flop, turn and river.
  - The seats are named as the reader names them, "BTN/SB" and "BB"
    (`app.state.positions`), so the advice sees what it would see at a real two-player table.
- **`tools/compare.py --players 2`**: duplicate deals play each deal twice with the seats
  swapped. The app holds the button's cards once and the big blind's once, against the same
  bot on the same board. Everything else works as in six-max:
  - a seed per bot decision;
  - 6 replays from where the variants part, with the bot dealt fresh hands it could hold;
  - the luck of board cards after which nobody can bet again taken out;
  - a deck's two hands as one unit for the SE;
  - `--jobs`, with the same results.
- **More always-wrong checks** in `simulate.check_advice`, for moves the table can't take as
  said:
  - a bet or raise under the minimum, or more than the stack;
  - CALL with nothing to call, CHECK facing a bet;
  - folding aces before the flop.
- **Nothing in `app/poker` changed**, B0 included. The advice already handled the heads-up
  seats: the button's chart (`charts.OPEN["BTN/SB"]`), the raiser's seat group, who is in
  position, and the players behind for push-or-fold.
- **Six-max plays exactly as before.** These were all identical to the commit before the
  heads-up mode, problem counts included:
  - 720 hands on four tables and stack settings;
  - 120 hands with profiles;
  - paired runs of 72 hands with each of the three methods.

  `test_six_max_unchanged_by_the_heads_up_mode` pins some of them, and the baseline test
  passes.

### B0 heads-up

`runs/phase1_heads_up_b0.sh` and `phase1_heads_up_b0/summary.md`: every table and stack
setting heads-up, 2000 hands each (1000 with profiles), and three six-max runs with the same
checks for comparison.

| Heads-up, 2000 hands each | B0, bb/100 | Button raises |
|---|---|---|
| mixed / stations / nits / tags | +20.2 / +24.4 / +30.9 / +25.1 | 44% / 43% / 42% / 44% |
| lags / maniacs / fish247 | +22.2 / +5.9 / +22.0 | 43% / 45% / 46% |
| heldout / regulars / switchers / wildcards | +19.3 / +26.1 / +25.3 / +2.0 | 44% / 44% / 46% / 47% |
| mixed: uneven / tourney / 500 bb deep / profiles (1000) | +27.2 / +20.8 / +18.0 / +24.8 | 41% / 42% / 43% / 44% |
| fish247: tourney / 500 bb deep | +10.6 / +7.7 | 43% / 45% |

- **No always-wrong instruction** in 37629 heads-up instructions (33000 hands, 17 settings).
  That covers every tuning and held-out table, uneven and tournament stacks, 500 big blinds
  deep, and profiles. Both kinds of check found nothing: `check_advice`'s and the new ones.
- From the button B0 raises 41% to 47% of hands and folds the rest. That's its six-max
  button chart (`OPEN["BTN/SB"] = OPEN["BTN"]`). Heads-up solver strategies open far wider
  (about 80% at 100 big blinds), but that's a question for the new agent, not a bug, and B0
  is frozen.
- **The bots keep their six-max styles**, so heads-up they fold a lot before the flop
  (`runs/phase1_heads_up_bots.py`, mixed, 2500 hands, in `phase1_heads_up_b0/bots.txt`):
  - in the big blind facing an open: the nit 92%, the tag 85%, the lag 84%, the maniac 67%
    and the station 66%;
  - on the button, first in: the nit 83%, the tag 81%, the lag 68%, the station 51% and the
    maniac 43%.

  So B0 wins against every table, and the bots are weak heads-up opponents. Heads-up styles
  for them would need data: the HandHQ heads-up hands are in the shelved dataset.
- **One older six-max bug**, which the new checks found in the six-max runs (1 of 2038
  instructions on fish247, 500 big blinds deep):
  - B0 said BET 1.5 into a pot of 4 chips (two big blinds) on the turn, under the minimum
    bet of 2.
  - The simulator plays the minimum instead, so no result changes.
  - It isn't fixed here, because six-max play must not change. It's a plain bug fix for
    later, with a regression test. (Fixed on 27 Nov 2026: "B0 fix: no bet under the
    minimum", below.)

### The gate, heads-up

Rule (`runs/phase1_heads_up_gate.sh`, committed in 68791d6 before any heads-up hand on its
seeds was played):

- Gate run 5's rule, heads-up: the same 8 comparisons, 3000 hands each.
- The new way: the defaults (each deal twice with the seats swapped; 6 replays from where the
  variants part, with the bot redealt; luck taken out only where nobody can bet again), on
  seeds 1111 and 1212.
- The old way: classic, raw difference, pooled over seeds 1111 to 1414.
- r: the new way's sd per hand over the old way's (decks as units), as in runs 4 and 5.
- Judged: the comparisons in which at least 1% of the new way's hands differ.
- Pass: geometric mean of r at most 0.5, none above 0.75, CPU per hand at most 1.25 times
  classic.

Result (`runs/phase1_heads_up_gate/summary.md`). Hands: 6000 new way, 12000 old way.

| Comparison | Hands that differ, new | New way (bb/100) | Old way (bb/100) | r | CPU, new / old |
|---|---|---|---|---|---|
| `push_chart`, tourney | 2.52% | +1.2 ± 0.2 | +1.5 ± 0.6 | 0.258 | 1.16 |
| `bet_size: 0.5` | 4.42% | -1.3 ± 0.6 | -0.0 ± 1.3 | 0.323 | 1.39 |
| `texture_sizing` | 4.43% | -0.6 ± 0.5 | -0.7 ± 1.1 | 0.327 | 1.40 |
| `ev_sizing`, fish247 | 8.27% | +2.3 ± 1.0 | +3.5 ± 1.6 | 0.439 | 1.71 |
| `ev_sizing`, mixed | 5.57% | +3.7 ± 1.3 | +3.8 ± 1.8 | 0.497 | 1.80 |
| `semibluff_turn: "never"` | 1.57% | -3.2 ± 0.9 | -3.3 ± 1.3 | 0.529 | 1.12 |
| Not judged (under 1%): `stab: 0.0` | 0.42% | -1.2 ± 0.4 | -1.7 ± 1.0 | 0.295 | 1.11 |
| Not judged: `commit: 1.0` | 0.03% | no result differs | | | 1.03 |

Geometric mean of r over the six judged: **0.38** (passes, at most 0.5). Largest judged r:
**0.53**, `semibluff_turn: "never"` (passes, at most 0.75). CPU per hand: **1.41** times
classic (fails, at most 1.25). **The heads-up run fails**, on the CPU condition only.

- The SE is more than halved on average heads-up too: 0.38, against 0.46 in six-max run 5,
  and every judged comparison is at 0.53 or below (run 5: up to 0.75). Read strictly (every
  comparison at most 0.5), one is over: `semibluff_turn: "never"` at 0.53.
- The extra CPU is the replays. Heads-up more hands differ (4% to 8% for the sizing
  comparisons, about 4% in six-max), and each is played 10 more times. It is highest for
  `ev_sizing` (1.7 and 1.8), whose decisions are the slowest.
- Per CPU second instead of per hand, r becomes r x the square root of the CPU ratio:
  geometric mean 0.45, largest 0.67 (`ev_sizing`, mixed). That was worked out after the
  result, so it tests nothing.
- The seat swap alone does nothing for these comparisons: the raw duplicate difference's sd
  is 0.68 to 1.27 of classic's. The gain is the replays'. Pairing the variants already
  cancels the cards they share.
- The brief's gate is "at equal hands", which this passes on average; the CPU bar came with
  run 5's rule. As with run 5, whether that is good enough is Kevin's call. Nothing in the
  method was changed for heads-up.

**Decision (27 Nov 2026, the manager session under Kevin's delegation): good enough. Phase 1
is done.**

- Kevin left the call to the manager session ("if u think its passed then sure").
- The gate is not passed as written: the CPU condition fails (1.41 against 1.25).
- Both SE conditions pass: geometric mean of r 0.38 (bar 0.5), largest judged r 0.53 (bar
  0.75). B0 plays heads-up with no always-wrong instruction.
- The CPU cost is paid back: per CPU second the SE is 0.45 of the old way's (geometric mean),
  so a comparison still needs far less computer time than classic. That figure was worked
  out after the result, so it is a reason for the call, not a pass.
- The new way stays the default for comparisons, heads-up too.
- Phase 6's "beats B0 heads-up by 2.5 SE" will be measured in the Rust arena, not with
  `tools/compare.py`, so this gate's CPU cost doesn't slow Phase 6.

### Not done

- Head-to-head play: two variants against each other heads-up, each deal played twice with
  the seats swapped. Phase 6's "beats B0 heads-up" needs it once there is a second agent.
  (Built since, in the Rust arena, B0 included: "Phase 6 groundwork" below.)
- Heads-up styles for the bots (above).
- The weakness report (`tools/weakness.py`) and the luck weights' fit (`tools/luck.py fit`)
  are six-max only. The comparisons don't use the weights: they only correct board cards
  after which nobody can bet again, where the weights have no effect.

## B0 fix: no bet under the minimum (27 Nov 2026)

The bug the heads-up work found (above): in six-max B0 said BET 1.5 into a pot of 4 chips
(two big blinds), under the minimum bet of one big blind (2). A plain bug fix, so regression
tests and no simulation (CLAUDE.md). `TUNING` and `baseline_tuning.json` are unchanged.

### The cause

- The `stab` rule bets a third of the pot: heads-up after the flop, checked to B0 last on a
  dry board, from a 40% chance of winning. In a pot of 4 or 5 chips a third rounds to 1.5,
  under the big blind of 2.
- `_aggressive` turns a size into BET x, RAISE TO x or ALL IN. It capped a size at the stack,
  but it never raised one to the minimum.

### Every bet and raise in `app/poker`

Every sized bet and raise goes through `_aggressive` in `app/poker/advice.py`. The rest are
all-ins.

- Before the flop: the open (2.5 big blinds, 3 from the small blind), the raise over limpers
  (3 big blinds plus one per limper, 3.5 plus one from the big blind), re-raises (3 or 4 times
  the raise plus one per caller, 2.3 times cold), raising a re-raise (2.2 or 2.5 times), and
  `eff_push` and `bully` (off). All are at least twice the bet they answer, so at or over the
  minimum.
- After the flop: raising a bet for value (3 times their bet, or from 2.5 times with
  `ev_sizing`), value bets (2/3 of the pot, or `texture_sizing`, `geometric`, `ev_sizing`,
  `bucket_sizing`), `small_bet_from` (a third), `river_ip_call_share` (half), semi-bluffs
  (half) and `stab` (a third). The bets are shares of the pot, and the smallest pot after the
  flop is two big blinds: half of it or more is at least the big blind, a third isn't. Of the
  options on by default, only `stab` bets a third.
- The river solver's bets and raises (`river_solver`, off). Its tree (`app/solver/tree.py`)
  has no floor of one big blind for a bet, so in a tiny pot it could also say a bet under the
  minimum.
- A size from a big blind guessed from the pot, when the blinds weren't read ("RAISE TO
  ABOUT 5").
- All-ins: `_shove` and CALL ALL IN, the whole stack, which is always allowed.

### The fix

One last check on every instruction, after `_never_fold_a_free_check` (`_legal_size`):

- A bet or raise under the minimum goes up to it, and the small print says "That's the
  smallest bet allowed."
- The minimum (`_min_to`): the biggest bet plus the last raise (its gap down to the next bet
  on the table), and at least one big blind more. A first bet is at least one big blind. With
  nothing to call, a bigger bet on screen is taken for a misread.
- Never more than your chips. When the minimum is most of your chips the instruction is ALL
  IN, as for any size (`ALL_IN_SHARE`). When it is more than you have, it's all in for less,
  which is allowed.
- A guessed size ("ABOUT") is capped at the stack but never turned into ALL IN. The random
  spots in `test_advice_fuzz.py` found one, RAISE TO ABOUT 333 with 200 chips (a big blind of
  133 guessed from the pot), that the cap would otherwise have made a weak all-in. Before the
  fix it said the 333.
- Known limit: the minimum is worked out from the bets on the table, so after an all-in that
  wasn't a full raise it can come out a little low. The rules' raises are at least twice the
  bet there, far above it.

Tests: `app/tests/test_legal_sizes.py`. They cover the exact spot (hand 665 of the six-max
fish247 run, 500 big blinds deep, seed 43, rebuilt as the simulator holds it), small pots,
short stacks, raises and the minimum itself.

### Check runs

`simulate.check_advice` on the main tables, on the commit before the fix and on the fix,
compared hand by hand (`runs/b0_min_bet.py`, `runs/b0_min_bet/summary.md`).

| Setting | Hands | Instructions | Under the minimum, before | After | Other always-wrong, after |
|---|---|---|---|---|---|
| Six-max: the 11 tables at 100 and 500 big blinds, tournament and uneven stacks, seed 43 | 52000 | 73338 | 14 | 0 | none |
| Heads-up: the 17 settings of `phase1_heads_up_b0.sh` | 33000 | 37629 | 0 | 0 | none |

- Before: the 14 were all one spot. B0 was in the big blind, the small blind completed, it was
  checked to B0 on the flop or turn, and B0 said BET 1.5 into 4 chips. That's about 1 in 5200
  six-max instructions, on 7 of the 11 tables. There were none heads-up: there the big blind
  acts first after the flop, and B0 never just calls from the button.
- After: none, and no other always-wrong instruction.
- Exactly those 14 instructions changed (BET 1.5 to BET 2), and no hand's result changed: the
  simulator already played the minimum. So the six-max values pinned in
  `test_six_max_unchanged_by_the_heads_up_mode` are unchanged too.

## Phase 6 groundwork: B0 against Rust agents (27 Nov 2026)

Phase 6's gate needs the heads-up blueprint to beat B0 by 2.5 SE heads-up. Until now nothing let
B0 play a Rust agent: B0 is Python (`app/poker`) and the arena (`engine/crates/arena`) seats Rust
agents only. This builds that and measures what such a test costs. Usage:
`engine/crates/py/README.md`, "Matches in the arena" and "B0 against a Rust agent".

### What was built

- **`pokerscribe_engine.run_match`** (`engine/crates/py`): a match in the Rust arena, from Python.
  The arena still runs everything: each deal twice with the seats swapped, all-in hands scored by
  their equity, bb/100 with the SE per deal. Its public API is unchanged. Each seat is one of:
  - a Rust agent by name: the arena's 8 bots and 5 of the LBR crate's simple strategies
    (`pokerscribe_engine.agents()`);
  - any Python object with `act(view)`. The arena calls it on its turn and holds Python's lock
    only for that call. The view has the agent's own cards, what is public and the betting so
    far, and nothing else (the other cards in the view's state are made up).

  A Rust `Player` or `Strategy` becomes a name with one line in `src/agents.rs`. That is the hook
  the blueprint will use. Checked through it: `lbr-call`, `lbr-fold` and `lbr-jam` (the LBR
  crate's strategies) play exactly the matches `call`, `fold` and `jam` play.
- **`tools/b0_arena.py`**: B0 as a Python agent.
  - What B0 sees: the arena's view becomes the simulator's own `Hand`. B0 is then asked through
    `simulate.app_state` and `simulate.decision`, so it gets the spot the simulator gives it: the
    stacks, the blinds (1/2 in the simulator's chips), the seats named "BTN/SB" and "BB", and the
    betting so far. Checked on 400 random hands, each played in the engine and then in the
    simulator: the same `GameState` at every one of B0's decisions, to the last bit, and the
    same result.
  - What it plays: the simulator's move for the instruction (`simulate.app_move`, then
    `simulate.act`). An instruction that is not legal as said is played as the simulator plays
    it, counted by kind, and written to a log with the spot (one JSON line each).
- **Why this design.** The arena drives and B0 is one more agent. Two other designs were
  possible:
  - Python could drive the match through the nlhe bindings, but then the duplicate deals, the
    all-in equity and the SE would exist twice.
  - B0 could be rewritten in Rust, but it is frozen, and a rewrite would have to be proved equal
    to it.

  This way the scoring exists once, in Rust, and a Rust agent plays at Rust speed. Only B0 is
  Python.

### Results

`runs/phase6_b0_arena.py` (`phase6_b0_arena/summary.md`): heads-up, 100 big blinds, blinds
50/100, duplicate and all-in equity unless the row says plain. Seeds 601 to 610.

| B0 against | Hands | B0, bb/100 | SE without the pairing | sd per deal | Hands/s |
|---|---|---|---|---|---|
| B0 | 800 | exactly 0 | 39.7 | 0 | 12.4 |
| B0, plain (each deal once) | 1000 | -42.1 ± 32.5 | | 1027 | 7.1 |
| B0 with `bet_size: 0.5` | 3000 | +2.9 ± 3.9 | 14.1 | 150 | 13.1 |
| fold | 2000 | +34.7 ± 1.2 | 1.2 | 37 | 91 |
| call | 2000 | +239.5 ± 19.2 | 22.0 | 606 | 4.6 |
| tag | 6000 | +8.2 ± 5.6 | 7.7 | 308 | 32 |
| tag-loose | 6000 | +2.5 ± 7.4 | 8.6 | 403 | 22 |
| jam | 2000 | +8.1 ± 20.1 | 32.5 | 635 | 33 |
| lbr-random | 2000 | +157.7 ± 34.3 | 38.1 | 1083 | 16 |
| lbr-call-or-raise | 2000 | +362.6 ± 53.1 | 65.1 | 1678 | 10 |

- **B0 against B0 is exactly 0** in duplicate play, with an SE of 0. B0 is deterministic (its
  equity runs are seeded from what it sees), so each deal's two hands cancel. Without the
  pairing, -42 ± 32 over 1000 hands, 1.3 SE from 0.
- **B0 beats always-fold by 29 SE and always-call by 12.5 SE.** It also beats both LBR test
  strategies by more than 4.5 SE.
- **The arena's tag bots are near B0's strength heads-up**: +8.2 ± 5.6 and +2.5 ± 7.4, neither
  2 SE from 0.
- **The same seed gives the same match.** The two LBR matches, played a second time, gave the
  same report, B0's counts included.
- **B0 is unchanged**: nothing in `app/poker` was touched, `TUNING` is the same after a match,
  and the baseline test passes.
- **The pairing helps less here than in the simulator's comparisons.** The SE over the SE without
  the pairing is 0.73 against tag, 0.85 against tag-loose and 0.62 against jam, but 0.28
  against B0's own variant. Two different agents play a deal's two hands differently, so the
  cards cancel less. Most of the gain in `tools/compare.py` comes from replaying the hands two
  variants play differently, from the point where they part, against the same bots. A match
  between two agents has no such point, so only the seat swap is left.

### Instructions that can't be played as said

- **None** in 41145 instructions over 26800 hands. Every instruction B0 gave was legal as said.
- **The simulator's always-wrong checks** (`simulate.check_advice`) fired 9 times, all on the
  same spot.
  - The spot: B0 raised (to 2.5 big blinds on the button, or to 4.5 in the big blind after a
    limp), the LBR random strategy re-raised to 26 to 87 big blinds, and B0 went all in with AKo.
  - Why the check fires: it counts any all-in 40 big blinds deep or more before the flop, with a
    hand outside the top 5%, and AKo is just outside.
  - Why it is a false alarm: the check doesn't look at what B0 is facing. Against a re-raise of
    a quarter of the stack or more, all in with AKo is a normal play.

  No other opponent here led to it, and Phase 1's 37629 heads-up instructions against the
  simulator's bots had none. The check is not changed here.
- **One thing about B0**, from the jam match: B0 calls a 100 big blind jam only with JJ or better
  (12 calls in 430 jams, seed 610, 300 deals; `runs/phase6_b0_jam_calls.py`). Against a bot that jams every hand, the best
  answer calls with any hand that has about half the equity against a random hand, roughly half
  of all hands. That is why B0 is only +8 against jam, and a blueprint will find it. B0 is
  frozen, so it stays.

### Speed

All of the time is B0's. The arena, the Rust agent and the crossings between Rust and Python take
0.0% to 0.2% of each match.

- B0 costs 22 ms to 70 ms per instruction: 22 ms before the flop (against fold, where it acts
  only there), 37 ms against tag, 70 ms against call, where every hand goes to the river.
- So hands per second depend on how many instructions a hand needs, from 91 against fold to 4.6
  against call. Against a near-equal opponent (tag, tag-loose) it is 22 to 32 hands per second
  on one process.
- A profile of 300 hands against tag:
  - 94% of B0's time is its Monte Carlo equity: 88% in the equity the simulator gives the advice
    (`simulate.sim_compute`, 400 samples per estimate) and the rest in the advice's own equity
    runs;
  - building the spot, the checks and turning the instruction into an action take under 0.5%.
- A match with a Python agent plays on one thread, since the agent holds Python's lock. The
  measurement ran four matches at once, one process each.

### Hands for a 2.5 SE test

With one sample per deal, an edge of D bb/100 is 2.5 SE after (2.5 sd / D)^2 deals, twice that in
hands:

| Opponent (sd per deal) | Edge 5 bb/100 | Edge 10 bb/100 | Edge 20 bb/100 |
|---|---|---|---|
| B0 with `bet_size: 0.5` (150) | 11,324 | 2,832 | 708 |
| tag (308) | 47,414 | 11,854 | 2,964 |
| tag-loose (403) | 81,230 | 20,308 | 5,078 |
| jam (635) | 201,600 | 50,400 | 12,600 |
| lbr-random (1083) | 586,766 | 146,692 | 36,674 |

- **A near-equal opponent of a different kind (tag, tag-loose)**: an sd of 300 to 400 per deal.
  An edge of 5 bb/100 then takes 47,000 to 81,000 hands, about 25 to 60 minutes on one process.
  An edge of 10 bb/100 takes 12,000 to 20,000 hands, about 6 to 15 minutes. The blueprint
  against B0 is the same kind of test: two different agents, not two variants of one.
- **A variant of B0** has an sd of only 150, because a deal's two hands mostly cancel. It is not
  a guide for the blueprint.
- **The sd depends on the opponent**: it grows with the size of the pots, so an agent that
  re-raises and jams a lot (lbr-random) needs ten times the hands. The first run against the
  blueprint should measure it, and the test should be sized from that.
- **CLAUDE.md's promotion rule** also asks for a repeat on fresh seeds, which doubles the hands.

### Not done

- A match with a Python agent uses one process. Splitting one test over processes (separate
  seeds, pooled per deal) is not built; `runs/phase6_b0_arena.py` runs separate matches in
  parallel instead.
- The always-wrong check for jams doesn't look at the bet faced (above). It is shared with the
  simulator runs, so it is left as it is.
- Heads-up styles for the arena's bots, and the redeal replays for matches between different
  agents.

## Phase 5: the gate (27 Nov 2026)

The Phase 5 gate (`README.md`, roadmap): "LBR win rate falls as buckets and sizes are added, then
flattens". It is also the first real poker training, so its speed and memory feed Phase 6's cost
estimate. Everything here ran on this machine: 4 cores (Intel Xeon at 2.1 GHz), 16 GB.

In short:

- **The gate fails: 3 of its 7 conditions hold**, the same on a fresh set of deals. More bet
  sizes lower LBR's win rate by 14 to 18 bb/100 at every bucket count. More buckets don't: from
  10 to 50 a street LBR rises on both menus, and from 50 to 200 it is flat. Training the runs
  longer doesn't change that.
- At 20 big blinds most of what LBR wins comes from bets the menu doesn't have (about 18% of the
  blueprint's decisions fall off the tree), which more sizes fix and more buckets can't. Why
  buckets don't help even where LBR stays on the menu isn't tested; the cheapest next step is the
  bucket half at 100 big blinds.
- **OCHS against equity on the river**: neither wins on both menus, so Phase 6 keeps OCHS, as
  pre-registered. Equity was better on the standard menu on both deal sets, so it is worth
  checking again with deeper stacks.
- **Small bets**: Phase 6 keeps reading them as the smallest menu size.
- **Speed**: 15,000 iterations a second on 1 thread at 20bb (standard-k200), 3.73 times that on
  4. In the Phase 6 game, 2.6 to 2.8 million game states a second per thread, as fast on 4
  threads as on 1.
- **Memory**: 60 to 65 bytes an information set at 20bb. The Phase 6 game (97.2M information
  sets) needs a 5.2 to 7.3 GB table and 6.4 to 7.4 GB in all, so a 128 GB machine is plenty.
- **Phase 6 projection** (heads-up, 200bb, a rich preflop, 200 buckets, 64 threads on a
  c4a-highmem-64): 2.5 to 14 hours at the central speed ($5 to $28 spot), 0.5 to 47 hours across
  all the ranges. The uncertainty is a factor of about 100, mostly in how much training a 200bb
  game needs.
- **B0 against the blueprint** at 20bb: the path works (no illegal instruction in 4,111). The
  blueprint won +24.9 ± 6.8 bb/100, which is not evidence of anything.

### What was built

- **`engine/crates/blueprint`** (its README has the use and the file format):
  - the adapter from `abstraction`'s bucket tables to `abstract_game`'s `Bucketer`, as that
    crate's README describes it, with the tables identified by their checksums;
  - training with `cfr`'s external-sampling MCCFR: lock-free threads, 32-bit integer regrets,
    Pluribus's regret floor, linear weighting, optional negative-regret pruning, checkpoints every
    few minutes and on SIGTERM, resumable on the same machine or another, one log line per session;
  - a strategy file of 2 bytes a probability with a JSON header and a checksum, refused when it
    doesn't fit the game or the tables;
  - `Blueprint`, which plays the file as `lbr`'s `Strategy`: real bets that are not on the menu
    are read with `abstract_game`'s pseudo-harmonic mapping (a draw from a hash of the betting,
    so the same spot is always read the same way);
  - LBR matches that keep each deal's result, so two strategies measured on the same deals have
    a paired standard error;
  - the gate procedure (`src/gate.rs`) and the `blueprint` command, including the `tools/cloud`
    trainer contract (`--config`, `--checkpoint-dir`, `--resume`, 75 on SIGTERM).
- **The arena hook**: the agent `blueprint:<strategy file>` in `engine/crates/py`, so
  `tools/b0_arena.py` plays a blueprint against B0.
- No change to `cfr`, `abstract_game`, `abstraction` or `lbr`.

### Bucket tables

`abstraction-build build --out ~/abstraction/k<B> --buckets <B>` on 4 cores, 138 MB each:

| Tables | Buckets (flop, turn, river) | River feature | Build time | Sanity checks |
| --- | --- | --- | ---: | --- |
| k10 | 10, 10, 10 | OCHS (8 clusters) | 58 s | 13 of 19 pass (the checks are written for 50 or more buckets) |
| k50 | 50, 50, 50 | OCHS | 169 s | 19 of 19 |
| k200 | 200, 200, 200 | OCHS | 499 s | 19 of 19 |
| k50eq | 50, 50, 50 | equity (`--river-feature equity`) | 80 s | 19 of 19 |

### The design, and the pilots it came from

Pre-registered in `runs/phase5_gate/README.md` before the gate started, and run unchanged from
`runs/phase5_gate/plan.json`.

- **Heads-up at 20 big blinds** (blinds 50/100, 2,000 chips each). The standard menu with 200
  buckets has 1.1M information sets there, which trains to a flat LBR in about an hour on 4
  cores. After an open and a call the stack is still 3.5 pots, so bet sizes after the flop
  matter. At 100 big blinds the same game is many times larger (`blueprint size`).
- **Two menus** (`abstract_game::Menus`): small (preflop opens of 2.5 times and all in, 3-bets of
  3 times and all in; after the flop a half or a whole pot or all in, then a pot raise or all in)
  and standard (three opens, two 3-bets, two 4-bets; after the flop a third, three quarters or
  one and a half pots or all in, then three quarters or all in). **Three bucket counts** (10, 50
  and 200 a street, OCHS on the river) and 50 with equity on the river: 8 runs.
- **Training**: external-sampling MCCFR on 4 threads, seed 1, integer regrets (100 a big
  blind), Pluribus's floor, linear weighting every 200,000 iterations up to 20M, no pruning.
- **Stages** at 4M iterations, then doubling, up to 1,024M. After each: LBR `b56_14` (56 bets,
  rounds 1 to 4) and `fcpa34`, 50,000 hands, seed 777, the same deals at every stage.
- **Stop rule, two-sided**, after the first doubling that meets both:
  1. LBR flat: `b56_14` moved, either way, by less than max(3% of its level, 2 paired SE);
  2. play settled: the average strategy changed by at most 8% over the doubling (the share of
     play that changed, each information set weighted by how often it is reached,
     `StrategyFile::change_from`).
- **Final measurement** at the last stage: `b56_14`, `b56_34`, `fcpa14`, `fcpa34` and `fc34`,
  100,000 hands, seed 778, the same deals for every run, so every difference between runs is
  paired deal by deal. Then the same five with bets below the menu's smallest size read as a
  check or call. `fc14` was left out: 30 times slower than the others and weak in the pilot.
- **M**, a run's figure for the gate, is the largest of the five (the paper's rule).

The pilots, both on small-k50 at 20 big blinds:

- **Pilot 1** (2M iterations, linear weighting, 20,000 hands each, seed 777): `b56_14` 111.5 ±
  4.2, `b56_34` 75.6 ± 5.3, `fcpa14` 7.7 ± 4.6, `fc14` -4.6 ± 3.3, `fc34` -46.1 ± 4.8 bb/100.
  The 56-bet settings are far the strongest at this depth, so `b56_14` is the stage measure.
  `fc14` ran at 80 hands a second, against 1,644 to 8,682 for the others.
- **Pilot 2** (with and without linear weighting, stages from 2M, no stop rule;
  `runs/phase5_gate/pilot2/`):

  | Iterations | 2M | 4M | 8M | 16M | 32M | 64M |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | Linear, `b56_14` | 122.4 | 130.0 | 131.1 | 131.6 | 131.1 | 132.3 |
  | Linear, `fcpa34` | 3.6 | 3.8 | 5.8 | 10.1 | 8.4 | 13.2 |
  | Linear, change over the doubling | | 0.099 | 0.085 | 0.077 | 0.065 | 0.050 |
  | Plain, `b56_14` | 115.3 | 121.0 | 126.6 | 128.6 | | |
  | Plain, `fcpa34` | -4.4 | -4.5 | 1.2 | 10.7 | | |
  | Plain, change over the doubling | | 0.072 | 0.061 | 0.054 | | |

  Each LBR figure has an SE of 2.6 to 2.7 (`b56_14`) or 3.4 (`fcpa34`), 50,000 hands, seed
  777. The 64M linear strategy gave `b56_34` 93.0 ± 3.2.

  What it showed:
  - **LBR rises as the strategy converges.** The equilibrium of this coarse game is more
    exploitable in the real game than the strategies on the way to it, as Johanson et al.
    (2011) found for abstract CFR strategies in limit hold'em. So a lower LBR at equal
    iterations can mean "less converged", and the stop rule checks movement both ways.
  - **Linear weighting gets there sooner**: its `b56_14` was flat from 4M, the plain run's still
    rising at 16M. The plain run's smaller change per doubling is not faster convergence: its
    average moves more slowly because early iterations weigh as much as late ones.
  - **0.08 is met at 16M** on small-k50 with linear weighting, where LBR is flat too, so the two
    criteria agree there.

### Training

All eight runs stopped by the rule, none at the cap (`runs/phase5_gate/gate/`, `results.md`):

| Run | Information sets | Stopped at | Change over the last doubling | Train time | Iterations/s, 4 threads | `b56_14` by stage (seed 777) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| small-k10 | 14,828 | 8M | 0.063 | 0.8 min | 160,289 | 120.8, 122.6 |
| small-k50 | 66,028 | 16M | 0.074 | 1.8 min | 145,148 | 126.0, 127.3, 129.1 |
| small-k50eq | 66,028 | 32M | 0.074 | 3.7 min | 143,303 | 117.0, 121.8, 128.4, 129.7 |
| small-k200 | 258,028 | 64M | 0.063 | 8.7 min | 122,991 | 119.8, 126.7, 128.7, 131.0, 131.6 |
| standard-k10 | 64,580 | 32M | 0.068 | 7.0 min | 76,890 | 97.4, 106.0, 112.7, 116.0 |
| standard-k50 | 282,340 | 64M | 0.063 | 16.6 min | 64,522 | 104.8, 111.4, 114.9, 113.1, 114.5 |
| standard-k50eq | 282,340 | 64M | 0.068 | 16.0 min | 66,951 | 103.0, 107.6, 110.1, 111.3, 112.1 |
| standard-k200 | 1,098,940 | 64M | 0.077 | 20.1 min | 53,464 | 103.0, 107.0, 112.9, 117.0, 117.0 |

The stages are 4M, 8M, 16M and so on; each LBR figure has an SE of 2.5 to 2.7. Every run's LBR
rose while it trained and then flattened, as in the pilot. Where the two criteria disagreed it
was the change measure that held runs back (standard-k50 and standard-k50eq had a flat LBR at
32M but still changed 8.2% and 9.0%), so the runs stopped at about the same distance from their
own limits, not at equal time: the larger games got 4 to 8 times the iterations of the smallest.

### Final LBR

100,000 hands, seed 778, the same deals for every run; bb/100 won by LBR; the off-tree share is
the share of the blueprint's decisions, under `b56_14`, where the abstract game could not follow
the hand and the blueprint checked or called:

| Run | 56 bets, 1-4 | 56 bets, 3-4 | fcpa, 1-4 | fcpa, 3-4 | fc, 3-4 | M | Off the tree |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| small-k10 | 120.4 ± 1.8 | 77.8 ± 2.3 | 8.9 ± 2.0 | -0.7 ± 2.4 | -46.7 ± 2.1 | 120.4 ± 1.8 | 17.8% |
| small-k50 | 125.3 ± 1.8 | 84.5 ± 2.3 | 8.7 ± 2.0 | 2.7 ± 2.4 | -39.8 ± 2.1 | 125.3 ± 1.8 | 17.6% |
| small-k50eq | 127.9 ± 1.8 | 84.4 ± 2.3 | 11.6 ± 2.0 | 4.9 ± 2.4 | -36.3 ± 2.0 | 127.9 ± 1.8 | 18.7% |
| small-k200 | 128.9 ± 1.9 | 85.6 ± 2.3 | 11.5 ± 2.0 | 4.2 ± 2.4 | -40.6 ± 2.0 | 128.9 ± 1.9 | 17.9% |
| standard-k10 | 105.1 ± 1.8 | 64.7 ± 2.3 | 5.2 ± 2.0 | 7.3 ± 2.4 | -40.1 ± 2.1 | 105.1 ± 1.8 | 18.1% |
| standard-k50 | 111.7 ± 1.9 | 67.3 ± 2.3 | 4.6 ± 2.0 | 13.4 ± 2.4 | -36.6 ± 2.1 | 111.7 ± 1.9 | 18.9% |
| standard-k50eq | 107.3 ± 1.8 | 66.2 ± 2.3 | 3.2 ± 1.9 | 16.4 ± 2.4 | -29.8 ± 2.1 | 107.3 ± 1.8 | 19.1% |
| standard-k200 | 112.3 ± 1.9 | 66.4 ± 2.3 | 3.5 ± 2.0 | 13.8 ± 2.4 | -35.8 ± 2.0 | 112.3 ± 1.9 | 18.8% |

References on the same deals (`blueprint reference`, `runs/phase5_gate/after/references.jsonl`):

| Strategy | 56 bets, 1-4 | 56 bets, 3-4 | fcpa, 1-4 | fcpa, 3-4 | fc, 3-4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Always call | 320.8 ± 2.1 | 465.0 ± 2.2 | 320.8 ± 2.1 | 465.0 ± 2.2 | 0.0 ± 0.0 |
| Random action | 465.4 ± 3.8 | 767.3 ± 4.1 | 402.7 ± 3.7 | 763.3 ± 4.1 | 10.2 ± 0.8 |
| Random kind of action | 353.3 ± 3.5 | 555.4 ± 3.8 | 266.4 ± 3.4 | 502.4 ± 3.8 | 60.8 ± 2.6 |

Under `b56_14` LBR wins 33% to 40% as much from a blueprint as from always calling (105 to 129
against 321), and under `b56_34` 14% to 18% as much. Against always call `fc34` wins nothing by
construction: neither ever bets, so every hand goes to a showdown.

### The gate: fails (3 of 7 conditions)

Paired differences of M on the same deals (the second run minus the first; negative is better):

| Condition | Difference | In SE | Holds |
| --- | ---: | ---: | --- |
| Sizes help, 10 buckets: standard - small | -15.3 ± 1.6 | -9.5 | yes |
| Sizes help, 50 buckets | -13.6 ± 1.6 | -8.5 | yes |
| Sizes help, 200 buckets | -16.6 ± 1.6 | -10.5 | yes |
| Buckets help, small menu: k50 - k10 | +4.9 ± 1.5 | +3.2 | no |
| Then flattens, small menu: k200 - k50 | +3.6 ± 1.4 | +2.5 | no |
| Buckets help, standard menu: k50 - k10 | +6.6 ± 1.4 | +4.6 | no |
| Then flattens, standard menu: k200 - k50 | +0.6 ± 1.4 | +0.4 | no (flat, but nothing fell before it) |

- **Bet sizes help, by a lot.** The standard menu is 13.6 to 16.6 bb/100 less exploitable at
  every bucket count, 8.5 to 10.5 SE.
- **Buckets do not.** From 10 to 50 buckets LBR rises on both menus. From 50 to 200 it rises
  again on the small menu and is flat on the standard one. The same holds setting by setting
  (`results.md`, paired differences): no LBR setting falls by 2 SE when buckets are added, and
  most rise. On fresh deals the verdict is the same (the checks below).

### Checks after the gate (not pre-registered)

Three checks added once the gate's results were in (`runs/phase5_gate/after/`; `checks.py`,
output in `checks.md`):

1. **Fresh deals.** Every run's final strategy again with `b56_14` (M on seed 778 for every
   run), on a third deal set: seed 779, 100,000 hands. The gate's comparisons, paired on each
   seed's deals:

   | Comparison | Seed 778 (the gate) | Seed 779 | Both, 200,000 hands |
   | --- | ---: | ---: | ---: |
   | Sizes, 10 buckets: standard - small | -15.3 ± 1.6 | -13.3 ± 1.6 | -14.3 ± 1.1 |
   | Sizes, 50 buckets | -13.6 ± 1.6 | -15.6 ± 1.6 | -14.6 ± 1.1 |
   | Sizes, 200 buckets | -16.6 ± 1.6 | -18.6 ± 1.6 | -17.6 ± 1.1 |
   | Buckets, small menu: k50 - k10 | +4.9 ± 1.5 | +5.0 ± 1.5 | +4.9 ± 1.1 |
   | Buckets, small menu: k200 - k50 | +3.6 ± 1.4 | +1.1 ± 1.4 | +2.3 ± 1.0 |
   | Buckets, standard menu: k50 - k10 | +6.6 ± 1.4 | +2.6 ± 1.5 | +4.6 ± 1.0 |
   | Buckets, standard menu: k200 - k50 | +0.6 ± 1.4 | -1.9 ± 1.4 | -0.6 ± 1.0 |
   | Equity - OCHS, small menu | +2.6 ± 1.5 | -2.2 ± 1.5 | +0.2 ± 1.1 |
   | Equity - OCHS, standard menu | -4.4 ± 1.5 | -5.9 ± 1.5 | -5.2 ± 1.0 |

   - The gate's verdict is the same on seed 779 alone and on both deal sets together: the
     three sizes conditions hold, the four buckets conditions don't.
   - Every run scored 1 to 8 bb/100 more on seed 779: luck of the deals that all runs share,
     which the paired differences cancel.
   - The gaps between the two seeds are within 1.3 SE for 7 of these 9 comparisons, and 2.0 and
     2.3 SE for the other two.
   - One measurement stands out: standard-k10 on seed 778, 105.1, against 116.0 ± 2.6 on seed
     777 (its last stage, 50,000 hands) and 112.9 ± 1.8 on seed 779. Measured again it is the
     same deal by deal (check 2), so it is the luck of those deals for that strategy, about 3
     SE. It makes the standard menu's rise from 10 to 50 buckets larger on seed 778 (+6.6) than
     on seed 777 (-1.6 ± 2.1) or seed 779 (+2.6). On none of the three does it fall.
2. **The same measurement twice.** standard-k10 and small-k10 on seed 779 by two separate
   processes, and standard-k10 on seed 778 again after the checks: identical deal by deal each
   time. An LBR measurement depends only on the strategy file, the setting and the seed.
3. **Longer training.** small-k10 trained on from its stop at 8M iterations to 64M (8 times), and
   small-k200 from 64M to 256M (4 times), then measured on the final deals:

   | Run | `b56_14` at the stop | Trained on | Change | `fcpa34` at the stop | Trained on | Change |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | small-k10, 8M to 64M | 120.4 ± 1.8 | 125.0 ± 1.8 | +4.6 ± 1.3 | -0.7 ± 2.4 | 1.5 ± 2.4 | +2.2 ± 2.0 |
   | small-k200, 64M to 256M | 128.9 ± 1.9 | 131.4 ± 1.9 | +2.5 ± 1.0 | 4.2 ± 2.4 | 6.7 ± 2.4 | +2.5 ± 1.8 |

   Both rose with more training, as every run did before its stop, and small-k200 stays above
   small-k10: +6.4 ± 1.4 under `b56_14` after training on (k10 at 64M, k200 at 256M), against
   +8.5 ± 1.6 at their stops; under `fcpa34`, +5.3 ± 2.4 against +4.9 ± 2.5. Training on took
   6 and 26 minutes.

### Why the buckets half fails, and what it does and doesn't show

- **What LBR wins at 20bb comes mostly from bets the menu doesn't have.**
  - `b56_14` wins 105 to 129 bb/100; `fcpa14`, the same exploiter with only a pot bet and all
    in, wins 3 to 12.
  - With the 56 sizes, 18% of the blueprint's decisions are off the tree (17.6% to 19.1% in every
    run, whatever the menu or buckets). Off the tree it checks or calls whatever it holds: after
    a raise where the menu has none, or after a raise read as the menu's all in when the real
    hand goes on.
  - So M measures the betting abstraction and its translation far more than the card
    abstraction. More sizes help there; more buckets can't.
- **But buckets don't help where LBR stays on the menu either.** On the small menu `fcpa`'s bets
  (a pot and all in) are exactly menu bets (0.0% off the tree), and `fcpa14` and `fcpa34` don't
  fall from 10 to 200 buckets (+2.6 ± 2.2 and +4.9 ± 2.5). No setting falls by 2 SE when buckets
  are added, on either menu.
- **It isn't that the finer runs were stopped early.** They got 4 to 8 times the iterations of the
  coarse ones, and LBR rises as a run converges, so stopping them later would raise their LBR
  further, not lower it. Trained on (check 3 above), small-k10 rose by 4.6 and small-k200 by 2.5,
  and the gap between them stayed (+6.4 ± 1.4).
- **It isn't one lucky set of deals.** On a third deal set (check 1) the verdict is the same, and
  pooled over the two 100,000-hand deal sets, M rises by 4.9 and 4.6 bb/100 from 10 to 50 buckets (4.6 and
  4.5 SE) and moves by +2.3 and -0.6 from 50 to 200.
- **Why, then.** Not tested here; possible reasons:
  1. At 20 big blinds most of the game's value is decided before the flop, where every run uses
     the same exact 169 classes, and after it the stacks are at most 3.5 pots, where coarse
     equity buckets already separate most of what matters.
  2. Finer abstractions are not guaranteed to be less exploitable (Waugh et al. 2009,
     "abstraction pathologies"), and the buckets here are imperfect recall: each street is
     clustered without the earlier ones.
  3. A finer strategy fits the abstract betting more closely, so it may lose more when LBR leaves
     it (the overfitting Johanson et al. 2011 saw as abstract strategies converge).

  Which of these it is would show at deeper stacks: the bucket half at 100 big blinds (standard
  menu, 10, 50 and 200 buckets: 7.2M information sets at 200) takes about 3 to 4 hours here.
- **The references** (always call 320.8, random kind of action 353.3, random action 465.4 under
  `b56_14`): LBR wins 33% to 40% as much from a blueprint as from always calling.
- **The standard menu is not better everywhere**: where LBR only checks and calls until the turn
  (`fcpa34`, `fc34`) it is 3 to 12 bb/100 more exploitable than the small menu (1.9 to 5.0 SE). Its
  M is lower because `b56_14` and `b56_34` gain far more.

### OCHS against equity on the river

At 50 buckets, the second run minus the first, paired on the final deals:

| Menu | `b56_14` (M) | `b56_34` | `fcpa14` | `fcpa34` | `fc34` |
| --- | ---: | ---: | ---: | ---: | ---: |
| small, equity - OCHS | +2.6 ± 1.5 | -0.1 ± 2.1 | +2.9 ± 2.1 | +2.2 ± 2.4 | +3.5 ± 1.9 |
| standard, equity - OCHS | -4.4 ± 1.5 | -1.2 ± 2.2 | -1.4 ± 2.0 | +3.0 ± 2.3 | +6.8 ± 1.8 |

- On M, equity is lower on the standard menu on both deal sets (-4.4 ± 1.5 on seed 778, -5.9 ±
  1.5 on seed 779; -5.2 ± 1.0 together, 5.0 SE) and no different on the small one (+2.6 and
  -2.2; +0.2 ± 1.1 together). The pre-registered rule asks for a win on both menus, so **Phase 6
  keeps OCHS**, the choice in the literature (Johanson et al. 2013). They cost the same to train.
- The evidence is split, not empty. Where LBR's play is about the river (`fc34`: check and call
  to the turn, then fold or call), OCHS is better on both menus, by 1.9 and 3.8 SE (seed 778
  only). M under `b56_14` mostly measures the bet translation (above), which is not what the
  river feature is for.
- Phase 6 uses the standard menu after the flop, so its result there matters more. The cheap
  way to settle it is the same pair with deeper stacks, where more of the pot is played on the
  river.

### Small bets: read as the smallest size (the default) or as a check or call

The check-or-call reading minus the default, paired:

| Run | `b56_14` | `b56_34` |
| --- | ---: | ---: |
| small-k10 | +3.7 ± 0.5 | +28.7 ± 1.0 |
| small-k50 | +4.0 ± 0.5 | +31.5 ± 1.1 |
| small-k50eq | +3.4 ± 0.5 | +32.3 ± 1.0 |
| small-k200 | +4.7 ± 0.5 | +29.4 ± 1.0 |
| standard-k10 | +0.2 ± 0.3 | +14.2 ± 0.8 |
| standard-k50 | -0.3 ± 0.4 | +14.7 ± 0.8 |
| standard-k50eq | -1.7 ± 0.4 | +16.6 ± 0.8 |
| standard-k200 | +0.2 ± 0.3 | +14.3 ± 0.8 |

The other three settings make no bet below the menu's smallest size and are the same deal for
deal under both readings (a check that the option changes nothing else). **Phase 6 keeps the
default**: the check-or-call reading is worse by 14 to 32 bb/100 on the turn and river on every
run, and better by 2 SE only once (standard-k50eq, `b56_14`, -1.7).

### Speed and memory at 20 big blinds

Iterations per second on 4 threads, from the gate's own sessions (averaged over each run):

| Menu | 10 buckets | 50 buckets | 200 buckets |
| --- | ---: | ---: | ---: |
| small | 160,289 | 145,148 | 122,991 |
| standard | 76,890 | 64,522 | 53,464 |

One iteration is one external-sampling traversal for each player. It visits about 190 game
states on the small menu and 360 to 380 on the standard one, so the speed in states is about the
same, 18 to 30 million a second on 4 threads, and falls as the table grows.

Threads, `blueprint bench`, standard-k200 at 20bb with linear weighting, 60 seconds each after
60 seconds of warm-up (`runs/phase5_gate/after/bench.jsonl`):

| Threads | Iterations/s | Per thread | States/s | Speed-up |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 15,027 | 15,027 | 4.29M | 1.00 |
| 2 | 28,042 | 14,021 | 8.61M | 1.87 |
| 3 | 45,055 | 15,018 | 14.86M | 3.00 |
| 4 | 56,058 | 14,014 | 19.04M | 3.73 |

Four threads run at 93% of four times one thread. The earlier benches, before the gate, gave
3.45 on the same game and 3.70 on standard-k50, but 2.92 on small-k10, whose 15,000 information
sets the threads share more often. The whole table here is 67 MB, inside this machine's 260 MB
L3 cache; the Phase 6 table is not (below).

Memory, from each run's last session (cfr's `Mccfr::memory`, every array and the index):

| Run | Information sets | Slots | Bytes per information set | Table | Process, peak | Strategy file | Checkpoint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| small-k10 | 14,828 | 37,697 | 65.0 | 1.0 MB | 149 MB | 0.08 MB | 0.7 MB |
| small-k50 | 66,028 | 166,177 | 62.6 | 4.1 MB | 162 MB | 0.33 MB | 3.2 MB |
| small-k50eq | 66,028 | 166,177 | 62.6 | 4.1 MB | 165 MB | 0.33 MB | 3.2 MB |
| small-k200 | 258,028 | 647,977 | 62.9 | 16.2 MB | 225 MB | 1.30 MB | 12.7 MB |
| standard-k10 | 64,578 | 166,869 | 64.1 | 4.1 MB | 225 MB | 0.33 MB | 3.2 MB |
| standard-k50 | 282,339 | 714,710 | 60.3 | 17.0 MB | 238 MB | 1.43 MB | 13.9 MB |
| standard-k50eq | 282,340 | 714,713 | 60.3 | 17.0 MB | 242 MB | 1.43 MB | 13.9 MB |
| standard-k200 | 1,098,940 | 2,769,113 | 60.8 | 66.8 MB | 424 MB | 5.54 MB | 54.1 MB |

- **About 60 to 65 bytes an information set**: 12 bytes for each of its 2.5 actions (a 32-bit
  regret and a 64-bit strategy sum) and about 30 bytes of index.
- **The process** holds the bucket tables (about 140 MB whatever the bucket count) and, in the
  gate, LBR's preflop tables, so it peaks at 150 to 420 MB.
- **The strategy file** is 2 bytes a slot. **The checkpoint** is 19 bytes an information set
  plus 12 a slot.

### Pruning

Pluribus's negative-regret pruning (an action whose regret is below the threshold is skipped
with probability 0.95, never on the river) on standard-k200, switched on at 10M iterations.
`blueprint bench`, 300 seconds of warm-up (about 17M iterations), then 120 seconds on 4 threads
(`runs/phase5_gate/after/bench-prune.jsonl`):

| Threshold | Iterations/s | States per iteration | States/s |
| --- | ---: | ---: | ---: |
| none | 50,729 | 377 | 19.1M |
| -10,000 big blinds | 51,907 (+2.3%) | 342 | 17.8M |
| -100,000 big blinds | 51,831 (+2.2%) | 382 | 19.8M |

Pruning hardly pays at this length. Regrets don't fall far enough: in small-k200's checkpoint at 64M
iterations, 14% of the regrets are below -10,000 big blinds, 1.2% below -100,000 and 0.2% below
-300,000, and 11 of 648,000 are at the floor of -3.1 million. Pluribus's threshold is -3 million big
blinds in these units, so at this length it would prune almost nothing. No positive regret is near
the 32-bit limit (the largest is 2,000 to 4,100 big blinds, where the limit is 21 million). Pruning
stays off for the projection below. Whether it pays in Phase 6 depends on how far regrets fall in a
run of that length, so it should be benched there after a few hours of training rather than assumed.

### The Phase 6 game on this machine

The game the brief asks to project: heads-up, 200 big blinds, 200 buckets per postflop street,
a rich preflop (the `rich` menu: the wide menu's preflop with 8 opens, 5 3-bets, 4 4-bets and 2
5-bets, each with all in, then the standard menu after the flop). `blueprint size --stack 200
--menu rich --buckets 200`: 97,158,404 information sets and 251,686,705 regret slots.

It was trained here for 25 minutes on 4 threads, through the `tools/cloud` trainer contract
(SIGTERM, exit 75), then resumed on 1 thread for 5 minutes, to measure its speed and memory
(`runs/phase5_gate/after/rich/log.jsonl`, `projection.md`). It is not a usable strategy.

| Session | Threads | Iterations | Iterations/s | States/s | States per iteration | Information sets met | Table | Resident |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 0.0M to 1.0M | 13,448 | 9.4M | 697 | 55.0M (57%) | 3.93 GB | 5.24 GB |
| 2 | 4 | 1.0M to 2.6M | 14,217 | 11.2M | 789 | 71.7M (74%) | 4.43 GB | 5.74 GB |
| 4 | 4 | 4.3M to 5.8M | 11,699 | 11.4M | 973 | 84.6M (87%) | 4.81 GB | 6.12 GB |
| 6 | 4 | 7.2M to 8.5M | 10,504 | 11.0M | 1,051 | 89.0M (92%) | 4.94 GB | 6.24 GB |
| 8 | 4 | 9.8M to 11.0M | 9,259 | 10.1M | 1,094 | 91.2M (94%) | 5.00 GB | 6.31 GB |
| 10 | 4 | 12.1M to 13.3M | 9,867 | 11.0M | 1,110 | 92.5M (95%) | 5.04 GB | 6.34 GB |
| 12 | 4 | 14.4M to 15.1M | 9,444 | 10.7M | 1,134 | 93.3M (96%) | 5.06 GB | 6.37 GB |
| 13 | 1 | 15.1M to 15.8M | 2,322 | 2.6M | 1,132 | 93.6M (96%) | 7.22 GB | 7.39 GB |

Sessions of about 2 minutes, each ending with a save; all 13 are in `projection.md`.

- **Speed** holds at 10 to 11 million states a second on 4 threads while the table grows from 4
  to 5 GB, far past this machine's 260 MB L3 cache, and 4 threads ran at full speed each: 2.68M
  states a second per thread in the last 4-thread session, 2.63M on 1 thread just after. At 20bb,
  where the table fits in the cache, 4 threads gave 93% of that.
- **States per iteration** rise as the strategy leaves uniform play: 697 at 1M iterations,
  1,008 at 7M, 1,134 at 15M. At 20 big blinds they rose about 12% more from 4M iterations to
  the stop.
- **Memory**: 3.02 GB of slots (12 bytes each) and the index. During the run the index was 2.15 GB
  with 96% of the information sets met, with room for the rest (a shard doubles past three
  quarters full), so a fresh run's table ends at about 5.2 GB. A checkpoint load sizes the index
  at twice the information sets (`cfr`'s `SharedTable::with_capacity`), so after the resume it
  was 4.30 GB and the table 7.22 GB. The whole process was 6.4 GB resident on 4 threads and 7.4
  GB after the resume.
- **Saves** took 5 to 11 seconds every 2 minutes. The checkpoint at 93.3M information sets was
  4.69 GB, exactly 19 bytes an information set and 12 a slot, so 4.87 GB for the whole game.
- **The contract held**: SIGTERM at 15,107,138 iterations, a save, exit 75; the 1-thread
  session resumed at exactly 15,107,138 and stopped the same way.

### Phase 6 projection

`runs/phase5_gate/projection.py`, output in `runs/phase5_gate/projection.md`. The hours come from
two numbers: the work the run needs (game states to visit) and the speed on the rented machine.
Neither is measured for Phase 6 itself, so each is given as a range.

**Work.** How much training the gate's runs needed to reach the gate's level of convergence (the
strategy changes by 8% over a doubling), read off two ways:

1. Iterations against information sets, a power law fitted to the eight runs: iterations ≈
   4.39e4 × (information sets)^0.53. At 97.2M information sets: 7.4e8 iterations (1-sd band
   3.8e8 to 1.4e9). At the Phase 6 game's 1,134 states per iteration (measured, and rising as it
   trains: 1.0 to 1.5 times that), 1.0e12 states (4.3e11 to 2.4e12).
2. States per information set as at 20 big blinds: the runs visited 20,000 to 99,000 states per
   information set (median 57,600) before they reached the bar. For 97.2M information sets that
   is 5.6e12 (2.0e12 to 9.7e12) states.

The two disagree by a factor of 4 to 6. The power law says bigger games need fewer visits per
information set, which held from 15,000 to 1.1M information sets here (iterations grew as the
0.53 power of the information sets), but it is extrapolated 88 times beyond the largest run.
The second model assumes no such saving. Neither knows that a 200 big blind game has longer
hands and deeper betting than a 20 big blind one, so a 20bb run is a shaky guide to the 200bb
one either way.

**Speed on a c4a-highmem-64** (64 Arm cores, Google's Axion, 512 GB), from the 1-thread speed
measured in the Phase 6 game here (2.63M states a second, 96% of the table met), times 64
threads, times three guesses, each (slow, central, fast):

- an Axion core against one of this machine's 2.1 GHz Xeon cores: 0.8, 1.0, 1.5 (not measured;
  no Arm machine here);
- 64 threads against 64 times one thread: 0.5, 0.7, 0.9 (4 threads gave 0.93 at 20bb and 1.02
  in the Phase 6 game here, but 64 threads share one memory system, and the Phase 6 table is
  far outside any cache);
- the whole table met against 96% met here: 0.85, 0.95, 1.0.

That gives 57M (slow), 112M (central) and 227M (fast) states a second.

**Hours**, the work over the speed (low is the low work at the fast speed, high the high work
at the slow speed):

| Work model | States, low / central / high | Hours, low | Hours, central | Hours, high | Spot cost, central |
| --- | --- | ---: | ---: | ---: | ---: |
| Power law in iterations | 4.3e11 / 1.0e12 / 2.4e12 | 0.5 | 2.5 | 11.8 | $5 |
| States per information set as at 20bb | 2.0e12 / 5.6e12 / 9.7e12 | 2.4 | 13.9 | 46.9 | $28 |

Spot cost at $2.05 an hour (c4a-highmem-64, us-central1, `BENCHMARKS.md`, read 26 Nov 2026). The
high end, 47 hours, is $96 spot.

- **Memory is not the constraint.** The table needs 5.2 GB in a fresh run and 7.3 GB after a resume,
  the whole process 6.4 to 7.4 GB (measured), the checkpoint 4.9 GB and the strategy file 0.5 GB.
  The 512 GB of a c4a-highmem-64 is about 60 times what it needs: a c4a-highcpu-64 (the same 64
  cores with 128 GB) runs it with room to spare, at $1.31 an hour spot against $2.05
  (`BENCHMARKS.md`, prices read 26 Nov 2026). Finer buckets fit too: the table grows with the
  buckets (`blueprint size`), and at 1,000 a street (484M information sets, 1.25 billion slots) it
  would be about 27 to 39 GB at the same bytes per slot and per information set.
- **The hours are uncertain by a factor of about 100** (0.5 to 47 hours), most of it from the work,
  not the speed. The way to narrow it is cheap: a few hours on the rented machine, with LBR and the
  change measure at each doubling, gives the real speed on 64 threads and the start of the real
  convergence curve, at a few dollars an hour.
- **What converged means here** is the gate's bar (8% change over a doubling, LBR flat), not
  Phase 6's gate ("LBR falls at every checkpoint; beats B0 heads-up by 2.5 SE"). At 20 big
  blinds LBR rose as the runs converged, so Phase 6's first gate condition may not hold as
  written for a blueprint judged by LBR with off-menu bets.

### B0 against the blueprint (run check)

`tools/b0_arena.py blueprint:<standard-k200's final strategy> --stack-bb 20 --deals 1000 --seed
2027` (`runs/phase5_gate/after/b0.json`, `b0.out`): 1,000 deals, each played twice with the seats
swapped, all-in hands scored by equity (38 adjusted).

- The blueprint won +24.9 ± 6.8 bb/100 (3.7 SE; +27.2 on the button, +22.6 in the big blind).
- B0 gave 4,111 instructions, none illegal, none flagged by the simulator's always-wrong checks.
- 282.7 seconds, 7.1 hands a second, 68.8 ms per B0 instruction (99% of it in B0's advice).

As pre-registered, this only shows the path works end to end: a 20 big blind match of 2,000
hands is not evidence for Phase 6's gate (heads-up, 200bb, 2.5 SE).

### The cloud trainer contract

`runs/phase5_gate/cloud_local_test.py` runs `tools/cloud`'s real supervisor with the blueprint
trainer on this machine, as two machines: the first trains, every process gets SIGTERM, the
trainer saves at 2,558,692 iterations and exits with 75, and the supervisor uploads it; the
second starts with an empty disk, downloads it, resumes at exactly 2,558,692 and finishes, and
the run's state is "done". The rich run above used the same contract.

### Decision

**Decision (Kevin, 27 Nov 2026): the failure is accepted and Phase 6 starts.**

- The sizes half passes clearly (8.5 to 10.5 paired SE at every bucket count), and that is
  what the Phase 6 game relies on (the `rich` menu). The buckets half fails at 20 big blinds.
  It is checked again at 100 big blinds (standard menu, 10, 50 and 200 buckets), as
  information, before the full Phase 6 run. Phase 6 keeps 200 buckets and OCHS on the river.
- **Phase 6's gate changed** (the roadmap in `README.md`). It was "LBR falls at every checkpoint;
  beats B0 heads-up by 2.5 SE". It is now: the last checkpoint beats the first head-to-head by
  2.5 SE (duplicate deals in the Rust arena), and the blueprint beats B0 heads-up by 2.5 SE. LBR,
  with menu bets only and with the 56 sizes, is measured at every checkpoint and reported, not
  pass or fail. Why: in all eight runs here LBR with off-menu bets rose as training went on (for
  example small-k200 from 119.8 bb/100 at 4M iterations to 131.6 at 64M), so the old wording
  would judge the betting abstraction rather than the training. Rule 1 (`README.md`, Rules) is
  unchanged.
- **The Phase 6 machine** is a c4a-highcpu-64 (64 Arm cores, 128 GB, about $1.31 an hour spot,
  against $2.05 for the c4a-highmem-64 the projection priced): the game needs 6.4 to 7.4 GB.
- **Spending**: first a calibration run of about 2 hours, capped at $10, that measures the speed
  on 64 threads, LBR and the change at each doubling. The cap for the full run is set from what
  it measures. At $1.31 an hour, the projection above is about $3 to $18 at the central speed
  and about $61 at the high end of every range.

### Not done

- **Why the buckets half fails** is not tested. The cheapest next step is the bucket half at 100
  big blinds (standard menu, 10, 50 and 200 buckets; 7.2M information sets at 200), about 3 to 4
  hours here. (Done after the gate: "Phase 5 check: buckets at 100 big blinds", below.)
- **Bucket counts above 200**, and potential-aware river buckets.
- **Pruning on a long run**, and Linear CFR's interval and length (Pluribus's, unchanged).
- **The speed on Arm and on 64 threads**: guessed above, not measured.
- **LBR's `fc14`** (30 times slower) and settings with more sizes on the flop only.
- **Phase 6 itself.** Nothing was rented.

## Phase 5 check: buckets at 100 big blinds (27 Nov 2026)

A check added after the gate, not a gate run. At 20 big blinds more buckets didn't lower LBR's
win rate; Kevin asked whether that is the stack depth or will carry into Phase 6. The plan
(`docs/research/runs/phase5_100bb/README.md`, `plan.json`) was committed before training
(350f9c4): heads-up, 100 big blinds, the standard menu, OCHS on the river, 10, 50 and 200 buckets
a street, the gate's training settings and stop rule (change at most 0.08, LBR flat, cap 256M),
then LBR on the same 100,000 deals (seed 778) for all three with six settings (the gate's five
and `fc14`). Results, tables and files are in that folder (`results.md`, `checks.md`).

- **Training.** All three converged: standard-k10 at 16M iterations (7 minutes), standard-k50
  at 64M (40 minutes), standard-k200 at 128M (1.6 hours, 22,786 iterations a second, 1.6 GB).
  M is `b56_14` for all three: 592.6 ± 7.9, 575.6 ± 7.7 and 592.9 ± 7.7 bb/100.
- **The plan's verdict**: buckets help from 10 to 50 (M -16.9 ± 7.8, 2.2 paired SE), then M
  rises again from 50 to 200 (+17.3 ± 7.0, 2.5 SE), so it doesn't flatten. None of the plan's
  four outcomes fits; standard-k200's M equals standard-k10's (+0.4 ± 7.7).
- **On a second deal set** (seed 779, not pre-registered): 10 to 50 is -24.0 ± 7.7 (3.1 SE),
  50 to 200 +7.0 ± 7.0. Pooled over both: -20.5 ± 5.5 (3.7 SE), +12.2 ± 5.0 (2.5 SE), and 10 to
  200 -8.3 ± 5.4 (1.5 SE). All of the fall from 10 to 50 is with the blueprint on the button.
- **Near the menu, more buckets are more exploitable.** From 10 to 200 buckets (seed 778):
  `fcpa14` +36.5 (4.9 SE), `fcpa34` +42.8 (6.6 SE), `b56_34` +42.3 (6.1 SE), `fc34` +13.5 (3.6
  SE); at 20 big blinds the same settings moved by at most 2.7 SE. With `fcpa14` only 1.5% to
  1.7% of the blueprint's decisions are off the tree, so this is not mainly the bet translation.
- **Answer.** Partly the stack depth: at 100 big blinds 10 buckets are measurably too coarse.
  But LBR shows no gain from 50 to 200 buckets, and the near-menu settings get worse at every
  step, more than at 20 big blinds, so this is likely to carry into Phase 6.
- **For Phase 6.** Its gate is head to head and against B0, with LBR only reported (Phase 5: the
  gate, Decision), so the gate is unchanged. But LBR at 100 big blinds goes against 200 buckets
  over 50 (M +12.2 ± 5.0 pooled, `fcpa34` +18.5 ± 6.5), and Phase 6's LBR readings shouldn't be
  expected to show what 200 buckets buy. LBR measures the worst case, not play against a real
  opponent: if 200 buckets are to be checked before the full run, the cheap way is standard-k50
  against standard-k200 head to head at 100 big blinds in the arena (done after the check:
  standard-k200 wins, below). Why finer buckets are more exploitable is not tested (the gate's
  three candidates stand).
- **Scale.** LBR wins 1,671.7 ± 10.9 bb/100 from always calling at 100 big blinds; the three
  blueprints give it 34% to 35% of that (33% to 40% at 20 big blinds).

### Head to head: standard-k50 against standard-k200 (added after the check)

Informational, not a gate run. The plan (`docs/research/runs/phase5_100bb_h2h/plan.md`) was
committed before the main run (171028d), with the manager's rule: standard-k200 ahead by 2.5 SE
means the extra buckets pay off in play; standard-k50 ahead by 2.5 SE is flagged before Phase
6's full run; anything else is inconclusive. The check's final strategy files, the Rust arena
(duplicate deals with the seats swapped, the all-in equity adjustment), 2,000,000 deals a match,
sized from a pilot on other seeds.

- **standard-k200 beats standard-k50 by 3.74 ± 0.48 bb/100 (7.7 SE)**, and by 3.74 ± 0.49 on
  fresh deals: the extra buckets pay off in play. Nothing to flag; Phase 6's gate is unchanged.
- **The sanity check passes**: standard-k50 beats standard-k10 by 13.28 ± 0.52 (25.7 SE), as LBR
  found from 10 to 50. standard-k200 beats standard-k10 by 15.03 ± 0.52. Each step up in
  buckets wins, by less each time.
- **By seat** (each figure includes the button's advantage of about 15 bb/100): standard-k200
  wins 19.29 ± 0.91 on the button and loses 11.81 ± 0.91 in the big blind against standard-k50.
- **So from 50 to 200 buckets, play and LBR disagree**: LBR found standard-k200 more exploitable
  (M +12.2 ± 5.0 pooled), yet it beats standard-k50. This supports Phase 6's 200 buckets, and
  says again that Phase 6's LBR readings are not the value of its card abstraction. Both
  blueprints share the menu, so the match doesn't test play against bets off it.
- **Added after review** (not pre-registered; doesn't change the decision): the main match and
  the replication agreed to 0.0023 bb/100, by chance. Their deals differ, and ten more fresh
  seeds (9203 to 9212) give +2.41 to +4.33 with the spread their SEs predict (p = 0.38). Pooled
  over 12 seeds: +3.57 ± 0.14 bb/100 (`runs/phase5_100bb_h2h/extra.md`).

## Phase 6: ready to launch (27 Nov 2026)

Phase 6 of the roadmap: the heads-up blueprint, Linear Monte Carlo CFR with negative-regret
pruning, trained on a rented Google Cloud machine. This gets it ready: when Kevin approves the
spending, one `python -m tools.cloud launch` on his computer starts the run, and one command
measures every strategy file it writes. Nothing was rented or launched. The plan, the settings
and how they were chosen, the costs and the gate's readings: `runs/phase6/README.md`.

In short:

- **The run** (`runs/phase6/trainer.json`): 200 big blinds, the `rich` menu, 200 buckets a
  postflop street with OCHS on the river, seed 1, 64 threads on a c4a-highcpu-64 (64 Arm cores,
  128 GB; $1.4714 an hour all in at Google's Spot price of 27 Nov 2026; the trainer needs 9 GB at
  most). Linear weighting every 1.75M
  iterations up to 70M, pruning from 35M at -3 million big blinds with probability 0.95:
  Pluribus's schedule as fractions of a nominal run of 2e9 iterations, the middle of the Phase 5
  projection, and Pluribus's threshold, checked against the regrets this game reaches.
- **A strategy file at each doubling**, 1M to 8,192M (14 files of 0.5 GB), each with the change
  from the stage before, the regrets by street and what pruning skipped, kept in the bucket and
  downloaded with `python -m tools.cloud artifacts --download DIR`. Any other checkpoint can be
  exported off the machine (`blueprint export`).
- **The bucket tables** go in the launch bundle (138 MB), not built on the machine: cheaper, and
  the machine trains with exactly the bytes Kevin's evaluation reads.
- **One evaluation command**, `tools/blueprint_eval.py`: LBR (`fcpa14` and `b56_14`) on the same
  deals for every file, head to head in the arena between consecutive files and last against
  first, B0 at 200bb split over processes, the stop rule at each stage, a projection of where it
  stops, and the gate's reading.
- **The dress rehearsal** passed here (`python -m tools.cloud local-test` with the real trainer
  and `trainer.json`, 4 threads, 19.2 minutes): a SIGTERM saved at 2,038,070 iterations, a new
  machine with an empty disk got the checkpoint and the strategy files back and resumed at
  exactly that iteration, and the stop marker ended it "stopped" at 8,033,450.
- **The small-scale check** (`runs/phase6/check.md`): the settings scaled to 8M iterations, two
  runs here with pruning on and off. Pruning trains: on the same deals LBR wins -26 ± 34
  (`fcpa14`) and -23 ± 32 (`b56_14`) bb/100 less against the pruned strategy, head to head it
  is +2.1 ± 10.9, and it skipped 98.4M actions, for 6.8% more iterations a second by the end.
- **The plan**: the cheap real test (a few cents), then a calibration run of about 2 hours (about
  $3, capped at $10) that measures the speed on 64 Arm threads and the start of the convergence
  curve, then the same run going on to the stop rule, with a cap worked out from what the
  calibration measured. At the Phase 5 projection's speeds it stops at the stage at 1,024M (2.9
  hours, $4.30) or 8,192M (23 hours, $33.80), centrally; 45 hours ($66.70) at the high end.
- **The gate**, Kevin's wording of 27 Nov 2026, pre-registered (`runs/phase6/README.md`, "The
  gate"): the last stage file beats the first (1M) head to head by 2.5 SE (200,000 deals, seed
  6101), and beats B0 heads-up by 2.5 SE, in a match sized from a 4,000-deal sizing match's sd
  for an edge of 10 bb/100 (seeds 7201 on). LBR (`fcpa14`, `b56_14`, 20,000 hands, seed 6001) is
  reported at every stage.

### What was built

- **Strategies at stages** (`engine/crates/blueprint`, the cloud trainer): with
  `"strategies": {"first": F, "factor": K}` in the config, it writes `strategy-<iterations>.bps`
  at F, F x K, ... and the end, and a line in `stages.jsonl`: the change from the latest earlier
  stage on the disk (so after a resume on a new machine it is measured from the file that came
  back), the regrets by street (the share below -1,000 to -1,000,000 big blinds and below the
  pruning threshold, the lowest), pruning's counters, the export and measure times and the
  memory. A session never runs past the next stage.
- **A streaming export** (`cfr`, `Mccfr::for_each_set`, 17 lines with a test): the strategy file
  is written from one information set at a time. Before, an export copied every regret and
  strategy sum first, about 10 GB more for the Phase 6 game. This is the one change to the cfr
  crate; nothing in training changed.
- **`blueprint export`**: the strategy file of any checkpoint, off the machine.
- **`blueprint lbr --strategy A,B,...`**: several files in one process, so LBR's exact preflop
  win probabilities (about 3.8 minutes on 4 cores at the start of each process) are worked out
  once. Before, every file paid it.
- **`blueprint:<file>?tables=<dir>`** in `pokerscribe_engine` (`engine/crates/py`): a file
  trained on another machine played with the local copy of its tables (the checksums are still
  checked). The arena and B0 need it for files trained in the cloud.
- **`tools/cloud`**: artifacts (files matching `ARTIFACT_PATTERNS`, by default the strategy files
  and the trainer's JSON logs, uploaded as they are written, put back on a new machine, listed and
  downloaded by `artifacts`); `TRAINER_FILES` (files sent in the bundle, such as the tables);
  c4a-highcpu-64 as a documented option, with `check` testing the trainer's memory
  (`TRAINER_MEMORY_GB`) against the machine type in each zone and the disk against
  `CHECKPOINT_GB` and `ARTIFACTS_GB`; `watch` warns when the trainer's memory passes 90% of the
  machine; `local-test --trainer T --config C` is the dress rehearsal. With Google's figures
  of 27 Nov 2026 (from Kevin's console, through the manager session): c4a-highcpu-64 is the
  default machine, the prices are Google's, a Spot machine's IP is priced on its own ($0.0025 an
  hour), the disk is $0.08 a GB a month and provisioned IOPS and throughput above Hyperdisk
  Balanced's free baseline are counted in the cost, and `check` reads the C4A quota as Google
  names it ("CPUs per VM family", vm_family C4A) through the Cloud Quotas API, keeping the
  `C4A_CPUS` path and a "?" line when neither works. The Cloud Quotas path is tested only on a
  sample written from Google's documented format. 14 new tests.
- **`tools/blueprint_eval.py`** with `app/tests/test_blueprint_eval.py` (7 tests, on fake
  measurements).

### The evaluation on two early files

The rehearsal's 1M and 2M files (0.05% and 0.1% of the nominal run), to check every measurement
and what it costs (`runs/phase6/eval-early.md`):

| Measurement | 1M | 2M | 2M against 1M |
| --- | ---: | ---: | ---: |
| LBR `fcpa14`, bb/100 | +311 ± 34 | +264 ± 30 | -48 ± 36 (z -1.3) |
| LBR `b56_14`, bb/100 | +476 ± 36 | +394 ± 32 | -81 ± 39 (z -2.1) |
| Head to head, 200,000 deals | | | 2M wins +120.9 ± 4.5 (z +26.8) |
| B0, 4,000 deals | | the blueprint loses -96 ± 20 (z -4.7) | |

- B0 at 200bb: 15 to 18 hands a second per process, 11,752 instructions, none that couldn't be
  played as said and none flagged by the simulator's always-wrong checks.
- B0's sd was 1,291 bb/100 a deal. At that sd a 2.5 SE result needs 833,000 hands at an edge of
  5 bb/100, 208,000 at 10 and 52,000 at 20 (on 10 cores, 1.4 hours, 22 minutes and 5 minutes).
  Against a trained file the sd may be quite different; the summary measures it each time.
- LBR: 6 seconds (`fcpa14`) and 17 to 19 seconds (`b56_14`) per file at 20,000 hands after the
  start-up. Head to head: 400,000 hands in about 2 seconds of play, plus about 15 seconds to
  load the two files (a first try at 20,000 deals gave +150.4 ± 14.2; the default is now
  200,000).

### The small-scale check of the settings

`docs/research/runs/phase6/pruning_check.py` (results in `runs/phase6/check.md`): two runs of
the Phase 6 game on 4 threads to 8M iterations through the real trainer, with every iteration
count in `trainer.json` and the threshold multiplied by 0.004 (8M / 2e9): linear weighting every
7,000 up to 280,000, pruning from 140,000 at -12,000 big blinds, probability 0.95. Pruning on in
one, off in the other. Pre-registered in the script before it ran: training seed 1, LBR seed
6001 and 20,000 hands, head to head seed 6101 and 20,000 deals; pruning "trains" if the pruned
run is not worse by 2.5 SE on either measure and pruning skipped something.

| At 8M iterations | Pruning | No pruning |
| --- | ---: | ---: |
| Training time | 724 s | 754 s |
| Iterations a second, 4M to 8M | 11,448 | 10,718 |
| States per iteration, 4M to 8M | 822 | 883 |
| Actions skipped by pruning | 98.4M (25.6M by 4M) | 0 |
| Change from the 4M file | 0.1345 | 0.1341 |
| LBR `fcpa14`, bb/100 | +111.2 ± 28.0 | +137.1 ± 27.7 |
| LBR `b56_14`, bb/100 | +389.4 ± 30.3 | +412.2 ± 29.3 |

- LBR, pruning minus no pruning on the same deals: -25.9 ± 33.7 (`fcpa14`, z -0.77) and
  -22.9 ± 32.0 (`b56_14`, z -0.71). Head to head, pruning against no pruning: +2.1 ± 10.9
  bb/100 over 40,000 hands.
- The same states a second; 6.9% fewer states an iteration, so 6.8% more iterations a second at
  the end. The saving grows with the run (25.6M actions skipped by 4M, 98.4M by 8M); the
  calibration's stages measure it on the real run.
- At 8M, 4.0% of the preflop slots were below the threshold, 0.77% of the flop, 0.35% of the
  turn and 0.16% of the river (never pruned, only measured).
- **Pruning trains**, by the pre-registered reading.
- Not covered: the regret floor was not scaled (it stayed at -3.1M, which nothing reached), and
  the speed on 64 threads and the regrets of a real 2e9 run are only measured on the rented
  machine.

### Not done

- **Anything on Google's side.** Nothing was rented: not the cheap real test, not a C4A machine,
  not a real preemption notice.
- **The speed on 64 Arm threads**, and the Arm build: the calibration run measures them.
- **Whether `abstraction-build` gives the same tables on Arm as on x86.** Copying the tables makes
  it not matter for this run.
- **Stage pauses.** The export and the measures run on one thread while the other 63 wait, about
  1.5 minutes a stage (14 to 17 minutes of the calibration's 2 hours, 21 minutes over a whole
  run). A parallel export, or one from a checkpoint in a separate process, would save most of it.
- **The Cloud Quotas API on a real project**: `check`'s reading of the C4A quota is tested on
  Google's documented format only.

### The calibration launch (27 Nov 2026): no training, the setup failed

Kevin approved one launch capped at $3.50 (`BUDGET_USD=3.5`, within the $10 approval), run by
hand from his Mac. `check`, `local-test` and `launch --dry-run` passed.

- **Attempt 1** made nothing: Google refused the create (Hyperdisk Balanced given a throughput
  needs the IOPS too). Fixed in #44.
- **Attempt 2** made `ps-hu-blueprint-1` (c4a-highcpu-64, Spot, $1.4714/h, hard stop after
  2h22m43s; bundle a73c83ca13d54641, which included the Phase 7 groundwork pulled with #44). The
  startup script stopped at the build one second after it began: `cargo build --release --bin
  blueprint -p blueprint --locked` exited with 101. The machine then sat idle and billing: no
  checkpoint, no report, about $1.25 at 51 minutes (`watch` warned "no report from the machine
  for 51 min"), then Kevin was told to `stop` it.

**Cause, reproduced here.** `engine/Cargo.lock` was not in the repo, so the bundle carried the
one in Kevin's `engine/`, written by his builds before the pull. It had no entry for the new
`search` crate, and with `--locked` cargo refuses to add one: "cannot update the lock file ...
because --locked was passed", exit 101, before compiling anything. The same command on today's
`main` with an up-to-date lockfile builds the trainer (14 s on x86), and the workspace
type-checks for aarch64 Linux. The Phase 7 code was not at fault, only the lockfile.

**Why it billed.** The startup script's failure handler (upload the log, mark the run failed,
power off) is an ERR trap, and bash doesn't run one inside a function without `set -E`. The
build runs inside one, so the script just exited. Cargo's output went only to the machine's own
`/var/lib/pscloud/startup.log`, not to the serial console or the bucket. The supervisor never
started, so the tools' cost estimate counted nothing for the boot after the stop. Only Google's
`--max-run-duration` still capped the spending.

**Fixed (tools/cloud, with tests):** `engine/Cargo.lock` is committed, and CI builds with
`--locked` (it fails if the lockfile misses a crate); `check`, `launch` and the dry run check the
local lockfile before anything is created; the startup script runs with `set -E` and prints the
end of cargo's output on the serial console; `recover` stops a machine with no report
`SILENT_STOP_MINUTES` (30) after it started; a boot that never reported counts in the cost
estimate, and `stop`, `cleanup` and `recover` record it in the bucket's sessions so `launch` and
later supervisors count it too.

**Not done:** the trainer has still not been built or run on an Arm machine. The next launch is
Kevin's decision: the stopped machine must go first (`cleanup`; `launch` refuses while it
exists, and `resume` would boot it with the old bundle), and `BUDGET_USD` sets what the next
attempt may spend on top of what this one cost (the billing console has the real figure).

## Phase 6: the calibration run and the gate (27 Nov 2026)

The calibration run of the Phase 6 plan (`runs/phase6/README.md`, "The plan": "The calibration
run: about 2 hours, capped at $10"), on a second machine after the failed launch above, with the
fixes of #44 and #45. It trained the heads-up blueprint past the stop rule's first "stop" inside
the calibration's budget, so there is no full run, and **the Phase 6 gate passes**: the gate's
last file (512M iterations) beats the first (1M) head to head by +147.7 ± 3.9 bb/100 (z +38.0)
and beats B0 heads-up by +16.3 ± 4.1 (z +4.00). Run by hand from Kevin's Mac. The raw material,
gathered by the manager session from the calibration session's reports, is in
`runs/phase6/calibration/`: `notes.md` (the timeline, the cost, the evaluations, the incident),
`summary-1.02G.md` (the first evaluation's summary, verbatim) and `huge-pages.md`. Training was
on a rented machine and every match was against our own agents (rule 4).

In short:

- **The run**: c4a-highcpu-64 Spot in us-central1-a, about 2 hours 19 minutes from the launch
  to the budget stop, 1,330,975,013 iterations, no preemption, restart or crash. **$4.67 in
  all**, including the $1.29 the failed launch's idle boot cost.
- **The speed**: about 183,000 iterations a second at the end on 64 Arm threads, 1.85 times the
  Phase 5 projection's central speed and near its fast end (200,000). The 47,036 a second
  `watch` showed at 7 minutes was the stage pauses diluting the rate, not the training speed.
- **The stop rule** first said stop at the 512M stage (change 0.0745, LBR `b56_14` moved +10.9 ±
  12.2). By the pre-registration that file is the gate's last, the 1,024M file is reported
  only, and no full run is needed.
- **The gate passes**: head to head +147.68 ± 3.89 bb/100 (z +37.99); B0 +16.3 ± 4.1 over
  82,000 hands (z +4.00), in a match sized from the sizing match's sd (801 a deal), as
  registered.
- **LBR**, reported: `fcpa14` fell from +391 to +112 bb/100 by 8M and has been about flat since
  (+94 to +156); `b56_14` stayed near +480 at every stage. What LBR wins with 56 sizes comes
  from bets off the menu: Phase 7's problem.
- **An incident**: one false "no report from the machine" during the run, from a failed read of
  `status.json`. Fixed in #46, before it could stop a healthy machine.
- **Huge pages**, a side test: the trainer 1.145 times as fast. Not used for heads-up, kept for
  six-max (the manager session's decision).

### The run

`runs/phase6/trainer.json` and `cloud.env.example`, with `BUDGET_USD=5` (Kevin, inside his $10
calibration approval): c4a-highcpu-64 Spot in us-central1-a, an 80 GB Hyperdisk Balanced at
3,000 IOPS and 400 MiB/s, $1.4714 an hour (machine $1.4459, IP $0.0025, disk $0.0230). The cap
counted the failed launch's boot ($1.29, recorded in the bucket since #45), and Google's hard
stop on the machine was at 2h31m20s, about what the $3.71 left buys; the supervisor's budget
stop came first. Launched about 19:32 UTC. Times from `watch`, about ±2 minutes:

| After the launch | Iterations | `watch`'s speed, a second |
| --- | ---: | ---: |
| 7 minutes | 16M | 47,036 |
| about 21 minutes | 128M | 141,821 |
| about 34 minutes | 256M | 153,705 |
| about 1h47m | 1,024M | 176,662 |
| about 2h19m (21:51, the budget stop) | 1,330,975,013 | 183,096 (the trainer's own count: 182,020) |

- **The stop**: requested at 21:51 by the budget; the trainer saved on SIGTERM and exited 75
  (stopped). `recover`, running on Kevin's Mac, logged one "wait" line a minute and exited at
  21:52 with "finished: the run is budget".
- **The cost**: $4.67 (machine $4.56, IP $0.01, disk $0.10), the $1.29 boot included, so this
  machine cost about $3.38. The plan's central estimate for the whole run (the power law,
  stopping at the 1,024M stage) was $4.30.
- **Memory**: the trainer used 7.5 GB, at most 9.8 GB, of the machine's 134.8 GB: more than the
  rehearsal's peak (8.86 GB) and `TRAINER_MEMORY_GB=9`, which `check` tests, but harmless here.
- **Files**: 13 artifacts, 5.5 GB (11 strategy files of 503.4 MB, `stages.jsonl` and
  `log.jsonl`), and the last 3 checkpoints, 4.9 GB each. After `cleanup` only the bucket is
  left: 20.28 GB, about $0.41 a month.
- **On Kevin's Mac**: `abstraction-build check ~/abstraction/k200` passed its 19 checks with the
  runbook's checksums (flop 7e143f5b92504f9b, turn e8f2df9a3d04e8b8, river e7ff8e349b9587b6),
  and `blueprint` (`cargo --locked`) and `pokerscribe_engine` were rebuilt from main.

### The speed

`watch`'s rate is taken between the trainer's session lines, so it counts the stage pauses. The
five stages from 1M to 16M come in the first 7 minutes, and at each one training waits while one
thread exports the strategy file and measures it (about 1.5 minutes a stage in the rehearsal),
so the 47,036 at 16M counts those waits as time without iterations. Each doubling takes twice
as long as the one before, so the pauses weigh less and less, and the rate approaches the
training speed: 141,821 at 128M, 153,705 at 256M, 176,662 at 1,024M and 183,096 at the end.

The Phase 5 projection (57M, 112M and 227M states a second at 1,134 states an iteration) gave
50,300, 98,800 and 200,000 iterations a second. The run's final speed is 1.85 times the central
one and 0.92 times the fast one. Its states a second and states per iteration (`log.jsonl`)
aren't in the notes.

### The evaluations

1. **All 11 files** (`summary-1.02G.md`; its header has the command, with `--b0 none`). The change
   from each stage to the next rose to 0.2055 at 8M, inside the linear phase, then fell: 0.1883,
   0.1691, 0.1488, 0.1187, 0.0887 (256M), 0.0745 (512M) and 0.0655 (1,024M), by a factor of 0.82
   a doubling over the last four. **The stop rule** (a change of at most 0.08, and `b56_14` moved
   by less than 3% or 2 SE) first says stop at 512M: change 0.0745, `b56_14` +10.9 ± 12.2 (z
   +0.89). The run's own projection puts a change of 0.08 at about 4.4e8 iterations; the Phase
   5 projection's power law had put it at 7.4e8.
2. **Why the gate's last file is 512M, and why there is no full run** (the manager session's
   reading of the pre-registration). README, "The gate": the checkpoints are the stage files
   from 1M "up to the stage where the stop rule says stop", the last file is that stage's, and
   which files are first and last is "fixed once the run starts". The stop rule said stop at
   512M, so the 512M file is the gate's last. The run went on past it because the calibration
   was meant to run about 2 hours, and its budget ended it at 1,331M. The 1,024M file is reported,
   not judged. The full run was to train until the stop rule says stop (README, "From the
   calibration to the full run": `until` stays 8,192M and the stop rule ends the run), and the
   calibration already had, so there is none.
3. **eval512**: the files from 1M to 512M (`--out ~/phase6/eval512 --b0 last --b0-deals 4000
   --b0-seed 6201`). Every LBR figure (both settings, 10 files), every LBR difference and every
   head to head between consecutive files repeated `summary-1.02G.md` exactly; only the hands a
   second differ. New in it: 512M against 1M head to head, and LBR from the first file to the
   last. Its summary after the gate's match (`summary-512M.md`, as `summary-1.02G.md` calls it)
   is on Kevin's Mac; `notes.md` quotes its B0 and gate sections verbatim.
4. **B0, the sizing match** (not judged): 4,000 deals (8,000 hands), seeds 6201 on, the blueprint
   +12.9 ± 12.7 bb/100 (z +1.02), sd 801 a deal, 64.7 hands a second over all processes.
5. **B0, the gate's match**: N = (2.5 × 801 / 10)² = 40,100 deals, rounded up to 41,000 (82,000
   hands), seeds 7201 on: **the blueprint +16.3 ± 4.1 bb/100 (z +4.00)**, sd 825 a deal, at 67.3
   hands a second (about 20 minutes). At the match's own sd N would have been 43,000; N is set
   from the sizing match's sd, as registered, and the two matches are not pooled.

### The gate

| Condition (passes at z ≥ 2.5) | Result | |
| --- | ---: | --- |
| The 512M file against the 1M file head to head, 200,000 deals, seed 6101 | +147.68 ± 3.89 bb/100, z +37.99 | passes |
| The 512M file against B0 heads-up, 41,000 deals, seeds 7201 on | +16.3 ± 4.1 bb/100, z +4.00 | passes |

**The gate passes**, by the summary's own reading (`notes.md`). Head to head, every doubling
still gained, by less each time: from +117.7 (2M against 1M) to +6.9 ± 2.3 (256M against 128M),
+3.4 ± 2.2 (512M against 256M, z +1.5) and +2.3 ± 2.1 (1,024M against 512M, z +1.1). The
1,024M file beat the 1M file by +145.8 ± 3.9, about what the 512M file did. As the README says,
beating the nearly random 1M file shows that the training went somewhere, and little more.

### LBR (reported, not pass or fail)

| Setting | 1M | 8M | 32M | 512M | 1,024M | 512M minus 1M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `fcpa14` | +391.0 | +111.5 | +94.0 | +155.7 | +151.1 | -235.3 ± 39.6 (z -5.95) |
| `b56_14` | +436.1 | +481.5 | +480.2 | +490.3 | +481.8 | +54.2 ± 41.4 (z +1.31) |

- **`fcpa14`** (bets of the pot and all in only, the menu's own sizes): the fall was over by 8M.
  The only step of 2.5 SE from one file to the next was 1M to 2M (-156.8 ± 35.0). From 8M on it
  stayed between +94 and +156, with no step of 2 SE.
- **`b56_14`** (56 sizes): between +410 and +523 at every stage, about +480, with no trend. With
  56 sizes LBR makes bets the menu doesn't have, and at 512M the abstract game couldn't follow
  the hand in 8.5% of the blueprint's decisions, so the blueprint just checked or called ("Off
  the menu" in the summary; 0.7% under `fcpa14`). That is the weakness the Phase 5 gate found.
  More training doesn't touch it. Phase 7's search adds off-tree bets and re-solves; in the
  Phase 7 groundwork, at 20 big blinds, LBR `b56_14` won 35.8 ± 5.7 bb/100 less against search
  than against its blueprint.

### The incident: a false "no report"

During the run one `watch` printed no status lines and "WARNING no report from the machine for
78 min". A minute later `gcloud storage ls -l` showed `status.json` freshly written, and the
next `watch` was normal. The cause: `GcsStore.get_bytes` returned None when a read failed (a
failed `gcloud storage cat` that matched "not found", or JSON that didn't parse), and the tools
took a missing status for "never reported this boot". `recover`'s stop of a silent machine
(#45) read it the same way, so one bad read could have stopped a healthy machine; it didn't, in
about 140 polls. Fixed in #46: a failed read is "unknown", the silent-machine stop needs 3 looks
a poll apart that agree, `stop` waits for the save when the report is unknown, and `leftovers`
prices each disk's provisioned IOPS and throughput (it had shown the stopped disk at $6.40 a
month; Google bills $16.80 at 400 MiB/s).

### Side test: huge pages

`huge-pages.md` (the manager session): the Phase 6 game to 4M iterations on 4 threads in a
4-core x86 cloud container, plain against huge pages through glibc
(`GLIBC_TUNABLES=glibc.malloc.hugetlb=1`, about 3.75 of the 8 GB in huge pages), in the order
plain, huge, huge, plain. With huge pages it trained 1.145 times as fast (279 s against 319 s
on average). Huge pages won both pairs, by 1.09 and 1.19, and the container's runs vary by
about 14%. **Decision (the manager session): not used for heads-up**, where the blueprint is
done (it would have saved about $2 to $4 on a full run). **Kept for six-max** (Phase 8), where
the runs are longer, and where asking for huge pages on every big table in the trainer
(`madvise`) may give more than the glibc setting. Not measured on Arm.

### Not done

- **The run's own counters**: states a second, states per iteration, the regrets by street and
  what pruning skipped (`stages.jsonl` and `log.jsonl`, in the bucket and on Kevin's Mac) aren't
  in the notes, so they aren't reported here.
- **Whether `fcpa14`'s rise from +94 at 32M to +156 at 512M is real**: no step between files was
  2 SE, and at 20,000 hands each figure's SE is about 25 bb/100.
- **The Phase 7 gate** on this blueprint: beating it by 2.5 SE, a luck-adjusted Slumbot match and
  the GTO Wizard Benchmark.

## Phase 7 groundwork: depth-limited search (27 Nov 2026)

Phase 7 of the roadmap (`README.md`): "Depth-limited search on every postflop decision
(Modicum): opponent picks among blueprint and fold/call/raise-biased versions at the leaf;
ranges updated every action; off-tree bets added and re-solved". This builds the search
(`engine/crates/search`) and measures it on a 20 big blind Phase 5 blueprint on this machine (4
cores, Intel Xeon at 2.1 GHz). It is groundwork, not the Phase 7 gate: the gate is for the
Phase 6 blueprint at 200 big blinds. The plan was written and committed before the runs
(`runs/phase7_groundwork/README.md`, commit 2d9a22a); the results are in `results.md` there.
Everything was offline, against our own agents (rule 4).

In short:

- **The search works end to end**: every postflop decision of 6,000 hands against the blueprint,
  15,000 hands against LBR and 200 against B0 (from Python, `tools/b0_arena.py
  search:<file>`) was searched, with no illegal action.
- **Head-to-head it does not beat the blueprint**: -2.51 ± 4.56 bb/100 over 3,000 deals
  (z -0.55). An edge of more than about +6.6 bb/100 is unlikely. Against its own blueprint the
  search's ranges are exact and it never re-solves, so its only possible edge is exact hands over
  200 buckets; at 20bb that is likely small next to its own solving error.
- **LBR wins less against search than against the blueprint**: by 35.8 ± 5.7 bb/100 with 56 bet
  sizes (`b56_14`: +112.8 against the blueprint, +77.1 against search; z -6.3, pooled over two
  seeds, 7,500 hands each) and by 10.7 ± 5.3 with fold, call, pot and all in (`fcpa14`, z -2.0;
  LBR finds nothing against either). Both kept their sign on fresh seeds (`fcpa14` only at
  z -1.1). The `b56_14` gain most likely comes from the off-menu bets being added to the tree and
  re-solved (18% of the flop solves were re-solves): the weakness the Phase 5 gate found.
- **Decision time on 4 threads**: flop p50 0.48 s and p95 0.75 s, turn 2.2 s and 6.0 s, river
  39 ms and 158 ms. Estimated for the Phase 6 game (200bb) on 64 cores: about 0.3 to 0.6 s on the
  flop, 1.5 to 5 s on the turn, under 0.3 s on the river, plus 9.7 GB of leaf tables that take
  about 2 hours to build there.
- **Ranges**: in 300 hands against the blueprint both players' real hands were in the range and
  in the solve at every one of 415 decisions after the flop, and were typical members of it.

### What was built

- **Ranges.** Both players start with all 1,326 combos; each action multiplies the actor's
  weights by that combo's probability of it, and board cards remove combos. The opponent's
  probabilities are the blueprint's, of the real action or, for a size the blueprint doesn't
  have, of the menu action it reads it as (its own pseudo-harmonic mapping). The searcher's own
  are those it played with (its solved strategy after the flop), so its hand never drops out of
  its own range.
- **River and turn.** A subgame from the real state (pot, stacks, bets), the blueprint's menu at
  every decision plus the real off-menu actions, solved with the `subgame` crate: the river to
  0.5% of the pot, the turn to 2% with every river card and a smaller river menu (three quarters
  of the pot or all in, then all in).
- **Flop, depth-limited.** Discounted CFR over every combo to the end of the flop, to 1% of the
  pot. At a leaf the opponent picks, per hand, one of four continuation strategies (the
  blueprint, and the blueprint with the probability of folding, of checking or calling, or of
  betting or raising multiplied by 5 and renormalized, as in Pluribus; Modicum used 10); the searcher
  plays the blueprint. The leaf values are precomputed tables: for each abstract turn start and
  each of 7 strategy pairs, the big blind's expected share of the pot by the two hands' flop
  buckets, averaged over 16M random deals walked exactly through the blueprint's turn and river
  (22 minutes on 4 cores at 20bb, 149 MB). Card removal is exact at every leaf. Modicum valued
  its leaves by rollouts at run time; tables are faster per decision but grow with the game
  (below).
- **Re-solving.** A bet not in the street's tree is added and the street solved again from its
  start, with the searcher's earlier decisions on the street fixed to what it played. Unsafe, as
  Pluribus re-solves: the opponent's range at the street's start is taken as it is, with no
  gadget holding its values to the earlier solve's. A safe gadget needs those values for every
  hand, and at a flop cut off by estimated leaf values they are estimates too; LBR is the check
  on what unsafe costs.
- **Agents.** `search:<strategy file>` in the arena and from Python
  (`engine/crates/py/src/agents.rs`), and `lbr::Strategy` for LBR.
- **Small changes elsewhere**, each with a test: `subgame` builds a tree from its parts and can
  freeze a node's strategy (the solver and its best response follow it); `blueprint` gives the
  strategy at a node for one bucket and the probability of an off-menu action as it reads it.

### Results

All in `runs/phase7_groundwork/results.md`, with the raw outputs. At 20 big blinds, 2,000 chips,
blinds 50 and 100, the Phase 5 standard-k200 blueprint retrained with the gate's spec, its leaf
tables from 16M deals.

| Measure (LBR: what LBR wins; lower is better) | Blueprint | Search | Search minus blueprint |
| --- | ---: | ---: | ---: |
| Search's bb/100 against the blueprint, 3,000 deals (seed 7101) | | -2.51 ± 4.56 | |
| LBR `b56_14`, 1,500 hands (seed 7103) | +118.0 ± 14.0 | +75.5 ± 14.3 | -42.5 ± 12.2 |
| LBR `b56_14`, 6,000 hands (seed 7202) | +111.6 ± 7.5 | +77.4 ± 7.6 | -34.1 ± 6.4 |
| LBR `fcpa14`, 1,500 hands (seed 7102) | -25.1 ± 16.6 | -53.0 ± 16.2 | -27.9 ± 11.8 |
| LBR `fcpa14`, 6,000 hands (seed 7201) | +0.4 ± 7.9 | -6.0 ± 8.0 | -6.4 ± 6.0 |
| B0's bb/100 against it, 100 deals (seed 7107) | +11.78 ± 18.25 | -4.70 ± 22.08 | |

The fresh-seed LBR runs (7201, 7202) were added after the first results and written into the
plan before they ran. The LBR differences are paired deal by deal (`search compare`).

Decision time, 150 hands against the blueprint on 4 threads (seed 7104):

| Street | p50 | p95 | Max | Iterations (mean) | Exploitability (mean) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Flop | 480 ms | 752 ms | 1,044 ms | 46 | 0.88% of the pot |
| Turn | 2,228 ms | 6,021 ms | 6,677 ms | 55 | 1.76% |
| River | 39 ms | 158 ms | 206 ms | 71 | 0.45% |

On 1, 2 and 4 threads (6 flops, 6 turns): a turn solve 3.0 to 3.3 times faster on 4 (8% of it
serial), a flop solve 2.3 to 3.0 times (17% serial). For 200 big blinds on 64 cores the estimate
takes time as solver nodes times combos times iterations (constant on the turn here, 0.010
microseconds on one thread), Amdahl's law with those serial shares, and an Axion core as fast
as one here (not measured): the turn's subgame has 13,857 nodes at 200bb (8,980 here on
average). The Phase 6 game (`rich` menu) has 8,669 abstract turn starts against 133 here, so its
leaf tables would be 9.7 GB at 200 buckets and take about 134 core-hours at 16M deals.

Not judged here, since it is groundwork: the head-to-head would fail the Phase 7 gate's 2.5 SE
bar. On the Phase 6 blueprint the search's gain may be larger, since a 200bb game's
abstraction leaves more to fix; that is for the gate to show.

### Not done

- **The Phase 7 gate**: it needs the Phase 6 blueprint.
- **Ranges against opponents that are not the blueprint** (LBR, B0, people): a hand the
  blueprint would never play that way gets weight 0 and the search plays it as the blueprint.
  How often that happens wasn't measured.
- **A safe re-solving gadget** (Brown and Sandholm 2017), to compare with the unsafe form under
  LBR.
- **Leaf values by rollout at run time**, as Modicum did, which a 200bb game may need: its tables
  would be 9.7 GB at 200 buckets.
- **Parallelizing the flop's leaves**: 17% of a flop solve runs on one thread, so the flop gains
  little past 4 threads.

## Phase 7: the plan at 200 big blinds (28 Nov 2026)

Pre-registered: written and committed before any run on the Phase 6 blueprint (it512M,
`strategy-512000000.bps`). Revised the same day, still before any run, on the manager session's
instructions: Kevin's MacBook Air (M3, 8 GB) can't hold the leaf tables, so every run moves to
one rented machine as one `tools/cloud` job; and the gate agent lets both players choose at the
leaves (as Pluribus), with Modicum's choice by the opponent alone and the last iteration's play
reported beside it. Revised a second time the same day, still before any run, once AIVAT had
passed its pre-registered checks ("Phase 7: AIVAT in the arena", the next entry): **AIVAT is now
the gate's measure**, with the plain figure reported beside it, and LBR is set to 10,000 hands a
setting (about ±50 bb/100) while Kevin chooses among ±30, ±50 and ±110, before the launch. The
runbook is `runs/phase7/README.md`. `runs/phase7/phase7.json` is this
plan as the job reads it (`engine/crates/search/src/plan_job.rs`; a test checks its seeds and
caps against this entry), and `runs/phase7/gate.py` checks the job's arithmetic from the
downloaded results. The measurements in "What was measured here" were on another blueprint (2M
iterations of the same game), only to size the steps. Everything is offline and against our own
agents (rule 4).

The gate (Kevin, 27 Nov 2026): the search beats the blueprint head to head by 2.5 SE, a
luck-adjusted Slumbot match, and the GTO Wizard Benchmark. **This plan covers the head-to-head
condition only. Slumbot and the GTO Wizard Benchmark are left for later**, with their own
pre-registration, after this condition is read.

### What is compared

- **The gate agent**: `engine/crates/search` at this entry's commit, with `Settings::default()`'s
  caps (flop 1% of the pot or 400 iterations, turn 2% or 300, river 0.5% or 1,000; combos under
  0.1% of the largest weight left out), **both players choosing at the flop's leaves**
  (`leaf_choice: both`) and each solve's **average** strategy (`play: average`), on it512M, with
  leaf tables built from it512M: 16M deals, seed 7, 16 lanes, parts of 256 turn starts.
- **The opponent**: it512M itself, played as the blueprint.
- **Two variants, reported, not judged**: `modicum` (only the opponent chooses at the leaves, on
  the same tables, whose 16 lanes hold Modicum's 7 bit for bit) and `final` (the gate agent
  playing each solve's last iteration).
- 200 big blinds, heads-up, the Rust arena.

Nothing in the search is changed or tuned after the job starts. If the search crate has to
change (a bug), the plan is played again from the bench with the same seeds (the leaf tables
kept unless the bug is in their build), and both versions are logged here.

### The runs, in order (one job, one machine)

| Run | Size | Seeds | Use |
| --- | --- | --- | --- |
| Leaf tables | 16M deals, 16 lanes, 34 parts | 7 | the values at the flop's leaves |
| Decision time (the bench: against the blueprint, 4 threads, one decision at a time) | 200 hands | 7581 | per street p50, p95, slowest; the bound check |
| Pilot match | 2,000 deals | 7501 | the sd a deal for N; never pooled |
| **Gate match** | N deals, chunks of 2,000 | 7601, 7602, ... (chunk k: 7600 + k) | **the gate's head-to-head condition** |
| Variant `modicum` | 8,000 deals, 4 chunks | 7801 to 7804 | reported |
| Variant `final` | 8,000 deals, 4 chunks | 7901 to 7904 | reported |
| LBR `fcpa14`, against the gate agent and the blueprint | 10,000 hands each, 10 runs of 1,000 | 7301 to 7310 | reported |
| LBR `b56_14`, against the gate agent and the blueprint | 10,000 hands each, 10 runs of 1,000 | 7401 to 7410 | reported |
| Repeat on fresh seeds (only after a pass) | N deals, chunks of 2,000 | 7701, 7702, ... | for promotion |

- **Every match**: duplicate deals (each deal played twice with the seats swapped), scored two
  ways on the same hands, on the machine's 64 threads:
  - **AIVAT**, the measure: the arena's estimator at its defaults, the one shown unbiased in the
    next entry (check-down values, a bet still to be answered valued at the minimum defense
    frequency, an action valued one step further by the answers of the next player when it can
    give them). Every card and both agents' choices are corrected, as both report the chances
    they played with. The blueprint answers for situations the hand didn't reach; the search
    agent doesn't (each answer would be a search), as in that entry's run 4.
  - **The plain figure**, reported beside it: the all-in equity adjustment (a hand all in before
    the river is scored by its equity over the cards to come).

  Both are bb/100 with their SE over deals. Chunks are pooled with the mean weighted by deals
  and SE = sqrt(sum((n x se)^2)) / sum(n), each figure on its own, and AIVAT minus the plain
  figure is pooled the same way.
- **Why AIVAT decides**: the roadmap's decisions of 28 Nov 2026 (`README.md`, "Decisions") let
  gate SEs come from AIVAT once it is shown unbiased (mean about 0 on identical agents, and
  agreeing with the plain figure on a large run). It passed all six of its pre-registered
  checks (1a, 1b, 1c, 2a, 2b, 3 in the next entry). It needs 37% to 40% of the deals for the
  same SE on blueprint against blueprint at 20 big blinds (SE ratio 0.61 to 0.64), and 0.61 on
  the search groundwork's setup. At 200 big blinds it gained less here: 0.81 on the 2M blueprint
  ("What was measured here"), so it mostly sharpens the gate rather than shortening it. This is
  settled here, before any run on it512M, not after the gate match is seen.
- **When AIVAT can't be used**, settled now too: if a result has no AIVAT figure, or either
  agent has an unexplained decision in it (chances it reported that can't be the ones it played
  with, which would make AIVAT unsafe; the arena counts them), that result is read on the plain
  figure instead, with the same N and the same z >= 2.5. The job and `gate.py` apply this the
  same way, to the pilot (for N), the gate match and the repeat.
- **N** = (2.5 x sd / 10)^2 deals, sd the pilot's AIVAT sd a deal in bb/100 (its AIVAT SE times
  the square root of its deals): the deals that see an edge of 10 bb/100 at 2.5 SE. Rounded up
  to a multiple of 2,000 (the chunk), at least 4,000, at most 40,000. Above sd 780 the cap binds
  and the edge seen at 2.5 SE is 2.5 x sd / 200 bb/100. The job writes N, the seeds and the
  plain figure's sd and N beside them (`size.json`) before the gate match.
- **The pass rule**: the head-to-head condition passes when the pooled gate match has z =
  bb/100 / SE >= 2.5 on AIVAT, read on the gate match alone. Anything below does not pass: no
  extra deals, no other seeds, no pooling with the pilot, the variants or the repeat. The plain
  figure, its z and AIVAT minus the plain figure are reported beside it, not judged.
- **For promotion** (CLAUDE.md, ground rules, beyond the gate): the repeat on fresh seeds also
  at z >= 2.5, read the same way (AIVAT, the same fallback), and LBR winning less against the
  search than against the blueprint. The job plays the repeat only after the gate match passes.
  The repeat is read alone, not pooled with the gate match.
- **The variants**, reported, not judged: each against the blueprint, compared with the gate
  agent unpaired (SE = sqrt(se1^2 + se2^2)) on AIVAT (on the plain figure if either can't use
  it), the plain difference beside it. At an AIVAT sd of 800 (N 40,000) that is about ±10
  bb/100, so only a difference above about 25 bb/100 shows at 2.5 SE. A variant that looks
  better is not swapped in within this plan: it would be a new agent version with its own plan.
- **LBR**, reported, not judged: `fcpa14` (fold, call, pot, all in) and `b56_14` (56 sizes)
  against both agents, the same seeds for both, so each run is paired deal by deal; the
  difference is pooled over the runs with equal weights. 10,000 hands a setting against each
  agent: at Phase 6's spread (about 50 big blinds a hand; the paired difference no tighter) that
  is about ±50 bb/100 for each agent and ±58 for the difference, so a fall of more than about
  145 bb/100 would show at 2.5 SE. Kevin chooses the size before the launch; the other two are
  one change to `phase7.json`, `lbr.chunks`: 28 (28,000 hands, ±30 and ±35, seeds 7301 to 7328
  and 7401 to 7428) or 2 (2,000 hands, ±110 and ±130, seeds to 7302 and 7402). LBR has no AIVAT
  here; its SE is its own. LBR against the search is most of the run's cost: about 5.7 of its
  hours at 10,000 hands (15.7 at 28,000, 1.2 at 2,000).
- **Decision time**: the bench's p50, p95 and slowest decision per street on 4 threads, with the
  iterations, solver nodes and exploitability. **Bounded** means the slowest decision of each
  street is within flop 40 s, turn 65 s, river 2 s: twice the worst case at the iteration caps
  on this container's CPU, the flop's times 3.4 for both players choosing
  (`runs/phase7/README.md`, "Decision time"). If a street is over, the job ends after the bench
  and plays no match, and the cause is found before anything else is run. The match's and LBR's
  solve times are reported beside it, not checked (there the turn is solved on one thread with
  other deals in parallel).
- **Hardware**: one c4a-highcpu-64 (64 Arm Axion cores, 128 GB), Spot, through `tools/cloud`:
  the build, the bench (on a pool of 4 of its threads), the matches and LBR (on all 64). The Mac
  only downloads the results and runs `gate.py`.
- **The cost** (`runs/phase7/README.md`, "Sizes and costs"), with LBR at 10,000 hands: about
  $3.0 for the build (2.1 hours) and $10.6 to $14.2 for the matches and LBR (7.2 to 9.6 hours,
  LBR $8.4 of it), so $13.6 to $17.2 in all and $14.0 to $21.2 with the repeat (up to 14.4
  hours), **capped at $30**. With N from AIVAT, 38,000 or 40,000 deals is likely (an AIVAT
  sd of 764 or 1,113 at the SE ratio of 0.81 measured here at 200 big blinds): $20.8 or $21.2
  with the repeat, close to the cap's case, which AIVAT doesn't change. LBR at 28,000 hands:
  $35.6 to $36.0 with the repeat at those N, cap $50; at 2,000: $14.2 to $14.6, cap $20.
  With 7 lanes and Modicum's agent (LBR at 10,000) it would be $9.5 to $12.0 ($9.8 to $14.8
  with the repeat, cap $20). An Axion core is taken as 1.1 to 1.2 of this
  container's Xeon threads (1.15 in the figures), and the costs a deal are the 2M blueprint's,
  an upper bound. The cap stops the run without changing the plan: the results so far are kept
  and it goes on after a resume.

### A flag from the AIVAT checks (reported, not judged)

Run 4 of the AIVAT checks (the next entry) played the search agent against its blueprint at 20
big blinds, the groundwork's setup on a separate training of the same spec: search won +30.79 ±
11.13 bb/100 on the plain figure and +19.18 ± 6.79 on AIVAT, in 500 deals (seed 7521), where the
groundwork's 3,000 deals gave -2.51 ± 4.56. That run was sized for AIVAT's SE ratio, not for the
edge, so it is cited here as reported, not as a finding: it changes nothing in this plan, and the
gate is read only on this plan's runs at 200 big blinds.

### Options and later work (noted, not in this plan)

The roadmap's decisions of 28 Nov 2026 (`README.md`, "Decisions") put Pluribus's search fixes in
Phase 7. This plan has two of them (both players choosing at the leaves, and the last iteration
tried against the average); the third comes later:

- **f16 and mmap**: 16-bit leaf values (11.1 GB) would let a 64 GB machine hold the tables, and
  a mapped table file would let the system page them in as memory allows; not needed at 128 GB,
  and f16 would need its own check.
- **A table layout with a cell's 16 lanes side by side**, to cut the flop's 3.4 times with both
  choosing.
- **Preflop search of off-menu raises** (Phase 7, later): before the flop the agent plays the
  blueprint, which reads an off-menu raise as a menu size (the pseudo-harmonic mapping);
  Pluribus searched in the first round when a bet was far enough off its menu.
- **Answers from the search agent**: AIVAT would narrow further if the search agent said what
  it would play at situations the hand didn't reach, but each answer would be a search.
- **Slumbot and the GTO Wizard Benchmark**: the gate's other two conditions, with their own
  plan.

### What was built for it

- **The leaf build in parts** (`engine/crates/search`, `leaf.rs`, `leaf_job.rs`): a build in one
  piece at 200 big blinds would hold about 29 GB of sums (67 GB at 16 lanes); in parts of 256
  turn starts it peaks at 1.5 GB (2.65 GB at 16 lanes). Each part is written with a checksum and
  the table file put together from them. The deals within a block are sorted by cell and by
  their place in the stream, so the tables are the same bit for bit on any threads, block size
  or parts (tested against the old sequential build). It stops and goes on from the parts done;
  a checkpoint from another build is refused and a damaged or missing part is built again.
- **Both players choosing at the leaves** (`flop.rs`, `leaf.rs`, `solve.rs`): 16-lane tables
  (every pair of the four continuations), a flop solve with a pick for each player at each leaf
  that neither sees, `Settings::leaf_choice` (`opponent` or `both`), and the lanes checked when
  the agent loads its tables (`both` refuses 7-lane tables). The 16 lanes hold the 7 bit for bit.
- **The last iteration** (`subgame::Play`, `Settings::play`): a solve hands back its average
  strategy (the default) or its last iteration, its exploitability then measured for that
  strategy.
- **The plan as one cloud job** (`plan_job.rs`, `runs.rs`): `search --config phase7.json
  --checkpoint-dir D [--resume]` plays the steps above in order under the `tools/cloud` trainer
  contract: one checkpoint (`plan.ckpt`), the parts and the results as artifacts (the table file
  is put together again on a new machine), SIGTERM exits 75 within a second at any step, and a
  step skips the results already there. `tools/cloud` is unchanged;
  `runs/phase7/cloud.env.example` sets it up. The dress rehearsal
  (`runs/phase7/plan_rehearsal.py`) passed here under the real supervisor: SIGTERM during the
  gate match, the supervisor done 0.2 s after it; a new machine with an empty disk resumed from
  the bucket in 0.5 s, built no part, played nothing again, and the run ended "done" with every
  result in the bucket. It passed again after AIVAT was added (0.3 s and 0.5 s), AIVAT deciding
  the gate as registered with no unexplained decision, and `gate.py` agreed with the job.
- **`--tables DIR`** on every `search` command and `search:<file>?tables=<dir>` in
  `pokerscribe_engine`: it512M was trained in the cloud, so the folder it names isn't on the
  machine that plays it.
- **AIVAT in the job** (`plan_job.rs`, `runs.rs`, `play.rs`): every match is scored with the
  arena's AIVAT beside the plain figure, the blueprint seated so that it answers AIVAT's
  questions (`play::answering_strategy_agent`), the search agent not. Both figures are pooled
  over the chunks; `gate.measure` (`aivat` here) picks the one that sizes N and decides the
  gate and the repeat, with the fallback to the plain figure above; the variants are compared
  on it. `gate.py` does the same from the downloaded results.
- The match and LBR share one loaded blueprint between the two agents; LBR reports the search's
  solves per street.
- Tests: in `src/flop.rs` (either player or both picking; picks neither sees as a simultaneous
  game; the last iteration), `src/plan_job.rs` (the registered plan reads with this entry's
  seeds, caps and measure; the size rule; pooling, both figures; N from the pilot's AIVAT sd;
  the fallback to the plain figure; the variants on the measure; refusals; the bound check),
  `tests/agent.rs` (bit for bit in parts; the 16 lanes hold the 7; both players pick on 16-lane
  tables and 7-lane ones are refused; the plan job stops and goes on with nothing played twice,
  AIVAT corrects every decision of both agents with none unexplained and decides, and it plays
  no match over the bound), `../subgame/tests/closed_form.rs` (the last iteration), `tests/cloud_job.rs` (the
  binary's contract for the build and the plan, nightly), and one in
  `app/tests/test_engine_bindings.py`.

### What was measured here (sizing only)

On the 2M-iteration blueprint of the Phase 6 game (nearly random, so wide ranges and large
solves: costs here are an upper bound), 4 vCPU, Intel Xeon at 2.1 GHz:

- **The leaf build**: 1.60M walks (a turn start and a deal) a second on 4 threads at 7 lanes,
  peak 1.54 GB; at 16M deals about 96 thread-hours. 16 lanes take 1.35 times as long (1.29 to
  1.40 on the same four parts), peak 2.65 GB.
- **Decision time**, the bench at 7 lanes with the opponent choosing, 200 hands, seed 9501: flop
  p50 745 ms, p95 1,303, slowest 1,442; turn 4,956, 18,346 and 21,322 ms (13,051 solver nodes
  on average); river 107, 268 and 583 ms. All within the bound. The flop is about 18% of the
  solve time.
- **Both players choosing**, one flop spot at 400 iterations: 3,546 ms against 1,056 ms with
  the opponent choosing (3.36 times), so a deal about 1.42 times. The 22 GB tables don't fit in
  this container's 15 GB, so the both-choose agent isn't benched at this depth here.
- **A match**, 60 deals, seed 9502: 3.07 s a deal (12.3 thread-seconds, cores partly idle with
  2 blocks of 32 deals in play), no illegal action. 192 deals, seed 9504, 6 threads (6 blocks
  in play, every core busy): 1.93 s a deal (7.7 core-seconds), no illegal action. Their sd (946
  and 1,377 a deal) is not the it512M match's; the pilot measures that.
- **AIVAT at 200 big blinds**: the same 192 deals (seed 9504) replayed after #52, scored as in
  this plan (the blueprint answering, the search agent not): the plain figure the same as before,
  search +125.34 ± 99.36 bb/100; AIVAT +71.87 ± 80.30, an SE ratio of 0.808 (sd 1,113 a deal
  against 1,377); AIVAT minus the plain figure -53.47 ± 58.77 (z -0.91). Every decision was
  corrected (search 512, blueprint 492), none unknown or unexplained. 374 s against 372 s
  without AIVAT. 192 deals give only a rough ratio; it is lower than 20 big blinds' 0.61
  probably because the check-down value knows nothing of the betting still to come, which at 200
  big blinds is most of a pot. The ratio on it512M is the pilot's.
- **LBR `b56_14` against the search**, 40 hands, seed 9503: 752 s with LBR's preflop tables
  (about 13 s a hand, 52 thread-seconds); the search re-solved 157 of its 302 flop solves, 106
  of 205 on the turn and 58 of 60 on the river.
- **Memory**: the search agent with the 9.7 GB leaf tables peaks at 10.7 to 10.9 GB in the
  bench and LBR, and at 11.58 GB in the 192-deal match with 6 blocks in play: about 0.23 GB a
  block over the tables and the blueprint. On the rented machine (16-lane tables, 63 blocks in
  play, up to 0.1 GB more a block for the flop's leaf values with both choosing): about 45 GB.
- Projected on the rented machine (64 threads, an Axion core 1.15 threads here, 12.3
  core-seconds a deal so that a chunk's slowest block is allowed for): the build 1.76 hours, a
  chunk of 2,000 deals about 8 minutes (the gate match 0.27 hours at 4,000 deals to 2.7 at
  40,000), LBR about 15.7 hours (LBR's preflop table is built once for the whole job).

## Phase 7: AIVAT in the arena (28 Nov 2026)

AIVAT (Burch, Schmid, Moravcik, Morrill and Bowling, AAAI 2018) in the Rust arena
(`engine/crates/arena/src/aivat.rs`), so that head-to-head comparisons need fewer hands. It is
reported next to the main figure, not used to judge anything, until the checks below show it
unbiased. How it works and why it is unbiased by construction: `engine/crates/arena/README.md`,
"AIVAT". Everything here is offline, against our own agents (rule 4).

### Plan (written and committed before the runs)

**The estimator, frozen for these runs**: the arena's defaults as committed with this plan.
The value of a situation is its check-down value (each seat's share of the chips if nobody bet
again, averaged over every board still to come, exact after the flop, 2,000 random boards
before it); a bet still to be answered is called with the minimum defense frequency and folded
to otherwise; and an action is valued one step further, by the answers of the next player to
act, when that player can give them (blueprint agents can, the search agent and B0 can't). The
cards and the deal are corrected for every agent; the actions of an agent that reports the
chances it played with (blueprints, the search agent) are corrected too; those of agents that
don't (rule bots, B0) are not.

**Pilots, which chose those settings** (their seeds are not used below):

- Arena bots, seed 3, 100,000 deals at 100bb: the SE of AIVAT over the main figure's SE was
  0.766 for `mixed` against itself (a test bot with known chances), 0.890 for `tag` against
  `mixed-loose` and 0.886 for `tag-loose` against `tag` (cards only). Valuing every unanswered
  bet as called was clearly worse (1.395 on `tag` against `mixed-loose`, more SE than without
  AIVAT); the minimum defense frequency and taking the bet back did about as well as each other.
- Blueprints, seed 9001, 20,000 deals: the standard-k200 file at 16M iterations against the one
  at 4M (this training run, below). SE ratio 0.761 with the minimum defense frequency, 0.732
  with the bet taken back, 0.929 with it called. With the answers of the next player added: 0.635
  and 0.638. The paired difference AIVAT minus main was within 1.4 of its SE in every variant.
- On `mixed` against itself (seed 3) the answers took the ratio from 0.766 to 0.695.
- The tests in `engine/crates/arena/tests/aivat.rs` use their own seeds; they are tests, not
  runs.

**The agents.** The 20bb standard-k200 blueprint, retrained here with the Phase 5 gate's spec
as for the Phase 7 groundwork (standard menu, 200 buckets a street, 20 big blinds, training seed
1, 4 threads, linear weighting to 20M): the files at 4M, 16M and 64M iterations
(`/root/bp/standard-k200/strategy-<N>.bps`). The search agent: `search:<64M file>` with leaf
tables from `search leaf --deals 16000000 --seed 7` and `search::Settings::default()`, as in the
groundwork. The rule bot `tag`.

**The runs.** All through `pokerscribe_engine.run_match` at 2,000 chips, blinds 50 and 100,
heads-up, each deal twice with the seats swapped, the main figure with all-in equity (at most
10,000 boards), AIVAT at its defaults, 4 threads. Scripts and outputs go to
`docs/research/runs/phase7_aivat/`. No run is stopped early or extended on its result.

| # | Match | Deals | Seed | What it checks |
| --- | --- | ---: | ---: | --- |
| 1a | 64M against a second copy of itself | 1,000,000 | 7501 | Identical agents, every action corrected |
| 1b | The same | 1,000,000 | 7502 | The same on a fresh seed |
| 1c | `tag` against `tag` | 1,000,000 | 7503 | Identical agents, cards only |
| 2a | 16M against 64M | 1,000,000 | 7511 | Agreement on a large run, SE ratio |
| 2b | 4M against 64M | 1,000,000 | 7512 | The same with a larger gap |
| 3 | `tag` against 64M | 200,000 | 7531 | Agreement when one agent's chances are unknown |
| 4 | Search on 64M against 64M | 500 | 7521 | SE ratio on the search groundwork's setup |

**How each is read.**

- **Identical agents (1a to 1c)**: pass if AIVAT's bb/100 is within 3 SE of 0, and the paired
  difference AIVAT minus the main figure (per deal) within 3 of its SE.
- **Agreement (2a, 2b, 3)**: pass if AIVAT minus the main figure is within 2.5 of its paired SE.
  This is sharper than comparing the two intervals: the two figures come from the same hands,
  so most of their noise is shared. Both figures and their SEs are reported too.
- **SE ratio**: AIVAT's SE over the main figure's SE (duplicate play and all-in equity), and over
  `plain_se` (what plain play would give over the same hands: real chips, every hand on its
  own). Reported for 2a, 2b, 3 and 4. The pilots point to about 0.64 on blueprint against
  blueprint.
- **The search run (4)**: 500 deals give a rough SE ratio (it is estimated from the same deals
  for both figures, so it is far more precise than either SE). The agreement check is reported
  but, at this size, can only catch a large bias.
- **The verdict**: AIVAT counts as shown unbiased for this use if 1a, 1b, 1c, 2a, 2b and 3 all
  pass. If one fails, AIVAT stays reported only, the cause is looked for, and no setting is
  changed and run again on these seeds.

### Results (28 Nov 2026)

Every run as planned, on the plan's seeds, none stopped or extended. Raw reports in
`runs/phase7_aivat/<id>.json`, the summaries in `log.txt`, the table below in `results.md`
(from `summarize.py`). Heads-up at 20bb; "main" is the arena's figure with duplicate play and
all-in equity. "Over plain" is AIVAT's SE over `plain_se`, what plain play (real chips, every
hand on its own) gives over the same hands.

| # | Match (the first named wins) | Deals | Seed | Main bb/100 | AIVAT bb/100 | AIVAT z | AIVAT minus main | Its z | SE ratio, AIVAT over main | Over plain | Its decisions corrected | Hands/s | Read as planned |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1a | 64M against a copy of itself | 1,000,000 | 7501 | +0.06 ± 0.24 | +0.17 ± 0.15 | +1.15 | +0.11 ± 0.19 | +0.60 | 0.610 | 0.318 | 5,344,310 of 5,344,310 | 30,036 | pass |
| 1b | 64M against a copy of itself | 1,000,000 | 7502 | -0.29 ± 0.24 | -0.02 ± 0.15 | -0.14 | +0.27 ± 0.19 | +1.42 | 0.611 | 0.318 | 5,352,112 of 5,352,112 | 27,984 | pass |
| 1c | tag against tag | 1,000,000 | 7503 | +0.00 ± 0.02 | -0.01 ± 0.02 | -0.72 | -0.01 ± 0.01 | -1.35 | 0.807 | 0.142 | 0 of 1,404,722 | 81,303 | pass |
| 2a | 64M against 16M | 1,000,000 | 7511 | +2.22 ± 0.25 | +2.14 ± 0.16 | +13.72 | -0.08 ± 0.20 | -0.39 | 0.618 | 0.331 | 5,193,828 of 5,193,828 | 30,840 | pass |
| 2b | 64M against 4M | 1,000,000 | 7512 | +6.62 ± 0.27 | +6.69 ± 0.17 | +39.34 | +0.08 ± 0.20 | +0.37 | 0.635 | 0.349 | 4,919,319 of 4,919,319 | 25,804 | pass |
| 3 | 64M against tag | 200,000 | 7531 | +30.73 ± 0.42 | +31.00 ± 0.33 | +93.17 | +0.28 ± 0.19 | +1.42 | 0.790 | 0.641 | 536,409 of 536,409 | 42,272 | pass |
| 4 | Search on 64M against 64M | 500 | 7521 | +30.79 ± 11.13 | +19.18 ± 6.79 | +2.83 | -11.61 ± 9.27 | -1.25 | 0.610 | 0.295 | 2,558 of 2,558 | 0.70 | reported |

**The verdict: AIVAT is unbiased as far as these checks can show.** All six checks the verdict
rests on pass (1a, 1b, 1c, 2a, 2b, 3). Identical agents average 0 with AIVAT (largest |z| 1.15),
and on 1,000,000 deals AIVAT and the main figure agree deal by deal to within 0.28 bb/100, at most
1.42 of the paired SE, with and without an agent whose chances are unknown. For scale: a bias
of 0.6 bb/100 in 2a or 2b would have shown at 3 SE.

**What it gains.** On blueprint against blueprint the SE is 0.61 to 0.64 of the main figure's,
so the same SE takes 37% to 40% of the deals; against plain play it is 0.32 to 0.35, about a
tenth of the hands. With one agent whose chances are unknown (`tag`, whose choices can't be
corrected) 0.79, and with cards only 0.81. The gain is close to the pilots' (0.635 for 16M
against 4M).

**The search groundwork's setup (run 4).** The ratio is 0.610 there too: the search agent's
own choices are corrected (all 2,558 of its decisions), though it gives no answers, so the
blueprint's actions against it are valued by the minimum defense frequency. AIVAT minus the
main figure is -11.61 ± 9.27 (z -1.25), which at this size can only rule out a large bias.
The result itself is reported, not judged: search won by +30.79 ± 11.13 bb/100 (main) and
+19.18 ± 6.79 (AIVAT), 2.8 SE each, where the groundwork's 3,000 deals gave -2.51 ± 4.56. The
two used separate trainings of the same spec (the groundwork's file isn't kept here) and their
own leaf tables, and this run was sized for the SE ratio, not the edge. It is a flag for
Phase 7, not a finding.

**Speed.** Blueprint against blueprint ran at 26,000 to 31,000 hands a second on 4 threads with
AIVAT here, sharing the machine with a leaf-table build. Measured afterwards on the idle
machine: 58,000 with AIVAT against 245,000 without, about 50 microseconds a hand on one thread
(`engine/crates/arena/README.md`, "AIVAT", has the other costs). For the search agent, at 1.4
seconds a hand, the cost is lost in its own time.

**Changed after the plan was committed** (dc05265), none of it in what these runs use:

- The check-down of three or more players was made faster: each group of players' average
  share of a pot is worked out once per table, not board by board. The values are the same,
  summed in another order. Every run here is heads-up, which has its own code. The AIVAT
  tests went from about 3 minutes to 9 seconds with it, on the busy machine.
- The Python adapter for strategies answers for situations the hand didn't reach only when
  asked to: the blueprint and LBR's chumps are, the search agent isn't, as before.
- A Python test was adapted to the new report fields, and the docs were written.

**Seeds.** Pull request #51 (Phase 7 at 200 big blinds, open when these ran) also names seed
7501, for its pilot. The same seed deals the same cards, but the agents, the depth and the
question differ, and neither run chooses anything for the other, so neither is tuned on the
other's seed. The clash is noted so that no one reads the two as the same run.

### Not done

- **B0 with AIVAT**: B0's choices can't be corrected (its chances are unknown), so it would get
  what `tag` got in run 3. Not run here.
- **Six-max**: tested (`tests/aivat.rs`), not measured on blueprints.
- **A better value estimate**: the check-down value knows nothing of the betting still to
  come. The paper's large gains (DeepStack) came from a value estimate that does; the blueprint's
  own expected values, or the search's, would be the next step, and change nothing about the
  bias argument.
- **Answers from the search agent**: it reports the chances it played with, so its own choices
  are corrected, but it doesn't say what it would play at situations the hand didn't reach (a
  search each), so the blueprint's actions against it are valued by the minimum defense
  frequency.

## Phase 7: the gate run at 200 big blinds (28 to 29 Nov 2026)

One tools/cloud job on a c4a-highcpu-64 Spot machine, as planned in "Phase 7: the plan at 200
big blinds" (`runs/phase7/README.md`, `phase7.json`). It ran 17 h with no crash or restart and
cost $24.72 of the $30 cap (the plan estimated 14 h and $21: a gate chunk of 2,000 deals took
about 19 minutes, not 8). Raw results: `runs/phase7/results/` (the `.deals` files stay on
Kevin's Mac and in the bucket). `gate.py` on them: "gate": "passes", no differences from the
job's own reading, exit 0.

| Match | Deals | AIVAT bb/100 | z | Plain bb/100 | z |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gate, search against it512M (seeds 7601 on) | 30,000 | +20.88 ± 3.94 | +5.30 | +19.71 ± 5.72 | +3.44 |
| Repeat (seeds 7701 on) | 30,000 | +21.02 ± 4.14 | +5.07 | +20.37 ± 5.92 | +3.44 |
| Variant `modicum` (reported) | 8,000 | +9.26 ± 7.94 | +1.17 | +2.02 ± 11.42 | +0.18 |
| Variant `final` (reported) | 8,000 | +14.51 ± 7.71 | +1.88 | +23.96 ± 11.47 | +2.09 |

- **The head-to-head condition passes**, read on AIVAT as pre-registered: z +5.30. The plain
  figure passes too (z +3.44), and AIVAT minus plain is +1.17 ± 4.23, so the two agree. No
  unexplained decisions, no illegal actions; AIVAT's SE ratio was 0.689 (0.700 on the repeat).
- **The repeat on fresh seeds passes** (z +5.07), at nearly the same figure.
- **LBR wins less against search** (reported, not judged): `fcpa14` +141.6 ± 35.6 against the
  blueprint and -41.2 ± 33.9 against search (paired difference -182.9 ± 33.7, z -5.42);
  `b56_14` +423.4 ± 33.2 and +236.5 ± 30.4 (-187.0 ± 33.9, z -5.51). With off-menu bets LBR
  still wins a lot; before the flop the agent still maps off-menu raises to menu sizes, the
  first thing to look at.
- **The variants** were no better than the gate agent (`modicum` -11.63 ± 8.87, `final` -6.37
  ± 8.66 against it, not paired).
- **Decision time** on 4 threads (200 hands): p95 4.5 s on the flop, 13.5 s on the turn, 0.4 s
  on the river, all inside their bounds. The run peaked at 40.3 GB of memory, so search as built
  needs a large machine, not Kevin's 8 GB Mac.

So search passes the gate's first condition and the promotion checks against the blueprint. The
gate's other two conditions, a luck-adjusted Slumbot match and the GTO Wizard Benchmark, are
still to plan and run.

## Phase 7: preflop search of off-menu raises, pre-registered (29 Nov 2026)

The third of Pluribus's search fixes in the Phase 7 plan's "Options and later work": built in
`engine/crates/search` (design: the crate README, "Preflop search"), **off by default**, and the
checks Kevin decided on written down before any run. Nothing has been run on the cloud or on
it512M; there is no result. The checks and their costs are `runs/phase7_preflop/README.md`. Its
baseline B is the Phase 7 gate agent as run ("Phase 7: the gate run"), where LBR `b56_14` still
won +236.5 ± 30.4 bb/100 against search, and before the flop the agent maps off-menu raises to
menu sizes.

### What was built

- **When it searches**: at the agent's preflop decision after an opponent's raise more than 20%
  (relative, on the pot fraction) from every menu size. With the 200 big blind `rich` menu: opens
  from about 5.8 to 167 big blinds, 3-bets and 4-bets outside the menu's sizes, a min-3-bet.
- **The subgame**: the rest of the preflop from that raise, over the 169 starting hands (exact
  card removal between classes), the opponent's range at the raise as the blueprint reads it
  (averaged over the mapping's draw). Ends: folds exactly, all-in calls by the exact all-in
  equity (the table of `app/solver/data/preflop_equity.npz`), flop starts from preflop leaf
  tables (the turn leaf build with the flop starts as nodes, `search leaf --start flop`), where
  the opponent, or both players, pick one of four continuations. A real flop start is placed in
  the abstract game every way its line can be read (each off-menu raise as either menu size,
  with the mapping's probability). The flop's ranges after it are the root's times the last
  preflop solve's strategy; an off-tree re-raise is solved again with the agent's earlier
  decisions frozen. DCFR as on the flop, to 1% of the pot or 400 iterations.
- **Tests** (Rust, all passing): against `app/solver/pushfold.py` at 10 big blinds (the same
  value to 1e-4, jam and call shares to 0.2 points); the class tables against exact enumeration;
  exploitability to the target and the same answer on 1 and many threads; off by default the
  agent's decisions and ranges are unchanged, and on-menu raises change nothing; loaded with it
  on and no preflop tables, the agent is refused; the paired match is 0 on every deal against an opponent that raises on the menu. Off
  by default was also checked by hashing leaf tables, blueprint readings and 48 agent decisions
  on main and on this branch: the same.
- **Cost measured here** (4 threads, Xeon 2.1 GHz, 200 big blinds, stand-in tables): after an
  off-menu open, 0.36 s to 1% with the opponent choosing and 1.24 s with both; after a 3-bet
  0.05 to 0.11 s; at the cap after an open about 8 s with both (from the time an iteration).
  A preflop line is solved once and cached.

### The checks (Kevin's decision, pre-registered)

Kevin decided how it is judged (29 Nov 2026, from the Phase 7 - 8 session's proposal); the
Phase 7 - 8 session's `tools/cloud` job and checker run it. A is the Phase 7 gate agent with
`--preflop on` (and its preflop leaf tables: 16M deals, seed 7, 16 lanes); B is the gate agent
as run.

1. **No harm**: A against the blueprint reproduces the gate's chunk 1 (seed 7601, 2,000 deals,
   `runs/phase7/results/match-01.json`) bit for bit. The blueprint raises only on the menu
   before the flop, so A must play exactly as B did.
2. **LBR**: `b56_14` against A and against B on the same seeds, paired, 20,000 hands each
   (seeds 7401 to 7420): passes when LBR wins less against A at z <= -2.5.
3. **Fresh seeds**: the same on 20,000 more hands (seeds 7421 to 7440), read alone, z <= -2.5.

If all three pass, it is switched on for the Slumbot match; otherwise it stays off. The preflop
checks cost up to 7.8 hours (about $11.6) on the Phase 7 machine at its measured speeds, inside
the Phase 7 - 8 job. A paired match against the blueprint with 4 times larger preflop raises
(`search pair`) is kept as a noted option, not run and not costed. With `--preflop on` and no
preflop tables the agent refuses to load, so a run can't pass with the search silently off.

## Phase 7: the leaf tables' layout and f16 (29 Nov 2026)

The two leaf-table ideas from "Options and later work" (in "Phase 7: the plan at 200 big
blinds"), built in `engine/crates/search` (`leaf.rs`, `flop.rs`, `solve.rs`) and measured here
(this container: 4 vCPU, Intel Xeon at 2.1 GHz) on small and synthetic cases. The cloud check is
pre-registered below and not run. Nothing here changes B0, a gate or rule 4.

### What was built

- **A cell's lanes side by side.** In memory the tables are now `[node][bb bucket][sb
  bucket][lane]` (they were `[node][lane][bb][sb]`). A flop solve's table at a leaf is now
  `[oop bucket][ip bucket][pair]`: one f32 table for all the pairs of choices, where before
  there was one f64 table for each pair. A leaf's values for all 16 pairs (or 4, or 1) then
  come from one pass over the opponent's buckets, with the pairs side by side in the inner loop
  (`flop.rs`, `table_leaf_with`). The file format (PSLEAF1, lane by lane) and the parts
  (`part-NNNNN.leafpart`) are unchanged: loading puts the lanes side by side node by node. So
  **the 34 parts in the bucket (22.2 GB) serve as they are**, with no converter and no rebuild.
- **f16 leaf values**, behind an option: `leaf_values` in `Settings` (`--leaf-values f16` on
  the `search` program), **off by default (f32)** until judged. The file stays f32. Loading
  rounds each value to the nearest half-precision float (ties to even; our own conversion,
  tested on all 65,536 halves), and tables held in f16 can't be saved, because the file holds
  f32. The agent checks that its tables are held the way its settings say.
- **The preflop leaf tables too** (`.pfleaf`, from "Phase 7: preflop search of off-menu
  raises", merged from main the same day): they load the same way, side by side and in f32 or
  f16 as `leaf_values` says. The preflop solver reads them a lane at a time (`leaf::Lane`), so
  its values are the same bit for bit (the preflop tests pass; only their reads of the
  tables changed, to the new accessors). f16 on them is part of
  the same option and the same check; nothing about it is measured here.
- **For the checks**: `search match --shared-randomness 1` gives both seats one stream of
  random numbers, so two close versions of an agent play alike wherever they agree
  (`runs::head_to_head_with`; tested: two copies of the agent come out at zero deal by deal,
  and apart without it). The bench report gives `leaf_values`,
  `leaf_value_bytes` and `peak_resident_bytes`. Two examples: `leaf_layout` (the flop solve's
  speed in the old and new layouts, and the memory a load takes) and `leaf_f16` (f16's error and
  what it changes, below). `runs/phase7/layout_check.json` and `layout_check.py` are for the
  cloud check.

### Bit for bit

The new layout gives the same results to the last bit. This is tested, not just bounded:

- **Why it holds.** For each pair, every product is the old one (the f32 value widened to f64
  exactly, times the same reach) and they are added in the same order: opponent buckets
  ascending, then the card-removal terms ascending, then the opponent's picks, from +0.0. The old
  code skipped zero reaches where the new code adds a zero product. That can only change the
  sign of a zero, and the sum over picks, which starts at +0.0, erases it. Rust never contracts
  to fused multiply-adds.
- **Tests.** Two flop tests solve with the new code and with the old one (kept under
  `#[cfg(test)]`) and compare the bits of every strategy and value. The first uses a wide
  synthetic flop (240 combos a side, 37 buckets) with choices 4x1, 1x4, 4x4 and 1x1, average
  and final play, on one thread and on several, for 40 iterations and to a target. The second
  uses the small flops with a frozen node. Reversing the order of one sum makes both tests fail
  (checked once, then put back). `a_flop_leaf_reads_its_cells_as_the_lanes_did` checks that a
  leaf reads the same cells the lanes did, at 7 and at 16 lanes. The tests that already pinned
  the agent's play (`sixteen_lanes_hold_the_seven_bit_for_bit`, the leaf job's and the plan
  job's) pass unchanged.
- **Across versions.** `leaf_layout` prints the same fingerprint of every strategy and value on
  main (4671888) and on this branch. The case: a 200bb-size limped flop (81 nodes, 13 table
  leaves, 900 combos, 170 buckets), at 100 and 400 iterations, with the opponent choosing and
  with both choosing.

### Speed (measured here)

`leaf_layout` on the 200bb-size flop above, 400 iterations, in milliseconds:

| | Old layout | New layout | Times faster |
| --- | ---: | ---: | ---: |
| Opponent chooses (Modicum), 4 threads | 5,676 | 3,292 | 1.72 |
| Both choose, 4 threads | 20,538 | 4,780 | 4.30 |
| Opponent chooses, 1 thread | 17,105 | 8,914 | 1.92 |
| Both choose, 1 thread | 63,021 | 13,207 | 4.77 |

With both choosing, the flop cost 3.62 times Modicum's; now it costs 1.45 times. Reading a
flop's tables out of the full ones (13 leaves, 170 buckets, 16 pairs) takes 6.7 ms in f32 and
8.6 ms in f16, against 8.0 ms before, which is nothing next to the solve.

**The turn doesn't change.** The turn solve goes to the end of the game and reads no leaf
tables, so the layout helps the flop only. The gate's turn p95 of 13.5 s stays.

### Memory (measured here)

- **The tables**: 22,192,640,000 bytes in f32 (as before) and 11,096,320,000 in f16 at 200bb
  (8,669 turn starts x 16 lanes x 200 x 200 buckets).
- **Loading**, measured on a 1,000-node, 16-lane file (2.56 GB of values), each load in its
  own process: the peak was 2.568 GB in f32 and 1.288 GB in f16, which is the values plus one
  node's buffer. The loads took 3.3 s and 9.0 s here (the f16 rounding is the difference), so
  about 29 s and 78 s at 200bb.
- **A flop solve's own tables** are now f32, half the size of the old f64 ones (13 leaves at
  170 buckets: 24 MB, where they were 48 MB).

### What f16 changes (measured here)

f16 keeps 11 significant bits, so a value in [1, 2) is off by at most 4.9e-4.

- **One flop solve** (`leaf_f16`: the 200bb-size flop, both choosing, 400 iterations). The
  table compares the solve on f16 values with the solve on f32 values. Exploitability is
  measured in the f32 game:

| Leaf values | Error in the values, max / mean | Strategy change, mean / max | Exploitability, this solve (the f32 solve) |
| --- | --- | --- | --- |
| Random, in f16 | 4.9e-4 / 1.0e-4 | 0.0082 / 0.98 | 0.004380 (0.004428) |
| Like equities, in f16 | 4.9e-4 / 0.9e-4 | 0.000036 / 0.39 | 0.003729005 (0.003729072) |
| Random, Gaussian noise of sd 0.02 instead (for scale) | 0.08 / 0.016 | 0.026 / 1.0 | 0.005500 (0.004428) |
| Like equities, the same noise | 0.08 / 0.016 | 0.0076 / 1.0 | 0.004011 (0.003729) |

  The large maximum changes happen at picks that are close to indifferent (where any mix is
  about as good). Exploitability counts what a change costs, and with f16 it is no worse (within
  the solve's own convergence). Noise at about 160 times f16's error costs 8% to 24%.
- **Blueprint tables** (a small 20bb blueprint, 9 buckets, 16 lanes, 200,000 deals; 172,368
  values from -6.4 to 8.7): f16's error is at most 3.3e-3, with a mean of 1.2e-4. The same build
  on another seed differs by a mean of 0.12 (max 6.2), about 1,000 times f16's error.
- **The agent** (that blueprint, both choosing, 300 hands): over 127 postflop decisions (86 of
  them on the flop), the total variation between the f16 and f32 agents' strategies has a mean
  of 0.004 (max 0.087). The most likely action differs at 1 decision of 127.
- **A match**, f16 against f32 (that agent pair, 2,000 deals on seed 9201, duplicate, shared
  randomness, 36 minutes on 4 threads): f16 +0.35 ± 0.77 bb/100 on all-in equity and -0.12 ±
  0.47 on AIVAT (both agents' 6,293 and 6,292 decisions corrected), no illegal actions. That is
  an sd a deal of 34 on all-in equity and 21 on AIVAT.

So f16 looks harmless here. At 200bb it would take the run's peak of 40.3 GB down to about
29 GB, which fits a 64 GB c4a-highcpu-32. It is not judged: small cases at 20bb are not the
200bb agent, so it stays off until the check below.

### At 200bb (estimates, not measured)

From the gate run's bench (`runs/phase7/results/bench.json`, 4 threads): the flop's decisions
had p50 1.58 s, p95 4.49 s and max 5.93 s, about 30% of the bench's 778 s (115 flop solves at
about 2 s each). Taking 4.3 times on the solve, less a part that doesn't speed up (the equity
table, about 0.15 to 0.2 s), the flop's p50 would be about 0.5 s, its p95 about 1.2 s and its
max about 1.5 s. The bench would take about 600 s, and a deal of a match about 20% less time (a
gate chunk would take about 15 to 16 minutes, not 18 to 21). The turn (p95 13.5 s) and the
river don't change. Memory stays as it was in f32 (40.3 GB at the peak) and drops to about
29 GB with f16.

### Pre-registered: the cloud check (written 29 Nov 2026, not run)

The check has two parts, judged separately. Neither is launched without Kevin's go-ahead and
cap.

**Part A, the layout.** The new layout plays the same game bit for bit, so a match against the
gate agent would come out exactly zero (with shared randomness) and would test nothing. Instead,
the check plays the gate run's first steps again at 200bb and must get the same figures (what
"the same" means is under "The reading").

- **The plan**: `runs/phase7/layout_check.json`. It takes `phase7.json`'s strategy, leaf
  tables, agent, bench (seed 7581), pilot (seed 7501) and gate (chunk 1 on seed 7601), with N
  fixed at one chunk, no variants and no LBR. A test checks it against `phase7.json`. Its gate
  reading on 2,000 deals will fail (the gate run's first chunk was z +1.17), so no repeat runs.
  That is expected and is not a result.
- **The machine**: c4a-highcpu-64 Spot, as for the gate run. It is a new run,
  `hu-phase7-layout`, with the gate run's settings file except for
  `RUN_NAME=hu-phase7-layout`,
  `TRAINER_CONFIG=docs/research/runs/phase7/layout_check.json` and `BUDGET_USD=5`. Before the
  launch, copy only the 34 parts (`part-*.leafpart`, not the results or the checkpoint) from
  `runs/hu-phase7-512m/artifacts/` to `runs/hu-phase7-layout/artifacts/` inside the bucket. The
  supervisor puts them on the machine, the leaf job finds them good, and nothing is rebuilt.
- **The reading**: `python3 docs/research/runs/phase7/layout_check.py NEW` compares
  `bench.json` (all but its times), `pilot.json` and `match-01.json` (all but `timing`) with the
  gate run's files. It has three outcomes, by the Phase 7 - 8 checks job's rule ("the same
  play", which Fred confirmed for #61):
  - **Exit 0, bit-identical**: every figure the same to the last digit. The layout is the gate
    agent as it was, only faster, and "bit for bit" holds at 200bb.
  - **Exit 3, the same play**: every count, string and flag the same, every other number
    within 1e-9 of its size, and AIVAT's figures within 1e-6 bb/100, but some last digits
    changed. The layout passes (it plays as the gate agent did) but "bit for bit" is not
    confirmed at 200bb: the report lists the figures, and the cause is looked for before the
    write-up says more than "the same play".
  - **Exit 1, differs**: anything else. The layout is not adopted until the cause is found.

  Amended on 29 Nov 2026, before any run: the first version had only exit 0 and 1. Phase 7 - 8
  saw a flop re-solve in one test process come out 2 units in the last place away from the
  first solve with `flop_parallel` on (`the_server_answers_as_the_agent_plays`, on #61), which
  would have failed Part A for a reason that isn't the layout. It could not be reproduced here:
  the same test, and 12 re-solves after `clear()` with `flop_parallel` on and off, were bit for
  bit on main's code and on this branch, and the flop solver's parallel parts only map and
  collect in order (the flop equity's sum is in integers). So the cause is not known.
- **Reported, not judged**: the bench's decision times per street next to the gate run's
  (expected: a flop p95 of about 1.2 s, the turn unchanged), its peak memory, the matches' hands
  per second, and the job's peak memory from the chunk's progress line.
- **Cost**: start and build 0.25 h, the table file and load 0.1 h, the bench 0.17 h, the
  pilot 0.27 h, the chunk 0.3 h and the upload 0.05 h, about 1.15 h in all, or $1.7 at $1.476 an
  hour. Cap: $5. The copied parts cost about $0.44 a month in the bucket until the copy is
  deleted after the check.
- **Where it runs**: `layout_check.json` runs Part A alone on the plan job. Phase 7 - 8 is
  wiring the same comparison into its checks job (its `reproduce` step plays the gate run's
  first chunk again; built from main with this layout, that is Part A's chunk), with the bench
  added. Its rule and this one are the same, and both record whether the result was
  bit-identical.

**Part B, f16.** This is a different agent (its leaf values are rounded), so it needs a match
and a no-worse bar:

- **The agents**: H is the gate agent with `leaf_values` f16, and L is the same agent in f32
  (the gate agent, by Part A). H plays L heads-up on duplicate deals with shared randomness,
  scored on all-in equity and read on AIVAT as the gate was (the plain figure when AIVAT is
  missing or a decision is unexplained; both reported). AIVAT corrects the search agents'
  decisions too (above, at 20bb, its SE was 0.61 of the plain figure's).
- **The size**: a pilot of 2,000 deals on seed 8001 gives the sd a deal. N = (3.34 x sd /
  2.0)^2 deals, rounded up to a multiple of 2,000, from 4,000 to 30,000 (3.34 = 2.5 + 0.84,
  which gives an 80% chance to pass if f16 changes nothing). Chunks of 2,000, with chunk k on
  seed 8010 + k.
- **It passes if x - 2.5 SE > -2.0 bb/100**, that is, if H loses at most 2.0 bb/100 to L at
  2.5 SE. 2.0 is about half the gate's SE and a tenth of search's edge over the blueprint. A
  pass must then repeat on fresh seeds (chunk k on 8100 + k).
- **LBR**, read the same way: `fcpa14` and `b56_14` against H, 10 x 1,000 hands each on the
  gate run's LBR seeds (7301 to 7310 and 7401 to 7410), paired with the gate run's LBR against
  search. H fails if LBR wins more against it than against the gate agent at z +2.5 or more on
  either setting. The gate run's files serve because Part B runs only once Part A has passed:
  L then plays as the gate agent did, so LBR against L on those seeds would play the gate run's
  hands again. If the gate run's LBR files are missing from the bucket, or their deals don't
  match H's (the same seeds and boards), LBR against L is played fresh on the same seeds in
  the same run (about 1.3 h more, $1.9; the gate run's LBR against search took 1.31 h), and the
  report says so.
- **Timing and memory**: H's bench on seed 7581, next to the gate run's, plus one chunk of H
  against the blueprint (seed 8201) for the memory of a match with H alone. With H and L both
  loaded, the job holds 33.3 GB of tables, which says nothing about H alone.
- **The bar** is Kevin's no-worse bar of 29 Nov 2026, for changes that only save memory or time
  and never for a claim of strength (CLAUDE.md, "Ground rules"; `README.md`, rule 1). The pass
  rule, the LBR reading and the repeat above are that bar. f16 can't be expected to beat f32;
  what it gives is memory.
- **Where it runs**: the plan job plays search against the blueprint only, so Phase 7 - 8 is
  wiring Part B into its checks job (`tools/slumbot/job.py`, its `f16` step; not merged yet).
  The engine side is in place: side B with f16 tables (`--leaf-values f16` as a setting, given
  to side B by that job's `--b-NAME` options), `search match --shared-randomness 1`, and
  `search lbr --leaf-values f16` with `search compare` for the paired LBR.
- **Cost**, at the gate run's speeds. A deal with two searchers should take about 0.95 s on 64
  threads: twice the gate's 0.58 s with one searcher, less the flop's saving. Fixed parts: start
  0.25 h, tables 0.15 h, H's bench 0.17 h, the pilot 0.53 h, LBR against H 1.3 h (the gate run's
  LBR against search took 1.31 h), the chunk against the blueprint 0.3 h and the upload 0.08 h,
  about 2.8 h in all. Then 0.53 h for each 2,000 deals:

| N | Without the repeat | With the repeat |
| ---: | --- | --- |
| 4,000 | 3.8 h, $5.7 | 4.9 h, $7.2 |
| 8,000 | 4.9 h, $7.2 | 7.0 h, $10.4 |
| 30,000 | 10.7 h, $15.8 | 18.7 h, $27.6 |

  Cap: $35 (23.5 hours after the 15-minute margin). N depends on the pilot's sd at 200bb. At
  20bb (above) it was 21 a deal on AIVAT, which would give the floor of 4,000. N reaches the
  cap of 30,000 from an sd of 104, and above that the check has less than an 80% chance to pass
  even if f16 changes nothing. Seeds 8001 to 8130 and 8201 have not been used before.
- **Amended before any run (29 Nov 2026, the manager session, in PR #61): Part B's seeds.** Phase 8's plan (#59), pre-registered
  the same day, claims seeds 8001 on, 8101 on and 8201 on. So Part B's own seeds move to a
  block that no plan, config or code in the repo uses: the pilot 8001 to 6801, chunk k of the
  match 8010 + k to 6810 + k (6811 to 6825), chunk k of the repeat 8100 + k to 6850 + k (6851
  to 6865), and the chunk against the blueprint 8201 to 6891. H's bench (7581) and the LBR
  seeds (7301 to 7310, 7401 to 7410) stay: they are the gate run's on purpose. Nothing else
  changes. Part B runs last in Phase 7 - 8's checks job, under that run's cap of $26 (Kevin,
  29 Nov 2026), so it may not finish; its $35 above was for a run of its own. The values the
  job plays are in `runs/phase7_slumbot/pr60_slots.json` and `checks.json`.

### Not done

- **The turn**, now the slowest street (p95 13.5 s), doesn't touch the leaf tables. Speeding it
  up is separate work.
- **Mapping the table file** instead of reading it (the other half of "f16 and mmap").
- **f16 at 200bb**, and Modicum's 7 lanes in f16 (4.85 GB of tables at 200bb), which might fit
  a single agent on Kevin's 8 GB Mac. Not checked.

## Phase 7: the Slumbot match and the bundled checks, the plan (29 Nov 2026)

Pre-registered: written and committed before any run, any Slumbot request or any launch. The
runbook is `runs/phase7_slumbot/README.md`; `runs/phase7_slumbot/checks.json` and
`slumbot.json` are this plan as the job reads it (`tools/slumbot/job.py`), and
`runs/phase7_slumbot/slumbot_gate.py` works the job's decisions out again from the downloaded
results. Kevin's decisions of 29 Nov 2026 are in "Decided", below, and in the files. Rule 4: Slumbot's API is offered for testing
bots (`tools/slumbot/README.md`); everything else is against our own agents.

The gate's second condition is "a luck-adjusted Slumbot match" (the roadmap, Phase 7). The same
setup also judges two pieces of new code, so the leaf tables are put together and the machine
paid for once: preflop search of off-menu raises (Phase 7 - 6) and a faster leaf table layout
with f16 leaf values (Phase 7 - 7). Each has a slot in `checks.json`, left empty until its PR
merges; its values are then written in, before the launch, and nothing else changes. An empty
slot is skipped. Phase 7 - 6 (#58) merged while this was written, so its slot is filled:
`--preflop on`, and the preflop leaf tables its agent needs, built in the checks run. Its checks
are the ones Kevin approved there ("Phase 7: preflop search of off-menu raises, pre-registered",
above, and `runs/phase7_preflop/README.md`). Phase 7 - 7 is PR #60 (merged 29 Nov 2026), whose
entry ("Phase 7: the leaf tables' layout and f16") pre-registers its cloud check in two parts:
Part A replays the gate run's bench, pilot and first chunk on the new layout, and Part B judges
f16 against f32 on Kevin's no-worse bar. Both are wired in here by its rules, as the `layout`
and `f16` slots, with their values in `runs/phase7_slumbot/pr60_slots.json`, copied into
`checks.json` when #60 merged. Part B's own seeds were moved out of Phase 8's ranges before any
run (#60's entry, the amendment under Part B).

### What is played

- **The gate agent**, as in "Phase 7: the plan at 200 big blinds": it512M, `Settings::default()`
  caps, both players choosing at the leaves, each solve's average, on the 16-lane leaf tables.
  The tables are put together from the 34 parts Phase 7 left in the bucket; no part is built.
  The only table built is the preflop search's (1.9 GB), for its slot.
- Two runs on `tools/cloud` from this one plan: **the checks** on c4a-highcpu-64, then **the
  Slumbot match** on c4a-highmem-8 (the API allows a request a second, so cores would wait).

### The checks, in order

| # | Check | Size | Seeds | Passes when |
| --- | --- | --- | --- | --- |
| 0 | Inputs: Phase 7's files the checks read (`TRAINER_FILES`); its LBR deals (`REUSE_ARTIFACTS`) are looked for, and 4l falls back without them | | | all there, before anything is played |
| 1 | Reproduce: the gate agent against the blueprint | 2,000 deals | 7601 | the same play as Phase 7's `match-01.json` |
| 2 | Layout, PR #60's Part A (slot): the gate agent's bench and Phase 7's pilot played again; with check 1, Part A's three steps | 200 hands on 4 threads; 2,000 deals | 7581; 7501 | each the same play as Phase 7's `bench.json` and `pilot.json` |
| 3 | Preflop tables (slot): built from it512M, flop starts, as #58 sets them | 16M deals | 7 | built |
| 3a | Preflop search (slot), no harm: the same chunk with it on | 2,000 deals | 7601 | the same play as check 1 |
| 3b | Preflop search, LBR `b56_14` against the gate agent with and without it, paired, pooled with equal weights | 20 runs of 1,000 hands | 7401 to 7420 | z of (with minus without) at most -2.5 |
| 3c | The same on fresh seeds | 20 runs of 1,000 hands | 7421 to 7440 | z at most -2.5 |
| 4 | f16, PR #60's Part B (slot): H (the gate agent with f16 values, side B) against L (the gate agent, f32), duplicate deals, shared randomness, AIVAT unless a decision is unexplained. A pilot sizes it: N = (3.34 x sd / 2.0)^2, rounded up to 2,000s, from 4,000 to 30,000 | pilot 2,000 deals; N in chunks of 2,000 | 6801; 6810 + k (amended from 8001; 8010 + k) | H's bb/100 minus 2.5 SE above -2.0 (Kevin's no-worse bar) |
| 4r | The same on fresh seeds, after a pass | N | 6850 + k (amended from 8100 + k) | the same |
| 4l | LBR `fcpa14` and `b56_14` against H, paired with Phase 7's LBR against the gate agent; a run whose Phase 7 file is missing or not on the same deals is paired with LBR against L played here on the same seed (PR #60's fallback, said in the report) | 10 runs of 1,000 hands each | 7301 to 7310, 7401 to 7410 | LBR wins more against H at z +2.5 or more on neither setting |

- **The same-play rule** (1, 2, 3a): every field of the report but the times equal, figures to
  1e-9 for rounding; the figures that sum the agents' chances within their last bits (AIVAT's
  within 1e-6 bb/100, a solve's mean exploitability in a bench within 1e-6 of itself). A
  bench's three new fields from PR #60 are left out when Phase 7's file lacks them. A re-solve
  after a cache is cleared may differ in the last bits (1e-16 in a chance, seen once while
  building `search serve`; PR #60's session could not make it happen again, so the cause is
  not known); the actions don't. This departs
  from the "bit for bit" of the preflop check as approved (point 4 below); every result also
  records whether it was bit for bit the same.
- **Part A by the same play (settled).** PR #60 first pre-registered Part A as every figure
  but the times the same to the last digit, then amended it before any run (commit 328cebd on
  its branch) to this rule: its `layout_check.py` exits 0 when bit-identical, 3 for the same
  play, 1 when it differs. The job and that check give the same verdict, and the job records
  the last-digit reading beside it (`bit_identical`). Last digits that move are a finding to
  report, not a failure.
- A failed reproduction or layout check ends the run: nothing else is judged and **no Slumbot
  match is played** until the cause is found (a build with PR #60 always has the layout). A
  failed preflop check keeps the option out of the Slumbot match; 3b fails, 3c isn't played.
  f16 decides nothing for the match (it stays on f32) and is played last, after
  `decision.json`, so the cap cuts it first. A build without PR #60 can't pass its slots: the
  layout check refuses a bench that doesn't say `leaf_values` `f32`, and the f16 check one
  that doesn't say `f16` or a pilot without shared randomness.
- Why LBR and not a head-to-head match for preflop search: neither the gate agent nor the
  blueprint raises off the menu before the flop, so the option never acts in their matches and
  rule 1's head-to-head test can't tell the two apart. LBR `b56_14` raises at 56 sizes.
- Reported, not judged: Part A's decision times per street, hands a second and peak memory
  beside Phase 7's; H's bench and one chunk of H against the blueprint (seed 6891), for H's
  memory alone; every engine command's peak memory (`peaks.json`); and the gate agent's LBR on
  7401 to 7410 beside Phase 7's own runs on those seeds.

### The Slumbot match

- **The agent**: the gate agent, with preflop search if 3a to 3c passed (`decision.json`). Turn solves on 8 threads. After the flop an off-menu size
  of Slumbot's is re-solved with the size in the tree; before the flop the blueprint maps it onto
  its menu (pseudo-harmonic), unless preflop search passed. An action Slumbot would refuse is
  fixed and counted; none is expected.
- **The draw**: the agent's chances from `search serve`, the action drawn with a number fixed by
  the seed (9100 the pilot, 9101 the match), the hand and the decision; the log keeps both.
- **The pilot**: 2,000 hands, never pooled. It picks, among raw chips, all-in equity, Slumbot's
  baseline and the baseline with the all-in equity adjustment (`tools/slumbot/luck.py`, each
  seat-balanced: the mean of the two seats' bb/100, SE 0.5 x sqrt(SE_BB^2 + SE_SB^2)), the one
  with the smallest SE.
- **The match**: 40,000 hands on the pilot's measure, the others reported. **Passes if not
  behind Slumbot: z above -2.5** (Kevin, 29 Nov 2026). The bb/100 and its SE are always
  reported, with whether it is also ahead (z at least 2.5) and the edge the match could detect
  (2.5 SE). An unfinished match (the cap, a pause not resumed) is not judged.
- **API errors**: a rejected action, a desync or an unreadable reply aborts the hand (logged,
  not counted); three in a row end the match. An outage waits 1, 2, 4, 8, then 15 minutes
  between tries and pauses the run after 2 hours (`paused.json`, restarted with `launch
  --force`). A stop gives up the hand in play. All are counted in the reading.
- At most one request a second, one hand at a time, no login, the token kept on the machine.

### Costs and caps

| Run | Machine | Time | Cost | Cap |
| --- | --- | --- | --- | --- |
| Checks, the preflop slot only | c4a-highcpu-64 Spot, $1.48/h | 9.0 h | $13.3 | |
| Checks, with PR #60's slots: N = 4,000 / 8,000 / 30,000, with the repeat | the same | 14.7 / 17.0 / 29.3 h | $21.8 / $25.2 / $43.4 | $26 (Kevin): Part B in full up to N = 8,000 |
| Slumbot, 2,000 + 40,000 hands at about 6.3 s | c4a-highmem-8 Spot, $0.31/h | 74 h | $23 | $35 (Kevin) |
| GTO Wizard Benchmark, 20,000 hands (a separate run, below) | the same | about 42 h | about $13 | $20, proposed |

PR #60's slots add Part A (0.6 h), Part B's fixed part (2.9 h: H's bench, the pilot, LBR against
H with the f16 tables loaded for each run, H against the blueprint) and 0.56 h for each 2,000
deals of the match and of the repeat. `decision.json` is written at about 9.6 hours. With
the $26 cap (17.3 hours after the margin), a Part B sized above 8,000 deals runs out before its
LBR and is reported as not finished; nothing before it is lost.

### Decided (29 Nov 2026)

1. **The pass bar** (Kevin): not behind Slumbot, z above -2.5 on the pilot's measure; the
   figure and its SE always reported. At 40,000 hands the SE should be 4 to 8 bb/100, so it
   fails only if the agent loses by more than about 10 to 20 bb/100. For scale: Modicum's
   published edge is +1.1, GTO Wizard AI's +19.4.
2. **N** (Kevin): 40,000 hands plus the 2,000-hand pilot, cap $35 on the small machine.
   **The caps** (Kevin, 29 Nov 2026): $26 for the checks run, $35 for the Slumbot run.
3. **The preflop criterion** (Kevin): no harm on chunk 1, then LBR `b56_14` wins less, paired,
   z at most -2.5 on 20,000 hands, and again on 20,000 fresh-seed hands. For this change only.
4. **The same play, not bit for bit** (checks 1, 2 and 3a; the manager session, keeping the
   intent of what Kevin approved, and telling him). His approval said "bit for bit", this
   session's word before the last-bit differences were measured: AIVAT sums the agents'
   chances, so a chunk that plays every action the same can differ in AIVAT's last digits, and
   a bit-for-bit rule would fail check 1 and stop every check. So `"no_harm_rule":
   "same_play"`, and every result records whether it was bit for bit the same.
5. **Eric Jackson**: Slumbot's site asks to be asked before a large run. Kevin's step; no session
   contacts anyone.
6. **PR #60's checks in this run** (the manager session): Part A after the reproduction and
   before the preflop checks, Part B after `decision.json`, each by PR #60's rules; Part B's
   bar is Kevin's no-worse bar of 29 Nov 2026.

### The GTO Wizard Benchmark (planned; a separate run)

The gate's third condition, planned as a separate short run and not as the job's last step: it
needs an API key Kevin doesn't have yet; its caps (10,000 hands a day, 25,000 a week, 50,000 a
month) and a tiny first run (every hand is public, under a permanent bot name) don't fit the
job's timing; the key must reach the machine outside the repo and the bundle (Secret Manager,
which `tools/cloud` doesn't support yet); and its hands stay fenced off from every run that
trains or tunes. It plays `decision.json`'s agent and nothing else, after the paired checks
chose it. Its score never chooses between versions, and its hands are never training data
(`tools/gtowizard/README.md`, "THE TERMS"). First Kevin's harness run on his Mac with
`checkcall` (2 hands, then 20); then 20,000 hands (proposed; an SE of about 1.8 bb/100) on
c4a-highmem-8 over two UTC days, about 42 hours and $13, cap $20. The bar is Kevin's; the run
reports the AIVAT bb/100 and its SE. The code stage (`search serve` behind `SearchBot`, which
plays `tools/gtowizard` as it is, the day's cap as a pause, the key from Secret Manager) is
follow-up work. `runs/phase7_slumbot/README.md`, "The GTO Wizard Benchmark".

### The GTO Wizard Benchmark: the code stage, built (30 Nov 2026)

Built and tested with fakes only (the mock server, a fake `search`, a fake `gcloud`): no request
to GTO Wizard, nothing launched, nothing spent. Nothing has been played; there is no key yet.
`runs/phase7_gtowizard/` (the runbook `README.md`, the brief `LAUNCH.md`, `gtowizard.json`,
`cloud-gtowizard.env.example`).

- `tools/gtowizard/job.py`: the `gtowizard` stage, the only one it plays. `decision.json`'s
  `slumbot_agent` as `search serve` behind `SearchBot`, through `session.run_session` as it is,
  200 hands a log file, AIVAT bb/100, SE, 95% interval and by seat from each hand's
  `aivat_score`, beside GTO Wizard's own figures. The caps are a pause: the day's is waited out
  on the machine (up to 8 hours), a later one, a 429, a hand the bot couldn't play, a refused
  key or a 2-hour outage write `paused.json` and power the machine off; `launch --force` goes
  on. The small blind acting first after the flop ends the run (`refused`).
- The fence, in code: every file marked `benchmark_only`, the result's `"decides": null`,
  `benchmark-only.json` in the run folder (the supervisor fails a run that reuses such a run;
  `tools/slumbot/job.py` refuses such a folder), no agent or option in the config.
- `tools/cloud`: `TRAINER_SECRETS` (`SECRET:FILE`): Secret Manager into
  `/run/pscloud-secrets/FILE` at every start, owner only, outside the run folder,
  `PSCLOUD_SECRETS_DIR` for the trainer; the `cloud-platform` scope; `check` looks for the API
  and the secret's version. The values are cut out of every log and status, and an upload that
  holds one is refused. Tested with a trainer that tries to leak its secret every way it can.
- The plan stands: Kevin's harness run with `checkcall` (2 hands, then 20), then 20,000 hands on
  c4a-highmem-8, about 42 hours and $13. Cap proposed at $20 (`--max-run-duration` 232,335 s);
  Kevin sets it.

### What was built for it (29 Nov 2026)

- `search serve` (`engine/crates/search/src/serve.rs`): one decision a JSON line, the agent's
  chances exactly as the arena gets them, and the all-in equity of a finished hand. `--leaf FILE`
  for every command, and `match --against search` with side B's own options (`--b-NAME`).
- `tools/slumbot`: `engine.py`, `SearchBot`, `luck.py` and `job.py` (both runs), tested against
  a fake `search` binary and a fake Slumbot (`tests/test_job.py`).
- `tools/cloud`: `REUSE_ARTIFACTS` (another run's artifacts on the disk, never uploaded) and a
  Python trainer with the built binary as its engine (`TRAINER_PYTHON_MODULE`).
- The tables sit beside a link to the strategy file (`<name>.leaf`, `<name>.pfleaf`), so the
  agent loads them as `search` does by itself. `--leaf FILE` loads through the same code as
  the tables beside the file, so with `--preflop on` it needs `<strategy>.pfleaf` too.
- For PR #60's two parts: the bench in the job (`search bench`, as the plan job's bench step),
  the same-play reading of a whole report, Part A's and Part B's readings (`layout_reading`,
  `f16_size`, `f16_reading`, `f16_lbr_reading`; the reader uses the same), PR #60's LBR
  fallback (`f16_lbr_pair`), the inputs looked for before anything is played, and each engine
  command's peak memory.

## Phase 7: the bundled checks run, the result (29 Nov 2026)

Brief 1 of `runs/phase7_slumbot/LAUNCH.md`, on Kevin's Mac: one c4a-highcpu-64 Spot machine,
14.8 hours, no crash, no restart. It stopped at the $26 cap ($25.64) during check 5 (f16), as
the cap is meant to; nothing was resumed. `slumbot_gate.py` read every decision again from the
raw files: no differences, exit 0. Files: `runs/phase7_slumbot/results/checks/` (80 JSON files,
`summary.md`, `summary.json`; no `.deals`).

| Check | Result |
| --- | --- |
| Reproduce (seed 7601, 2,000 deals) | the same play as Phase 7's `match-01.json`, bit for bit |
| Layout, PR #60 Part A | bench, pilot and `match-01` the same play to the last digit; flop decisions 2.3 times faster (p95 4.49 s to 1.93 s), turn 1.03, river 1.00; bench 778 s to 626 s; match 3.11 to 3.50 hands a second |
| Preflop (`--preflop on`) | no harm, bit for bit; LBR `b56_14` with minus without -60.8 +/- 39.9 bb/100 over 20 runs (z -1.52), short of pass_z -2.5: not used against Slumbot, stays off |
| f16, PR #60 Part B | not finished: bench, pilot and 9 match chunks done before the cap, no repeat, no LBR, no `check-f16.json`; not judged |
| Gate agent's LBR on 7401 to 7410 against Phase 7's | the same (largest difference 0.000000 bb/100) |

The flop speed-up measured here (2.3 times, the whole decision) is below PR #60's 4.3 times
(the leaf lookups alone); the turn is dominated by its solve, not the lookups.

Reported only, not a reading (the check is unfinished and has no repeat): f16's bench peaked
at 13.1 GB against 24.2 GB in f32 (leaf values 11.1 GB against 22.2 GB); the 9 chunks
(18,000 deals) give H +1.15 +/- 1.44 bb/100 on AIVAT against L, pooled with equal weights. f16
needs its own run to be judged against the no-worse bar.

`decision.json` says the Slumbot run plays the gate agent as in Phase 7
(`--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300
--river-iterations 1000 --prune 0.001`), f32, preflop off. Brief 2 is unblocked.

## Phase 8: the plan (29 Nov 2026)

Pre-registered in `runs/phase8/README.md`, nothing run on a rented machine and nothing spent.
Written by a worker session for Manager Fred. Built for it and tested here: six-max menus and a tree count in `abstract_game`
(`TableMenus`, `count_table`, `uniform_traversal`, `TableGame`), and `--players` for
`blueprint size` and `blueprint bench`.

**Sizing** at 100 big blinds, 169 buckets preflop and 200 after (`runs/phase8/sizing.jsonl`):

| Menu | Information sets | Slots | Memory today, fresh / after a resume | Dense (Pluribus's layout) |
| --- | ---: | ---: | ---: | ---: |
| `six-lean` | 1.385B | 2.94B | 69.7 / 104.0 GB | 11.9 GB |
| `six-rich` | 8.55B | 17.98B | 491 / 491 GB | 72.4 GB |
| `six-wide` | 20.7B | 44.27B | 1,081 / 1,631 GB | 177.8 GB |

The memory model gives 5.2 and 7.3 GB for the Phase 6 game, which measured 5.06 and 7.22.

**Speed** (`runs/phase8/bench.jsonl`, 4 Xeon cores here, the Phase 6 training settings):
`six-lean` 2.37M states a second on 1 thread and 9.86M on 4, against heads-up `rich` 2.71M and
10.65M, so 0.87 to 0.93 of heads-up per thread; 382 to 526 states an iteration, rising.
Projected on a c4a-highcpu-64: 1.9e8 states a second (1.1e8 to 2.2e8).

**Work and cost**: four estimates, 2.4e12 to 1.7e13 states, 3 to 42 hours to the point (7 to
12 hours, $11 to $19, for the two central ones), up to twice that to the stage where the stop
rule can say stop. Calibration about $15, cap $20; full run cap $55 (with the gate's repeats);
$75 for Phase 8a. Both caps still to approve.

**Decisions (Kevin, 29 Nov 2026, relayed by Manager Fred)**:

1. **The gate in Phase 6's shape**, replacing the roadmap's first wording ("each checkpoint beats
   the last by 2.5 SE; exploiters win little; beats B0 six-max"): the last checkpoint beats the
   first by 2.5 SE in six-max duplicate; no checkpoint loses to the one before by 2.5 SE; BR6 (a
   best response in the abstract game) wins less against the last than against the first by 2.5
   SE; the last beats B0 six-max in the arena and on the held-out tables; each repeated on fresh
   seeds. Exact numbers in `runs/phase8/README.md`, "The gate" (sized at 3 bb/100 between
   checkpoints and 10 against B0, seeds 8001 to 8651). The roadmap's row 8 now reads this way.
2. **`six-lean` first**; bigger menus only if measured to help. The dense layout waits.

### The calibration, built (29 Nov 2026, not run)

The manager session signed off `trainer.json` as written and the 350 GB disk at 4,000 IOPS (29
Nov 2026). The calibration is one `tools/cloud` job, `tools/calibration/job.py`, on the full
run's machine and run folder: training to the 4,096M stage or 6 hours, then a resume, the
huge-pages ABBA, two `blueprint table-match` runs (the AIVAT dry run and G1's sizing), BR6 at
one seat, and a summary of section 5's five decisions. Kevin launches it from his Mac with
`runs/phase8/LAUNCH.md` and sets the $20 cap there; nothing spent yet. Tested on a fake engine
(14 tests) and rehearsed on the real binary in a small game: every step ran, a SIGTERM mid-step
exited 75 at once and the restart ran only the steps not done, and the run's checkpoint was
never changed after training. `runs/phase8/README.md`, "The calibration as built", with four
notes: the huge-pages rule may be noisy, G3's measure needs settling before the gate, the quota
needs 128 C4A CPUs while the Phase 7 checks machine is live (136 with the Slumbot one too), and the full run's cap is the calibration's
cost plus $55 (`launch --force` in the same run folder).

- **Amended before any run (29 Nov 2026, the manager session): G3's measure.** As pre-registered,
  G3 played BR6 among five of the file in the duplicate arena, 20,000 deals on seeds 8401 on,
  judged on the paired difference. What was built can't run that: a one-seat response
  (`respond --seat K`) holds one seat's strategy while the arena moves every agent through
  every seat, and no tool gives results deal by deal. G3 is now option A of
  `runs/phase8/README.md`, "G3's measure": per file, six one-seat responses of 10 minutes each
  (training seed 1), each measured by `respond-value --seat K` on seed 8401 + K, the six seats'
  mean judged unpaired at 2.5 SE, H = 1M hands a seat unless the calibration's one-seat SE says
  more; repeat on training seed 2 and value seeds 8451 + K. The budget (an hour a file) and the
  gate's cost are unchanged; nothing else changes.

### The calibration, the result (30 Nov 2026)

Run `six-lean-1` on Kevin's Mac (`runs/phase8/LAUNCH.md`): one c4a-highcpu-64 Spot machine,
launched about 23:20 UTC 29 Nov, done at 03:10 UTC 30 Nov, no crash, no restart, about $6.75 of
the $20 cap. Machine and disk deleted; the bucket keeps the checkpoint and the stage files for
the full run. Files: `runs/phase8/results/calibration/` (the job's JSON, `calibration-summary.md`,
`log.jsonl`, `stages.jsonl`; no strategy files).

- **Speed**: training stopped at the 4,096M stage (4,096,470,665 iterations) after 3.20 hours;
  359,835 iterations a second over the run, 462,090 in the last third (the plan expected 180,000
  to 370,000).
- **Memory**: peak 32.6 GB in training, 10.0 GB after the resume (limit 120 GB).
- **Huge pages**: 1.000 and 1.002 times as fast in the two pairs: not kept.
- **The change curve**: 0.1399 at 32M, falling to 0.0441 at 4,096M (mean factor 0.848 a
  stage). The stop rule (at most 0.08) is first met at **1,024M** (0.0641), inside the
  calibration.
- **The gate's sizes**: the AIVAT dry run (identical agents, 5,000 deals) +2.34 +/- 3.10
  bb/100, 0 unexplained decisions; G1's sizing match (64M among five 16M, 4,000 deals) sd a deal
  255.8 on AIVAT, so N = 46,000 deals (96,000 on the plain figure); 245,535 hands a second.
- **BR6**, one seat, 10 minutes: 3.2B iterations, peak 24.6 GB, value 75.81 +/- 1.98 bb/100.

Which file goes to the gate, now that the stop rule was met inside the calibration, and the full
run's brief, are for the Phase 8 session; the full run's cap ($55) waits for Kevin.

### The gate, part 1, built (30 Nov 2026, not run)

Decided with the manager session before the gate ran, by the pre-registered rules
(`runs/phase8/README.md`, section 4):

- **The gate files: 16M, 64M, 256M and 1,024M; 1,024M certified.** The stop rule is first met at
  1,024M, inside the calibration, and the gate's files end at the stop stage, as Phase 6's gate
  used 512M though its calibration trained past it. 1,024M is the file Phase 8b and the app
  use. No more training. The 2,048M and 4,096M files stay in the bucket; a later
  pre-registration may use them.
- **Amended before the gate ran (30 Nov 2026, the manager session): G3's middle checkpoint is
  256M.** With four gate files, "the middle gate checkpoint" (reported, not judged) named two;
  nothing judged changes.
- **The gate in two parts, one cap.** Part 1: the AIVAT check, G1, G2 and G3 with their
  repeats. Part 2, a later PR: G4 (B0 in the arena and on the held-out tables). Promotion needs
  both parts to pass; part 1 alone decides nothing. **Kevin approved the $55 cap for both parts
  on 30 Nov 2026** (relayed by Manager Fred); each part's run has its own `BUDGET_USD` inside
  it, $15 for part 1 (in `cloud-gate1.env.example`), the other $40 for part 2.

Built: `tools/phase8_gate/job.py` (the tools/cloud trainer contract, standard library only, with
the calibration job's command runner), `runs/phase8/gate.json`, `cloud-gate1.env.example` (run
`six-lean-1-gate1`, the four gate files reused from `six-lean-1`) and `LAUNCH_GATE1.md`. Before
it measures anything, the job derives from the calibration's results (the repo's copies) what
`gate.json` states and refuses on any difference: the gate files from `stages.jsonl`, N =
46,000 on AIVAT or 96,000 on the plain figure from the sizing match, H = 1M hands a seat from
the one-seat BR6 SE (1.98, not over 2); each gate file's size and sha256 are checked at every
start. The one choice the plan left open: the reversed lineup (reported) takes G1's N and seed
8101 (agreed by the manager session). Measured costs replace section 6's table: no training; part 1 about 5.5 h, about $8.30
(the 11 matches take minutes at 245,000 hands a second; the 30 BR6 seats 5.15 h at 618 s
each); part 2 estimated at about 5 h, $7.50; the gate about $16 of the $55. Tested on the
calibration's fake engine (13 tests, and a settings test in `tools/cloud/tests`). Nothing
launched and nothing spent.

### The gate, part 2 (G4), built (30 Nov 2026, not run)

G4 as pre-registered (`runs/phase8/README.md`, section 4, the G4 row, "B0 six-max" and
"Held-out tables"), nothing in it changed: the certified file, 1,024M, among five B0 in the
arena, N deals from a sizing match (4,000 deals on 16 processes, seeds 8201 on; N by
`tools/b0_arena.py`'s rule, at least 10,000), seeds 8301 on, z ≥ 2.5 on the plain figure,
repeat on 8351 on; and in the app's seat against B0 at the four held-out tables, 20,000 hands
a table, seeds 8501 on, the four pooled on the "replayed 6 times" figure, z ≥ 2.5, repeat on
8551. Reported: one B0 among five of the file, and the tuning tables `stations` and `mixed`.
Promotion needs part 1 and part 2 to pass; part 2 alone decides nothing.

Built: `tools/phase8_gate/g4.py` (the tools/cloud trainer contract), `runs/phase8/gate2.json`,
`cloud-gate2.env.example` (run `six-lean-1-gate2`, the certified file reused from
`six-lean-1`, `BUDGET_USD=40`, the rest of Kevin's $55) and `LAUNCH_GATE2.md`. Choices made
in building it, none of them in the pre-registration's terms:

- **The bindings on the machine.** tools/cloud ships no Python bindings; its build leaves the
  engine source and Rust on the machine, and the job builds `pokerscribe_engine` there with
  plain cargo (`-p py --features python`, PYO3_BUILD_EXTENSION_MODULE set so the module
  doesn't link libpython, as maturin's build doesn't; without it, plain cargo linked the module
  to libpython here, which the machine's Python needn't provide). The module is kept as an
  artifact and checked by sha256; the job checks that every command imports it.
- **B0's code and its one package.** TRAINER_PYTHON_PACKAGES ships `app` and `tools` as they
  are on main; treys is the only package B0's imports need beyond Python's own (checked by
  running the real commands in a venv with only treys), pinned by sha256
  (`tools/phase8_gate/requirements-cloud.txt`).
- **B0 within the machine's memory.** The processes are the plan's 16 (the seeds follow the
  process count, so it can't change); the job refuses before anything runs unless the machine
  holds 16 arena processes at 6.2 GB each (measured) and 8 GB for the rest, 107.2 GB of 128.
- **A table at a time.** The held-out tables run as one command a table rather than one for
  the four, so a restart loses one table at most; the hands are the same (a table's hands
  depend only on the table, the seed and the hand: checked on two tables, every per-hand
  figure equal), and the job pools them as `tools/compare.py`'s ALL line does (its SE checked
  equal to `compare.summary`).

Estimated, from speeds measured here on 4 cores (B0 at 8.6 hands a second a process with five
B0 at the table, the comparison at 3.9 hands a second a worker), not on the c4a: about 1 to 2
hours, $1.50 to $3, against the plan's 5 h and $7.50; the gate in all about $10 to $11.50 of
the $55. Tested: 15 tests in `tools/phase8_gate/tests/test_g4.py`, one of them the real build
and the real commands from a copy of what tools/cloud ships, and a settings test in
`tools/cloud/tests`. Nothing launched and nothing spent.

### The gate, part 1: the result (30 Nov 2026)

Run `six-lean-1-gate1` from Kevin's Mac (`runs/phase8/LAUNCH_GATE1.md`, launched from a separate
worktree of main at 36e4f24 so the Slumbot run's folder stayed untouched): one c4a-highcpu-64
Spot machine, about 16:15 to 21:29 UTC, no crash, no preemption, no restart, $8.05 of the $15
cap (the gate's $55 in all). Machine and disk deleted; the bucket keeps the run's folder. Files:
`runs/phase8/results/gate1/` (the job's JSON, `gate-summary.md`, `recover.log` with the bucket
name replaced).

**Part 1: passed** (G1, G2 and G3, each in the run and the repeat). Part 1 alone decides
nothing: the 1,024M file is promoted only if part 2 (G4) passes too.

- **The AIVAT check**: identical agents -1.25 ± 1.62 bb/100 (passes); agreement, AIVAT minus
  plain, -2.33 ± 1.10 (fails). So the gate reads the plain figure on 96,000 deals, as
  pre-registered; AIVAT is reported beside it and agrees in every match.
- **G1** (1,024M among five 16M): +21.90 ± 1.16 (z +18.88), repeat +17.98 ± 1.15 (z +15.61).
- **G2** (each file among five of the one before): 64M +19.88 and +16.19; 256M +8.07 and +7.01;
  1,024M +3.45 ± 0.99 (z +3.49) and +3.02 ± 0.96 (z +3.14). None loses; the gains shrink as
  training converges.
- **Reported**: 16M among five 1,024M, -21.85 ± 1.13.
- **G3** (BR6, 1M hands a seat, mean of six seats): against 16M 115.74 ± 0.96 and 115.69 ±
  0.96; against 1,024M 6.09 ± 0.49 and 5.56 ± 0.49; against 256M (reported) 13.91 ± 0.55.
  First minus last +109.65 ± 1.08 (z +101.8) and +110.13 ± 1.08 (z +102.4), bar 2.69.
- **Time and memory**: the matches 94 s in all; 30 BR6 seats at 618 s each; peak 25.6 GB.

### The gate, part 2 (G4): the crash at tables-8551-heldout, and the fix (1 Dec 2026)

Run `six-lean-1-gate2` (bundle from main at 36e4f24) measured the sizing match, the arena's
match and its repeat, and the four held-out tables on seed 8501, then stopped at
`tables-8551-heldout`: `tools/compare.py` crashed on all four starts with "the hand is over:
nobody is to act", in a replay from the split (`compare.py` line 183), when a strategy in the
app's seat was asked on a street after the flop. About $1.79 spent; the machine stopped.

**Cause.** The simulator's chips are fractions; the engine's are whole (50 a simulator chip).
`simulate.engine_state` replays the simulator's hand in the engine for the strategy, rounding
each raise to whole chips. A raise that leaves a fraction of a chip behind (under half an
engine chip: a bot's raise size is drawn at random, and once in a long while it lands that
close to the bot's stack) is all in once rounded. The app calls with as many chips (stacks are
even, so it keeps the same fraction). In the engine both are all in and it deals the board out;
in the simulator both keep a sliver, are not all in, and play the next street. The engine had
nobody to act, `engine_state` returned the finished hand, and the strategy refused it.
Reproduced with a scripted hand (a raise to 199.996 of 200), which raises the same error at
the same lines. The gate's own deal can't be found here: the hands follow the 1,024M file's
decisions, and the file is in the bucket only. A replay of the whole table on seed 8551 with
the 6M-iteration `six-lean` file (20,004 hands, every replay from the split, 11,646 of the
strategy's decisions) met no finished hand: the case is rare, once in the gate's five tables
so far.

**Fix** (`tools/simulate.py`). When the engine has nobody to act at the app's decision,
`engine_state` tells two cases apart:
- over by rounding (`HandOver`): at most one player still in has more than a sliver
  (`SLIVER`, 2 engine chips) in the simulator, every other one is all in in the engine, and
  the app has a sliver at most to call. Nothing is left to decide: the app checks, or calls
  the sliver (basis `agent-over`), as the engine's hand goes to the showdown. Counted, and
  shown on compare's line; `compare.py` also lists each play where it happened (deck,
  rotation, first play or which replay) and saves the list with the table's results, so the
  relaunch names the gate's deal;
- anything else: a hand the engine can't follow (`Unreplayable`, the counted fallback that
  already existed), named, not a crash.

The replay also lets the app's own moves after the engine's hand was over (its checks, a
sliver called) pass; without that, its decisions on the turn and the river of such a hand
were counted as ones the engine couldn't replay.

**Nothing measured changes.** Every changed path is reached only where the old code raised
(the strategy refusing a finished hand), so a run that finished never met one: the four
tables on seed 8501 and G4's three B0 matches stand as measured (the B0 matches are played by
`tools/b0_arena.py`, which never replays a hand in this way), and so do part 1 (the Rust
arena) and Phases 6 and 7 (no strategy in the simulator's app seat). Checked hand for hand:
6,000 hands of the held-out table on seed 8501 with the 6M file (1,619 replayed from the
split, 3,435 of the strategy's decisions), on main and with the fix, give the same figures,
byte for byte.

**The relaunch** keeps the run: the job's fingerprint covers `gate2.json` and `stages.jsonl`
only (both unchanged), its results and the bindings it built are artifacts in the bucket
(put back on a new machine), and it runs only the steps that are left. No setting changes.
`launch` refuses while the stopped machine exists and `resume` would start it with the old
code; Kevin ran `cleanup --yes` after the crash, so it is `launch` from main (with `cleanup`
first only if `leftovers` still lists the machine): `runs/phase8/RELAUNCH_GATE2.md`.

**Open item** (not chased now): in the replay with the 6M file, 13 of the 11,646 decisions
were ones the engine couldn't replay ("the engine has seat 0 to act on the flop, the
simulator seat 3 on the preflop"). Counted on the table's line as before, not a crash; the
cause is not known yet. (Found and fixed on 2 Dec 2026: floating-point dust in the
simulator's calls, "S0-min 1" below.)

### The gate, part 2 (G4): the result (1 Dec 2026)

Run `six-lean-1-gate2`, relaunched from main after #85 (`runs/phase8/RELAUNCH_GATE2.md`): the
steps left ran on one c4a-highcpu-64 Spot machine, and the job ended at 20:30 UTC with all 15
steps done and "G4: failed". About $2.30 for the relaunch and $1.79 for the first launch: $4.09
of part 2's $40, the gate about $12.14 of Kevin's $55. Machine and disk deleted; Kevin keeps the
files (`~/phase8/gate2`). Files: `runs/phase8/results/gate2/` (the job's JSON and
`g4-summary.md`; the ten table runs, with their per-hand lists, in `g4-tables.tar.xz`), checked
for private details: the only paths are the machine's own.

**G4: failed. The verdict, as the rules give it: no promotion.** Part 1 passed and part 2
failed, and promotion needs both (`runs/phase8/README.md`, section 4): the 1,024M file is not
promoted, and B0 stays the floor and the six-max agent. Both halves of G4 failed: the arena on
the run (the repeat alone passed), and the held-out tables on both seeds, with the sign reversed.

The arena: the file among five B0, 10,000 deals (N from the sizing match: +2.99 ± 4.90, sd 310.1
a deal, 6,011 deals needed), z ≥ 2.5 on the plain figure:

| Match | Seeds from | bb/100 | z | AIVAT beside |
| --- | ---: | ---: | ---: | ---: |
| run | 8301 | +2.54 ± 3.20 | +0.79 | +2.57 ± 2.51 |
| repeat | 8351 | +8.40 ± 3.15 | +2.67 | +5.53 ± 2.49 |

The held-out tables: the blueprint minus B0 in the app's seat, "replayed 6 times", 20,004 hands
a table, z ≥ 2.5 on the four pooled:

| Table | Seed 8501 | z | Seed 8551 | z |
| --- | ---: | ---: | ---: | ---: |
| heldout | -25.49 ± 4.01 | -6.36 | -29.72 ± 3.85 | -7.71 |
| regulars | -24.47 ± 4.17 | -5.87 | -24.41 ± 4.02 | -6.08 |
| switchers | -72.90 ± 6.20 | -11.76 | -70.63 ± 6.12 | -11.55 |
| wildcards | -28.80 ± 3.98 | -7.24 | -36.82 ± 4.14 | -8.90 |
| **pooled** | **-37.91 ± 2.35** | **-16.15** | **-40.40 ± 2.32** | **-17.44** |

Reported, not judged: one B0 among five of the file -5.59 ± 3.18 (z -1.76); the tuning tables
`stations` -59.62 ± 6.20 and `mixed` -36.37 ± 4.27 (seed 8501).

Checks: B0 gave 1,076,725 instructions in the arena, none illegal and none always wrong. At the
tables the strategy was asked 33,255 to 40,364 times a table, and 1 to 9 of those a table were
decisions the engine couldn't replay (at most 0.03%; the app checks, or folds facing a bet). One
hand was over in the engine by rounding (#85's case: 8551 `wildcards`, deck 1880, rotation 0,
replay 4); none at 8551 `heldout`, where the first launch crashed (that table's 8 unreplayable
decisions may include the crash's deal: the output names only the first). Time: the arena's
matches 138 to 343 s, the tables 61 to 94 s each; memory at the peak 104.2 GB.

### G4: the diagnosis (1 Dec 2026)

Manager Fred's question: is the loss at the tables real, or an artefact of how the blueprint
plays in the simulator's app seat? Heads-up, Phase 6's blueprint beat B0 by +16.3 bb/100.
Investigated at $0, here, with the only `six-lean` file on this machine (6M iterations, from the
B3 run of 29 Nov) and the code. Scripts, the counterfactual's engine change and every output:
`runs/phase8/g4_diagnosis/`.

**No bug found.** The simulator's app seat plays the file as the agent plays anywhere: the seats,
stacks, blinds and random draws are right, and the fallbacks are rare and don't fold
systematically. The loss is the agent's own (the file played through `TableBlueprint`'s reading
of real bets, which the app uses as it is), not the harness's. About a quarter of it here comes
from how the bots' bets are read (as the plan foresaw, section 1, "Off-menu actions"), the rest
from the strategy against bots that B0's rules were tuned to exploit.

**How it was measured.** `tools/compare.py`'s comparison as G4 runs it (`run_paired`, B0 the
base, the file the other, duplicate deals, replays from the split, 6 replays, 100bb even
stacks), 3,000 hands a table on seed 8501. Every decision of the file in its own plays was
recorded and read by `TableBlueprint::reading` (new in the engine, with a test in
`engine/crates/blueprint/tests/table_play.rs`): the decision point reached, or none when off the
tree, and the abstract move taken for each real one. Python reaches it through a diagnostic
binding kept as a patch (`g4_diagnosis/reading_binding.patch`), not in the engine: its only
meaningful test needs a table file and bucket tables, too heavy for the checks.
In B0's first plays, B0's move and the blueprint's at each decision up to where they part, so
each hand's figure can be put down to the first decision where they differ.

**(a) The 6M file shows the same sign, larger, in the same order.** Blueprint minus B0,
"replayed 6 times", seed 8501:

| Table | 6M, 3,000 hands | 1,024M, 20,004 hands |
| --- | ---: | ---: |
| heldout | -56.1 ± 12.0 | -25.49 ± 4.01 |
| regulars | -42.0 ± 10.7 | -24.47 ± 4.17 |
| switchers | -141.8 ± 21.7 | -72.90 ± 6.20 |
| wildcards | -61.5 ± 12.3 | -28.80 ± 3.98 |
| stations (tuning) | -206.5 ± 23.4 | -59.62 ± 6.20 |
| mixed (tuning) | -67.8 ± 13.9 | -36.37 ± 4.27 |

Training halves the gap but doesn't close it. The 6M file is a rough stand-in: it is far less
trained (in part 1 even the 16M file lost 21.9 bb/100 among five 1,024M), and among five B0 in
the arena it loses too (-53.4 ± 26.5, 300 deals), where the 1,024M file wins. So its shares
below say where the loss comes from, not how much of the 1,024M file's loss each source is.

**(b) Depth, blinds, and bets off the menu.**
- Stacks and blinds are training's: 100 big blinds, even, blinds of 50 and 100 engine chips (a
  simulator chip is 50 engine chips; the blinds 1 and 2).
- The reading (the plan's): an all-in is the menu's all-in; another raise is one of the two menu
  sizes around it by the pseudo-harmonic rule; a limp by any seat but the small blind is the
  smallest open; off the tree the blueprint checks, or calls. `six-lean` has one open size (2.5
  big blinds, 3 from the small blind) and all in, so a bot's open of 3 to 4 big blinds is read as
  all in 12% to 28% of the time; in a multiway pot a bet of 1.1 times the pot about a third of
  the time, and any raise always (the menu has only all in there).
- Measured (6M file, every play, 276,463 real moves read at 38,787 of its decisions), by table
  (heldout, regulars, switchers, wildcards; stations and mixed):

| | heldout | regulars | switchers | wildcards | stations | mixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Raises read as all in | 10.4% | 10.5% | 13.0% | 8.7% | 3.2% | 11.9% |
| Its decisions off the tree | 14.1% | 16.5% | 25.8% | 12.6% | 3.3% | 19.3% |
| ... on the river | 31.6% | 37.5% | 39.0% | 29.2% | 6.1% | 38.3% |
| Its hands with a limp read as an open | 35% | 27% | 47% | 45% | 71% | 31% |

- 96% to 98% of the decisions off the tree come after a raise read as all in: the abstract hand
  is over while the real one goes on. Facing a bet there, it called every time (2,353 of 2,353
  over the six tables), whatever it held, as designed.

**(c) Seats, rotation and the fallbacks.**
- Seats: of the 276,463 real moves read, none was given to a seat other than the one that made
  it (the blueprint reads seats from the button; `simulate.engine_state` puts the button where
  the simulator has it), and no real all-in was read as a smaller raise. Each deck is played in
  six rotations, so the app's seat takes every position equally often.
- The draws: on the replays (fresh draws after the split), the share of folds and of raises
  played matches the strategy's chances at every table (|z| ≤ 1.45 in all twelve checks; the
  first plays are chosen by where the blueprint parts from B0, so they can't be used).
- The fallbacks: `Unreplayable` (check, or fold facing a bet) at 59 of the 38,787 decisions here
  (0.15%, 17 of them folds) and at most 0.03% in the gate; `HandOver` once in the gate. No
  systematic fold to a bet. The one systematic fallback is the opposite: calling down off the
  tree.

**(d) Why switchers is worst.** A switcher is a calling station for 30 hands and a maniac for the
next 30, each bot out of step, so the table mixes the two things the blueprint handles worst.
The maniac half raises often and in sizes the menu lacks: switchers has the most raises read as
all in and the most decisions off the tree (13.3% of them even before the flop). The station half
calls its bluffs and all-ins: `stations`, a table of stations only, is the second worst for the
1,024M file (-59.6). On switchers (6M), by the first decision where the blueprint parts from B0:
- before the flop B0 folds and the blueprint raises: 127 hands, -45.0 bb/100 (counting those with a limp read as an open, its raise was all in in 76 of 141
  such hands);
- before the flop B0 folds and the blueprint calls off the tree (a re-raise behind a raise read
  as all in): 46 hands, -34.9 bb/100;
- by what the hand met (the groups overlap): a limp read as an open -66.6, a raise read as all in
  -39.7, neither -40.5.

The 1,024M file itself, in the gate (`tools/simulate.py` flags a move all in at least 40 big
blinds deep before the flop with a hand outside the top 5%; counted over every play of the file,
replays included): with hands outside the top 25%, heldout 2 and 1 (seeds 8501 and 8551),
regulars 4 and 4, mixed 5, wildcards 15 and 15, stations 30, switchers 34 and 46. Rare where the
bots rarely limp or raise odd sizes; common where they do.

**(e) The arena agrees with the tables; it measures something else.** In the arena the file
plays B0, whose sizes are on the menu (opens of 2.5 and 3 big blinds, bets of two thirds of the
pot): 0.27% of raises read as all in, no limp, and 0.11% of the blueprint's decisions off the
tree (`arena_read.py`, the 6M file among five B0, 300 deals), against 3% to 26% at the tables.
Head to head the 1,024M file is ahead of B0 (+2.54 and +8.40 among five B0; B0 -5.59 among five
of the file), as heads-up (+16.3). At the tables both play the bots: B0 wins +26 to +83 bb/100
against them (raw, the gate's plays), the file -7 to +30. Nothing in the arena points to a
problem in the simulator's seat.

**The counterfactual: no raise read as all in** (6M file, the same hands and draws; a diagnostic
change to the reading, `g4_diagnosis/no_all_in_reads.patch`, not committed: a raise that isn't
all in is read between the menu's other sizes, never as its all-in, where the menu has another
size; a raise in a multiway pot is still all in). Off the tree falls to 1.6% to 5.6% of the
decisions (0.5% at stations), but the loss only shrinks by about a quarter:

| Table | As built | No all-in reads | Gained (paired) | z | Hands changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| heldout | -56.1 | -43.1 | +13.0 ± 6.7 | +1.93 | 84 |
| regulars | -42.0 | -22.7 | +19.3 ± 5.9 | +3.27 | 92 |
| switchers | -141.8 | -114.5 | +27.4 ± 13.2 | +2.08 | 168 |
| wildcards | -61.5 | -45.3 | +16.3 ± 6.6 | +2.46 | 105 |
| **held-out pooled** | **-75.4** | **-56.4** | **+19.0 ± 4.3** | **+4.40** | 449 |
| stations (tuning) | -206.5 | -218.2 | -11.8 ± 5.4 | -2.19 | 47 |
| mixed (tuning) | -67.8 | -51.3 | +16.5 ± 7.0 | +2.35 | 106 |

(Pooled with each hand one unit.) It helps where bots raise odd sizes and hurts at `stations`,
whose rare raises are strong. Most of the loss is left: the blueprint raising before the flop
where B0 folds (its largest single loss at every table, -12.2 to -46.4 bb/100 of the 6M file's), and
its bluffs against bots that call.

**What it means.** The six-max file is not shown weaker than B0 head to head; it is shown, as an
agent, to take far less than B0 from these bots. Nothing here is a bug to fix: the reading and
the off-tree rule are the plan's, and changing them changes the agent, which needs the bar
(chosen on the tuning tables, judged on the held-out ones, never tuned on them).

**What could be done next** (none of it launched; for Kevin and Manager Fred):
- **Nothing to re-run for a fix**: no bug was found, so G4 stands as measured.
- **The reading**, tried here first at $0 with the 6M file and judged with the 1,024M file: how
  raises between the open and all in are read (the counterfactual above is one choice; it costs
  at `stations`), and off the tree, the last decision point's strategy for the hand instead of
  calling everything. Each chosen on the tuning tables and judged on the held-out ones. A
  tables-only run of the 1,024M file costs about $1 to $2 (the ten tables took 12 minutes on the
  machine; the boot and the build about 20 more).
- **The plan's own fixes** (section 1): a menu with limps and more open sizes (7 to 8 times the
  tree, so the dense layout), or the search (section 3), which covers limps and off-menu sizes
  once four or fewer players are left.

### Two checks of Mark 3: more iterations, and A5, pre-registered (1 Dec 2026, not run)

Kevin approved two cheap checks on 1 Dec 2026 (relayed by Manager Fred): whether the
calibration's 4,096M and 2,048M files beat the 1,024M one (under $5), and A5, Mark 3
thresholded or purified (under $3); and asked whether either should change the file Mark 4
builds on. Pre-registered in `runs/phase8/CHECKS.md` before any launch, as rule 1's shape: a
candidate passes only if it beats the 1,024M file at z >= 2.5 in the arena (one seat among five
of the base, 3,000,000 deals, the plain figure) and on the four held-out tables pooled (400,008
hands, the "replayed 6 times" figure, `tools/compare.py` with the 1,024M file as the
baseline), and BR6 wins less against it than against the base, each in a run and a repeat on
fresh seeds (checked unused in main and the five open PRs). A5's variant is chosen on a
selection match in the arena, never on a table. A candidate that fails the arena or the tables
is measured no further; one that passes both but not BR6 is a sacrifice, reported to Manager
Fred for Kevin and never applied. Question 3, fixed before the results: a passing 4,096M (or
2,048M) would become Mark 3's file, and Phase 8b's C1 and Mark 4 would build on it; a passing
A5 variant changes only how Mark 3 plays where the blueprint plays alone, never the file
Mark 4's search builds from.

Sacrifices listed for Kevin before the launch (`CHECKS.md`, "Sacrifices"): BR6 trains a sixth
of G3's budget (iterations a seat, derived from part 1's results; G3's full budget would cost
about $12.60 and $8.40, over both caps); the BR6 condition is the point estimate; the held-out
tables' power on files this close is unknown.

Built: `blueprint post-process` (`engine/crates/blueprint/src/post.rs`: thresholding and
purification, the same bytes on any number of threads, the header's `post` field; files as
trained unchanged), `tools/phase8_checks/job.py` (one job, both checks; standard library and
the gate's helpers), `seeds.py` (the seed check), `runs/phase8/checks-iterations.json`,
`checks-a5.json`, their settings examples (c4a-standard-8 Spot, $0.2415 an hour all in) and
`LAUNCH_CHECKS.md`. Central estimates: Check 1 12.1 h, $2.92, cap $4.40; Check 2 7.9 h, $1.91,
cap $2.85. They wait until the Slumbot machine is gone (about 8 AM EST, 2 Dec), then run one
after the other beside Phase 9 Stage 1 (64 + 8 of the 72 vCPUs). Tested: the Rust tests, the
job's tests on stand-ins, and both jobs for real on small files here (6-max, 10 buckets, 2M and
8M iterations; `CHECKS.md`, "Tested before launch"). Nothing launched and nothing spent.

Written before G4's result (above). The checks compare each candidate with the 1,024M file,
not with B0, so a pass promotes nothing past B0; on the held-out tables they measure whether
longer training or post-processing narrows the 1,024M file's gap there (`CHECKS.md`, "What a
pass is").

### The checks' free small version and opponent coverage (2 Dec 2026, $0)

Kevin's rule of 2 Dec 2026 (relayed by Manager Fred): before a paid run that trains or
certifies an agent, a free small version on the tuning tables and bets off the menu, and each
gate condition's opponent coverage. Kevin approved both checks (caps $4.40 and $2.85) on
condition that this looks right, and Manager Fred said go. Gated by the quota check, whose
binding limit is the global one, 72 vCPUs (C4A's went to 136 on 2 Dec; the global one did
not): Check 1 once Slumbot's machine is gone, beside Stage 1; the variance run after Stage 1;
Check 2 when there is room (`LAUNCH_CHECKS.md`). Both added to `runs/phase8/CHECKS.md`; nothing
in the pre-registration changed.

Coverage, in short: the arena meets only copies of the 1,024M file (bets on the menu), the
held-out tables nine rule-bot styles that bet off the menu but don't exploit, BR6 the worst case
inside the abstract game. Nothing in the checks measures exploitation through bets off the menu,
the gap G4's diagnosis found.

The free version: the held-out tables' comparison as the job runs it, but on the seven tuning
tables, 3,000 hands each, seed 14991, with the small `six-lean` files (10 buckets) and every
decision read by `Strategy.reading` (`runs/phase8/checks_free/`; the binding patch updated for
F0 beside G4's, `g4_diagnosis/reading_binding_after_f0.patch`). About 20 minutes on 4 cores
here.

| Analogue | Pooled, 21,000 hands | Tables ahead | Off the tree: base, candidate |
| --- | ---: | ---: | ---: |
| Check 1: 8M against 2M | +40.17 ± 5.17 (z +7.77) | 7 of 7 (z +1.19 to +4.11) | 8.2%, 3.6% |
| Check 2: 2M purified against 2M | +27.58 ± 5.01 (z +5.51) | 6 of 7 (`nits` -10.43 ± 5.51, z -1.89) | 6.9%, 4.6% |

Nothing systematic (no reversal across tables, at most 0.13% of decisions unreadable); neither
candidate is off the tree more than the base at any table (90% to 100% of the off-tree
decisions follow a raise read as all in). The one table behind, purification at `nits`, is not
clear at 2.5 and is to watch in Check 2's results. These files are far from Mark 3; the run
says the comparison and the reading work as intended, not how large the checks' effects are.

## Phase 9: value networks, the plan (30 Nov 2026)

Pre-registered in `runs/phase9/README.md`, nothing run on a rented machine and nothing spent.
Written by a worker session for Manager Fred. B0, the gates already set and the roadmap's rules
are unchanged; every cap is a proposal for Kevin.

**The change.** Phase 7's agent S (`runs/phase7_slumbot/results/checks/decision.json`) values
its flop leaves from the blueprint's leaf tables (16 lanes, 22.2 GB). V replaces them with a
counterfactual value network, F, and changes nothing else. Three networks, in order: T (turn
start, after the turn card), F (flop end: T averaged over the 49 turn cards, as DeepStack's
auxiliary network was made) and R (river start, for the turn's depth limit, Stage 3). Inputs:
both players' 1,326 range weights, the board and the pot; outputs: each hand's value for both
players; 3.5M to 20M parameters, the size picked on validation. Inference in a new Rust crate,
`valuenet`; PyTorch only to train.

**Measured here, for sizing only** (`runs/phase9/measure/timing.md`, 4 Xeon threads):

- a deep turn subgame solved to 0.5% of the pot, random ranges pruned as the search prunes:
  18 to 24 s (54 s on one thread, 775 MB); shallow pots 1.2 to 11.5 s. The plan uses 40
  core-seconds a solve on a C4A core: about 5,760 an hour on a c4a-highcpu-64 Spot machine,
  $0.26 per 1,000;
- a river solve: 72 to 211 ms on one thread, so 1M in about 0.6 hours;
- a forward pass at a batch of 20: 0.8, 2.4 and 4.3 ms for the three sizes (numpy here; the
  Rust pass is measured in Stage 0).

**Data**: Stage 1 solves 40,000 turn examples (half at S's real flop leaves, taken at a random
iteration as ReBeL does; half random, as DeepStack made them) and a test set of 2,000. F learns
from 1M PBSs labelled by T. No GPU is needed at these sizes.

**Expected effect**: F adds about 0.1 to 0.3 s to a flop solve on 4 threads. V needs no leaf
tables (about 2 to 3 GB), so it should fit Kevin's 8 GB Mac. F leaves the turn's 13.5 s p95 as
it is; R would bring it to about 2 to 4 s (an estimate).

**The gate**, in CLAUDE.md's shape:

- O1: F's error against exact solves is lower than the tables' (lane 0), paired over 1,000
  harvested test PBSs, z <= -2.5; else the run stops and no match is played. O2: V's bench
  inside Phase 7's bounds.
- V against S, duplicate deals, shared randomness, AIVAT: pilot of 2,000 deals on seed 9601,
  N = (3.34 x sd / 8)^2 from 8,000 to 40,000. G1: z >= 2.5 on chunk seeds 9610 + k. G2: LBR's
  paired difference (V minus S) below 0 on `fcpa14` and `b56_14` (seeds 7301 to 7310 and 7401
  to 7410). G3: both again on fresh seeds (chunks 9650 + k, LBR 9701 to 9720).
- R only saves time, so it is judged on the no-worse bar, x - 2.5 SE > -2.0 (pilot 9801, chunks
  9810 + k, repeat 9850 + k, LBR 9901 to 9920), after two offline checks (O3, O4).

**Cost and proposed caps** (c4a-highcpu-64 Spot, $1.48 an hour):

| Stage | What | Estimate | Proposed cap |
| --- | --- | --- | --- |
| 1 | data, training, O1 | $12 to $23 | $30 |
| 1+ | optional, more data, only by a rule fixed now | $20 to $39 | $40 |
| 2 | V's gate | $17 to $46 | $50 |
| 3 | R at the turn | $19 to $48 | $55 |

About $100 in all (central), $12 to $23 if O1 stops it; caps $135, or $175 with Stage 1+. A
full Supremus-style build (Stage 4) isn't planned: roughly $300 to $1,000 on GPUs, back to Kevin
with a measured price.

**For Kevin before any launch**: the caps; G2's reading (below 0 on both settings, or the strict
one, about $23 more); Stage 3's cap on N (40,000 or 60,000); whether a promoted V plays the
Slumbot match and the GTO Wizard Benchmark. Nothing is built yet: Stage 0 (`runs/phase9/README.md`,
section 9) comes first.

## Phase 9: Stage 0 built, and the 20bb dry run (30 Nov 2026)

Kevin approved Stage 0 and the caps (Stage 1 $30, Stage 2 $50, Stage 3 $55) on 30 Nov 2026,
relayed by Manager Fred; G2 is read as below 0 on both settings and Stage 3's N cap is 40,000.
Nothing was launched on Google Cloud and nothing was spent. Section 9 of `runs/phase9/README.md`
was built in three pull requests, and its section 11 says where the code chose something
section 9 left open.

**What was built.**

- `engine/crates/valuenet`: the network file, a batched forward pass in plain Rust (the same on
  any number of threads), the suit renaming, the zero-sum layer. Measured on 4 Xeon threads, a
  batch of 20: S 1.43 ms, M 3.50 ms, L 5.52 ms, 1.3 to 2.2 times numpy's figures; F adds about
  0.35 / 0.86 s (S / M) to a flop solve at its mean 123 iterations, inside O2's 40 s bound.
- `search`: `--leaf-source fnet|tnet` (F at the flop's leaves, or T averaged over the turn
  card), the harvest, the data job (`search valuedata`, under the `tools/cloud` contract), the
  trainer's arrays (`netdata`, `netvalues`) and O1 (`search o1`). With the default settings
  every decision is main's bit for bit (a fingerprint recorded on main).
- `subgame`: each hand's value at the root.
- `tools/valuenet`: the PyTorch trainer and `python -m tools.valuenet stage1`, Stage 1 from the
  plan to O1 in one command. The engine's forward pass equals PyTorch's on 1,000 fixed inputs
  within 3e-8 (the test's bound is 1e-5).
- `runs/phase9/phase9.json` (checked against the README by a test), `gate.py` (every decision
  read again), `mac_bench.sh` (V's bench on Kevin's Mac).

**Amendment to section 2, 30 Nov 2026** (Manager Fred): decided before any data was made; the
gate is unchanged. The hands a turn solve leaves out (pruned, or not in the range) are labelled
with their best-response value against the other player's solved strategy, on for the
registered Stage 1 data; the shards mark them (code 2) and the trainer weights them by
`best_response_weight`, 1.0 in `phase9.json`. Zero-reach hands are what the flop search
queries, and their equilibrium value is the best-response value. O1 is range-weighted, so its
reading doesn't change. `runs/phase9/README.md`, section 2 and section 11, item 24.

**The dry run, set before it ran** (`runs/phase9/dryrun/`: `plan.json`, `run.sh`): at 20 big
blinds on this 4-thread session, to find problems before money is spent; reported, not judged.
The groundwork's blueprint was trained again with Phase 5's spec (standard-k200, seed 1, 64M
iterations, `blueprint-spec.json`); S's 16-lane leaf tables from 16M deals; a harvest of 200
training and 100 test deals; 1,000 and 200 random states; 1,500 and 300 harvested states
solved (3,000 turn solves to 0.5% of the pot); 20,000 random states for F's labels; small T and
F (S 2 x 128, M 3 x 256); O1; then V's and S's benches (50 hands) and V against S for 2,000
deals with shared randomness (seed 6391). Seeds 6301 to 6391, a block no plan or config uses.
The best-response labels are on, as in the registered data.

**The dry run's results** (30 Nov 2026, reported, not judged). Everything ran start to finish
on this 4-thread session with no failure (`run.sh` exit 0), offline and at $0; `gate.py 1`
agreed with every decision of the pipeline (no differences). Raw results:
`runs/phase9/dryrun/results/` (the networks and the data job's files stay out of the repo).

| Step | Time |
| --- | ---: |
| k200 tables | 7 min |
| Blueprint, 64M iterations (63,000 a second, 1.1M information sets) | 17 min |
| S's leaf tables, 16M deals, 16 lanes | 48 min |
| Harvest, 300 deals (4.8 s a deal) | 24 min |
| Random states (1,200 to solve, 20,000 for F) and the tables' test values | 4 min |
| 3,000 turn solves to 0.5% of the pot | 84 min |
| 50 label-noise solves to 0.1% | 4 min |
| T (S and M), the learning curve, F's labels, F (S and M), O1 | 6 min |
| V's and S's benches, 50 hands each | 3 min |
| V against S, 2,000 deals (4,000 hands) | 2 h 39 min |

- **The solves.** 1.69 s each on 4 threads, 61 iterations on average (51 to 70 by shard), every
  one within its target; none came near the 1,000-iteration cap. The noise solves took 5.1 s
  and 167 iterations. One example of 3,000 has no labels: after its turn card and the 0.1%
  prune one player's range was empty, so the data job keeps it unlabelled and `netdata` leaves
  it out (`without_labels: 1`).
- **T and F.** T's arrays: 2,499 training rows, 500 test. T kept M (validation loss 0.0430
  against S's 0.0453); its test error is 0.084 ± 0.005 against label noise of 0.000086, so
  2,240 training rows are far too few, as expected (Stage 1 registers 40,000 examples). The
  learning curve fell 8.0% from 1,072 rows to 2,240 (Stage 1+'s rule asks for 10%). F kept M
  (validation loss 0.00035: F learns T's labels closely).
- **O1** does not pass, as expected with this little data: F 0.122, lane 0 0.094, F minus lane 0
  +0.028 ± 0.0043, z +6.51. The pipeline's reading by the plan's rules is "stop the value-network
  line", which here is only the rule's reading.
- **The benches** (50 hands, seed 6381, 4 threads), every decision inside its bound:

  | | V (F at the flop's leaves) | S (the leaf tables) |
  | --- | ---: | ---: |
  | Flop decision p50 / p95 / max | 0.84 / 1.86 / 3.89 s | 0.63 / 0.90 / 1.06 s |
  | Flop iterations, mean | 112 | 49 |
  | Turn decision p50 / p95 / max | 2.35 / 7.64 / 8.19 s | 2.52 / 6.27 / 6.36 s |
  | River decision p95 | 0.11 s | 0.09 s |
  | Peak memory | 1.08 GB | 1.33 GB |

- **V against S** (V is `search-b`, duplicate, shared randomness): V +2.68 ± 4.33 bb/100 on
  all-in equity, +0.03 ± 3.34 on AIVAT (SE ratio 0.77); no illegal actions, no unexplained
  decisions.

What it found before money is spent:

1. **The data job was silent** in Stage 1's log for its two hours: `stage1.py` held the
   engine's progress lines until the command ended. Fixed: they go to the log as they come
   (`tools/valuenet/tests/test_gate.py`, a stand-in engine that waits for its line to arrive).
2. **V's flop solves need more iterations**: 112 on average against S's 49 to the same target,
   so V's flop p95 is about twice S's. Inside the bound here; O2 at 200 big blinds reads it.
3. **The best-response walks' cost** was set against a solve's 1,000 iterations
   (`runs/phase9/README.md`, section 11, item 24), but the solves stop at about 61. Measured on
   the same 480 turn solves (the same seeds, the labels off then on, 4 threads): 676.6 s
   without, 688.2 s with, 1.7% more; by shard +0.9% ± 2.2%, within the timing's noise. The
   solves themselves were identical (iterations and exploitability). Item 24 now says so
   (`dryrun/results/best_response_timing.json`).
4. **`search match` prints nothing until it ends** (2 h 39 min here). Stage 2's jobs aren't
   built yet (`runs/phase9/README.md`, section 11, item 23); they should play in chunks with a
   file and a line each, as Phase 7's job did (`search/src/plan_job.rs`).

`mac_bench.sh` (V's bench for Kevin's Mac) was tried here with 5 hands on the 20bb blueprint:
it builds both untrained F networks (S 3.5M parameters, M 10.7M), benches each and writes its
summary, so it is ready for the Mac at 200 big blinds, where its figures count.

## Phase 9: Stage 1 wired to tools/cloud, and its rehearsal (1 Dec 2026)

Manager Fred asked on 1 Dec 2026 for Stage 1 to be ready to launch on the 64-CPU slot after the
Phase 8 gate's part 2, from main and without F0 (PR #82), at $0. Nothing was launched on Google
Cloud and nothing was spent. Since the dry run (ae8ddd5) main changed only `tools/cloud` (PR
#83), not the engine or `tools/valuenet`; this change adds the path from `tools/cloud` to Stage
1, and the rehearsal below runs that path with the real engine and the real supervisor.

**What was built.** Stage 1 was one command for a machine of ours (`python -m tools.valuenet
stage1`). The rented machine runs a trainer under `tools/cloud`'s contract instead: exit 0 when
done and 75 when stopped, a progress line now and then, and files uploaded as artifacts and put
back on a new machine after a Spot preemption.

- `tools/valuenet/job.py` is that trainer (`TRAINER_PYTHON_MODULE=tools.valuenet.job`). One
  folder holds everything (WORK and OUT are the checkpoint folder), so every file Stage 1 needs
  again is a top-level artifact. A new machine gets the data job's finished files and every
  result back; it makes the arrays (`arrays/`) and O1's scratch (`o1/`) again, and the leaf
  table from Phase 7's 34 parts (`REUSE_ARTIFACTS`). The progress counts Stage 1's ten steps.
  On SIGTERM, an engine command that is running gets it (the data job saves its unit and exits
  75); Python's training stops at once, and that network is trained again on the next machine.
  Exit 2 if the folder holds another plan's data job or the engine is missing.
- Every file Stage 1 writes is written whole under another name and then renamed, so an upload
  never takes half a file.
- O1's two files are in the results folder itself (`o1.json`, `o1.jsonl`), where `gate.py` now
  reads them.
- The trainer's epoch lines go to the log. Stage 1 trained with `--quiet`, so F's training would
  have gone hours without a line.
- `runs/phase9/cloud-stage1.env.example` (the settings, `BUDGET_USD=30`) and
  `runs/phase9/LAUNCH_STAGE1.md` (the brief for Kevin's Mac).
- `tools/valuenet/tests/test_job.py`, with a stand-in engine (`fake_search.py`): the job in one
  folder, SIGTERM in the data job and in Python's training, SIGTERMs repeated while it stops,
  the refusals, the settings example against `phase9.json` and `tools/cloud`'s checks, and three
  machines in turn under the real supervisor.

**A bug found before money is spent.** A Spot preemption sends SIGTERM to every process, and
the supervisor sends its own to the trainer, so the job gets two. When the second came after
the step had ended, during Python's shutdown (which puts the default handler back), it killed
the job with signal 15 instead of exit 75, and the supervisor counts that as a crash (3 are
allowed). Fixed: only the first SIGTERM stops anything, one after the end changes nothing, and
the job ignores SIGTERM once it has its exit code.
`test_more_sigterms_while_it_stops_change_nothing` (a SIGTERM every 2 ms) failed 3 times of 3
without the fix.

**The rehearsal** (`runs/phase9/stage1_rehearsal.py`, 4 threads): the real supervisor with a
local folder as the bucket, the real engine, the dry run's 20bb blueprint (64M iterations) and
`phase9.json` with its sizes cut down (leaf tables from 200,000 deals, 12 harvest deals, 18
random states and 32 harvested ones solved, 4 noise solves, networks of 32 to 128 units, 20
epochs; seeds 5201 to 5261, used by nothing else). Step 0 builds the leaf table parts and puts
them in the bucket as `hu-phase7-512m`'s. Machine 1 gets SIGTERM to every process once its
first shard of solves is in the bucket; machine 2 starts on an empty disk and gets it again
once T is trained; machine 3 starts on an empty disk and finishes.

Its results on the final code (1 Dec 2026, `all checks passed`, 300 s in all; a first run, with
machine 1 on the code before the epoch lines, passed the same checks: parts 35.1 s, the first
shard 86.4 s, stops 0.4 and 0.9 s, resume 1.0 s, 305 s in all):

| | |
| --- | --- |
| Step 0: 5 leaf table parts built and put in the bucket | 31.3 s |
| Machine 1: the table put together from the parts, the first shard of solves in the bucket | 88.0 s |
| Machine 1: SIGTERM to every process; the job exits 75 in the solves | supervisor done 0.4 s later; 17 files in the bucket |
| Machine 2 (empty disk): the data job resumes | 0.9 s after the supervisor starts; the harvest and the shard kept |
| Machine 2: the data job finishes, T is trained; SIGTERM before F; exit 75 | supervisor done 0.8 s later |
| Machine 3 (empty disk): no data job, no T; the arrays again, F, O1, the report | `done`, exit 0 |
| The bucket | 52 results (20.2 MB); no part, table file or array |
| `gate.py 1` on the bucket's files | agrees with every decision |
| The trainer's peak memory | 349 MB |

The epoch lines reach the trainer's log in the bucket (40 on machine 3: F in two sizes, 20
epochs each). No part was built on any machine. T kept L and F kept M; O1 read z +4.27 and
"stop the value-network line".

What it shows: the job resumes from what the bucket holds (no part built, no unit or network
done twice), stops within a second of SIGTERM, uploads every result and nothing else, and its
decisions agree with `gate.py`. O1's reading here means nothing (32 examples). What it doesn't
show: the full sizes' time and memory on 64 cores; the brief has the dry run's figures and
stops at 115 GB of memory.

## Phase 10: F0 built, the format and the rake (1 Dec 2026)

F0 of `runs/phase10/README.md` (section 5), with the manager's answers of 1 Dec 2026 ("F0
notes" there). Nothing was launched on Google Cloud and nothing was spent.

**What was built.** `engine/crates/format` (the table's format: cash with its rake, or a
tournament's payouts, levels and field; nothing plays tournaments yet). K1 and any rake through
`nlhe` (the rule, raked payouts, side pots), `abstract_game` (raked payoffs, antes, a tree
rebuilt at another rake), `blueprint` (the spec's `rake` and `ante`, recorded in the file; a
raked file refused at another rake unless asked), `lbr`, `subgame` (general-sum, NashConv),
`search` (the flop raked, raked leaf tables with a rake share per cell, the turn and river
through `subgame`) and `arena` (`--rake`, results net of rake, rake paid per seat, AIVAT under
rake; per-seat stacks: equal, per seat, or drawn per deal). The Python bindings take no rake
yet (F0 names none).

**Without a rake nothing changes**: hashes printed on the commit before (7999d95) pin strategy
files and specs (`blueprint`), LBR (`lbr`), solves and RESULTs (`subgame`), leaf tables, files
and hands played (`search`), each in its `tests/rake.rs`, and matches (`arena`,
`tests/unchanged.rs`); `nlhe` checks its plain payouts against a zero rake; and every existing
test passes unchanged.

**Section 3.2's check** (release build, 4 threads, the default stop of NashConv / 2 at 0.2% of
the pot): judged at a big blind of 10 chips of the spot, the largest NashConv / 2 is 0.191% of
the pot on the 30 river spots (target 0.5%) and 0.198% on the 10 turn spots (target 2%), raw
NashConv 0.383% and 0.395%; at 2 and 20 (reported) at most 0.200% and 0.199% (raw 0.400% and
0.398%). Every raked solve converged, in 16 to 194 iterations on the river and 63 to 173 on
the turn, about as many as without the rake. The table is in `engine/crates/subgame/README.md`.

**Memory at 200bb** (estimated from Phase 7's figures, not run): raked tables hold twice the
values (44.4 GB in f32, 22.2 GB in f16 at 16 lanes), so a raked search run would peak at about
62.5 to 69 GB in f32 and 40 to 47 GB in f16, against 40.3 GB measured unraked. f32 fits the 128
GB c4a-highcpu-64 and stays the default. `engine/crates/search/README.md`, "Rake".

**Independent review** (1 Dec 2026, nothing blocking; unraked play unchanged, every pin
reproduced on the base after a clean rebuild). Fixed on the same PR, each with a test that
fails without the fix:
- AIVAT raked an uncalled bet (a flop bet of 200 into 200 folded to: 80 against nlhe's 90 at an
  uncapped 5%); its raked values now take the rake from the called pot.
- Raked or anted strategy files are refused wherever they would play another game: the gate's
  LBR plays at the spec's rake and refuses an ante, the Python bindings refuse a raked file and
  another ante, `blueprint::check_ante` beside `check_rake` (`lbr`, `table-match`, `search`),
  and the search's plan and value data jobs, whose hands are unraked and unanted, refuse both
  (found after the review, the same gap).
- `search bench` and `search pair` refuse `--rake` (their hands are unraked).
- `solve::leaf_table_ip` has a test that fails if the rake is left out.
- Raw NashConv is reported beside NashConv / 2 in `subgame-solve`'s summary and in the
  search's solve records.

## Phase 10, F2: the opponent model and its store; M1, N1, M2(a) (1 Dec 2026)

Built by a worker session for Manager Fred, F2 of the approved Phase 10 plan
(`runs/phase10/README.md`, sections 1.2, 1.3, 1.5 and 1.8): `engine/crates/oppmodel` (each
opponent as a tilt of σ* by situation class with partial pooling, the update after every hand
with hidden hands summed over, forgetting, a change detector, notes from fixed templates) and
`oppmodel::Store` (128-byte nodes, dense L0 to L4, L5 in a hash table, double-buffered
snapshots, a checksummed file). Local, $0. Rule 4: our blueprint against our own bots in our
own arena only. Details: `runs/phase10/f2/README.md`.

**M1 and N1 are provisional** (Manager Fred): stand-in bots (a Rust port of the simulator's
`bot_decide`, not F1's) and the 20bb blueprint as σ* and as B. Open: both again on F1's bots,
and with B.

| Check | Bar | Result |
| --- | --- | --- |
| M1, held-out bots (provisional) | log-loss 5% below σ* and below B0-like counts, z ≥ 2.5 | Pass: 39.9% below σ* (z 61.5), 7.6% below the counts (z 9.2), 350 sessions of 500 hands |
| M1, beside it | counts that also bin raise sizes | 9.5% worse (z -34.9), all in the small blind's opening size |
| N1 (provisional) | confident notes agree with the oracle in direction, precision ≥ 0.90 pooled | Pass: 0.960 pooled, 0.967 held-out (0.919 and 0.930 strict); recall 0.10 to 0.22; switcher 27% of switches noted within 40 hands, no change note elsewhere on it |
| M2(a), one thread | read p99 ≤ 1 µs, adjust ≤ 100 µs, update ≤ 5 ms, ≤ 3.8 / 7.4 MB | Pass, two runs: at most 198 ns, 53 µs, 4.4 ms (narrowly), 0.74 / 1.59 MB (six-max an estimate) |

**Where it departs from the plan** (confirmed by Manager Fred): each node keeps A = (I + τ²J)⁻¹
and b (exact Gaussian belief propagation on the class tree) instead of its own mean and
precision, which counted each hand once a level (1.8 times the error on the recovery test);
forgetting is exponential (half-life 1,000 hands), not a random walk; the change detector's
signals are chained so they are independent, with one declaration per change; M1's count
model is B0's three categories (B0 reads no sizes). Found and fixed on the way: bluffing and
trapping notes could quote shown hands that read the other way; such notes are now dropped,
as fold and aggression notes already were.

Manager Fred confirmed the four departures and that M1 is judged against B0's categories only
(`runs/phase10/README.md`, "F2 notes"). `oppmodel bench` now fails when an M2(a) bound is
exceeded, so F5 sees it at once.

**What it says.** The model predicts the bots far better than σ* and better than B0's
frequencies. The update is inside its bound with little room (the plan estimated under 2 ms);
grouping hands that share every bucket would cut it, when needed.

**Open.** (1) M1 and N1 again on F1's bots and with B. (2) The 9.5% gap to counts that also
bin raise sizes, all in the small blind's opening size: every bot opens to 3 or 4 big blinds,
the third of four menu sizes, and one size number can't single it out (the plan's risk 4).
The fix is a number per menu size at L1 and L2, a later build.

## A1: the release build profile (1 Dec 2026)

Item A1 of `docs/research/IDEAS.md`, approved by Kevin on 1 Dec 2026. Built and measured here
(this container: 4 vCPU, Intel Xeon at 2.1 GHz, 15 GB, rustc 1.97.0), at $0. Nothing was
launched on Google Cloud. B0, the gates and the rules are unchanged. Scripts and raw outputs:
`runs/a1_build/`.

**What changed.** `engine/Cargo.toml` gets a release profile, which every release build uses:
the cloud trainer (`tools/cloud/vm/startup.sh` builds on the machine with `cargo build
--release`), the app's `subgame-solve` and the Python module (`setup_mac.sh`), and `cargo test
--release` in CI:

```toml
[profile.release]
lto = "fat"
codegen-units = 1
```

No `target-cpu` is set anywhere (below, "CPU flags").

### Same play, bit for bit

Three builds of the same commit were compared: the default profile (**base**), the new profile
(**LTO**), and the new profile with `RUSTFLAGS="-C target-cpu=native"` (**LTO+native**, this
machine's AVX-512). Every output below is the same in all three, to the last bit or byte, once
the fields that are times are left out (`runs/a1_build/outputs.sh`, `outputs2.sh`,
`search.sh`):

| Output | Fixed seed or input | How compared |
| --- | --- | --- |
| `subgame`: the 40 answer-key spots, solved to 0.2% on 4 threads | the spots | a fingerprint of every bit of each answer (iterations, exploitability, values, trace, every probability): `examples/fingerprint.rs`, new here |
| `subgame-solve`: the 40 RESULT files | the spots | the files, `elapsed_s` and `created` left out |
| `subgame`: five search-like timing spots (`runs/phase9/measure`), to 2% on 4 threads | seeds 5, 6, 11 to 13 | fingerprints |
| `abstraction-build`: 10-bucket tables | seed 1 | sha256 of `river.abs`, `turn.abs`, `flop.abs` |
| `blueprint train`: 20bb, standard menu, 10 buckets, 3M iterations on 1 thread | seed 1 | sha256 of the checkpoint (every regret and sum); the strategy file's probabilities and header (`train_seconds` left out) |
| `blueprint lbr`: `fcpa14`, 2,000 hands against that file | seed 5 | the result line |
| `arena`: tag against tag-loose, random and raise (20,000 deals), six-max (5,000) | seeds 11, 12 | the JSON reports |
| `search leaf`: leaf tables of that blueprint, 2M deals, 16 lanes | seed 7 | sha256 of the table file |
| `search match`: search (both picking) against the blueprint, 40 deals | seed 7101 | the JSON report |

The strategy files themselves differ byte for byte, because their header records
`train_seconds` (a shorter number shifts every byte after it, and the file's checksum covers
the header); their probabilities and the rest of the header are identical, and so is the
checkpoint.

**Why it holds.** Rust never fuses, reorders or reassociates floating-point operations on its
own, at any optimization level or CPU target: LTO and `target-cpu` change inlining, code
layout and the instructions chosen, not the arithmetic. There is no CPU-dependent code
(`target_feature`, `is_x86_feature_detected`, `mul_add`) in the engine.

**The tests** pass with the new profile: `cargo test --release` in `engine/`, the golden runs
of `cfr/tests/golden.rs` and every pinned fingerprint and hash among them (the CI check runs
them on the pull request).

**On ARM too.** The engine cross-builds for `aarch64-unknown-linux-gnu` with the new profile,
generic and with `-C target-cpu=neoverse-v2` (the C4A's core); both binaries, run under qemu
(`QEMU_CPU=max`, which has SVE2), give the 40 answer-key fingerprints of the x86 builds, bit
for bit. So the profile, and that CPU flag, keep the cloud's play the same as here.

**Checked again on today's main.** After this branch was rebased onto main of 1 Dec 2026
(`df5aff4`, with Phase 10's rake), base and LTO give the same fingerprints on the 40
answer-key spots and on seven of the search's timing spots at its own settings (4 turn spots
to 2% on 4 threads, 3 river spots to 0.5% on 1 thread): 47 of 47.

### Speed

Six rounds on the otherwise idle machine, in ABBA order (base, LTO, LTO+native, LTO+native,
LTO, base). Each figure is the mean of a build's two rounds; "x" is how many times faster than
base. Every bench is in `runs/a1_build/speed.sh`; the raw lines are `results/speed.jsonl`
(`summary.py` prints the full table).

| What | Measure | base | LTO | LTO x | LTO+native x |
| --- | --- | ---: | ---: | ---: | ---: |
| `subgame`: the 40 answer-key spots to 0.2%, 4 threads (median of 3 solves each) | the 30 river spots, total ms | 105 | 69 | **1.52** | 1.22 |
| | the 10 turn spots, total ms | 2,399 | 2,072 | **1.16** | 1.15 |
| `subgame`: the search's turn spots (200bb, to 2%, 4 threads) | `turn_s1`, ms | 17,139 | 14,212 | **1.21** | 1.14 |
| | `turn_s2p` | 8,067 | 6,794 | **1.19** | 1.19 |
| | `turn_s4` | 6,839 | 5,501 | **1.24** | 1.13 |
| | `turn_s5` | 3,356 | 2,567 | **1.31** | 1.26 |
| `subgame`: the search's river spots (to 0.5%, 1 thread) | `river_s11`, `s12`, `s13`, ms | 207, 134, 55 | 148, 98, 38 | **1.40, 1.38, 1.45** | 1.13, 0.91, 1.13 |
| `blueprint bench` (200bb, rich menu, 200 buckets) | iterations a second, 1 thread | 3,665 | 4,060 | **1.11** | 1.08 |
| | 4 threads | 10,716 | 12,509 | **1.17** | 1.29 |
| `arena`: tag against tag-loose, 4 threads | hands a second, with AIVAT | 156,136 | 160,661 | **1.03** | 1.03 |
| | without AIVAT | 2,963,102 | 3,188,098 | **1.08** | 0.98 |
| `search bench`: the 20bb blueprint above, 60 hands, 4 threads | the whole bench, s | 85.0 | 71.8 | **1.18** | 1.12 |
| | flop solve p50, p95 | 617, 875 ms | 562, 804 ms | **1.10, 1.09** | 1.08, 1.12 |
| | turn solve p50, p95 | 2,833, 7,034 ms | 2,391, 5,938 ms | **1.18, 1.18** | 1.11, 1.12 |
| | river solve p50, p95 | 55, 88 ms | 38, 66 ms | **1.44, 1.34** | 1.30, 1.09 |

- **Every bench is faster with LTO**, and LTO's two rounds are both faster than base's two
  rounds on every line. The solvers gain most: river solves 1.4 to 1.5 times, turn solves
  1.16 to 1.31 times, the search's whole bench 1.18 times (its turn p95, the figure Phase
  8b's 10 s limit is about, 7.0 s to 5.9 s). Training gains 1.11 times on 1 thread; the arena
  little (its time is in the bots and AIVAT, not in the engine's loops).
- **Noise.** A build's two rounds agree within 6% on every line but three: the river spots
  (whole solves of 1 to 7 ms, up to 30% apart), and 4-thread training (base's first round,
  9,455 a second, was low: on the second rounds alone LTO is 1.06 times base, 12,643 against
  11,977).

### CPU flags

- **Not set.** `target-cpu` is not in `Cargo.toml` or a `.cargo/config.toml`. A flag there
  would apply to every build, the Python module's abi3 wheel included (one wheel for Python
  3.10 and later, `cp310-abi3`, which must run on any machine of its architecture), and a
  binary built with `native` on one machine can crash with an illegal instruction on another.
  The wheel builds with the new profile (`pip wheel ./engine/crates/py`, 71 s here) and
  imports.
- **x86 (measured here).** `-C target-cpu=native` (AVX-512 on this Xeon) is slower than
  plain LTO on 16 of the 20 lines, as much as 0.91 against 1.38 times base on `river_s12`,
  level on two (`turn_s2p`, the arena with AIVAT), and faster on two: 4-thread training (1.29
  against 1.17, the noisiest line) and the flop's p95 (1.12 against 1.09). Why was not looked
  into. So no flag on x86.
- **The cloud (C4A, Neoverse-V2).** Not measured: no ARM machine at $0. The build is safe
  (above: it builds, and plays bit for bit under qemu). The cloud builds the trainer on the
  machine itself, so `-C target-cpu=neoverse-v2` there would be safe for the trainer, but its
  gain is unknown. Next to x86, two reasons to expect little: `aarch64-unknown-linux-gnu`
  already assumes NEON (128-bit, as wide as the V2's SVE2 vectors), and it already uses the
  large-system atomics through outline calls (`+outline-atomics`). To find out, a bench pair
  inside the next cloud job (a few minutes on the machine already paid for): `blueprint
  bench` and `search bench` from two builds, with and without the flag, in ABBA order.
  `runs/a1_build/README.md` has the commands.
- **Kevin's Mac (M3).** Not measured. `aarch64-apple-darwin` already targets the Apple M1 by
  default, so `apple-m3` adds little that the code would use (rustc accepts the name). The
  Mac builds on itself (`setup_mac.sh`), so `RUSTFLAGS="-C target-cpu=native"` there is safe
  for `subgame-solve`, but not for a wheel meant for other Macs.

### Build times

The new profile makes builds longer, not play slower (`runs/a1_build/results/build_times.md`):

- **CI's Rust job** (`cargo test --release`, a 20-minute limit): on main before, 8 min 5 s
  and 11 min 7 s (building 1 min 50 s, the tests 6 to 9 min); on this branch, 15 min 19 s
  (building 5 min 57 s, the tests 9 min 21 s). Main's cache won't win it back: here, building
  the workspace's crates again with the dependencies already built takes 284 s, against
  292 s from nothing (the default profile: 101 s and 121 s). So expect 12 to 15 minutes a
  run, inside the limit with less room than before. The cache key now hashes
  `engine/Cargo.toml` as well as `Cargo.lock`, so main saves a cache built with the profile
  (without it, the old cache would keep hitting and every crate would be built every run).
- **CI's Python job**: building the engine (the module, `subgame-solve`, `valuenet`) takes
  62 to 63 s against 43 to 59 s; the tests took 14.5 to 15 minutes, within main's 13.5 to
  21.
- **Not done: thin LTO for CI.** IDEAS.md said thin LTO would be enough for CI. CI still
  fits its limit with fat LTO, and with thin LTO it would test other binaries than the ones
  that play (the same play by construction, but not by test), so that is left to Kevin, as
  is raising the limit, if the job comes close to it.

## A3: faster subgame solves (1 Dec 2026)

Item A3 of `docs/research/IDEAS.md`, approved by Kevin on 1 Dec 2026, with one condition:
anything given up (play that changes, strength, memory, accuracy, a looser test) goes to
Manager Fred before it is applied. Three switches of `subgame`, the solver behind the
search's turn and river decisions, each off by default and each in its own pull request: (b)
the update rule, (a) f32 storage, (c) warm starts. Built and measured here (this container:
4 vCPU, Intel Xeon at 2.1 GHz), at $0. No default changes; B0, the gates and the rules are
unchanged. Scripts and raw outputs: `runs/a3_solver/`.

**How it was measured.** A build of main and a build with all three parts, both with A1's
release profile. Two sets of spots:

- the 40 answer-key spots (30 rivers, 10 turns) to 0.2% of the pot, 4 threads, the median of
  3 solves each;
- the search's timing spots at the search's own settings (`search::Settings`): 4 turn spots
  (200bb, random ranges, `runs/phase9/measure`) to 2% with 300 iterations at most on 4
  threads, and 3 river spots to 0.5% with 1,000 at most on 1 thread.

Speed in ABBA order, two rounds (main, every rule with f64 and f32, the same again, main);
"x" is how many times faster than main. Accuracy: the exact exploitability of every answer
(NashConv is twice it here: two players, zero-sum), and the answer-key gate (every EV within
0.5% of the pot of TexasSolver's, exploitability under 0.5%: `tests/answer_keys.rs`), now run
for every rule and storage.

### (b) The update rule

`SolveConfig::method` (`--method` in `subgame-solve` and the search) picks one of four rules,
all with players updated in turn and the average strategy returned (`subgame/README.md`,
"Update rules"):

| Name | Rule | alpha | beta | gamma | Floored | Predictive |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `dcfr` (default) | Discounted CFR, as before | 1.5 | 0 | 2 | no | no |
| `dcfr+` | DCFR+ (AutoCFR, 2022) | 1.5 | | 4 | yes | no |
| `pcfr+` | Predictive CFR+ (2021) | none | | 2 | yes | yes |
| `pdcfr+` | PDCFR+ (2024) | 2.3 | | 5 | yes | yes |

The default gives main's answers bit for bit: the fingerprints of all 47 solves (40 answer
keys, 7 timing spots) are main's, in both rounds (94 of 94), and again (47 of 47) after the
branches were rebased onto main of 1 Dec 2026 (`df5aff4`, with Phase 10's rake). The times
here were measured against main before that rebase (`7b58d85`).

Iterations to the target, the average checked after every iteration (`--exact`), and the time
with f64 storage, against main:

| Spots | DCFR iterations | DCFR+ | PCFR+ | PDCFR+ | Time: DCFR+ | PCFR+ | PDCFR+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 30 answer-key rivers, 0.2% | 2,028 | 0.80 | 1.68 | 1.43 | **1.29** | 0.64 | 0.74 |
| 10 answer-key turns, 0.2% | 1,001 | 0.97 | 1.96 | 1.70 | **1.08** | 0.55 | 0.62 |
| the search's 4 turn spots, 2% | 322 | 0.92 | 1.94 | 1.65 | **1.15** | 0.56 | 0.65 |
| the search's 3 river spots, 0.5% | 355 | 0.91 | 2.08 | 1.64 | **1.20** | 0.56 | 0.68 |

(Iterations as a share of DCFR's; time as x main, which includes the layout of (a), 1.00 to
1.06 by itself.) Every solve of every rule reached its target. Every rule passes the
answer-key gate on all 40 spots and gives the same turn answer on 1 thread and on 4 (`t05`,
30 iterations): `tests/answer_keys.rs`.

- **DCFR+ is the faster rule here**: 3 to 20% fewer iterations, 1.08 to 1.29 times main.
  IDEAS.md guessed 1.2 to 2 times fewer iterations; this is 1.03 to 1.25 times, at or
  under the low end, as it warned (our targets are loose, where DCFR is already good).
- **PCFR+ and PDCFR+ are slower**: 1.4 to 2.1 times DCFR's iterations at these targets,
  and each iteration costs more (the prediction is one more array to read and write). The
  papers' gains are at tight targets. Not proposed.
- **DCFR+ changes play**: other strategies at the same exploitability. It stays off until it
  passes Kevin's no-worse bar on the cloud: the plan is under (a), "The no-worse check".

### (a) f32 storage, and the layout under it

**The layout (not a switch).** Each decision node's regrets, strategy sums and predictions,
and the walk's strategies and action values, are now laid out `[action][combo]` instead of
`[combo][action]`, so the loops over a node's combos run over contiguous memory and the
compiler can vectorize them. The additions are the same in the same order: the answers are
main's bit for bit (the 94 fingerprints of (b)). Speed alone: 1.06 times main on the
answer-key rivers, 1.02 on the turns, 1.03 on the search's turns, 1.00 on its rivers. No
hand-written SIMD: `std::simd` is not stable Rust, and intrinsics would mean one code path
for x86 and another for the Mac's and the cloud's ARM.

**The switch.** `SolveConfig::precision` (`--precision f32` in `subgame-solve` and the
search) stores the regrets, strategy sums and predictions as f32: read into f64, computed in
f64, rounded once when written back. The exploitability check and everything else stay f64.

| Spots | Iterations, f64 | f32 | Time, x main: DCFR f32 | DCFR+ f64 | DCFR+ f32 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30 answer-key rivers, 0.2% | 2,123 | 2,125 | 1.11 | 1.29 | **1.33** |
| 10 answer-key turns, 0.2% | 1,060 | 1,039 | 1.11 | 1.08 | **1.12** |
| the search's 4 turn spots, 2% | 344 | 344 | 1.15 | 1.15 | **1.23** |
| the search's 3 river spots, 0.5% | 388 | 373 | 1.05 | 1.20 | **1.20** |

(Iterations as the solver runs them, DCFR. Time: the mean of two ABBA rounds.)

- **f32 is 1.05 to 1.15 times faster than main** with DCFR (1.03 to 1.12 over the f64 layout),
  in about the same iterations, every solve at its target. With DCFR+ it is the fastest pair:
  1.12 to 1.33 times main, 1.23 on the search's turn spots. IDEAS.md guessed 1.3 to 2 times
  on turn solves; it is less. Only the stored numbers are f32: the arithmetic, and so the
  width of the vectors, stays f64.
- **Accuracy.** f32 passes the answer-key gate on all 40 spots with DCFR and DCFR+, and gives
  the same turn answer on 1 thread and on 4 (`t05`, `tests/answer_keys.rs`). The largest NashConv of an f32 solve with DCFR or DCFR+ is
  0.398% of the pot on the answer keys (the target, 0.2% exploitability, is 0.4% NashConv).
- **Memory.** The peak memory of one solve of a search turn spot on 4 threads, the whole
  process (`examples/methods`, DCFR, `runs/a3_solver/memory.sh`): `turn_s1` 476 MB with
  f64, 328 MB with f32 (0.69); `turn_s2p` 270 and 188 MB (0.70). A small answer-key turn
  (`t10`) is 14 and 13 MB. The stored arrays are most of a big solve's memory.
- **It changes play** (the answers move by f32's rounding, so later decisions differ a
  little). Off until the no-worse check below passes.

### The no-worse check on the cloud (proposed 1 Dec 2026, not run; cost corrected the same day)

Nothing below is launched without Kevin's go-ahead and cap. Written for Manager Fred.

**What is judged.** The switches that change play (A3(b)'s update rule, A3(a)'s f32 storage)
give the same exploitability targets here, but not the same strategies, so the search agent
that uses them plays differently. Kevin's no-worse bar (CLAUDE.md, 29 Nov 2026) decides
whether one may become the default: a change that only saves time must not lose more than
2.0 bb/100 at 2.5 SE, LBR must not win more against it, and both must repeat on fresh seeds.
The layout is not judged: the same answers bit for bit (the 94 fingerprints above).

**The candidate.** C's turn and river solves use DCFR+ (`dcfr+`) with f32 storage, the
fastest pair here: 1.23 times main on the search's turn spots, 1.20 on its river spots, 1.12
and 1.33 on the answer-key turns and rivers (above). PCFR+ and PDCFR+ are slower at the
search's targets and are not proposed. One candidate, not one per switch, to keep the cost
down: if it passes, the pair can become the default; if it fails, each is checked alone at
the same price.

**The design** is PR #60's Part B (the f16 check), with side B's settings changed:

- **The agents**: C is the gate agent (Phase 7, 512M-iteration 200bb blueprint, 16 lanes)
  with `--b-method dcfr+ --b-precision f32` (its turn and river solves); G is the gate agent.
  C plays G heads-up on duplicate deals with shared randomness, scored on all-in equity and
  read on AIVAT as the gate was (the plain figure when AIVAT is missing; both reported).
- **The size**: a pilot of 2,000 deals on seed 6901 gives the sd a deal. N = (3.34 x sd /
  2.0)^2 deals, rounded up to a multiple of 2,000, from 4,000 to 30,000. Chunks of 2,000,
  chunk k on seed 6910 + k.
- **It passes if x - 2.5 SE > -2.0 bb/100**, then must repeat on fresh seeds (chunk k on
  6950 + k).
- **LBR**: `fcpa14` and `b56_14` against C, 10 x 1,000 hands each on the gate run's LBR
  seeds (7301 to 7310, 7401 to 7410), paired with the gate run's LBR against the gate agent.
  C fails if LBR wins more against it at z +2.5 or more on either setting.
- **Timing**: C's bench on seed 7581, next to the gate run's: the turn's decision p50, p95 and
  max (the number Phase 8b's 10 s limit cares about), and one chunk of C against the
  blueprint (seed 6991) for its memory alone.
- **Seeds**: 6901, 6911 to 6925, 6951 to 6965 and 6991 appear nowhere in the repo's code,
  configs or plans on main (checked 1 Dec 2026, and on the eleven open pull requests' branches).

**What it needs first ($0, here)**: a general `no_worse` step in the checks job
(`tools/slumbot/job.py`). It is built and tested in PR #106, with this check pre-registered
there as a slot (`runs/a3_solver/no_worse_slot.json`).

**Cost, corrected the same day.** The first estimate here (N of 4,000 to 8,000 deals, $5.7
to $10.4, cap $12) used PR #60's sd of 21 bb/100 a deal, a 20bb figure, and is withdrawn.
The Phase 7 checks run measured this design at 200bb, on f16 ("Phase 7: the bundled checks
run, the result"):

- f16's pilot: sd 296 a deal on AIVAT, so N = (3.34 x 296 / 2.0)^2, about 245,000 deals.
  Its 9 chunks (18,000 deals): sd 193, about 104,000 deals. Nothing suggests C's sd is
  smaller: any change of strategy makes the two searchers' actions part ways.
- So N is the 30,000-deal cap. There the SE is about 193 / sqrt(30,000) = 1.1 bb/100, and C
  passes only if it measures above 2.5 x 1.1 - 2.0 = +0.8.
- If C is exactly as good as G, it passes the match about 24% of the time, and the match and
  its repeat about 6%. If C is truly +1 bb/100 better, it passes the match about 58% of the
  time.
- Times, from that run: a chunk of 2,000 deals took 0.59 h, the pilot 0.69 h, and the
  reproduction (which the job always plays first, and which the first estimate left out)
  0.32 h. The run cost $25.64 for 14.8 h, so $1.73 an hour all in.
- Total: fixed parts about 3.3 h, the match 8.8 h. That is about 12 h and $21 without the
  repeat, and 21 h and $36 with it.
- A check with 80% power if C is as good as G needs N = (3.34 x 193 / 2.0)^2, about 104,000
  deals for each match: about 30 h each, over $100 with the repeat.

Not proposed as planned. Options for Kevin, through Manager Fred:
1. Keep DCFR+ and f32 as off switches and run nothing ($0).
2. The 30,000-deal run (about $21 to $36), which most likely ends "not shown not worse".
3. C as a slot of a later run that plays many deals anyway.

The A1 bench pair for `target-cpu=neoverse-v2` (a few minutes) fits in any cloud job.

### The no-worse step in the checks job (1 Dec 2026)

Built here at $0, nothing run on the cloud. `tools/slumbot/job.py` has a general `no_worse` step:
PR #60's Part B design (the f16 check) for any options, one check a name (`no_worse.NAME`),
its files named after it (`bench-NAME.json`, `match-NAME-01.json`, `check-NAME.json`, ...).
H is the gate agent with the check's options. H's bench must show what the options ask for
(`bench.expect`): `search` ignores an option it doesn't know, so a build without them can't
pass. H's bench times are put beside the gate agent's bench when the layout check played it.
`slumbot_gate.py` reads each check again from the raw files. Tests: `tools/slumbot/tests/`
(a check that passes, one that loses, one that LBR beats more, one on a build that ignores
`--precision`, names that would clash with another step's files).

A3's check is pre-registered in `runs/a3_solver/no_worse_slot.json`:
- H is the gate agent with `--method dcfr+ --precision f32`. H's bench is the layout
  check's (200 hands, seed 7581, 4 threads) and must say `method.family` `dcfr+` and
  `precision` `f32`.
- The pilot is 2,000 deals on seed 6901. Then N = (3.34 x sd / 2.0)^2 deals, 4,000 to 30,000
  in steps of 2,000: chunk k on 6910 + k, the repeat's on 6950 + k.
- LBR `fcpa14` and `b56_14`: 10 runs of 1,000 hands on the gate run's seeds, paired with
  its LBR against the gate agent.
- One chunk against the blueprint (seed 6991), for memory.
- The bar is Kevin's no-worse bar. No plan, config or code in the repo uses a 69xx seed.

**A regression fixed on the way** (merged on its own as #107). The layout check compares a bench with the gate run's
and leaves out the fields the gate run's bench lacks (PR #60's three). #102 added `method`
to the bench, and #103 adds `precision`. Neither was left out, so the next checks run's
layout check would have stopped the job ("this build doesn't play as the gate run did").
Both are left out now when the gate run's bench lacks them, and are compared when it has
them. The fake engine reports them, so the tests fail without the fix (6 of them).

**Not run.** At 200bb, Part B's size runs this check to the 30,000-deal cap, with
little chance to pass (above, "The no-worse check on the cloud"). Whether to run it is
Kevin's call.

### (c) Warm starts

**What was built.** `cfr::solve_warm` starts a solve from a strategy σ (`WarmStart`) instead
of from nothing. `WarmStart::mapped` carries a solve's strategy over to another game on the
same board, node by node (the same actions) and combo by combo; nodes below an action the
earlier solve didn't have start from nothing. That is the search's case: it solves a round
again when an opponent bets a size its tree doesn't have. Three ways to set the regrets, from
σ's instantaneous regrets `r` against itself:

- **strategy** (the default): regret matching plays σ (`λ T ρ σ` on σ's actions, `ρ` the
  combo's `sum |r|`; `T r` on the others), the average and the count start from nothing;
- **Brown and Sandholm (2016)**: `T r`, the average already holding `T` iterations of σ and
  the count starting at `T` (`--regrets values --average --count`);
- **transfer**: the earlier solve's own regrets, times a scale ("from the earlier solve's
  regrets, scaled down", IDEAS.md).

`T` is how many iterations σ counts for: 4, 8 or 16, or `prev` (the earlier solve's own
count). Every solve below reached the same target as the cold one, and a warm start passes
the answer-key gate on all 40 spots (`tests/answer_keys.rs`).

**Measured.** Iterations and time (the solve and the carrying over), summed over the spots,
against a cold solve of the same spot (the best `T` of each way; all in `runs/a3_solver/`):

| Case | Spots | strategy | Brown and Sandholm | transfer |
| --- | --- | --- | --- | --- |
| IP's first sizes changed, the answer keys to 0.2% | rivers | 0.84 it, **0.90** time (`T` 4) | 1.43, 1.43 (`T` 8) | 1.05, 1.12 (scale 0.1) |
| | turns | 1.09, 1.18 (`T` 4) | 1.38, 1.47 | 1.05, 1.13 |
| An IP bet of 0.4 pot added, the answer keys to 0.2% | rivers | 0.80, **0.88** (`T` 16) | 1.48, 1.48 | 0.86, 0.89 (scale 1) |
| | turns | 0.99, 1.05 (`T` 16) | 1.47, 1.55 | 1.02, 1.09 (scale 0.1) |
| The same on the search's turn spots, to 2% | turns | 0.85, **0.93** (`T` 16) | | 0.90, 1.03 (scale 1) |

- **Brown and Sandholm's form is slower everywhere**, 1.4 to 6.6 times the iterations,
  probably because the average starts as `T` iterations of a strategy for another game,
  which the `t^2` weights of Discounted CFR take long to outweigh.
- **The other forms save at most 12% of the time** (rivers), and nothing on the answer-key
  turns. The search's turn spots save 7% at `T` 16 and lose 4% at `T` 4, one solve each:
  inside the noise of a single round.
- **The search would use it on a share of its solves.** It solves a round again only after
  an opponent's action off its menu: never in Phase 7's bench against the blueprint
  (`runs/phase7/results/bench.json`), and on 24% of the turn solves and 16% of the river
  solves in the LBR runs against the gate agent of 29 Nov (`runs/phase7_slumbot/results/
  checks/lbr-gate-*.json`). So even a 10% saving on those is roughly 2% of all the turn
  and river solving.
- **A warm start from the blueprint was not built.** The blueprint's strategy is on its
  buckets and its own menu, so it would have to be carried to every combo and size first,
  and the closer start, the solve before on the same spot, already gives little.

So the warm start is not wired into the search. The code stays as a switch, off unless a
`WarmStart` is given, for tighter targets where it may pay; or the pull request can be closed
if Kevin prefers less code. Nothing here changes play.

## Variance: fewer hands for the same SE (1 Dec 2026)

Brief from Manager Fred, approved by Kevin at $0 on 1 Dec 2026: make paired comparisons need
fewer hands for the same SE, never biasing a result, in three steps: why six-max AIVAT
disagreed with the plain figure in the Phase 8 gate, part 1; what each tool cuts, heads-up and
six-max, and the cheapest combination; a pre-registered validation, its local part run here.
Everything ran on this 4-thread session, offline and at $0, on our own agents (rule 4). No
gate, test or past result was changed. Write-up, scripts and raw results:
`runs/variance/README.md`.

**Built.** The arena can save every hand of one agent (`arena::run_match_rows`, `--rows` in
`arena` and `blueprint table-match`): real chips, main, AIVAT and AIVAT's corrections by kind
(the deal, the flop, turn and river, the agent's own actions and the others', before and after
the flop). Reports gain AIVAT minus the real chips with its SE (`minus_actual`).
`tools/variance.py` reads the rows and gives every estimator's SE, the checks, and
cross-fitted control variates. `blueprint/examples/six_max_lab.rs` trains small table
blueprints on the real betting trees (9 buckets a street) in minutes, for local checks. Tests:
`arena/tests/rows.rs`, `app/tests/test_variance.py`, and a slow one
(`six_max_aivat_has_no_bias_on_table_blueprints_at_scale`, 2.3 minutes on 4 threads, nightly;
passes).

**1. Why AIVAT disagreed: chance.** The agreement check (256M among five 64M, 50,000 deals)
gave AIVAT minus main -2.33 ± 1.10 (z -2.11) on a 2 SE bar.

- The code was read for what could differ from heads-up (dead cards, side pots, the cached
  showdowns, the preflop boards, the agents' chances, the deal's correction): nothing biased.
- The same lineup on G2's two seeds (96,000 deals each) gave +0.33 ± 0.80 and +0.46 ± 0.79; the
  three pooled -0.17 ± 0.50.
- All 11 gate matches: z mean square 0.90 (P 0.54), pooled -0.22 ± 0.26: the SEs are right.
- Two checks at 2 SE fail an unbiased AIVAT 8.9% of the time, and could only see a bias of
  about 2 bb/100.
- At 20 times the check's size, on the lab blueprints (the validation below), six-max
  agreement pooled +0.13 ± 0.15 over four matches of 1,000,000 deals.

Nothing in the code needed fixing; the fix is a stronger check (below).

**2. What each tool cuts** (hands at equal SE; real files from the gates' reports, the rest
from the lab rows):

| Tool | Six-max | Heads-up |
| --- | --- | --- |
| Duplicate deals, real chips, over plain play | 0.67 | 0.59 |
| All-in equity (duplicate to main) | 0.66 | 0.92 |
| AIVAT over main | 0.48 (0.43 to 0.55) | 0.48 (0.34 to 0.63) |
| Shared randomness on top (lab) | 0.70 | 0.80 |
| Control variates over AIVAT (lab) | 0.92 to 0.96 | 0.87 to 0.88 |
| Seat rotation | none measurable (under 0.4% of the variance between seats) | none measurable (0.01% or less) |

Proposal: gates read AIVAT on duplicate play with shared randomness, main beside it (six-max
only once both parts of the validation pass; heads-up shared randomness is Kevin's call). Neither
costs a hand or a second (AIVAT is already scored in every match). A six-max gate at an edge of
3 bb/100 goes from 480,000 hands on main (80,000 deals) to about 161,000 (27,000 deals);
heads-up, already on AIVAT, from 680,000 hands to about 544,000. Control variates (4% to 8%
six-max, 12% to 13% heads-up) are not worth a validation of their own yet; the lever left is
AIVAT's value function (the agents' own values in place of check-downs), a project of its own.

**3. The validation, pre-registered** in commit 3fe7626 before any of its matches: identical
and agreement checks at 3 SE, the SEs checked over batches against chi-squared, repeats on
fresh seeds, shared randomness off and on, and on the real files a bias bound of 0.3 bb/100.

**The local part passes** (`runs/variance/validation/result.md`): 12 matches on the lab
blueprints (seeds 9501 to 9533; six-max 500,000 or 1,000,000 deals, heads-up 1,000,000), 0
rules failed.

- AIVAT minus main within 3 SE in every match (largest |z| 2.39), and AIVAT minus the real
  chips (largest 1.79).
- Batch z mean squares 0.67 to 1.45 (mean 1.01; band 0.45 to 1.84). The over-dispersion seen
  in 2 of the 8 exploratory matches did not recur.
- Pooled AIVAT minus main: six-max agreement +0.13 ± 0.15, heads-up agreement -0.58 ± 0.53;
  identical agents -0.27 ± 0.30 and -1.16 ± 0.82.
- The cuts held on fresh seeds: AIVAT's SE 0.63 to 0.69 of main's; shared randomness 0.69 of the
  hands six-max, 0.82 heads-up.
- About 45 minutes on 4 threads.

**The cloud part, not run** (waits for approval and a cap): on the Phase 8 files, 4 checks of
10 matches and their repeats, 42M deals; about 50 minutes on one c4a-highcpu-64 Spot machine,
about $1.30, cap $3 suggested. If both parts pass, six-max gates may read AIVAT for this
trainer's blueprint files, with shared randomness off or on. Ready to launch, not launched:
`tools/variance_cloud/job.py` plays the 80 matches under tools/cloud and judges the rules from
the reports alone (pooling each match's deals, mean and SE gives the deal-by-deal figures
exactly, checked against the local part's rows); `cloud.json`, `cloud-validation.env.example`
($3) and Kevin's brief, `LAUNCH_CLOUD.md`, in `docs/research/runs/variance/`.

## Phase 9: Stage 1's harvest on 8 of 64 threads, a correction (2 Dec 2026)

Stage 1 (`p9-data`) was launched at 21:13 UTC on 1 Dec 2026. Its leaf table parts were reused
(34 of 34, the table put together in 97 s). Its harvest then took 13 to 15 minutes a 250-deal
chunk, about 13.7 on average: 5.5 h for the 24 chunks where the plan and the brief said 0.8 h.
Manager Fred asked for the cause at $0; the run was not touched.

**The cause.** The arena plays a match in fixed blocks of 32 deals, so that its sums don't
depend on the number of threads, and runs the blocks side by side, one block a thread. While it
harvests, S searches on one thread (`flop_parallel` off, so a chunk is the same bytes on any
machine), so a 250-deal chunk (8 blocks) kept at most 8 of 64 threads busy. The plan's 0.6 s a
deal came from Phase 7's match, whose flop solves spread over the idle threads. The pace fits:
13.7 min x 8 threads / 250 deals is 26 core-seconds a deal, against Phase 7's 0.57 s x 64 = 36
with the parallel solves' overhead. Nothing harvested is wrong; it was only slow. Measured here
on 4 threads (the small blueprint, the rehearsal's tables): one chunk of 64 deals (2 blocks) in
147 s with 1.83 cores busy, and of 128 deals (4 blocks) in 161 s with 3.63.

**A correction to the dry run** (above, "Phase 9: Stage 0 built, and the 20bb dry run"): its
harvest, "300 deals (4.8 s a deal)", was played in 50-deal chunks, 2 blocks each, so on 2 of
its 4 threads. The figure is right for that run, but it is not a harvest's speed on 4 threads,
and the dry run did not catch the problem: I didn't check the brief's 0.8 h against it.

**What follows for Stage 1** (reported to Fred, 2 Dec 2026): the solves are not affected (a
shard's 512 states are solved side by side on every thread). From launch, at $1.4846 an hour:
the harvest to about 02:45 UTC (5.5 h); central, at the plan's 40 core-seconds a solve, the data
job done about 10:20 UTC and the run about 12:35 UTC, 15.4 h and about $23; at 60 core-seconds a
solve and 3 h of training it reaches the $30 cap. Fred decided: let it run, no stop after the
harvest; the decision point is the data job's `done`, where Kevin may stop it if less than about
3.5 h of the cap is left (above about $24.5) and run the training under a small new cap. The
running Stage 1 keeps the engine it was launched with (a restart reads the bundle in the bucket).

**The fix** (2 Dec 2026, for the harvests to come): the arena's block is now a setting
(`MatchConfig::block`, 32 by default and left out of the JSON, so every other match is the same
to the bit: `arena/tests/unchanged.rs`), and a harvest chunk plays one deal a block
(`valuedata::HARVEST_BLOCK`), so it keeps every thread busy. Tests: another block plays every
hand the same, to the bit, and the figures within 1e-9, the same on 1 or 3 threads for each
block (`the_block_size_changes_no_hand_and_the_sums_only_in_the_last_bits`); a harvest chunk is
the same bytes in blocks of 1, 7 and 32 deals on 1, 2 and 3 threads
(`a_harvest_chunk_is_the_same_bytes_whatever_the_block_and_the_threads`). The old harvest test
played 20 deals, one block, so it never ran two deals at once; this one does. Measured here after
the fix, the same 64-deal chunk as above: 75 s with 3.68 of 4 cores busy (147 s and 1.83
before), the same 793 states. Each chunk still
ends with its slowest deals, so a 250-deal chunk of S should take about 3 to 6 minutes on 64
threads, not 1.7. Section 6 of `runs/phase9/README.md` has the new estimates: Stage 1+'s V
harvest 2.5 to 4 h (planned 2 h, about 8 times that without the fix), Stage 3's river harvest
about 0.1 to 0.2 h per 1,000 deals.

## A4: memory-mapped strategy files and leaf tables (1 Dec 2026)

Kevin approved `IDEAS.md` A4 on 1 Dec 2026, on one condition: any sacrifice (play that changes,
speed, accuracy) is reported to Manager Fred before it is applied. The goal: Mark 2 (heads-up
search on the 512M blueprint with its leaf tables) and Mark 3 (the six-max 1,024M blueprint)
on Kevin's 8 GB MacBook Air. $0: nothing launched, nothing downloaded. The details, the tables
and every output are in `runs/a4/README.md`; the code is PR #92.

**What was built.** The strategy file and the leaf tables can be memory-mapped instead of read
into memory (`blueprint::Load`; `--map on` on `lbr`, `table-match` and `search`, `?map=1` in
the Python bindings). Mapped, the numbers stay in the file and the system reads the pages a
decision needs. Opening checks exactly what loading checks (the XXH64 included, so the file is
read once at open), and mapped leaf tables are read where they lie, lane by lane, raked tables
with their rake's shares. Read stays the default everywhere: the cloud runs and both file
formats are unchanged.

**Measured** on stand-ins of the real files' size and layout (the real files are in the bucket):
the six-max file's game with made-up numbers (5.88 GB), a 200bb heads-up blueprint trained here
for 16M iterations (0.50 GB) with 16-lane tables widened from 7-lane tables of 100,000 deals
(22.2 GB). A cgroup memory cap stood in for the Mac's 8 GB (a stand-in only: macOS compresses
and swaps, and shares its memory with the system and the apps), with 4 and 2 GiB caps too.

- **The same play, bit for bit**, read and mapped, on main's binaries and this branch's: the
  six-max stand-in's 29,706 decisions (one fingerprint in all 10 runs, every cap, cold and
  warm), a 400-deal `table-match`, the heads-up blueprint's 15,658 decisions, LBR (the same
  +286.22 ± 277.56 bb/100 to the last digit), the Python bindings (4,121 decisions, 0 differ),
  the search agent through `search serve` (55 decisions at 7 lanes; 28 at 16 lanes, cold
  against warm), the f16 bench at 16 lanes against main's (every field but time and memory).
  The Rust tests check the same on small games, raked tables included.
- **Mark 3** (six-max), private memory 0.43 GiB mapped against 5.9 GiB read; read is killed by
  a 4 GiB cap, mapped plays under 2 GiB. Decisions p50 0.001 ms either way; cold, p95 0.03 to
  0.06 ms against 0.002 to 0.007 warm, the slowest a few ms read or mapped. Open 6.4 to 7.6 s
  mapped (the checksum), 10 to 16 s read.
- **Mark 2** (heads-up search, Phase 7's gate agent, 20 hands): read, the 22.2 GB allocation
  for the tables fails at once; mapped, 0.8 to 1.0 GiB of private memory and 0.23 GiB of
  mapped pages, under the 8 GiB cap and the 4 GiB one alike. Flop p50 about 1.1 s, turn about
  10 s, river about 0.2 s, cold and warm alike; open about 1.5 s.
- **Speed**: no cost shows above this machine's noise (the paired 7-lane runs: flop +3.8%
  mapped, but the river, which reads no table, +3.5% too and the turn -2.2%). PR #60 measured
  the lane-by-lane read at about 0.1% of a flop decision.

**For the decision (nothing applied).** Opening a mapped file still reads it whole once for the
checksum (6 to 8 s for the six-max file here); checking lazily or not at all would make
opening instant but play a damaged file instead of refusing it, so it is Kevin's call. Cold
decisions wait for the disk, which doesn't show next to the solves. `runs/a4/MAC.md` is the
brief that confirms all this on Kevin's Mac with the real files (about 28 GB of downloads,
a few dollars of egress, asked first).

## Phase 8b: six-max search, the plan (approved 1 Dec 2026)

Pre-registered in `runs/phase8b/README.md`, before anything is built or run; nothing spent.
Written by a worker session for Manager Fred. B0, the rules and every gate already set are
unchanged. Kevin approved the plan, the gate and the caps on 1 Dec 2026 (its section 7).

**The agent.** Mark 4 is Mark 3 (Phase 8's `six-lean` 100bb file, 1,024M or a longer one if
#96's check passes, a parameter of every build; promoted only if Phase 8's G4 passes, and G4
failed on 1 Dec 2026, so the cloud steps are on hold) with Pluribus's search after the flop: from the start of each round; in pots of two,
Phase 7's search as it is (new leaf tables for the 8,510 two-player turn starts, 21.8 GB); in
pots of three or more, a new Linear MCCFR solver over exact hands in the current round, leaves
on the multiway flop at the turn's card or right after the second raise with four
continuations a player valued by rollouts, turn and river to the end with search menus from a
ladder of at most 2,000 decision points; off-tree actions added and the round solved again;
unsafe. Preflop it plays Mark 3 (Pluribus's preflop rule built later, off). Hooks for Phase 10
(opponent models, payoffs, stacks, hand context, antes, NashConv), each a no-op by default.

**Measured here, for sizing**: subgame sizes by players and menu (`runs/phase8b/subgame_sizes.txt`):
a three-way flop to the second raise has 39 decision points with the search list, a six-way
one 750; three-way turns to the end 1,278 per river card with the second list, four-way 1,112
with the fourth, five-way none under 2,000.

**The gate**: G1, Mark 4 among five Mark 3 in six-max duplicate, z ≥ 2.5 on the plain figure (an
AIVAT fix may take over only by passing Phase 8's checks first), N for 80% power at 5 bb/100
from a 2,000-deal pilot, 20,000 to 60,000 deals, seeds 12100 + k; G2, Mark 4 minus Mark 3 in
the app's seat on the four held-out tables, z ≥ 2.5; G3, LBR6 (new, a six-max local best
response) winning less against Mark 4 than against Mark 3 (the paired estimate below 0, rule
1's words); each repeated on fresh seeds. Before
them: solver checks here (Q1 to Q6), and on the cloud a census, the iteration budgets by a
registered rule under the 10 s cap (else the fallback, two-player search only), the bench of
the limit and the pilot.

**The limit** (Kevin, 1 Dec 2026, replacing 15 s at p95): every decision at most 10 s of
wall-clock time on 16 threads, one at a time, a hard limit on the maximum. Every solve is
anytime and stops at a work cap calibrated in C1 to end it by 8 s (counted in work, so matches
still repeat exactly), with a clock guard at 8.5 s; a solve stopped before its minimum leaves
the decision to Mark 3, counted. Mark 4 is judged with the limit on, and each judged step
replays its 100 heaviest decisions on 16 threads: every one at most 10 s. No cap changes; the
sizing stays.

**Measured for the limit** (2 Dec 2026, here, S3's solver on 4 vCPU at 2.1 GHz; the plan's
2.3 and `runs/phase8b/river_rate.md`): on a three-way river at 100bb (R1, 300 decision points),
97,000 iterations a second on one thread; exact NashConv reaches 2% of the pot at about 6M
iterations with 200-hand ranges (two seeds) and 9.5M with 400. The batched solver as built
scales poorly (4 threads 2.0 times one at batches of 1,024, 1.2 times at 64; one thread applies
every batch). **The limit's cost**: multiway search meets P2's river rule in 10 s only if the
solver scales near-linearly on 16 threads (S3e, a $0 fix, comes first) and real ranges are
near 200 hands; turns and flops aren't measured yet. Otherwise Mark 4 is V1, two-player search
only, about +2 to +4 bb/100, with a 12% to 57% chance to pass G1 as sized for 5. S3e (PR
#112) then measured 78% efficiency on 4 threads (3.1 times one); 16 threads are unmeasured
until S7's cloud bench, so the 200-hand river fitting in 8 s on 16 threads is a hope, not a
measurement.

**Turns measured** (2 Dec 2026, `runs/phase8b/turn_rate.md`; the exact walk extended to the
turn and checked against the game deal by deal and a brute force): a three-way turn at 100bb
played to the end of the hand, river by exact hands, 200 hands a player. NashConv on T1 (1,776
decision points) is 207% of the pot at 1M iterations, 36% at 16.8M, 13.6% at 67M, falling by
0.61 a doubling (a second seed the same; 400 hands about 1.45 times as high); on T3 (258),
151%, 17%, 6.3%. One thread runs 24,175 iterations a second on T1 and 47,516 on T3, 4 threads
92% and 91% efficient (rivers 77% and 79%). Extrapolated: 5% needs about 275M iterations on T1
and 91M on T3, 2% about 1.0B and 318M; on 16 threads in 8 s that is 89 and 15 times too much.
In 8 s 16 threads reach about 117% (T1) and 40% (T3), against 1.27% on an R1 river and 0.33%
on R3 (each spot's 4-thread efficiency assumed at 16). **A multiway turn searched to the end of
the hand doesn't fit the 10 s limit on any rung**; the levers (V1; a leaf at the river's card
on three- and four-way turns; river sets shared across cards) are listed, their costs
unknown, for Kevin.

**Turns stopped at the river's card** (lever (2), 2 Dec 2026, `runs/phase8b/turn_limited.md`;
the exact walk of a depth-limited game, `exact_limited`, checked against a brute force and the
game's playouts): the same three-way turn, the subgame stopped at the river's card, each leaf
valued by four continuations (S3c) and rollouts through a stand-in table blueprint (three
players, 10 buckets, 20M iterations; Mark 3 isn't trained). NashConv in the depth-limited game
(the rollouts' expectation; **not NashConv in the game played to the end**): T1 (300 decision
points, 91 leaves) 12.2% of the pot at 1M iterations, 4.8% at 4.2M, 2.0% at 16.8M; T3 (42, 10)
5.4%, 2.5%, 1.6%, 1.1% at 16.8M. On a quiet machine one thread runs 6,547 iterations a second
on T1 and 10,017 on T3 (3.7 and 4.7 times slower than played to the end, for the rollouts), 4
threads 92% and 89% efficient. 5% takes 164 s (T1) and 33 s (T3) on 4 threads, 2% about 690 s
and 166 s. With each spot's 4-thread efficiency assumed: on 30 s of 28 threads (Kevin's
research benchmark of 2 Dec), 4.2% (T1) and 1.7% (T3), against 33% and 9.8% played to the end;
on 8 s of 16 threads, 16% and 5.1%. What the leaves cost in the full game is unmeasured;
four-way turns (T1 2,240 decision points, T3 184) aren't measured, the walk taking three
holders and the stand-in three seats. Lever (3) left unmeasured, as asked.

**Kevin's quality safeguards** (his rule of 1 Dec 2026, added as the plan's section 8 on 2 Dec):
the trade-offs with their estimated costs, the ones he hasn't decided going to him before C1
(the ladder's menus, the multiway flop's depth and rollouts, later rounds by buckets, the
smaller ones, and P2's weak rule for turns and flops: on a three-way river its rule (a) is met
at 262,144 iterations, where NashConv is still 23% of the pot), all of unknown cost; a free small version here before C1, on the dry run's
files: the seven tuning tables, G1's and G3's shapes, the off-tree shares, stopping if Mark 4
loses clearly; each condition's opponents and off-menu bets (only G2 and G3 meet bets off the
menu, and nothing measures an opponent searching for the best off-menu sizes); an independent
review of the plan before C1.

**Cost**: C1 build and bench about $7 (cap $15), C2 the gate about $30 (cap $45), C3 the repeat
about $24 (cap $40); $61 central, $22 to $197, $100 in caps, C2 and C3 confirmed from C1's
speeds. Mark 4 needs about 29 GB to search a hand, so it doesn't run on Kevin's 8 GB Mac.

**Kevin's decisions (1 Dec 2026)**: start the $0 builds now, the cloud steps only after Phase
8's gate part 2 passes and Mark 3 is promoted; the gate as written (G1, G2, G3, each repeated on
fresh seeds); G3 in rule 1's exact words, "LBR6 wins less", not "doesn't win more"; sized for
5 bb/100 at 80% power; caps C1 $15, C2 $45, C3 $40 ($100), C2 and C3 confirmed from C1 before
launch and never raised without him; preflop search built but off, checked later on its own;
the fallback, two-player search only, judged by the same gate; no Mac version now, planned with
Mark 5 (Phase 9's value networks replacing the leaf tables); every decision at most 10 s on 16
threads, a hard limit (corrected the same day from 15 s at p95).

## Phase 9: the quality safeguards for Stages 2 and 3, proposed (2 Dec 2026)

Manager Fred asked for `CLAUDE.md`'s four quality safeguards (Kevin, 1 Dec 2026) to be applied
to Stages 2 and 3 at $0. Written as section 12 of `runs/phase9/README.md`; nothing was run or
spent, and every change to a stage is for Kevin (section 7 lists them). Stage 1 is running and
is not touched: its plan file, `phase9.json`, is unchanged (`gate.py 1` checks its sha256), and
section 12's seeds go into it with Stage 2's job.

- **Rule 1, the trade-offs**, with each one's estimated cost and how it is measured. V differs
  from S in one thing, the flop's leaf values, built from several cheaper choices (40,000
  examples, the harvest from S, labels to 0.5% of the pot, F's labels from T, F's size). None
  can be measured alone at a sensible price, so each is "unknown alone", over the line by the
  rule, and the gate measures their sum against S (G1), LBR (G2) and now other play (O5).
  Lighter tests are listed too: G2's reading (a V that LBR beats by 34 bb/100 more than S passes
  2.5% of the time) and Stage 3's LBR reading (a C_R 85 more passes half the time), both chosen
  before the rule; O5's own size; and no held-out reading for promotion. S's own choices (the
  blueprint's abstraction, the solves' caps, the `075` river, the prune) are listed as
  inherited, the same on both sides of every Phase 9 match.
- **Rule 2, the free small versions.** Stage 2's plays V at 200 big blinds on Kevin's Mac with
  Stage 1's F, and S beside it, memory-mapped (A4), if S's 22.2 GB table file is on the Mac
  (A4's Mac brief downloads it, about $3.40, asked first); without it, V alone: O2's bench; V against it512M on Phase 7's gate chunk 1, paired deal by deal with S's
  result there; V against it512M in the app's seat at the six one-style tuning tables heads-up;
  the arena's off-menu bots and LBR `b56_14` (paired with Phase 7's runs against S); and O5's
  rehearsal at 20 big blinds. About 13 hours of the Mac (22 with S). It stops the launch on a
  clear loss or anything systematic. Stage 3's: R_small from 100,000 random river solves in a
  session, then V_R against V on the Mac.
- **Rule 3, coverage.** O1, O2, G1 and Stage 3's match meet only the agent's own menu. New: O5,
  V minus S paired against twelve other opponents (the six tuning styles heads-up, the arena's
  `random`, `minraise`, `raise`, `mixed` and `tag`, and it512M with its preflop raises 4 times
  larger), 500 deals each, after O2 and before the pilot, with stops; and G2 moved before the
  pilot, stopping only on section 8's existing condition (LBR wins more against V at z >= +2.5).
  The same for Stage 3 (O6, and its LBR before its pilot). About $3 a stage: section 6's
  estimates are now about $112 for Stages 1 to 3 (central), up from $106. A held-out reading
  after G3 (about $1) is an option for Kevin.
- **Rule 4**: each stage's launch brief goes to a fresh session given only the plan and the
  code, and its findings are answered before the launch.
- **A test**: `test_plan.py` checks that section 12's seeds are none of section 10's, that O5's
  and O6's are one an opponent, and that rule 2 and O5 name only tuning tables (the held-out
  ones only in the held-out option) and bots the arena has.

## S0-min 1: the hidden-information and legality test, and Phase 8's 13 decisions (2 Dec 2026)

Item 1 of S0-min in the roadmap of 2 Dec 2026 (`ROADMAP.md`, section 4.0, S0.5). $0, this
container. No agent changes.

**The test.** Every agent path plays each hand twice: as dealt, and with every opponent's hole
cards replaced by other cards (none of theirs, none of the agent's, none on the board). The
agent's decisions must be the same bit for bit: its action, its probabilities and its answers
to AIVAT. Again with the board cards still to come replaced (from the flop, the turn and the
river on): the decisions made before those cards are dealt must be the same. Every action, and
every action given a chance above 0, must be legal. The opponents are card-blind (they draw
from their seat's random number only, with sizes mostly off every menu), so the betting changes
only if the agent's play does.

| Path | Agents | Where |
| --- | --- | --- |
| The arena's seats: `arena::bots`, the gate's `blueprint::seat` (`blueprint table-match`), `search::play` (`search head-to-head`) | The ten builtin bots (2 and 6 players); a heads-up 20bb blueprint; six-max and three-handed 100bb table blueprints; the search agent; the paired match's rescaled opponent | `engine/crates/search/tests/hidden_info.rs` |
| A strategy asked at the real state, every card in it (as `pokerscribe_engine.Strategy` asks) | The same blueprints and search agent; LBR's chumps | the same file, and `app/tests/test_hidden_info.py` |
| Heads-up LBR (`lbr::play_match`, handed the real state) | fcpa from the flop; the 56 sizes from the turn | `hidden_info.rs` |
| `search serve` (the Slumbot client) | The search agent: the board sent as dealt, all five real cards, five with other cards to come, and an `equity` request with other hole cards before each hand | `hidden_info.rs` |
| The simulator's app seat (`tools/simulate.py`, `tools/compare.py`, G4's held-out tables) | B0; `lbr-call-or-raise` and `lbr-random` through `Strategy` | `test_hidden_info.py` |
| B0 in the arena (`tools/b0_arena.py`, G4's B0 matches) and the py crate's Rust seats in `run_match` | B0 at 2 and 6 players; the builtin bots and LBR's chumps | `test_hidden_info.py`: what each seat is shown (no other seat's cards before a showdown, no board card not yet dealt) and no illegal action |

The blueprints are lab files trained in the test in seconds, bucketed by hand category, so no
bucket tables are needed. Two self-checks show the comparison catches a leak: a player fed the
opponents' cards by a back door (Rust), and an app that reads them from the simulator's hand
(Python). Time: about 90 s (Rust, release) and 25 s (Python).

**Result: no leak and no illegal action on any path.** Not covered: the py crate's own seat
with a real strategy file (`blueprint:<file>` in `run_match`). A file blueprint needs 52-card
bucket tables, which no test has; its seat is the same code as `blueprint::seat`, checked
above, and the strategies it seats are checked at the real state. LBR6 and ABR6 join the test
when they are built (S0-min item 3, S0-later).

**Phase 8's 13 decisions the engine couldn't replay: a simulator bug, fixed.** The message G4
recorded ("the engine has seat 0 to act on the flop, the simulator seat 3 on the preflop") is
floating-point dust. In `simulate.act` a call set the caller's bet to `bet + (current - bet)`,
which can land a hair under `current`: 22.4799430268625 + (179.87646234935076 -
22.4799430268625) is 2.8e-14 under 179.87646234935076. The betting round then asked that
player again, before the flop, to call 2.8e-14 chips, after the round had closed. The engine,
in whole chips, was already on the flop, so it couldn't follow; every later decision of a Rust
strategy in that hand fell back to check, or fold facing a bet, and when the dust decision was
the strategy's own, the fallback's check became a fold of everything it had put in. A bot, or
B0, could also fold to the dust.

- **Fix** (`tools/simulate.py`): a full call sets the bet to exactly the bet called. Regression
  tests in `app/tests/test_agent_seat.py`: the call above, and a scripted hand (the app raises
  to 22.48, the small blind re-raises to 179.88, the app calls) that before the fix ended in
  that fold, and now plays the flop, the turn and the river through the strategy. Both fail on
  the old code.
- **How often**: with a card-blind app on the four held-out tables (seed 777), 2 dust decisions
  in 6,000 hands (both bots'; the app's later decisions in those hands were the 3 the engine
  couldn't replay); with B0 in the seat at all eleven tables, 1 in 13,200 hands. After the fix,
  none, and the same 6,000 hands give no decision the engine can't follow.
- **Nothing else changes**: B0 in the app seat at the four held-out tables, 600 hands each on
  seed 8501, gives the same result for every hand, byte for byte, before and after the fix (no
  dust in those hands).
- **G4 stands.** The gate's tables had 1 to 9 decisions a table the engine couldn't replay, of
  33,255 to 40,364. Even if each had cost a whole stack in a first play, a table's figure would
  move by under 4.5 bb/100 (9 x 100 big blinds over 20,004 hands), against -24.41 to -72.90
  bb/100 a table and -37.91 ± 2.35 pooled. The verdict is unchanged.

## S0.2: LBR6 and LBR6-wide, built and measured on lab files (2 Dec 2026)

ROADMAP S0-min item 3 (PR #118's `docs/research/ROADMAP.md`), for Manager Fred. $0: nothing
launched or downloaded; this container's 4 cores. Write-up `runs/s0/lbr6.md`, reports
`runs/s0/lbr6/`, code `engine/crates/lbr6`. No agent, gate or rule changed.

**Built.** LBR6, Lisy and Bowling's local best response at a table of 2 to 6 (Phase 8b's design,
3.2): `fcpa6` plays a given strategy before the flop and weighs fold, call, pot and all in after
it; LBR6-wide as settings, `wide-t` (ROADMAP 2.6's training grid, local on every street) and
`wide-h` (the held-out grid, never run: its test only checks the grid). Opponents answering a
bet fold or call in turn as their strategies do over their ranges, every pattern a branch;
side pots and rake as the rules engine forms them. **The approximation**: in pots of three or
more the opponents' answers and showdown hands are taken as independent (shared cards
ignored); heads-up it is `lbr` exactly. It affects only LBR6's choices, so what LBR6 wins stays a
lower bound on a best response's winnings. Against players who call everything its values
come out 1 to 4.5% above what it gets with 3 to 6 players. A6 (all-hands averaging) is a second
figure in every report, exact and unbiased. LBR6 reads any `lbr::Strategy` (table blueprints
real or lab, search agents) and any arena agent through its agent interface (`AgentStrategy`).
Reports: duplicate deals with seat rotation, all-in equity, bb/100 with SE; the same result on
any number of threads.

**Tests** (21, all passing): values equal brute force to 1e-9 in spots where the local choice is
the true best response (2 to 5 players, side pots, ties, turns checked down); heads-up equal to
`lbr` to 1e-9 (deep, and short with a rake); hidden cards and future boards change nothing, bit
for bit (and LBR6 joins S0-min 1's shared test, `search/tests/hidden_info.rs`); 1 and 4 threads
identical; always fold exactly +125/+100/+75 bb/100 (6/3/2 players);
always call heads-up exactly what LBR6's values promise; checking down exactly 0; an overfolder
exactly +500; a 60% overfolder 60.3 ± 2.8 against 61.2 promised; arena bots (`tag` through `act`,
`mixed` through `chances_at`) legal with A6 agreeing.

**Lab files** (`six-lean` tree, 100bb, lab buckets; 1M, 4M, 16M iterations, trained here in 44 to
1,004 s). fcpa6 against five copies of the 16M file, LBR6 playing it before the flop, seeds 2 to
4, 8,000 deals each: all-in equity +55.3 ± 4.8, +64.3 ± 4.8, +61.5 ± 4.6 bb/100 (sd a deal 412 to
431); A6 +53.8 ± 3.6, +62.2 ± 3.5, +59.5 ± 3.5 (sd 315 to 322); A6 minus all-in equity -1.5,
-2.2, -2.0 (± 3.5). Against the 1M file +47.1, +49.9, +49.0 (± 6.4, sd 572 to 582), A6 +45.3,
+49.0, +47.4 (± 5.1). A6's SE is 0.72 to 0.80 of all-in equity's (fcpa6), 0.66 with wide-T: 36 to
57% fewer hands. wide-T against the 16M file, 100 deals: +321 ± 89 (sd 889), A6 +308 ± 59 (sd 585).
Illegal and unexplained actions 0 everywhere. The 16M lab file reads as more exploitable than
the 1M one; with 9 buckets after the flop that need not mean LBR6 mis-ranks (BR6 measures inside
the abstraction): the ranking check belongs to Mark 3's real 16M and 1,024M files.

**Speed** (one thread): fcpa6 1,082 to 1,236 hands a second (four threads, 1,120 to 1,200 each),
12% slower with the measured cost of real bucket tables; wide-T 12.4 to 12.9, most of it in
preflop decisions with five opponents (219 ms each). Memory 0.5 GB plus the file.

**Projection for Mark 3's 1,024M file** (not run): fcpa6 about 800 hands a second a thread (250 to
1,100), wide-T about 10 (6 to 12.4). At Kevin's example Te = 20 bb/100 (SE(Δe) 5.6, unpaired), one
exploiter condition in full (both sides and the repeat) needs 0.04 to 0.6 core-hours with fcpa6,
and 12 to 25 core-hours with wide-T and A6 at the lab's sd (28 to 57 on all-in equity alone): $0
here or on Kevin's Mac, or on the 64-core machine under $1.20 with A6 and under $2 without,
its boot included. At Te = 10 and twice the
lab's wide-T sd, up to 415 core-hours (about $10) with A6. The sd against Mark 3 is the main
unknown.

**Next, stated and not run**: the exploiter-tolerance pilot of ROADMAP 2.2 (fcpa6 and wide-T on
Mark 3 memory-mapped, A/A on pilot seeds: sd paired and unpaired, SE(Δe) at two or three sizes,
speed, a proposed Te to Kevin; the file's download asked first); S0.2's ranking of Mark 3's 16M
and 1,024M files against BR6's 115.7 and 6.1; B0 through `AgentStrategy` after a cache (30 to 90
s a question as it stands); the six-max searcher once built.

## S0-min 2: the seed registry, the standard battery and the opponent sets (2 Dec 2026)

The roadmap of 2 Dec 2026 (ROADMAP.md, PR #118), S0-min item 2. Measurement tools only: no agent's
strategy changes, nothing was run on the cloud ($0).

- **Seed registry** (`docs/research/seeds.json`, `tools/seeds.py`): section 2.4's block (1,300,001
  to 1,399,999), each milestone's part (S0, S1a, S1b, search, N0 to N3, later; 1,308,000 to
  1,310,000 unassigned) and training seed 1. Every use is an allocation written before the run;
  `python tools/seeds.py check FIRST LAST --use NAME` checks a pre-registration's seeds, and a test
  keeps `python tools/seeds.py scan` empty (no number of the block written as a seed in the
  repository outside every allocation). Allocated so far, all in S0: the battery's arena seeds
  (1,300,001 to 1,300,064, one a process), their repeat (1,300,101 to 1,300,164), the held-out
  tables' seed (1,300,201) and its repeat (1,300,251), and LBR6's slot, reserved (1,300,301 to
  1,300,400). Seeds before the roadmap stay with their runs.
- **The standard battery** (`python tools/battery.py AGENT --version NAME`): B0 in the arena
  (`tools/b0_arena.py`, six-max the agent at one place among five B0 as G4; heads-up against B0;
  10,000 deals by default), the four held-out tables replayed 6 times (`tools/compare.py`, the
  agent minus B0 in the app's seat, 20,004 hands a table by default, pooled with each deck of each
  table one unit, as G4) and an LBR6 slot left as a stub until S0-min item 3 builds it.
  `--repeat` plays both again on the repeat seeds. It writes every output and `battery.json` to
  `--out`, and the agent's row to `docs/research/leaderboard.csv` (status "reported"; it refuses to
  write a row whose source is outside the repository). The held-out slot runs only for agents
  `tools/compare.py` can seat (`blueprint:<file>`, LBR's chumps, B0's variants) at 100 big blinds
  and says why otherwise; search agents (`search:<file>`) get the arena slot only, for now.
- **Leaderboard format** (`tools/leaderboard.py`): section 2.7's boards as column groups (version;
  equilibrium; B0 head to head; held-out tables; robustness; generalization; efficiency;
  consistency; source). A row needs a version, a status (baseline, promoted, rejected, reported,
  pending), each figure with its SE and the opponents it was measured against, and a source that is
  a file of the repository (with a section whose words appear in it). The file itself and its
  rows come with S0-min item 6.
- **Opponent sets** (section 2.6, `OPPONENT_SETS` and `ARENA_BOTS` in `tools/simulate.py`, beside
  the tables): training (the tuning tables, B0, our agents, the arena's bots, retired development
  opponents), development (the held-out tables, unchanged, plus each cycle's new opponents: gates
  and reports only), sealed (spec hash only, every use logged in SEALED_LOG.md) and out of
  distribution (reported, never tuned on), with the rotation rule. A test keeps every table in
  exactly one set and the held-out tables as G4 judged them.
- Tests: `app/tests/test_battery.py` (9, about 10 s), including the battery end to end on a tiny run
  (the B0 arena and the four held-out tables with LBR's call bot, and an arena bot the comparison
  can't seat).

## S0-min 6: the leaderboard (2 Dec 2026)

`docs/research/leaderboard.csv`, one row per agent version, a column group per board (section 2.7;
format and checks in `tools/leaderboard.py`). The first rows are the recorded results, each with its
source section in this file: B0 (the baseline, no figures of its own), Mark 1 (the heads-up 512M
blueprint: B0 +16.3 ± 4.1), Mark 2 (search on it: +20.88 ± 3.94 AIVAT against Mark 1, pending the
Slumbot match and the GTO Wizard Benchmark), Mark 3 (the `six-lean` 1,024M file, rejected at G4:
B0 arena +2.54 ± 3.20, held-out tables -37.91 ± 2.35, BR6 6.09 ± 0.49) and a blank row for the
Slumbot match until its write-up lands. Repeats, AIVAT beside plain figures and what each cost
covers are in each row's notes. Cost is the training run's (Mark 1's and Mark 3's calibration
runs trained past the file chosen); measurement runs are noted, not counted. New versions get their
row from `tools/battery.py`. Test: `app/tests/test_leaderboard.py` (the file parses, every row
cites a source in the repository, the recorded figures are there).

## S0-min 2b: LBR6 in the standard battery, and Rust CI's limit (2 Dec 2026)

Written by worker session S0 - 1 for Manager Fred, on his decisions of 2 Dec 2026. $0: no cloud,
no launch; the only runs are the tests'. No agent, gate or rule changed.

- **LBR6 slot** (`tools/battery.py`): the program `lbr6` (S0.2, `engine/crates/lbr6`) against the
  agent at every other seat, duplicate deals with the seats rotated; the all-in equity figure in
  the leaderboard's robustness columns (`exploiter...`), A6 in the notes. Setting fcpa6 by default
  (LBR6 plays the agent's own strategy before the flop); `--lbr6 wide-t` (LBR6-wide-T, the
  training grid's exploiter, reported). 20,000 deals by default (120,000 hands six-max, the
  fcpa6 sizes of `runs/s0/lbr6.md` for Te = 20 bb/100; a wide-T reading at that size is
  several core-hours, so `--lbr6-deals` sets it). It reads table blueprints, LBR's chumps and
  the arena's bots; for B0 (Python, too slow a question) and search agents (not readable from
  lbr6's command line yet) it says why it is empty. It runs first, so an agent LBR6 can't read
  stops the battery before the long slots. `--repeat` now repeats every slot.
- **LBR6-wide-H is never in the routine.** `--lbr6 wide-h` is refused before anything runs unless
  `--gate NAME` names a gate registered beforehand in the seed registry (an allocation named
  `gate-...`), whose seeds it then uses (its second seed for the repeat). No gate is registered
  yet, so the battery can't run wide-H today. A test checks the refusal (no flag, an unregistered
  gate, a non-gate allocation) and that a registered gate (in a copy of the registry) would pass.
- **Seeds**: `battery-lbr6` narrowed from the reserved 1,300,301 to 1,300,400 to its one seed
  (1,300,301), and `battery-lbr6-repeat` (1,300,351) added. 1,300,302 to 1,300,350 and 1,300,352
  to 1,300,400 stay free in S0's part.
- **Rust CI**: `rust.yml`'s limit raised from 20 to 35 minutes (python.yml's). Main's runs take
  15 to 20 minutes (the run for #129: 6 minutes building with the cache restored, 9 testing),
  so 20 cut off runs whose tests had all passed. The cargo registry and `engine/target` are
  already cached (restored from main's cache on every run); the 6 minutes are the workspace's
  own crates, rebuilt whenever their source changes, so more caching would save little. No test
  skipped or split.
- **Python CI** builds `lbr6` with the other programs, for `test_battery.py`.
- **One stray run, logged here**: while checking the `lbr6` program by hand, S0 - 1 ran
  `--settings wide-h` once, 1 deal against the always-call chump (`call`), no agent and no
  blueprint involved; the report was deleted unread beyond its summary line. Nothing was tuned
  or compared on it. Every other run was fcpa6 or wide-T on the tests' tiny sizes.
- Tests: `app/tests/test_battery.py` (11, about 17 s here), the end-to-end run now with LBR6
  (fcpa6 against always call; wide-T against the arena's `tag` heads-up, with `--repeat`).

## S0.2: BR6 on the lab files, against LBR6's ranking (2 Dec 2026)

For Manager Fred, $0, this container's 4 cores. Write-up `runs/s0/lbr6.md` ("Results on the
lab files"), reports `runs/s0/lbr6/br6_lab.jsonl` and `wide_lab_*`. Code: `six_max_lab respond`
(`blueprint`'s lab example), BR6 against a lab file as `blueprint respond` is against a real
one. No agent, gate or rule changed.

**BR6** (one seat drawn each hand against five copies, valued on 1M hands) at 16M, 64M, 256M and
512M iterations: the 1M lab file 166.0, 226.3, 255.8, **262.0 ± 4.6** bb/100; the 16M file 14.7,
38.1, 57.2, **59.2 ± 2.4**. LBR6 fcpa6 read them +47.2 ± 3.0 and +58.5 ± 2.0 (A6, seeds 2 to 4),
the other way round. BR6's response plays the file's buckets and menu, so it is a legal way to
play the real game and its value is a real-game lower bound too: fcpa6 finds under a fifth of
what the 1M file gives away on its own menu, and the same as BR6 on the 16M file. LBR6-wide-T
(600 deals, seed 5, A6) reads both the same, 353.5 ± 32.3 and 339.7 ± 25.9, mostly through the
files' shared off-tree answers. For Mark 3's ranking check, proposed: fcpa6's winnings by street
and players beside the ranking, and BR6 read as the measure on the menu, LBR6-wide off it.

## S1a: Pluribus's memory layout for table blueprints, built and proved on lab files (2 Dec 2026)

ROADMAP 4.1 item 4 (PR #118's `docs/research/ROADMAP.md`), for Manager Fred. $0: this
container's 4 cores; nothing launched or downloaded. An efficiency change, judged on the no-worse
bar, never a strength claim; no agent, gate or rule changed. Write-up, scripts and logs
`runs/phase8b/s1a/`; code `engine/crates/cfr` (`src/dense.rs`) and `engine/crates/blueprint`
(`src/dense.rs`, `training.dense`).

**Built.** cfr's dense layout: information sets found by arithmetic on their keys instead of
through the index, strategy sums only where asked, arrays allocated zeroed for the whole tree
(pages never written take no memory), checkpoint version 2. blueprint's `training.dense` for
table runs: a group per decision point, the average kept preflop only, after the flop snapshots
of the current strategy (`snapshot-<iterations>.bps`) and every export their mean, in the
existing file format with the snapshots listed in its header. Trainer, cloud trainer, `export`,
`bench` and `size` take it. A snapshot lost with a machine is left out of the mean and named.

**Proved, exactly** (`cfr/tests/dense.rs`, `cfr/tests/dense_memory.rs`,
`blueprint/tests/dense.rs`): on one thread every regret, kept strategy sum, generator draw and
counter is the index run's (Leduc under four settings; a three-seat table with floats and with
the cloud's settings, pruning firing; the trainer on k10); the strategy file is the index run's
byte for byte preflop and after the flop the mean of the snapshots, each snapshot the solver at
its iteration (taking it changes nothing), the mean equal to an independent computation, and
`TableBlueprint` plays exactly the file at every information set; checkpoints and resumes bit
for bit, including a stop between a snapshot's save and its file; 16M unreached sets cost
nothing through training, saves, resumes and discounts. Index files unchanged byte for byte.
Nine mutations, all caught.

**Lab** (`six-lean`, six players, 100bb, k10: 75.5M information sets, 160.4M slots; 16M
iterations on 4 threads, two sessions each). Dense trains 46% to 50% faster (36,100 to 36,600
iterations a second against 24,800 to 24,900 in the bench; 29,200 to 32,900 against 19,600 to
21,700 in training). Its memory is the model: 1.32 GB resident less the 0.41 GB baseline is
0.91 GB against 0.92 modelled; huge pages make the arrays resident within about a million
iterations, and without them only reached pages are (0.31 of 0.75 GB after 3M). At this scale
the index had met 11% of the sets and held about 0.4 GB less; on `six-lean` with k200 the
index peaked at 32.6 GB in training (the calibration) against the dense model's 12.04 GB
(corrected the same day, "S1a: the no-worse run's free check" below: that peak
included an export, which dense has too; in training at 1,024M the index held 10.57 GB
against about 14 GB for dense).
Checkpoint 0.75 GB against 0.40 (the whole arrays: 11.88 GB at k200, about 30 s at 400 MB/s).
An export still holds the file and the weights on top (about 17 GB at k200), and each snapshot
is a strategy file (5.9 GB at k200). The real cloud supervisor, run locally: SIGTERM after
three snapshots, a new machine with an empty disk got them back, resumed at the exact
iteration and finished with all eight averaged, `export` from the checkpoint the same strategy.

**Next, not run**: the cloud no-worse run (cap $10) waits for Kevin; streamed snapshot writes
if R1's exports need the memory.

## S0.3: the spot bank, built on a lab stand-in (2 Dec 2026)

ROADMAP S0-min item 4 (PR #118's `docs/research/ROADMAP.md`), for Manager Fred. $0, this
container's 4 cores; no agent, gate or rule changed. Write-up `runs/s0/spot_bank.md`, commands
and logs `runs/s0/spot_bank/`; code `engine/crates/bank`; the bank `data/spot_bank/`.

**Built.** A spot is a turn or river decision where an agent goes wrong, with the hand up to it,
the exact range of every seat still in, the class of G4's mistake (`all-in-read`, `off-tree`,
`limp-read`), the agent's play for every hand and a reference: every action's value for every
hand of the seat to act, with raises of 0.33 to 2 pots and all in added at the decision
(`subgame` for two players from the start of the street, `search::multi` for three on the
river). Tolerance = max(0.5% of the pot, 2 x NashConv over the pot). Each solve runs in stages
and reports its value drift, the mean largest move of a hand's action values between the last
two stages: NashConv doesn't bound the value of an action the range never plays, and a mistake
is mostly such an action (a planted mistake was measured 30% off its exact loss at a NashConv
of a few hundredths of a percent). A spot is kept when the recorded loss is over the tolerance
by more than twice the drift. `bank check --agent SPEC` scores any agent on the whole bank.

**Checks of the tool** on TexasSolver's 30 river answer keys: its answers lose under the
reference's NashConv plus 0.2% of the pot (the closest 0.026% under); 20 planted mistakes are
measured within 10% of their exact loss (the largest miss 0.73%) and within twice the drift.

**The bank**: the lab's 16M file (a stand-in for Mark 3) played five lineups of the training
set's bots, 200,000 hands each (seeds 101 to 105); 588 candidates, 55 solved, 44 kept: 20
`all-in-read`, 20 `off-tree`, 4 `limp-read`; 20 two-player rivers, 12 two-player turns, 12
three-way rivers. Recorded losses 0.75% to 56.3% of the pot (median 10.4%, 6.3 bb). Three
builds, deterministic: the first two were stopped in `limp-read` on the turn and on three-way
rivers, which are left out (limped pots with full ranges, small against the stacks: one turn
solve ran 90 minutes without ending, a three-way one ended with a drift of 5.8% of the pot).
Tests run in Rust CI in about 25 seconds; the slow re-solves (nightly) 100 seconds. Found on the
way: the batched MCCFR bug fixed in PR #133.

**Next, not run**: the same harvest and build with Mark 3's file (about 2 hours here), then
`bank check` on Mark 3 and on S1a's repaired R0.

## Phase 7: the Slumbot match, the result (2 Dec 2026)

The gate's second condition (plan: "Phase 7: the Slumbot match and the bundled checks, the plan
(29 Nov 2026)"). Run on c4a-highmem-8 Spot, 42,000 hands (2,000 pilot, seed 9100; 40,000 match,
seed 9101), ended 2 Dec 2026 12:24 UTC, about $18.91 against the $35 cap, 0 restarts.
`slumbot_gate.py` reread every decision from the downloaded files (the checks run's 82 files
unchanged from `results/checks/`) and found no differences (exit 0). No `"token"` field in any
hand log.

- Pilot: SE by measure raw 46.79, equity 43.40, baseline 46.34, baseline plus equity 45.36;
  chosen **equity**.
- Match, 40,000 of 40,000 hands, 0 aborted, 0 cut off, 0 outages; showdown checks 32,397 ok,
  0 mismatches:

| Measure | bb/100 | SE | z |
| --- | ---: | ---: | ---: |
| raw | +9.43 | 9.15 | +1.03 |
| equity (decides) | +12.51 | 8.39 | +1.49 |
| baseline | +3.24 | 9.18 | +0.35 |
| baseline plus equity | +6.32 | 8.92 | +0.71 |

**Passes** Kevin's bar (not behind Slumbot, z above -2.5). Not shown ahead (z under 2.5); the
match could detect +20.97 bb/100. Agent: the gate agent without preflop search
(`--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300
--river-iterations 1000 --prune 0.001`). Files: `runs/phase7_slumbot/results/slumbot/`
(the hand logs as `hands.tar.xz`). Phase 7's last condition, the GTO Wizard Benchmark, waits
for Kevin (key and cap).

## Phase 9 Stage 1: the result (2 Dec 2026)

Run `p9-data`, c4a-highcpu-64 Spot, finished 2 Dec 2026 11:37 UTC, about $21.41 final against
the $30 cap, 0 restarts. `gate.py 1` reread the downloaded results: exit 0, no differences.

- T (turn network): validation losses S 0.0364525, M 0.0350108, L 0.0334578; **kept L**.
  Test error 0.0417765 +/- 0.0013 over 2,000 rows; label noise 0.000143502 (max 0.00114337)
  over 100 examples.
- F (flop-end network): validation losses S 0.000554595, M 0.000363711; **kept M**.
- Learning curve (L): 18.2% lower validation loss on all 36,027 rows than on the first 17,940.
- **O1 passes**: 1,000 states, F 0.112489, lane 0 0.118872, best lane 0.105386; F minus lane 0
  -0.00638271 +/- 0.0013, z -4.81 (bar z <= -2.5).

Stage 2 is paused under the 2 Dec roadmap (PR 118) until Kevin approves. Files:
`runs/phase9/results/stage1/` (the network weights stay in the bucket).

## S1a: the no-worse run's free check: the snapshot mean fails BR6 (2 Dec 2026)

For Manager Fred, $0, this container's 4 cores; nothing launched or paid, and no cloud run
proposed. Write-up `runs/phase8b/s1a/NO_WORSE.md`; declarations, scripts, logs and results
`runs/phase8b/s1a/free_check/`. Seeds `s1a-layout-free-check` (and, kept for a later
candidate, `s1a-layout-gate` and its repeat) in `seeds.json`.

**The check.** `six-lean`, 100bb, k10, the cloud trainer's settings scaled by 1/16, three runs
to 64M on 4 threads: the new layout with a snapshot every 2M (any schedule read from it by a
scratch mean, byte for byte the trainer's on all 32), the index I, and a second index run A
(the control for two trainings of one spec). Readings declared before any 64M result, later
ones each declared before its reading. The first plan's candidate C (snapshots from 320M every
64M on the cloud; 20M every 4M here):

- Arena, C at one seat among five I, 400,000 deals: +0.44 ± 0.41 bb/100, repeat -0.16 ± 0.41;
  A -0.50 ± 0.40. Passes.
- LBR6 fcpa6, A6, against C minus against I, paired by deal, 20,000 deals: +3.99 ± 2.53,
  repeat +6.03 ± 2.57, pooled +5.01 ± 1.80 (z +2.78); A minus I +0.57 ± 1.74. Each reading
  under the declared z +2.5, but systematic: the declared stop rule stopped the plan.
- Seven training tables, 6,000 hands a table: pooled +2.15 ± 2.40, nothing seen.
- For LBR6 the schedule mattered: 1 snapshot (the current strategy) +33.6, 5 from 32M +9.1,
  12 from 20M +4.0, 32 from 2M -0.3; starting early helped (z -3.04), more late ones did not.
  16 from 4M, chosen by a rule declared before its confirmation, read +0.61 ± 2.53 against A on
  fresh deals, and the plan was revised to it.
- **BR6** (reported; 256M iterations, 1M valuation hands): I +3.89 ± 1.19, A +5.51 ± 1.19, C
  +43.27 ± 1.98, 16 from 4M +38.48 ± 1.87; 32 from 2M (the trainer's own file, I's equal to LBR6 fcpa6 and
  the arena) +18.91 ± 1.55; the current strategy alone +494.17 ± 2.86. LBR6-wide-T minus I: C +25.3 ± 9.9 (z +2.56, it wins more), 16 from 4M +22.9 ± 10.0 (z +2.30)
(corrected 2 Dec 2026: two index runs differ as much, A minus I +28.4 ± 10.8, z +2.62; "S1a: the
dense layout with the full average" below). The mean of
  snapshots is far more exploitable on the menu than the full average, whatever the schedule.
- Not the export's zeros: a snapshot stores zeros at a set with no positive regret, counted by
  the mean as absent instead of uniform (3.08M sets are zero in some snapshots and not
  others); counted as uniform, BR6 read +37.20 ± 1.88.

**Proposed instead** (Kevin's call, through the manager): the full average kept everywhere in
the new layout, the index's file byte for byte on one thread, so play cannot change; at k200
about 37.5 GB in training against the index's 10.57 (+27 GB), a peak near 55 GB, checkpoints
of 35.3 GB; its speed with sums everywhere to be measured on the lab first ($0). It doesn't fit
R1's tree; for R1 the index stays. Also corrected: the layout as built holds about 3.5 GB more
than the index in training at Mark 3's scale, not less (PR #132 had compared it with a peak
that included an export).

**Lesson for the gates (coverage).** The arena among blueprint copies and the rule-bot tables
cannot see exploitability on the menu (even the current strategy alone held its own there, at
+494 bb/100 to BR6), and
LBR6 fcpa6 saw a few bb/100 of the 33 BR6 found, LBR6-wide-T about 25 (z +2.56; corrected
2 Dec 2026: within the spread of two index runs). A change to a strategy's form (an average, a
compression, a rounding) needs BR6 in its gate, LBR6-wide-T beside it, read against two
reference runs.

## S1a: limps in the tree, built (2 Dec 2026)

ROADMAP 4.1 item 1, for Manager Fred. $0, this container. Write-up
`runs/phase8b/s1a/LIMPS.md`; code `engine/crates/blueprint` (`TableSpec::limp`, `LimpRule`,
`size --limp`), tests `tests/limps.rs` and `src/spec.rs`.

**Built.** `limp` in a table spec (`nobody`, `small_blind`, `everyone`), off by default and then
left out of the JSON, so every spec and file written before is unchanged. With `everyone` every
seat may limp and limp behind; the tree, the dense layout, the trainer, the file and play
follow the menus, so nothing else changed.

**Proved, exact.** Off: the same JSON and the same menus (so the same game); every existing test
passes unchanged. On: every hand without such a limp is the menu's own tree, node for node and
ending for ending (2, 3, 4 and 6 seats); the dense layout trains it with every regret and
preflop sum of the index's run, bit for bit; play reads a limp as the limp and plays the stored
strategy at every decision; the trainer on k10 records the rule in the file, and a run
directory refuses the other rule.

**Measured** (`blueprint size`, six-lean, six players, 100bb): 7.27 times the information sets
(10.07 billion at k200), 7.32 times the slots, 1.31 times the betting nodes an iteration under
uniform play. In training at k200: 88.1 GB in the dense layout as built, 258.3 GB with the full
average everywhere; strategy file 43.1 GB.

**Trade-offs (to Kevin, the write-up's table):** gain only where opponents limp, 0 to about +12
bb/100 at a table of limpers (an upper bound from G4's 6M file at `switchers`), none in the arena;
about -0.3 to -0.7 bb/100 at equal core-hours from the slower iterations; the memory depends on
the layout, and the 88 GB route uses the snapshot mean that failed BR6 at lab scale.

**Not run:** the lab comparison with and without limps (S1b.0 (a)): it changes the strategy, so
it waits for Kevin's gate approval.

## Variance validation, cloud part: passed, and AIVAT approved (2 Dec 2026)

The pre-registered cloud part of the variance validation (`runs/variance/README.md`, section 3,
C1 to C4 and repeats, seeds 9601 to 9690) on the Phase 8 files, one c4a-highcpu-64 Spot machine,
launched from Kevin's Mac. **Passed every rule, every repeat.** Pooled bias -0.041 ± 0.039 bb/100
over 36M deals; batch z mean square 1.001; AIVAT needs 0.41 to 0.45 of the deals of the plain
figure. Cost $0.61 of the $3 cap. Per check, AIVAT's deals at equal SE: 0.410 (C1), 0.448 (C2),
0.422 (C3), 0.432 (C4), the repeats within 0.001. Shared randomness on top: 0.766 of the deals on
AIVAT, 0.794 on the plain figure. 80 matches in 1,292 s, 470 s of it loading files; peak memory
12.7 GB. Results: `runs/variance/cloud/` (`variance-result.md`, one JSON per match).

**Decision (Kevin, 2 Dec 2026):** AIVAT approved as a measurement improvement. Promotion gates
may decide on it for blueprint agents in the validated configurations; the plain figure is
reported beside it; the estimator is frozen (commit b3ac14b, sha256s in the pre-registration);
the validation results are kept; search agents, B0, a new value function and other formats or
menus need their own validation first; real wall-clock and cloud-cost savings are measured on
each run (`runs/variance/SAVINGS.md`). No new spend. `ROADMAP.md`, S0.1, "AIVAT approved".

## S0.3: the menu error, a minimal targeted analysis on a lab stand-in (2 Dec 2026)

ROADMAP S0-min item 5 (`docs/research/ROADMAP.md`, S0.3; section 9, (c)(i)), for Manager Fred.
$0, this container's 4 cores; no agent, gate or rule changed, nothing tuned. Only the training
set's opponents (the arena's five bots, LBR6-wide-T): choosing sizes is tuning, so no
development, sealed or out-of-distribution opponent was used. Write-up `runs/s0/menu_error.md`,
results and logs `runs/s0/menu_error/`; code `bank::menu` and the harvest's sampling and tally
(`engine/crates/bank`), `lbr6`'s tally by size. The lab's 16M file stands in for Mark 3 (its
menu, `six-lean`, at 100 big blinds).

**Turn and river**: the menu error at a decision is what a hand would gain with the reference's
rich sizes there over the menu's best, weighted by the range (heads-up a lower bound on the
equilibrium value of the sizes, an upper bound on what training would deliver); error bar twice
the reference's value drift. One in 20 of the blueprint's on-tree decisions sampled over five
lineups of 200,000 hands; 54 solved. Two-player: turns first to bet 0.025 ± 0.014% of the pot,
facing a bet 0.056 ± 0.056%, rivers 0.023 ± 0.014% and 0.032 ± 0.024% (42 spots, none over 0.5%
of the pot, the largest 0.34%); three-way rivers unsettled (12 of 12: drift 0.3% to 10.2% of the
pot). Weighted by how often each kind comes up, about 0.04 bb/100. The gap closes with small
first bets (a third of the pot on the turn, a quarter on the river).

**Before the turn**: 74.5% of 2,032,692 bot actions were off the menu (limps a quarter of them,
min-raises, odd opens, flop bets near the pot); LBR6-wide-T +305.5 ± 20.1 bb/100 against the
16M file (2,000 deals), its sizes off fcpa's adding 71.3, three quarters of it before the flop
(re-raises of 1.1 and 2 pots, min re-raises, opens to 5 and 2 big blinds). That is the
translation's exposure (S1a) as much as the menu's.

**Cost**: the 54 solves took about 14 core-hours (turns 3 to 12,567 seconds, the long tail in
limped pots); Mark 3's 300 spots would take about 110 core-hours at these times. Next, not run:
the same on Mark 3 (`menu_error.md`, "On Mark 3"), with a sharper three-way reference.

## Kevin's decisions after the S1a free check (2 Dec 2026)

1. The dense layout with the full running average everywhere: adopted on conditions
   (equivalence on representative configurations, BR6 and LBR6-wide-T, memory headroom,
   checkpoint recovery); the k200 speed benchmark approved at a $1 cap; the $10 no-worse run
   skipped only if equivalence holds. The snapshot mean is dropped.
2. Limps: off; A, B or D not chosen until a $0 study of cheaper alternatives (limp reading
   apart from limping, smaller limped-pot abstractions, single-limper trees, subgame solving,
   reuse, selective expansion, published systems) and the EV lost on Mark 3 are in. Memory
   measured before any paid proposal.
3. New rule: storage, averaging, compression and serialization changes pass BR6 and
   LBR6-wide-T, with equivalence, checkpoint recovery and representative scale where they
   apply; tolerances pre-registered.

No paid run beyond the benchmark. `ROADMAP.md`, section 13, "Decided by Kevin, 2 Dec 2026".

## S1a: off-menu raises and off the tree, parts (a) and (b) built (2 Dec 2026)

ROADMAP 4.1 items 2a and 2b, for Manager Fred. $0, this container. Write-up
`runs/phase8b/s1a/OFF_MENU.md`; code `engine/crates/blueprint/src/table_play.rs` (`ReadRules`),
tests `tests/read_rules.rs`.

**Built.** `blueprint::ReadRules`, play-time settings of a table blueprint, off by default.
`never_all_in`: a raise that isn't all in is never read as the menu's all-in where the node has
another raise; the mapping chooses among the other raises. It is G4's diagnostic patch
(`runs/phase8/g4_diagnosis/no_all_in_reads.patch`) as a setting. By name `FILE?read=never-all-in`
in `table-match`, `lbr6`, the Python bindings and the battery. `last_node`: off the tree the
seat to act plays the stored strategy of the last decision point where it acted on the tree,
for its bucket on that point's street, each action carried over by kind, instead of checking
or calling (G4: 2,353 of 2,353 bets called off the tree); a seat that never acted there still
checks or calls. Both by name, joined by `+`.

**Proved, exact.** Off: the old path, every existing test unchanged. On, over 400 random hands on
a trained three-seat table: until the readings first differ, play is the same bit for bit; the
first difference is always a non-all-in raise read as the all-in by default at a node with
another raise; with the rule no such raise is read as the all-in, a real all-in still is, and
the range reading is play's number. `last_node`, over 400 hands: on the tree (1,472
decisions) play is the default's bit for bit; off it (439) the point is the seat's last on the
tree, found apart from the code, and play is its strategy carried over by kind.

**Trade-offs (to Kevin, the write-up's table):** nothing in memory or time; on play, G4's
counterfactual on the 6M file (the same rule): +19.0 ± 4.3 bb/100 pooled on the held-out tables
(reported only), +16.5 ± 7.0 at `mixed`, -11.8 ± 5.4 at `stations`; about 0 in the arena. Judged
as ROADMAP 4.1 says (Mark 3, the training tables and LBR6-wide-T), once Kevin approves the gate.
`last_node`: free; its effect unknown, on the 3% to 26% of decisions off the tree (0.5% to 5.6%
with `never_all_in`).

**Next:** part (c), preflop search in pots of two (Manager Fred's scope). Three- and four-way
preflop search deferred: days of work, and Phase 7's preflop search was inconclusive (LBR
-60.8 ± 39.9).

## S1a: preflop search at a table, pots of two, part (c) built (2 Dec 2026)

ROADMAP 4.1 item 2c, for Manager Fred (scope of 2 Dec: pots of two players only). $0, this
container. Write-up `runs/phase8b/s1a/OFF_MENU.md`, "Part (c)"; code
`engine/crates/search/src/table_preflop.rs`, tests `tests/table_preflop.rs`.

**Built.** `search::table_preflop::TablePreflop`, a table blueprint that searches the rest of
the preflop with Phase 7's heads-up preflop solver once the pot is down to two players after
another seat's action more than one big blind from every size of the menu (Pluribus's rule; a
limp where the menu has none counts). The root is the later of where the pot became one of two
and just after that action; the folded seats' chips are dead money in the solve
(`preflop::Problem::dead`, new); the ranges are the blueprint's readings of the actions before
it; flop starts are valued from the table file's preflop leaf tables over every reading of the
line (`TableBlueprint::decision_points_mapped`, new). Re-solving as Phase 7's agent. Off by
default; by name `pfsearch:<file>` in the Python bindings.

**Proved, exact.** Heads-up search unchanged (its tests, and a digest of 177 decisions the same
before and after). On a trained table of four, 300 hands with raises of any size and limps (1,718
decisions): off, the blueprint bit for bit; on, it searches exactly where the rule, worked out
apart from the code, says (36 decisions) and is the blueprint bit for bit everywhere else. The
root's pot holds the dead chips and its ranges are the blueprint's; an answer off the solve's tree
is solved again with the earlier decision fixed; a call right only with the dead chips in the pot
is made. Mutations of the root, the trigger, the dead chips and the ranges' order are caught; one
guard in `decision_points_mapped` is not (no case in the sample).

**Trade-offs (to Kevin, the write-up's table):** a solve took 4 to 31 ms on `six-lean` at 100 big
blinds (flop starts checked down here); the preflop leaf tables of a six-lean file at 100 big
blinds, 1,701 flop starts of two, about 1.36 GB in f32 (0.68 in f16), plus their build. Effect on
play unknown; Phase 7's heads-up preflop search was inconclusive (LBR -60.8 ± 39.9). Judged on Mark
3 as ROADMAP 4.1 says, once Kevin approves the gate.

**Deferred:** three- and four-way preflop search (about 3 to 5 days: a multiway preflop solve,
leaf values at multiway flop starts, a range reading for each seat); its effect unknown, for
Kevin's list.

## S0: Mark 3's measurements on Kevin's Mac, the brief and its dry run (2 Dec 2026)

For Manager Fred: S0-min item 7 (G4's loss split and counterfactual on Mark 3's own file), the
spot bank's Mark 3 run (harvest, build, `bank check`) and LBR6 fcpa6 and wide-T against Mark 3,
written as a brief Kevin runs by hand in Terminal on his 8 GB M3 (`runs/s0/MAC_MARK3.md`: one
command at a time, the long ones under `nohup caffeinate -i` with a log and a `tail -3` to check,
what normal output, `DONE:`, `STOP:` and `WARNING:` look like) with one script for every step (`runs/s0/mac_mark3/mark3.py`) and the split's report (`split.py`: per
table and pooled, as built, in the counterfactual, the gain and the reading's share of the loss
with a 95% deck-bootstrap interval; the decision line reads the training tables only). $0: no
cloud, nothing launched; the file is memory-mapped. Seeds registered first (`mark3-g4-split`,
`mark3-bank-harvest`, `mark3-lbr6`). G4's reading binding refreshed for main
(`g4_diagnosis/reading_binding_after_s1a.patch`); the counterfactual is main's read rule
`never-all-in` (#139, the same rule as G4's patch: on the stand-in a small split gives the same
hands, as built and in the counterfactual, as the patches did before #139).

**Dry run here** on A4's stand-in (same game, header and size, made-up probabilities) under an 8
GiB cgroup cap, 4 cores: every step end to end at small sizes, then at full size where the
stand-in's time means something. A table run of the split (6,000 hands, 4 workers) took 470 to
496 seconds (2.9 hours for the 22), 0.50 GiB of private memory over every process; LBR6 fcpa6
430 hands a second a thread (20,000 deals in 75 seconds), wide-T 8.4 (20,000 deals about an
hour), both 0.46 GiB; the harvest 11 minutes for the five lineups. The stand-in's figures (it
loses about 450 bb/100 to B0) mean nothing. Projected on the Mac: 7 to 9 hours in all, each
step under 12 hours; the bank's build is the one whose time on Mark 3 is unknown (the lab's took
1.7 hours), flagged at 12 hours; its heaviest solve, the lab bank's slowest turn spot, took 876
seconds on 4 threads at 1.25 GiB here. Disk: the harvest trims each lineup's file at once to
the candidates the build uses and deletes it (the same `cand.jsonl` byte for byte as mixing the
five full files, 6.9 GB on the stand-in), so at most one lineup's file is on the disk; 6 GB free
is enough, 8 comfortable (Kevin has about 12). Records: `runs/s0/mac_mark3/dryrun/`.

## S1a: the dense layout with the full average, Kevin's four conditions (2 Dec 2026)

Kevin's decision of 2 Dec, item 1 (`ROADMAP.md`, section 13, "Decided by Kevin, 2 Dec 2026"),
for Manager Fred. $0, this container's 4 cores. Write-up
`runs/phase8b/s1a/full_average/RESULT.md`; pre-registration `declared.md` (committed before
the run); code `blueprint` (`training.dense` is now `{}`, the full average everywhere; the
snapshot mean is refused) and `tests/dense.rs`.

**All four conditions pass, so the $10 no-worse run is skipped** (Kevin: skipped if (a) holds).

- **(a) Equivalence, exact.** Every regret and strategy sum bit for bit with the index's run on
  one thread. Covered: 2, 3 and 6 players; the cloud trainer's settings and floats; limps off
  and on; the test bucketer's counts and k200's; and `six-lean` at full size on built k10
  tables (100 big blinds without limps, 50 with them: at 100 with limps the arrays are 15.3 GB,
  more than this container). The strategy file and weights are byte for byte the same.
- **(d) Checkpoint recovery, exact.** Two stops and resumes are the run in one session; the
  trainer itself on built tables too.
- **(b) D**, the free check's index spec with `"dense": {}`, 64M iterations on 4 threads.
  - BR6 +4.54 ± 1.20 bb/100, against I's +3.89 and A's +5.51. D minus I +0.64 and D minus A
    -0.97, inside the ±4.2 bar.
  - LBR6-wide-T: D minus I +22.8 ± 9.9 paired, z +2.30, inside the 2.5 SE bar.
  - A post-hoc control: A, the second index run, read on the same deals, minus I is +28.4 ±
    10.8 (z +2.62), and D minus A is -5.6. LBR6-wide-T moves between two training runs about
    as much as with the deals, so a single reference run makes a tight bar.
  - The free check's wide-T reading of the snapshot mean (C minus I, z +2.56) was within that
    spread (C minus A -3.1 ± 11.1). The snapshot mean's drop rests on BR6 (+43.3 against +3.9
    to +5.5), which stands.
  - Proposed for Kevin's new rule: an LBR6-wide-T bar against two reference runs, not one.
- **(c) Memory.** 2.44 GB resident at the end, under the declared 2.85 GB (the model's 2.09 GB
  of arrays plus I's 0.50 GB base, plus 10%). The peak with the export was 3.09 GB (I: 1.10
  and 1.72 GB).
  - Projected to k200: about 37.5 GB in training and 54.5 GB at an export, a margin of about
    73.5 GB on the 128 GB machine.
  - That is more than the index: Mark 3 was resident at 11.65 GB with a 32.6 GB peak.
  - With everyone's limps the k200 arrays would be 259 GB.
- **Reported:** 1.56 to 1.61 times the index's iterations a second (25,240 against 16,200 and
  15,706); checkpoints of 1.92 GB against 0.56 GB.

**Prepared, not launched:** the k200 speed bench, at Kevin's $1 cap
(`runs/phase8b/s1a/full_average/BENCH.md`, with the brief for Kevin's Mac). It trains Mark 3's
spec with `"dense": {}` to 64M on Mark 3's machine, to read speed, memory and the 35 GB
checkpoint's save against Mark 3's calibration, segment by segment. About $0.71.

## Range floors: built, and the lab count (2 Dec 2026)

ROADMAP 4.1 item 3 (IDEAS B1), Manager Fred's #29. $0, this container. Write-up:
`runs/phase8b/s1a/range_floors/RESULT.md`. Code: `engine/crates/search/src/floor.rs`.

**Built, off by default.** A floor `f` mixes `f` of an opponent's range at the street's start
back in, by mass. Nothing is changed bit for bit when it is off. Only opponents are floored.
After the flop the opponent's range is pruned first, then floored, and the solve takes it whole.
The floor is in three places:
- the heads-up agent: `--range-floor F`, at every street and at the preflop search's root;
- the table preflop search, at its root;
- the six-max primitive for S4: `table::RangeFloor`, `replay_with`, `ranges_at_with`.

Nothing was played with a floor on (Kevin's rule of 2 Dec 2026).

**The lab count** (`search table-ranges`). The file was the free check's k10 index file I. There
were 2,000 hands per bot: one seat a bot, five the blueprint, every range replayed with the
blueprint as the model.
- Off-model bots: the real hand was at weight 0 in 26% to 47% of looks and out of the solve in
  51% to 80%. The figures by bot: random, minraise, raise, call and mixed, across the flop, the
  turn and the river.
- `tag`: 0% to 1.4% at 0 and 3% to 6% out of the solve.
- The blueprint as the control: 0% at 0 and 0.3% to 0.8% out of the solve.
- With any floor (0.5%, 2% or 5%): 0 at weight 0, and 0 out of the solve.

**The floor's cost is solve time.** On pots of two, the opponent's combos go from a median of 277
to 1,128 on the turn. Solves take 1.75 times as long over all spots on the turn (2.7 times at the
median spot) and 2.3 times on the river. The longest floored turn was 8.5 s against 6.4 s, on 4
threads. The effect on strength is unknown, and the floor stays off until judged.

**The Slumbot count** needs Phase 6's 512M heads-up file (not in this container) and a replay of
`phase7_slumbot`'s 42,000 hands, which carry Slumbot's cards. The note is in the write-up.

## S1a: the k200 speed bench of the dense layout (2 Dec 2026)

Kevin approved this bench with a $1 cap (Kevin's decisions after the S1a free check, item 1).
Plan: `runs/phase8b/s1a/full_average/BENCH.md`. Result: `BENCH_RESULT.md` in the same folder,
raw files in `bench_result/`.

- Mark 3's spec with `"dense": {}`, on a c4a-highcpu-64 Spot machine, 64M iterations. No
  preemption, exit 0, about $0.42.
- **Speed:** on the training alone, from 1M to 64M, dense is 1.92 times the index (481,000
  against 249,900 iterations a second). The gain falls from segment to segment: 2.35, then
  2.02, then 1.72. The speed after 64M wasn't measured.
- **Memory:** peak 29.1 GB at the 64M export, resident 9.2 GB in training. That is far inside
  the 37.5 and 54.5 GB bounds, which stay the planning figures.
- **Checkpoints:** 35.3 GB, 41 to 45 s each. That is over the 30-second Spot warning, a plan
  item for S1b.
- **Sanity:** the change between stages matches Mark 3 (0.1392 and 0.1239, against 0.1399 and
  0.1232). Pruning hadn't started by 64M.
- Reported, not judged. No decision follows on its own: it feeds the choice of layout for
  S1b's training.

## cfr: plain pruning freezes in-support actions; importance-weighted pruning (3 Dec 2026)

Manager Fred's #36 and the cfr PR he approved. $0, this container. Write-up:
`runs/phase8b/cfr_pruning/RESULT.md`. Code: `engine/crates/cfr/src/mccfr.rs` (`Pruning`),
`tests/pruning.rs`, `tests/parallel.rs`, `examples/pruning.rs`; README "Pruning".

**The question.** The four-thread Leduc pruning check (`tests/parallel.rs`: -10,000, warm-up
100,000, probability 0.95, linear to 400,000, 4M iterations, bound 2.5e-2) failed now and then
(1 run in 50 above the bound). The guess was stale averages under pruned actions.

**Stale averages: refuted.** One thread, deterministic, with an instrumented copy of the solver
(bad seeds 53, 40 and 2; good seed 41). Averaging the same regret paths four other ways fixed no
bad seed (seed 53: 2.50e-2 became 2.51e-2 to 2.89e-2).

**The cause: frozen regrets of actions the equilibrium plays.** -10,000 lies inside their regret
noise (without pruning they reach -20,800 by 4M and recover; the noise grows like sqrt(t)). Once
below the line, an action's regret moves only in the 5% of unpruned traversals. On the bad seeds
54% to 65% of player 0's best-response gain sits in one set (a jack facing a check-raise in
round 1). The average folds 95% there; the best response calls or re-raises, actions skipped in
44% to 48% of the set's visits after the warm-up (regrets at the end -3,100 to -10,400). More iterations make it worse, and Leduc's clearly dominated actions lose no
faster than the in-support ones wander, so no threshold separates them.

**The remedy: importance-weighted pruning** (`.importance_weighted()`, off by default, bit for
bit unchanged when off). Unpruned traversals weight the regret updates that pruned ones skip by
1 / (1 - p), once per traversal, so the expected regret update is the unpruned one. Averages are
unchanged (also weighting them added nothing measurable). No extra traversal work.

**The figures** (the committed code, `cargo run --release -p cfr --example pruning`). Leduc,
the test's settings, one thread, seeds 1 to 200, each seed under all three:

| Pruning | Mean | sd | Max | Over 2.5e-2 | Over 1.8e-2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 1.073e-2 | 0.81e-3 | 1.326e-2 | 0 | 0 |
| Plain | 1.454e-2 | 3.91e-3 | 3.961e-2 | 6 | 23 |
| Importance-weighted | 1.113e-2 | 1.10e-3 | 1.503e-2 | 0 | 0 |

- Paired by seed: plain minus importance-weighted +3.41e-3 ± 0.28e-3; importance-weighted minus
  none +0.40e-3 ± 0.10e-3 (the extra variance's price).
- Plain's six seeds over the bound (53, 103, 110, 127, 144, 179) end at 1.13e-2 to 1.24e-2.
- 4 threads, the test's run, 200 times with the option: mean 1.141e-2, max 1.550e-2, none above
  1.8e-2. Plain, 50 times: max 2.83e-2, one above the bound.
- The same time a run on one core for all three (8 to 9 s).

**The tests**, as approved: the four-thread check uses the option with every assertion kept
(2.5e-2, the value, the 0.95 share, pruned actions > 0); one-thread checks of the option on seeds
53 and 110; plain pruning keeps a one-thread Leduc check on seed 1 (1.44e-2: one seed, not proof
that -10,000 is safe), its Kuhn convergence test, and its determinism, dense and checkpoint tests;
a test that the weight counts each traversal once (the probe, and this PR's first draft, squared
it on a pruned action under another: a bias this test catches).

**The trainer** builds the same solver with plain pruning. Lab check on the free check's two 64M
k10 runs: at -3M pruning catches almost nothing (943 of 9.5M pairs, none preflop, 250 of 7.3e9 of
the average weight). Projected with noise growing like sqrt(t), the turn's in-support extremes
reach the line late in S1a's 1,024M on k10 (about -3.1M), about -0.7M on k200: a tail risk late in
long runs, absent at lab scale. Phase 6's blueprint (plain pruning, 512M) is not re-judged.

**Next:** whether S1a's paid run uses importance-weighted pruning is Kevin's decision before it.
The $0 lab A/B for it (a threshold that fires in the lab, plain against importance-weighted on
the same seeds, BR6 on both, and how much pruning fired) gets its own entry, written before it
runs.

## S1a: plain against importance-weighted pruning on the lab, declared (3 Dec 2026)

Manager Fred, 3 Dec 2026: evidence for Kevin's choice before S1a's paid run. $0, this container.
Written before either run started; the full declaration is
`runs/phase8b/s1a/pruning_ab/declared.md` (with the specs and `run.sh`). Reported, not judged.

- **The runs:** the free check's k10 index spec (S1a's settings scaled by 1/16, seed 1, 4
  threads, 64M iterations) with the threshold at **-300,000 big blinds** instead of -3M, so that
  pruning fires: P plain, W importance-weighted. Floor unchanged (-3.1M).
- **Why -300,000:** at 64M the free check's runs I and A play actions down to -0.63M on the flop
  and -1.47M on the turn, with run-to-run noise reaching -299,000 and -785,000. -300,000 sits
  inside the turn's noise and at the flop's edge, as -10,000 sits in Leduc's.
- **Read:** how much pruning fired (traversals, actions, the share below the threshold by
  street); what it froze (pairs below the threshold that the run's average plays at 1% or more);
  BR6 on both 64M files with the free check's settings and seeds (1,301,907 and 1,301,908),
  next to I (+3.89 ± 1.19) and A (+5.51 ± 1.19); training time.
- **The trade-off** is T29 in `ROADMAP.md`, section 7 (to Kevin, cost unknown at scale).

## cfr pruning audit: the Leduc experiments, declared (3 Dec 2026)

Manager Fred's audit brief, items 4 to 6: settle importance-weighted pruning (IW) before any paid
run. $0, this container. Written before any of them ran; the full declaration, with the
criteria, is `runs/phase8b/cfr_pruning/audit/declared.md`.

- **Frozen-policy estimator test:** five frozen Leduc states (seeds 53, 110 and 1; one with a
  line at -2,000 for nested cases; one with a set edited into regret matching's uniform fallback;
  one with integer regrets and a floor), p 0.95 and 0.90, both players, 2M independent
  traversals per mode (none, plain, IW with the probe's "mode 3" averages), against exact
  expectations from a full-width walk. Read per category (pruned, nested, descendant, sibling,
  fallback, the other player's sums under pruned actions): the expected update relative to
  none's, z-scores, variance. A for the traverser's regrets is read as confirmed only on the
  criteria stated there.
- **Leduc tails:** none, plain and IW at p 0.95, seeds 1 to 1,000 paired, the test's settings,
  failure above 2.5e-2; freeze episodes of in-support pairs; the main conclusion ("IW fails less
  often than plain, with a lower p99") confirmed on fresh seeds 1,001 to 1,500 by a stated test.
- **Screen:** plain with a floor at 1.033 times the line, IW with that floor, IW at p 0.90, and
  IW with mode 3, on seeds 1 to 200 first, with a stated drop rule; survivors to 1,000 seeds. Not
  run, with reasons: a scaled threshold, VR-MCCFR baselines, a fix for the uniform fallback.

## cfr pruning audit: is pruning worth keeping? The savings, declared (3 Dec 2026)

Kevin's refocus (relayed by Manager Fred): compare **none**, **plain** and **importance-weighted
(IW)** pruning on compute saved at matched quality, with his provisional bands (under 5%:
strongly favour none; 5 to 15%: needs real evidence; 15 to 30%: worth serious consideration; over
30%: prioritise validating the corrected pruning). $0, this container; every figure is screening.
Written before any run below; the full declaration is
`runs/phase8b/cfr_pruning/audit/savings_declared.md`.

- **The Leduc experiments above now run only if pruning survives this step** (the production
  estimate at 5% or more).
- **Already recorded:** Mark 3's stage log (plain at -3M, k200, to 4,096M) has nodes touched and
  pruning's counters at every stage: nodes and pruned actions per iteration by interval, and an
  upper bound on the saving from the fall in nodes per iteration after its peak.
- **Lab branches:** the A/B's P and W at 64M, and the free check's second run (effectively
  unpruned), loaded and run on 4 threads with pruning switched: on and off at P and W (ABBA, 2M
  iterations a part); a ladder at the unpruned state (none; plain at -3M, -1M, -300,000,
  -100,000, -30,000, -10,000; IW at -300,000 and -30,000; 1M a part, each twice). Read: iterations
  a second, CPU-hours per million iterations, nodes per iteration, pruning rate, pruned actions,
  memory, and by street in separate counted parts. Mapped to production through nodes saved per
  pruned action at Mark 3's pruning rate, with Mark 3's bound as the ceiling.
- **The threshold** (step 3): plain at -3M only; IW's candidate -30,000 on the lab (a decade above
  the A/B's line) gets a lab training run only if plain's production estimate is under 15% and IW
  at -30,000 saves at least 5 points more than at -300,000.
- **Option B** (a branch of Mark 3's own late checkpoint on the 64-core machine) is costed, not
  launched.

## S1a: plain against importance-weighted pruning on the lab, the readings (3 Dec 2026)

As declared above (`runs/phase8b/s1a/pruning_ab/declared.md`); readings in `RESULT.md` beside
it. Reported, not judged; one run an arm, so a screen in `EVALUATION.md`'s terms.

- **Pruning fired** in 95.0% of traversals after the warm-up in both: 19.8 (P) and 20.2 (W)
  actions pruned an iteration. Below -300,000 at 64M: preflop 0.03%, flop 0.22%, turn 0.39% (P)
  and 0.43% (W) of prunable pairs. W has 117 flop and 170 turn pairs at the floor, P none (IW
  keeps a pair below the line falling at its unpruned rate). No uniform fallback, nothing at the
  32-bit cap in either. Read from the checkpoints: `train` logs no pruning counters (a
  deviation from reading 1, found before any reading).
- **Played pairs below the line** (average 1% or more, set weight 1,000 or more): P 0, 26, 326
  and W 0, 25, 379 (preflop, flop, turn), at sets 8,000 to 100,000 times lighter than average.
- **BR6:** P +4.74 ± 1.18, W +4.04 ± 1.18 bb/100; **W minus P -0.69 ± 1.67** (z -0.41), next to
  the free check's I minus A, -1.61 ± 1.68 (two runs of one spec).
- **Time:** P 3,350 s, W 3,373 s (IW 0.7% slower for the same nodes); about 15% less than the
  free check's I and A (3,952 and 3,961 s), which pruned almost nothing at -3M, with about 10%
  fewer nodes an iteration. One run each, on different days: indicative only.

## cfr pruning audit: is pruning worth keeping? The readings (3 Dec 2026)

As declared above (`savings_declared.md`, `declared.md`, `iw30k/README.md`); the report is
`runs/phase8b/cfr_pruning/AUDIT.md`. $0, this container; every figure is screening in
`EVALUATION.md`'s terms. **Recommended: no pruning in S1b, by route A** (Kevin decides; `ROADMAP.md`
T29 and section 13, item 30).

- **Savings at lab states** (branches, each arm twice, reversed): at -300,000, P64 15.8% of CPU
  and 20.1% of nodes, W64 16.1% and 20.5%. The A64 ladder, nodes: -3M 1.7%, -1M 8.7%, -300,000
  20.9%, -100,000 36.7%, -30,000 60.1%, -10,000 70.6%; CPU about 0.8 times as much. IW saves as
  much as plain at the same line. No memory saved.
- **The production estimate** (A64's nodes per pruned action at -1M times Mark 3's pruned actions
  by interval; Mark 3's fall below its peak as the ceiling): over the calibration from 128M to
  4,096M, as declared, 6.7% of nodes (ceiling 14.6%), so step 4 ran. To Mark 3's 1,024M stage,
  the stop rule's file, 1.9% (ceiling 0), about 1.5% of CPU; S1b is expected to stop at about as
  many visits a set. **Under 5% for S1b**: about $1 of its $56 central.
- **IW at -30,000** (one lab run, triggered as declared): 22.1% less training time than W to 64M;
  BR6 +6.97 ± 1.27 at 64M and +8.53 ± 1.22 at 83M (matched compute), **4.48 ± 1.70 above W
  (z 2.64)**. A screen pointing to a loss.
- **Frozen-policy test:** IW's traverser regrets have the unpruned expectation (exact R 1 in every
  category; sampled within 2.57 SE); plain's are 1 - p times it under pruned actions. Variance
  below the line: IW 1 / (1 - p) times none's, plain 1 - p times. Strategy sums under pruned
  actions: 63 to 79% of the unpruned amount in plain and IW (the committed mode 2), 100% in mode 3.
  The uniform fallback is biased under both. Class A confirmed, with one reading changed after
  the data (the walker's chi2/df pooled per state, 0.99 to 1.11). Deviation: the parallel jobs
  shared the process-wide mode 3 switch; rerun one at a time.
- **Tails, seeds 1 to 1,000** (4M, failure above 2.5e-2): none 0, plain 28, IW 0; p99 1.30e-2,
  2.94e-2, 1.47e-2; IW minus none +4.94e-4 ± 0.45e-4 (4.6%). **Fresh seeds 1,001 to 1,500
  confirm the declared conclusion:** plain 7 of 500, IW 0 (one-sided Fisher p 0.008), p99 2.54e-2
  against 1.54e-2. Quiet timing (seeds 1 to 10, one run at a time): plain -2.4% ± 3.2% and IW
  -5.6% ± 2.2% of CPU against none.
- **Screen** (drop rule as declared): all four passed stage 1 (seeds 1 to 200) and ran to seed
  1,000. Failures and exploitability at 4M above none: plain with a floor at 1.033 times the line
  (D) 1, 9.1% (plain without it: 28, 36%); IW with that floor (E) 0, 3.7%, freeze episodes p90
  30,000 iterations against none's 290,000, but 71% fewer pruned actions than IW; IW at p 0.90
  (F) 0, 3.1%; IW with mode 3 (C3, C's regrets exactly) 0, 4.0%; IW 4.6%. Against IW, paired:
  D +7.5 SE, E -2.2, F -3.3, C3 -3.7. Post-hoc and unconfirmed on fresh seeds; they do not change
  the recommendation.

## S0: training noise measured, a method proposed and calibrated (3 Dec 2026)

Manager Fred's task after Kevin's independent statistical review: our gates count the
evaluation's noise but not the training's. $0, this container. Write-up: `EVALUATION.md`
(proposed for Kevin; ROADMAP 2.11). Records: `runs/s0/evaluation/` (`declared.md`, written and
committed before the runs at 11949b3; `variance.py`, `calibrate.py` and their outputs;
`crn_leduc.log`; `audit.md`; `literature.md`). Code: `engine/crates/cfr/examples/crn.rs` (a
measurement, not part of the solver).

**Checked.** The ± of `runs/phase8b/s1a/full_average/RESULT.md` is the paired SE over the
3,000 deals, recomputed from the per-deal rows: A minus I +28.37 ± 10.81, D minus I +22.75 ±
9.89, D minus A -5.61 ± 11.14. I, A and D are three trainings of one algorithm (4 threads; D is
the index's algorithm bit for bit on one thread), so these differences are training noise.

**D2, training noise per metric** (post hoc, method declared before the script ran): a run's
score is the algorithm's mean plus a training effect (sd σ_T) plus evaluation error. σ_T by the
method of moments, 95% interval by test inversion.

| Metric | Runs | σ_T (95%) | Evaluation sd a run |
| --- | ---: | --- | ---: |
| LBR6-wide-T A6, 3,000 deals | 3 | 13.0 (2.5 to 94) | 7.5 |
| LBR6-wide-T all-in equity | 3 | 10.6 (0 to 93) | 9.8 |
| BR6 | 3 | 0 (0 to 5.0); 0.81 if all of the spread is training | 1.19 |
| LBR6 fcpa6, 40,000 deals | 2 | 0 (0 to 14) | 1.23 |
| Arena, A among five I, 400,000 deals | 2 | 0.21 (0 to 4.0) | 0.29 |

Heads-up 20bb LBR `b56_14`, from Phase 5's three independent pairs of runs: about 1.0 (0 to
5.7).

**D1, matched seeds (Leduc)** (`crn.rs`, seeds 201 to 300, 1M iterations, one thread, 1,000
runs): the correlation of exploitability with `base` on the same seed is, with sequential
streams, +0.02 (`rmplus`) and +0.04 (`linear`); with streams keyed on the history, +0.17 (95%
-0.03 to 0.35) and -0.02 (-0.21 to 0.18). `base` on another seed: +0.10 and +0.05. Under the
declared rule (keyed r ≤ 0.2 on both), matched seeds are dropped and runs of different
configurations are treated as independent. Keyed streams don't change accuracy (`base` 2.202e-2
keyed, 2.172e-2 sequential, Welch z 1.24). Against the declaration's guess, the control
`linavg` (same draws, only the averaging weights differ) correlates only +0.20 and +0.27: the
spread of the average's exploitability depends on the weighting more than on the sampled path.

**Calibration** (`calibrate.py`, 200,000 simulated comparisons a cell):
- One run against one, read on the evaluation SE alone (today), passes a no-better
  configuration 10.5% of the time at z ≥ 2.5 on LBR6-wide-T (σ_T 13), 2.0% to 2.6% on BR6,
  LBR6 fcpa6 and the arena at their point estimates, and 14% to 27% at their high values.
- A pooled two-sample t of candidate runs against a bank of reference runs holds 2.43% to 2.59%
  at a nominal 2.5%, and 0.59% to 0.67% at 0.62%, in every case.
- Candidate runs noisier than the bank (twice the σ_T) push the pooled t to 4.7%; a guard
  (Welch when the candidate's sd exceeds 1.5 times the bank's) holds the three-look procedure
  at 5.3% there, at no cost when the variances are equal.
- Looks at 1, 3 and 5 candidate runs with a per-look level of 0.0107 keep the overall false
  PASS at 2.5%.
- Runs per arm for 80% power at one-sided 2.5%: LBR6-wide-T at a 20 bb/100 margin, 4 (σ_T
  2.5), 10 (13), 39 (30); BR6 at 4.2, 4; LBR6 fcpa6 at 5, 3; the arena at 1, 4.

**Audit** (a helper session, cited lines checked here): every blueprint was trained once per
arm on training seed 1; "fresh seeds" meant evaluation seeds (Phase 5's "12 seeds" are arena
deal seeds). No adopted decision rests only on a case-B reading that could be training noise.
Can't tell: Phase 5's bucket half, OCHS, linear weighting, 200 over 50 buckets in play (leans
robust), and others (`EVALUATION.md`, section 4). Every case-A promotion and failure stands.

**Literature**: the review's "Gibson et al. 2012 (NIPS), five runs" holds in substance (five
runs, 95% bars), but that paper's authors are Gibson, Burch, Lanctot and Szafron; the
five-author list with Bowling is the AAAI 2012 paper, which also uses five runs.

**Next**: E1 and E2 below; then the counts of `EVALUATION.md` section 7 from the measured σ_T.

## S0: E1 and E2, the lab bank, pre-registered (3 Dec 2026)

Written and committed before any bank run starts. $0, this container's 4 cores. The reason and
the method: `EVALUATION.md`, sections 3, 5, 7 and 8. Kevin's Mark 3 zip comes first if it
arrives: the bank pauses between steps and resumes.

**E1, the runs.**
- **Members B1 to B5**: D's spec (`runs/phase8b/s1a/full_average/dense.json`: `six-lean`,
  100bb, k10, the cloud trainer's settings scaled by 1/16, dense layout, full average, 4
  threads), with the training seed set to 1,300,901 to 1,300,905. Nothing else changes.
- Each member is trained by `blueprint train` to 16M, then resumed to 32M, then to 64M, keeping
  `strategy-16000000.bps` and `strategy-32000000.bps` for E2. The binaries' sha256 and the
  commit are recorded.
- With I, A and D (the same algorithm, training seed 1) the bank has K = 8.

**E1, the readings**, for every run (I, A and D only where missing). Seeds are the free
check's, so every run is read on the same deals:

| Reading | Settings | Seeds |
| --- | --- | --- |
| BR6 | 256M iterations on 4 threads, 1M valuation hands | 1,301,907; 1,301,908 |
| LBR6-wide-T | 3,000 deals, per-deal rows kept | 1,301,909; and the re-read of all 8 runs on fresh deals, 1,300,911 |
| LBR6 fcpa6 | 20,000 deals a seed, per-deal rows kept | 1,301,905; 1,301,906 |
| Arena | the run at one seat among five I, 400,000 deals, shared randomness; plain and AIVAT, AIVAT reported beside | 1,301,903 |
| Training tables | `compare.py` against I on each of the seven tuning tables, as the free check's `tables-C-*` | 1,301,910 to 1,301,916 |

**E1, the analysis**, fixed now:
- `variance.py`'s method (D2) for each metric, K = 8: the scores listed one by one, σ_T with
  its 95% interval, and the evaluation sd a run.
- Arena and tables: each run's contrast with I.
- Sensitivity: B1 to B5 alone (one layout, distinct seeds).
- LBR6-wide-T's two deal sets: the correlation of the 8 runs' scores. Training effects of σ_T
  13 against 7.5 of evaluation error would give about 0.75; none would give about 0.
- Then `calibrate.py`'s tables 3 and 4 again with each metric's measured σ_T (point and upper
  95%).

**E1, what it decides** (proposed for Kevin's framework, 2.11):
- The run counts of `EVALUATION.md` section 7 per metric.
- Whether LBR6-wide-T can be a primary metric of a lab case-B comparison: yes if 80% power at a
  20 bb/100 margin needs at most 5 runs an arm at the measured point estimate. Otherwise it is
  a safety metric (non-inferiority) at lab scale.
- Nothing is promoted or rejected by E1.

**E2, σ_T against the budget**: B1 to B5's 16M and 32M files, read on LBR6-wide-T (1,301,909,
3,000 deals) and LBR6 fcpa6 (1,301,905, 20,000 deals). BR6 on the 16M files only if E1's BR6
shows σ_T above 1. Read: σ_T at 16M, 32M and 64M (K = 5 at each), and the slope of log σ_T
against log iterations. A slope near -0.5 means the noise falls like the visits a node gets,
the first evidence on transfer to Mark 3's 0.74 iterations per information set (the lab's is
0.85).

**Cost**: training 5 x 0.7 h; readings about 1 h a member, plus 1.2 h for the fresh re-read
and about 2 h for E2. About 10 to 13 container-hours.

**Amendment, before any bank run (3 Dec 2026).** The strategy files of I, A and D and the k10
tables were in the free check's container and are not in this one.
- The k10 tables are rebuilt here: `abstraction-build build --out /root/abstraction/k10
  --buckets 10` (seed 1, default settings). The same seed gives the same tables across runs and
  thread counts (the crate's tests); byte equality with the free check's tables can't be
  checked, since their files are gone. Their checksums are recorded with the results.
- The trainer's code for this spec is unchanged since D's run (#145) except #148, which is bit
  for bit unchanged with its option off (the default; `dense.json` doesn't set it).
- **I, A and D enter with their stored readings only**: LBR6-wide-T on 1,301,909 and BR6 (all
  three), LBR6 fcpa6 on 1,301,905 and 1,301,906 (I and A). D's fcpa6 and the fresh re-read of
  I, A and D can't be taken.
- **A sixth training, R**, training seed 1,300,906 (held in the allocation for more members),
  the same spec, trained and kept like B1 to B5. It replaces I as the fixed reference of the
  arena (each of B1 to B5 at one seat among five R, 400,000 deals, seed 1,301,903) and the
  training tables (`compare.py` of each B against R, seeds 1,301,910 to 1,301,916). R's own
  training effect is common to every contrast, so it cancels from their spread. R is read as
  a member on every other metric.
- **K per metric**: LBR6-wide-T on 1,301,909 and BR6, 9 (I, A, D, B1 to B5, R); LBR6 fcpa6, 8 (I,
  A, B1 to B5, R); the fresh LBR6-wide-T re-read (1,300,911), 6 (B1 to B5, R); arena and
  tables, 5 contrasts with R. The two wide-T deal sets are correlated over those 6 runs.
- **Sensitivity**: B1 to B5 and R alone (one build of the tables, one set of binaries) beside
  the pooled K, on every metric. If the new runs' mean on wide-T (1,301,909) or BR6 differs from
  I, A and D's mean by more than 2.5 times the SE of that difference (computed with the
  measured σ_T and evaluation errors), the stored runs are reported but not pooled.
- **E2** reads R's 16M and 32M files too (K = 6 at each budget).
- Order: R first (the arena and tables need it), then B1 to B5; each run's readings follow its
  training. Cost: about 1.5 container-hours more.

## Capture benchmark: direct against mss (3 Dec 2026)

`tools/capture_diag.py --channels direct,screen:mss --hands 6 --seed 1 --stability 1`, Linux,
rapidocr, 12 layouts, 840 pictures per channel. Both channels: 99.30% of 25644 fields correct,
2 incorrect, 177 missing; 778/840 complete states (92.62%). mss against the picture as drawn:
25644 fields the same. Capture 22.4 ms median, 30.5 ms p95, 0 stale grabs; end to end 874 ms
median (mss) against 821 ms (direct), OCR the bulk. Failures start in the reader, never capture:
hero cards before learning 150, reader not isolated 25, layout 4. The stability figure (1417
fields differ, mostly bets) compares a read with the hand memory against one without, so it is
not yet a frame-stability measure. Camera arm blocked. `runs/capture_bench/2026-12-03_direct_mss/`.

## Camera work consolidated: one plan, one scorer (3 Dec 2026)

Kevin approved merging the two camera branches (the capture benchmark, R1 to R16, and Stage 1 of
`CAMERA.md`). The audit came first (`runs/capture_bench/CONSOLIDATION.md`); the plan is now
`CAPTURE_REQUIREMENTS.md` alone. Code: the simulated camera became capture channels
(`camera:PROFILE`, normalized; `camera:PROFILE:raw`, unmodified); `tools/fieldscore.py` is the
one scorer for screen, simulated and real images; a picture nobody read (refused by the gate,
or no usable photo) is scored as an empty read, so every figure is over all submitted pictures;
`camera_bench synth` sends simulated photos through the same import as iPhone photos;
`camera_eval.py` and `camera_record.py` removed as duplicates. Nothing in `app/recognition`,
`app/vision`, the engine or the screen capture changed.

Checks, in this container: the screen-path self-test (`--layouts wireframe,green --hands 12
--seed 1`) gives `main`'s counts exactly; the camera self-tests through the channel give the
pre-consolidation commit's (uvc-clean and phone-nominal, 13/13 instructions on each layout,
fields in `runs/capture_bench/2026-12-03_synthetic_stage1/`); the full Python suite 1,695
passed, 0 skipped, 1 failed: `test_solver_keeps_to_its_time_budget` (an 80 ms budget, 1
iteration) with the load average at 9 to 14 on 4 cores from the runs beside it; the solver is
untouched. The direct-against-mss rerun (`runs/capture_bench/2026-12-03_direct_mss_consolidated/`): mss
against the picture as drawn, 0 worse, 0 better, 25644 the same, so the finding holds. Its
absolute figures moved from the original's by 9 missing fields (186 against 177, 776 complete
states against 778; 2 incorrect in both), alike on both channels, with no reading code changed:
the original's own commit, run in this container, gives the rerun's reads exactly, so the 9
fields come from the machine the original ran on (that folder's README). No saved-read fixtures are in the
repository, so `tools/replay_reads.py` had nothing to replay; nothing it reads changed.

## S0-min: the training smoke test, built and rehearsed (3 Dec 2026)

The S0-min row's "miniature training smoke test before the first paid run": the first half of
S1b's free check (ROADMAP section 8). $0, this container. Files: `runs/s0/smoke/` (README,
`PREREG.md`, `REHEARSAL.md`, `rehearsal/`); the harness `tools/smoke_test.py`, tested in
`app/tests/test_smoke_test.py` on a stand-in trainer.

- **Built:** one command trains a lab-bucket blueprint on a given tree for minutes, through
  the paid run's trainer contract, and reports:
  - convergence (the stop rule's readings);
  - peak memory against `blueprint size`'s model;
  - checkpoint recovery: stopped by SIGTERM and resumed, bit for bit on one thread, with a
    negative control on two threads;
  - the full run's cost, projected from a bench against Mark 3's algorithm on the same tables.
  The limp rule, the layout and the pruning are inputs, not built in.
- **Pre-registration:** a stub until Kevin decides limps and pruning. Seeds `s1b-free-check`,
  1,302,301 to 1,302,400, registered in `seeds.json`.
- **The comparison against the current best** (the free check's second half) is a TODO with
  its inputs listed. Not run: it depends on the limp choice.
- **Rehearsal** on today's tree (the menu's limps, dense, Pluribus's pruning, k10 tables, 16M
  iterations on 4 threads). A rehearsal of the harness only, not the free check. Exit 0, no
  flags:
  - the change at 2M, 4M, 8M and 16M: 0.1559, 0.1331, 0.1127, 0.0978;
  - memory 0.91 of the model in training and 0.92 at the peak;
  - recovery exact (stopped at 551,572), and the control differs;
  - the bench: dense 1.44 times the index at k10;
  - projected cost: 0.72 hours, about $1.09 on the 128 GB Spot machine.
- **Found:** everyone's limps with the dense layout need 15.32 GB of arrays even at k10, more
  than this container. The harness refuses the run before training. For limps B or D the free
  check needs k5 tables (8.90 GB), the index layout, or a bigger machine (`PREREG.md`,
  "Memory").

## S1a: limps without the whole tree, pre-registered (2 Dec 2026)

For Manager Fred, on Kevin's decision of 2 Dec 2026 (limps: option A deferred until $0 lab
experiments measure the EV lost to limps). $0, this container's 4 cores; a measurement, so no
agent is promoted, nothing is tuned and no default changes. Written before any evaluation run;
only the lab files' training had started. Write-up `runs/phase8b/s1a/LIMP_ALTERNATIVES.md`,
scripts and results `runs/phase8b/s1a/limp_alternatives/`. Opponents: the seven training tables
(`TUNING_TABLES`), the arena's bots and LBR6-wide-T only; never the held-out tables, never
LBR6-wide-H.

**Agents.** Four lab blueprints of the same game (six-lean, 6 players, 100bb), the same k10
tables (built here: river `dcea9e9f1c2c1500`, turn `b472b71710cced64`, flop `2e5a07f7749f10bd`)
and the free check's training settings (seed 1, 4 threads, linear 437,500 to 17.5M, pruning
from 8.75M at -3M with 0.95, floor -3.1M), differing only in the spec's `limp`:

| Agent | `limp` | What it is | Slots at k200 (`blueprint size`) |
| --- | --- | --- | --- |
| S | `small_blind` (the default) | Mark 3's tree: a limp by any other seat is read as the 2.5bb open | 2.94 billion (1.00x) |
| L | `everyone` | full support (options B and D) | 21.52 billion (7.32x) |
| F | `first_in` | alternative (iii): one limper, no limp behind (a second limp read as the raise) | 6.36 billion (2.16x) |
| M | `merged` | alternatives (ii) and (v): every limp, the limp lines' postflop shared by flop start (imperfect recall) | 7.33 billion (2.49x) |

**Matched compute.** S trains 64M iterations in one session; its CPU seconds C_S (user plus
system of the trainer, all threads) are the budget. L, F and M train to 8M and 16M in two
sessions, then one session to N = 16M + (C_S - C_16M) / r, r the CPU seconds an iteration of
their 8M to 16M session, rounded down to a whole million. Tolerance: each total within 5% of
C_S; one more session if under, reported as is if over. Iterations and CPU seconds are reported
for each.

**E1, the tables (the main figure).** `limp_tables.py` (compare.py's paired duplicate
comparison, replayed 6 times, 100bb, 4 jobs; nothing in `tools/` changes): L, F and M each
against S at each training table, 20,004 hands a table; seeds 1,301,701 plus the table's place
in `TUNING_TABLES` (the same deals for the three). If the first run takes over 12 minutes, every
E1 run keeps its first 10,002 hands (the same deals), decided on that time alone. Each hand is
tagged before the agents can differ: class A when a bot limped (called the big blind before any
raise, not from a blind) before the agent's first action, class B otherwise.
- **Twin tables**: the same runs with the same seeds at tables whose bots are the same except
  that every such limp becomes a fold (`--twin fold`); the hands whose limp was replaced are
  tagged, so class A is the same set of deals at both.
- **Figures**, per table and pooled (the mean of the seven): the total, class A's and class B's
  contributions in bb/100 over all hands, with deck-clustered SEs; the agents' own limps.
- **G(Y)** = Y's class-A contribution at the original tables minus at the twin tables (a
  difference in differences, paired deal by deal): what Y gains over S because the limp is
  there, net of what Y gains in the same deals without it. **G(L) is the EV S loses to its limp
  handling**; the raw class-A contribution is reported beside it.

**Decision rules.**
1. Material: G(L) pooled over 2 SE. Over the line (safeguard 1, to Kevin): the 95% upper bound
   of G(L) over 2 bb/100 at any training table.
2. If G(L) is material, recovery R(Y) = G(Y) / G(L) for F and M; Y recovers most when R(Y) is
   at least 0.5. Otherwise the alternatives are told apart by memory and robustness only, and
   the write-up says G(L) is not detectable at this scale, with its bound.
3. Ranking of the alternatives: by the plain total of Y against S pooled at the original tables
   (equal compute), then memory; any Y with the robustness flag below is listed as such.
4. If G(L) is material, its repeat on fresh seeds (1,301,711 to 1,301,717, L against S, original
   and twin) must give the same sign with G(L) over 1 SE; otherwise the result is reported as
   not repeated.

**E2, LBR6-wide-T** (the exploiter condition's training tool): against S, L, F and M, 4,000
deals each, seed 1,301,721 (the same deals). Reported: LBR6's win (all-in equity and A6) and
Δe = (win against Y) - (win against S) with its SE, paired by deal from `--deal-rows`. Flag:
Δe's 95% upper bound over +20 bb/100 (Kevin's example; Te is not adopted, so a flag, not a
verdict). BR6 is not run: it compares strategies of one tree, and these trees differ
(ROADMAP 2.2). The new storage rule doesn't apply: no storage, averaging, compression or
serialization changes.

**E3, the arena** (secondary): each agent against the arena's `mixed`, `mixed-loose`, `call`,
`tag` and `tag-loose`, duplicate, all-in equity, 20,000 deals, seed 1,301,731; differences
against S with an unpaired SE (conservative). AIVAT is not used anywhere: L, F and M have limps
in their menus, outside its approval, so the plain figures decide.

**The Mac (MAC_LIMPS.md)**: Mark 3 against a lab S that the Mac trains with this spec, at the
training tables, original and twin, 6,000 hands a table, seeds 1,301,761 to 1,301,767. G(Mark 3
over S) near 0 (within 2 SE) means Mark 3 handles limps no better than S does, so G(L) is the
estimate at its scale; at or above G(L), Mark 3 already gets what full support gets at lab
scale. Its dry run here plays a lab file in Mark 3's place, under an 8 GiB cap.

**Reported however it comes out**, with the sizes of every alternative, their cost and
complexity, and the trade-offs of safeguard 1.

**Addendum, 2 Dec 2026, before any evaluation run** (on Manager Fred's note: Kevin asked how
much preflop search recovers). **Arm P**: S with part (c)'s preflop search for pots of two
(`pfsearch:`, commit a3d8089 of `claude/s1a-preflop-search`, built in a separate checkout; that
branch is not changed), against S at the training tables, original and twin, E1's seeds and
hands; G(P) and R(P) by rules 1 and 2. Its preflop leaf tables for S: `search leaf --start
flop`, 16M deals, seed 1,301,741; if the build takes more than 2 hours on the 4 cores, arm P is
not run and only its coverage is reported. *Amended the same day, still before any evaluation
run*: `pfsearch:` is an arena agent only (the bindings' `Strategy`, which the training tables'
simulator asks, doesn't offer it), so arm P runs in the arena instead: S and P on E3's deals
(seed 1,301,731), the difference with an unpaired SE; at the training tables only its coverage
is reported. Coverage, from E1's tags for every agent: the share
of class-A hands with a decision before the flop in a pot of two (where part (c) can act), the
players in at the agent's first decision, and each limp's seat and the limps before it (what
(iii) and (vi) would keep on the tree). The Mac's brief is plain Terminal commands for Kevin
(no Claude Code there); its measurement is unchanged.

**Extras, 3 Dec 2026, decided after E1's results for L and M (both G negative) and before
they ran**; not pre-registered, reported as such: (a) L's repeat on the fresh seeds 1,301,711
to 1,301,717, original and twin (rule 4 asks for it only when G(L) is material; run because
the sign is the finding); (b) `first_moves.py`, each agent's first move in class-A hands at
the stations table on E1's deals (seed 1,301,702) without replays, to describe where the
difference comes from (a description, not a measurement); (c) the Mac dry run plays all seven
tables at 2,004 hands (instead of one), alone on the machine, to project each table's time.
(d) Added after F's E1 result (L, F and M limp themselves 8,251, 10,431 and 8,012 times in
the 140,028 hands, S over-limps 1,070, and all three lose in class B too): alternative (i) as a
play-time switch, `limp_tables.py --no-own-limp` (the other agent never calls the big blind
before a raise from outside the blinds; its chances there renormalized without the call), for
L, M and F against S, original and twin, on E1's seeds and hands; G and the totals as in E1.
It asks whether reading the bots' limps on the tree helps once our own limps are gone.
(e) Added after `first_moves.py` at stations showed S's own over-limps (calling a limp it
reads as the 2.5bb open) losing 10 to 12 bb a hand against folding: the same switch on S itself
(S with `--no-own-limp` against S, the file under a second path so the two load apart),
original and twin, E1's seeds and hands. A reading fix independent of the tree; a lab
measurement, not a promotion.

**Arm P not run (3 Dec 2026, 01:54 UTC).** Its preflop leaf build for S (`search leaf --start
flop`, 16M deals, seed 1,301,741, 4 threads) ran at about 700 iterations a second: 458,752 of
its 112M target in 627 s, so 42 to 45 hours on these cores against the 2-hour limit. It was
stopped then rather than at 2 hours, the outcome being certain, and only arm P's coverage is
reported, as the addendum provides.

## S1a: limps without the whole tree, results (3 Dec 2026)

The pre-registered study above, run as written but for arm P (not run). Write-up
`runs/phase8b/s1a/LIMP_ALTERNATIVES.md`; every figure and the drivers in
`runs/phase8b/s1a/limp_alternatives/results/`. $0, this container; training tables, the arena's
bots and LBR6-wide-T only.

**Matched compute.** S 64M iterations, 14,106 CPU s; L 47M, 15,517 (1.100, over the 5%
tolerance, reported as is; it favours L); F 47M, 13,782 (0.977); M 45M, 14,653 (1.039).

**E1** (each against S, the seven training tables pooled, 20,004 hands a table, replayed 6
times, bb/100): G(L) -3.91 ± 1.14 (z -3.43), G(M) -3.91 ± 1.15, G(F) -1.76 ± 1.10; totals
L -8.86 ± 1.46, M -8.61 ± 1.47, F -8.78 ± 1.46; class B L -4.94, M -3.75, F -5.73. Paired:
G(M) - G(L) +0.01 ± 1.17, G(F) - G(L) +2.15 ± 1.16. Largest table bound of G(L): +6.78
(fish247).

**Decision rules.** 1: G(L) not material (negative); over the line (bound over +2 at fish247
and mixed). 2: recovery doesn't apply; M has L's G at a third of the memory. 3: totals equal
within noise, so by memory F, M, L; F carries E2's flag and E3's collapse. 4: not required; run
as extra (a).

**Repeat (extra (a))**, seeds 1,301,711 to 1,301,717: G(L) -1.31 ± 1.18 (same sign, |G| over
1 SE: repeated by rule 4's letter, a third of the size), total -3.53 ± 1.50 (E1 -8.86: the
difference, -5.32 ± 2.10, is at stations and maniacs, where E1's SEs look too small). Both seed
sets: G(L) -2.61 ± 0.82, total -6.20 ± 1.05. Largest table bound +10.48 (stations).

**E2** (LBR6-wide-T, 4,000 deals, all-in equity): wins S +341.1 ± 12.7, L +322.7, F +337.5,
M +329.6; De L -18.4 ± 12.2, F -3.6 ± 12.4 (upper bound +20.8: flag), M -11.5 ± 13.2.

**E3** (arena, 20,000 deals): S +183.8 ± 6.6, L +200.5 (+16.7 ± 9.7), M +204.3 (+20.5 ± 9.7),
F +30.8 (-153.0 ± 9.6: its big blind, a second limp read as a raise, shoves 7-2 offsuit 35%
after three limps). Arm P not run.

**Coverage** (E1's tags): class A 24.9% of hands; one limper 70.2%, two 22.6%, three or more
7.1%; limpers UTG 41.7%, HJ 28.5%, CO 18.6%, BTN 11.2%. Part (c) can act in at most 49.4% of
class-A hands (preflop only); `first_in` keeps 70.2%; BTN and SB with one limper 4.5%.

**Extra (d)**, the limp trees with `--no-own-limp` (E1's deals; own limps 0): G(L) -3.43 ±
1.14, G(M) -3.98 ± 1.13, G(F) -2.57 ± 1.12; totals -8.02, -8.21, -7.67. Paired against the same
tree with its limps, the total moves +0.84 ± 0.71, +0.40 ± 0.72, +1.12 ± 0.65: +5 to +8 at
fish247, -2.3 to -5.4 at nits and tags. **Extra (e)**, S with `--no-own-limp` against S (its
1,070 over-limps become fold or raise in proportion): +0.26 ± 0.34 pooled, fish247 +2.27 ± 0.89,
mixed -1.03 ± 0.58: no clear gain, so not a candidate (it would need the normal bar). Raw, the
switched S raises small in 55 to 60% of those hands and folds in the rest; at stations the folds
gain and the raises lose. **Extra (b)**: `first_moves.py` at stations: L and M over-limp behind
a limper in about 500 hands where S folds and lose 3 to 4 bb on each; the 10 to 12 bb a hand S
loses where it over-limps and they fold is their selection, as (e) shows. **Extra (c)**: the Mac
dry run, all seven tables: about 2 hours of the Mac (1.5 to 3), `MAC_LIMPS.md`.

**Reading.** At lab scale and equal compute no limp tree gains on S: none recovers EV because
none is measurably lost, and the bigger trees are thinner everywhere (class B), so G partly
measures undertraining; not proof that limps are worthless at full compute. One training per
tree (training seed 1, 4 threads): a case-B comparison in `EVALUATION.md`'s terms on one run an
arm, with only evaluation noise in the SEs. The training tables' and the arena's training noise
on these trees is unmeasured, so every gap between trees (G, the totals, M against L, the
arena's opposite sign) can hold training noise of unknown size; LBR6-wide-T's is about 13
bb/100 a run at this scale, more than E2's differences. Every fresh seed here is an evaluation
seed: the repeat read the same two files on new deals, so L's 2.5 SE move between seed sets is
evaluation noise beyond the stated SEs, not training noise. The over-the-line
bounds and the unknown full-scale cost go to Kevin (the write-up's section 5).

**Recommendation (the write-up's section 6):** keep limps off the tree for now; run the Mac
brief; if limps go on the tree later, M rather than L (the same results at a third of the
memory), not F as built.

## Sequential gates (A2): the proposal (1 Dec 2026)

Kevin approved work on A2 of `IDEAS.md` (group-sequential gates) on 1 Dec 2026, on one
condition: any sacrifice is reported to the manager first, so that he can decide. **A proposal,
not adopted**: no gate, rule or `CLAUDE.md` text was changed, and if adopted it applies only to
gates pre-registered after that day. Local runs, $0. Write-up, the exact proposed wording and
the scripts: `runs/sequential/README.md`.

**The design.** A condition that today reads z once at a fixed N reads it at up to four looks,
after 25%, 50%, 75% and 100% of a largest N 1.02 times today's (whole chunks), and passes at the
first look where z reaches the bar: 5.35, 3.70, 2.96, 2.53 at equal looks, from Lan-DeMets
O'Brien-Fleming spending of today's one-sided 0.621%. An option: stop and fail at look 2 or 3 if
z < 0 (non-binding). The SE at a look comes from the deals so far, one sample per deal as today.
Sequential: "beats by 2.5 SE", the no-worse bar (as (x + 2.0) / SE), LBR winning less (paired),
each repeat on its own. Read once as today: no-loss conditions, BR6.

**Runs.**

- `design.py` (exact, normal theory): bars for 2 to 5 looks, the largest N that keeps today's
  chance of passing (four looks: 1.011 sized for 50%, 1.013 with the futility stop), expected
  deals, the overstatement of an edge read at a stop (1,000,000 simulated runs a row).
- `bootstrap.py` (seed 20261201, about 4 minutes): each simulated gate draws its deals from an
  identical-agent lab match (`six-identical-4m`, 200,000 six-max deals; `hu-identical-16m`,
  500,000 heads-up deals; AIVAT and main), with the SE estimated at each look; today's N of
  4,000, 10,000 and 40,000 deals; 1,360,000 gates with no edge, 480,000 with one.
- `phase7_replay.py`: Phase 7's 30 chunks read look by look (an illustration; Phase 7 stands).

**Results.**

- False passes with no edge: 0.609% ± 0.007% (today's rule on the same deals 0.607%; theory
  0.621%), at excess kurtosis up to 60 and first looks of 1,020 deals.
- Passes at the sized edge: 49.9% to 51.5% across the 12 rows (today's rule 49.5% to 51.2%); at
  twice it 99.3% to 99.5% (the same).
- Deals as a share of today's N, with the futility stop: 0.74 with no edge, 0.94 at the sized
  edge, 0.67 at twice, 0.51 at three times (exact; the bootstrap agrees to 0.01).
- Phase 7: the gate would have stopped after 24,000 of 30,000 deals (z 3.79, bar 2.96), the
  repeat after 16,000 (z 5.05, bar 3.70): 40,000 deals in place of 60,000, about 3.2 of 9.7
  machine hours.

**Sacrifices, for Kevin** (README, section 4): the largest N 2% above today's (plus chunk
rounding); the last bar 2.53, not 2.50; an edge read at an early stop overstates the true edge
(at the sized edge 1.40 times on average among passes, against 1.32 today), so a bias-adjusted
edge is reported beside it; the futility option costs 0.1 point of chance at the sized edge and
its stop is final; no-loss conditions and BR6 don't shrink; side figures get fewer deals; the
jobs need a stop rule (1 to 2 days, $0).

**Tests**: `app/tests/test_sequential.py` (gsDesign's and Jennison and Turnbull's published
bars and constants, a brute-force simulation, non-binding futility, the median-unbiased edge).

## Sequential gates (A2): adopted, and case A beside case B (3 Dec 2026)

Kevin adopted A2 on 3 Dec 2026 (relayed by Manager Fred), with the eight sacrifices of
`runs/sequential/README.md`, section 4. **Prospective only**: it applies to gates on fixed files
(case A) pre-registered on or after 3 Dec 2026. No gate pre-registered before that day, running
or read, and no completed experiment is reinterpreted: Phase 7's gate and every other past
result stand as read. $0.

**Applied** (section 5's wording, with the changes listed there):

- Rule 1 in `README.md` gains the group-sequential paragraph, and `CLAUDE.md` a ground rule after
  the no-worse bar's.
- ROADMAP 2.1 ("one look" becomes up to four looks for case A), 2.11 (looks over runs, not
  deals), section 3's note on its case-A rows, and A2's lines in sections 4.5, 10 and 13;
  `IDEAS.md`'s A2 status; `EVALUATION.md` sections 6 and 9.
- Changes from the proposed text: the date; "on or after" 3 Dec 2026; the exploiter condition
  named among the conditions read once (rule 1's text changed on 2 Dec, and that condition is a
  1.96 tolerance bound, not a 2.5 SE test); the prospective clause in full; the case-A and case-B
  rule below.
- The futility stop, Kevin's decision (3 Dec 2026), prospective like the rest: a
  pre-registration may add a stop and fail at looks 2 and 3 if z < 0. It is non-binding, so the
  bars stay 5.35, 3.70, 2.96 and 2.53 and the false pass stays 0.62%. Its cost: about 0.1 point
  of chance of passing at the sized edge (exactly 50.42% to 50.36% at the largest N of 1.02), and
  a gate with no edge plays 0.74 of the fixed N in expectation instead of 1.02. Case A only.
  `tools/sequential.py` gains `futility_bars`, `decide` (one look's verdict) and `--futility`.

**Case A beside case B** (Kevin's condition; `runs/sequential/README.md`, section 7). A2's looks
are over evaluation deals in gates comparing fixed files; `EVALUATION.md`'s are over training
runs. In a case-B comparison each run is read on a fixed number of deals, with no early stop over
deals, and early stopping happens only across runs, at `EVALUATION.md`'s calibrated levels. Using
both at once needs the combined error rate calibrated by simulation first.

**The check** (`runs/sequential/compat.py`, output `compat.md`, about 20 s):

- The case-B levels, recomputed with `calibrate.py`'s own functions: 0.0107 a look (recorded
  0.0105 and 0.0107) and 0.0154 with the guard (recorded 0.0153). Under `calibrate.py`'s model,
  every run on a fixed number of deals, they depend only on α, the looks and the bank's size, and
  the rule keeps that model. Nothing in `runs/s0/evaluation/` uses `tools/sequential.py`.
- Stacked uncorrected, on the blueprint arena (σ_E 0.29 a run, margin 1 bb/100, σ_T 0.21 and
  1.0, ρ 0 and 0.5, 200,000 draws a row): the PASS rule's false PASS is 2.48 to 2.51% with every
  run on the fixed deals and 2.55 to 2.76% with A2's looks inside the candidate runs, on the same
  draws; the full procedure's, 1.29 to 2.49% against 1.45 to 2.75%. At σ_T 0.21 the stacked
  reading used 1.016 of the fixed deals: no saving either.

**Tests**: `app/tests/test_sequential.py` 19 passed (six new for the futility stop: its bars,
`decide` against the exact chances on 100,000 walks, the stated cost, the stage-wise chance
uniform with futility stops, the look table); the full suite as `python.yml` runs it (its
packages, PyTorch CPU and the Rust programs built, Python 3.13), on this branch with the futility
stop and main merged up to #153: 1,681 passed, none skipped, none failed, in 18 minutes.

## S0: Mark 3 on Kevin's Mac, the results (3 Dec 2026)

For Manager Fred: the brief `runs/s0/MAC_MARK3.md` run by Kevin on his 8 GB M3 MacBook Air, the
1,024M file memory-mapped, $0. Write-up `runs/s0/mac_mark3/RESULT.md`; records
`runs/s0/mac_mark3/results/` (per-hand files and the bank's candidate list left out). Each item
read as the brief and its plans declared. Seeds as registered (`mark3-g4-split`,
`mark3-bank-harvest`, `mark3-lbr6`).

- **G4's loss split (S0-min item 7)**, 6,000 hands a table, blueprint minus B0 "replayed 6
  times", counterfactual main's `never-all-in`. Training tables pooled: as built -44.0 ± 4.4,
  no all-in reads -19.4 ± 3.3, gained +24.5 ± 2.8; **the strategy's share of the loss 0.44 (95%
  0.34 to 0.54)**. Not over half on the point estimate or the interval's lower end, so roadmap
  item 7's line (proposed) does not send L3 to Kevin on this reading; the interval doesn't rule
  out just over half. By table the reading is most of the loss where bots raise odd sizes
  (lags 0.89, maniacs 0.70, mixed 0.80, tags 1.17) and none of it at fish247 and stations.
- **Held-out tables (reported, never a choice)**: as built -49.2 ± 5.6, no all-in reads -23.6 ±
  4.0, gained +25.6 ± 4.0, reading share 0.52 (0.41 to 0.63). G4's 6M stand-in: gained +19.0 ±
  4.3, share about 0.25. The rule gains as much on Mark 3, which loses less to start with; it no
  longer costs at stations (-0.6 ± 1.7, 6M -11.8 ± 5.4). Beside G4's gate (seed 8501) `regulars`
  reads -49.0 ± 7.4 against -24.5 ± 4.2 (z -2.9), not investigated.
- **LBR6 fcpa6** (20,000 deals): **+42.0 ± 2.9 bb/100** on all-in equity, A6 +42.4 ± 2.5, A6
  minus all-in equity +0.4 ± 2.0; 774 hands a second a thread (projected 800). The lab files:
  A6 47.2 ± 3.0 (1M) and 58.5 ± 2.0 (16M); BR6 puts Mark 3 far lower (6.1 against 59 and 262),
  so fcpa6 again finds about the same on every file. No ranking check read.
- **Spot bank**: harvest 264 s for the five lineups (2.50 GB, trimmed to 27 MB); build 3,962 s,
  56 solves, 44 kept, every stratum filled. `bank check` 44 of 44 over tolerance on its own bank
  (expected by construction: kept only when over, the same file replayed; losses match the
  index to 0.0005% of the pot) and 44 of 44 on the lab bank (expected from the mechanism: the
  same reading of off-menu bets; median loss 12.1% of the pot against the lab file's 10.4%).
  Neither is a measure of strength. `data/spot_bank/` now holds Mark 3's bank
  (`spot_bank.md`, step 2, done after the write-up; the bank's tests pass on it unchanged).
- **LBR6-wide-T: not done.** Stopped by Kevin after about 9.5 hours of wall time with no
  output. The cause was the Mac sleeping: Kevin's power log shows it on battery, lid closed,
  cycling Sleep and DarkWake until the lid was opened at 08:57 (`caffeinate -i` doesn't stop
  lid-close sleep). When it first slept is not known yet, so wide-T's speed on the Mac is
  unknown; the brief's 1 to 1.5 hours is neither confirmed nor contradicted. The brief now says
  plugged in with the lid open for the whole run. Ways to the figure, none launched: re-run
  plugged in with the lid open; time 200 deals first; fewer deals (2,000: SE about 13 on A6);
  fewer threads if memory turns out short; a cloud session's container (15 GiB) if Kevin moves
  the file there; a progress line in `lbr6`.
- **Time**: everything before wide-T took 2.9 hours (brief: about 5 to 8): the split 1.68 hours,
  the build 1.10. Memory at most 0.44 GiB a process except the build, 1.64 GiB peak footprint
  (brief: under 1.5; 1.42 resident).

## S1a: the repair screen on Mark 3, pre-registered (3 Dec 2026)

For Manager Fred, on Kevin's decision of 3 Dec 2026: the S1a repair screen on Mark 3 on the
cloud (ROADMAP 4.1 items 2a, 2b and 6; the gates table's row "S1a, play-time fixes"). Written
before anything ran on the cloud; nothing is launched until Kevin approves the cap. The plan,
trade-offs, coverage, cost and monitoring: `runs/phase8b/s1a/screen/README.md`; the job
`tools/s1a_screen/job.py`; the config `runs/phase8b/s1a/screen/screen.json` (the job refuses
any other on the run); the launch brief `runs/phase8b/s1a/screen/LAUNCH.md`. **A screen, never
a promotion**: what passes goes into S1b's combination, judged there by S1b's gate and
leave-one-out. Case A of `EVALUATION.md` (fixed files: Mark 3 and its purified copy, written on
the machine from Mark 3 and checked by sha256); one look at the end, so no sequential rule.

**Agents.** Mark 3 as built (`strategy-1024000000.bps`, 5,881,958,696 bytes, sha256
`0b20bc0b...17445`) against seven arms, every combination of three play-time fixes (Kevin:
"individually and together"): N `never_all_in` (`read=never-all-in`), L `last_node`
(`read=last-node`), P purification (`blueprint post-process --how purify`); N, L, P, NL, NP, LP,
NLP. Known before: N +24.5 ± 2.8 bb/100 pooled on the training tables on Kevin's Mac (6,000
hands a table, `runs/s0/mac_mark3/results/split/split.txt`).

**Measures, sizes and seeds** (`s1a-repair-screen` in `seeds.json`, 1,301,101 to 1,301,200):

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T | `tools/compare.py`, the arm in the app's seat against Mark 3, each of the seven training tables on its own decks, pooled on "replayed 6 times" with each deck of each table one unit | 40,000 hands a table | 1,301,101 + the table's place in `TUNING_TABLES` |
| E | LBR6-wide-T against Mark 3 and each arm on one seed; De = arm - Mark 3, paired by deal, all-in equity (A6 reported) | 50,000 deals a reading | 1,301,111 |
| A | the arena, the arm at one seat among five Mark 3, plain figure (AIVAT reported) | 1,000,000 deals | 1,301,121 |
| Speed (reported) | `blueprint latency`, one decision set (Mark 3 and five arena bots, every street), each agent on one thread, deadline 10,000 ms | 2,000 deals | 1,301,131 |

**Decision rules.**
1. Fourteen one-sided p values (p_T = 1 - Φ(x_T / SE), p_E = Φ(De / SE)), read together by
   Benjamini-Hochberg at q = 0.10.
2. An arm survives with at least one discovery and every guard: tables x_T + 1.96 SE >= 0 (no
   loss shown); the exploiter condition De + 1.96 SE < Te, Te = +20 bb/100 provisional (Kevin's
   example, ROADMAP 2.2; not adopted until the pilot); arena x_A - 2.5 SE > -2.0 bb/100.
3. The tables' no-worse bar (x_T - 2.5 SE > -2.0) is a flag for Kevin, not a guard: at about
   1.1 SE an arm with no table effect would fail it three times in four, and a fix that only
   makes Mark 3 harder to exploit would be lost.
4. A fix passes when its own arm survives. Recommended for S1b's combination: the arm of every
   passing fix together if it survives, else the survivor of those fixes with the highest
   pooled table figure (fewer fixes on a tie); none if no fix passes alone (a combination that
   survives without its parts goes to Kevin).
5. Flags for Kevin, whatever the verdict: a table whose 95% lower bound is under -2 bb/100, the
   rule 3 flag, LBR6's deal rows not matching its report, illegal actions.
6. Reported, never judged: each fix's effect in each context on the tables (hand by hand), the
   per-table figures, A6, AIVAT, the arena's off-tree shares, decision speed (p50, p95, p99,
   worst, fallbacks, violations).
7. Nothing is measured again: no more hands, deals or seeds after a miss. The screen's figure is
   never quoted as the gain.

**Tolerances.** Te = 20 bb/100 (provisional); the no-worse margin 2.0 bb/100 at 2.5 SE; the
no-loss bar at 1.96 SE; LBR6's deal rows must reproduce its report's figure to 1e-6 relative.

**Safeguard 2's free check** (3 Dec 2026, $0, a 4-core cloud session's container;
`runs/phase8b/s1a/screen/free_check/README.md`, seeds 1,301,201 to 1,301,240): the job end to
end at small sizes on a 64M-iteration `six-lean` lab blueprint (k10) and on a stand-in of Mark
3's size and layout (k200, made-up probabilities, for time and memory). Both exit 0 with all 76
steps (22.0 and 21.8 minutes). On the lab file (1,200 hands a table, 512 LBR6 deals, 20,000
arena deals): tables N +26.1 ± 4.7, NL +24.4 ± 4.7, NP +25.7 ± 7.2, NLP +25.7 ± 7.2 (BH
discoveries), L -0.6 ± 1.6, P +1.3 ± 5.3, LP +1.4 ± 5.3; no arm survives at these sizes (SE(De)
18 to 35, the arena's SE 2.2). Systematic, for Kevin: P moves single tables both ways
(stations +60.3 ± 23.8, fish247 -32.2 ± 10.5, lags -20.9 ± 12.0). LBR6 pairs at correlation
0.47 to 0.88, so SE(De) at 50,000 deals is about 1.8 to 3.6 (the exploiter condition needs at
most 5.6). Off the tree at the seven training tables: 2.5% (stations) to 45.7% (maniacs) of the lab
file's decisions as built, 0.1% to 5.1% with N and L (0 in the arena). Decision speed: p99 at most
0.08 ms, worst 2.9 ms, no fallbacks. Projection of the paid run: 2.8 h and $4.22 central, 5.2 h
and $7.82 pessimistic; proposed cap $9.50 (`runs/phase8b/s1a/screen/README.md`, "Cost").

## S1a: the repair screen on Mark 3, the result (3 Dec 2026)

As pre-registered above, run once from Kevin's Mac with Kevin's $9.50 cap (c4a-highcpu-64 Spot):
launched about 18:35 UTC, the job done 19:33 UTC, 76 of 76 steps, no crash, restart, preemption
or warning, about $1.17; afterwards only the bucket is left (about $2.63 a month). Mark 3's
sha256 checked (`0b20bc0b...17445`); the purified file `a78da712...6b3f3`. Source: the job's
`screen-summary.md` as Kevin pasted it to Manager Fred; the 92 result files and their sha256s are
on Kevin's Mac (`~/s1a-screen/`); the summary files go into the repo when he sends them, the
rest stay in the bucket (the README's list). Write-up:
`runs/phase8b/s1a/screen/README.md`, "Result".

**The screen's rule recommends NP (never_all_in with purification) for S1b's combination.**
P's pooled tables were not shown no worse (rule 3's flag, safeguard 1), so P went to Kevin.
**Kevin's decision, 3 Dec 2026 (Option A): N and P go into S1b's combination; L is screened
out.** His words: "Prioritize strategic robustness over marginal gains against our existing
practice opponents." His conditions, verbatim:

- Evaluate P independently through ablation.
- Measure performance against each opponent type separately, not just the aggregate.
- Test against all available exploiters.
- Repeat results on fresh seeds.
- Preserve the existing 2.5 SE promotion requirement.
- Investigate any opponent-specific regression exceeding 2 bb/100.
- Do not permanently promote P unless its robustness improvements justify the performance trade-off.

Nothing is promoted: S1b's gate and leave-one-out judge the combination.

LBR6-wide-T against Mark 3 +344.1 ± 3.5 bb/100 (A6 +345.4 ± 2.7); purification changed 94.1M of
144.7M information sets, mean moved 0.197.

| Arm | Tables, arm - Mark 3 | LBR6 De (equity) | Arena | Verdict |
| --- | ---: | ---: | ---: | --- |
| N | +21.79 ± 0.74 | -13.4 ± 3.4 | +0.22 ± 0.29 | survives |
| L | -1.25 ± 0.31 | +14.6 ± 1.4 | as N | screened out |
| P | -0.41 ± 0.76 | -11.0 ± 2.4 | +2.49 ± 0.25 | survives, flag |
| NL | +20.37 ± 0.78 | -8.9 ± 3.4 | as N | survives |
| NP | +21.15 ± 1.04 | -23.8 ± 3.9 | +2.49 ± 0.25 | survives |
| LP | -0.42 | -11.0 | as P | survives, flag |
| NLP | as NP | as NP | as NP | survives |

"As N", "as P": not in the relayed summary; the arena can't see L, so those arms play it exactly
as N or P does (as in the free check).

- N carries the table gain (+21.8 ± 0.7; Kevin's Mac +24.5 ± 2.8) and makes Mark 3 harder to
  exploit. NP per table: mixed +17.6, stations +8.3, nits +2.4, tags +11.3, lags +31.9, maniacs
  +78.1, fish247 -1.5 ± 1.6 (lower bound -4.6).
- L regresses on both: tables -1.25 ± 0.31, LBR6-wide-T +14.6 ± 1.4 more against it; no
  discovery, and it fails the no-loss guard. It passes the provisional exploiter guard (17.3,
  under Te = 20) all the same: Te = 20 is loose against an effect this size, for Kevin when he
  fixes Te.
- P trades table results for robustness: De -11.0 ± 2.4 (NP -23.8 against N's -13.4), arena
  +2.49 ± 0.25, tables -0.41 ± 0.76 alone and -0.64 ± 0.80 beside N, with lower bounds under -2
  at five of the seven tables.
- Off the tree in the arena 0; decision speed p50 0.009 ms, p99 0.013 ms, worst 0.509 ms, 0
  fallbacks; memory 6.4 GB at most.
- Against the projection (central 2.8 h, $4.22): tables 894 s, LBR6 1,188 s (about 32 hands a
  second a thread, four times the stand-in's rate in the container).

## S0: E1, the lab bank, results (3 Dec 2026)

Run as pre-registered above (with its amendment). $0, this container's 4 cores, 03:14 to 13:41
UTC for E1. Records: `runs/s0/evaluation/bank/` (`run.sh`; `analyze.py`, the pre-registered
analysis, and its output `analysis.txt` and `analysis.json`; `posthoc.py` and `posthoc.txt`,
added after; `results/`, every reading with its per-deal rows, the binaries' sha256 and the
k10 tables' build log). Everything here is proposed for Kevin; no gate changes.

**How it ran.**
- R, then B1 to B5: each trained to 16M, 32M and 64M, then read on every metric. Times a run:
  training 0.83 to 0.88 h, BR6 0.52 h, LBR6-wide-T 0.11 h a deal set, LBR6 fcpa6 0.02 h, the
  arena 0.05 h, the seven tables 0.09 h.
- Deviations:
  - `analyze.py`'s arena reader read the wrong layout (the file `--out` writes is the report
    itself). A dry run on R and B1's files caught it before the analysis ran; fixed in two
    commits (1d1e38a, e5f2ce7), the method unchanged.
  - Results were written outside the repository while the bank ran and copied in at each
    member's end (`sync.sh`; files over 100 kB gzipped). R's training was stopped once, at
    33,348,202 iterations, to do this, and resumed from its saved checkpoint.
  - `compare.py` could not replay 6 of R's 613,434 decisions on the tables (a raise after an
    all-in for less than a full raise); their hands are scored as the script scores them.

**Results** (`analysis.txt`). σ_T by the method of moments, 95% interval by test inversion;
I, A and D enter with their stored readings.

| Metric | Runs | Scores (I, A, D; R, B1 to B5) | σ_T (95%) | Evaluation sd a run | Before (I, A, D) |
| --- | ---: | --- | --- | ---: | --- |
| LBR6-wide-T A6, 3,000 deals, 1,301,909 | 9 | +312.1, +340.5, +334.8; +333.1, +325.5, +338.8, +314.5, +327.9, +321.4 | **7.0** (0 to 18.0) | 7.42 | 13.0 (2.5 to 94) |
| the same, R and B1 to B5 only | 6 | | 4.4 (0 to 19.5) | 7.38 | |
| LBR6-wide-T all-in equity, 1,301,909 | 9 | | 2.4 (0 to 16.5) | 9.66 | 10.6 (0 to 93) |
| LBR6-wide-T A6, fresh deals 1,300,911 | 6 | +351.4, +333.0, +327.9, +346.2, +342.4, +335.8 | 5.3 (0 to 20.5) | 6.95 | |
| LBR6 fcpa6 A6, 40,000 deals | 8 | +37.7, +38.2; +35.9, +37.5, +35.5, +36.0, +39.7, +39.6 | **1.0** (0 to 3.0) | 1.25 | 0 (0 to 14) |
| BR6 (256M iterations, 1M hands) | 9 | +3.89, +5.51, +4.54; +3.90, +6.18, +4.56, +4.59, +4.48, +2.34 | **0** (0 to 1.65); 1.07 (0.75 to 2.0) with all of the spread counted as training | 1.19 | 0 (0 to 5.0) |
| Arena, each B at one seat among five R, plain | 5 contrasts | +0.38, -0.39, +0.08, +0.11, -0.11 | **0** (0 to 0.69) | 0.41 | 0.21 (0 to 4.0) |
| the same, AIVAT | 5 | -0.10, -0.13, +0.61, +0.20, +0.19 | 0.12 (0 to 0.81) | 0.28 | |
| Training tables, mean of the seven (`compare.py` against R, "replayed 6 times") | 5 | -1.2, -3.5, +0.5, +0.9, +1.3 | **0** (0 to 5.0) | 2.41 | not measured |

- **Pooling**: the new runs' mean minus I, A and D's is -2.28 ± 6.10 on LBR6-wide-T (z -0.37)
  and -0.30 ± 0.88 on BR6 (z -0.35). Pooled, as the amendment's rule says. Whether four-thread
  scheduling on one seed spreads runs as much as distinct seeds do can't be told: on wide-T,
  I, A and D alone gave σ_T 13.0 (2.5 to 94), the new runs 4.4 (0 to 19.5).
- **The two wide-T deal sets** over R and B1 to B5 correlate -0.30. A training sd of 7 against
  7.4 of evaluation error would give about +0.47, none about 0; with six runs the sample can't
  separate them.
- **Per table** (pre-registered, errors taken as independent): σ_T 0 on five tables, 1.5 on
  stations (0 to 30.5), 1.4 on nits (0 to 8.0).
- **Runs per arm for 80% power** (pooled t, m = n, one-sided α 0.025; `calibrate.py`'s table 3
  with the measured values; at σ_T's point and upper 95% end):
  - LBR6-wide-T, 3,000 deals: 6 and 16 at a 20 bb/100 margin, 3 and 7 at 33;
  - BR6: 3 and 5 at 4.2;
  - LBR6 fcpa6: 4 and 8 at 5;
  - the arena: 4 and 12 at 1.
- **The three looks** (table 4, a bank of 5) on LBR6-wide-T at σ_T 7.0 and a 20 bb/100 margin:
  - true difference 0: PASS 2.1%, FAIL 97.0%;
  - true +20: PASS 63.6%, FAIL 17.9%, INCONCLUSIVE 18.5%, 3.6 runs on average.

**What it decides**, under the pre-registered rules:
- **LBR6-wide-T as a primary metric of a lab case-B comparison: no, narrowly.** The rule asked
  for at most 5 runs an arm for 80% power at a 20 bb/100 margin, at the point estimate. The
  count is 6 at the procedure's α of 0.025 (5 at 0.05). Proposed: it stays a safety metric
  (non-inferiority) at lab scale, as `EVALUATION.md` 7.2 proposed.
- **E2's BR6 on the 16M files: no** (BR6's σ_T is 0; the rule was above 1).
- The counts of `EVALUATION.md` section 7 are replaced by these (proposed).
- Nothing is promoted or rejected.

**Post hoc** (`posthoc.txt`, not pre-registered):
- **The tables keep per-hand rows after all.** `analyze.py`'s docstring said they don't;
  `compare.py --save` keeps every hand's luck-adjusted difference averaged over the 6 replays.
  The five contrasts are read on the same hands, and their errors correlate +0.39 to +0.49, so
  taking them as independent biased σ_T down. With the rows' covariance:
  - mean of the seven tables: σ_T 0.76 (0 to 5.25), evaluation sd a run 1.81;
  - per table, 0 except stations, 7.4 (0 to 30.5), and nits, 2.2 (0 to 8.0).
- **R's common offset** (the mean of the five contrasts; with no training noise it is 0 up to
  the shared evaluation error): fish247 +9.04 ± 3.60 (z +2.51), tags -3.92 ± 2.39 (z -1.64),
  the others |z| ≤ 1.04, the mean of the seven -0.41 ± 1.79.
  - Fish247's is one of seven, under the 2.69 that seven two-sided tests at 5% need.
  - The five B's agree with each other there (σ_T 0, 0 to 10.0).
  - So it suggests, without establishing, that one reference run can sit about 9 bb/100 off
    the configuration's mean on one table, as the review warned.
- **LBR6-wide-T on both deal sets** (6,000 deals, R and B1 to B5): σ_T 0.7 (0 to 11.5),
  evaluation sd a run 5.07. At 6,000 deals and the pre-registered point estimate (7.0), 5 runs
  an arm (α 0.025), against 6 at 3,000.
  - Manager decision, 3 Dec 2026, under Kevin's guidance, after these results (Kevin can overturn
    it):
    - plans pre-registered from now on read LBR6-wide-T on 6,000 deals a run, at the 20 bb/100
      margin (not 33);
    - it is post hoc to E1, and E1's verdict above ("no, narrowly") stands as written.
- **Deals or runs** (`EVALUATION.md` 7.3 with this bank's costs and σ_T 7.0): the cheapest
  variance per container-hour reads about 8,800 deals a run (3,400 at σ_T's upper end).

**Kept and not kept.**
- The bank's readings are all in `results/`; future candidates read on the same deals and
  settings can be tested against them.
- The six 64M strategy files (321 MB each) and the 16M and 32M files are in this container only and
  go with it. A re-read of the bank on fresh deals or a new metric would need them, or a new bank:
  four-thread training doesn't repeat bit for bit, about 1.8 container-hours a member. Manager
  decision, 3 Dec 2026, under Kevin's guidance (Kevin can overturn it): they are not kept. The
  configuration can be retrained at $0, as a new bank, not these files, from:
  - `runs/s0/evaluation/bank/specs/`;
  - the binaries' sha256 and k10's build log, in `results/`;
  - `run.sh`.
- The bank trains with pruning at -3M (the cloud trainer's settings when it started); Kevin chose no
  pruning for S1b the same day (ROADMAP section 13 item 30). At 64M on the lab, -3M prunes about
  1.7% of nodes (`runs/phase8b/cfr_pruning/AUDIT.md`), so by `EVALUATION.md` section 8's rule a
  no-pruning configuration is a different one: this bank serves comparisons that keep pruning, and
  informs a no-pruning plan only as a stated assumption. A no-pruning bank is the same cost, about
  10 container-hours at $0. Manager decision, 3 Dec 2026, under Kevin's guidance (Kevin can overturn
  it): it is being built separately, as E1b (PR #169).

## S0: E2, the training sd against the budget, results (3 Dec 2026)

Run as pre-registered (above, in the E1 and E2 entry), in the same driver after E1: 13:41 to
15:17 UTC, $0. R and B1 to B5's 16M and 32M files read on LBR6-wide-T (1,301,909, 3,000 deals)
and LBR6 fcpa6 (1,301,905, 20,000 deals); the 64M readings are E1's, on the same deals. BR6 not
read (E1's rule). R is read too, as the amendment says, so K = 6 at each budget. No
deviations. Records as E1's (`analysis.txt`, section "E2"; `posthoc.txt`, section 3). Proposed
for Kevin; no gate changes.

**Pre-registered** (σ_T by the method of moments, 95% interval by test inversion; R and B1 to
B5. At 64M wide-T is E1's "new runs only" figure; fcpa6 is read on its first 20,000 deals, as
at the other budgets, where E1 used 40,000):

| Metric | 16M | 32M | 64M | Evaluation sd a run |
| --- | --- | --- | --- | --- |
| LBR6-wide-T A6, 3,000 deals | 0 (0 to 5.5) | 0 (0 to 14.5) | 4.4 (0 to 19.5) | 7.6, 7.4, 7.4 |
| LBR6 fcpa6 A6, 20,000 deals | 0 (0 to 2.6) | 0 (0 to 3.6) | 0 (0 to 3.2) | 1.85, 1.83, 1.77 |

- **The slope can't be estimated.** The rule leaves out budgets with σ_T 0: one point is left
  on wide-T, none on fcpa6. At every budget the six runs spread no more than their evaluation
  error explains (the sd of the six scores on wide-T: 3.9, 6.7 and 8.6; on fcpa6 1.3, 1.6 and
  1.5).
- **What it decides**: nothing on transfer. Whether the training sd falls with the budget
  roughly as 1/sqrt(iterations per information set) is neither supported nor ruled out at six
  runs; the upper ends of the intervals bound it at each budget. The lab figure can't be scaled
  to Mark 3 by a measured budget law; E4 (paid, Kevin's call) would have to measure full-scale
  σ_T directly.

**Post hoc** (`posthoc.txt`, section 3, not pre-registered): the readings' level moves with the
budget. Every run is read on the same deals at each budget, so the change is paired.

| Metric | Mean of the six at 16M | 32M | 64M | 64M minus 16M (by run: R, B1 to B5) |
| --- | ---: | ---: | ---: | --- |
| LBR6-wide-T A6 | 312.3 ± 8.4 | 321.1 ± 8.5 | 326.9 ± 9.0 | **+14.6 ± 4.9**, z +2.99 (+20.9, +5.9, +28.3, +6.1, +15.3, +10.9) |
| LBR6 fcpa6 A6 | 34.7 ± 1.4 | 36.8 ± 1.5 | 35.6 ± 1.6 | +0.9 ± 1.2, z +0.77 (-2.2, +3.9, -1.5, +0.9, +1.1, +3.3) |

The standard errors count the shared deals (a run's errors at two budgets correlate +0.70 on
wide-T, +0.44 on fcpa6, so the change is read more precisely than either level) and the runs'
training sd in each change, estimated as σ_T is (0 for wide-T's 64M minus 16M).

- **LBR6-wide-T wins more against the 64M files than against the 16M ones**, in all six runs:
  +14.6 ± 4.9 bb/100, z +2.99. Six changes were read (three per metric), and 2.64 is the
  two-sided 5% level for six; it is post hoc all the same. 32M sits between: +8.8 ± 3.8 from
  16M, +5.8 ± 3.4 to 64M.
- fcpa6 shows no trend: +2.1 ± 1.0 from 16M to 32M, then -1.2 ± 0.9.
- It is Phase 5's finding in six-max: there LBR rose as each heads-up run converged (all ten
  runs; "LBR rises as the strategy converges"), as Johanson et al. (2011) found for abstract
  strategies in limit hold'em: the abstract game's equilibrium is more exploitable in the real
  game than the strategies on the way to it. `runs/s0/lbr6.md` saw no change between a 1M and a
  16M file on an earlier lab spec (353.5 and 339.7, SE of the difference 41.6, while BR6 fell
  from 262 to 59); with SEs ten times smaller, E2 sees the rise. fcpa6, which plays the file's
  own strategy before the flop and only pot and all in after it, doesn't show it here.
- **What it means for the framework** (proposed):
  - LBR6-wide-T is not a measure of training progress: a lower reading at a smaller budget
    can mean "less converged", as Phase 5 said of LBR. Files or configurations at different
    budgets can't be compared on it; the bank's rule that a different budget invalidates it
    (`EVALUATION.md` section 8) holds a fortiori.
  - It stays what 7.2 proposed: a safety metric on how far sizes off the menu exploit a file,
    compared at equal budgets.
  - A short-budget screen on wide-T would favour less trained files; with the existing rule
    (it may FAIL only gross losses, never PASS) that is harmless, and it is now measured.

**Next**: the follow-up PR with E1 and E2's data and write-up (Fred, 3 Dec 2026).

## S0: E1b, the no-pruning lab bank, pre-registered (3 Dec 2026)

Written and committed before any of its runs. $0, this container's 4 cores.

**Why.** Kevin decided that S1b trains with no pruning (ROADMAP section 13 item 30). E1's bank
trains with pruning at -3M, which prunes about 1.7% of nodes at 64M on the lab
(`runs/phase8b/cfr_pruning/AUDIT.md`). By `EVALUATION.md` section 8, a no-pruning
configuration is therefore a different one, and E1's bank can't serve S1b.0's case-B
comparisons. Fred asked for this bank on 3 Dec 2026. #162's three items for Kevin are not
decided here. Kevin's Mark 3 zip or a STOP output comes first if it arrives: the bank pauses
between steps and resumes.

**The runs.**
- **Six trainings, N0 to N5**, of E1's spec (`runs/s0/evaluation/bank/specs/R.json`):
  - `six-lean`, 100bb, k10, 64M iterations, 4 threads;
  - compact regrets at scale 100, regret floor -3.1M, linear weighting [437,500, 17,500,000];
  - dense layout with the full average.
- Only two things change: `"pruning": null`, and the training seeds 1,300,921 (N0) to
  1,300,926 (N5) (allocation `s0-eval-bank-np`). Specs: `runs/s0/evaluation/bank_np/specs/`.
- Each run is trained to 16M, then 32M, then 64M, as in E1. The 16M and 32M files are kept but
  not read.
- N0 is the arena's and the tables' reference, as R was in E1.
- **The k10 tables** are E1's own files (built here at 03:13; sha256s in `bank_np/results/`).
- **The binaries**: main at 0107730, built here (sha256s in `bank_np/results/`).
- **Main's trainer matches E1's bit for bit** (`bank_np/results/trainer_check.txt`). Setup:
  - one thread, seed 1,300,939, 1M iterations of E1's spec;
  - once with pruning off, and once with E1's pruning with its warmup lowered to 200,000 so
    that it fires (it did: 4,832,972 nodes visited against 4,879,465).
- Result: the checkpoints, which hold the regrets and the average, are byte for byte the same.
  The strategy files differ only in the header's `train_seconds` and the closing checksum that
  covers it.
- **The training settings match the S1b worker's lab file.** I asked the S1b worker before
  writing this whether S1b.0's lab R0 differs in any setting. Added at 21:05 UTC, just after
  N0's training started (no setting changed):
  - no answer had come;
  - their branch `claude/s1b-readiness-amendment` (c8833ac) holds S1b's lab file,
    `runs/s1b/p_lab/spec.json`;
  - with keys sorted, it differs from `N0.json` only in the seed (1) and in having no
    `pruning` key, which the trainer reads as `"pruning": null` (no pruning);
  - their binaries' sha256 (`p_lab/results/binaries_sha256.txt`) are this bank's.

**The readings**: E1's, on E1's deals. Driver: `bank_np/run.sh`, which is E1's driver with
these names and binaries.

| Reading | Settings | Seeds |
| --- | --- | --- |
| BR6 | 256M iterations, 4 threads, 1M valuation hands | 1,301,907; 1,301,908 |
| LBR6-wide-T | 3,000 deals a seed, per-deal rows kept | 1,301,909; 1,300,911 |
| LBR6 fcpa6 | 20,000 deals a seed, per-deal rows kept | 1,301,905; 1,301,906 |
| Arena | each of N1 to N5 at one seat among five N0, 400,000 deals, shared randomness; plain, with AIVAT beside it | 1,301,903 |
| Training tables | `compare.py` of each of N1 to N5 against N0, 6,000 hands, on each of the seven tuning tables | 1,301,910 to 1,301,916 |

**The analysis**, fixed now (`bank_np/analyze.py`). It was dry-run on E1's own results
renamed N0 to N5; there the secondary comparison reads 0 exactly.

E1's method, with K = 6 per metric: σ_T with its 95% interval and the evaluation sd a run.
- **LBR6-wide-T**: A6 on each deal set and on both (6,000 deals); all-in equity beside it; the
  two sets' correlation.
- **LBR6 fcpa6**: 40,000 deals.
- **BR6**: errors taken as independent, with the other extreme (no evaluation error) beside it.
- **The arena**: the five contrasts, plain, with AIVAT beside it.
- **The training tables**: the covariance comes from the per-hand rows. That was E1's post hoc
  method; it is fixed here before the data. Reported per table and for the mean of the seven,
  with N0's common offset on each table.

Then `calibrate.py`'s tables 3 and 4 at E1's margins: wide-T 20 and 33, BR6 4.2, fcpa6 5, the
arena 1, and the tables 5 as an illustration.

**Secondary, deciding nothing: pruning against none at equal iterations**, six runs an arm.
- The arms: E1's R and B1 to B5 against N0 to N5, read on the same deals.
- The statistic: Δ = mean(none) - mean(pruning), with its SE, z, and a 95% interval from t on
  10 degrees of freedom.
- The metrics: wide-T on each deal set and on both, fcpa6 and BR6. These are estimates, not
  tests.
- Beside them, each bank's training speed and container-hours to 64M.

**What it decides** (proposed for Kevin's framework, `EVALUATION.md`):
- **This is the bank for S1b.0's lab case-B comparisons without pruning.** Candidates trained
  without pruning are read against N0 to N5 on these deals and settings. E1's bank serves
  comparisons that keep pruning at -3M.
- **The run counts per metric** for this bank.
- **LBR6-wide-T as a primary metric**, by E1's rule at 3,000 deals: primary if 80% power at a
  20 bb/100 margin needs at most 5 runs an arm at the point estimate. The 6,000-deal figure is
  reported beside it; that choice stays with Kevin (#162).
- Nothing is promoted or rejected.

**Cost**: about 1.8 container-hours a member, about 11 in all, $0.
- Disk: about 2.7 GB a member in the scratch directory.
- The strategy files stay in this container; where to keep them is #162's item 1.

**Amendment, 21:07 UTC** (during N0's training, before any reading; nothing that runs changes):
#162's three items are now settled as manager decisions, 3 Dec 2026, under Kevin's guidance
(Kevin can overturn any of them). Their effect here:
- **LBR6-wide-T.** Plans pre-registered from now on read it on 6,000 deals a run at the
  20 bb/100 margin.
  - This bank was pre-registered earlier, so its verdict stays as above: E1's rule at 3,000
    deals, with the 6,000-deal figure beside it.
  - S1b.0's plans use the 6,000-deal count.
- **Strategy files.** E1's are not kept, and this bank follows the same rule: its specs, driver
  and checksums retrain the configuration at $0.
- **Pruning.** This bank is the no-pruning one the decision refers to.

**Paused, 4 Dec 2026, 04:35 UTC** (Kevin's decision, relayed by the manager: it waits for his usage
reset on 8 Dec). Nothing has been read or analysed:
- N0 to N3 are trained and fully read, with their results committed.
- N4 is trained, with one LBR6-wide-T reading done.
- N5 has not started.

A container restart at about 00:58 UTC cost one training stage, which was rerun from its checkpoint.
`runs/s0/evaluation/bank_np/STATUS.md` has the state, the interruptions and how to resume.
Resumed on 6 Dec 2026 and finished at 14:56 UTC: the results are in "S0: E1b, the no-pruning
lab bank, results (6 Dec 2026)", below.

## S1b: Kevin's conditions on P folded into the gate (3 Dec 2026)

For Manager Fred, after the S1a repair screen and Kevin's Option A (N plus P into S1b's
combination, L out; "Prioritize strategic robustness over marginal gains against our existing
practice opponents") with seven conditions. Written before any S1b data; nothing loosened, the
screen's results stand as read. Full text `runs/s1b/AMENDMENT.md`; readiness `runs/s1b/READINESS.md`.

- **Condition 1 (P by ablation)**: leave-one-out of P (C against C-P) on the seven training
  tables, LBR6-wide-T and the arena decides; P on its own (B purified against B) beside it;
  the development side (fcpa6, wide-H, the held-out and fresh development tables) read at the
  gate, reporting only.
- **Condition 2 (each opponent type)**: every table reported separately beside the pooled
  figure; every arena field and exploiter its own line; C against R0 at every table (new).
- **Condition 3 (all exploiters)**: D = {LBR6 fcpa6, LBR6-wide-H, LBR6-wide-T}, ABR6 if it has
  passed its check; six conditions under the one 20% rate, so Te ≥ 3.75 SE(Δe). BR6 on P at
  lab scale now, on Mark 3 proposed, on S1b's file only if Kevin asks.
- **Condition 4 (fresh seeds)**: every leave-one-out, P on its own, C against R0 and the
  development readings run twice on disjoint seeds.
- **Condition 5**: the 2.5 SE rule, the no-worse bar and the exploiter rule unchanged.
- **Condition 6**: a table whose 95% lower bound is under -2 bb/100 opens a written
  investigation (pool the repeat: ruled out, confirmed or unresolved; a confirmed regression
  goes to Kevin before promotion). Its false-alarm rate is stated: 83% a table at the screen's
  SE of 2, 25% at the leave-one-out's 0.77.
- **Condition 7, P's rule**, two stages. Before the gate: DROP if LBR6-wide-T's gain from P is
  under 2.5 SE in either run, or the arena fails the no-worse bar; REFER to Kevin if the tables
  fail the no-worse bar, any table credibly loses more than 2, or the robustness gain is less
  than the table cost (1:1, robustness first); else KEEP for now. At the gate: REFER if any
  other exploiter or development table is credibly worse with P, or an investigation confirms
  a regression; else P is kept permanently once C passes its gate.
- **Order**: leave-one-out before the gate, so the gate judges one combination once.
- **Seeds**: `s1b-leave-one-out` 1,302,401 to 1,302,500, `s1b-regression` 1,302,701 to
  1,302,800. **Cost added**: about $9 to $25 (estimate), with S1b's cap. For Kevin: the
  amendment, Te and the anchor (R0 recommended), BR6's option, C against R0's size, a
  correctness run of LBR6-wide-H against always-fold and always-call bots.
- **Kevin approved, 3 Dec 2026** (put to him by the manager; his reply "yes"): the amendment as
  written; question 32, anchor R0, Te 10 for fcpa6 and 20 for wide-T and wide-H, plus the
  equal-budget reading on S1b's stage file nearest 1,024M, reported only; and the added cost,
  put to him as about $9 to $25, corrected to about $11 to $26 (BR6 on Mark 3's second seed and
  boot counted, `runs/s1b/AMENDMENT.md` section 7). Each paid run's cap still comes through the
  manager. BR6 on Mark 3 (option 2, cap $4.80) approved under his small-run rule the same day.
  ROADMAP section 13, decided item 5.

## S1b: P against every available exploiter at lab scale, pre-registered (3 Dec 2026)

A free check of Kevin's conditions 1 to 3 on P before S1b's design is fixed, $0, this container.
Plan, flags and limits: `runs/s1b/p_lab/README.md` (committed before any reading).

- **File**: `six-lean`, 100bb, k10, the cloud trainer's settings scaled by 1/16, dense with the
  full average, no pruning, seed 1, 64M on 4 threads. Agents B, N (`never-all-in`), P
  (purified), NP.
- **Readings** (`s1b-p-lab-check`, 1,302,601 to 1,302,650): BR6 on B and P (256M, valued on 1M
  hands; 1,302,601, 1,302,602); LBR6 fcpa6 on all four, 100,000 deals, paired (1,302,611);
  LBR6-wide-T on all four, 12,000 deals, paired (1,302,612); tables, P against B and NP against
  N, 60,000 hands a table (1,302,621 on, 1,302,631 on); arena, P among five B and NP among five
  N, 400,000 deals (1,302,641).
- **Flags, never verdicts**: F1 BR6(P) - BR6(B) ≥ 2.5 SE; F2 P raises fcpa6's winnings at z ≤
  -2.5 (alone or given N); F3 the same for LBR6-wide-T; F4 arena no-worse fails; F5 per-table
  triggers listed; F6 integrity. The amendment's rule (first stage) is read as a rehearsal only.

## S1b: P against every available exploiter at lab scale, done (4 Dec 2026)

The check pre-registered above ran in full at $0 (`runs/s1b/p_lab/results/README.md`,
`summary.txt`). It finished after Kevin had taken P off S1b's default on BR6 at R0's scale
(`runs/s1b/AMENDMENT_P_OFF.md`); it changes nothing there and goes to the salvage worker.
- **BR6**: P +352.08 ± 2.23 against B +3.84 ± 1.21 bb/100; difference +348.24 ± 2.53. F1
  raised.
- **LBR6 fcpa6** (100,000 deals, paired): R(P) -30.29 ± 1.32, R(P | N) -33.68 ± 1.33. F2
  raised.
- **LBR6-wide-T** (12,000 deals, paired): R(P) -4.46 ± 5.58, R(P | N) -26.31 ± 6.18 (z -4.26).
  F3 raised.
- **Tables** (60,000 hands a table, replayed 6 times): P against B pooled +0.65 ± 0.68, NP
  against N +1.09 ± 0.74. P loses at nits (-5.67 ± 0.74) and tags (-4.82 ± 0.97), wins at
  stations (+7.60 ± 3.02) and maniacs (+9.38 ± 2.26). F5 lists five tables in each comparison.
- **Arena** (400,000 deals): P among five B +3.48 ± 0.41 (AIVAT +3.44 ± 0.30); no-worse holds,
  F4 not raised. NP among five N plays the same hands: `never-all-in` only maps off-menu raises,
  and the arena has none.
- **F6**: the registered integrity conditions are clean. The summary also lists compare.py's
  labels for deep preflop jams (both arms) and at most 9 unreplayed decisions a table, beyond the
  registered definition.
- **The rehearsal of the amendment's first stage** (lab scale, one run, never P's verdict): K1,
  K3 and K4 fail, K2 holds: DROP.
- **Cost**: $0.

## S1b: the exploiter pilot, from readings already taken (3 Dec 2026)

Worker session S1b - 1. ROADMAP 2.2's pilot for D = {fcpa6, wide-H, wide-T}, $0, no new run:
`runs/s1b/pilot/` (`pilot.py` reads E1's deal rows and Mark 3's fcpa6 reading; `pilot.txt`).

- **Per-deal sd on Mark 3**: fcpa6 410 (lab 370 to 391); wide-T 783 from the screen's SE (lab
  754 to 822). Two lab trainings on one deal set correlate 0.31 to 0.37 (fcpa6) and 0.52 to
  0.62 (wide-T).
- **Six conditions** under one 20% false-fail rate: Te ≥ 3.753 SE(Δe). Cost of one exploiter's
  four readings at the cloud machine's measured wide-T speed (about 30 hands a second a thread):
  wide-T or wide-H $0.23 at Te = 20, $0.92 at Te = 10; fcpa6 under 2 core-hours at any Te from 5.
- **At the gate's own size the condition fails most true rises over about a third of Te**
  (half the time at 0.33 Te, run and repeat both). Te = 20 fails an L-sized rise (+14.6) in 98%
  of run-and-repeat pairs; the screen's "Te = 20 is loose" held at its SE of 1.4, a quarter of
  the gate's.
- **Risk**: E2 saw LBR6-wide-T rise with training (+14.6 ± 4.9 from 16M to 64M on the lab), so
  if S1b trains past Mark 3's 1,024M the condition can fail it for training depth alone (one
  doubling at the lab's rate passes 42% at Te = 20).
- **Proposed, for Kevin**: fcpa6 Te = 10, wide-T and wide-H Te = 20, anchor R0, and the
  condition also read on S1b's stage file nearest 1,024M, reported only.

## S1b: BR6 on R0's purification, planned (3 Dec 2026)

- **Plan**: `runs/s1b/br6_mark3/README.md`; brief for Kevin's Mac: `LAUNCH.md` there; job:
  `tools/s1b_br6/job.py`. Option 2 of the amendment's "BR6 on P", under Kevin's small-run rule
  (3 Dec 2026). Not launched.
- **What**: the same BR6 trained and valued against Mark 3 and against Mark 3 purified (to BR6,
  R0 without P and R0), all six seats, half of part 1's training a seat (6,972M iterations a file
  a run), 1,000,000 valuation hands, a run and a repeat on fresh seeds (`s1b-br6-mark3`,
  1,302,651 to 1,302,680). The purified file's sha256 must be R0's or the job refuses.
- **Reading, fixed before the run**: purified minus Mark 3, the six seats' mean, pooled over the
  complete runs; SE the valuations', or half the run-repeat gap if larger. Flags: x ≥ 2.5 SE
  (BR6 rises with P) and x - 1.96 SE > 0 (credibly more exploitable: the amendment's K5 rule, at
  R0's scale). Reported, decides nothing alone.
- **Cost**: central about 2.45 h and $3.71 at $1.5133 an hour (boot and build about 0.33 h, 24
  BR6 steps about 2.1 h at part 1's speed); slower machine about 2.85 h. Cap $4.80 (3.2 h). The
  amendment's first estimate, $2 to $3, counted one seed and no boot: corrected there, and its
  added cost is now about $11 to $26.
- **Free check, $0, this container**: 18 tests on stand-ins; the job on the real engine against
  the lab's 16M file (200,000 iterations a seat, 2,000 hands): exit 0, 25 steps, 4 min 52 s, the
  purified sha256 matched; `tools.cloud launch --dry-run` with placeholder names: price and cap
  lines as planned. The lab P check's BR6 (B and B+P) lands about 05:00 UTC, 4 Dec.
- **Approved** (manager, 3 Dec 2026) under Kevin's small-run rule: cap $4.80, launched from
  main on Kevin's Mac with `runs/s1b/br6_mark3/LAUNCH.md` once #167 merges.

## S1b: BR6 on R0's purification, done: P credibly more exploitable (4 Dec 2026)

Run on Kevin's Mac by `runs/s1b/br6_mark3/LAUNCH.md` and finished at 01:09 UTC. The results are
in `runs/s1b/br6_mark3/results/README.md`; the 30 artifacts stay on the Mac. The purified file's
sha256 is R0's (a78da712...6b3f3).
- **Result**: BR6 against Mark 3 was +4.67 ± 0.48 (run) and +5.29 ± 0.48 (repeat). Against Mark 3
  purified it was +259.94 ± 0.89 and +258.10 ± 0.89. **Purified minus Mark 3, pooled: +254.04
  ± 1.23 bb/100, z +206**, with run against repeat at z +1.72.
- **Flags**: BR6 rises with P, yes. Credibly more exploitable (K5 at R0's scale), yes.
- **Reading**: K5 fails, so P is REFER under `runs/s1b/AMENDMENT.md` section 6: not permanent,
  and Kevin decides. The manager recommends dropping P from S1b's default, keeping N, with P a
  measured option only. Until Kevin answers, nothing paid that matters only if P stays is
  spent. Candidate (b)'s judged runs, which are on the purified lab file, are held.
- **The lab P check's finished exploiter steps** (raw; it is read at its end) agree at lab scale:
  BR6 +3.8 ± 1.2 against B and +352.1 ± 2.2 against P, and LBR6 fcpa6 up about 30 bb/100 with P.
- **What dropping P would change** is in the results file:
  - the anchor becomes Mark 3 + N, and must match the candidate on P;
  - Te stays;
  - P's leave-one-out and K5 to K7 aren't run;
  - the lab R0 becomes the unpurified lab file with N, and (b) is pre-registered again.
- **Cost**: about $3.32 (cap $4.80). The manager's tally is $5.52 of the $100 since 2 Dec.

## S1b: Mark 3's menu error, a brief for Kevin's Mac (3 Dec 2026)

- **Brief**: `runs/s1b/menu_mark3/MAC.md`, $0, not run yet. S0's method and reading
  (`runs/s0/menu_error.md`, "On Mark 3", fixed before any Mark 3 data) on Mark 3 itself for
  candidate (c): a harvest of the training set's five lineups (200,000 hands each, one in 20
  on-tree turn and river decisions), the bots' sizes before the turn, LBR6-wide-T's by size
  (2,000 deals, after a 200-deal timing run), `bank menu` on t2=100, r2=100, r3=100 (three-way
  rivers are rare: about 60 expected, so about 260 spots). Seeds `s1b-menu-error-mark3`,
  1,302,681 to 1,302,688 used of 1,302,700.
- **Why the Mac**: `bank menu` can't split one kind's sample across processes, so a 64-core
  machine can't be used; the 100 turns alone are about 69 core-hours at the stand-in's times.
  Expected on the Mac: half a day to a day, up to two.
- **Checked here**: every command under zsh on a stand-in home (the lab's 16M file, k10
  tables), small sizes; one fix (`tail -n 2` with two files).
- **(d)(i) with it**: `bank buckets` (new, `engine/crates/bank/README.md`), the card-bucket error
  at the decision from the same solved spots, in seconds: hands of a bucket held to one action
  of the menu, against each hand free. Three tests (by-hand values, the menu's actions only,
  the recorded-play check). On the dry-run spots with the lab file's k10 tables the recorded
  play agreed inside all 28 buckets checked (the lookup is the blueprint's); figures there are
  the lab's, not read. Proposed reading for (d), before any data: under 1 bb/100 weighted, (d)
  ranks on its prior.

## S1b: Mark 3's menu error as one cloud job, planned (3 Dec 2026)

- **Plan**: `runs/s1b/menu_mark3/README.md`; brief for Kevin's Mac: `LAUNCH.md` there; job:
  `tools/s1b_menu/job.py`. The Mac brief's measurement (the entry above), unchanged, as one run
  on the 64-core machine under Kevin's small-run rule; `MAC.md` stays as the fallback and
  finishes a run the cap stopped. Not launched: after BR6 on Mark 3 (64 of 72 vCPUs each).
- **`bank menu --shard K/N`** (`engine/crates/bank`, `bank::sample`): shard K takes the places
  i < per of each stratum with i % N == K and doesn't replace a failure; the merge concatenates
  the shards' outputs and runs the unsharded command on them, which solves only what takes a
  failed spot's place. The result is the unsharded run's, to the bit but for `seconds`
  (`tests/sample.rs`: 1 to 60 shards with failures on a stand-in solve, and the command line end
  to end on real river solves). `--list FILE` writes the sample in order, so the job starts the
  largest turns first. The order key's last step barely moves ids that differ only in their
  last character; documented and kept, so S0's sample stays reproducible.
- **The job**: the harvest (five lineups at once), the tally, LBR6-wide-T, the list, the shards
  in a pool on every core (turns and three-way rivers one spot and 4 threads a shard, two-player
  rivers four spots and 1 thread), the merge, `--summary`, `bank buckets`, and the weighting into
  bb/100 (S0's, from this harvest's counts). 27 tests on a stand-in engine.
- **Reading, fixed before the run**: (c) S0's; **(d): the bucket error weighted as the menu
  error under 1 bb/100, (d) ranks on its prior; 1 or more, (d)(ii) goes to Kevin as a build**
  (the manager's line, 3 Dec), written into the job (`d_reading`) and tested before any data.
- **Cost**: central about 2.4 h and $3.6 at $1.5133 an hour (about 96 core-hours of solves at
  the stand-in's times, 1.75 h on 64 cores with the tail; boot, builds and the steps before
  about 0.55 h); solves 1.3 times slower about 2.85 h, $4.3. Cap $4.80 (3.2 h). At twice the
  stand-in's times the cap stops it with most of it done and the Mac finishes the rest at $0.
- **Free check, $0, this container**: the tests above; `tools.cloud launch --dry-run` with
  placeholder names (bundle 9 MB, price $1.5133 an hour, cap $4.80 buys about 3.2 h); the job on
  the real engine against the lab's 16M file: exit 0 in 33 minutes on 2 cores at cut-down sizes, with a SIGTERM and `--resume` midway; the
  merge took the five spots from the shards and added none; the weighting and (d)'s line printed as fixed (the
  stand-in's figures are never read; `menu_mark3/README.md`, "Dry run"). A one-spot stratum's
  SE reads n/a, not 0, fixed after the run with a test.

## S1b.0: candidate (b) on the lab R0, pre-registered (3 Dec 2026)

S1b - 1 for Manager Fred. ROADMAP 4.2's yardstick for (b) is the searcher on the lab R0 against
the lab R0 at a lab budget: `runs/s1b/b_lab/PREREG.md`. $0, a screen.

- **The lab R0** was built by the S4/S5 worker at $0: `p_lab/spec.json` trained to 64M (3,623 s),
  purified, played with `read=never-all-in`, with leaf tables from the purified file. Every
  sha256 is in the pre-registration.
- **Arms.** R is that file. S is `search6:` on it, with fixed iteration counts and never the
  clock.
- **Conditions.**
  - T: the seven training tables, pooled.
  - E: LBR6-wide-T, De paired by deal.
  - Reported only: the arena, decision speed and the searcher's counts.
- **Seeds**: `s1b0-b-lab-search`, 1,301,501 to 1,301,520, split from the S1b.0 reservation.
- **Reading.** p_T and p_E join S1b.0's Benjamini-Hochberg family at q = 0.10. The guards are
  the S1a screen's: no loss shown at the tables, and De + 1.96 SE < Te.
- **Sizes**: a rule fixed now. Within 12, 6 and 3 container-hours for T, E and the arena, from a
  timing pilot never pooled into the result.
- **Fixed from the S4/S5 worker's go** (23:33 UTC):
  - S is `search6` with the gate's pot-of-two settings, not cut (the turn's 3.9 s median comes
    from solves stopping on the 2% target), and multiway counts of about 1 s a solve
    (6976/33984/4096).
  - The binaries are from d2afa1b and f3421cc (PR #177).
  - N_E is 12,000 deals (4.8 s and 20.7 solves a deal in the worker's timing run).
- **Sizes from the timing pilot** (4 Dec 2026, the S4/S5 worker, $0, never pooled; committed
  before any judged hand):
  - N_T is 10,800 hands a table (11.7 container-hours at 15.56 core-seconds for a hand at all
    seven tables). The projected SE is 1.13 bb/100, MDE 3.78.
  - N_A is 12,950 deals (3.0 container-hours). The projected SE is 1.04, MDE 3.47.
  - N_E stays 12,000 although LBR6 against S runs slower than first timed (5.0 to 6.5
    container-hours). The projected SE_E is 6.5 to 9.5, MDE 22 to 32.
  - Nothing systematic: no illegal action or fallback, the lowest table z -0.43, 22.75 solves a
    deal.
  - `compare.py --jobs N` hangs with `search6` (fork, then rayon), so the tables run one process
    each until the worker's fix merges. The hands are the same either way.
- **Amendment 1, shards** (4 Dec 2026, before E against S, A or T started):
  - Containers restart about every 30 to 45 minutes, so the long runs play in shards of about
    20 to 30 minutes on the same seeds: `--first-deal` for `search lbr6` and `table-match`,
    `--first-hand` for `compare.py`, merged by `tools/shards.py` (PR #186).
  - Tests show the shards are the whole run row for row, the merge reproduces the printed
    figures, and the new binary plays as f3421cc's on these seeds.
  - No hand, size, seed or reading changes.
  - The speed run and E against R had finished on f3421cc. Only E against R's own figure had been
    seen; De, x_T and A were unread.
- **Kevin's**: the selection rule (family, transfer factor, cost) and Te. Until he fixes them,
  the figures are reported and rank nothing.
- Nothing judged has run.
- **The census** for (b)'s cost (4.5): `search census` is built (`engine/crates/search/README.md`,
  "The census"). It plays one file in every seat and counts f, m and the decisions a hand by
  round and players in. On the lab R0 at $0 (200,000 deals, seed 1,301,522, 4.1 s):
  - f 0.166, m 0.118;
  - multiway decisions a hand: flop 0.160, turn 0.053, river 0.021.
  These are under 4.5's low case (f 0.20, m 0.2). Mark 3's census is a brief for Kevin's Mac
  (`b_lab/CENSUS_MAC.md`, seed 1,301,521, checked under zsh on the stand-in).

## S1a: cheap approximate limp handling, pre-registered (3 Dec 2026)

For Manager Fred, on Kevin's decision of 3 Dec 2026: full limp support stays off for the next
major training run; the evidence of the limp alternatives (#153) does not show that limp
awareness has no value, because it confounds the strategic benefit of limps with the training
disadvantage of a bigger tree at equal compute. The goal is a third option: cheap approximate
limp handling that captures most of the benefit without expanding the blueprint much. $0, this
container's 4 cores and 15 GB; no paid or cloud run; nothing promoted, tuned or made a default.
Every new option is off by default. Written and committed before any evaluation run; only the
reference S's training (the limp alternatives' own spec, seed and iterations) had started.
Write-up and records: `runs/phase8b/s1a/limps_approx/`. Seeds: `s1a-limps-approx`, 1,301,301 to
1,301,400 since the amendment below (the block first registered overlapped another). Opponents: the seven training tables (`TUNING_TABLES`), the arena's bots and
LBR6-wide-T only; never the held-out tables, never LBR6-wide-H. Kevin's Mac run
(`MAC_LIMPS.md`) is out of scope and is folded in when it arrives; no permanent recommendation
is made before it.

**Amendment: the seeds (3 Dec 2026, before the runs it moves; for Manager Fred).** The block
first registered here, 1,301,201 to 1,301,300, overlapped `s1a-repair-screen-free-check`
(1,301,201 to 1,301,240), registered on main the same day. So every run not yet done moves to
1,301,301 to 1,301,400 (`seeds.json`):
- M180 against S180, original and twin: tables 1,301,311 to 1,301,317. These are other deals
  than C's; P2 is read on its own and never paired with C's runs.
- The repeat of `S64?read=limp-hu`: 1,301,321 to 1,301,327.
- F: LBR6-wide-T 1,301,341, the arena 1,301,351.
- Stage 2's training seeds: 1,301,301 and 1,301,302.

**The runs already done keep their seeds**: A, B, C and D on the tables 1,301,211 to 1,301,217,
and the repeats of M180 (original and twin) and of `route:S64;M180;post` on 1,301,221 to
1,301,227. **They share no deals with the free check:**
- Its tables are 1,301,201 to 1,301,207, on the same dealing (`tools/compare.py`, hand seed =
  table seed x 100,003 + hand). With under 20,004 hands a table, the two sets of hand seeds are
  disjoint.
- Its LBR6 (1,301,211) and arena (1,301,221) run in the Rust `lbr6` and `blueprint
  table-match`, which use other generators.

No result is reinterpreted. M180 against S180 had started on C's tables when the clash was
found. It was stopped after a minute, after a container restart had already cut its first
attempt short, and its partial output was deleted.

**What #153 already measured, which shapes this design.** A router that plays S where no bot
limped and a limp-aware file Y where one did plays, in every hand with a limp before its first
decision, exactly Y's strategy (the hand is the same up to that decision, and every later
decision is Y's, with the same keyed draws). So the router's total against S is Y's class-A
contribution at the original tables, and its class B is exactly zero. #153 measured that for M
at equal compute: -4.85 ± 1.05 bb/100 (L -3.92, F -3.05). Routing alone therefore removes
nothing that G hadn't already netted out; the thinness of the limp subtrees themselves is the
open question, and only more training of the limp tree (or a different training of it) can
test it. The router stays useful three ways: as the cheap architecture (the main file
unchanged, a separate limp file used only in limped pots, trained and stored apart), as a
cleaner measurement (no twin needed: class B is zero by construction), and to split the limp
file's value by situation (routing scopes).

### Stage 1 (this entry): about 13.5 container-hours

**Lab files** (six-lean, 6 players, 100bb, the k10 tables of #153, rebuilt here with the same
checksums: river `dcea9e9f1c2c1500`, turn `b472b71710cced64`, flop `2e5a07f7749f10bd`; the free
check's index spec `runs/phase8b/s1a/free_check/index.json`: training seed 1, 4 threads, linear
437,500 to 17.5M, pruning from 8.75M at -3M with 0.95, floor -3.1M), differing only in `limp`
and the iterations:

| File | `limp` | Iterations | What it is |
| --- | --- | ---: | --- |
| S64 | `small_blind` | 64M | Mark 3's tree, the reference (#153's S, a new training of the same spec) |
| S180 | `small_blind` | 180M | S64's trajectory continued: the equal-iterations reference for M180 |
| M45 | `merged` | 45M | #153's equal-compute M, a new training of the same spec |
| M64 | `merged` | 64M | M45's trajectory: equal iterations with S64 |
| M180 | `merged` | 180M | the same trajectory: about 4 times S64's compute |

Sessions: S to 64M, then 180M; M to 8M, 16M, 45M, 64M, 180M (#153's M stopped at 45M after 8M
and 16M). CPU seconds (user plus system, all threads) are logged a session, as #153 did.

**Built for it** (each off by default, tested; nothing changes for existing names or files):
- `route:BASE;PATCH;SCOPE`, a strategy name in the Python bindings, the arena and LBR6: two
  table strategy files of one game; at each decision it asks PATCH if the public history has a
  limp (a call of the big blind before any raise, by a seat other than the small blind) and the
  scope admits the decision, otherwise BASE. Scopes: `all`; `pre` (preflop decisions only);
  `post` (flop, turn and river only); `one` (only when exactly one player limped); `hupost`
  (postflop decisions of a pot that reached the flop with two players and no raise before it).
  Range queries route the same way, by public information only.
- `read=limp-hu`, a read rule for table files (the translation candidate, zero memory): a pot
  that reached the flop with two players after one limp by a seat other than the small blind,
  nobody raising and the small blind folded, is read after the flop as the tree's own small
  blind complete and big blind check: the real big blind (first to act after the flop) plays
  the abstract small blind's seat, the limper the abstract big blind's. Before the flop the hand
  is read as today (the limp as the 2.5bb open). Play and the range reading follow the same rule.
- `Strategy.reading(state)` in the bindings: the abstract line a table file reads a state as
  (diagnostics, for the audit).
- `limps_approx/approx_tables.py`: #153's `limp_tables.py` with `route:` names, more tags (our
  cards, the limpers' cards and seats, the pot at the flop) and the forced first actions of
  measurement B below; `audit.py`; `analyze.py`.

**A. The distortion audit (question 1).** S64 alone at the seven training tables, 20,004 hands a
table, seeds 1,301,211 to 1,301,217 (the same deals as C and D). At each of S64's decisions in a
class-A hand (a bot limped before its first action), and at the flop of every class-A hand S64
sees: the real pot and effective stack, the abstract ones from `reading`, SPR both ways, players
in; how each real preflop action was read (a limp as the open, a limp behind as a cold call, an
isolation raise as a 3-bet, the big blind's check as its call, and the rest); the first limper's
range as S64 believes it at the flop (S64's own probabilities along the abstract line for that
seat, 169 classes, combos, card removal ignored) against the limper's real cards (mean preflop
percentile, share in the top 15%, total variation distance by table and limper seat); S64's
class-A result by the street the hand ended on. Descriptive: no decision rule.

**B. The first decision facing a limp, best-response style (question 6).** Four forced variants
of S64, each against S64 on A's deals (original tables, replayed 6 times): at S64's first
decision after a bot's limp (no raise yet) it plays one fixed action, then S64 as usual:
`fold` (a check in the big blind), `limp` (call; a check in the big blind, the complete in the
small blind), `iso1` (a raise to the largest bet plus the pot after calling, clamped to the legal
range) and `iso2` (plus twice that pot). Cells: our position (big blind, small blind, other) by
limpers (1, 2 or more) by our hand's preflop percentile decile (60 cells). Cross-fitted by deck
parity: on each half, each cell takes the action (S64's own or one of the four) with the best
mean on the other half; the value is the mean over both halves of the chosen action's gain on
the half it wasn't chosen on (bb/100, deck-clustered SE). It is a lower bound on what the best
first decision gains (a best response over 60 cells, S64 after it), tuned on the training
tables by design, so it is a measurement, never an agent. Descriptive: no decision rule.

**C. Undertraining or inherently worse (question 5).** Each file against its base, the
training tables, 20,004 hands a table, seeds 1,301,211 to 1,301,217, replayed 6 times:
M45, M64 and M180 against S64 at the original tables (each M's class-A contribution is
the router `route:S64;M;all`'s total, by the identity above), M45 and M180 against S64 at the
twin tables too (#153's G and class B), and M180 against S180, original and twin (equal
iterations; on seeds 1,301,311 to 1,301,317 by the amendment, read on its own). The curve g(t) = class A of M_t against S64 for t = 45M, 64M, 180M; the increment
Δ = g(180M) - g(45M) paired hand by hand (the same deals, independent replays).

**D. Where the value is (questions 2 and 3).** `route:S64;M180;SCOPE` for the scopes `pre`,
`post`, `one` and `hupost` against S64 (the same deals; the twin tables are not needed, the
router being S64 wherever no bot limped), and `S64?read=limp-hu` against S64. One check: the
router with scope `all` against S64 on one table (mixed) gives the same per-hand values as M180
against S64 in class A, and nothing in class B.

**E. The reproduction of #153 (training noise).** M45 against S64 on #153's own deals (seeds
1,301,701 to 1,301,707), original and twin; LBR6-wide-T on S64 and M45 (#153's seed 1,301,721,
4,000 deals); the arena (#153's 1,301,731, 20,000 deals). The new files are a second training
of each of #153's arms (training seed 1 on 4 threads behaves as an independent seed,
`EVALUATION.md` section 1), so each difference from #153's figure is training noise plus
evaluation noise: the one reading of the training tables' training noise on G and class B this
project has.

**F. Robustness and the arena.** LBR6-wide-T (seed 1,301,341 by the amendment, 4,000 deals, per-deal rows) on
S64, S180, M180, `route:S64;M180;all` and `S64?read=limp-hu`: the win, A6 and De (against the
agent minus against its base, paired by deal); with LBR6's own limp count, since LBR6 rarely
limps and so tests a limp patch only a little. The arena (seed 1,301,351 by the amendment, 20,000 deals, all-in
equity, AIVAT off: limp menus are outside its approval): each agent against `mixed`,
`mixed-loose`, `call`, `tag` and `tag-loose`, differences against the base with an unpaired SE.
BR6 doesn't apply (routers and the translation are not strategies of one tree; across trees it
compares nothing).

**G. Sizes (questions 2 and 4)**, counted by `blueprint size` (no training): M, L and F at 10,
20, 50 and 200 buckets; the patch-only file (M's slots minus S's at the same buckets); the
patch at 20 and 50 buckets beside Mark 3's file; the full average at 8 bytes a slot; reuse of
six-lean's postflop (#153's count). Projected training cost as #153 did (core-hours by slots,
low end S's rate, high end 4.4 times).

**Repeat.** On fresh deals (seeds 1,301,221 to 1,301,227): M180 against S64 (original and twin),
every agent of D that is material by rule 2, and `S64?read=limp-hu` (on seeds 1,301,321 to
1,301,327 by the amendment).

**Statistics.** Every figure is a case-A reading of fixed files (`EVALUATION.md`): pooled over
the seven tables as the mean of the tables, deck-clustered SEs, the plain figure (AIVAT not
used: limp menus are outside its approval). Each file is one training, so a conclusion about a
method (case B) is a look-1 screen: it may reject a gross loss but never passes a method; the
only training-noise reading is E's. Per #153, the SEs at stations and maniacs are read at twice
their stated size for the over-the-line flags.

**Decision rules** (bb/100, the training tables pooled; T the total against the base, A and B
the class contributions; for a router T = A and B = 0):

1. **The curve.** UP if Δ ≥ 2 SE(Δ); DOWN if Δ ≤ -2 SE(Δ); FLAT if neither and Δ's 95% interval
   lies inside ±2 bb/100; otherwise UNCLEAR.
2. **Material.** An agent is material if T ≥ 2 SE and its repeat has the same sign with T ≥ 1 SE.
   The primary contrast is P1 = A(M180 against S64), the patch trained 4 times longer than the
   main file; P2 = A(M180 against S180), equal iterations, is secondary.
3. **The reading of question 5.**
   - **Undertraining**: the curve is UP. Reported with the doubling slope (g against log2 of
     t / 45M) and the budget where the fit crosses zero, with its interval.
   - **Inherently worse at this abstraction**: P1's 95% upper bound under 0, and the curve FLAT
     or DOWN: the self-play limp tree plays limped pots worse than S64's reading even when its
     trunk doesn't matter and it has 4 times the compute. Then Stage 2(a) (the limp floor)
     applies.
   - Otherwise **can't tell at these budgets**, with the bounds.
   - B(M180 against S180) near zero (within 2 SE) says the trunk is no thinner at equal
     iterations, so the class-A figure there is limp handling alone.
4. **The maximum plausible benefit (question 6)** at lab scale is reported as the largest
   upper 95% bound among P1, P2 and the curve's points, beside B's best-response figure for the
   first decision; it is a bound on what this tree and training deliver, not on all limp
   handling (a best response to the bots in limped pots is not computable).
5. **Which approximation captures most (question 3).** Only if P1 is material: a scope or
   `limp-hu` captures most if its T is at least half of P1 and its lower 95% bound is above 0.
   Otherwise each one's T and bound are reported, and none is called a capture.
6. **Training noise (E).** For G, the total, class A and class B of M45 against S64: the new
   figure minus #153's, its SE as for independent figures (conservative: the deals are shared);
   "material training noise" if a difference exceeds 2 SE. LBR6-wide-T and the arena the same
   way against #153's E2 and E3.
7. **Robustness flag.** De's 95% upper bound over +20 bb/100 (#153's flag; Te is not adopted).

**Reported for every comparison**: overall strength (T), hands with a limp (A), hands without
(B), each training table and the arena's bots (weak simulated opponents), LBR6-wide-T (De, A6,
LBR6's limps), training noise (E), memory (k10 measured; k200 and the patch layouts counted),
CPU-hours (training, measured), strength per dollar (the lab T against the projected full-scale
training cost of the limp file), and the coverage of each scope (share of all hands and of
class A it acts in).

**Trade-offs (quality safeguard 1)**: each choice that saves money, time or memory at a
possible cost to play, with its estimated cost and how this stage measures it. The table is
filled with the results; nothing here is adopted.

| Choice | Saves | Cost to play, bb/100 | Measured by | To Kevin |
| --- | --- | --- | --- | --- |
| A limp patch with routing (main file unchanged) instead of limps in the main tree | the main run's memory and compute: the patch trains alone (M at k200: 88 GB of full average; at k20: 9.9 GB) | class B none (exactly the main file); class A: P1 and the curve | C, D | yes if adopted (unknown at full scale) |
| Routing scopes (only some limped situations) | nothing now; a smaller patch tree later | P1 minus the scope's T | D | yes if adopted |
| `limp-hu` (translation, zero memory) | every byte of a patch | its T against S64; capture of `hupost` | D | yes if adopted |
| A coarse patch (k20 at full scale) | 78 GB of training memory against a k200 patch | unknown: Stage 2(b) | Stage 2(b) | yes (unknown) |
| The lab: k10, 45M to 180M, one training a file | full-scale runs and replication | unknown transfer; training noise read once (E) | E; the Mac's G | yes (unknown) |
| 20,004 hands a table, two seed sets | container-hours | a measurement risk: stations' and maniacs' SEs read doubled | the repeat | no |

**Coverage (quality safeguard 3).** The training tables: limpers from every seat (#153: UTG
41.7%, HJ 28.5%, CO 18.6%, BTN 11.2%), one to five limpers, the bots' own isolation and
limp-raise sizes (off the menu, so the translation of real raises is tested), class A about a
quarter of all hands. The arena: `call` limps every hand and calls every bet. LBR6-wide-T: off
the menu opens of 2, 3.5 and 5bb and its own limps (rare). None of them is a population of
strong limpers (limp-traps): that gap is stated, not closed.

**Order and cost** (one job at a time on the 4 cores): S64 (1 h; started), the audit (A,
0.3 h), M to 45M, the reproduction (E), M to 64M and 180M, C, D and B, S to 180M, M180 against
S180, F, the repeats. Training about 7.4 container-hours; evaluation about 6. If any step
looks set to exceed its estimate by half, the remaining steps are reordered by information per
hour and the change is written here before it runs.

**Extra (written 3 Dec 2026 at 21:15Z, after P2 and before these runs; descriptive, no decision
rule).**

P2 came out near zero: A(M180 against S180) = -0.16 ± 0.84, on tables 1,301,311 to 1,301,317.
P1, on C's tables, is +2.60 ± 0.94 and +3.00 ± 0.91 on the repeat. The gap points to P1 being
S's training, not the limp tree. This extra measures that directly, on P2's deals, so the
three figures pair hand by hand:
- S180 against S64, original and twin: what 116M more iterations of S's own tree gain in class
  A, and its G. That G is the lab's counterpart of the Mac's G(Mark 3 over S).
- M180 against S64, original: P1 on P2's deals.

Then A(M180/S64) = A(M180/S180) + A(S180/S64) on the same deals, and the write-up reports both
parts. Seeds 1,301,311 to 1,301,317 (`s1a-limps-approx`), 20,004 hands a table, replayed 6
times. About 40 minutes, $0. These runs change no rule and no Stage 2 condition.

### Stage 2: pre-registered separately, before it runs

Chosen by Stage 1's rules; each arm gets its own entry here before any of its runs, and the
plan goes to Manager Fred first if Stage 2 is over about 10 container-hours.

- **(a) A limp floor in training** (if rule 3 reads "inherently worse", or P1 is not material):
  the merged tree trained with every seat's first-in limp played at no less than ε (0.05) of
  the time in self-play (a behaviourally constrained, trembling-hand perturbation of the limp
  action only; the free part is what is stored and played). In self-play the nodes facing a
  limp are reached only as often as the blueprint limps, which falls towards zero, and the
  ranges they learn against are its own; the floor gives them reach and a wide limping range,
  closer to the limpers we meet. A change to the trainer, off by default, bit for bit unchanged
  with ε = 0; judged as a patch, `route:S64;Mε;all` against `route:S64;M180;all`, paired.
- **(b) A coarse patch** (if P1 is material): the merged tree at 5 buckets trained to the
  budget where the curve peaked, routed against the k10 patch, for the cost of coarse buckets
  in limped pots (the lab's stand-in for a k20 patch beside k200).
- **(c) Second trainings** (training seeds 1,301,301 for S and 1,301,302 for M, by the amendment) at the
  decisive budget: look 2 for whichever reading Stage 1 makes.
- **(d) More translations** (if `post` is material and `limp-hu` captures little): isolated
  heads-up pots read as the tree's single-raised pot of the isolator against a blind.
- **(e) A cheaper arm P** (preflop search for pots of two): only if `pre` or `one` is material;
  its leaf build at a fraction of #153's deals, its time measured on 1M deals first.

## S1a: cheap approximate limp handling, Stage 1 results (3 Dec 2026)

Run as pre-registered above, $0, this container; the write-up is
`runs/phase8b/s1a/LIMP_APPROX.md` (Kevin's list for every comparison, the trade-offs, the
Stage 2 proposal), records in `runs/phase8b/s1a/limps_approx/results/`. Nothing adopted or
made a default. bb/100, the training tables pooled.

**The rules.**
1. The curve: **UP**. Δ = g(180M) - g(45M) = +6.17 ± 0.84 (g(45M) -3.57 ± 0.98, g(64M)
   -1.80 ± 0.95, g(180M) +2.60 ± 0.94).
2. Material: **P1** = A(M180 against S64) = +2.60 ± 0.94, repeat +3.00 ± 0.91: **material**.
   P2 = A(M180 against S180) = -0.16 ± 0.84 (tables 1,301,311): not material. `limp-hu`
   +0.42 ± 0.05, repeat +0.46 ± 0.05: material. `post` +1.89 ± 0.81 but its repeat
   -0.05 ± 0.80: not material; `pre` +0.26, `one` -0.19, `hupost` -0.04: not material.
3. Question 5: **undertraining** (+3.05 ± 0.42 a doubling, zero at 99M, 95% 67M to 147M); not
   "inherently worse". B(M180 against S180) -1.30 ± 0.98 is within 2 SE.
4. The maximum plausible benefit at lab scale: **+4.44** (P1's upper bound; +4.78 on the
   repeat), beside B's cross-fitted best first decision, +8.84 ± 0.91 (fish247 +43.84).
5. Capture: **none**. `post` met the letter on the primary deals only; `limp-hu` is 16% of P1.
6. Training noise (E, M45 against S64, new minus #153): class A +3.16 ± 1.45, **material**;
   G +2.86 ± 1.59, B -1.33 ± 1.49, the total +1.84 ± 2.07, LBR6 and the arena within noise.
   #153's G(M) -3.91 is -1.05 ± 1.10 on the second training.
7. Robustness: S180 and M180 flagged on the letter (De +4.8 ± 7.8 and -2.3 ± 12.0, upper
   bounds +20.1 and +21.3). The router and `limp-hu` have De 0 exactly: LBR6 never reached a
   spot they change, so they are untested, not found robust.

**The extra** (descriptive, on P2's deals): S180 against S64 gains A +3.28 ± 0.71, G
+2.78 ± 0.79, as much as P1 there (+3.70 ± 0.94). A(M180/S64) minus A(S180/S64) is
+0.42 ± 0.92, beside P2's -0.16 ± 0.84. So P1 is S64's undertraining, not the limp structure.
**The arena** (not read by a rule): the router +16.6 ± 9.4 over S64, S180 -4.6 ± 9.2, M180
over S180 +22.5 ± 9.1 (unpaired). **The Mac** (MAC_LIMPS): G(Mark 3 over S) +2.91 ± 1.97,
within noise.

**Stage 2 by the rules**: (b) a coarse k5 patch and (c) second trainings apply; (a), (d) and
(e) don't. About 17.5 container-hours, so the plan went to Manager Fred first; it is held, and
each arm gets its own entry here before it runs.

**Deviations** (LIMP_APPROX.md, section 14): three container restarts (M180's CPU from 64M to
123.1M estimated, marked); the repeats of M180 and `post` run by hand beside B, earlier than
the written order, without an entry here first; G's memory at 12 bytes a slot, not 8; a
sampling null added to the audit's TVD; the seed move (amendment above); 16.7 wall hours
against 13.5 estimated (about 14.1 of work).

## S1a: cheap approximate limp handling, Stage 2(c) second trainings, pre-registered (3 Dec 2026)

Kevin approved Stage 2 on 3 Dec 2026 ("whatever u recommend", relayed by Manager Fred): (c)
first, then (b) unconditionally. This entry is (c), written and committed before any of its
runs, trainings included. $0, this container's 4 cores; nothing promoted, tuned or made a
default. Seeds inside `s1a-limps-approx` (1,301,301 to 1,301,400). Records:
`runs/phase8b/s1a/limps_approx/` (`run_stage2c.sh`), the write-up `LIMP_APPROX.md`.

**Why.** Stage 1 read P1 (the limp patch at 180M over S64) as material, but P2 (M180 against
S180, equal iterations) at -0.16 ± 0.84, and S's own tree gained as much in class A from the
same 116M iterations (the extra). E's class-A training noise (+3.16 ± 1.45 between two
trainings) is the size of these effects, and every Stage 1 figure is one training a file.
(c) is the second training of each arm: look 2 of the case-B question "does the limp tree,
at equal iterations, play limped pots better than S's tree?" (`EVALUATION.md`, sections 5 and
6).

**Files.** The Stage 1 specs (six-lean, 100bb, the k10 tables, four threads, linear and
pruning as there), the lab's own trainer binary (`blueprint-bin`, sha256 in
`results/binaries.sha256`), with new training seeds:
- S' (`small_blind`), training seed 1,301,301: sessions to 64M, 120M and 180M (S'64, S'180);
- M' (`merged`), training seed 1,301,302: sessions to 8M, 16M, 45M, 64M, 120M and 180M (M's
  own session points plus 120M, so a restart loses less; only M'180 is read).

**Runs.** The seven training tables, 20,004 hands a table, replayed 6 times, all on P2's deals
(tables 1,301,311 to 1,301,317), so each pairs hand by hand with Stage 1's runs there:
1. S'180 and M'180 against S64 (Stage 1's file), original: the run scores of the primary
   reading, beside Stage 1's S180 and M180 against S64 on the same deals.
2. M'180 against S'180, original and twin: P2' (and its B and G).
3. S'180 against S'64, original and twin: the extra's counterpart (X').
4. M'180 against S'64, original: P1'.

Then LBR6-wide-T (seed 1,301,341, 4,000 deals, per-deal rows) on S'64, S'180 and M'180, the
same deals as Stage 1's, and the arena (seed 1,301,351, 20,000 deals, all-in equity, AIVAT
off) with S'64, S'180, M'180 and `route:S'64;M'180;all`.

**The primary reading (a case-B screen).** The score of each 180M file is its class A against
S64 at the training tables (pooled, the mean of the tables) on 1,301,311: S180, S'180 (arm S)
and M180, M'180 (arm M). Δ = the mean of arm M minus the mean of arm S. Pooled two-sample t
on the four run scores (`EVALUATION.md`, 5.3; m = n = 2, 2 degrees of freedom), δ = 2 bb/100
(its margin for the training tables):
- **PASS** (the limp tree's class-A value at equal iterations is shown): Δ's one-sided 97.5%
  lower bound above 0. Then all four files are read again against S64 on fresh deals (tables
  1,301,371 to 1,301,377), and it must PASS again.
- **FAIL** (a value worth 2 bb/100 is ruled out): Δ's one-sided 95% upper bound under 2.
- **INCONCLUSIVE** otherwise. With two runs an arm that is the likely outcome unless the arms
  differ by much more than the training noise; it is written as such, with Δ and its bounds.

**Reported beside it, with no rule:**
- P2' with rule 2's first half (T ≥ 2 SE), its B (rule 3's last bullet) and G.
- X' (S'180 against S'64) with its G, and P1'.
- Training noise, paired by deal: P2' minus P2 and X' minus X (Stage 1's files on the same
  deals), and the four run scores' spread within each arm, with the σ_T each implies (one or
  two degrees of freedom: a reading, not an estimate). The run sd against E's.
- LBR6-wide-T: De of M'180 against S'180 and of S'180 against S'64, paired by deal; rule 7's
  flag (upper 95% bound over +20). Each file's De against S64 pairs with Stage 1's runs.
- The arena: each file's result, and M minus S at 180M over the two trainings (the pooled t on
  the four results, descriptive). The arena's +22.5 ± 9.1 (M180 over S180, Stage 1) is what (b)
  follows; here it gets its second training.
- Kevin's list for each comparison (`report.py`), the CPU-hours of each session.

**Trade-offs (safeguard 1).** None adopted: (c) measures, and changes no agent. Its one
measurement risk is the screen's size (two runs an arm), stated with its result.

**Coverage (safeguard 3).** The training tables, original and twin (limpers from every seat,
one to five, the bots' own off-menu isolation and limp-raise sizes; nits' limpers are strong);
the arena's five bots (`call` limps every hand); LBR6-wide-T on the full files (off-menu opens
of 2, 3.5 and 5bb). Never the held-out tables or LBR6-wide-H. Not covered: strong limpers
beyond nits, a limp-trapping exploiter, full scale.

**Order and cost.** S' (about 3.8 container-hours), M' (about 5.7), then the runs in the
order above (about 1.8). About 11.3 in all. A step that looks set to exceed its estimate by
half gets the remaining order rewritten here before it runs. Every run is logged in
`steps.jsonl`; the driver skips a step whose output exists, so it restarts cleanly.

## S1a: cheap approximate limp handling, Stage 2(b) a coarse patch, pre-registered (3 Dec 2026)

The second arm Kevin approved (relayed by Manager Fred: (b) runs whatever (c) shows). Written
and committed before any of its runs, while (c) trains; (b) starts when (c)'s driver logs
`c2/done`. $0, this container. Seeds inside `s1a-limps-approx`. Driver: `run_stage2b.sh`.

**Why.** A limp patch beside a k200 main file is cheap only at coarse buckets (k20 at full
scale: 9.9 GB to train against 88 GB at k200, section 8 of `LIMP_APPROX.md`). The lab's
stand-in is a 5-bucket patch beside the k10 one. It is also the arm that follows the arena,
where the k10 router gained +16.6 ± 9.4 over S64 (M180 over S180 +22.5 ± 9.1).

**Files.**
- The k5 tables: `abstraction-build build --out <dir>/k5 --buckets 5`, every other setting
  the k10 build's (checked against k10's `build_log.jsonl` before training; checksums
  recorded).
- M5: Stage 1's M spec (`merged`, six-lean, 100bb, four threads, training seed 1, linear and
  pruning as there) on the k5 tables, the lab's trainer binary, sessions to 8M, 16M, 45M,
  64M, 120M and 180M. 180M is the budget where Stage 1's curve peaked: it was still rising at
  its last point. 0.286B slots at k5 against 0.467B at k10.

**Runs** (the training tables, 20,004 hands a table, replayed 6 times, original tables only:
a router is S64 outside class A, so no twin is needed):
1. M5 against S64 on P2's deals (tables 1,301,311 to 1,301,317). It pairs with the extra's M180
   against S64 there.
2. The repeat on fresh deals (1,301,361 to 1,301,367): M5 and M180 against S64.
3. The arena (seed 1,301,351, 20,000 deals, all-in equity, AIVAT off) with
   `route:S64;M5;all`, beside Stage 1's `route:S64;M180;all` on the same seed.
4. The audit of M's tree: M180 against itself with the audit hook (tables 1,301,311, nothing
   replayed), then `audit.py`. The share of class-A flops off the tree, and how the pot and SPR
   are read, for the patch's own tree; Stage 1 audited S's tree only.

**The primary reading.** Δb = A(M5 against S64) minus A(M180 against S64), paired deal by deal
(`analyze.py diff`, class A, the training tables pooled). Both routers are S64 outside class A,
so Δb is `route:S64;M5;all` minus `route:S64;M180;all`: what coarse buckets cost the patch. The
bar is the no-worse bar for a change that only saves memory (CLAUDE.md):
- **NO-WORSE**: Δb - 2.5 SE > -2.0 on P2's deals, and again on the repeat.
- **WORSE**: Δb's upper 95% bound under -2.0 on P2's deals, and the repeat has the same sign.
- **CAN'T TELL** otherwise.
- The bar's LBR condition can't be read: LBR6 never reaches a spot a router changes (Stage 1:
  De 0 exactly). That is a stated gap, not a pass.
- One training a file: this is a look-1 screen of a configuration (case B). It may rule out a
  gross loss; it adopts nothing. A NO-WORSE here would at most justify a full-scale test with
  its own pre-registration and Kevin's decision.

**Reported beside it, with no rule:** M5's class A, B and T against S64 and by table (P1 at
k5; the router uses only A); Δb by table; the arena's k5 router minus the k10 router
(unpaired SE); the audit; the M5 file's size and its training's peak memory and CPU-hours;
Kevin's list for each comparison (`report.py`).

**Trade-offs (safeguard 1).** The coarse patch is the trade-off itself: it saves 39% of the
patch's slots at the lab's scale (more at full scale: k20 against k200), at the cost Δb
measures. Nothing is adopted; any adoption goes to Kevin, and the cost at full scale stays
unknown (over the line by the rule) until a full-scale test.

**Coverage (safeguard 3).** The training tables, original (limpers from every seat, one to
five, the bots' own off-menu sizes; nits' limpers are strong); the arena's five bots. LBR6 is
not run, for the reason above. Never the held-out tables or LBR6-wide-H.

**Order and cost.** The k5 tables (under 0.1 container-hours), M5 (4 to 5.7, by M's rate), the
runs in the order above (about 1). About 6.5 in all.

## S1a: cheap approximate limp handling, Stage 2 results (6 Dec 2026)

Both arms ran as pre-registered (the two entries above), $0, this container. The write-up is
`runs/phase8b/s1a/LIMP_APPROX.md`: section 16 for (c), 17 for (b), 18 for the stops and
deviations. Records: `runs/phase8b/s1a/limps_approx/results/stage2/`. Nothing is promoted,
tuned or made a default. Units: bb/100, the training tables pooled.

- **(c) second trainings: INCONCLUSIVE.** Each 180M file's class A against S64 on 1,301,311:
  - arm S: S180 +3.28 ± 0.71 and S'180 +1.89 ± 0.93;
  - arm M: M180 +3.70 ± 0.94 and M'180 +2.96 ± 0.91;
  - Δ = +0.75, SE 0.78 (pooled t, 2 df), lower 97.5% bound -2.63, upper 95% bound +3.04;
  - no re-read, since there was no PASS.

  Beside it:
  - P2' (M'180 against S'180) reads G +2.38 ± 0.93 (z 2.56) and class A +1.37 ± 0.84, where
    P2 read G +0.58 and class A -0.16.
  - X' repeats the extra (class A +3.60 ± 0.73, G +3.02 ± 0.80).
  - P1' reads class A +5.43 ± 0.91.
  - Training noise at 180M, paired by deal: class A moved +1.38 ± 0.86 (S) and +0.74 ± 0.85 (M)
    between two trainings.
  - LBR6-wide-T: M'180 against S'180 is De -9.6 ± 12.2, no flag. S'180 against S'64 is +12.5 ±
    7.7, flagged.
  - The arena: M minus S at 180M over the two trainings is +19.2, SE 3.0 (descriptive). S'64 is
    +13.6 over S64, two trainings of one spec.
- **(b) the k5 patch: CAN'T TELL.** Δb is class A of M5 against S64 minus M180's, paired:
  - -2.41 ± 0.92 on P2's deals (Δb - 2.5 SE = -4.72, upper 95% -0.89);
  - +0.31 ± 0.88 on the repeat (1,301,361);
  - so neither NO-WORSE (it needs both above -2) nor WORSE;
  - the LBR condition can't be read: a stated gap.

  Beside it:
  - The arena: the k5 router is -7.1 ± 9.3 against the k10 router (unpaired).
  - M5 cost 17.4 CPU-hours (M': 20.5), peaked at 4.8 GB (6.0 GB) and its file is 0.57 GB (0.93
    GB).
  - The audit of M's tree: limps read as limps every time, and the flop pot and SPR at their
    real size (median ratio 1.00 at every table, against S's 2.2 times and 0.44). Decisions off
    the tree 0.6% preflop and about 3% postflop. The limper's range is as far from the bots'
    as in S's tree (TVD 0.69 against 0.12 from sampling; S's 0.65).
- **Stops:** container restarts 4 to 9, and Kevin's pause from 4 Dec 08:35Z to 6 Dec 09:54Z
  (`limps_approx/STATUS.md`). Checkpoints every 10 minutes since #185.
- **Kevin's list** for every comparison of both stages: `results/stage2/kevin_list.md`.

## S1b.0: Mark 3's census in (b)'s cost model (4 Dec 2026)

S1b - 1 for Manager Fred. Kevin ran `runs/s1b/b_lab/CENSUS_MAC.md` on his Mac at $0 (main at
0a623f81): Mark 3 with `read=never-all-in` in all six seats, k200, 200,000 deals on seed
1,301,521, 4 threads, 8.2 s.
- **Result**: f 0.1870, m 0.1281, 0.2727 multiway postflop decisions a hand, about 1.9 for each
  multiway postflop hand a seat plays. These are under 4.5's low guesses (f 0.20, m 0.2), and
  above the lab R0's (f 0.166, m 0.118).
- **Into ROADMAP 4.5's cost model** in place of the guessed f and m. c2 and cm stay estimates.
  - Core-seconds a deal at the 5 s budget fall from 18, 100 and 320 to about 15, 40 and 79.
  - Search on the S1b blueprint falls from $55 to $490 (central $180) to $45 to $155 (central
    $85).
  - (b)'s gate at 5 bb/100 falls from $230 to about $100 central, leaf tables and bench
    included.
  - The new items' envelope falls from about $930 to about $830.
  Every figure derived from the model is updated (2.10, 3.1's cost table, 4.2's (b) row, 4.5,
  T4, question 29, the budget table).
- **Caveats**: the census plays Mark 3 without R0's purification (P), and only Mark 3 against
  itself. Against B0 and at the tables, f and m are unmeasured. The split by street stays on the
  Mac.

## Phase 8b: leaf tables by start state, how much they differ (4 Dec 2026)

$0, on the lab R0 for S1b.0 (`runs/phase8b/leaf_starts/`: `PLAN.md` with its read rule pushed
before the data, `RESULTS.md`).

- **Why**: Phase 8b's 21.8 GB for the two-player leaf tables counts distinct start states
  (8,510), but the build on main makes one table per node of the table tree. That is 45,999
  nodes on Mark 3's tree, 117.8 GB at k200. Option D would share one table among the nodes
  that reach the same start state.
- **What was measured**: for each node, M = the mean over cells and lanes of |its table minus
  its group's reach-weighted mean table|, in shares of the pot (`search` example
  `leaf_spread`).
- **Result**: 3,217 groups; every group's nodes share one subtree.
  - Reach-weighted over all nodes: mean M 0.0124, 90th percentile 0.0553.
  - Over nodes in groups of two or more: mean 0.0223, 90th percentile 0.0941.
  - Equal weights: mean 0.0876.
- **Read rule outcome: "Differ"** (mean over 0.01 or 90th percentile over 0.02). D is not
  recommended.
- The play cost of the difference is unmeasured (safeguard 1: over 2 bb/100).

## Phase 8b: the leaf tables in f16 or with the opponent alone choosing, lab no-worse checks pre-registered (4 Dec 2026)

The S4/S5 worker for Manager Fred, $0. The plan is `runs/phase8b/leaf_load/PLAN.md`, with its
reading `read.py`. C's and B's pilots have run on the purified file and again on Amendment 3's
build. B stopped by the rule; **C passed its judged runs** (below).

- **Why**: at k200, Mark 4's leaf tables in 16 lanes and f32 take 117.8 GB, over the 128 GB
  machine. Two options load the same file differently: C rounds the values to f16 when read
  (58.9 GB), and B lets only the searcher's opponent choose at the flop's leaves (7 lanes,
  51.5 GB). Each changes play, so each counts as over 2 bb/100 until it passes a no-worse check.
- **The agents**: S is S1b.0 (b)'s lab searcher on the lab R0. C and B are S with
  `leaf-values=f16` and `leaf-choice=opponent`, the search6 options of #183, off by
  default.
- **Conditions**, C first, then B:
  - P: `tools/compare.py V --base S` on the seven training tables, pooled ("replayed 6 times");
  - L: LBR6-wide-T against V and against S, paired by deal;
  - R: P again on fresh seeds after a pass.
- **The bar** is Kevin's no-worse bar: x - 2.5 SE > -2.0 bb/100 in P and in R, and LBR6 not
  winning more against V at z +2.5.
- **Sizes**: a rule fixed now, its figures from each variant's pilot. N_V makes P's chance to
  pass 80% if V changes nothing, at least 600 and at most 2,400 hands a table. Over the cap the
  check stops and goes to the manager. The pilot's figures go to the manager before any judged
  hand.
- **Seeds**: `s1b0-leaf-load-lab-checks`, 1,301,601 to 1,301,700.
- **C's pilot** (4 Dec, $0, `pilot_C/`):
  - 1 hand of 840 differs. P: -0.91 ± 0.91 bb/100. L: x_L +3.3 ± 17.4 bb/100 (z +0.19).
  - By the rule: N_V 600 hands a table, N_L 2,200 deals (MDE about 12.4 bb/100). With R, about
    15 core-hours.
- **Amendment 1**: the pilot stopped on two "all in 100bb deep preflop" flags at mixed, which
  were S's own play. The manager accepted the pilot. The flag now stops a run only where V's and
  S's flags differ.
- **Moved to the unpurified file**: Kevin took purification off S1b's default (#190). The lab
  R0 becomes the unpurified 64M lab file with N. Both pilots are repeated on it before any judged
  hand, with sd_V and the sizes recomputed. C's and B's pilots here, on the purified file, stay
  pilots.
- **B's pilot** (4 Dec, $0, on the purified file, `pilot_B/`): a pilot only, never pooled and
  not used for the sizes.
  - 0 hands of 840 differ. P: +0.0 ± 0.0 bb/100.
  - L: one deal of 100 differs (deal 53, by 4.97 bb), so x_L +0.83 ± 0.83 bb/100 (z +1.00).
  - Problems: three "all in 100bb deep preflop" flags, all S's (tags AKo, maniacs 55, fish247
    Q7s), none of V's. No stop under Amendment 1.
  - Cost: 983 core-s for the tables' 840 hands; 1,355 and 1,325 core-s for the two LBR6 arms'
    100 deals (B's and S's).
  - B changes S's play rarely: its option acts only at the flop's leaves of a pot of two.
- **Amendment 2** (4 Dec, before any judged hand): C and B move to `lab_n.bps` (the unpurified
  file, sha256 f9d4ea25...) and its leaf tables `lab_n.bps.leaf` (3948899e...). The pilots run
  again there on fresh seeds (C's tables 1,301,633 + i and LBR6 1,301,640; B's 1,301,683 + i and
  1,301,690), each sizing its own variant by the rule. The judged seeds are unchanged (none
  played). They run after S1b's timing pilot on that file, which needs the machine alone.
- **Amendment 3** (4 Dec, after #192, before any judged hand): both arms read
  `never-all-in+near-all-in`, as (b)'s lab agents now do, on main at #192's merge (4add526;
  search c5a85f73..., bindings cf5f9304...). The pilots run again on that build (C's tables
  1,301,641 + i and LBR6 1,301,648; B's 1,301,691 + i and 1,301,698), after S1b's registered
  timing pilot. C's pilot on `lab_n.bps` with N alone is kept as a pilot only; B's was not run.
- **C's pilot on `lab_n.bps` with N alone** (4 Dec, $0, `pilot_C_n/`, Amendment 2's seeds): a
  pilot only, never pooled and not used for the sizes.
  - 4 hands of 840 differ. P: +1.17 ± 1.56 bb/100. L: +7.1 ± 21.6 bb/100 (z +0.33).
  - Problems: eight "all in 100bb deep preflop" flags, all S's (mixed J6o; stations J9s, J5s,
    AJo, JTs; maniacs K8s; fish247 AKo), none of V's. No stop under Amendment 1.
  - Cost: 1,918 core-s for the tables' 840 hands; 3,779 and 3,775 core-s for the two LBR6 arms'
    100 deals (V's and S's), part of it beside builds and S1b's runs.
- **Amendment 3's pilots** (4 Dec, $0, `pilot_C_nn/` and `pilot_B_nn/`): the pilots that size
  the judged runs.
  - Build 4add526 (search c5a85f73..., bindings cf5f9304...), `lab_n.bps` and its leaf
    tables, both arms read `never-all-in+near-all-in`. Seeds: C's tables 1,301,641 + i and
    LBR6 1,301,648; B's 1,301,691 + i and 1,301,698.
  - Neither stopped: no illegal action, and no decision the engine couldn't replay (0 of
    2,274 asked for C, 0 of 2,336 for B). Every "all in 100bb deep preflop" flag was S's (C 4,
    B 8), none on V's line, so none stops a run under Amendment 1.
  - C: 6 hands of 840 differ. P: +0.80 ± 0.82 bb/100 (x - 2.5 SE -1.26). L: -71.3 ± 42.7
    bb/100 (z -1.67).
  - B: 23 hands of 840 differ (on the purified file, none did). Most were at mixed (6 hands,
    -54.7 ± 40.3), fish247 (5, +10.6 ± 9.4) and stations (4, +24.9 ± 24.9). P: -2.27 ± 7.12
    bb/100. L: -7.5 ± 39.6 bb/100 (z -0.19).
  - Cost, beside S1b's runs: the tables' 840 hands took 3,232 core-s (C) and 3,661 (B). LBR6
    took 43.2 and 43.3 core-s a deal on C's two arms (V's and S's), and 40.6 and 43.4 on B's.
  - **Sizes by the rule.**
    - C: N_V 600 hands a table, the floor (the formula gives 240). P's chance to pass if C
      changes nothing is 99.8% at the pilot's sd.
    - C's N_L is 1,000 deals, also the floor: the 3-hour fit is 400 deals. L therefore takes
      about 6.0 container-hours (24.0 core-hours), twice the aim, and its MDE is 45 bb/100.
    - C's P, L and R together: about 33 core-hours, 8.3 container-hours on 4 cores alone.
    - B: N_V 17,040 hands a table, over the 2,400 cap. **By the rule, B's check stops before
      any judged hand and goes to the manager.** At the cap, P's chance to pass if B changes
      nothing would be 11% (it would need x over +1.98 bb/100). At full size it takes about
      312 core-hours (P and R 144 each, L 23).
  - Nothing judged has run. The figures and sizes went to the manager.
- **The manager's decisions** (08:34 UTC, `PLAN.md`, "The go and the sizes"):
  - C: go at the rule's sizes (N_V 600, N_L 1,000), $0, below S1b's judged runs.
  - B: stopped by the rule, with no spend and no amendment. B keeps counting as over 2 bb/100
    (P's power at the cap would have been 11%). It is revisited only if it becomes the leading
    design, as a costed plan for Kevin.
- **C's judged runs** (4 Dec, $0, in the container below S1b's judged runs, `judged_C/` and
  `judged_C_R/`): **C passes the no-worse bar in P, L and R.** Reading the leaf values in f16
  doesn't make the lab searcher measurably worse.
  - Build 4add526 (search c5a85f73..., bindings cf5f9304...), `lab_n.bps` (f9d4ea25...) and its
    leaf tables (3948899e...), both arms read `never-all-in+near-all-in`. N_V 600 hands a table,
    N_L 1,000 deals. Seeds: P 1,301,611 + i, R 1,301,621 + i, L 1,301,632.
  - **P passes**: +1.20 ± 0.67 bb/100 ("replayed 6 times", 4,200 hands), x - 2.5 SE -0.47. 30
    hands of 4,200 differ, 3 to 6 a table; no table's figure is outside 2 SE of 0.
  - **R passes**: +0.13 ± 0.14 bb/100 (4,200 hands), x - 2.5 SE -0.22. 12 hands differ, none at
    mixed or stations.
  - **L passes**: x_L -0.95 ± 6.52 bb/100, z -0.15 (LBR6 against C minus against S, paired by
    deal over 1,000 deals; the bar is z under +2.5). Its MDE is 21.8 bb/100, against about 45
    planned at the pilot's sd. LBR6 wins +146.6 ± 25.1 bb/100 against C and +147.6 ± 25.3
    against S (all-in equity); on the actual results the difference is +2.19 ± 6.91, and with A6
    -3.79 ± 6.03.
  - No stop: no illegal action (L: 0 by LBR6 and 0 by its opponents, both arms), no decision the
    engine couldn't replay (0 of 11,294 asked in P, 0 of 11,056 in R). Every "all in 100bb deep
    preflop" flag was S's (21 in P, 27 in R), none on C's line where the two part, so none stops
    a run under Amendment 1.
  - Cost: P 13,158 core-s, R 9,624, L 63,800 (C's arm 32,679, 32.7 a deal; S's 31,121, 31.1 a
    deal). About 24.1 core-hours in all, against about 33 planned. C's arm ran beside S's for
    its first 2 hours, so the two arms' seconds don't measure f16's cost.
  - **Three interruptions; every judged figure comes from pieces that ran unbroken from their
    start.** No partial rows were kept or read, and every restart played the same hands and deals.
    - 10:50 UTC: the container was reclaimed (no tracked task was running). L's two arms and P at
      fish247 were cut. The runner restarted them at 11:39. It now holds a lock and clears the
      old machine's process ids (#201).
    - 15:48 UTC: the container's memory limit (15 GB) killed C's L arm, by the worker's mistake.
      Three Python 3.11 diagnostic table runs for S1b's cloud refusal, about 2.4 GB each, ran
      beside both L arms. The runner stopped C as its rule says (`STOP.oom-1548`). The manager
      (16:00 UTC): clear the stop and run L again from its start; P and R stand. The worker now
      checks the memory headroom before running anything beside a judged run.
    - 18:05 UTC: the arms moved to one after the other. The searcher keeps the last 1,024
      solves of each kind for the whole run (`search/src/six.rs`'s `Caches`, never cleared), and
      its multiway cache fills only at about deal 880 (about 7 MB an entry; the search crate's
      README, "To do", corrected 4 Dec after a probe). So an L arm grew by about 1.3 GB a 100
      CPU-minutes, to about 9 GB at 1,000 deals. Both arms together reached 9.4 GB and would
      have passed 15 GB at about 20:30. S's arm, 2 hours in, was stopped; C's ran on alone, then
      S's ran from its start. Peaks alone: 9.1 GB (C), 9.6 GB (S); `judged_C/memory.log`.

## S1b: P off the default, and (b) pre-registered again without P (4 Dec 2026)

S1b - 1 for Manager Fred. Kevin's decision after BR6 on R0's purification (purified minus Mark 3
+254.04 ± 1.23 bb/100, z +206, K5 failed), relayed by the manager at 01:50 UTC. Recorded as
`runs/s1b/AMENDMENT_P_OFF.md` (Amendment 2 to S1b).
- **P is off S1b's default.** C is the new blueprint + N. A separate $0 worker assesses whether
  anything in L or P is worth salvaging and verifies N; anything salvaged comes back as a new
  item through the usual screen and gates.
- **The anchor is R0-P**, Mark 3 + N (`runs/roadmap/r0_minus_p.json`, Mark 3's file read with
  `never-all-in`). `r0.json` is unchanged. Te is unchanged (10 for fcpa6, 20 for wide-T and
  wide-H).
- **P's leave-one-out and K5 to K7 are not run.** N's leave-one-out stays.
- **The lab R0 is the unpurified 64M lab file with N** (`f9d4ea25...`).
- **(b)'s yardstick on the purified file is closed** (`runs/s1b/b_lab/PREREG.md`). What ran is
  recorded there and never pooled: the speed run, E against R (all-in equity +321.1 ± 6.4,
  seen) and E against S's first shard (finished, unread).
- **(b) is pre-registered again** on the unpurified file in `runs/s1b/b_lab/PREREG_N.md`: new
  leaf tables (`lab_n.bps.leaf`), new seeds (`s1b0-b-lab-n-search`, 1,301,526 to 1,301,545,
  split from `roadmap-s1b0-comparisons`), 92c2147's binary and tools for every run, shards from
  the start, the same searcher counts, reading, guards and size rule, N_E 12,000. The leaf
  tables' sha256 and N_T and N_A (from a new timing pilot on seeds 1,301,541 to 1,301,543) are
  added by a commit before any judged hand. Trade-off (f), the counts' time on this file, is
  added: reported, never retuned.
- **Cost**: $0 so far; the tally stays $5.52.

## S1a: the salvage review of N, L and P (4 Dec 2026)

Kevin's instruction of 4 Dec 2026 to Manager Fred: before L and P are discarded, look for ideas
worth keeping, and verify N. $0 throughout: regression tests, existing data on main, and a count
of the training tables' raise sizes (seeds 1,301,801 to 1,301,807, allocation
`s1a-salvage-raise-sizes`, about 10 seconds in a container). Write-up:
`runs/phase8b/s1a/SALVAGE.md`.
- **N verified.** A real all-in of any size is read as the menu's all-in by every rule (six
  cases, including all-ins under the smallest raise and under a full raise), and N never changes
  the bot's own play (300 self-play hands, bit for bit, its 234 shoves included). Five tests in
  `engine/crates/blueprint/tests/read_rules.rs`, mutation-checked.
- **Defect at the edge, fixed as an opt-in rule.** With N, a raise above the menu's largest other
  raise that commits the raiser (an open to 95 of 100 big blinds) is read as that raise (the 2.5bb
  open); the default read it as all in at least 98% of the time. New rule `near-all-in`
  (`read=never-all-in+near-all-in`): such a raise, leaving at most a quarter of the pot behind
  once called, is read as the all-in. N itself is unchanged, so R0, R0-P and every figure of the
  screen and the free check stand. At the training tables it changes 9 of 13,603 bot raises (all
  after the flop); BR6 and the arena never see it. Adoption is for the manager and Kevin.
- **Where N fires** (the count; approximate near the boundary): on 70.1% of the bots' raises,
  each 1.0 to 2.0 times the menu's largest other raise: every 3 to 4bb open, 96% of 3-bets, every
  4-bet, multiway bets of 0.5 to 0.9 pot. The default would read 11.2% of all raises as all in.
  Exact frequencies from the free check: raises read as all in fall from 2.6% to 20.2% to 0.2% to
  4.5% by table, decisions off the tree from 2.5% to 45.7% to 0.1% to 5.1%. N's remaining misreads
  are raises at all-in-only levels: 284 of 389 commit the raiser (calls of the last chips follow),
  the rest come from the limp shift.
- **L: discard.** Screen: tables -1.25 ± 0.31, LBR6-wide-T +14.6 ± 1.4; free check: it costs most
  where it fires (maniacs with N: +76.67 against +89.50). The sound idea (earlier decision points
  as beliefs, the decision solved) is search6's and pfsearch's. A range-equity fallback was
  assessed at 0 to +1 bb/100 at the tables and not proposed.
- **P: discard**, thresholding and noise-targeted variants included; no lab experiment. BR6
  +254.04 ± 1.23 at R0's scale; tables -0.41 ± 0.76; purification moved 65% of Mark 3's
  information sets by a mean of 0.197, not a noise tail. The lab P check (PR #191) agrees: BR6
  +348.24 ± 2.53, LBR6 fcpa6 wins 30.29 ± 1.32 more against P, tables +0.65 ± 0.68 (worse at
  nits and tags, better at stations and maniacs), its K1 to K4 rehearsal DROP. Thresholding: about 0 expected at the
  tables and a likely K5 fail on BR6 (GSW 2012's finer abstraction grew more exploitable at every
  threshold). A5's Check 2 stays as written; worth launching only if Kevin wants the record.

## S1b: N with near-all-in for agents built from now, (b) amended (4 Dec 2026)

S1b - 1 for Manager Fred. The manager's decision at 02:35 UTC on the salvage review's misread fix
(PR #192, `runs/phase8b/s1a/SALVAGE.md`), recorded as `runs/s1b/AMENDMENT_NEAR_ALL_IN.md`
(Amendment 3) before any judged hand.
- **The fix**: `near-all-in` reads a raise above the menu's other raises that leaves the raiser
  at most a quarter of the pot behind once called as the menu's all-in. N alone reads it as the
  largest other raise. It fires on 9 of 13,603 raises at the training tables, never in BR6 or
  the arena, and on LBR6-wide-T's two-pot bet when it commits.
- **Who reads with it**: C and every agent built from now read with `never-all-in+near-all-in`.
  The frozen anchors R0 and R0-P keep N alone. N's leave-one-out leaves both rules out together.
  Te is unchanged. L and P are discarded.
- **(b)** (`runs/s1b/b_lab/PREREG_N.md`, Amendment 3): both arms read with
  `never-all-in+near-all-in`.
  - Binaries, bindings and tools come from one commit of main after #192.
  - An equivalence check against the first pilot (92c2147, N alone, seeds 1,301,541 to 543) runs
    first.
  - The timing pilot is then rerun on held seeds 1,301,544 (tables), 1,301,545 (arena) and
    1,301,539 (LBR6). N_T and N_A come from it.
- **Raised once, accepted by the manager**: C reads with the fix and the anchor doesn't, so Δe
  includes the fix's effect where an exploiter commits a raiser off the menu (wide-T's two-pot
  bet). The gate reports Δe against R0-P read with `near-all-in` beside the gated figure,
  reported only, paired by deal; the anchor is unchanged.
- **Cost**: $0.

## S1b: (b)'s yardstick fixed, the build, the pilot and the sizes (4 Dec 2026)

S1b - 1 for Manager Fred. The last three items of `runs/s1b/b_lab/PREREG_N.md`, written before
any judged hand. The S4/S5 worker ran the steps in its container, $0.
- **The build**: main at #192's merge, 4add526. `search` `c5a85f73...`, the bindings
  `cf5f9304...` (full sha256s in `PREREG_N.md`, "Files"), `compare.py` and `tools/shards.py` from
  the same commit.
- **The equivalence check passed**: with N alone, 4add526's build reproduced the first pilot
  (92c2147, seeds 1,301,541 to 543) to every digit outside clock fields. That covers the tags
  line of `compare.py`, the arena's 129 + 160 values and LBR6-wide-T's 244.
- **The registered pilot** (`never-all-in+near-all-in` on both arms; seeds 1,301,544 tables,
  1,301,545 arena, 1,301,539 LBR6; never pooled):
  - tables pooled -4.4 ± 19.0 bb/100 over 840 hands, sd 5.53 bb a hand, 2.27 core-s a hand;
  - the arena 5.32 core-s a deal, S -16.4 ± 27.7 (AIVAT -30.2 ± 23.0);
  - LBR6-wide-T against S 45.8 core-s a deal, 26.5 solves a deal, `past_leaf` 0.99%.
  - No illegal action or fallback anywhere. The lowest z at a table is -0.74.
  - The stop rule doesn't stop it.
- **The sizes** (`PREREG.md`'s rule):
  - N_T = 10,800 hands a table: 11.9 container-hours, SE 2.01, MDE 6.72 bb/100. T's SE is about
    1.8 times the purified file's, since the sd a hand is 5.53 against 3.11.
  - N_A = 8,100 deals: 2.99 container-hours, SE 2.18 (AIVAT 1.81).
  - N_E stays 12,000: E against S takes about 38 container-hours at this pilot's rate (22 at the
    first's), with SE_E about 5.2 to 7.6.
- **Next**: the judged runs, in shards: the speed run alone on the machine, then E against R, E
  against S, A, then T. About 53 container-hours in all. Nothing is read until each condition's
  shards are done.
- **Cost**: $0.

## S1b.0: Mark 3's menu error and card-bucket error, one cloud job (4 Dec 2026)

S1b - 1 for Manager Fred. The job of `runs/s1b/menu_mark3/README.md`, launched from Kevin's Mac
under his small-run rule. Results: `runs/s1b/menu_mark3/results/`.
- **The run**:
  - complete, Mark 3's sha256 as planned (`0b20bc0b...75817445`);
  - 300 spots, 100 each of two-player turns, three-way rivers and two-player rivers, none failed;
  - $2.56 under the $4.80 cap, so the total against the $100 is $8.08;
  - cleaned up, with the bucket kept (132 GB, about $2.65 a month).
- **Menu error, weighted (candidate (c))**: 0.121 ± 0.027 bb/100 on Mark 3's turn and river
  decisions on its tree, against S0's stand-in at 0.04. The sizes credited, by the fixed rule:
  bet 0.33 pot and bet 2 pots, and raises of 0.33, 0.5 and 1 pot. None is from the
  out-of-distribution list.
- **Card-bucket error, weighted (candidate (d)(i))**: 0.259 ± 0.064 bb/100. The bucket check
  passed. Under 1, so (d) ranks on its prior and (d)(ii) is not built, by the reading fixed
  before the run.
- **LBR6-wide-T against Mark 3**: +320.3 ± 17.5 bb/100 at 2,000 deals. LBR6 fcpa6 wins 42 and BR6
  about 5, so the exposure is where opponents' sizes leave Mark 3's tree (translation), not its
  own sizes or its buckets on the turn and river. On S0's stand-in, three quarters of wide-T's
  size gain was preflop.
- **Pending**: (c)'s before-the-turn reading. It needs `s1b-menu-wide-sizes.md` and
  `s1b-menu-tally.md`, which are among the run's files on Kevin's Mac.
- **Incident**: `tools.cloud artifacts --download` fetched every `.jsonl` again, starting gcloud
  once a file, so the download crawled. Kevin used `gcloud storage cp --no-clobber`, and no data
  was affected. Fixed with a regression test: only `stages.jsonl` is always fetched again.
- **Next, $0 first** (`results/README.md`):
  - the two files;
  - LBR6-wide-T's gain by size from (b)'s E against R, once that condition is merged;
  - lab checks of preflop translation if preflop carries it;
  - a turn and river translation error last.

## S1b.0: R0-P against B0 on the Mac, pre-registered (4 Dec 2026)

S1b - 1 for Manager Fred, at Kevin's request (a free run on his Mac). The brief and the
pre-registration: `runs/s1b/mac_r0p/MAC.md`; the script: `tools/s1b_r0p/r0p.py` (check, run,
progress, summary; tested in `tools/s1b_r0p/tests`). Written before Kevin runs anything.
- **What**: R0-P (Mark 3 + N, `runs/roadmap/r0_minus_p.json`, memory-mapped) against B0 in the
  app's seat. `compare.py`, duplicate deals, 6,000 hands a table, `--jobs 4`, the figure
  "replayed 6 times". The seven training tables and the four held-out ones.
- **Seeds**: `s1b0-r0p-b0-mac`. Table i (training, then held-out, in `tools/simulate.py`'s
  order) is on 1,301,546 + i, each on its own decks. 1,301,557 is the check's one deck, never
  read. Split from the reservation `roadmap-s1b0-comparisons`, which keeps 1,301,558 to 1,301,600.
- **The figures**:
  - The training tables pooled (`tools/shards.py`'s merge) is R0-P's figure for ROADMAP 4.1
    item 5, the start of S1b.0's projection against B0 (4.2).
  - The held-out tables are reported only.
  - Beside both, 3 Dec's split figure for the same agent: -19.4 ± 3.3 and -23.6 ± 4.0. That
    run used one seed for every table and G4's `diag.py`. The difference and its z are printed;
    over 3 SE, the figure goes to the manager as a question before it is used.
  - Read once, no repeat. Nothing is promoted or tuned on it.
- **Checked at $0** in a cloud container. The tests passed. The brief's commands ran under zsh
  with a stand-in home (the lab's 16M file for Mark 3, k10 tables for k200, 120 hands a table):
  - the check stopped on the stand-in's size, as written;
  - with the size and sha256 overridden, the check, the background run, progress and the
    summary all ended normally.
- **Time**: about 1 to 1.5 hours of the Mac. The same agent's 11 tables took 51 minutes there on
  3 Dec.
- **Cost**: $0.

## S1b.0: (c) before the turn, Mark 3's two files (4 Dec 2026)

S1b - 1 for Manager Fred. The menu job's two before-the-turn files, relayed from Kevin's Mac:
`runs/s1b/menu_mark3/results/s1b-menu-wide-sizes.md` and `s1b-menu-tally.md`. Write-up:
`results/README.md`, "Before the turn: the two files". $0. They finish (c)'s reading, fixed
before the run (S0's item 4).
- **Where LBR6-wide-T's sizes gain** (2,000 deals, +320.3 ± 17.5): 126.3 bb/100 over fcpa's
  options by LBR6's local values. Preflop 88.9 (70%), flop 18.6, turn 12.9, river 6.0. S0's
  stand-in had 71.3, three quarters of it preflop.
- **Mark 3 is more exposed than the stand-in** to preflop re-raises of 2 pots (34.5 against
  12.5) and to min bets on the turn and river (10.1 and 5.1, against 1.7 and 1.3).
- **The bots' sizes** against Mark 3's menu: 74.8% off the menu, as on the stand-in.
- **The reading**:
  - Before the flop, all eight of wide-T's profitable sizes are candidates: re-raises of about
    2 pots, 1.1 pots and the minimum (75.6 together), opens to 5bb and 2bb (12.5), and three
    small ones.
  - On the flop, six are candidates (13.6): the min bet, the min-raise, bets of 1.1 and 0.5
    pots, a raise of 1.1 pots and a bet of 0.2 pots.
  - Bets and raises of 2 pots on the flop (5.0) are not: no bot makes them.
  - None is on the out-of-distribution list.
- **What the figures are**: local values against Mark 3 as built. They locate the exposure,
  translation as much as the menu. N lowered wide-T's whole win by 13.4 ± 3.4 of 344 in the
  screen. The list chooses nothing: a size enters S1b's menu only through (c)'s lab runs.
- **Next, $0**:
  - the same table on the lab R0 with N, from (b)'s E against R, once that condition is merged;
  - two pre-registered lab checks of preflop translation: preflop search on, and the preflop
    candidates on the tree at 64M.
  - The turn and river min bets (15.2) are translation after the flop, which (b)'s E measures.

## S1b step 3: two lab checks of preflop translation, pre-registered; 3(b)'s training (4 Dec 2026)

S1b - 1 for Manager Fred (approved at $0, 4 Dec). Pre-registration: `runs/s1b/preflop/PREREG.md`,
written before any judged deal or hand. Mark 3's leak to LBR6-wide-T is mostly before the flop
(88.9 of 126.3 bb/100 over fcpa, `runs/s1b/menu_mark3/results/README.md`).
- **Build** (`engine/crates/abstract_game`, tested): `Size::MinRaise`, the smallest legal raise,
  and two menus that add the fixed reading's preflop candidates to six-lean beside its own sizes:
  `six-lean-reraises` (the min re-raise, re-raises of 1.1 and 2 pots at the 3-bet; 75.6 of the
  88.9) and `six-lean-opens` (opens to 2 and 5 big blinds; 12.5).
- **Why two menus**: all the candidates on one menu need 19.7 GB at the lab's 10 buckets, more
  than the 15 GB container (a technical limit). Each half fits: 243M and 197M information sets,
  6.8 and 5.5 GB (six-lean 75M).
- **3(b)**: the lab configuration trained again on each menu, 64M iterations, stages at 16M, 32M
  and 64M (`runs/s1b/preflop/train.sh`), started first (training reads nothing). Done at 16:15
  UTC: Q_re in 4,197 s (peak 10.5 GB), Q_op in 4,259 s (8.7 GB), 1.44 to 1.46 times B's time.
  The sha256s were recorded before any reading (`runs/s1b/preflop/results/README.md`).
- **3(a)**: the lab file with the preflop search of pots of two (`pfsearch:`), after a build that
  lets `search lbr6` play it and a pilot that fixes its sizes.
- **Baseline**: the P check's lab file B, in this container, read with never-all-in and
  near-all-in. Every arm is compared with it on LBR6-wide-T (12,000 deals, one seed, paired by
  deal, with the table by size) and on the seven training tables (60,000 hands a table).
- **Reading**: the preflop leak falls if De + 2.5 SE < 0 and the preflop rows fall; the tables
  don't lose if x_T + 1.96 SE ≥ 0. Both for a 3(b) menu: a paid plan for its sizes goes to the
  manager. Both for 3(a): (b) with preflop search on is worth registering. Read once.
- **Seeds**: `s1b-preflop-lab-checks`, 1,302,801 to 1,302,840. The held-out tables are in
  nothing.
- **Cost**: $0.

## S1b step 3(b): read once, neither preflop menu passes (4 Dec 2026)

S1b - 1, $0 in the container, as pre-registered (`runs/s1b/preflop/PREREG.md`, "Reading
(fixed)"); the figures and the run's times are in `runs/s1b/preflop/results/README.md`, "3(b),
read once". Against R (the lab file B), in bb/100:
- **Q_re** (`six-lean-reraises`): LBR6-wide-T's win falls by 95.8 ± 7.2 (z -13.37), and the
  preflop over fcpa from 85.0 to 62.2: the leak falls. At the tables it loses 6.8 ± 0.9
  pooled over 420,000 hands, at all seven (stations -23.3 ± 3.9): the guard fails.
- **Q_op** (`six-lean-opens`): De -69.3 ± 6.8 (z -10.21), preflop over fcpa 76.4: the leak
  falls. Tables -7.3 ± 0.8 pooled, all seven negative (maniacs -14.5 ± 2.8): the guard fails.
- **Verdict**: neither menu is worth (c)'s budget, so no paid plan; the joint menu does not
  come back. Beside: no illegal action in E; over fcpa falls on every street. Trade-off t1
  (equal iterations on trees 3.2 and 2.6 times B's) is untested; the 32M files at the tables
  would show at $0 whether the loss shrinks with training.
- **3(a)'s pilot** (20:20 to 20:22 UTC, alone; `runs/s1b/preflop/results/pilot_a/`): no stop
  (no illegal action, no crash, no table losing by 3 SE; the strategy flags were R's, beside).
  12,000 deals project 0.8 h and the seven tables at 60,000 hands 9.1 h, so N_E = 12,000 and
  N_T = 60,000, as registered. In 200 deals A searched 516 of its 6,694 preflop decisions (all
  the pots of two after an off-menu action, no fallback). The judged runs started at 20:22.
- **Cost**: $0.

## S1b step 3(b), t1: the 32M files and B's calibration at the tables, pre-registered (4 Dec 2026)

S1b - 1, the manager's go (20:22 and 20:25 UTC) after 3(b)'s reading. Plan, written before any
hand: `runs/s1b/preflop/T1.md`. A diagnostic, not a gate.
- **Question**: does the menus' table loss to R (-6.8 and -7.3 bb/100 at 64M) change from 32M
  to 64M iterations? Trade-off t1 (equal iterations on trees 3.2 and 2.6 times B's) would
  predict it shrinks.
- **Runs** (`run_t1.sh`): Q_re's and Q_op's 32M files against R at the seven training tables,
  60,000 hands each, on 3(b)'s T seeds so each deck pairs with the 64M run's; then B's own 16M
  and 32M files against B as the calibration. After 3(a)'s judged runs, alone in the container.
- **Reading** (`read_t1.py`): per menu, the change x64 - x32, paired by deck; it shrinks if at
  least 2 SE above 0, grows if at least 2 SE below, else no clear change. B16 and B32 beside.
- **Cost**: $0, about 4 h 30 min.

## S1b step 3(a): read once, the preflop search passes both conditions (4 Dec 2026)

S1b - 1, $0 in the container, as pre-registered (`runs/s1b/preflop/PREREG.md`); the figures are
in `runs/s1b/preflop/results/README.md`, "3(a), read once". A is the lab file B with the preflop
search of pots of two on (`pfsearch:`, PR #205), against R (B), in bb/100:
- **The preflop leak falls**: LBR6-wide-T's win falls by 93.6 ± 6.1 (z -15.26), and the
  preflop over fcpa from 85.0 to 28.5. The flop's rises from 36.0 to 43.8 (beside).
- **The tables don't lose**: +0.4 ± 0.3 pooled over 420,000 hands (nits -2.3 ± 0.7 and tags
  -1.7 ± 0.8, lags +2.4 ± 0.9 and maniacs +4.1 ± 1.2, beside).
- **Verdict**: (b) with preflop search on is a variant worth registering (reading 4); that goes
  to the manager. Unlike the two menus (3(b)), the search cuts the leak without a cost at the
  tables. Trade-off t6: 59% of the off-menu preflop decisions are in pots of three or more and
  stay with the blueprint.
- The pilot's projection (about 10 h) overstated the judged runs (under 1 h), as its timing
  was mostly start-up; the sizes were the registered ones either way.
- **Cost**: $0.

## S1b.0: R0-P against B0 on the Mac, read once (4 Dec 2026)

Kevin's free run of `runs/s1b/mac_r0p/MAC.md` (Kevin's Mac, arm64, 8 cores; commit 6f9f68e;
Mark 3's file checked by its sha256), relayed by the manager; the figures are in
`runs/s1b/mac_r0p/RESULT.md`. R0-P (Mark 3 + N) minus B0, `compare.py`, 6,000 hands a table,
"replayed 6 times", seeds 1,301,546 to 1,301,556, 0 hands not replayable:
- **Training tables, pooled**: -18.3 ± 2.5 bb/100 over 42,000 hands (3 Dec's loss split:
  -19.4 ± 3.3, z +0.27).
- **Held-out tables, pooled** (reported only): -14.9 ± 3.5 over 24,000 (3 Dec: -23.6 ± 4.0,
  z +1.65).
- **Per table**: the largest losses at stations (-66.2 ± 10.8) and maniacs (-32.1 ± 7.7); the
  only wins at nits (+7.8 ± 3.8) and tags (+4.9 ± 4.0).
- **Reading** (`MAC.md`): it agrees with 3 Dec (no |z| over 3). The figure starts S1b.0's
  projection against B0: a candidate clears S1b's table bar (about +1.5 bb/100) only with an
  expected gain over about 19.8 bb/100, so S1b.0's result goes to Kevin under that rule before
  any money is spent on S1b.
- **Cost**: $0.

## S1b, (b) with the preflop search: the build and Amendment 1 (4 Dec 2026)

S1b - 1, $0, after the manager's go for option A of `runs/s1b/b_lab/PREREG_PF.md`. S_pf is (b)'s
searcher with the preflop search of pots of two on.
- **The build** (#210): `preflop=two` on a `search6:` name.
  - Preflop decisions go to the table preflop search on the same blueprint.
  - The searcher's own preflop actions are read by the solve that played them, so the flop
    search starts from the range S_pf played.
  - Its counts and each preflop solve's time (`preflop_solve_ms`) are in the reports.
  - Tests: with the option off, play and reports are S's; with it on, the preflop play is
    `pfsearch:`'s and the postflop play is S's in hands it didn't touch; the own-range rule on
    a constructed hand; refused without the pfleaf; an ignored test playing table-match and
    LBR6-wide-T by name.
- **What the tests showed**: in the arena (S_pf among five R) and the speed set (recorded by R
  seats), every preflop action is on the menu, so the preflop search never fires.
- **Amendment 1** (the manager's, before anything ran):
  - (b)'s A is taken as S_pf's. In its place, a 1,215-deal equivalence check on (b)'s first
    three A shards: rows hand for hand and the digest; any difference stops.
  - The speed set stays; it times the postflop path. The preflop solve times come from E's
    LBR6 records (count, p50, p95, p99, worst), reported, not a gate.
  - Compute falls from about 176 to about 166 core-hours.
  - Seeds: `s1b0-b-lab-n-pfsearch`, 1,301,558 to 1,301,565.
- **Next**: after t1, alone in the container: the pfleaf, the equivalence, the pilot, then E, T
  and speed; A's check once (b)'s results are merged.
- **Cost**: $0.

## S1b step 3(b), t1: read once, the menus' table losses shrink with training (5 Dec 2026)

S1b - 1, $0 in the container, as `runs/s1b/preflop/T1.md` fixed it; the figures are in
`runs/s1b/preflop/results/README.md`, "t1, read once". The menus' 32M files against R (B at
64M) at the seven training tables, 60,000 hands a table, paired by deck with the 64M runs, in
bb/100:
- **Q_re**: -13.0 ± 0.9 at 32M, -6.8 ± 0.9 at 64M, change **+6.2 ± 0.7** (z +8.66).
- **Q_op**: -14.0 ± 0.9 at 32M, -7.3 ± 0.8 at 64M, change **+6.7 ± 0.7** (z +10.11).
- **Reading**: for both, the table loss shrinks with training, which is consistent with
  trade-off t1 (undertraining on the bigger trees) without proving it. Every table gains.
- **Beside, the calibration**: B16 -13.0 ± 0.8 and B32 -6.4 ± 0.6 against R. At equal
  iterations the menus stay about as far behind B. Per information set (the menus' 64M files
  at 0.26 and 0.33, B32 at 0.42) they lose about what B does at similar training. Whether the
  menus match B at B's training per information set (about 207M and 167M iterations) is open
  and goes to the manager.
- **The container restarted** during Q_op32's maniacs table. It was played again from its first
  hand on the same seed, and the cut-off try was overwritten unread.
- **Cost**: $0, 5 h 32 min.

## S1b.0, candidate (b) on lab_n: read once, S gains at the tables and is far less exploitable (6 Dec 2026)

The S4/S5 worker for Manager Fred, as `runs/s1b/b_lab/PREREG_N.md` fixed it: the searcher S on the
lab R0 without P against that blueprint R. Shards played in the container ($0) and on the
third and fourth cloud runs (`runs/s1b/b_lab/cloud/CLOUD.md`), merged with 4add526's
`tools/shards.py` once all were done, read once. Figures and files:
`runs/s1b/b_lab/results_n/README.md`. In bb/100:
- **T** (seven training tables, 10,800 hands each, pooled, "replayed 6 times"): **x_T = +13.44
  ± 2.14**, z +6.28. Every table gains: stations +36.0 ± 10.9, mixed +15.8 ± 5.2, maniacs +15.1
  ± 5.9, lags +12.0 ± 4.1, fish247 +5.1 ± 3.8, tags +5.0 ± 2.6, nits +5.0 ± 2.5.
- **E** (LBR6-wide-T, 12,000 deals, paired by deal, all-in equity): +295.4 ± 6.7 against R,
  +125.0 ± 7.5 against S, **De = -170.4 ± 7.1**, z -23.8 (A6: -164.4 ± 6.3).
- **Guards**: x_T + 1.96 SE_T = +17.6 ≥ 0, and De + 1.96 SE_E = -156.4 < Te (20, provisional).
  Both hold. p_T = 1.7 × 10^-10, p_E under 10^-100.
- **Reported**: the arena (S among five R, 8,100 deals) +0.07 ± 3.67, AIVAT +1.55 ± 2.82; speed
  on one thread p50 319 ms, p95 13.8 s, p99 25.2 s, worst 42.4 s (the two-player turn), no
  fallback; 29.3 solves a deal against LBR6, `past_leaf` 0.57%, no fallback or illegal action.
  The bank's EV loss isn't built (the bank can't seat `search6:`).
- **Reading**: the selection rule and Te are Kevin's, so the figures rank nothing yet; the lab
  gain for the rule is x_T. This is the screen's figure on one training, never (b)'s gain.
- **Checks**: 58 shards played both in the container and on the fourth run are the same to the
  bit; the first done counts. One container restart (es-005), played again from its start,
  its partial files deleted unread.
- **Seen early**: es-008's line (5 Dec) and es-000's report (6 Dec, minutes before the merge),
  one shard of 100 each. Nothing was decided on them.
- **Cost**: the fourth cloud run about $4.21 (188 shards, 2.37 hours; T took 51 CPU-hours
  against about 23 projected), so (b)'s cloud total is about $13.64 of the $19.43 approved;
  the container $0.

## S0: E1b, the no-pruning lab bank, results (6 Dec 2026)

Run as pre-registered above, with its amendment.
- **Cost and time:** $0, this container's 4 cores, about 9.8 container-hours: 3 Dec 21:00 to
  4 Dec 04:35 UTC, then 6 Dec 12:46 to 14:56 UTC.
- **Records** (`runs/s0/evaluation/bank_np/`):
  - `analyze.py`, unchanged since its pre-registration, and its output `analysis.txt` and
    `analysis.json`;
  - `results/`: every reading with its per-deal or per-hand rows, plus the binaries' and k10's
    sha256;
  - `STATUS.md`: the interruptions.
- Everything here is proposed for Kevin; no gate changes.

**How it ran.**
- N0, then N1 to N5. Each was trained to 16M, 32M and 64M, then read on every metric.
- Times a run:
  - training 0.69 to 0.78 h;
  - BR6 0.43 to 0.51 h;
  - LBR6-wide-T about 0.12 h a deal set;
  - LBR6 fcpa6 0.01 h;
  - the arena 0.04 h;
  - the seven tables 0.09 h.
- Interruptions (`STATUS.md`). No reading was used in part: every result is written to a
  temporary file and renamed only when it completes.
  - **A container restart, 4 Dec about 00:58 UTC**, stopped N2's 32M-to-64M stage. The stage was
    rerun from the 32M checkpoint, the path every stage takes.
  - **The pause, 4 Dec 04:35 to 6 Dec 09:54 UTC**, was Kevin's usage decision. It stopped one
    LBR6 reading 30 seconds in.
  - **After resuming, the container was reclaimed while the session was idle**, so nothing ran
    until 12:46 UTC.
  - `steps.jsonl` therefore lists `train-N2-64000000` twice and `lbr6-widet-N4-1300911` three
    times.
- `compare.py` replayed every decision on the tables: 0 not replayed in every `.out`.

**Results** (`analysis.txt`): σ_T by the method of moments, with its 95% interval by test
inversion. The E1 column gives E1's R and B1 to B5 (pruning at -3M), read on the same deals,
except where it is marked as nine or eight runs.

| Metric | Runs | Scores (N0 to N5) | σ_T (95%) | Evaluation sd a run | E1, pruning |
| --- | ---: | --- | --- | ---: | --- |
| LBR6-wide-T A6, 3,000 deals, 1,301,909 | 6 | +339.8, +332.5, +321.3, +308.7, +333.7, +328.9 | **8.4** (0 to 26.0) | 7.17 | 4.4 (0 to 19.5) |
| LBR6-wide-T all-in equity, 1,301,909 | 6 | | 6.5 (0 to 26.0) | 9.33 | 2.4 (0 to 16.5), nine runs |
| LBR6-wide-T A6, fresh deals 1,300,911 | 6 | +344.9, +341.3, +335.5, +345.8, +346.6, +348.3 | 0 (0 to 9.0) | 7.00 | 5.3 (0 to 20.5) |
| LBR6-wide-T A6, both deal sets (6,000 deals) | 6 | +342.3, +336.9, +328.4, +327.3, +340.1, +338.6 | **3.8** (0 to 14.0) | 5.01 | 0.7 (0 to 11.5), post hoc in E1 |
| LBR6 fcpa6 A6, 40,000 deals | 6 | +39.0, +39.1, +38.7, +38.3, +39.2, +37.7 | **0** (0 to 0.7) | 1.24 | 1.0 (0 to 3.0), eight runs |
| BR6 (256M iterations, 1M hands) | 6 | +5.78, +5.67, +6.09, +5.15, +6.20, +5.51 | **0** (interval empty, below); 0.39 (0.25 to 0.9) with all of the spread counted as training | 1.19 | 0 (0 to 1.65), nine runs |
| Arena, each N at one seat among five N0, plain | 5 contrasts | -0.22, +0.06, -0.15, -0.08, -0.49 | **0** (0 to 0.43) | 0.41 | 0 (0 to 0.69) |
| the same, AIVAT | 5 | -0.35, +0.26, +0.10, +0.26, +0.02 | 0 (0 to 0.67) | 0.28 | 0.12 (0 to 0.81) |
| Training tables, mean of the seven (`compare.py` against N0, "replayed 6 times") | 5 | +0.38, +0.21, +3.69, -1.06, +3.18 | **1.0** (0 to 5.5) | 1.79 | 0.76 (0 to 5.25), E1's post hoc method |

- **BR6's interval is empty.**
  - The six readings spread less (sd 0.39) than independent errors of 1.19 each would allow,
    so even σ_T = 0 is rejected at the lower tail.
  - A likely cause: the runs share the 1M valuation hands (seed 1,301,908), so their errors are
    correlated and the independent-errors model overstates them.
  - The bound with all of the spread counted as training, 0.39 (0.25 to 0.9), is the usable
    figure.
- **The two wide-T deal sets** over N0 to N5 correlate +0.15 (E1: -0.30). Seed 1,301,909 reads
  σ_T 8.4, while the fresh deals read 0; with six runs, neither is far from the other's interval.
- **Per table** (covariance from the per-hand rows):
  - σ_T is 0 on five tables, 4.3 on mixed (0 to 16.5) and 5.2 on maniacs (0 to 22.5).
  - N0's common offset (the mean of the five contrasts) is largest on tags, +4.10 ± 2.11
    (z +1.94), and on stations, +8.99 ± 7.58 (z +1.19). Every other table has |z| ≤ 1.10, and
    the mean of the seven is +1.28 ± 1.76.
  - None reaches the 2.69 that seven two-sided tests at 5% need. E1's R had fish247 at z +2.51;
    N0 has fish247 at +0.03.
- **Runs per arm for 80% power** (pooled t, m = n, one-sided α 0.025, at σ_T's point estimate
  and its upper 95% end; `calibrate.py`'s table 3):
  - LBR6-wide-T, 3,000 deals: 6 and 30 at a 20 bb/100 margin, 4 and 12 at 33;
  - LBR6-wide-T, 6,000 deals: 3 and 10 at 20, 3 and 5 at 33;
  - BR6: 3 at 4.2, 7 at 2 (σ_T 0);
  - LBR6 fcpa6: 3 at 5, at both ends;
  - the arena: 4 and 7 at 1;
  - the tables' mean: 4 and 23 at 5.
- **The three looks** (table 4, a bank of 5), LBR6-wide-T at a 20 bb/100 margin:
  - 3,000 deals, σ_T 8.4:
    - true difference 0: PASS 2.2%, FAIL 96.1%;
    - true +20: PASS 56.9%, FAIL 19.2%, INCONCLUSIVE 23.9%, 3.7 runs on average.
  - 6,000 deals, σ_T 3.8:
    - true 0: PASS 1.3%, FAIL 98.7%;
    - true +20: PASS 92.9%, FAIL 6.4%, INCONCLUSIVE 0.7%, 2.4 runs on average.

**What it decides**, under the pre-registered rules:
- **This is the bank for S1b.0's lab case-B comparisons without pruning.** Candidates trained
  without pruning are read against N0 to N5 on these deals and settings (`bank_np/results/`).
  E1's bank stays the one for comparisons that keep pruning at -3M.
- **The run counts per metric** are the ones above (proposed).
- **LBR6-wide-T as a primary metric, by E1's rule at 3,000 deals: no, narrowly**, as in E1. The
  rule allows at most 5 runs an arm; the count is 6 at α 0.025 (5 at 0.05).
  - Beside it: at 6,000 deals, 3 runs at the point estimate and 10 at its upper end.
  - The manager decision of 3 Dec sets 6,000 deals for plans pre-registered from now on,
    S1b.0's included.
- Nothing is promoted or rejected.

**Secondary (decides nothing): no pruning minus pruning at -3M**, at 64M, on the same deals.
- Six runs an arm. The SE combines both banks' evaluation errors and the pooled training sd; the
  95% interval is from t with 10 degrees of freedom. Positive means no pruning is more
  exploitable.
- The estimates:

  | Metric | No pruning minus pruning | z | 95% interval |
  | --- | --- | ---: | --- |
  | LBR6-wide-T A6, 6,000 deals | +2.45 ± 3.19 | +0.77 | -4.66 to +9.56 |
  | LBR6-wide-T, seed 1,301,909 | +0.65 ± 5.46 | | |
  | LBR6-wide-T, seed 1,300,911 | +4.25 ± 4.54 | | |
  | LBR6 fcpa6 | +1.29 ± 0.93 | +1.40 | -0.77 to +3.35 |
  | BR6 | +1.39 ± 0.70 | +1.97 | -0.18 to +2.96 |

- Every point estimate leans slightly towards pruning, and no interval excludes 0.
- BR6's SE takes the evaluation errors as independent. Both banks were valued on the same
  hands, so it is probably overstated, and the BR6 difference may be clearer than z +1.97 says.
  The valuations don't keep per-hand values, so this can't be checked from these files. A
  paired valuation on common hands would settle it if it matters.
- Kevin's choice of no pruning for S1b rests on `runs/phase8b/cfr_pruning/AUDIT.md`, not on this.
- **Speed.** Training to 64M averaged:
  - no pruning: 24,439 iterations a second, 0.73 h;
  - pruning: 21,141, 0.85 h.

  This doesn't measure pruning's cost. Pruning skips work, so it should be the faster arm.
  Within E1b alone, speeds vary by 13% (22,894 to 25,772), so the container's speed varies,
  and the banks ran on different days.

**Kept and not kept.**
- **Kept:** the readings, all in `results/`, with the per-deal and per-hand rows.
- **Not kept:** the strategy files, under the manager decision of 3 Dec. They are in this
  container's scratch directory only.
- **Retraining:** a new bank of the configuration retrains at $0 from:
  - `specs/` and `run.sh`;
  - the binaries' sha256, from main at 0107730;
  - E1's k10 build log.

  Four-thread training doesn't repeat bit for bit (E1), so a retrain is a new bank, not these
  files.

## S1b.0, (b) with the preflop search on (S_pf) on lab_n: read once, the preflop leak falls and the tables hold (7 Dec 2026)

`runs/s1b/b_lab/PREREG_PF.md` with Amendment 1, option A, $0, in the S1b worker's container from
41eec61; read once on 7 Dec at 04:26 UTC beside (b)'s merged files (#218). Full record:
`runs/s1b/b_lab/results_pf/README.md`. bb/100, ± one SE.

| | Figure | Bar | Holds |
| --- | --- | --- | --- |
| 1. Δ_E, LBR6-wide-T against S_pf minus against S, 12,000 deals paired, all-in equity | **-85.13 ± 6.86** (z -12.4) | + 2.5 SE < 0; preflop over fcpa 86.3 to 25.6 | yes |
| 2. Δ_T, S_pf minus S against R, 75,600 hands, replayed 6 times | **-0.23 ± 0.88** | pooled + 1.96 SE ≥ 0; each table + 2.45 SE ≥ 0 | yes, all seven |
| 3. Postflop streets over fcpa up by more than 5 | flop +0.35, turn +0.41, river -0.03 | | none |
| 5. (b)'s form: x_T(S_pf); De_pf | +13.21 ± 2.20; -255.50 ± 8.15 | guards | both hold |

- **Reading: S_pf is the (b) searcher worth carrying forward** (the manager's call). Against S,
  LBR6's preflop min-raise won 74.4 over fcpa; against S_pf, 2.4.
- **Per table**, Δ_T: mixed +0.1 ± 2.3, stations -0.5 ± 1.0, nits -2.7 ± 1.6, tags -2.1 ± 2.6,
  lags -2.4 ± 2.4, maniacs +5.7 ± 3.8, fish247 +0.3 ± 1.3. The per-table bar only detects losses
  of about 4 to 7 bb/100 at nits, tags and the busier tables (about 2 at fish247 and stations),
  so this pass is not evidence against 3(a)'s nits (-2.3 ± 0.7) and tags (-1.7 ± 0.8) losses;
  nits and tags read the same way here. Option B (about $16) would see them; it goes to Kevin.
- **A** (Amendment 1's equivalence check, a-00 to a-02): S_pf's rows, header, digest and
  counts equal (b)'s; the preflop search never fires among R. (b)'s A stands for S_pf's.
- **Speed**, the registered set (800 decisions): p50 378 ms, p95 16.0 s, p99 28.9 s, worst
  51.7 s, no fallback or deadline violation at the 59 s guard; the preflop search doesn't fire
  there. Its own solves in E: 42,041, p50 9.7 ms, p95 28.4, p99 40.9, worst 931.
- **Coverage**: 57% of the off-menu preflop decisions (pots of three or more) stay translated.
- **Deviations** (none changes what is played or read): the speed run's R name; a container
  restart during speed; A's check reading the counts from table-match's stdout line; ten memory
  kills of stations shards (four replayed alone, the same seeded hands); the reading's check on
  R's per-hand results allowing 10^-9 bb (244 hands differ by at most 5.7 × 10^-14).
- **Compute**: 174 core-hours, about 23 container-hours for the judged runs. **$0.**
- **Next** (`runs/s1b/b_lab/pf/NEXT.md`, "Pass"): option B and the trade-offs p1, p3, p4, p5 to
  Kevin; S1b.0's decision note gives him the projection against B0 with S_pf's figures.

## S1b.0: Kevin's decisions, and option 2's free check, the menus at 128M: both losses keep shrinking, Q_op's more slowly (7 Dec 2026)

**Kevin's decisions** (7 Dec, on the manager's recommendation, `runs/s1b/S1B0_DECISION.md`):
- approved as proposed in `runs/s1b/b_lab/pf/NEXT.md`: the selection rule as ROADMAP 4.2 writes
  it, a transfer factor of 0.5; Te 20 for S1b.0's LBR6-wide-T guard; 3 runs an arm (LBR6-wide-T,
  6,000 deals) when two trainings are compared (recorded in ROADMAP 4.2 and section 13 item 23,
  EVALUATION.md 7.1);
- go: option 2's smaller free check (below);
- on hold, no change: option 1 (the full S1b run), option B and option 3. Nothing paid.

**The free check**, as `runs/s1b/preflop/T128.md` fixed it before any iteration past 64M:
Q_re and Q_op continued from their 64M checkpoints to 128M, $0 in the S1b worker's container,
read at the seven training tables against R as t1 did (60,000 hands a table, paired by deck with
the 32M and 64M runs). Figures: `runs/s1b/preflop/results/README.md`, "t128, read once". bb/100:
- **Q_re**: -13.0 (32M), -6.8 (64M), **-1.7 ± 0.8** (128M); change 64M to 128M **+5.1 ± 0.6**
  (z +8.01), pace no clear change (-1.1 ± 1.1); projected crossing **about 160M** (156M to 165M).
- **Q_op**: -14.0, -7.3, **-4.0 ± 0.8**; change **+3.3 ± 0.6** (z +5.56), the pace **slows**
  (-3.3 ± 1.0, z -3.40); projected crossing **about 294M** (259M to 353M).
- **Reading**: both losses keep shrinking; both still lose at 128M. Q_re would cross before its
  information-set match (207M), Q_op well after its (167M). The 32M-to-64M pace had predicted
  about 137M and 136M. Undertraining explains nearly all of Q_re's table loss at these sizes;
  for Q_op something else may hold part of it. A diagnostic: nothing promoted, tuned or paid for.
- **The container restarted** during one table (Q_re128's fish247); it was played again from its
  first hand on the same seed.
- **Cost**: $0, 4 h 7 min.

## S1b.0: Q_re at 256M beats R at 64M but still trails R at matched iterations (7 Dec 2026)

The manager's next $0 step after t128 (under Kevin's standing go for $0 work), pre-registered in
`runs/s1b/preflop/T256.md` (8049c41) before any training past 128M, and read once with
`read_t256.py`. Q_re (the re-raises menu) was continued to 256M at lab scale. R (B at 64M) was
continued to 128M and 256M, so that Q_re could also be read against R with the same iterations.
Everything was played against R at the seven training tables on t1's seeds, paired by deck
(bb/100, "replayed 6 times").

- **Against R at 64M**: Q_re -13.0, -6.8, -1.7, **+1.8 ± 0.8** at 32M to 256M. It keeps improving
  (+3.5 ± 0.6 from 128M) and now beats R, just (q256 - 2 SE = +0.2).
- **R's own training**: +3.7 ± 0.6 at 128M, +5.5 ± 0.7 at 256M. Its gain halves each doubling.
- **Counted figure, matched iterations**: G256 = **-3.7 ± 0.8** (z -4.63), a loss. The gap closes
  from -5.3 ± 0.9 at 128M (change +1.7 ± 0.8, z +2.14). It is negative at every table, most at
  stations (-11.9).
- **Projection**: unchanged. R0-P stays at -9.8 at a transfer factor of 0.5 (-1.7 at 1.0) against
  +1.5, and (c) adds its +0.1 from Mark 3's own tree. Beside it, not counted: against R at 64M
  (about equal training per information set), the menu would add +0.9 at 0.5 (projection -9.0).
- **Compute**: Q_re takes about 1.47 times R's time an iteration (16,075 s against 10,559 s to
  256M). Peak memory was 10.7 GB and 3.5 GB.
- **Deviation**: the idle container stopped at about 10:24 UTC, 4 minutes into Q_re's first stage
  (no waiter kept it active). The stage restarted from the unchanged 128M checkpoint at 13:01.

$0; 5 h 30 min of work from the restart. Results, files' sha256s and logs are in
`runs/s1b/preflop/results/t256/`, with a write-up in `results/README.md`, "t256, read once".
Nothing was promoted, tuned or paid for.

## S1b.0: (b) at full scale, search on R0-P, plan and pilot pre-registered (8 Dec 2026)

ROADMAP section 13's "(b) Search on R0" row, for Manager Fred: replace the assumed transfer
factor of 0.5 with a measurement. Pre-registered in `runs/s1b/r0_search/PLAN.md` before any hand.

- **Arms**: R+ (Mark 3, `never-all-in+near-all-in`, Amendment 3), S (the lab's searcher letter for
  letter, with Mark 3's 16-lane leaf tables, 117.8 GB, memory-mapped), S_pf (S with
  `preflop=two`), B0. The seven training tables only.
- **Statistic**: G = S minus R+ (the lab's x_T on Mark 3), R+ minus B0 on the same decks, and
  H = S minus B0 as each deck's sum of the two (SE from the per-deck sums). The transfer factor
  f = G / 13.44 with a Fieller interval, reported. H enters the projection at factor 1.0
  (Kevin's rule of 7 Dec for what is measured on Mark 3): it closes the gap if H ≥ +1.5, falls
  short if H + 1.96 SE < +1.5. Read once.
- **Sizes**: N_T the smallest multiple of 600 in [3,000, 12,000] with a projected SE_G ≤ 3.0
  from the pilot's per-deck sd (5,400 at the lab's); the leaf at 16M deals.
- **No $0 route** (a technical limitation): the leaf tables exceed a container's disk and the
  Mac's, Mark 3 is only in the bucket and on the Mac, and the build at 16M deals is 137 to 450
  core-hours.
- **The pilot** (a small paid run, cap $4.80, central about 1.1 h and $2.60 on c4a-highmem-64
  Spot): the leaf at 250,000 deals, the pfleaf, 1,200 hands a table of R+ against B0, S and S_pf
  against R+, and 12 deals of the latency harness. It measures the judged run's cost and checks
  for a systematic problem; its figures are never pooled or read as a result. Seeds 1,301,566 to
  1,301,575 (`seeds.json`, `s1b0-r0-search`, split from `roadmap-s1b0-comparisons`).
- **Judged run**, written in full for the independent review to run beside the pilot (PLAN.md,
  "The judged run"; `judged.json` a draft): the leaf at 16M deals and the pfleaf, both kept in the
  bucket (about $2.40 a month) for S1b's (b) launch to reuse; route A (one machine) or B (the
  leaf on a c4a-highcpu-64) by the pilot's build rate; the cap proposed as the pilot's central
  projection times 1.25; a stop read at the shards done at every table. Estimated S alone about
  $7.50 to $21 (central about $12), with S_pf $8.50 to $24. Over $10 central, so it needs Kevin's
  cap and the review's findings answered before launch.
- **Dry run** ($0, `runs/s1b/r0_search/dry_run/`): the job's 30 tests, the job end to end on the
  real engine with a 2M-iteration lab file in Mark 3's place (36 of 36 shards; two bugs found
  and fixed: a relative engine path, and the latency harness refusing R's name, now RL), and
  the launcher's dry run. From its memory figures the shard gate's reserve went from 48 to 174
  GB, so the shards can't push the leaf tables out of the page cache.

- **The independent review** (`runs/s1b/r0_search/REVIEW.md`; answered in PLAN.md, "Answers to
  the review"), fixed before the pilot: the memory gate now reserves each shard's expected peak
  (the growth still due from the running shards counted), records major faults and warms the
  page cache first (B1); the kept tables are `r0s-kept-*`, outside every results download (B2);
  the judged run uses one zone (S1); N_T is sized on SE_H, not SE_G, with the outcome odds for
  Kevin (S2: 10,200 at the lab's spreads with no correlation; at SE_H 3.0, f = 1.0 gives "can't
  tell" about 42% and "falls short" 56%); a frozen reader, `tools/s1b_r0s/read.py`, with a prefix
  rule for a stop (S3); every t shard before any p (S4); two caps for Kevin, S alone and S with
  S_pf (S5); H stays the reading whatever the R+ minus B0 check gives (S6); trade-offs a to d go to
  Kevin with the cap, (a) unmeasured (S7); and the minor items. The pilot's estimate is now 0.8 to
  1.8 h, central about 1.2 h and $2.80 (about 45 searching shards at once under the gate); the
  judged run's S alone about $8.40 to $29 (central about $15.40), with S_pf about $10.40 to $41
  (central about $20.50, at the $20 stop): the pilot's rates decide. Dry run section 5: the
  changed job on the real engine (36 of 36), the reader equal to `tools/shards.py tables`, 43
  tests.

- **Amendment 1** (9 Dec 2026, before any launch; PLAN.md, "Amendment 1"): the seeds move to
  1,301,821 to 1,301,845, the same split (each seed plus 255). The old span clashed with S_pf
  option B's (1,301,566 to 1,301,581) and S_pf's trade-offs' (1,301,582 to 1,301,595)
  registrations, made earlier on their branches and already run; this run's were unused. The old
  span goes back to `roadmap-s1b0-comparisons`. No source digest and nothing else changes.

New: `tools/s1b_r0s/` (the job, the reader and their tests), `runs/s1b/r0_search/` (PLAN.md,
LAUNCH.md for Kevin's Mac, pilot.json, judged.json, the settings examples, the dry run). $0 so
far; nothing launched, promoted or tuned.

## S1b: the full run on search, prepared at $0 (8 Dec 2026)

A worker for the manager, at $0: nothing launched, rented or paid. Option 1 of the S1b.0
decision note stays on hold (Kevin, 7 Dec). The aim: if Kevin says go, the run starts the same
day. The scope, confirmed by the manager: candidate (b) at full scale on R0-P (Mark 3 with the
never-all-in and near-all-in read), no training. Two switches: the searcher (S or S_pf,
option B's answer) and the gate's edge (5 or 10). r0_search's result (`runs/s1b/r0_search/`,
PR #224) is the plan's input: the transfer factor, the cost per hand and Mark 3's kept leaf
tables. See `runs/s1b/launch/PLAN.md`, `LAUNCH.md`, `REVIEW.md` and `dry_run/README.md`.

- **Three launches.**
  - A, the bench: every shard kind, a few each, giving rates, private memory peaks and paired
    sds. It decides nothing about C.
  - B, the leave-one-out.
  - C, the gate: run and repeat, the strength conditions, the exploiters, the reported rows,
    C against R0 at every table.

  Seeds are fixed in `make_config`: A's are `s1b-launch-bench` (1,302,841 to 1,302,880); B's
  and C's sit inside the gate rows' blocks. Before B and before C, the manager writes an entry
  here from the launch's config: its sha256, the commit, the agents, the sizes, the seeds and
  the leaf digests (`LAUNCH.md` step 8).
- **The money does not fit.** Costs are the lab's rates times a full-scale factor (central 2,
  slow 5).
  - The cheapest form is about **$184 ($445 slow)**: A with the kept leaf, B pilot-sized, C at
    edge 10 with paired exploiters.
  - As registered it is about **$2,760**.
  - About $78 is left of the $100.
  - 89% of the gate's CPU is LBR6 reading the searcher.
  - Kevin's options are in PLAN.md, "The money". Recommended first: a $0 profile of
    `search lbr6` against the searcher.
- **Safeguard 1.** Sixteen trade-offs are listed.
  - Over the line, to Kevin: a (S's iteration counts at k200), c (S_pf's preflop settings, with
    [B]), f (the leave-one-out's sizes), g (C against R0's size), h (no arena in the
    leave-one-out) and k (edge 10).
  - Changes to his registered values: j (paired exploiter sizes); l and p are listed for him.
  - The gate's power as a whole: sized for 10, a real +5 passes about 0.0001 and a real +10
    about 0.21.
- **The pipeline.** `tools/s1b_launch/` (make_config, job, read) runs under tools/cloud's
  trainer contract. It reuses tools/cloud and tools/s1b_b, and takes r0_search's kept tables by
  `--kept`. It has 78 tests on stand-in tools.
  - Found in the first dry run: a leaf table file's header records the build's seconds and the
    strategy's path. Rebuilding the same tables therefore gives a different file sha256 and
    size. The job now checks a build by a tables sha256 that leaves those two fields out, and a
    kept copy by its whole-file sha256.
- **Dry run at $0.** In this container, lab_n retrained (`33513e35...`) and k10 stand in for
  Mark 3; `--tiny` sizes; S_pf; at the launch commit 9febcadb.
  - Bench: 89 shards, exit 0. The reading worked; stop 3 fired on 12-hand noise, as it must at
    that size.
  - Leave-one-out: 100 shards, exit 0, using the bench's parts and the same tables sha256.
  - Gate: 95 shards; stopped by SIGTERM after 12 and started again, with only the 82 left
    run; exit 0; read (FAIL, as at any tiny size). The readings were done again at the PR's
    head, and each is identical.
  - The leaf job and r0_search's route (`search leaf --work`) give the same tables sha256 for
    the leaf and the pfleaf.
- **Still needing the rented machine's image.**
  - tools/cloud's bootstrap with this module on aarch64, and the bindings built there.
  - Mark 3's REUSE_ARTIFACTS and its sha256.
  - The kept tables (119 GB) linked and checked.
  - The memory budget on the real machine.
  - Every shard kind at k200 on Mark 3.

  A proposed image dry run, D0, covers these: about 1 hour, about $2.30, cap $3 (Kevin's).
- **Independent review** (safeguard 4). A fresh session read the plan and the code at
  d06d8bfd. It found three blocking problems:
  - the free check met Development exploiters;
  - the bench reading didn't evaluate the stops;
  - the dry-run record was incomplete.

  It also found nine should-fix and nine minor findings. All are answered in `REVIEW.md`; one
  stays partly open: S1, a bench shard is shorter than a gate shard.
- **The engine part, moved to PR #228** (later on 8 Dec). r0_search's pilot.json and
  judged.json pin the whole `engine/` tree, so this work's engine changes (`first_deal` in the
  bindings for the B0 arena's shards, with `tools/b0_arena.py --first-deal` and its test, and
  the searcher's `mcache`) are held in #228 until r0_search's runs have launched. No launch here
  runs before #228 is merged.

$0. Nothing was promoted, tuned or paid for.

## S1b launch: where LBR6's time goes against the searcher, and $0 savings (8 Dec 2026)

A worker for the manager, at $0 in a container (4 cores); nothing rented, paid or launched, D0
included. The manager asked for PLAN.md's option 7 (a profile of `search lbr6` against the
searcher) and any other $0 way to cut the gate's cost without weakening what it tests. Details:
`runs/s1b/launch/PROFILE.md`; runs, reports and the pricing script in
`runs/s1b/launch/profile/`.

- **The runs.** All at k10 on the lab file `lab_n.bps`, with its leaf tables, at the gate's
  seeds, using the release binary at 38601a51.
  - 40 deals each of LBR6-wide-T and fcpa6, against S and against the blueprint R, on 4
    threads.
  - The 40 deals of wide-T against S were also profiled, by call graph on a frame-pointer build
    whose deal rows are the same.
  - 1 and 6 deals against S_pf, at `mcache=32` and 4,096.
- **The cost a deal**, in CPU seconds against the searcher:
  - wide-T 23.0 (1,007 solves, 25.2 a deal; the lab's 12,000 deals had 29.3);
  - fcpa6 13.9, which is 0.60 of wide-T's (the plan prices fcpa6 at wide-T's, row n).

  Against R: 0.34 and about 0.01. `mcache` changes nothing (the same rows, counts and CPU
  within 2%), and start-up is about 4 seconds.
- **Where it goes.**
  - 79.3% is the searcher answering LBR6's range questions; 9.5% is its own decisions.
  - 69.7% is two-player turn and river solves; inside them, the exploitability checks that stop
    each solve take 13.4%.
  - Multiway solves take 11.6% and flop solves 7.2%.
  - At most 202 of the 1,007 solves serve a decision the searcher makes. The rest value bets
    LBR6 weighed and didn't make.
  - One solve already serves every hand at a public state, so nothing is left to share.
- **The savings**, on the gate at edge 10, [REG] 6,000, the central rates; the registered gate
  is $252.52.
  - **Run the strength conditions first (q).** The exploiters run in a second launch only if all
    six strength readings pass. A failed gate then costs $40.97. At a true +10 the expected
    cost is $96.88 ($69.29 with the paired sizing). It changes no condition, size or bar.
    Proposed to the manager; not built.
  - **For Kevin**, since each changes a registered size or the deciding figure:
    - j, paired sizing: $147.26;
    - r, a Neyman split of the unpaired sides: $166.73;
    - s, a control variate on j: $133.76;
    - t, A6 deciding: $183.75, or $117.85 with j.

    t is over the line: A6 minus all-in equity against S, wide-T, is −1.29 ± 3.40 at 12,000
    deals, and fcpa6 and wide-H on a searcher are unmeasured.
  - **Exact speed-ups, 0 risk.** u keeps each player's current strategy between the solver's two
    walks: up to 8% of C's CPU, not built. v is build flags for the c4a core: unmeasured.
  - **Ruled out:** thinning the exploitability checks (it changes C), fewer sizes or exploiters,
    a sequential exploiter reading, and c4a-standard-64 (the shards don't fit).
- **A6's condition, tested.** Three new tests (`engine/crates/search/tests/six.rs`,
  `six_multi.rs`, `six_preflop.rs`; moved to PR #228, the engine part, held) check S and S_pf in pots of two, multiway and before the
  flop, with bets of any size. At every decision, the searcher's range answers equal its play,
  hand by hand, to 1e-12. The largest gap is 1.1e-16, on Mark 3's own path.

$0. Nothing was promoted, tuned or paid for.

## S1b launch: the gate in two launches (q), and the exploiters' readings j, r and s, built (8 Dec 2026)

A worker for the manager, at $0 in a container (4 cores); nothing rented, paid or launched. The
manager asked for q and u to be built ("q changes no condition, size, bar or verdict, and u must
be exact"), v measured at $0 if an aarch64 path allowed it, and a one-screen summary for Kevin
at the top of PLAN.md's "The money". Later on 8 Dec **Kevin approved j (paired sizing), r (a
Neyman split) and s (a control variate on j) and declined t (A6 deciding), on the manager's
recommendation**, and the manager asked for j, r and s to be built too. Every change here keeps
out of the files r0_search's pilot.json pins (`engine/`, and the Python the comparison
imports); u, an engine change, is in PR #228 with the rest of the engine part, held until
r0_search has launched. Details: `runs/s1b/launch/PLAN.md`, `PROFILE.md`, `LAUNCH.md`,
`dry_run/README.md` (section 4).

- **q, built.** `make_config --part strength` and `--part exploiters` write C1 (the six
  strength readings and the reported rows) and C2 (the six exploiter readings) from one call;
  `--part all` is the single launch. `read.py` reads C1 alone (NEXT, launch C2, or FAIL) and
  C1 with C2 as the one gate. It refuses C2 alone, parts that differ in anything but their
  conditions, and parts that share a condition. The job checks that a part holds only its
  conditions. Tests on the stand-in tools: the two parts are the whole gate, paired and
  unpaired; a part is only for the gate; and end to end, the bench, the whole gate, then C1 and
  C2. Every shard file is the same byte for byte, and the readings are the same but for the
  parts' names, in either order.
- **j, r and s, built** (`make_config --exploiters paired|neyman|control`, `--sd-from` the
  bench's reading; `read.estimate`). The bar (Δe + 1.96 SE < Te), Te = 3.753 SE and the
  false-fail rate are the registered ones; the deals and the estimator change.
  - j: C and R0 on the same n = (sd_paired 3.753 / Te)² deals, the paired SE.
  - r: C on n deals, R0 on N from deal 0 (its first n are C's), split to cost least for the
    SE (each side in proportion to its sd over the root of its CPU a deal; C's side pays for
    R's too). Δe = C's mean minus R0's; the SE of two independent sides, or the larger one
    with the sides' covariance on their common deals where that is below 0.
  - s: C and R0 paired on n deals, R0 alone on N - n more; Δe = mean(c) - β mean(r0 on C's
    deals) - (1 - β) mean(r0 on all N), β = ρ sd_c / sd_r0 fixed in the config from the
    bench's sds, so unbiased whatever β is. Its variance sd_c²(1 - ρ²) / n + (1 - β)² sd_r0² / N
    is split by r's rule; where R0's extra deals wouldn't pay it is j (β 1). The SE comes from
    the gate's deals: Var(c - a r0) / n + b² Var(r0 beyond C's) / (N - n), a = β + (1 - β) n / N,
    b = (1 - β)(N - n) / N.
  - The config keeps each exploiter's deals on C and on R0, β and the sds (`exploiter_plan`);
    the job refuses a plan its conditions don't play; read.py refuses R0 rows that don't run
    from deal 0 past C's on C's seed and exploiter. make_config prints the exploiter
    condition's cost under every reading at the bench's rates and sds.
  - **Which one runs** (the manager's rule, 8 Dec): `--exploiters cheapest` takes, of j, r and
    s, the one whose exploiter condition costs least at the bench's measured sds, correlation
    and rates, fixed in C's pre-registration before any gate data. The config records the rule
    and every reading's cost, and the job refuses a config whose reading isn't the cheapest in
    its own projection. At the best β, s's variance is at most r's on the same deals (smaller
    by ρ² sd_c² (1/n - 1/N)) and s is j where R0's extra deals wouldn't pay, so the rule picks
    s unless the bench's figures say otherwise. Where the bench's correlation is below 0, r's
    R0 deals are sized with the sides' covariance, as its SE reads it.
  - Tests (31, `test_exploiter_readings.py`; tolerances written before they ran): the split
    reaches the SE at the least cost; each reading reaches the registered SE (also at ρ -0.46,
    and at a cost ratio of 2, where s is j) and one deal fewer of C's misses it; s costs no more
    than j or r; the rule, its record, its check and its ties; the configs, the plan check and the refusals;
    s's estimate is its definition (β 1 is j, β 0 is r); **over 400 simulated gates the
    estimate is unbiased (within 4 of its SEs) and its SE is within 15% of its spread**, for s
    at β 0.5 and 0.2 and for r at ρ 0.5 and -0.5; and end to end on the stand-in tools, the
    bench, then the gate read under r and under s, whose Δe and SE are the estimate's from the
    stand-in's own deal values.
- **The dry run** on the real engine, the reading chosen by the rule (9 Dec, `dry_run/README.md`
  section 4, at a local merge of this branch with #228; lab_n and k10, 12 hands or deals a
  condition, so none of it measures C):
  - The rule chose s at the bench's sds and rates (exploiter CPU hours: unpaired 2,312.6, j
    2,758.9, r 1,302.4, s 1,134.0). On fcpa6 s is j (β 1). On wide-T and wide-H, β is 0.025,
    with R0 on 18 deals to C's 12.
  - C1 read alone: FAIL. C2 was stopped by SIGTERM and started again, and ran its 32 shards
    once. C1 with C2 read as one gate: FAIL, every exploiter row read under s.
  - The whole gate in one launch played the same 103 shards, with the same results and the
    same reading. That held once a timing field of LBR6's reports (`local_ms_by_opponents`)
    was left out of `same_results.py`'s comparison like the other timings; the deal rows
    were the same byte for byte.
- **u, built, in PR #228** (`engine/crates/subgame/src/cfr.rs`). A node's regrets and
  prediction change only in its own player's update, so the strategy regret matching gave at
  the node in the other player's update is still current in the node's own. The solver now
  keeps it (`matched`) and reads it back, which halves the regret matching. It is exact:
  - 36 fingerprints of every number the solver keeps or returns after 30 iterations, taken
    from the code before the change, are the same. They cover river and turn, frozen nodes,
    the parallel walk, four methods, f32 and f64, and three kinds of warm start.
  - Reuse on, off and mixed give the same bits, and a spoiled kept strategy changes the
    result only with reuse on (the test shows that it is read).
  - 40 deals of LBR6 against S: the deal rows of fcpa6 and of wide-T from the binary
    before u and the binary with it are the same files byte for byte, and the reports are
    the same but for their timings.
- **u's speed** (40 deals at k10 on lab_n, 4 threads, old and new binaries interleaved): CPU
  fcpa6 555.8 s before, 541.3 s with u (0.974); wide-T 927.4 s and 880.6 s (0.950). Both are
  under the profile's 8% estimate, although regret matching was 17% of the time. Peak memory
  rose from 1,614 to 1,682 MB (fcpa6) and from 1,240 to 1,300 MB (wide-T) on 4 threads, about
  4%. At make_config's memory model that still leaves 62 LBR6 shards at once.
  `profile/u40.sh`, `profile/results/u/`.
- **v, not measured.** This container is x86_64 and no ARM machine is attached. A1 showed
  aarch64 builds (generic and `neoverse-v2`) are exact under qemu, which says nothing about
  speed. D0 or the bench can time both builds on one shard.
- **The gate's cost** (central rates, edge 10, [REG] 6,000; `profile/results/price.txt`, j, r
  and s sized by make_config's own code at the planning sds): a failed gate costs $40.97 with q,
  against $252.52. When the exploiters run, q costs $254.28 and q + u $245.55; on top of q + u,
  j $144.64, r $163.31 and **s $128.74** (expected at a true +10: $68.14, $73.04 and $63.98;
  q + u alone $94.60). PLAN.md's "The money" opens with them
  on one screen.
- **Tests.** `tools/s1b_launch/tests`: 113 passed (78 before, 4 for q, 31 for j, r and s);
  `tools/s1b_r0s/tests` pass, its pilot's sources digest included (nothing it pins changed).
  `cargo test --release --locked` in `engine/` on #228: 828 passed, none failed (33 ignored,
  the nightly ones).

$0. Nothing was promoted, tuned or paid for.

## S1b.0, S_pf option B at $0: read once, Pass; the per-table blind spot closes except at tags (9 Dec 2026)

`runs/s1b/b_lab/pf_b/PLAN.md` (fixed 7 Dec at 00c0b99 after its free check), run at $0 in five
4-core cloud containers (part 0 here, parts 1 to 4 by four runners), merged and read once with
`read_b.py` on 9 Dec at 05:29 UTC. Full record: `runs/s1b/b_lab/pf_b/results/README.md`.
`compare.py S_pf --base S`, 60,000 hands at each of the seven training tables, "replayed 6
times", fresh seeds (1,301,573 + i). bb/100, ± one SE.

| Table | Δ_t, S_pf minus S | Bar Δ_t + 2.45 SE ≥ 0 |
| --- | --- | --- |
| mixed | +1.28 ± 0.92 | holds |
| stations | -0.22 ± 0.45 | holds |
| nits | +0.17 ± 0.76 | holds |
| tags | -1.55 ± 0.91 | holds (+0.68) |
| lags | +1.85 ± 1.07 | holds |
| maniacs | +5.03 ± 1.36 | holds |
| fish247 | -0.16 ± 0.36 | holds |
| **pooled** | **+0.92 ± 0.34** (z +2.72) | Δ + 1.96 SE ≥ 0: holds |

- **Reading: Pass.** S_pf is the (b) searcher worth carrying forward (the manager's call;
  `runs/s1b/b_lab/pf/NEXT.md`, "Pass"). Option A's reading stands; nothing is pooled with it.
- **3(a)'s losses**: nits does not repeat (+0.17 ± 0.76 against 3(a)'s -2.3 ± 0.7). Tags reads
  -1.55 ± 0.91, the size of 3(a)'s -1.7 ± 0.8; it holds because the bar reaches 2.2 there, so a
  tags loss of about 1.5 is neither shown nor ruled out. Maniacs carries most of the pooled
  gain; the other six average about +0.2.
- **Beside**: S_pf and S part in 6,187 of 420,000 hands. 4 of 1,131,475 Rust decisions could
  not be replayed (tags 2, maniacs 2: a raise after an all-in for less than a full raise; the
  first example in each shard is S's), played by the simulator's fallback; option A and the
  free check had none.
- **Projection** for the decision note: (b)'s +13.44 plus S_pf's +0.92 times the transfer factor
  puts R0-P's -18.3 at about -11.1 (factor 0.5) or -3.9 (1.0), short of +1.5.
- **Compute**: 400.6 core-hours (estimated 385), 3.43 core-seconds a hand, peak 7.74 GB a
  shard, no memory kill or failed shard. Container restarts in every part (part 0 twice); 33
  shards replayed from their first hand after them, partial runs discarded. 700 shards, 2,100
  files checked against their done records' sha256s. **$0.**
- **Next**: the trade-offs p1, p2, p3, p5 and p6 stay with Kevin before S_pf is adopted; S1b's
  plan names S_pf as the searcher if he continues S1b.

## S1b.0, S_pf's trade-offs p1, p3 and p5 on lab_t: read once, one measured cost in p1 (9 Dec 2026)

For the manager: `runs/s1b/b_lab/pf/tradeoffs/PREREG.md` with Amendments 1 to 3, $0 in this
container and three runner containers; joined (`join_tr.py`, every shard's sha256 checked) and
read once on 9 Dec at 03:14 UTC. Full record: `runs/s1b/b_lab/pf/tradeoffs/results/README.md`.
The proxy is the preflop search `pfsearch:` (S_pf's preflop solves, the blueprint after the
flop) on **lab_t**, a sibling training of lab_n's spec (Amendment 1: lab_n's key wasn't
available). c is the current setting's cost (positive: the alternative does better); tables
120,000 hands each, "replayed 6 times"; E LBR6-wide-T, 48,000 deals paired. bb/100, ± one SE.

| Arm (alternative) | c pooled at the tables | Worst table bound | c_E (LBR6-wide-T) | Reads |
| --- | --- | --- | --- | --- |
| P1t, trigger 0.25 bb | **-0.53 ± 0.09** | +0.36 | +0.16 ± 1.24 | current better (pooled, nits, lags, maniacs) |
| P1s, 4 × precision | **-0.26 ± 0.07** | +0.56 | +1.68 ± 1.17 | current better (pooled, tags) |
| P1l, both pick, 16 lanes | **+0.76 ± 0.14** | +2.58 | **-25.85 ± 2.64** | costs (pooled, mixed, tags, lags); current better at E |
| P1p, final iteration | -0.19 ± 0.08 | +0.50 | -3.33 ± 1.31 | current better (tags, E) |
| P3, 80,000 deals | +0.12 ± 0.14 | +2.08 | -22.99 ± 2.70 | no cost; current better at E |
| P5, range floor 2% | +0.09 ± 0.04 | +0.99 | -2.77 ± 0.89 | costs at maniacs (+0.52 ± 0.19); current better at E |
| P3r, another draw (beside) | +0.14 ± 0.15 | +2.11 | -20.89 ± 2.55 | the leaf tables' draw |

- **p1**: not under the line (P1l's bound +2.58). One measured cost: letting both players pick
  the flop continuations wins +0.76 ± 0.14 pooled at the tables (mixed +1.54 ± 0.42), while
  LBR6-wide-T wins more against it, +4.96 ± 2.24 beside the draw (against P3r, written after
  the reading, `beside_p3r.py`). A candidate for its own test, not adopted. The other three
  settings cost nothing measurable; the trigger and the precision are better than their
  alternatives at the tables.
- **Kevin's decision (9 Dec 2026, on the manager's recommendation)**: S_pf is adopted with p1,
  p3 and p5 at their current settings; P1l is not adopted (its table gain comes with more loss
  to LBR6-wide-T, and resistance to exploitation ranks above it).
- **p3**: no measured cost; "not under the line" only by resolution (maniacs' bound +2.08;
  a plain redraw reaches +2.11).
- **p5**: under the line; one flag at maniacs, of 56 readings where about 0.7 are expected by
  chance; the floor is worse against LBR6-wide-T.
- **Beside: the leaf tables' draw moves LBR6-wide-T by about 21** (C's tables against P3r's,
  the same build on another seed, 20.89 ± 2.55; the gap is after the flop), seven times E's
  SE, and the tables not at all (P3r pooled +0.14 ± 0.15). An E figure of a preflop-search
  agent on one draw carries that spread. Nothing completed is reinterpreted.
- **Beside, never judged**: no fallback and no illegal action in any arm; the engine could
  not replay 16 of about 2.3 million decisions in each comparison; C's compare.py flags are
  the lab blueprint's known ones (10 folds of AA before the flop in 840,000 hands).
- **Deviations**: Amendments 1 to 3 (lab_t; two clock fields; the split over four containers,
  with the leaf tables checked on content); two container restarts (shards replayed whole);
  the preflop search's solve times can't be reported (`search lbr6` records them only for
  `search6:` names).
- **Compute**: 61.4 core-hours judged (E 48.9, T 12.5), from 20:00 UTC on 8 Dec to 03:13 on
  9 Dec. **$0.** Every shard is in `results/shards.tar.xz`; re-reading it reproduces the
  reading byte for byte.

## S1b.0: (b) at full scale, the pilot run and read; the judged run costed and resized (9 to 10 Dec 2026)

The pilot of `runs/s1b/r0_search/PLAN.md` ran on 9 Dec 2026 under Kevin's small-run rule
(launch commit `0cd5baa8`, c4a-highmem-64 Spot, cap $4.80): 155 of 155 shards, no retry, no
restart, about **$1.87**, 0.8 hours of machine; the machine and disk deleted, the bucket kept
(`runs/s1b/r0_search/pilot_results/`: the report, 630 files and their sha256s, from the
manager's #235). Read once by the frozen reader (`read.json`); as pre-registered, its G, H and P
are not a result and are not quoted.

- **Stops**: none tripped. No illegal action; 0 fallbacks in the speed run's 27 decisions; no
  table where S loses to R+ by 3 SE; no failed shard; a private peak of 3.71 GB at most; 8 major
  faults at most; the central projection for S alone $8.91, under the $20 stop.
- **Rates**: the leaf tables at 250,000 deals in 939 s (14,595 CPU-seconds on 64 cores, 8.4 GB);
  core-seconds a hand 0.15 for R+ against B0, 2.54 for S against R+, 2.73 for S_pf (S at the
  bottom of the 2.4 to 7.2 estimated). Decision speed (12 deals, reported): median 346 ms, p95
  6.3 s, worst 6.4 s, no deadline violation.
- **[P] values**: N_T **7,800** hands a table by the rule as first written (per-deck sd of H
  16.66, projected SE_H 2.91; 10,200 had been estimated from the lab's spreads), replaced by
  Amendment 2's **30,000** (below); 5 GB reserved a searching shard, so 64
  slots; the speed run at 300 deals; **route B** (the leaf built on a c4a-highcpu-64, then the
  play run on c4a-highmem-64 reusing it; $3.11 cheaper than one machine). `judged.json`,
  `judged-build.json`, their two settings examples and `LAUNCH_JUDGED.md`.
- **Amendment 2 (10 Dec, before the judged run; `PLAN.md`)**: with the budget raised to $2,000
  (Kevin, 10 Dec), the run is sized for a clear answer, not for the old $100. N_T is the smallest
  multiple of 600 with a clear reading (closes or falls short) with probability 0.99 if the lab's
  gain carries over whole (f = 1.0): **30,000** hands a table, projected SE_H 1.48 (SE_G 1.09),
  the can't-tell window 2.9 bb/100 wide instead of 5.7. Odds at 30,000: f = 0.5 falls short
  100%; f = 1.0 closes 0%, can't tell 1%, falls short 99%; f = 1.25 2%, 45%, 52%; f = 1.5 60%,
  39%, 1%. Separating f = 1.25 from 1.5 with 95% would need 95,400 hands ($28.66 S alone): not
  chosen, listed for Kevin. The 7,800-hand projection ($8.91, odds 1%, 40%, 59% at f = 1.0) is
  kept in `read.json` as read.
- **Projected cost and caps at 30,000** (the reader's `project()`; 1.25 x central, rounded up;
  the build run $6.71 central, cap $8.40, unchanged): S alone central **$13.92**, cap **$18**
  (play $9.60, 3.1 h); S and S_pf central **$20.76**, cap **$26** (play $17.60, 6.0 h). At 21,600
  hands (a clear reading 95%): $12.02 and $16.95, caps $16 and $22; at 36,000: $15.27 and
  $23.49, caps $20 and $30. Shards stay 120 hands for t and p (the search caches are bounded
  at 1,024 entries a searcher and persist across a shard's hands; longer shards' memory was
  never measured), so the play run has 2,101 shards (S alone) or 3,851, about 8,400 or 15,400
  small files.
- **The file transfers (#236)**: the supervisor uploaded each artifact with its own gcloud call
  and listing (the pilot's 630 kept pace, but 15,400 at the same rate would trail the run by
  hours) and the Mac's download was one call a file (630 in 19 minutes). #236 uploads the small
  ones 500 to a call with one listing and checks each size, and downloads them the same way;
  real gcloud is first exercised by the build run's small records. It is to merge before the
  play run (`LAUNCH_JUDGED.md`, step 1).
- The judged run's engine includes #228 and #230 (S's and S_pf's play unchanged bit for bit, the
  solver's CPU 2.6 to 5% lower); `judged.json`'s sources are taken after they merge. The tests
  now check `pilot.json` against the pilot's own sources record and `judged.json` against the
  checkout, and a route B stand-in test plays the build run, then the play run from only what its
  reuse brings.

- **Kevin's decision (10 Dec, relayed by the manager; `PLAN.md`, "Kevin's decision")**: S and
  S_pf at 30,000 hands a table, the judged run capped at **$26** (the build run $8.40, the play
  run $17.60, route B), the caps now in the two settings examples. The kept tables (119.1 GB)
  stay in the bucket until 30 days after the judged run's report, then are deleted unless S1b's
  (b) launch on R0-P is approved by then. `LAUNCH_JUDGED.md` is the launch from Kevin's Mac, for
  his row only.

The judged run launches from Kevin's Mac once its PR is on main. Nothing promoted or tuned.

## S1b.0: (b) on R0-P, the judged run, read once: G +8.7, H -5.9, falls short (11 to 13 Dec 2026)

The judged run of `runs/s1b/r0_search/PLAN.md` at Amendment 2's size, launched from Kevin's Mac
with `LAUNCH_JUDGED.md`, route B, Kevin's cap $26: the build run (c4a-highcpu-64 Spot, launch
`2396d01c`, cap $8.40) on 11 to 12 Dec, then the play run (c4a-highmem-64 Spot, launch
`e8f7e623` with #246, cap $15.80) on 12 to 13 Dec. Mark 3's sha256 matched in both runs. Folder:
`runs/s1b/r0_search/judged_results/` (report, notes, sha256s, the build's records, the play run's
15,410 files packed, `read.json`). Read once by the frozen reader (sha256 as in PLAN.md) on main
`e8f7e623`, by the manager on 13 Dec. Nothing promoted or tuned.

- **Completeness**: 3,851 of 3,851 shards, none failed or retried, no preemption or restart; b,
  t and p at 30,000 hands at each of the seven training tables (35,000 decks, 210,000 hands a
  row pooled); short of plan at no row; no deck left out; 0 hands over and 0 unreplayable;
  `sha256sum -c` passes on the download. The largest t or p max_major_faults is 16 (stop at
  5,000); peak private 4.13 GB a shard.
- **Figures** (bb/100, pooled over the seven tables, SE from the decks):

  | Figure | bb/100 |
  | --- | ---: |
  | G = S - R+ | **+8.72 +/- 1.23** |
  | P = S_pf - R+ | +7.97 +/- 1.24 |
  | R+ - B0 | -14.63 +/- 1.13 |
  | H = S - B0 | **-5.91 +/- 1.55** |
  | H_pf = S_pf - B0 | -6.66 +/- 1.55 |
  | S_pf - S | -0.75 +/- 0.56 |

- **Reading: falls short.** H is 7.4 bb/100 below +1.5, far outside the can't-tell window
  (PLAN.md's three outcomes). The check, R+ - B0 against R0-P's -18.3 +/- 2.5, has z 1.34, not flagged.
- **Transfer**: f = G / 13.44 = **0.65**, Fieller 95% [0.43, 1.01]; f_pf = 0.60 [0.38, 0.97].
  About two thirds of the lab's search gain carries over to Mark 3; the whole gain (f = 1) sits
  at the interval's edge.
- **Per table** (H = S - B0, then G = S - R+): fish247 -8.85 +/- 3.02 (G +7.51); lags +0.94 +/-
  3.13 (+9.01); maniacs -8.36 +/- 4.80 (+17.20); mixed -8.88 +/- 3.91 (+1.95); nits +18.80 +/-
  2.00 (+9.54); stations **-51.25 +/- 7.13** (+6.36); tags +16.22 +/- 2.32 (+9.49). S beats R+ at
  every table (no table where S loses by 3 SE). The deficit against B0 is mostly the blueprint's:
  R+ - B0 is -57.6 at stations, which search narrows but cannot close.
- **Preflop search** (S_pf over S): -0.75 +/- 0.56, no gain at full scale.
- **Problems the reader counts**: preflop all-ins 100bb deep with weak or medium hands (AKo most
  often, 45 at fish247 in G), and one AA folded before the flop (lags). They come from
  Mark 3's preflop play, which S does not search.
- **Decision speed** (the speed run, 903 decisions, one thread, guard 59 s, deadline 60 s,
  reported, not a gate): median 281 ms, p95 13.0 s, p99 32.5 s, worst 40.9 s; 0 fallbacks, 0
  deadline violations; multiway pots median 1.37 s, p95 1.78 s.
- **Cost**: about **$21.08** of the $26 cap: build $9.85 (over its $8.40 cap by $1.45, all from
  the 320 GB disk billed while the stopped machine waited 17 h; GCE's time limit stops the
  machine, not the disk), recovery $0.05 (two helper VMs read the four files the build run had
  not uploaded off its disk, cap $0.50, Kevin's OK), play $11.18 (cap $15.80, about 4.75 h).
  Billing lags; these are list-price estimates.
- **Incident**: the build run uploaded the 117.8 GB leaf table twice and ran out of time before
  its last four small files (fixed by #246: each file once, small results first). The play run on
  #246 had no failed upload.
- **Kept tables** (119.1 GB) stay in the bucket until 12 Jan 2027 (30 days after this report),
  then are deleted unless (b) on R0-P is approved by then (Kevin, 10 Dec).

## S1b.0: why Mark 3 loses to B0, a diagnosis from the judged run's hands, $0 (14 Dec 2026)

A worker session for the manager, on its brief of 14 Dec: where R+ (Mark 3 as the judged run
played it) loses to B0, whether the reader's preflop all-ins and the folded AA are a bug, and
what that says for blueprint 2 (#241, #242, #237). $0: a cloud session's container (4 cores), no
paid or cloud run, nothing trained for play, nothing promoted or tuned. Write-up:
`runs/s1b/r0_search/DIAGNOSIS.md`; scripts and outputs: `runs/s1b/r0_search/diagnosis/`. The
judged run's files, the reader and `judged.json` are unchanged.

- **Method**: the shards keep results, not actions. B0 replayed exactly (210,000 of 210,000
  hands); R+'s lines found by a search over its menu that reproduces each hand's recorded
  result, nine luck features and R+'s own flags; each hand's recorded figure put on the first
  decision where R+ parts from B0. The parts add up to read.json's totals (stations
  -57.61 +/- 4.65; pooled -14.63 +/- 1.12 against read.json's 1.13).
- **Where, pooled**: before the flop -12.87 +/- 0.95 (limped pots -6.63 +/- 0.48, raised pots
  -3.67 +/- 0.68 with maniacs -18.8, folded to R+ -2.56 +/- 0.43); after the flop, weak-hand bets
  into four or more players -2.87 +/- 0.27 (stations -18.6, fish247 -2.0), the rest
  +1.10 +/- 0.48. Largest kinds: preflop folds where B0 plays on -5.68 +/- 0.35 (negative at
  every table), smaller preflop raises -3.40 +/- 0.41.
- **Stations (-57.6)**: limped pots -38.6 +/- 3.9; weak-hand bets into four or more players
  -18.6 +/- 1.8 (11bb a bet, a fifth of them all in at about 98bb into 5bb; heads-up and
  three-way the same bets cost nothing); preflop folds -15.0 +/- 1.2.
- **The all-ins and the AA fold: not a bug.** 583 flags, 331 AKo (percentile 0.054 against the
  label's 0.05); every placed all-in is the all-in action of the node the tree read (606 of 606
  spot-lines), with no translation or read-rule fault. Half come from the limp read moving the
  spot a raise level up. Cost -2.06 +/- 0.28 pooled; all-ins with top-5% hands another
  -0.64 +/- 0.19. The AA fold is a five-way 4-bet line self-play rarely reaches, -0.17 at lags.
  No fix PR.
- **Lab stand-in** (Mark 3's tree and schedule on 10 postflop buckets, 16M then 64M iterations,
  local): at the stations bet spots its all-in with a weak hand is 0.000 heads-up and three-way
  by 16M, but 0.093 (16M) and 0.052 (64M) in pots of four or more, where 11% and then 3% of the
  spots are still uniform. At the all-in spots AKo moves all in 40% (16M) and 31% (64M); the AA
  spot is never reached.
- **For blueprint 2**: B's sizes reach the raised pots (at most +3.7 pooled) and the menu
  all-ins (at most +1.2); limped pots stay with the limp read (C +0 to +4 pooled at equal
  training; training 2.8 times longer +3.3 +/- 0.7); the multiway weak-hand bets need training
  coverage in pots of four or more (four times the training roughly +0.7 pooled, if Mark 3
  moves as the lab does) or a menu change (Kevin's, safeguard 1), ceiling +2.9 pooled. Mark 3's
  own frequencies at every spot: one $0 command on Kevin's Mac (DIAGNOSIS.md, section 2).
- **Cost**: $0.

## S1b: a stronger base blueprint, planned at $0 (10 to 15 Dec 2026)

A worker for Manager Fred, after Kevin raised the budget to $2,000 (10 Dec) and asked for the
strongest route. `runs/s1b/blueprint2/PLAN.md`. $0, nothing launched or promoted; every paid
step's cap goes to Kevin.

- **Where R0-P loses** (3 Dec's split, the same agent as R0-P, each hand credited to its first
  parting decision; the mean of the seven training tables, -19.4): hands with a limp read as an
  open -11.0 (preflop -7.47, postflop -3.54; stations -52.3, fish247 -14.9); unlimped preflop
  -7.40 (maniacs -26.9, all facing a raise; stations -16.1); postflop in unlimped pots -0.19;
  misread all-ins -0.47; off tree -0.10. Multiway preflop isn't separable from the records.
  B0 wins +111.2 raw at stations where the blueprint loses: much of the limp loss is B0's
  exploitation of the bots.
- **Tree sizes at k200** (`blueprint size`, main, today): six-lean 1,384,710,084 sets (Mark 3's
  stage log agrees); six-lean-reraises 4,374,137,660 (3.16 times, checkpoint about 196 GB);
  six-lean-opens 3,557,529,020; six-lean with limps 10,068,336,284 (7.27 times); reraises with
  limps 30.05B (dense 781 GB, doesn't fit 512 GB).
- **Recommended, Route 1: Mark 3 trained on.** A0 reads the calibration's 2,048M and 4,096M
  files (kept, never measured at the tables; Phase 8's Check 1 was approved but never run)
  against R+ at the seven training tables with LBR6-fcpa6, LBR6-wide-T and the arena: about $2,
  cap $4.80 (small-run rule; 4,096M repeated on fresh decks), or an 8-vCPU machine beside
  r0_search, or $0 on Kevin's Mac. A1
  continues Mark 3's run from its 4,096M checkpoint with pruning off (T29) to 8,192M, 16,384M and
  32,768M, each doubling read against the one before and continued only while 0.53 times the
  last gain clears 0.025 bb/100 a dollar of the next doubling (ROADMAP 2.10's curve rule):
  $19.2 central if it stops at 16,384M, $38.7 to 32,768M, $50.6 slow, cap $60. The new base's
  leaf tables: about $6.8, cap $8.40. Route 1 in all: $28 to $48 central, $63 slow, caps $73.20.
  About 1.5 to 2.5 days at the 72-vCPU quota; a higher quota runs it beside other runs but
  doesn't shorten the training.
- **Expected** (blueprint, training tables, over R0-P): about +4 (+1.5 to +6.5) from the 4,096M
  file, by the lab's t256 doublings mapped by iterations per information set; about +1.3 more to
  16,384M and +1.5 to 32,768M; about +5 in all (+2 to +8). The share that survives S_pf (alpha)
  is unmeasured; an optional $0 lab check gives it.
- **Not recommended now**: Q_re at full scale (about $300 central, about +1 over Route 1 at equal
  training per information set, about 0.004 bb/100 a dollar) and limps for everyone (about $680,
  about +0.5). Shown not to help: bigger preflop menus at matched iterations, more buckets, limps
  at equal iterations, L, snapshot-mean dense, IW pruning at -30,000.
- **Said once**: with S_pf (+7.2 to +14.4 projected) and Route 1, the central projection against
  B0 is about -4 from -18.3; +1.5 only near the top of every range.
- **Seeds**: `s1b-blueprint2`, 1,302,961 to 1,303,000 (`seeds.json`).
- **Kevin's decisions**: A0's machine; A1's cap after A0; whether "+2 in all" applies to A1
  alone or to the series, and whether the per-dollar bar may stop it early; continuation or a
  fresh unpruned run (+$5.5 to $7.2); trade-offs t1 (the menu) and t3 (limps), unknown and kept
  from R0-P; when S1b launches on the new base.
- **Not verified**: that Mark 3's run folder still holds the 2,048M and 4,096M files and the
  4,096M checkpoint (a listing on Kevin's Mac, $0).
- **Later the same day** (Manager Fred, Kevin's guidance): the plan is now the synthesis of the
  design worker's `DESIGN.md` and the crossover worker's lab results, folded in when they land
  (PR #237 stays a draft). A0 repeats the 4,096M comparison on fresh decks (cap $4.80) and its
  job code gets a fresh-session review; A1 waits for the free check and the crossover reading.
  New section 10: play-time memory and decision speed against the app's 10 s deadline with the
  blueprint fallback (reported, not a gate): Route 1 keeps S_pf's leaf tables at 117.8 GB (f16
  about 59 GB), Routes 2 and 3 multiply them by 4.1 and 4.6; S_pf's lab speed on one thread,
  p95 16.0 s, would fall back on roughly 5% to 10% of decisions at 10 s.
- **15 Dec, the synthesis: the recommendation changes to Route L** (Manager Fred's brief of 15
  Dec; `PLAN.md` rewritten, PR #237). Folded in: the crossover ladder (PR #240), the design
  worker's `DESIGN.md` (PR #241) and the judged run's diagnosis (#250). $0; nothing launched.
  - **Why**: at matched lab iterations `six-lean` with merged limps (Vlm) is ahead of `six-lean`
    from 256M on, +3.48 +/- 0.74 at 2,048M (+3.21 at equal seconds), on six of seven tables,
    and LBR6-wide-T wins 8.2 +/- 3.6 less against it. The re-raise menu (Vre) hasn't crossed
    (-1.01 +/- 0.50), though LBR6-wide-T wins 74 less against it. The diagnosis puts -12.9 of
    R+'s -14.6 before the flop, -6.63 of it in limped pots, which S doesn't search.
  - **Route L**: `six-lean`, `limp: merged`, k200, dense with the full average, no pruning;
    3,334,421,084 information sets (2.41 times Mark 3), 7.33B slots, 188 nodes an iteration,
    dense 88.4 GB, export peak about 130 GB (c4a-highmem-64), strategy file 14.66 GB. Speed
    241,000 a second central (410,000 / the crossover's rho 1.70), 176,000 slow. Read at
    2,048M and at 4,096M against R+, plus directly against Mark 3's 4,096M file at matched
    iterations (the run stops there, about $16, if merged limps are shown worse: x - 2.5 SE
    <= -2.0), then doubling by doubling under the curve rule. Central $35 (stop at 8,192M),
    **$60 (16,384M, the expected stop)**, $110 (32,768M); slow $154; **cap $180**. The final
    reading (fresh decks and a repeat) and the leaf tables in one run: central $22, cap $30.
    With A0 (kept, cap $4.80): central about $84, caps $214.80.
  - **Expected** (blueprint, training tables, over R+, lab transfer 0.5 to 1.0): +6.9 (+5.3 to
    +10.6) at 16,384M, of which the menu about +1.7 (+1.3 to +2.7) over Mark 3 trained as long.
    With S on top, about -0.7 against B0 (-3.3 to +4.7), from S's -5.91 on R+.
  - **Counted here**: the merged game's two-player turn starts, 120,922 (a scratch walk of the
    graph, which reproduces 45,999 for `six-lean` and 355,367 for unmerged limps), so S's leaf
    tables on it are 309.6 GB in f32 (154.8 GB in f16); Q_re with merged limps 21.55B slots,
    9.85B sets, dense 260 GB.
  - **Corrected**: the 10 Dec draft's leaf tables for Q_re and for limps for everyone (4.1 and
    4.6 times Mark 3's, from `blueprint size`'s distinct turn states) are **355 GB** (138,731
    two-player turn starts) and **910 GB** (355,367) in f32, `DESIGN.md` 3.2's node counts.
  - **Kept**: A0 first (Mark 3's 4,096M file is M4's comparator); A1 becomes the fallback.
    **Not recommended now**: Q_re, unmerged limps, Q_re with merged limps; design B continues
    on its $0 engine track and its lab checks L1 and L2, B with limps being the natural next
    base, with Route L's file the one it must beat.
  - **Free check additions** ($0, about two container-days): fresh lab Vlm and C to 1,024M;
    Vlm against C directly with the off-tree share; LBR6-fcpa6; the arena; BR6 (reported);
    search and its leaf build on the merged graph; the near-uniform share at limp lines and in
    pots of four or more.
  - **To Kevin**: limps on the tree (his 2 Dec decision kept them off pending the $0 study);
    Route L's cap; A0's machine; the curve rule's per-dollar part; trade-offs t1 (the re-raise
    menu's robustness forgone) and t4 (the multiway postflop menu kept).
  - **Seeds**: `s1b-blueprint2-route-l`, 1,302,921 to 1,302,960, registered; `s1b-blueprint2`'s
    description updated (Route L's curve readings reuse A0's seeds on purpose).

## S1b design B, part 6: the representative's error at lab scale, pre-registered (15 Dec 2026)

The part 6 worker session (INTERFACES.md section 3, part 6, "Measurement for Kevin"; safeguard
1, review finding 7 of #242). With shared storage a group's leaf table is solved at its median
stack-to-pot member and read at every member; what that costs is measured here before design
B's tables are built at full scale. $0 in the part's container (4 cores, 15 GB); nothing is
promoted, tuned or certified. Pre-registration, scripts and results:
`runs/s1b/blueprint2/p6/` (PREREG.md, setup_p6.sh, run_p6.py, read_p6.py).

- **The file**: B, the lab spec (`runs/phase8b/s1a/lab_dense_spec.json`) with `"share":
  "spr13"`, six-lean, k10 tables, 64M iterations on 4 threads.
- **Tables**: R (`search leaf`, one table per group at its median member) and E
  (`examples/leaf_rep.rs build`, one table per start), turn starts (16 lanes) and flop starts (7
  lanes), 20,000 deals, R and E of a start on one seed; noise builds of E on other seeds. The
  report (`leaf_rep report`) checks every group's table in R against E at its representative,
  bit for bit, and gives by start and stack-to-pot band the mean and largest difference between a
  member's table and its representative's, in pot shares and big blinds, beside the noise.
- **The match**: `compare.py R --base E` at the seven training tables, the same search agent
  (gate settings, preflop search of pots of two) with each arm's tables, "replayed 6 times", each
  deck one unit; R minus E in bb/100 pooled and by table, read against safeguard 1's 2 bb/100
  line in the no-worse form. Length from a timing pilot (60,000 hands a table if within 10
  container-hours, else the largest multiple of 600 within). Seeds `s1b-bp2-p6-representative`,
  1,302,901 to 1,302,920.
- **Training and tables** (`results/`): B in 2,687 s (23,825 it/s), 6,929,570 decision points
  in 2,457,862 groups. Turn starts 45,999 in 7,247 groups (R 46 MB, E 295 MB); flop starts 1,701
  in 141 groups (R 113 MB, E 1.36 GB). Every group's R table equals E at its representative, bit
  for bit; the expansions read back exactly.
- **The table report**: a member's table against its representative's, mean and largest, in pot
  shares: turn 0.0073 and 1.33 (0.94 and 47.5 bb), flop 0.0143 and 2.05 (0.60 and 69.4 bb).
  The noise builds (E on another seed): turn 0.051 and 1.92, flop 0.21 and 16.7. Every turn
  start above a stack-to-pot ratio of 6 is alone in its group; R equals E bit for bit at 14,699
  of the 45,999 turn starts and 328 of the 1,701 flop starts (`equal_members.py`).
- **Timing pilot** (1,302,905, 120 hands a table): no stop. The arms parted in none of the 840
  hands, so it projects an SE of 0. A diagnostic replay of 36 of its hands (`probe_arms.py`)
  found the arms' chances apart at 3 of 55 decisions, all in one re-raised pot of two (0.014 to
  0.141 in one action's probability), equal bit for bit elsewhere; the keyed draws agreed. **N =
  9,000 hands a table** (1,500 decks, 105 shards of 600), projected 9.53 container-hours.
- **Result** (`results/judged/reading.txt`, `reading.json`; read once, 15 Dec 2026): R minus E,
  replayed 6 times, each deck one unit, **+0.19 ± 0.37 bb/100 pooled (z +0.52) over 63,000
  hands: within 2 bb/100** (x - 2.5 SE = -0.73; MDE 3.34 SE = 1.22 bb/100). By table, bb/100:

  | Table | R - E | Hands where the arms part (non-zero after the replays) |
  | --- | --- | --- |
  | mixed | -0.90 ± 1.41 | 46 (40) |
  | stations | -0.01 ± 0.76 | 40 (36) |
  | nits | +1.00 ± 0.66 | 38 (26) |
  | tags | -0.87 ± 0.73 | 41 (39) |
  | lags | +1.43 ± 0.62 | 39 (36) |
  | maniacs | +1.00 ± 1.50 | 27 (25) |
  | fish247 | -0.32 ± 0.65 | 50 (41) |

  - The arms part in 281 of the 63,000 hands (0.45%), 243 of them with a non-zero replayed
    difference; the SE rests on those hands. Raw +0.04 ± 0.64, luck-adjusted +0.15 ± 0.59.
  - 171,383 decisions of the base, none unreplayable, no illegal action by either arm. Flags of
    play: "all in 100bb deep preflop" 428 times, "folded AA before the flop" once, "folded the
    best possible hand" once.
  - 41.8 core-hours, peak 1.93 GB a shard; 02:49 to 15:27 UTC. The container restarted three
    times (at 03:36, between 06:41 and 07:07, and between 07:09 and 07:44 UTC), each time
    apparently because the session had no tracked task running; a tracked wait kept it up after
    that. Each time the runner was restarted with the same command: shards with a done record
    kept, killed ones played again from their first hand on their own seed (the same hands),
    their partial files replaced, never joined. No seed outside the block was used.
  - **Reading**: at lab scale, a group's table solved at its median stack-to-pot member and read
    at every member costs nothing this match can see against the training tables' bots. The
    representative's error in the tables is small beside their own 20,000-deal noise (mean 0.007
    against 0.051 pot shares at the turn, 0.014 against 0.21 at the flop), and the arms part
    only in hands whose search reaches a shared group. Caveats t1 and t5: one lab blueprint, k10,
    64M iterations. What follows (the representative as it is, a finer rule, or every member) is
    Kevin's.

## S1b design B, part 10b: the storage rule's checks (15 Dec 2026)

The part 10b worker session (INTERFACES.md section 3, part 10b; ROADMAP 13, item 3, the
storage rule). Design B stores every postflop decision point by storage group (part 2's rule
`spr13`), a change to how a strategy is stored, so it passes strategy equivalence, checkpoint
recovery, BR6 and LBR6-wide-T, the ordinary matches and a test at representative scale. $0 in
the part's container (4 cores, 15.7 GB); nothing is promoted, tuned or certified.
Pre-registration (committed before any check ran), scripts and results:
`runs/s1b/blueprint2/p10b/` (PREREG.md, run.sh, summarize.py).

- **C1, equivalence (exact)**: the contract tests of parts 0, 3, 4, 5, 6, 7 and 9 (permuted
  identity number for number, coarse groups against the index), the goldens, and the parts'
  tests on built k10 tables.
- **C2, checkpoint recovery (exact)**: part 3's tests, and a one-thread lab run of the shared
  spec to 4M stopped twice (at 1,000,003, then by SIGTERM after 120 s) against one session:
  checkpoints and groups byte for byte, the strategy files' probabilities byte for byte.
- **C3 and C4**: three trainings of S1b's lab configuration (`p_lab/spec.json`, six-lean, k10,
  64M, 4 threads, dense, no pruning): exact X1 and X2, shared S. BR6 (256M iterations, 1M hands)
  passes when S minus the higher exact run is at most 2.5 SE of the two valuations;
  LBR6-wide-T (6,000 deals, paired by deal, all-in equity) fails when S minus the exact run it
  wins more against is at least 2.5 paired SE.
- **C5**: the ordinary matches are L1's (part 10c, #258), cited.
- **C6, representative scale**: design B's groups (part 2's pins, `BP2_FULL_B=1`), its dense
  layout at k10 (738.1M slots, 9.25 GB of arrays, 16.5M groups; the count's own peak 6.64 GB),
  memory measured before training, then 1M iterations on 4 threads (fewer, or 4 KiB pages under
  a guard, if the projection does not fit), memory and speed reported; blocked, with the figures
  for the project owner, if it does not fit.
- Seeds `s1b-bp2-p10b`, 1,308,031 to 1,308,045.
- **Result: 10b's checks pass** (`runs/s1b/blueprint2/p10b/RESULT.md`; every reading read once at
  its pre-registered size, no flag, nothing missing). C1: 14 of 14 test files pass, the three
  on built tables included. C2: the stopped-and-resumed run equals one session byte for byte
  (checkpoint 798 MB, groups, strategy probabilities; headers differ only in train_seconds).
  C3, BR6: X1 +5.54 ± 1.18, X2 +4.31 ± 1.19, S +5.37 ± 1.25 bb/100 (exact responder); S minus
  X1 -0.17 against the bar +4.30, passes; the exact pair within their bar. C4, LBR6-wide-T
  (all-in equity, 6,000 deals): X1 +349.8, X2 +325.3, S +342.0; S minus X1 -7.75 ± 9.11
  (z -0.85), passes (the first 3,000 deals: z -0.03); the two exact runs differ by z +2.66, as
  the full-average control's two index runs did (training noise the paired SE does not count),
  and S lies between them. C6 completes: design B opened at 7.18 GB (tree 5.14 GB), projected
  at 17.2 to 17.9 GB with every array page resident, so it ran on 4 KiB pages under the guard:
  1M iterations on 4 threads in 78 s (14,108 a second), checkpoint 8.86 GB in 7.5 s, streamed
  export 1.48 GB in 5.3 s, a full load, peak 10.74 GB. 1M iterations visit 8.5% of the
  information sets; a long run at this scale would need about 16 GB, more than the container.
  The arms took 2,530, 2,608 and 2,600 s (S at about half the exact runs' memory, 41% of their
  information sets). C5 is L1's, open when these checks ended; the storage rule's whole verdict
  for design B is this and L1's together. $0.

## S1b blueprint 2: the crossover ladder, pre-registered (10 Dec 2026)

For Manager Fred, under the plan for a richer six-max base blueprint
(`runs/s1b/blueprint2/`). The question: richer games lose to `six-lean` at matched lab
training (Q_re against R -3.7 ± 0.8 at 256M, one training an arm); do they overtake it with more
training, and where? Pre-registered in `runs/s1b/blueprint2/crossover/PREREG.md` before any
reading; $0, a measurement for the plan, not a gate.

- **Arms**, at S1b's lab spec (k10, 100bb, dense with the full average, no pruning, 4 threads):
  the control C (`six-lean`), Vre (`six-lean-reraises`: the re-raise sizes behind LBR6-wide-T's
  preflop edge and the maniacs' loss) and Vlm (`six-lean` with `limp: merged`: the limped hands
  behind about 57% of R0-P's table loss). Three trainings each on fresh seeds
  (`s1b-blueprint2-crossover`, 1,302,881 to 1,302,900; narrowed from 1,302,920 on 15 Dec,
  PREREG.md), so the SEs include training noise (`EVALUATION.md`, case B).
- **Readings** at 64M, 256M, 512M and 1,024M (2,048M as an extension the manager decides by time
  before any 1,024M reading): the seven training tables, 60,000 hands each against one reference
  R (the control trained on one thread to 64M, deterministic, so each container trains its own
  and checks its checkpoint sha256), and LBR6-wide-T at 6,000 deals. Held-out tables in no
  reading.
- **Statistics, fixed**: the gap per rung by the pooled two-sample t on run scores (4 degrees
  of freedom, Welch beside if the variant's spread is over 1.5 times the control's), the change
  from 256M to the top and each run's slope a doubling read the same way, then one of five
  crossover verdicts per variant (crosses, level, behind and closing with a projected N*,
  behind and not closing, can't tell). LBR6's gap flagged at the margin of 20. Equal-seconds
  and the control's own curve beside. `analyze.py` reads it all.
- **Power**: at E1b's training noise (σ_T about 1 at the tables) a gap of about 4 bb/100 is seen
  with 80% power; if σ_T at these trees is 2 or more, the reading says so.
- **Cost**: about 185 container-hours to 1,024M (24 hours on nine containers, about 8 days on
  one); the extension about 145 more.

**The top reading (1,024M, read 12 Dec 2026)**, by `analyze.py` once all nine parts had it.
Results in `runs/s1b/blueprint2/crossover/README.md`. Figures are bb/100 against R, variant
minus control at matched iterations, SEs with training noise:

- **Vre: behind and closing.**
  - Gap by rung, 64M / 256M / 512M / 1,024M: -7.53 ± 0.28 / -3.87 ± 0.73 / -2.17 ± 0.43 /
    **-1.31 ± 0.40** (95% -2.43 to -0.20).
  - Change from 256M to the top: +2.56 ± 0.62, closing.
  - Slope: +1.28 ± 0.31 a doubling.
  - Projected crossing (an extrapolation): **2,088M lab** (1,817M to 2,620M), about 38 billion
    full-scale iterations on PREREG's 18.4 mapping. That is above Route 1's 32,768M at most.
  - Beside, not pre-registered:
    - The last one-rung step (0.85) is half the one before (1.71), like the control's own gain.
    - Nits, tags and lags stopped closing at about -2.4 from 256M.
    - So the linear projection is likely optimistic. If the closing keeps halving, the gap
      levels near -0.5 to -0.8.
    - 2,048M discriminates: near 0.0 if linear, about -0.9 if halving.
  - At equal seconds (ρ 1.58): -1.73 at 1,024M.
- **Vlm: crosses within the ladder.**
  - Gap by rung: +0.28 ± 0.63 / +2.08 ± 0.36 / +2.29 ± 0.48 / **+2.76 ± 0.46** (95% +1.49 to
    +4.03).
  - Ahead from 256M (about 4.7 billion full-scale), and no table behind at 1,024M.
  - At equal seconds (ρ 1.77): +2.24.
- **LBR6-wide-T**:
  - Vre is less exploitable than C by about 83 at every rung.
  - Vlm is less exploitable by 26, 22, 16, then 13 ± 5 (95% -30.8 to +4.9).
  - Every arm's figure rises with training: C from 307 to 333.
- **The control's own curve against R**:
  - Score by rung: +0.83 / +6.37 / +7.72 / +8.35.
  - Gain a doubling: 2.77 ± 0.06, then 1.35 ± 0.12, then 0.63 ± 0.15.
  - Ratios 0.49 ± 0.05 and 0.47, against the plan's 0.53.
- **Cost**:
  - Lab: C 25,681 iterations a second at 3.53 GB; Vre 16,256 at 10.91 GB; Vlm 14,521 at
    9.81 GB.
  - At k200: 1.38, 4.37 and 3.33 billion information sets, with dense arrays of 35.5, 113.2
    and 88.4 GB.
- **Failures**: container restarts (six in C_a's, one each in Vlm_c's and Vlm_a's) were
  resumed from checkpoints. There was no STOP and no illegal LBR6 action.

**The 2,048M extension (read 14 Dec 2026)**, by `analyze.py --top 1024000000 2048000000` once
all nine parts had it (`results/reading-2048.txt`; the 1,024M reading stands as written). C_b
and Vlm_c, stopped at 1,024M, were relaunched in their own containers on 13 Dec and trained on
from their own checkpoints without a restart. Same figures as above:

- **Vre: can't tell.**
  - Gap at 2,048M **-1.01 ± 0.50** (95% -2.39 to +0.36): no clear difference, and not within 2.
  - Change from 256M to 2,048M: +2.86 ± 0.42, closing. Slope: +0.94 ± 0.15 a doubling.
  - One-rung steps a doubling: +1.83, +1.71, +0.85, then +0.30 ± 0.30.
  - The rule's projection, reported beside under "can't tell": 4,318M lab (3,895M to 4,979M),
    about 79 billion full-scale.
  - Beside, not pre-registered: the measured -1.01 is 0.2 SE from the halving figure stated
    beforehand (-0.9) and 2.0 SE from the linear one (0.0). If the closing keeps halving, the
    gap levels near -0.7 and Vre does not cross at matched iterations.
  - At equal seconds (ρ 1.62): -1.26.
- **Vlm: crosses within the ladder.**
  - Gap at 2,048M **+3.48 ± 0.74** (95% +1.22 to +5.75); step from 1,024M +0.72 ± 0.53.
  - Ahead on six of seven tables by point estimate (maniacs -0.9 ± 1.3).
  - At equal seconds (ρ 1.70): +3.21.
- **LBR6-wide-T**: no flag. Vre less exploitable than C by 73.9 ± 4.5; Vlm by 8.2 ± 3.6 (95%
  -18.2 to +1.9). C 335, Vre 261, Vlm 327.
- **The control**: +8.71 against R; gain 1,024M to 2,048M 0.35 ± 0.22 a doubling (runs 0.78,
  0.26, 0.02), ratio 0.56 of means.
- **Cost**: C 24,825 iterations a second at 3.53 GB; Vre 15,367 at 10.97 GB; Vlm 14,621 at
  9.86 GB. Training 1,024M to 2,048M took 11 to 12.5 hours for C, 17 to 21 for Vre and 19 to
  20 for Vlm.
- **Failures**: one more restart of C_a's container (13 Dec, with only the keepalive running).

## L3: the free check's pilot and development round; stopped, X almost never restricts in a 300-hand stream (15 Dec 2026)

The L3 worker session, `runs/l3/PREREG_FC.md` at $0 in the worker's container (4 cores, 15 GB),
on main at `3f1da828`. Write-up: `runs/l3/RESULTS_FC.md`; scripts `runs/l3/fc/`; results
`runs/l3/fc/results/`. Nothing promoted, tuned or certified; no condition ran.

- **Pilot** (05:25 to 06:25 UTC): passed. S_pf's old rows (`es-000.csv`, `a-00.rows`) played
  again equal the archive byte for byte; X frozen and empty equals S on lab_n (LBR6-wide-T, the
  arena, the latency set); every host ran end to end. Projected 141 CPU-hours at the registered
  sizes (estimate 365 to 445): sizes kept.
- **Development round, first round** (07:17 to 10:40): X against S, two sessions of 300 decks at
  stations, nits and maniacs, provisional `l3.json`. X - S 0.0 at every table, X's play equal to
  S's in all 10,800 hands; the book restricted 2 of X's 2,201 commits (both at stations, λ 1);
  no budget fell (gifts +52 to +365 bb summed a table). Rule 1 fires (0.5% of the stations
  second halves mixed): eps0_bb 0.05 to 0.10, not applied.
- **The finding**: materiality's n_eff is the deepest dense class's own count of an opponent's
  decisions (DESIGN 5.3 as built), and in 300 hands X's postflop classes stay under 10. A book
  of stations restricts 0 of 12 of X's commits at 300 watched hands, 5 at 500, 7 at 700 to 3,000;
  with `n_eff_min` 5 or 3, 5 or 7 at 300 (diagnostics on seeds 7 and 8, not recorded runs). Nits:
  0 at 1,000 hands (their deviations are preflop, S's in version 1). The model itself learns
  (M1-6 13 to 44% better than σ* at stations and nits). Every condition's stream is 300 hands or
  shorter, so the check stopped before `l3.json` was frozen: the remedy is Kevin's (n_eff through
  the hierarchy, recommended; a lower `n_eff_min`; or longer streams).
- **Also found**: compare.py sessions hold two searchers whose multiway caches (1,024 rounds,
  about 7 MB each) pass the container's memory at stations; the sessions now run with
  `mcache=128` (the same play bit for bit, checked on lab_n). Even so a stations session peaks
  near 6 GB.
- **Dependency for L3's next version**: blueprint 2's Route L (merged limps, a graph tree) needs
  X's range replay and restricted solves tested on that tree (`RESULTS_FC.md`).

## S1b: the second blueprint's game, designed at $0 (10 Dec 2026)

A worker for Manager Fred: what a richer six-max base blueprint should be, for `PLAN.md`'s routes.
`runs/s1b/blueprint2/DESIGN.md`. $0: tree counts only, nothing trained, launched or promoted.
- **Research**: Pluribus's shape (fine preflop, at most three sizes on the turn and river, 200
  buckets, search after the flop; about 130B slots in our terms, 12,400 core-hours) is S_pf's;
  six-lean's preflop is the part far coarser. Heads-up agents gained more from search than from
  finer blueprints; card abstraction matters for exploitability.
- **The structural finding**: each preflop line owns its postflop tree, so preflop sizes multiply
  the game. Every preflop size LBR6-wide-T profits from (opens 2x, 5x; 3-bets of the min, 1.1
  and 2 pots; 4-bets) makes 64.1B slots at k200 (21.8 times Mark 3) and 849,168 two-player turn
  starts. Sharing postflop by players in, last raiser and stack-to-pot band (13 bands) counts
  6.8B slots and 19,694 turn starts (six-lean itself: 1.05B and 6,811).
- **Three designs**: A, Q_re's 3-bets plus a multiway flop raise on today's engine (10.3B slots,
  r = 12 about $141); B, the rich preflop with postflop shared by band and flop 1,000 buckets
  (7.4B slots, leaf tables 50 GB in f32, r = 12 about $157, 1.5 to 3 weeks of $0 engine work);
  C, B with limps for everyone and the multiway raise (18.0B, about $507). B recommended,
  after a $0 lab check (L1) of what forgetting preflop sizes costs, judged by the no-worse rule.
- **Counter**: `engine/crates/abstract_game/examples/bp2_sizes.rs` (reproduces six-lean's counts
  and 45,999 turn starts); counts and the cost script in `runs/s1b/blueprint2/sizes/`.

## S1b design B, part 10c: L1, the lab check (the cost of forgetting), read once, passes (15 to 16 Dec 2026)

The part 10c worker session (INTERFACES.md sections 3 and 8). Design B shares every postflop
decision point's storage by (players in, last preflop raiser, stack-to-pot band of 13), so after
the flop the strategy forgets the preflop sizes. L1 asks at lab scale whether that costs play,
judged under Kevin's no-worse rule for a change that only saves memory. $0 in the part's
container (4 cores, 15 GB); nothing is promoted, tuned or certified. Pre-registration
(committed before any training, 4932f25; Amendment 1 before any reading, 154b040), scripts and
results: `runs/s1b/blueprint2/l1/` (PREREG.md, run.sh, summarize.py, oc.py,
results/README.md).

- **Arms**: three trainings of S1b's lab configuration (`p_lab/spec.json`: six-lean, k10,
  100bb, the 1/16 schedule, dense full average, no pruning, 4 threads): exact E1 (seed 1),
  exact E2 (1,308,001), shared S (`spr13`, 1,308,002), each read at 64M and 256M iterations.
- **Judged** (12 readings, all must pass), on main and fresh deals at both reads:
  - T, the seven tuning tables at 150,000 hands a table, "replayed 6 times", pooled: passes
    when max(x - 2.5 SE) > -2.0 over S - E1 and S - E2;
  - F, LBR6 fcpa6 at 100,000 deals, and W, LBR6-wide-T at 6,000 deals, paired by deal on
    all-in equity: each fails when LBR6 against S minus against the exact run it beats more is
    at least 2.5 paired SE.
- **Reported**:
  - BR6 (256M iterations, 1M hands), with a flag at 2.5 combined SE above the higher exact run;
  - the plan's tables rule (T-plan: S - E1 on 60,000 hands a table, which `oc.txt` shows
    falsely fails an equal S 36% of the time a reading);
  - the arena (S, and E2 as a control, at one seat among five E1);
  - off-tree shares by street, training speed and memory, and section 6's systematic signs.
- **Amendment 1**: merging main brought two allocations overlapping L1's first seeds, so L1
  moved to a new S1b part, `S1b-2` (1,308,000 to 1,308,999), seeds 1,308,001 to 1,308,030.
  The run was stopped in its first reading step, whose partial output was deleted unread. E2
  and S were trained again; E1 (seed 1) kept its training.
- **Result: L1 passes**, all 12 readings, and no BR6 flag. bb/100:

  | Read | Deals | T: S - E1, S - E2 (max x - 2.5 SE) | F: S - H (z) | W: S - H (z) |
  | --- | --- | --- | --- | --- |
  | 64M | main | -0.35 ± 0.48, +0.06 ± 0.48 (-1.14) | -0.56 ± 1.40 (-0.40) | -15.92 ± 8.89 (-1.79) |
  | 64M | fresh | -1.30 ± 0.48, -0.02 ± 0.47 (-1.20) | -1.30 ± 1.39 (-0.94) | -18.45 ± 9.27 (-1.99) |
  | 256M | main | -0.42 ± 0.41, +0.39 ± 0.42 (-0.65) | -1.35 ± 1.28 (-1.06) | -12.90 ± 8.62 (-1.50) |
  | 256M | fresh | +0.03 ± 0.41, +0.05 ± 0.42 (-1.00) | +1.62 ± 1.29 (+1.25) | -15.90 ± 8.70 (-1.83) |

- **BR6**:
  - E1, E2 and S at 64M: +3.42 ± 1.20, +3.84 ± 1.19, +5.02 ± 1.25;
  - at 256M: +0.77 ± 1.10, +4.83 ± 1.10, +5.18 ± 1.18;
  - S over the higher exact run: +1.18 ± 1.72 and +0.35 ± 1.61, against the bars 4.31 and 4.03.

  BR6 winning more against S than against both exact runs at both reads is one of the
  pre-registered systematic signs: **seen**, under the bar, and it goes to Kevin with the
  verdict. For scale, E1 and E2 differ by 4.06 ± 1.56 at 256M. Part 10b's BR6, on three other
  trainings, put S between its exact runs.

  `summarize.py` printed "none flagged" because it implements only the first of the three signs.
  That is a defect of the frozen script, and the README applies the signs by hand.
- **Other signs**:
  - 590 of 14,453,395 decisions asked at the tables couldn't be replayed (at most 50 of 428,826
    in one run, maniacs). All are the simulator's known mismatch after an all-in for less than
    a full raise, met by exact and shared files alike.
  - No illegal action anywhere.
  - No table where S loses to both exact runs below z -2.5.
- **T-plan** fails at 64M (x - 2.5 SE -2.65 main, -3.31 fresh) and passes at 256M (-1.53,
  -1.52). At 64M fresh, S trailed E1 by 1.30 ± 0.48 but not E2, and E2 trailed E1 by about the
  same.
- **Arena**: S among five E1 +1.18 ± 0.49 (64M) and +0.70 ± 0.46 (256M); E2 -0.01 and +0.26.
- **Off-tree shares** after the flop are higher for S (256M: 12.9%, 14.2% and 15.4% against
  10.7%, 11.9% and 13.6%) and equal before it.
- **Memory**: S's file is 133.1 MB against 320.8 MB, 40.7% of the information sets, and its
  trainer peaks at 1.78 GB against 3.46 GB. Iterations a second are about the same, so sharing
  saves memory, not time.
- **Cost**: about 26 hours of wall time; one container restart reran one unread table on its
  own seed. $0.
- With 10b's checks, L1 completes the storage rule's checks for design B (10b's C5 is L1's).

## N0: arm (a) on Kuhn and Leduc, pre-registered (16 Dec 2026)

The N0 worker session, $0 in its container (4 cores). Pre-registration: `runs/n0/PREREG.md`,
committed before any N0 training and before the 3-player Leduc reference was measured. Seeds:
`gate-n0` (the old `roadmap-n0` span), `n0-tabular-reference`, `n0-screen`, `n0-development`
in `seeds.json`.

- **Gate** (5.1, proposed values as written): per game, the median of 3 gate seeds'
  exploitability (NashConv / players, exact, of the network's current policy) under 0.005 (Kuhn
  2p), 0.01 (Kuhn 3p), 0.10 (Leduc 2p) and 5 times tabular ES-MCCFR at 10^7 iterations (Leduc
  3p, measured first), with no instability flag (5.0's divergence, collapse and cycling rules).
- **Arm (a)**: self-play PPO and MMD (PPO's objective with a reverse KL to the previous policy),
  one shared network pair for every seat. A screen of 12 configurations a game (6 PPO, 6 MMD;
  entropy constant or annealed, Sokota et al.'s schedule, two learning rates), 2 seeds each at a
  quarter of the planned length, picks the gate configuration; the gate runs it on 3 fresh seeds.
- **Lengths and caps**: planned 2^24 decisions (Kuhn), 2^26 (Leduc 2p), 2^27 (Leduc 3p); caps
  4, 40 and 100 core-hours a run (5.1); 2.8's doubling extension while undertrained and within
  the cap.
- **This session**: the reference, the harness, Kuhn 2p and 3p, then Leduc 2p as time allows.
  Leduc 3p, arms (b) and (c) and the league are not in this session.
- **The 3-player Leduc reference** (PREREG section 3, Addendum 1; measured before any training):
  plain ES-MCCFR, seeds 1,304,101 to 1,304,103, 10^7 iterations: 1.511e-2, 1.262e-2 and
  1.377e-2 (median 1.377e-2; 10^6: 5.06e-2). **Target 0.0688.** The uniform policy: 4.2037.
  About 70 s a seed on one thread; `runs/n0/reference/`.
- **Development runs** (after the pre-registration, before the harness's tests; seeds from
  `n0-development`, run folders in the session's scratch space, not results): 2-player Kuhn,
  network 2x256, 1024 episodes an update. M3, seed 1,304,901, 2^20 decisions: 0.191 (51 s on
  one core, so about 20,000 decisions a second). At 2^21: P1 (seed 1,304,902) collapsed to a
  pure policy (entropy 0.001 nats, exploitability 0.333), M1 (1,304,903, constant KL 0.05)
  stayed between 0.30 and 0.33, M2 (1,304,904, Sokota et al.'s schedule) reached 0.019 to 0.029
  from 1.5M decisions on. They checked that the harness runs and measured its speed; the grid
  stays as registered (PREREG section 4: revised only if every configuration diverges).
- **2-player Kuhn** (`runs/n0/RESULTS.md`; screen in PREREG Addendum 2). Screen, 12
  configurations x 2 seeds (1,304,201 to 1,304,224) at 2^22 decisions, 0.054 to 0.062
  core-hours a run: every configuration flagged; all but M2 collapsed toward pure policies (P1
  0.153 and 0.144, M5 0.185 and 0.174, the rest 0.17 to 0.66); M2 0.0465 and 0.0353, first. Gate,
  M2 on seeds 1,304,001 to 1,304,003: at L = 2^24, 0.0064, 0.0108, 0.0126 (median 0.0108),
  divergence in 2 of 3, 2 of 3 undertrained, so extended (2.8); at 2L, 0.0192, 0.0253, 0.0253,
  **median 0.0253 against 0.005, divergence and cycling: fail**. 0.22 then 0.45 core-hours a
  seed (cap 4). Recorded as (a), implementation failure.
- **3-player Kuhn** (Addendum 3). Screen, seeds 1,304,251 to 1,304,274, 0.051 to 0.058
  core-hours a run: every configuration flagged, all but M2 collapsed (0.21 to 1.45); M2 0.0239
  and 0.0160, first. Gate, M2 on seeds 1,304,011 to 1,304,013: at L, 0.0209, 0.0152, 0.0128
  (median 0.0152), divergence in all 3, 2 of 3 undertrained, extended; at 2L, 0.0119, 0.0242,
  0.0207, **median 0.0207 against 0.01, divergence and cycling: fail**. Recorded as (a).
- **Diagnosis of both** (2.8): not capacity (single checkpoints reach 0.0038 and 0.0064, under
  the targets), not compute (doubling made both medians worse, at about 12% of the caps); the
  last iterate wanders around the equilibrium at about 0.01 to 0.03, changing by up to 9 times
  between neighbouring checkpoints while the entropy moves little, which fits noise from the
  sampled updates.
  Without a strong proximal term (every PPO configuration, and MMD with a constant KL of 0.05)
  the self-play iterate collapses toward pure policies.
- **Resume** (5.0): the first screen run and the first gate run of each game were stopped by
  SIGTERM once and resumed; the first screen run, rerun uninterrupted, matches the resumed run
  at every checkpoint exactly (Kuhn 2p, Kuhn 3p, Leduc 2p).
- **2-player Leduc** (Addendum 4). Screen, seeds 1,304,301 to 1,304,324, 0.21 to 0.26
  core-hours a run: M2 0.238 and 0.411 (first, geometric mean 0.313), then P6 0.90, P1 0.94, P2
  1.03, M4 1.73 unflagged by the ranking rule; the other seven ranked last. Gate, M2 on seeds
  1,304,021 to 1,304,023 at L = 2^26 (0.88 to 1.00 core-hours a seed, cap 40): 0.354, 0.326,
  0.199, **median 0.326 against 0.10, divergence and cycling: fail**; 1 of 3 undertrained, so
  no extension. Checkpoints from L/8 on stayed between 0.16 and 0.46 (best 0.164), changing by
  up to 2.4 times between neighbours. Recorded as (a); capacity not ruled out, since no
  checkpoint reached the target.
- **Status after this session**: arm (a) as registered fails Kuhn 2p, Kuhn 3p and Leduc 2p.
  Leduc 3p is not run (a later session; harness, seeds and target ready). About 14.2 core-hours
  of training in all, $0. `runs/n0/RESULTS.md`.

## S1b Route L: the $0 prep before launch, the dry runs (15 Dec 2026)

A worker for the manager, at $0 (PLAN.md section 11; branch `claude/s1b-route-l-prep`, PR #261):
nothing launched, rented or paid. Route L is approved (Kevin, 15 Dec: `six-lean` with merged
limps at k200, cap $180; A0 on his Mac). See `runs/s1b/blueprint2/route_l/` (`LAUNCH.md`,
`dry_run/README.md`, `free_check/README.md`).

- **The job and the frozen reader** (`tools/s1b_bp2/job.py`, `read.py`, sha256 `f84b88be...`;
  `41387150...` after the review below and Kevin's x4 > 0):
  section 7's stages, rules and calibration stop, A0's reading, BR6; 62 tests. Five launch
  configs from `make_config` (`a0.json`, `route-l.json` and its waived and $100 variants) and
  `make_config a0-local` for A0 on a machine of Kevin's own.
- **The dry runs** (`dry_run/README.md`), on a six-test stand-in at k10: A0 and Route L under
  the real tools/cloud supervisor (three Route L machines, SIGTERM to the whole machine in
  training and in a reading, the second machine without the engine source, every stage read
  through the last and BR6, a calibration stop), and A0 run directly as on the Mac (stopped,
  restarted, nothing played twice, its rows read by Route L's reader from the bucket). Every
  check passed.
- **Found and fixed**: a machine without the engine source would have failed at the first
  preemption; the leaf walk found merged-limp starts once per line, so the leaf build refused a
  merged graph (item 3; `search/tests/merged_graph.rs`); the bindings would not have linked on
  macOS without maturin (`engine/crates/py/build.rs`); the launch line's wording; a race in one
  job test.
- **The free check** (section 8): Vlm and C training at the time of writing. Its readings,
  items (i) to (vi), are pre-registered in `free_check/plan.json` (commands, sizes, seeds, the
  binaries', tables' and tools' sha256s, every stop rule as a number) and run by
  `free_check/readings.sh`, read once by `summarize.py`; they get their own entry. Item (v)
  uses a build of this branch with the leaf walk's fix (`search` `fe820e25...`). For item (v),
  `compare.py --save` now keeps the Rust strategies' counts by name (`agent_by_name`), so a
  decision of the searcher's the engine could not replay is told apart from the base's (test in
  `app/tests/test_agent_seat.py`).
- **The readings' dry run** (`DRY=1`, results outside the repository, nothing judged): every
  step on stand-ins (Vlm's 16M and 32M stages, six-test files of 2M iterations for BR6) at
  small sizes, twice, the second time with the final scripts: 41 steps, each exit 0,
  `summarize.py` read them all. The leaf build on the merged 32M stage (200 deals) wrote
  120,922 nodes' tables; the searcher at one seat among five (4 deals) searched 10 of its 39
  decisions, 7 solves, no fallback, unsolved or `unmet`; the stop rules fired as written on the
  small sample (De's bound at 8 deals). Found and fixed on the way: the arena's figure is in its
  printed line, not its `--out` report; the coverage rows pair by position (12 of the 606
  preflop spot-lines share a hand and decision with another); the dry run's big files now go
  to its own folder; the step memory is the process group's proportional set size.
- **CI**: `tools/s1b_bp2/tests` (62 tests, about a minute) was not in `pytest.ini`'s
  `testpaths`, so CI had not run them; added.
- **The configs rewritten** (`make_config.py`, nothing edited by hand): the counts above changed
  `tools/compare.py` and `tools/simulate.py`, and main's #264 the engine folder, so the five
  configs (`a0.json`, the four Route L ones) pinned stale sources and `LAUNCH.md` step 1 would
  have stopped. Rewritten at 3c57276; only `build`, the engine digest and those two files'
  sha256s changed. #264 touches the search crate only, which neither job runs, and the Python
  change only adds counts, so the dry runs above stand.
- **A0 on a cloud machine** (the launch brief): on 15 Dec Kevin's Mac had about 1 GB of free disk
  and only Mark 3's 1,024M file, and A0 there needs about 16 GB (the 2,048M and 4,096M files, 5.9
  GB each, verified in the bucket that day, plus about 3 GB of builds). `route_l/LAUNCH.md` now
  runs A0 as decision 3's default (c4a-highcpu-64, about 1.5 hours, about $2.3, cap $4.80, a
  small run), steps 2 to 6, the path the cloud dry run covered; the Mac path is its appendix
  (steps M2 to M6). Route L's steps are unchanged. Mark 3's 4,096M checkpoint (the plan's
  fallback A1 only) is not verified yet.
- **Not verified**: the listing of Mark 3's run folder on Kevin's Mac (the Mac is offline; the
  brief's step 2 takes it); macOS itself (the container is Linux).
- **The free check's training on cloud machines** (Kevin's decision, 15 Dec, about 05:25 UTC: his
  waiver of safeguard 2's "$0" for this check's training only; `free_check/LAUNCH_CLOUD.md`,
  `plan.json` amendment 1, made before any reading). Two c4a-highcpu-32 Spot machines at once,
  one per arm, the blueprint crate's cloud trainer built on the machine (Mark 3's pipeline) on
  the pinned specs with the machine's tables path, 32 threads (`--threads`) instead of 4 on both
  arms. Estimate: Vlm about 2.8 hours and $2.2, C about 1.8 hours and $1.4 (about $4.7 together
  if 30% slower); proposed caps $4.80 and $3.20 ($8.00). The stage files come back through
  `cloud/relay.py` (xz, encrypted for this container's key; a temporary branch) and
  `cloud/accept.py` (header and record checks). Not launched: it waits for Kevin's caps.
  $0 dry runs, all passed (`cloud/dry_run/`): tools/cloud's dress rehearsal and a run to the end
  with `DELETE_WHEN_FINISHED` (every stage file in the bucket before the self-delete); both
  launchers' dry runs ($0.7904 an hour; $4.80 buys 6.1 hours, $3.20 4.0); this branch's trainer
  against the pinned training build on one thread (the same checkpoint byte for byte); a real
  933 MB stage file through the relay (48.4 MB encrypted, sha256 identical) and the k10 tables
  through GitHub and back. Found and fixed on the way: a receive in the checkout that sent found
  the commit but not its parts (the send now deletes every object it wrote); the README's turn
  table sha256 was misquoted (`...74e333`). The container restarted at about 05:55 UTC; Vlm
  resumed from its 05:52 checkpoint (256M stage).
- **The cloud training's paths by quota** (the manager, 15 Dec: 72 vCPUs in all regions, a
  request for 136 being filed; `plan.json` amendment 2, before any reading): S, the default, one
  c4a-highcpu-64 at a time, Vlm then C (about 2.7 hours and $4.1; $5.0 if 30% slower); P, both
  at once on two of them if the quota is 136 (about 1.6 hours, the same cost); P32, amendment 1's
  two c4a-highcpu-32, which fit 72 too (about 2.8 hours, $3.6). Threads the machine's vCPUs, the
  same on both arms (`accept.py` refuses a mix; three tests). The caps don't change ($4.80 and
  $3.20). Launch dry runs of the 64-vCPU settings: $1.5133 an hour, $4.80 buys 3.2 hours and
  $3.20 2.1, each more than twice the estimate. `LAUNCH_CLOUD.md` step 0 reads the quota in one
  line and names the path.
- **The readings on two containers** (the manager, 15 Dec 19:12 UTC: cut the 10 to 12 hours;
  `plan.json` amendment 3, made 19:25 UTC before any reading): every step already keeps the
  container's 4 cores busy, so only a second $0 container helps. `readings.sh` gains `ONLY`, the
  items a run does (unset, all six as pre-registered); item (v), about half the time and needing
  only Vlm's file and the reading build, goes to the second container (`ONLY=v`), the rest stays
  here, and the results are put together before `summarize.py` reads them once. Same commands,
  sizes, seeds, builds and threads; files go container to container through `relay.py`,
  encrypted to the second container's own key. Estimated about 4 hours instead of about 7 (at the
  lab runs' rates; the README's 10 to 12 kept a margin). Tests: each split checks only the
  files and builds its items use, the default still checks them all, and every inline Python
  program in the script compiles (12 tests, `tools/s1b_bp2/tests/test_fc_readings.py`). The
  split's first dry run caught a bug of the change itself: indenting item (ii) under its guard
  indented the inline Python of LBR6's illegal-action check, which then failed and read as that
  check's stop; fixed, and the compile test fails on the broken version. The dry run of the
  final script (stand-ins and sizes as the 15 Dec dry run's, both halves at once here, then put
  together by `LAUNCH_CLOUD.md`'s commands): 32 steps and 9, every exit 0; the last pass with
  all six played nothing; `summarize.py` read the 41 steps. Against the one-container dry run,
  every result is the same (T, S, the arena, LBR6, the leaf summary, coverage) but BR6's values
  and the leaf file's bytes, both built on 4 threads, which depends on timing (so the leaf build
  and S stay together on one container); the stop rules fire as they did on the small sample.
- **The free check's training on cloud machines** (paid, Kevin's $8.00: $4.80 Vlm, $3.20 C;
  `free_check/LAUNCH_CLOUD.md`, `plan.json` amendments 1 and 2): path P32, two c4a-highcpu-32
  Spot machines at once in us-central1, launched about 08:10 UTC on 15 Dec from checkout 0738e9a
  on Kevin's Mac (quota line 72, 0 used). Vlm: 1,024M iterations at 220,188 a second on 32
  threads, done 15:51 UTC, exit 0, no crash or restart, peak 9.7 GB, about $1.06. C: 1,024M at
  328,375 a second, done 15:25 UTC, exit 0, no crash or restart, peak 3.6 GB, about $0.72. About
  $1.78 of $8.00 in all (the manager's figures; plus reading the files out of the bucket). The
  service account has no delete role, so the machines powered off at the end and the manager
  removed them (step 9: no machine left). The 16M and 1,024M files came back encrypted through
  `relay.py` (checked against the bucket by size and md5) and were accepted here at 00:03 UTC on
  16 Dec by `accept.py` (32 threads on both arms): Vlm `bf905587...cb2d3` and `25b5c4dd...9a26`,
  C `ac78e072...8591` and `44833aa6...7e02` (`free_check/results/cloud/`). The readings started
  at 00:03 UTC; they get their own entry.
- **The free check's readings: stopped at item (v)** (16 Dec, $0, two containers per amendment 3;
  `free_check/readings.sh` at cb578435 from a worktree at 60fd112). Here, items (i), (ii), (iii),
  (iv) and (vi): done 02:06 UTC, every step exit 0 (a container restart at 01:04 UTC cut BR6-Vlm
  off 15 minutes in; `readings.sh` was run again at 01:05, kept the finished steps and played
  BR6-Vlm from its start with the same seed; `steps.jsonl` shows both starts). On the second
  container, item (v): the leaf tables done 01:25 UTC (exit 0, 1,388 s), S at the mixed table
  done 02:06 (exit 0, 2,443 s, peak 13.7 GB), **S at the stations table failed at 02:17 after
  662 s, exit 1**: `compare.py`'s `BrokenProcessPool`, a worker killed by a signal with nothing on
  stderr, at a peak of 13.8 GB on a 15.7 GB container with 4 workers. That is the pre-registered
  stop "a step fails (build, crash)" (`plan.json`, item (v)): `summarize.py` has not run and no
  result has been read; the five S tables left and S's counts were not played. The dry runs used
  small stand-in files, so S's memory on Vlm's 1,024M file was never measured before (a gap in
  the dry run). **The cause, measured at $0** here (a seed outside the plan's, 7; a stand-in leaf
  file built with the plan's sizes on another seed; `compare.py`'s output thrown away unread):
  S at the stations table on 4 workers died the same way at about 430 s, the kernel's log
  showing two cgroup out-of-memory kills (workers at 3.9 and 3.6 GB), memory rising steadily
  (7.9 GB at 27 s, 13.0 at 418 s). It is the searcher's multiway cache (1,024 rounds of about
  7 MB at k10; the search crate's README, "To do"), which S1b's launch bounds with `mcache=32`
  (the same play bit for bit, `tests/six_multi.rs`) and the free check's search options, taken
  from the lab's S arm, leave at its default. With `mcache=32` the same command played all
  3,000 hands in 2,915 s, exit 0, peak 11.61 GB, level at 11.4 to 11.6 GB from about 1,500 s.
  **Decided: amendment 4** (the manager, about 04:30 UTC; `plan.json`, 79134ff, before any
  reading): the searcher's name gains `mcache=32`; S at mixed, saved without it, is played again
  so the seven tables carry one searcher name (its first result kept beside it, unread); the
  second container, its files intact, reruns item (v) to `claude/s1b-route-l-prep-readings-v2`.
  The results so far are kept on `claude/s1b-route-l-prep-readings-here` and, for the stopped
  run, `claude/s1b-route-l-prep-readings-v`.
- **The free check, read once: it stops on item (v), 17 `unmet` decisions in the searcher's
  counts** (16 Dec, $0). Item (v) under amendment 4 on the second container, 04:38 to 10:49 UTC,
  every step exit 0 (S at the seven tables 1,168 to 4,160 s each, peaks 10.2 to 12.6 GB; S's
  counts 2,844 s, 4.2 GB), its results on `claude/s1b-route-l-prep-readings-v2` (6c5d5a8,
  archive sha256 b8acdea8); every S table carries the amended searcher name, the first S at
  mixed is kept beside them unread. Put together here as `LAUNCH_CLOUD.md` writes it; the last
  all-six `readings.sh` played nothing (19 s, exit 0); `summarize.py` read all six items once at
  11:31 UTC: `passes` false, `stop` ["(v) the searcher's counts: unmet 17"], no problem (sizes
  and seeds as `plan.json`'s). Results: `free_check/results/readings/` (`summary.json`).
  - (i) Vlm minus C at the seven tables, 420,000 hands (70,000 decks): **+3.40 ± 0.63 bb/100,
    z +5.36**; mixed +3.36 ± 1.67, stations +6.88 ± 2.64, nits +3.76 ± 0.69, tags +3.82 ± 0.94,
    lags +3.79 ± 1.42, maniacs -1.15 ± 2.20 (z -0.52), fish247 +3.31 ± 1.32. Off the tree,
    Vlm's share is below C's on every street: preflop 0.038% against 0.057%, flop 0.71% against
    1.48%, turn 0.58% against 1.33%, river 0.68% against 1.38% (z of Vlm above C -4.3, -14.9,
    -13.6, -10.3). No stop.
  - (ii) LBR6-fcpa6, 20,000 deals: De **+1.20 ± 2.97** (upper 95% +7.02, the bar 10); LBR6 wins
    38.4 ± 2.8 against Vlm and 37.2 ± 2.7 against C (all-in equity). No illegal action. No stop.
  - (iii) The arena, Vlm at one seat among five C, 3,000,000 deals (18M hands for Vlm): +0.73 ±
    0.17 bb/100 all-in equity (actual +0.70 ± 0.18, AIVAT +0.65 ± 0.12). No illegal action.
  - (iv) BR6 (256M iterations), the mean of the six seats, each in its file's own abstract game
    (reported only): Vlm -1.19 ± 0.43, C -0.08 ± 0.43 bb/100.
  - (v) The leaf tables: 120,922 nodes, 20,000 deals, 16 lanes, 1,370 s, 775 MB (sha256
    69e3b085). **S minus Vlm at the seven tables, 21,000 hands: +13.68 ± 4.45, z +3.07**;
    mixed +17.8 ± 11.3, stations +34.6 ± 23.2, nits +3.5 ± 3.0, tags +12.1 ± 4.4, lags +15.5 ±
    9.0, maniacs +8.3 ± 10.6, fish247 +4.0 ± 9.3. S's 38,254 decisions, none the engine could
    not replay. **The searcher's counts** (S at one seat among five Vlm, 1,000 deals): 9,919
    decisions, 3,590 searched, 631 multiway, 2,978 solves, `past_leaf` 25, **`unmet` 17**,
    unsolved, fallback, pruned, work-capped and clock-stopped 0; no illegal action. `plan.json`'s
    `count_zero` is unsolved and `unmet`, so **the rule fires**.
  - (vi) Coverage: no stop. Played uniformly, of the 970 spots on both trees, Vlm 10 and C 18
    (1.0% and 1.9%, z -2.0); limp lines 4 and 5 of 520; pots of four or more 0 and 0 of 174.
  - **What `unmet` is** (`search/src/six.rs`, `Unplayed::Unmet`): a decision in a multiway round
    where the round's solve has no entry for the hand at that node (its sampled iterations never
    dealt the hand there), played by the base file, here Vlm. 17 is 2.7% of the multiway
    decisions and 0.17% of all. The same searcher on R0-P had them too (`b_lab/results_n`: 25 of
    1,256 multiway decisions in the arena, 59 of 5,078 against LBR6; `results_pf` 67 of 5,402;
    the calibration 4 of 54); `b_lab/PREREG_N.md` reported none at its pilot sizes. This is
    context for the decision, not a reading: the rule stands as written.
  - **By-product, not a pre-registered figure** (safeguard 2's "anything systematic"): in the
    counting run, S among five copies of Vlm, 6,000 hands, S makes **-35.2 ± 11.8 bb/100** (all-in
    equity; actual -41.8 ± 14.4, AIVAT -36.8 ± 9.7), against +13.68 ± 4.45 at the seven tables.
    The b_lab arena, S among five R, was +0.07 ± 3.67. Not judged here; noted for the decision.
  - Stopped as the plan says: nothing run again, nothing launched.
- **Diagnostic (c) of the free check's stop** (16 Dec, $0, 11:45 to 16:35 UTC; the manager's
  request; no rule changed, nothing reinterpreted, not a reading). One container, Vlm's lab file
  at k10, the readings' read rules, 4 threads; a diagnostic patch of the reading build that logs
  every hand and searcher decision (`free_check/diag/`, its README and `results/`).
  - **The `unmet` decisions are harmless as played**: S plays exactly Vlm's probabilities at
    all 73 over four runs of 1,000 deals (17, 22, 22, 12); 71 on the flop, 65 in limped pots.
    A twin with 8 times the multiway iterations played from its own solve at 59, exactly evenly
    at 44, giving the all-in a chance at 56.
  - **S's loss among five Vlm is real and is its multiway search.** Vlm at one seat among five
    Vlm, 120,000 hands: -0.1 ± 1.96 (no harness bug); the diagnostic build reproduces the
    counting run exactly; all 39,171 S decisions at S's seat with the hand's history and board.
    Fresh seeds (1,316,011 to 3, 18,000 hands): **S -23.7 ± 6.9** (Vlm in its place on the same
    cards +1.2 ± 4.9), **S minus Vlm -24.9 ± 7.4**; the hands where S searched a pot of three or
    more (1,420) -391 ± 68 bb/100 of those hands, -30.8 over all; pots of two +5.9 over all;
    limped pots -59.2 ± 12.6, raised -8.4 ± 9.2; BB the worst position (-80.6 ± 23.5).
    **S with `multi=off`** (1,316,011): +5.6 ± 8.9 among five Vlm, -0.1 ± 9.6 against Vlm; S
    minus S_off -35.2 ± 10.0, -34.3 of it in the 176 hands where S moved all-in after the flop.
  - **Why**: the multiway solve starts at the round's start, keys the searcher's rows by its
    exact hand and averages simply, so the row S plays is reached in S's own traversals only
    when its hand is dealt and the solve's opponents take the real line. Counted at the row
    played (D6, 205 decisions): a median of **3 regret updates in 6,976 iterations** (19 average
    updates); none at 35 rows (all exactly even, all-in 0.21 against Vlm's 0.000), 1 to 9 at
    109 (all-in 0.28 to 0.36), 50 or more at 14 (all-in 0.045). S took the all-in at 25% of
    its multiway decisions. Not the cause: a rare hand in the solve's range (a median 1.43 times
    one live combo's share), a row without average weight (counted as `unmet`: +2.2 ± 1.9),
    too few iterations alone (the twin above).
  - **The options** (#261, parts 4 to 6; `plan.json` unchanged): (a) take the stop, $0; (b)
    pass the check on its other rules, then Route L as approved ($214.80 in caps, about $84
    central, 1.5 to 4 days), the multiway loss standing for S1b; fixes, each pre-registered
    before a rerun of item (v): (c1) `multi=off`, no code, about 4.7 h at $0 (`unmet` 0 by
    construction); (c3) more multiway iterations, not a fix on the evidence (the 8x twin; rows
    with 10 to 49 updates still gave the all-in 0.23), about 16 times the iterations for a
    median of 50 updates; (c4) rows keyed by bucket, 1 to 2 days of engineering plus about
    8.6 h of checks, untested (about 100 combos a bucket at k10, coarse; about 5 at k200); (c2)
    a multiway solve that trains S's actual decision, 1 to 3 days plus the same checks.
  - **Route L's training and the fix**: `plan.json`'s reading ("Any stop rule that fires: the
    free check fails (safeguard 2): report before Route L") and PLAN.md section 8 stop Route L
    as a whole; no clause lets the training launch on items (i), (ii) and (vi) alone, so that
    is option (b) and Kevin's decision. Technically the training, the final reading and the
    leaf build (two-player turn starts) run no multiway search; the searcher first matters at
    S1b's launch (PLAN.md section 5, step 6). Recommended: (c1) and a rerun of item (v), then
    Route L as approved, with (c2) built at $0 during the training and checked before any gate
    uses S with a multiway search.
- **The free check, read again under amendment 5: it passes** (16 Dec, $0; Kevin's decision
  (c1) after diagnostic (c)). `plan.json` amendment 5, committed in f80c098 at 18:25 UTC before
  anything ran: item (v)'s searcher is S_off, `iters=400/300/1000&min=32&multi=off` (the
  blueprint plays every pot of three or more players), on fresh seeds (the seven tables on
  1,316,021 + i, the counts on 1,316,028; `seeds.json`, `s1b-route-l-free-check-amendment5`).
  Every size, build and stop rule as before; item (v)'s stopped results and the first
  `summary.json` kept beside as `*.before-amendment5.*`, unread. A dry run at small sizes (5
  minutes, exit 0), then `readings.sh ONLY=v` in this container, 18:32 to 23:23 UTC, every step
  exit 0, from a clean worktree at f80c098 with the pinned `tools/s1b_bp2/read.py` (f84b88, as
  at 60fd112, like the first reading). `summarize.py` read all six items once at 23:24 UTC:
  **`passes` true, no stop, no problem.** Results: `free_check/results/readings/summary.json`.
  - **(v) S_off minus Vlm at the seven tables: +4.34 ± 2.44 bb/100, z +1.78** (21,000 hands);
    every table positive (z from +0.22 at nits to +2.43 at stations). S_off asked 36,194 times,
    none unreplayable. Its counts at one seat among five Vlm (1,000 deals): 10,038 decisions,
    2,805 searched, 2,291 solves, multiway 0, `unmet` 0, unsolved 0, fallback 0, past_leaf 0,
    pruned 4, no illegal action; S_off there +10.97 ± 8.57 (all-in equity), +2.87 ± 9.87 actual.
    The leaf tables built again from the plan's seed: 120,922 turn starts, 1,051 s.
  - Items (i) to (iv) and (vi) read exactly as in the first reading (the same results): (i) Vlm
    minus C +3.40 ± 0.63 (z +5.36), (ii) De +1.20 ± 2.97, (iii) Vlm at one seat among five C
    +0.73 ± 0.17, (iv) BR6, the mean of the six seats, Vlm -1.19 ± 0.43 and C -0.08 ± 0.43,
    (vi) no stop.
  - With `multi=off` the multiway and `unmet` counts are 0 by construction; what this reading
    adds is that S_off on the merged base doesn't lose to Vlm at the tables. S1b's searcher on
    Route L's result is measured at S1b's launch; a multiway search that trains the decision S
    plays is built separately and gets its own check before any gate uses it.
- **The independent review** (safeguard 4, a fresh session on 153863b, `route_l/REVIEW.md` on
  `claude/s1b-route-l-review`; answers in `route_l/LAUNCH.md`, "The independent review"): no
  blocking finding in the code; seven should-fix items, eleven minor. Fixed: the frozen reader
  ignored illegal actions in the exploiters' and the arena's play (S1; it now counts them and a
  count above 0 stops the reading, exit 2); A0's memory priors held it to about 45 of 64 cores
  (S4; now 0.8 and 1.0 GB, above the measured peaks); M4 pairs exploiter rows from two builds,
  so both settings pin Rust 1.97.0 and the report compares them (S5); the plan's failed-reading
  rule now says what the job does (S7); a stage record is checked against its file again (M1);
  the calibration's speed leaves out the trainer's short first session (M2); a Python trainer's
  next machine gets the engine source and Rust, so an early preemption can't strand the run (M3,
  `tools/cloud/vm/startup.sh`, a plain trainer's path unchanged); each doubling reports De
  against R+ (M6); the self-delete's permission is checked before launch (M4); MANAGER.md
  records A0's cloud machine and the bucket after Route L (M9, M11); text items (M7, M8, M10,
  S6, whose turn-start count the readings dry run confirmed with the fixed leaf walk: 120,922).
  M5 accepted and stated (the per-dollar bars at the central speed). S3 (M4's no-worse form
  continues Route L at x4 = 0) went to Kevin, who decided on 15 Dec to add x4 > 0 as M4's fourth
  condition, with A1 the alternative when it fails (PLAN.md section 7; A1 needs Mark 3's 4,096M
  checkpoint, not verified yet): `make_config`'s `X4_GAIN`, the reader and its tests (f2f6bde).
  Main's #265 merged first; the five configs written again at f2f6bde (reader sha256
  `41387150...`), and both dry runs run again at beee086 (S2): `rehearse.py` passed every step
  (1,926 s; M4 read its five conditions, x4 > 0 among them, on the real engine); `a0_local.py`
  passed on its second try, after a fix to the script (it unpacked the reader's `lbr6_rows` as
  before S1; job and reader unchanged). lbr6's private peak reads 0 there: lab shards of about
  1 s fall between the 2 s samples (0.27 GB by hand), not a gate at full scale.
  The free check's readings run from a worktree at 60fd112, whose tools are
  `plan.json`'s (the reader changed after that pin; `summarize.py` uses only its unchanged
  `PAIRED_KEYS` and `cluster`).

## N0: section 2.8's diagnosis of arm (a), pre-registered (16 Dec 2026)

A $0 worker session in its container (4 cores), after the registered runs failed (PR #272).
Pre-registration: `runs/n0/PREREG.md`, Addendum 5, committed before any diagnosis run; seeds
`n0-diagnosis` (1,304,401 to 1,304,500) in `seeds.json`. Results: `runs/n0/RESULTS.md`,
"Section 2.8's diagnosis".

- **Question**: why does M2's last iterate stay above the target (bias of its fixed point,
  noise of the sampled updates, or length)? Targets unchanged; a screen of 2 seeds never
  promotes.
- **Part A, the exact floor**: M2's expected update is stationary at the logit agent QRE at
  τ = α σ M chips. Solved exactly on the full tree (`tools/n0/aqre.py`, Newton steps along a
  homotopy in τ: a recorded deviation from the registered damped iteration, same equation and
  residual test) at 14 temperatures (Leduc 3p: 4, down to 0.2) and at each uniform-magnet
  arm's measured τ. At D0's read
  length: Kuhn 2p τ 0.0425 at L, floor 0.0058 (above the target 0.005), and τ 0.0302 at 2L,
  floor 0.0039; Kuhn 3p τ 0.0437, floor 0.0074 (target 0.01); Leduc 2p τ 0.175, floor 0.072
  (target 0.10); Leduc 3p τ 0.175, floor 0.0673 (target 0.0688). On Kuhn the
  uniform-magnet runs' exponential averages end next to the floor (Kuhn 2p
  D0 0.0064 and 0.0056 at L; Kuhn 3p D0 0.0075 and 0.0084).
- **Screen**: M2 (D0) and four changes, 2 seeds each at L, every checkpoint scoring the last
  iterate and reach-weighted uniform, linear (primary) and exponential averages: D1 learning
  rate decayed as 1/t from A / 16, D2 4,096 episodes an update, D3 a moving magnet (a copy of
  the policy at each checkpoint), D4 D1 and D3. Extended to 2L where 2.8 required it (Kuhn 2p
  D0, D1, D4; Kuhn 3p D1).
- **Kuhn 2p**: last iterates 0.0130 (D0, 2L), 0.0221 (D1, 2L), 0.0198 (D2), 0.0197 (D3),
  0.0173 (D4, 2L) geometric means; none reaches 0.005. D3's linear average 0.0011 and 0.0020
  reaches it (also D4's uniform and D1's exponential averages). **Rule 2: (a), only averages
  reach the target.**
- **Kuhn 3p**: last iterates 0.0194 (D0), 0.0110 (D1, 2L: 0.0114 and 0.0105, nearest to a
  target), 0.0173 (D2), 0.0670 (D3, unstable with three players), 0.0169 (D4). D1's linear
  average 0.0076 and 0.0073 reaches 0.01 (also D1's and D0's exponential, D4's uniform).
  **Rule 2: (a).**
- **Leduc 2p**: last iterates 0.419 (D0), **0.158 (D1, no flags)**, 0.235 (D2), 0.790 (D3),
  0.409 (D4). No arm or average reaches 0.10 (best D0's exponential average, 0.101 and 0.113,
  still falling). The moving magnet copied from a noisy iterate drifts (D3 to 0.78 and 0.80).
  **Rule 3: (a), undertrained or mistuned** (decay 2.65 times better than D0 on the last
  iterate; D0's linear average 3.5 times better than its last iterate).
- **Leduc 3p** (as time allowed: D0 and Leduc 2p's first-ranked other arm, D1, 2 seeds at
  L = 2^27, 1.85 to 1.87 core-hours a run, cap 100): last iterates 0.614 and 0.590 (D0), 0.329
  and 0.267 (D1, 2.03 times better); best average D1's linear, 0.198 and 0.200, against 0.0688;
  floor 0.0673 at τ 0.175 (98% of the target; the averages stopped falling at 0.27 to 0.41).
  **Rule 3: (a), undertrained or mistuned.**
- **Reading**: every failure is (a), with its causes measured: the entropy-regularized fixed
  point is a material part of each target (and above it on Kuhn 2p at L), and the sampled
  updates keep the last iterate 2 to 4 times above the average of its own policies. Only
  averages reached a target. Whether a gate may score an average is the project owner's decision (5.1's measure);
  a magnet that does not chase noise and decay with averaging on Leduc are the next candidates,
  each needing its own addendum.
- **Harness** (tests in CI): `ToyGame.walk` (own reach, counterfactual reach and action values
  in one exact walk, tested against expected values and by hand), reach-weighted averages,
  the AQRE solver (dense and matrix-free), arms D0 to D4 with resume tested bit for bit, the
  registered configurations unchanged (figures from main).
- **Cost**: $0. About 28 core-hours: 24.0 of training (Kuhn 2p 3.96, Kuhn 3p 2.73, Leduc 2p
  9.83, Leduc 3p 7.44), 3.7 for Part A, 0.4 for smoke runs and regression checks.

## S1b: the multiway search's fix (c2), built and checked at $0 (16 Dec 2026)

A $0 engine worker session in its container (4 cores), building option (c2) of diagnostic (c)
(PR #261): a multiway search that trains the decision the searcher plays. Design:
`runs/s1b/multiway_fix/DESIGN.md`; pre-registration: `runs/s1b/multiway_fix/PREREG.md`,
committed before any run; seeds `multiway-fix-check` (1,303,601 to 1,303,610) in `seeds.json`.

- **Cause** (confirmed in the code): the root round's rows are keyed by the exact hand, every
  traversal deals S a hand from its range, and a row's regrets move only in its owner's
  traversals that hold that hand: the row S plays learns in about one traversal in 1,000.
- **Fix**: `mfocus=on` (one more traversal an iteration, S's, dealt its real hand; only that
  hand's root-round rows learn: an importance-weighted extra estimate of the same regrets and
  average) and `mkeys=bucket` (the root round's other hands by Mark 3's bucket; S's real hand
  exact). S_fix is both; `mfocus=on` alone is reported. Off by default: a solve and the
  agent's matches with `multi=average` and `multi=off` are bit for bit the code before it
  (`search/tests/multi_focus.rs`, hashes committed first). In the tests the focused row at
  its first decision got 257 regret updates in 256 iterations, against 1 without the focus.
- **The check** (PREREG.md): S_fix, S, S_off and S_focus at one seat among five copies of
  V128 (Vlm's spec trained here to 128M; the 1,024M Vlm can't be read here), each paired with
  the base in that seat on the same cards, three seeds of 1,000 deals. Bars: R0 S minus B z
  at most -2 (the problem shows on this base); F1 S_fix minus B at least -10 bb/100 and z
  above -2; F2 S_fix minus S z at least +2 (judged when R0 holds); F3 S_fix minus S_off z
  above -2; M1 more than half of S_fix's multiway rows asked with 10 or more regret updates;
  no illegal action.
- **Base and smoke**: V128 trained here in 2.2 hours (peak about 9.6 GB), sha256 882ba489...;
  its leaf tables in 1,124 s after the leaf walk's fix from the merged-limp work was taken
  (the first build stopped, "a leaf plan keys two tables alike"; noted in PREREG.md before any
  check run). `results/files.json` has every file's sha256. Smoke (seed 1,303,605, 20 deals,
  one block on one thread): every arm completes, nothing on stderr, no unmet decision;
  S_fix's 16 multiway rows all in the 10 or more classes, S's 6 of 11.
- **Result: the fix passes on V128** (read once, `runs/s1b/multiway_fix/RESULTS.md`,
  `results/check.json`). Paired, 3,000 deals, bb/100: R0 S minus B -24.0 ± 7.4 (z -3.24; the
  diagnostic's loss reproduces on this base); F1 S_fix minus B +10.5 ± 6.5 (z +1.62); F2 S_fix
  minus S +34.5 ± 5.5 (z +6.29, and over +2 on each seed alone); F3 S_fix minus S_off +0.5 ±
  3.9 (z +0.12); M1 2,976 of S_fix's 2,992 multiway rows asked had 10 or more regret updates
  (S: 574 of 2,016, 20% with none); no illegal action in 15 runs. Reported without a bar: S_focus
  minus S +25.2 ± 5.4; S_fix minus S_focus (the bucket keys) +9.3 ± 4.7.
- **What it doesn't show**: a gain from searching multiway pots. S_fix and S_off are level
  (+0.5 ± 3.9, about -7 to +8 at 95%); S_off is about 8% cheaper in wall time. No claim of
  strength (effects under about 15 bb/100 go unseen); only V128 and copies of it; the seven
  tables, bets off the menu, LBR6 and per-decision percentiles are owed before S_fix is the
  searcher of a paid run.
- **Runs**: in the pre-registered order; one interruption (a container restart during S_off on
  1,303,601, restarted from the start with the same command after the files' sha256s were
  checked; deterministic, so the same run). Wall time per 1,000 deals on 4 threads: S 2,700 s,
  S_fix 2,442 (10% less, against an expected 6 to 8% more; not investigated), S_focus 2,590,
  S_off 2,245, B 7. Peak resident 4.2 GB for S_fix, 4.8 for S.
- **Cost**: $0. About 35 core-hours of matches here (8.9 hours of wall time on 4 cores), plus
  V128's 2.2 hours of training and 19 minutes of leaf tables.

## N0: the gate on the linear average, pre-registered (16 and 17 Dec 2026)

A $0 gate worker session in its container (4 cores), after section 2.8's diagnosis (PR #274).
Pre-registration: `runs/n0/PREREG.md`, Addendum 6, committed (9ff0ab9) before any of its code
or runs; harness 1141b19. Seeds: `gate-n0`'s repeat span, 1,304,051 to 1,304,083, in
`seeds.json`. Results: `runs/n0/RESULTS.md`, "The gate on the linear average"; reports in
`runs/n0/gate_avg/`.

- **Question**: does arm (a) pass N0's gate when the policy scored is the run's linear
  reach-weighted average (the average the diagnosis's screen chose) instead of the network's
  current policy? A change of measure set by the session's brief and recorded as one (6.1);
  targets, the gate (median of 3 seeds under the target, no instability flag), section 7's
  flags and section 5's extension unchanged. The last iterate is reported, never judged.
- **Configuration a game** (6.2, by a rule applied to the screen before any run): Kuhn 2p D3
  (moving magnet), Kuhn 3p D1 (learning rate decayed as 1/t from A / 16), Leduc 2p D0 (M2),
  Leduc 3p D1. **Read length** (6.3): where M2's annealing puts the predicted AQRE floor at most
  half the target: 4L on Kuhn 3p, Leduc 2p and Leduc 3p; L on Kuhn 2p (moving magnet).
- **Kuhn 2p** (D3, L = 2^24, seeds 1,304,051 to 1,304,053): linear averages 0.00228, 0.00396,
  0.00164, median 0.00228 against 0.005, but seed 1,304,051's average cycles at its final
  checkpoint (0.00161, 0.00258, 0.00226, 0.00228: range 0.44 of the mean, rising), the
  noise-floor property section 7 noted before any run. **Fail as written**, recorded as (a);
  no extension (the median is under the target). Last iterates 0.018 to 0.030. 0.33 to 0.34
  core-hours a run.
- **Kuhn 3p** (D1, 4L = 2^26, seeds 1,304,061 to 1,304,063): 0.00468, 0.00460, 0.00455, **median
  0.00460 against 0.01, no flag: pass** (predicted 0.0046). Floor at the measured τ 0.0212:
  0.00291. Last iterates 0.0062, 0.0112, 0.0048, each flagged (reported). 1.19 core-hours a run.
- **Leduc 2p** (D0, 4L = 2^28, seeds 1,304,071 to 1,304,073): 0.0893, 0.0954, 0.1085, **median
  0.0954 against 0.10, no flag: pass, by 4.6%**, one seed above the target. Predicted 0.053:
  the averages bottomed between R / 2 and 3R / 4 (0.083 to 0.086) and ended 2.9 to 3.5 times
  the floor at the measured τ 0.0858 (0.0307). Last iterates 0.41 to 0.73. 4.5 to 5.4
  core-hours a run.
- **Leduc 3p** (D1, 4L = 2^29, seeds 1,304,081 to 1,304,083): 0.448, 0.341, 0.337, **median
  0.341 against 0.0688, divergence in all three seeds: fail**, recorded as (a); no extension
  (no seed undertrained, all stalled). The averages reached their lows at L (0.187 to 0.199, as
  on the screen) and rose through 2L to 4L, the last iterates drifting the same way (trade-off
  T14's risk). The floor at the measured τ 0.0756 was not solved exactly (the homotopy converged
  at τ 0.1, 0.0349, and failed below it); about 0.025 by estimate. 7.7 to 8.4 core-hours a run.
- **Resume**: each game's first seed was stopped by SIGTERM 60 s in and resumed. A container
  restart at about 00:45 on 17 Dec ended every process; the queue was started again with the
  same command and each run resumed from its last checkpoint (deterministic, so only wall time
  changed).
- **Harness** (tests in CI): each average's entropy logged at every checkpoint; `gate-avg`
  jobs in `queue.py` (`--doublings` for section 5's extension); the reading of 6.5 in
  `report.py`. Nothing that trains changed (the registered configurations' regression test
  passes unchanged).
- **Reading**: with the linear average as the measure, arm (a) passes 3-player Kuhn and
  2-player Leduc (narrowly) and fails 2-player Kuhn (by the cycling flag on one seed's average,
  every average under the target) and 3-player Leduc (divergence past L). The last iterate,
  reported, is flagged in every seed of every game. Each failure is (a) under 5.0.
- **Cost**: $0. About 49.5 core-hours: 43.4 of training (Kuhn 2p 1.02, Kuhn 3p 3.57, Leduc 2p
  14.9, Leduc 3p 23.9), 5.9 for the floors (Leduc 3p's attempt 5.8), 0.2 for a smoke run and
  the tests.

## S1b Route L: the final run's job and dry run, at $0 (17 Dec 2026)

A worker for the manager, at $0 (PLAN.md sections 4, 7 and 9; branch
`claude/s1b-route-l-final`): nothing launched, rented or paid. The run after Route L: section
7's final reading of Route L's result F against R+, then S's leaf tables on F only if F passes
(cap $30, Kevin, 15 Dec). See `runs/s1b/blueprint2/route_l/` (`LAUNCH_FINAL.md`,
`dry_run_final/README.md`).

- **The job** (`tools/s1b_bp2/final.py`, sha256 `e5e56eee...`): reads Route L's stop from its
  records (an M4 stop, no stop or two stops refuse), checks F's and R+'s sizes and sha256s before
  any hand, plays the final reading (y, y', LBR6-fcpa6, LBR6-wide-T, the arena, the off-tree
  share: 1,630 shards) with `job.py`'s machinery, reads it with the frozen reader (`read.py`,
  `41387150...`, unchanged), and only if F passes builds the leaf tables: `search leaf` (the
  r0_search pipeline) on the merged tree with the fixed `TableLeaves`, 120,922 turn starts in 473
  parts, seed 1,302,957. Each part goes to the bucket as it is built, so a new machine goes on
  from them; the table's size and sha256 are recorded, and the table is kept for the upload; the
  machine is deleted last. Stops: the cap; a mismatch refuses (exit 2); a failed shard or build
  is retried once, then exit 2; unreplayable hands are reported. `make_config final-run` writes
  a config for each result Route L can give (`final-l4096.json` to `final-l32768.json`), its
  sources pinned as Route L's; `--which` picks the config from Route L's records.
- **Tests** (`tools/s1b_bp2/tests/test_final.py`, 42; the folder's 153 and `tools/cloud/tests`'
  164 all pass, none skipped):
  the decision on both sides, a wrong sha256 refused before any hand, SIGTERM in the reading
  and in the build with the restart, a new machine from the uploaded parts, the settings example
  against the configs, and the cases in `dry_run_final/README.md` section 4.
- **The dry run** (`dry_run_final/README.md`), on stand-ins at k10 under the real tools/cloud
  supervisor: F passes, SIGTERM to the whole machine mid-build, a second machine with an empty
  disk and no engine source goes on from the parts in the bucket (none built twice, no reading
  shard played again), the table's sha256 in the bucket is the recorded one; F fails: the
  reading only, nothing built. Every check passed.
- **Measured for the launch** (scaled to Route L at k200, 120,922 turn starts):
  - disk: the build's peak is the assembly, the parts and the table at once: **5.12 MB a turn
    start, 619.1 GB** (the table 309.6 GB; the 310 GB estimate was the table alone). The disk is
    700 GB; the job refuses to start the build with less than 640 GB free;
  - memory: **about 18.5 GB** (F 14.66, the walk 1.20, one part's sums 2.62); the same rule
    gives 9.04 GB for the judged build, which measured 8.37;
  - time: a turn start of Route L's tree costs **1.431 times** one of Mark 3's in CPU (20,000
    deals; the node ratio 1.437), so the build takes about **16.4 hours**, not the plan's 11.4,
    and the run about 19.1: **$30.2 central** at $1.579 an hour, against the $30 cap (19.0
    hours). Kevin's decision, `LAUNCH_FINAL.md` step 0.
- **Found and fixed**: a table left on the disk without its record (the job ending between
  `search leaf`'s rename and the record, then restarted on the same machine) would have been
  assembled a second time beside it, about 930 GB on a 700 GB disk; the attempt now removes it
  first (two tests). The first scaling read the disk's peak from a half-second sampler, which
  misses most of a k10 assembly; the script now adds the parts' measured bytes to the table.
- **Not done**: the fresh independent review (the run leads to more than $10); `launch
  --dry-run` with the real settings (Kevin's Mac); the preflop leaf (`.pfleaf`) is not in this
  run (S_pf is S1b's plan's decision; no seed is registered for it).
- **Cost**: $0. About 4 core-hours of this container (the stand-ins, the k10 tables, the
  measurements, two dry runs, the tests).

## S1b Route L: the final run's independent review, answered at $0 (17 Dec 2026)

The manager's follow-up to the entry above (branch `claude/s1b-route-l-final`, restarted from
main after #278): a fresh session's review (`runs/s1b/blueprint2/route_l/REVIEW_FINAL.md`, PR
#279) found no blocker in the code and five items before launch. Each answer is in
`LAUNCH_FINAL.md`, "The independent review". Nothing launched, rented or paid; `job.py` and
`read.py` unchanged.

- **B1, a preemption's restore**: fixed in tools/cloud rather than re-priced. A new machine
  restored the run's artifacts one `gcloud storage cp` a file (about 4,900 reading records and
  up to 473 parts: 1.8 to 5.2 hours of calls at A0's 1.3 to 3.8 seconds a call); it now
  restores them in batches of up to 500 files or 64 GB, one call each, every file checked
  against the bucket's size. Two tests; the dry run's second machine restored its 193 files in
  one call. A preemption during the build now costs about 0.6 to 1.3 hours ($0.9 to $2.1).
- **S1, the cost**: about **18.3 hours, $28.9 without a preemption** (was 19.1 and $30.2: the
  boot, builds and reading take about 0.7 hours, after A0's 18 minutes, not 1.55), inside the
  $30 cap's 19.0 hours. Step 0 asks Kevin about the cap with both figures.
- **S2, the base**: the configs read F against R+ (section 7's literal rule; A0 ended "2,048M: a
  candidate pending a repeat"); Kevin confirms in step 0.
- **S3, memory**: a shard's own memory on F's tree, measured on the stand-ins (the betting trees
  and card tables; the files are mapped and shared): 1.42 GB at most with both trees, 0.94 with
  F's alone, 0.46 with R+'s. The priors are now compare and lbr6 2.0 GB, the arena 2.5 (were
  1.0, 1.2 and 1.0); step 2 checks Route L's own records against them before launch (those
  records aren't reachable from here). `dry_run_final/README.md`, section 6.
- **S4**: step 6 downloads everything but the arena's 30 `.rows` (1.85 GB), which stay in the
  bucket.
- **M1 to M9**: a table rebuilt from the parts with another sha256 now prints a WARNING and
  refuses (exit 2), the parts left for Kevin; a stopped attempt records its seconds, and the
  summary has the parts' own summed seconds; the brief's wording (M3, M4, M7, M8), step 3's
  scripts made one line each (M5), and no command the brief writes prints the bucket's name
  (M9). M6 accepted (nothing needed).
- **Tests and dry run**: `tools/s1b_bp2/tests` and `tools/cloud/tests` pass, none skipped (154 and 166, 320 in 2 m 43 s);
  the dry run's pass and fail steps passed again on the new code (`dry_run_final/README.md`,
  section 1).
- **Cost**: $0.

## S1b Route L: A0 and the training run, read by the job (17 Dec 2026)

The manager's record of both paid runs (`runs/s1b/blueprint2/route_l/LAUNCH.md`; the configs
`a0.json` and `route-l.json`, per-dollar part kept by Kevin's decision 4 on 17 Dec). Each was
read once by the frozen reader (`tools/s1b_bp2/read.py`, sha256 `41387150...`) on the machine;
the figures below are copied from the job's records (`s1b-bp2-reading-r.json`,
`s1b-bp2-reading-s4096.json`, `s1b-bp2-summary.json`), kept on Kevin's Mac and in the bucket.
bb/100 with the paired SE; differences are candidate minus comparator.

**A0** (05:49 to 06:07 UTC, one c4a-highcpu-64 Spot machine, no preemption, 2,460 shards, no
failed attempt, about **$0.45** of its $4.80 cap). Section 6's rule:

| Figure | bb/100 | Bar | Holds |
| --- | --- | --- | --- |
| d4, Mark 3's 4,096M minus R+ | +2.65 ± 0.60 | >= 2.5 SE | yes |
| d4', the repeat on fresh decks | +2.46 ± 0.64 | >= 2.5 SE | yes |
| De fcpa6 against 4,096M | +1.25 ± 2.84 (bound 6.82) | < 10 | yes |
| De wide-T against 4,096M | +10.32 ± 6.59 (bound 23.24) | < 20 | **no** |
| d2, Mark 3's 2,048M minus R+ | +1.73 ± 0.51 | >= 2.5 SE | yes |
| De fcpa6 / wide-T against 2,048M | +1.19 ± 2.50 / +4.34 ± 5.81 (bounds 6.09 / 15.72) | < 10 / < 20 | yes |
| g = d4 - d2 | +0.92 ± 0.46 | reported | |

Result: **4,096M is not the base candidate** (wide-T's bound over 20); **2,048M is a candidate
pending a repeat**; R+ stays the comparator (the configs of the final run use R+).

**Route L** (machine created about 07:02 UTC; training from about 07:11; one c4a-highmem-64 Spot
machine, no preemption, no crash). The calibration passed: 278,917 iterations a second (central
241,000, stop under 141,000), 35.4 GB resident (stop over 110), a checkpoint in 124 s (stop over
300). It trained to 4,096M (318,572 a second at the end, the trainer done at 11:30 UTC), read M2
(continue) and M4, and **stopped by M4**: about **$10.57** of its $180 cap. Stage files of
14,664,264,887 bytes at 1,024M and 2,048M and 14,664,264,888 at 4,096M, and two 88 GB
checkpoints, are in the bucket (about 504 GB stored, about $10 a month; the checkpoints decided
by 16 Jan 2027).

| M4 condition | Figure (bb/100) | Value | Bar | Holds |
| --- | --- | --- | --- | --- |
| x4 - 2.5 SE, L4096 minus Mark 3's 4,096M at matched iterations | +4.61 ± 0.45 | 3.47 | > -2.0 | yes |
| x4 > 0 (Kevin, 15 Dec) | +4.61 ± 0.45 | 4.61 | > 0 | yes ("ahead") |
| De fcpa6 against L4096 (exploiter's winnings against L4096 minus against R+) | +9.27 ± 3.38 | 15.89 | < 10 | **no** |
| De wide-T against L4096 | +11.89 ± 8.64 | 28.82 | < 20 | **no** |
| 0.53 g0 >= 0.025 x $13.0 (g0 = d(4,096) - d(2,048)) | +0.18 ± 0.47 | 0.18 | >= 0.61 | **no** |

Also: d(4,096), L4096 minus R+ at the seven tables, **+7.52 ± 0.71**. With the per-dollar part
waived, M4 would still stop (both exploiter conditions fail). By section 7: **L4096 is kept and
reported, BR6 is not run, Route L ends, and A1 goes to Kevin as the fallback** (A1 needs Mark 3's
4,096M checkpoint, still not verified: the bucket holds Mark 3's checkpoints `00000012` and
`00000013` of 30 Nov, 8.78 GB each). Not a promotion; nothing replaces R0-P.

- **What the two readings say together** (not a rule): longer training made both blueprints
  stronger at the tuning tables (Mark 3 +0.92 from 2,048M to 4,096M; Route L +0.18, about level)
  while LBR6 won more against the longer-trained file in both (wide-T against Mark 3's 4,096M;
  both exploiters against L4096). Merged limps are clearly ahead of Mark 3's game at matched
  iterations (+4.61, z about +10).
- **Spend**: A0 $0.45 and Route L $10.57; about **$58** of the $2,000 in all.

## S1b Route L: the limped-pot diagnosis, at $0 (17 and 18 Dec 2026)

Why both LBR6 exploiters gain more against L4096 than against R+, most of all in flops of three
or more players. The candidates: merging, limping itself, LBR6's multiway approximation, or
training length. A diagnosis, not a gate: nothing promotes, stops or changes an agent, B0, a gate
or a rule.

Files: `runs/s1b/blueprint2/route_l/diagnosis/`. Its `README.md` has every table; `PREREG.md` was
committed before any run. Everything ran in one cloud session's container (4 cores, 15 GB):
**$0**.

**The manager's first look at Route L**, bb/100 with L4096 minus R+, and M4096 minus R+ in
brackets:

- **fcpa6**, 40 shards of 500 deals:
  - actual +10.57 ± 3.38 (+2.34 ± 3.72);
  - hand over before the flop +1.74 ± 0.19 (−0.04 ± 0.18);
  - 2 at the flop −2.37 ± 3.09 (−0.37 ± 3.22);
  - 3 at the flop +8.59 ± 1.40 (+1.82 ± 1.25), on 13,596 hands against R+'s 5,151;
  - 4 at the flop +1.04 ± 0.54, on 1,204 hands against 160;
  - by seat, BB +58.2 ± 11.1 (+2.6 ± 9.3); other seats within noise (HJ +10.1 ± 6.3);
  - LBR6's postflop decisions with 1, 2 or 3 opponents left: 44,867 / 8,156 / 804 against
    L4096, and 44,240 / 3,973 / 125 against R+.
- **wide-T**, 60 shards of 100 deals:
  - actual +5.66 ± 9.92 (+9.00 ± 6.59);
  - 3 at the flop +15.84 ± 3.73 (+3.66 ± 2.68);
  - hand over before the flop −11.44 ± 2.33;
  - 2 at the flop +6.46 ± 8.06;
  - UTG +34.9 ± 16.0, BB +21.2 ± 21.5.

The raw shards are not in the repository, so the full-scale readings could not be broken down by
preflop line.

**What ran.** Three lab trees on R+'s menu (`six-lean`, 100bb, k10, index layout, no pruning)
that differ only in who may limp:

- **S**: the small blind only;
- **M**: `limp: merged`, Route L's rule;
- **E**: `limp: everyone`, every limp line its own tree.

Each arm was trained twice, to 32M and to 64M. The readings:

- **LBR6-fcpa6**, against all 12 files: 100,000 deals, the same for every file; the exploiter's
  preflop is S of the same seed and stage; all-in equity; broken down by players at the flop,
  position and preflop line with the new `lbr6 --by-line`.
- **LBR6-wide-T**, against the three seed-1 files at 64M: 6,000 deals.
- **Self-play counts**, all 12 files.

A count made before any run: **`Limp::Merged` never merges an unraised limped pot** (30 flop
starts, 30 lines). It merges only `limp-raised` lines.

**The rules** (`PREREG.md`, 4.2; fcpa6 at 64M, two seeds pooled; bb/100 over all hands, paired by
deal):

| Figure | Pooled | z | Seed 1 / seed 2 |
| --- | --- | --- | --- |
| X3(M), M minus S, 3+ at the flop | +7.25 ± 0.58 | +12.6 | +7.03 / +7.47 |
| X3(E), E minus S, 3+ at the flop | +7.43 ± 0.57 | +13.0 | +6.28 / +8.57 |
| D3, M minus E, 3+ at the flop | −0.18 ± 0.59 | −0.3 | +0.74 / −1.10 |
| D3R, D3's `limp-raised` part | +0.11 ± 0.26 | +0.4 | +0.33 / −0.11 |
| X3L(M), X3R(M): `limped` and `limp-raised` parts | +7.09 ± 0.29, +1.61 ± 0.19 | | |

Read as written:

- Reproduced at lab scale: **yes**.
- "Merging" and "both": **no**, since D3 is not above 0.
- "Limping itself": **yes**. X3(E) is above 0 at z >= 2.5 in both seeds and 1.02 times X3(M),
  and D3 is not above 0.

Verdict: **limping itself is the cause.**

**Where it sits**, M minus S at 64M, pooled:

- total +7.51 ± 1.00;
- no flop +2.28;
- 2 at the flop −2.02;
- 3+ at the flop +7.25, of which:
  - 98% in unraised `limped` pots, which the merge never touches;
  - 22% in `limp-raised` pots;
  - −20% in raised pots;
- LBR6 in the BB +4.90 ± 0.56, of which `limped` pots give +5.56 ± 0.29.

E minus S is close to M minus S in every cell; the largest gap is the big blind's, 1.24 ± 0.55
more for E. M minus E is nowhere above 0 at two SE except no-flop hands (+0.19 ± 0.08).

It is a **frequency effect**:

- In self-play, M and E limp first in 11 to 17% of the time from UTG to the button, and the small
  blind over-limps about 31% of the time behind limpers.
- They see a flop with three or more players in 16% of hands, against S's 4%; 12 points of that
  come from unraised limped pots.
- LBR6 wins less per hand in limped multiway pots (74 to 86 bb/100 in those hands) than in raised
  multiway pots (167 to 201), but meets them three times as often.

wide-T (seed 1, reported only) puts its extra in `limp-raised` pots, because it raises behind
limpers: +7.24 ± 1.97 for M and +9.27 ± 2.18 for E with 3+ at the flop. Even in those merged
lines, M is no worse than E (−2.03 ± 2.73).

**The other causes:**

- **Training length (c)** does not remove it.
  - 32M to 64M, paired: X3(M) +0.66 ± 0.69, X3(E) +1.09 ± 0.70.
  - A1, the crossover's wide-T (Vlm minus C, three trainings), 64M to 2,048M: the 3+ part grows
    +6.53, +13.47, +15.87, +16.24, +17.24 while the total closes from −27.39 to −7.56. Vlm's
    multiway hands grow from 7,177 to 9,809; C's stay about 4,100.
  - A2, Route L's free check (fcpa6, 1,024M, unpaired): 3+ +5.59 ± 2.03, BB +24.16 ± 10.63 in
    its own hands.
  - The lab's BB figure is about +29 in its own hands; Route L's was +58.2 ± 11.1.
- **LBR6's multiway approximation (b)** cannot create a gain. Every figure is what a real
  strategy won against the file, so a lower bound on a best response. Stated, not tested.

**What follows:**

- **Section 7's fix options for merging do not apply.** Unmerging limp lines costs 1.35 to 2.94
  times the merged tree's slots and would not remove the excess: E, with nothing merged, has it
  in full.
- **What is left is Kevin's.** Route L's limps raise LBR6's take in limped multiway pots, mostly
  from the big blind, while Route L is ahead of Mark 3 at the tuning tables (x4 +4.61 ± 0.45).
  Whether to keep limps from seats other than the small blind under the exploiter condition is
  his decision. So is whether to read L4096 and R+ by line at full scale, which needs their files
  and compute.
- **Lab scale**: k10 and 64M against Route L's k200 and 4,096M. The signature has the same shape;
  the size at full scale is Route L's own reading.

**Timings**: training 10.2 hours on 4 cores, peak 10.1 GB (E at 64M). Readings: fcpa6 1.1 hours
for 12 files, wide-T 1.2 hours for 3, self-play under 3 minutes. One container restart (S_2
resumed from its checkpoint; one wide-T reading rerun).

**Spend**: $0; nothing is added to the project's spend.

## S0.1: AIVAT for limp menus, the lab validation (18 Dec 2026, $0)

Pre-registered in `runs/variance/limps/PREREG.md` (committed before any training or hand):
AIVAT as frozen (`aivat.rs` `aad5ab6d...`, `luck.rs` `3f2d9f63...`, both checked on main at
d8c92fd) on lab blueprints of `six-lean` at 100bb, six-max, in three arms: S (the small blind
completes, the validated control), M (`limp: merged`, Route L's rule) and E (everyone limps,
unmerged); trained here to 16M iterations on seeds 1,300,941 to 1,300,943; each arm plays the
local part's six matches of 2 Dec (identical, agreement with shared randomness off and on, and
their repeats; 15M deals in all) judged by `runs/variance/validate.py` unchanged, plus a limp
count that each limp arm must pass (at least 5% of hands with a limp outside the small blind,
2% reaching a flop). Seeds `s0-1-aivat-limps`, 1,300,941 to 1,300,980.

**Result** (read once; `runs/variance/limps/README.md`): **S passes, M passes, E fails one
rule.**

| Arm | Rules failed | Hands with a limp outside the small blind (agreement / identical) | AIVAT minus main, agreement pooled (bb/100) | Deals AIVAT needs (of main's) | Time with AIVAT (times without) |
| --- | ---: | --- | ---: | ---: | ---: |
| S, small blind (control) | 0 | 0 / 0 | +0.23 ± 0.15 | 0.46 | 9.3 |
| M, merged | 0 | 38.8% / 46.2% | +0.21 ± 0.16 | 0.50 | 8.0 |
| E, everyone | 1: E-X2r, AIVAT minus main +1.16 ± 0.34, z +3.39 | 37.9% / 44.5% | +0.45 ± 0.16 | 0.50 | 7.2 |

- **Everything else held**: identical agents within 3 SE (largest |z| 1.0); AIVAT minus the
  real chips within 3 SE (largest z +2.49); batch z mean squares 0.60 to 1.16; 0 unexplained,
  unknown or illegal decisions in all 18 matches. AIVAT ran on the merged-limp graph as frozen
  (`aivat.rs` and `luck.rs` checked before training and before play; never changed).
- **Exploratory, after the verdict**: AIVAT minus main leaned positive in all three arms, the
  control too: pooled over the 12 agreement matches +0.29 ± 0.09 (z +3.3), over all 18 +0.24
  ± 0.08, about 0.5% to 1% of the edges (27 to 42 bb/100); the measured agent's own postflop
  corrections were the largest part (-0.14 ± 0.05). No cause found in the harness (the agents
  draw from exactly the probabilities they report). The cloud part of 2 Dec, on edges of 2.6
  to 7, could not have seen a lean of this kind. **The repeat on fresh seeds did not find it**
  (`runs/variance/limps/EXPLORE.md`, planned before its hands; 12 more agreement matches, seeds
  `s0-1-aivat-limps-explore`, 1,300,981 to 1,300,992): pooled +0.02 ± 0.09 (z +0.25; arms
  +0.03, +0.05 and -0.01), under the +2 fixed beforehand, so the first run's lean is read as
  chance plus E-X2r. A real lean of +0.29 would have put the repeat about 3 SE higher. Nothing
  is recorded against the frozen estimator and no audit is suggested; the verdicts stand.
- **AIVAT's cost**: a lab match with AIVAT took 7 to 9 times as long as without it, so here it
  cost 3.6 to 4.3 times the CPU of the plain figure for the same SE. The real files were never
  timed with AIVAT off; `runs/variance/SAVINGS.md` notes it.
- **Recommended (Kevin's decision)**: no extension for `limp: everyone`; extend AIVAT's scope
  to lab blueprints with `limp: merged`; not to Route L's real files on this alone: a
  real-file check (the cloud part again on L4096, L1024 and R+, with an on/off timing pair;
  about $1.60 to $1.90, cap $4, a small paid run; sized in the README, not launched) first,
  when a gate on merged-limp files is planned.
- **Cost**: $0 (about 5.5 hours of this container: training 52 minutes, matches 2 hours, the
  exploratory repeat 1.5 hours).

## N0: fixing 2-player Kuhn's cycling and diagnosing 3-player Leduc's divergence (18 Dec 2026)

A $0 worker session in its container (4 cores), after the gate on the linear average.
Pre-registration: `runs/n0/PREREG.md`, Addendum 7, committed (51070a5) with its harness and
tests before any of its runs. Seeds: `gate-n0`'s unused repeat span for the gate (1,304,054 to
1,304,056); a new allocation, `n0-fix-development` (1,304,501 to 1,304,600), for development
runs, never read as results. Results: `runs/n0/RESULTS.md`, "Fixing 2-player Kuhn's cycling
and diagnosing 3-player Leduc's divergence"; scripts and logs in `runs/n0/fix/`.

In plain words: 2-player Kuhn now passes. It had failed because the arm gated on it pulls
the policy toward a recent copy of itself, which leaves nothing for training to settle on, so the
average wobbled at a tiny level and the wobble test tripped by chance in one seed. With the arm
that passed 3-player Kuhn, trained 8 times longer as Addendum 6's own rule asks, all three fresh
seeds end at 0.0026 to 0.0028 against the 0.005 target, as predicted (0.0028).

3-player Leduc has no bug: the training environment, the scoring, the network's size and the
method's exact dynamics all check out. It fails because sampled self-play learns each situation
at the rate it is visited, and the situations a best-responding opponent steers into are reached
in at most one game in 100 to one in 10,000, the common ones in about one in four. The common
ones settle first, tuned to the rare ones' unsettled play, and that combination gets more
exploitable as training goes on. A fix needs a different sampling method for the arm, not yet
tested; whether to build one, and whether N0 can be read with this game failed, are Kevin's
calls. N1 was not started.

- **Question**: why did Addendum 6's gate cycle on 2-player Kuhn and diverge on 3-player Leduc;
  which part is method and which implementation; and does a registered change fix them?
- **Kuhn 2p, cause (method: the magnet)**: D3's moving magnet pulls toward a recent copy of the
  policy, not toward uniform, so its dynamics have no fixed point at the AQRE; its iterates stay
  at 0.018 to 0.030 and its linear average flattens at their noise floor (0.0016 to 0.0040),
  where the series-based cycling test can fail by chance (it did in one seed of three).
- **Kuhn 2p, change (Addendum 7)**: the uniform-magnet arm D1 (as on 3-player Kuhn), read at 8L
  = 2^27 by Addendum 6's own read-length rule (the AQRE floor at 1.1 times the predicted τ at
  most half the target: 0.41 of it at 8L, 0.58 at 4L); prediction 0.0028. Legitimate for one
  game: section 8 screens each game on its own and Addendum 6 already chose an arm a game.
- **Kuhn 2p, gate** (D1, 8L = 2^27, seeds 1,304,054 to 1,304,056): linear averages 0.00270,
  0.00262, 0.00279, **median 0.00270 against 0.005, no flag on the scored series: pass**. 1.42
  to 1.50 times the floor at the measured τ (0.00185 at τ 0.01494). Last iterates 0.017 to
  0.023, each flagged (reported, not judged). 2.6 to 3.0 core-hours a run (cap 4).
- **Leduc 3p, no bug**: the environment plays the scorer's game (8 million games against the
  exact tree); M2's exact dynamics converge to Part A's floor (0.0637 at τ 0.168), also from the
  network's own policy at L / 2; the 2 x 256 network fits the floor when every set is weighted
  equally (0.0626).
- **Leduc 3p, cause (method: how sampled self-play spreads its updates)**: a set moves in
  proportion to how often self-play visits it. The network's excess regret sits in sets the
  owner reaches often and the others rarely lead to (counterfactual reach 10^-4 to 10^-2: 8 to
  150 times the AQRE's regret), the lines a best response steers into, while the frequently
  reached sets settle at the AQRE's level by L. Once settled they are tuned against the rare
  sets' unsettled play, and that pairing is more exploitable: in the exact flow, letting only
  the frequent sets follow a lower τ raises exploitability from 0.064 to 0.084 (the full flow
  falls to 0.036). Holding α at L (a fork, same seed) changes nothing (linear averages 0.257
  and 0.259 at 1.44L), so the annealing is not the trigger.
- **Leduc 3p, tries toward a fix** (development seeds): equal weight per set in each minibatch
  (no change to 3L / 8: the problem sets are visited less than once a minibatch); exploration at
  3% with the action reweighted (linear average 0.149 at L and 0.124 at 1.5L, against plain D1's
  0.187 to 0.215 and 0.233 to 0.283; flat at 1.5L while its last iterate drifted up, so the turn
  is delayed, not removed, and 1.8 times the target); an average magnet (collapsed or stalled on
  Kuhn 3p); a tabular policy (too slow at the network's learning rate to separate causes).
- **Leduc 3p, no change registered**: a fix needs the rarely led-to sets to learn at the
  frequent sets' pace with their beliefs unbiased, a change of arm (a)'s sampling method with
  no tested candidate; whether to develop one, and whether N0 may be read with 3-player Leduc
  failed, are the project owner's decisions.
- **N0 now**: three games of four pass on the linear average (Kuhn 2p by Addendum 7, Kuhn 3p and
  Leduc 2p by Addendum 6); Leduc 3p fails (Addendum 6), recorded as (a) with the arm eligible.
  N1 not started.
- **Harness** (tests in CI): `gate-a7` jobs and readings (`tools/n0`), Addendum 6's unchanged.
  Nothing that trains changed.
- **Cost**: $0. Gate 8.4 core-hours (2.6 to 3.0 a run, cap 4); development training about 13.1;
  exact flows, fits and checks about 5 to 6: about 27 core-hours in all.

## Faster matches: AIVAT left out where nobody reads it, and where a match's time goes (18 Dec 2026, $0)

- **In plain words**: a match read on the plain figure runs 7 to 10 times faster with AIVAT
  left out (lab blueprints, 100,000 deals on 4 threads: 3.3 s instead of 32.1 s without limps,
  5.2 s instead of 36.6 s with merged limps), with every plain figure the same to the bit, and
  tests in CI prove it. Defaults are unchanged (AIVAT on); new plain-figure runs pass
  `--aivat off`. On these files AIVAT costs 3.6 to 4.5 times the plain figure's CPU for the same
  precision. A bit-identical change to the frozen `aivat.rs` would make an AIVAT match 1.6 to
  1.75 times faster; it is a proposal for Kevin, not made. The real files are untimed with AIVAT off: a
  timing check is sized at about $1 (cap $3), not launched.
- **Question**: where does a match's time go with AIVAT on and off; which runners read AIVAT;
  can it be left out where unused without changing any reported figure; and what else in the
  match path can be made faster with the same output to the bit?
- **Measured** (`runs/speed/`): S (`six-lean`) and M (`limp: merged`) lab blueprints, retrained
  with the limps validation's commands (not byte-identical files), its timing lineup and seeds.
  On over off: 9.6 (S) and 7.1 (M); AIVAT needs 0.469 and 0.515 of the deals. One thread,
  20,000 deals, S then M: the plain match 2.7 and 4.2 s (all-in equity 1.7 and 3.0 s, lookups
  1.0 and 1.2 s); AIVAT's questions to the strategies 3.0 and 3.9 s (three per decision
  played); AIVAT's showdown tables and corrections 20.0 and 21.4 s.
- **Who reads AIVAT** (`runs/speed/README.md`, section 3): the Phase 8 gate, the variance and
  calibration jobs, Slumbot, the B0 arena, `blueprint_eval`, the battery, Phase 8's checks and
  S1a's screen do; S1b's launch table-match conditions, S1b Route L's pinned job and the value
  net harvest compute it and don't read it.
- **Changed**: `search match --aivat on|off` (on by default); `tools/s1b_launch` takes
  `aivat: off` on a table-match condition and `make_config --table-match-aivat off` writes it
  (default on; using it is the manager's choice, no gate figure changes). Pinned jobs untouched
  (`tools/s1b_bp2`, `route_l`, `s1b_b`). Profiling tools: `six_max_lab profile`, `arena`
  example `equity_speed`. The frozen `aivat.rs` and `luck.rs` are unchanged (sha256s checked).
- **Proof** (CI): golden hashes of every figure AIVAT-on matches report, taken on main before
  any engine change (bots and trained table blueprints, heads-up to six-max, raked, antes,
  uneven stacks, 1 to 4 threads), and the same matches with AIVAT off equal in every other
  figure; the all-in equity pinned to the bit; `search match` on and off; the launch option's
  configs, commands and reading.
- **Other speed-ups**: none made outside the frozen files. The all-in equity is already shared
  across a deal's replays (about 22 ns a board); a seat-side cache of the rebuilt state would
  save about a tenth of a plain lab match at most. Both are worth measuring on the real files
  first.
- **Proposal for Kevin** (`runs/speed/README.md`, section 5; `aivat_lazy_groups.diff`): one set
  of boards and hand ranks a deal shared by every set of players still in, and each pot's
  shares made when asked from bitsets, summed in board order wherever rounding could depend on
  it. Prototype in a scratch copy: every test and all sixteen 100,000-deal reports of its four
  steps equal main's to the bit; 18.4 s for S (from 32.1) and 23.2 s for M (from 36.6); AIVAT's
  CPU for the same precision 2.6 and 2.3 times the plain figure's (from 4.5 and 3.6). Whether
  to change the frozen file is Kevin's decision.
- **Remaining, sized**: the real-file timing pair (AIVAT on, off, and the proposal), L4096
  among L1024 and Phase 8's 1,024M file, one thread and every core, on a c4a-highcpu-64 Spot:
  about 0.6 hour, about $1, cap $3; a dry run first. Kevin's call.
- **Cost**: $0.

## S0.4: keep-or-revert on small games, Li and Huang's certificate (18 Dec 2026, $0)

A $0 worker session in its container (4 cores). Pre-registration: `runs/s0/s0_4/PREREG.md`
(a3bc890), committed before any code that counts; seeds `s0-4-keep-or-revert`, 1,300,831 to
1,300,860 (eight used, for the ES-MCCFR blueprints). Code: `engine/crates/keeprevert` (tests in
CI); the analysis `analyze.py`, committed (e237ebb) before any result was read and run once.
Results: `runs/s0/s0_4/README.md`.

In plain words: the paper's certificate, a number computed after a re-solve that is meant to cap
how much more exploitable the whole strategy got, held on every one of 11,600 re-solves that ran
to the end of the game, so as a keep-or-revert check it never kept a harmful update; but it threw
away a fifth to a half of the harmless ones and kept only 10% to 50% of what re-solving gained.
Computed the way a depth-limited search would have to compute it, inside the limited game, it
is not a cap: opponents confined to four continuations at a leaf find too little to exploit, so
it was broken on 158 of 496 depth-limited updates and kept 11 harmful ones. Our depth-limited
search cannot use it.

- **Question** (`ROADMAP.md`, S0.4): implement Li and Huang's certificate ("Safe Subgame
  Resolving in Multiplayer Games", arXiv 2611.25981) from the paper, run it as keep-or-revert on
  3-player Kuhn and 3-player Leduc (2-player controls), and count false accepts (kept although
  exact NashConv rose by more than tau = 0.02) and false rejects, for full-depth and for our
  depth-limited resolving.
- **Setup**: eight blueprints a game (CFR 10, 100, 1,000; ES-MCCFR 10^4, 10^6; an abstraction;
  5% and 20% uniform mixes); every reachable public root (Leduc: every round-2 start and the
  round-1 states); arms FD-BR (the paper's best-response resolver), FD-U (our unsafe Linear CFR
  re-solve, full depth), DL-U (our depth-limited re-solve of round 1: leaves at the card and
  after the second raise, four biased continuations, exact leaf values) and DL-BR (a stress
  arm); truth by exact whole-game NashConv. The exact certificate on every update; the local
  one (computed in the depth-limited game) on DL-U and DL-BR.
- **Checks**: the resolver's gain, subgame against whole game, to 4.3e-13; leak 6.2e-15; tax 0;
  the depth-limited game's blueprint values to 3.6e-14. The paper's Examples 1 to 3 and Theorem
  1 with Corollaries 1 to 4 on 160 random games pass in CI.
- **Full depth: valid for full-depth** (pre-registered wording). 0 violations of B_NC against
  Delta NC, and 0 of B_cache, B_thm and B_dir against Delta Gap, on all 11,600 updates. False
  accepts 0 in every group (`leduc3` FD-U: 0 of 68 harmful, 95% CI of the rate [0, 0.053];
  FD-BR 0 of 356, [0, 0.010]). False rejects: `leduc3` FD-U 924 of 4,708 harmless (0.20),
  FD-BR 0.28; `leduc2` FD-U 0.22, FD-BR 0.50; `kuhn3` 0.40 to 0.42.
- **Depth-limited: not valid for our depth-limited search** (pre-registered wording). The local
  B_NC: 158 violations of 496 updates (260 harmful), largest excess 0.92 chips; false accepts
  `leduc3` DL-U 3 of 84 harmful (0.036 [0.007, 0.101]), DL-BR 1 of 119, `leduc2` DL-U 5 of 17
  (0.29 [0.10, 0.56]), DL-BR 2 of 40; the largest Delta NC kept 0.132 (on a blueprint at NashConv
  0.070). The local certificate was below the exact one on every update (means 0.16 against
  0.51 on `leduc3` DL-U). The exact certificate on the same updates: 0 violations, 3 of 168 kept
  on `leduc3` DL-U.
- **Why**: the bound is the opponents' deficits, their best responses inside the subgame against
  what the blueprint promised them; in the depth-limited game those best responses are confined
  to four continuations at each leaf, so the deficits come out far too small (for example exact
  [0, 0.94, 1.33] against local [0, 0.16, 0.41], Delta NC 1.27). Spread over roots and
  blueprints, not one spot.
- **Exploratory, after the verdicts**: the share of the resolver's gain the check keeps (full
  depth, FD-U): `leduc3` 10% (with 79% of updates kept), `leduc2` 50%, `kuhn3` 15%, `kuhn2` 48%.
  The search agent at lab scale (one seat re-solving round 1 depth-limited and every round-2
  start at full depth; 40 agents): on the two strongest blueprints NashConv rose on all 10 seats
  (`leduc3` CFR 1,000: 0.070 to 0.19 to 0.29) and the best opponent's gain against it was 1.5 to
  12 times its gain against the blueprint, for 0.01 chips or less of the seat's own; on the
  other blueprints it lowered NashConv on 24 of 30 seats. Gated step by step at tau, it still
  rose on all 10 strong seats (by 0.007 to 0.048: up to 192 steps a seat, each within tau, add
  up) and kept about 40% of the seat's gain. Its rise stayed within the summed step
  certificates on all 40 (Corollary 4 with 7). Toy games only; Phase 7's heads-up search went
  the other way on real hands (LBR won less against it).
- **What it means for search on the S1b blueprint**: the check stays off real hands for every
  depth-limited solve in our search (two-player and multiway, every street before the river). Rivers, solved to the end of the hand, are the
  only place it could apply, and only after a raked version, a check with the search's own
  abstraction and noise, and a measure of its cost (it gave up most of the resolver's gain here;
  an unknown cost in bb/100 goes to Kevin under the quality safeguards). The roadmap already
  makes the check conditional on this result, so S1b's plan does not change. We never call our
  search "safe".
- **Kevin's decisions** (no money or gate): whether to try a river-only check (a raked lab
  version first, $0), and whether to open a research item on a certificate valid for
  depth-limited resolving. Neither is started. Six-max was out of scope at $0.
- **Cost**: $0 (this container: the registered run about 45 minutes of 4 cores in two parts
  after a container restart, resumed with the same binary, which was checked beforehand to give
  the same output resumed or not; the exploratory agent 25 minutes).

## S0.2 ABR6: a learned best response, built and checked (18 Dec 2026, $0)

A $0 worker session in its container (4 cores). Pre-registration: `runs/s0/abr6/PREREG.md`,
committed (5431ed6) with its code and tests before any counted run. Seeds
`s0-2-abr6-correctness`, 1,300,551 to 1,300,600 (taken from the S0.2 span). Results and
diagnosis: `runs/s0/abr6/README.md`; code `engine/crates/abr6`, `tools/abr6`.

In plain words: ABR6 learns, by playing millions of hands against a frozen bot, how to beat it;
what it wins is a floor on how beatable the bot is, and it can learn plans over several streets.
At the table it works: on two lab blueprints it ranks the weaker file above the stronger one as
BR6 does, and finds 3.4 and 12 times what BR6 finds on them (BR6 is limited to the files' coarse
card buckets). The roadmap's own correctness check on 3-player Leduc fails on 2 strategies of 5:
the network settles early on raising by its card's rank alone on the last round and never learns
that a card pairing the board is worth raising; its exploring moves are left out of its learning
by design, so they can't repair it. Mark 3's ranking check is sized at about $1.60, not launched.

- **Method** (PREREG section 2): PPO in one seat against the frozen target, the target playing
  the other seats inside the environment; N0's 2 x 256 tanh networks and objective; GAE 0.9;
  exploring decisions at 0.1 (at most one a hand, left out of the update with the hand's earlier
  decisions); entropy 0.03 and learning rate 1e-3 annealed. Leduc: N0's information-state
  tensor, 2^24 decisions, scored exactly. Six-max: 704 features from the learner's own cards and
  the public state only, the size grid a parameter (`wide-t`, `menu`, `fcpa`; `wide-h` refused
  without a registered gate allocation), 2^25 decisions, evaluated on 100,000 duplicate deals by
  all-in equity with A6 and the real chips beside it.
- **Leduc check** (median of 3 seeds' final ratio at least 0.80 for each of 5 strategies):
  uniform 0.984, call **0.750**, raise 0.889, dirichlet 0.952, ES-MCCFR 10^4 **0.516**: **fails**
  (ES-MCCFR's failure was predicted from the pilots, call's was not). Reported: ES-MCCFR 10^6
  0.167. **The manager's decision** (PREREG section 1 left it to the manager; recorded 19 Dec
  2026): this reading counts as the S0.2 gate's, so ABR6 does not join the exploiter condition at
  S1b's gate (ROADMAP section 3) until a registered fix passes the same check. Mark 3's paid
  ranking check, question 36 and wide-T or wide-H wait until then. The fix: the entry "S0.2
  ABR6's fix" below, `runs/s0/abr6/PREREG_FIX.md`.
- **Why** (exploratory, `tools/abr6/diagnose.py`, exact walks): nearly all the remaining regret
  is on the second round. Against always-call all three seeds end on the same deterministic
  policy, which never raises a jack or queen that pairs the board (raise worth 10 chips, check 2);
  that alone is the whole shortfall. Against ES-MCCFR the largest regrets are folds with the board
  paired on lines the learner's policy rarely plays. Candidate fixes, none registered or run: an
  off-policy correction so explored actions are learned from, an entropy floor, longer runs.
- **Lab ranking check** (lab `six-lean` files at 1M and 16M iterations, trained here): BR6 221.4
  ± 4.3 and 36.1 ± 2.0 bb/100; **ABR6-wide-T 744.8 ± 5.7 and 437.2 ± 3.9, D +307.6 ± 5.8 paired
  (z +52.6): ranks as BR6, pass**. ABR6-menu 286.2 and 226.6 (z +13.6, ranks as BR6); LBR6-wide-T
  390.9 and 330.7 (z +3.5, ranks as BR6); LBR6 fcpa6 43.7 and 55.8 (z -3.9, reverses, as on the
  earlier lab files). Every ABR6 training curve still rose at the end, so its values are floors.
  A6 minus all-in equity +4.7 to +6.9 in ABR6's four matches (the pilot: -13.8 ± 6.0); all-in
  equity decides, A6 flagged, not investigated.
- **Deliberate stop**: one Leduc run stopped with SIGTERM after its fourth checkpoint and resumed
  at the same decision (`interrupted.json`); a test checks resume bit for bit.
- **Mark 3's ranking check, sized, not launched**: ABR6-wide-T on the 16M and 1,024M files, two
  seeds each, 2^26 decisions; ABR6-menu reported; LBR6 beside it; BR6's 115.7 and 6.1 reused.
  About 17 core-hours (14 to 26), a 16-core Spot machine for about 2.7 hours, about $1.60 ($1.45
  to $2.10), cap $4; at 2^25 decisions $1.10 to $1.45 within 3 hours. First: ROADMAP question 36
  (paid neural training before N3), wide-T or wide-H for it (the S0.2 row against section 2.6),
  and a cloud job with its dry run.
- **Tests** (CI): 10 Rust (`engine/crates/abr6/tests/env.rs`: no hidden card in the features,
  arena and table read alike, legal grids, the held-out grid refused, repeat and resume, every
  seat, the menu grid, the policy file, exact values against a caller and a folder); 11 Python
  (`tools/abr6/tests`: strategies and references, the Leduc environment's payoffs, GAE, the
  table's resume, the held-out grid refused, the engine's forward pass against PyTorch's, the
  learner against always-call, a stopped and resumed run bit for bit, a table run's policies
  read by the engine); the bindings' stubs test extended to `TableEnv`.
- **Cost**: $0. Counted runs 2 hours 18 minutes on 4 cores (about 9 core-hours: table training
  3.4, Leduc 3.3, matches, LBR6 and BR6 the rest); lab files and pilots about 3 more.

## N0: a sampling or update method for 3-player Leduc, developed at $0 (18 and 19 Dec 2026)

A $0 worker session in its container (4 cores), after Addendum 7. Its brief: develop a sampling
or update method for arm (a) that lets 3-player Leduc's rarely reached information sets learn
at the frequent sets' pace with unbiased beliefs, check it with the exact tools, and register
and gate a candidate that works (Addendum 8); otherwise write up what was tried. Development
seeds: `n0-fix-development` 1,304,510 to 1,304,524, never read as results. Results:
`runs/n0/RESULTS.md`, "A sampling or update method for 3-player Leduc"; code options in
`tools/n0` (off by default), scripts, flows and logs in `runs/n0/sampling/`.

In plain words: no method reached the target, so nothing was registered or gated and N0 stays
at three games of four. Exact calculations confirm the cause Addendum 7 found and show what
would fix it: sampled self-play moves each situation at the rate it comes up, and that alone
makes a trained policy more exploitable, while moving every situation at the same pace takes
it to the floor. Getting that even pace from samples failed twice over: the rare situations'
values cannot be learned well from their few samples (a learned critic's errors there are a
third to a half of the signal), and even with exact values supplied, refitting the network
evenly was slow or unstable. Reweighting samples cannot help under a fixed learning budget.
Exploring with the explored play corrected back to the policy lowers the average up to L (at
3%, 0.151, the same as Addendum 7's biased run, so its bias was not what helped), but the
drift returns after L in all three runs read there, and they end 2.7 to 3.1 times the target.
Kevin had already read N0 at three of four games and moved on to N1 (18 Dec 2026), to be
rerun only if this fix changed arm (a) for two-player games; it did not, so no rerun is
needed. Whether to try a different kind of learner on 3-player Leduc is Kevin's call.

- **Question**: is there a sampling or update method for arm (a) under which 3-player Leduc's
  rarely reached sets learn at the frequent sets' pace with unbiased beliefs, so that the
  linear average reaches 0.0688?
- **Built** (`tools/n0`, every option off by default; the registered configurations, states
  and readings unchanged, tested; 46 tests pass): per-set weights of the policy terms by
  visit rate (`set_weight`, `count_floor`); exploration with every seat playing (1 - ε) π + ε
  uniform, its beliefs corrected per set and its action values by the ratios of the action
  and every later one (`explore`; checked against the exact walk on 3-player Kuhn: mean |z|
  0.40 against 11 uncorrected); and a critic form (`update: "critic"`): an action-value network
  trained on the samples, and the policy network fitted each update, on sets drawn uniformly,
  to MMD's closed-form step, which moves every set at the same pace.
- **Exact flows** (`sampling/flow.py`; no sampling, no network; from a development run's policy
  at 0.47L, exploitability 0.409, at its τ 0.287, floor 0.122): sampled self-play's expected
  dynamics rise to 0.417 with seat 1's gain rising from 0.563 to 0.607, the drift of the runs;
  the same with every set at the same pace falls to 0.146 by time 2 and to the floor by time
  34. Set weights (ν^-0.5 to ν^-1), caps on the visit rate (10^-2, 10^-3) and corrected
  exploration only slow the dynamics under a fixed budget; seat 1 still rises (0.565 to 0.582).
  The kind of exploration Addendum 7's E1 used raises exploitability in expectation (0.424 at
  3%, 0.444 at 10%).
- **Development runs** (3-player Leduc, last iterate / linear average; plain D1 at L 0.27 to
  0.42 / 0.187 to 0.215, at 1.5L 0.40 to 0.49 / 0.233 to 0.283):
  - set weights (S1, S2, X2): worse than D1 at the same point (S1 0.454 / 0.264 at 0.44L, D1
    0.197 to 0.299 / 0.240 to 0.250);
  - corrected exploration: at 10% (X1), 0.229 / 0.191 at L and 0.280 / 0.179 at 1.5L on
    1,304,512, then rising slowly to 0.281 / 0.187 at 2L; on 1,304,523, 0.332 / 0.191 at L,
    rising to 0.391 / 0.216 at 1.5L. At 3% (X4, E1's rate without its bias), 0.249 / 0.151 at
    L (E1 0.164 / 0.149), rising to 0.400 / 0.196 at 1.5L (E1 0.124). At 30% (X3), slower
    from the start;
  - the critic form (C1 to C3): worse from the start (C1 0.641 / 0.450 at L / 2; C3 diverged);
    the critic's advantage errors 0.010 at frequent sets but 0.054 to 0.102 at the 25,112 sets
    visited less than once in 1,000 episodes, where true advantages average 0.12 to 0.29;
  - exact values in place of the critic (O1 to O4, diagnostics, not methods): steady but slow
    (O1 0.394 at 0.56L), unstable when sped up (O3 0.33 then 0.62), noisy at a constant
    learning rate (O4 0.37 to 0.45); per-set sample means of the corrected returns (T1) worse
    (0.76 at 0.31L).
- **Conclusion**: an even pace is what the exact dynamics need; the samples cannot supply rare
  sets' values well enough, and reweighting cannot supply the pace. No candidate, so no
  Addendum 8 and no gate run; nothing completed is rescored.
- **N1**: Kevin's decision of 18 Dec 2026 (N0 read at three of four games; N1 rerun if this
  fix changed arm (a) for two-player games) holds: arm (a) is unchanged, so no rerun.
- **Decision that is Kevin's**: whether to pursue a different learner for this game (a
  per-set value estimator for arm (a), or arm (c)'s counterfactual-value learners, whose regret
  matching changes a rare set's play as fast as a frequent one's once its regrets are
  estimated).
- **Cost**: $0. Development training 18.0 core-hours on 15 runs; exact flows about 5; tests,
  checks and smoke runs about 0.5: about 23.5 core-hours in all.

## S1b limps: remedies at lab scale, at $0 (18 Dec 2026)

The manager's follow-up to the limped-pot diagnosis: is there a limp rule, or a play-time remedy,
that keeps the strength limps give while removing the extra exploitability in limped multiway
pots? Not a gate: nothing promotes, stops or changes an agent, B0, a gate or a rule. The held-out
tables were not used.

Files: `runs/s1b/blueprint2/limp_remedies/`. Its `README.md` has every table; `PREREG.md` was
committed before any run. Seeds: `s1b-limp-remedies` in `seeds.json`, 1,316,061 to
1,316,100. Everything ran in one cloud session's container (4 cores, 15 GB): **$0**.

**Arms**, on the diagnosis's lab recipe (`six-lean`, 100bb, k10, 64M, two trainings an arm). The
size is the k200 tree's, in multiples of S's:

- **S, M, E**: the diagnosis's files, reused;
- **F**: anyone may limp, first in only (2.16);
- **L2**: the cutoff, the button and the small blind, two limpers at most (1.05);
- **L1**: the same seats, one limper (1.03);
- **M_nl**: M's file with its own limps removed at play time, through the new `no-own-limp:`
  opponent in `lbr6` (2.49);
- **Ms**: M_1's file with depth-limited search, S_fix's options from the multiway fix.

**Readings**:

- strength at the seven tuning tables, against S of the same seed (`limp_tables.py`, 12,006
  hands a table, replayed 6 times);
- LBR6-fcpa6 by line, on the diagnosis's 100,000 deals;
- self-play counts;
- LBR6-wide-T against M_nl_1 and, added after L2's fcpa6 figures, L2_1.

A determinism check first: the rebuilt lbr6 reproduced the diagnosis's S_1 rows exactly.

**Results**, pooled over two seeds, bb/100. Strength is Y minus S at the tables. Exploitability
is LBR6-fcpa6 against Y minus against S: the total, and the part from flops of three or more
players.

| Arm | Strength | Exploitability, total | 3+ | Size |
| --- | ---: | ---: | ---: | ---: |
| M | −0.00 ± 1.28 | +7.51 ± 1.00 | +7.25 ± 0.58 | 2.49 |
| E | +1.76 ± 1.26 | +6.75 ± 1.00 | +7.43 ± 0.57 | 7.32 |
| F | −0.32 ± 1.25 | +59.67 ± 1.38 | +60.96 ± 1.12 | 2.16 |
| L2 | −1.30 ± 1.21 | +3.52 ± 0.97 | +3.23 ± 0.53 | 1.05 |
| L1 | −0.39 ± 1.21 | +23.49 ± 1.13 | +24.17 ± 0.80 | 1.03 |
| M_nl | −2.61 ± 1.25 | +3.27 ± 0.96 | +2.35 ± 0.52 | 2.49 |

**The pre-registered readings**, as written:

- **R1: M does not beat S at lab scale** (z 0.0), nor E (z 1.4). The lab does not reproduce the
  full-scale strength (L4096 against Mark 3, +4.61 ± 0.45), so "keeps M's strength" means only
  "not measurably worse than M".
- **L2 answers the question at lab scale.**
  - Its 3+ figure is 0.45 times M's: L2 minus M is −4.02 ± 0.59, z −6.8.
  - It is not measurably weaker than M at the tables: −1.30 ± 1.37, z −0.95.
  - wide-T, added and read on seed 1 only, finds no large hole: +4.59 ± 3.92 over S in 3+
    flops, against M's +7.76 ± 4.31.
- **F and L1 do not.** They leave the limp behind a limp off their trees. A blueprint reads that
  over-limp as the raise above the limp, and LBR6, whose preflop calls behind the limp, wins
  about 40 to 54 bb a hand in those pots. A seat split added after F_1's figure shows it. This is
  the failure S1a recorded for F; the tables do not show it.
- **M_nl does not.** Its fcpa6 figure is low by construction, and it loses −2.60 ± 0.61 to M at
  the tables (z −4.2).
- **The search arm was not run, by the rule.** Its 10-deal pilot on four cores had not finished
  after 7,168 s, at least 717 s a deal, so at most 30 deals fit in six hours against the 200
  needed. LBR6 asks the searching opponent for its strategy over a range, and with the fix's
  focused solves that is one multiway solve per hand asked (about 1,000 per searched multiway
  decision). The multiway fix's `DESIGN.md`, section 4, foresaw this; the pre-registration missed
  it.

**Options for Kevin** (the README's last section):

1. **Keep M.** Its full-scale strength is measured; it costs the limped multiway excess and 2.49
   times S's tree.
2. **L2 for the next blueprint.** It removes more than half the excess at 1.05 times S's tree.
   Whether it keeps M's full-scale strength is unknown here and needs a paid run at a scale where
   M beats S.
3. **F or L1 only with a new reading for the limps they leave off.** None is built.
4. **M_nl is not an option.**
5. **Search on M's file is untested.** Reading it needs a cheaper exploiter for search agents or a
   paid reading.

Kevin's two open decisions from the diagnosis stay his.

**Timings**:

- Training: 15.0 hours wall for six runs, sharing four cores with the readings; peak 3.9 GB.
- Readings: tables 4.1 hours, fcpa6 1.1, wide-T 0.9, M_1's leaf tables 0.7; the two search
  pilots about 3.3, neither finished.
- One container restart, at about 23:41 UTC. It stopped the first search pilot, which had run
  its 10 deals on one core for 77 minutes without finishing; the pilot was rerun on four cores.

**Spend**: $0; nothing is added to the project's spend.

## AIVAT's faster showdown tables applied, the same output to the bit (18 Dec 2026, $0)

- **In plain words**: Kevin approved (18 Dec 2026) replacing the frozen `aivat.rs` with the
  bit-identical speed-up proposed in "Faster matches" above (`runs/speed/README.md`, section 5).
  It is applied (PR #296), every figure is again shown the same to the bit, and an AIVAT match on
  the lab blueprints is 1.75 (S) and 1.61 (M) times faster. The variance validation carries over;
  new pre-registrations cite the new hash.
- **What changed**: `engine/crates/arena/src/aivat.rs` only, its code exactly
  `runs/speed/aivat_lazy_groups.diff`'s (comments, whitespace and a test module's name aside,
  `runs/speed/applied/same_code.py`). sha256 `aad5ab6d...8c63` became
  `bb41ce68744361ec365f6aef8dad690c0c51482a1aae1635b5112805aff46d72`; `luck.rs` unchanged
  (`3f2d9f63...f715`). No B0, gate or rule changed; no seeds used.
- **Identity, main's file against the new one** (`runs/speed/applied/`): `cargo test --release`
  in `engine/` 1,084 passed on main's file, 1,085 on the new one (the tie-share check added),
  none failed, the pinned AIVAT-on hashes the same; the lab blueprints S and M retrained with
  the limps commands, and the timing lineup's 100,000-deal AIVAT-on reports (six an arm) equal
  in all 129 figures, every hand's AIVAT score and corrections (600,000 hands an arm) with the
  same sha256; two six-max bot matches equal; 43,639 shares from three-, five- or six-way ties
  equal to the old loop's to the bit.
- **Timing** (the same deals, 4 threads, two repeats each, alternating): S 32.3 s to 18.5 s,
  M 36.8 s to 22.9 s. Six-max bots on one thread: 5.1 times faster (`tag`), 1.4 (`mixed`).
- **Records**: `runs/variance/README.md` section 4 and `ROADMAP.md` S0.1 "AIVAT approved", an
  addendum each. The only pre-registration citing the old hash is `runs/variance/limps/PREREG.md`
  (completed 18 Dec 2026); it and its files stay unchanged, and `app/tests/test_aivat_limps.py`
  passes untouched.
- **Cost**: $0, a cloud session's container (4 cores): about 1.4 hours (both test suites
  53 minutes, training 22, matches 7).

## S0.2 ABR6's fix: learning from the exploring moves passes the Leduc check (19 Dec 2026, $0)

A $0 worker session in its container (4 cores), after the manager decided that ABR6's failed
Leduc reading (the entry "S0.2 ABR6" above) is the S0.2 gate's. Pre-registration:
`runs/s0/abr6/PREREG_FIX.md`, committed (2d7993d) before any counted run, after a screen on
development seeds. Seeds: from `s0-2-abr6-correctness` (development 1,300,562 to 1,300,567;
counted 1,300,591 to 1,300,598). Results: `runs/s0/abr6/README.md`, "The fix"; `results-fix/`.

In plain words: the original learner gave up early on moves that looked bad, such as raising a
jack that pairs the board, and its exploring moves never taught it otherwise because they were
left out of its learning. The fix learns from them: an exploring move that did better than
expected is learned at full weight early in the run, and that extra weight falls to nothing by
its end. On fresh seeds it now reaches 89% to 99.8% of the exact best response on all five
strategies, against a bar of 80%, so the check passes. It still ranks the lab files as BR6
does, and at six-max it finds about what the original learner finds.

- **Method** (PREREG_FIX section 2): L3 = L2 plus the exploring decision in the policy's clipped
  surrogate, with weight w = clip(pi_old(a) / mu(a), f, 1) when its normalized advantage is
  above 0 and min(pi_old(a) / mu(a), 1) when not, the floor f falling from 1 to 0 over the run.
  The exploring decision stays out of the value loss, the entropy term and the normalization;
  the on-policy part is L2's. T3 is the same at the table. Code: `tools/abr6` (`Config`
  options, `train.fix_losses`, `fix.py`); with the options off, L2 and T2 run bit for bit as
  before.
- **Screen** (never counted; 2^22 decisions unless said; call, pilot ES-MCCFR 10^4, pilot
  Dirichlet):
  - L2: 0.775, 0.482 and 0.902.
  - The unbiased truncated importance weight: 0.750, 0.476 and 0.904. An abandoned action's
    gradient vanishes, and the weight with it.
  - Weight 1 on both signs: 0.909, 0.308 and NaN. Worse actions' logits are driven down without
    end.
  - Entropy floors 0.01 and 0.03: no change.
  - Floor 1 above 0 only: 0.950, 0.582 (greedy 0.736) and 0.876. The sampled policy stays soft.
  - Annealed to 0 (L3): 0.996, 0.547 and 0.903; at 2^24 against pilot ES-MCCFR, 0.883 against
    L2's 0.535.
  - On the five counted strategies with development seeds, before the pre-registration: 0.993,
    0.998, 0.964, 0.976, and 0.884 and 0.895.
  - Arm 3 (longer runs) was not needed.
- **Counted Leduc check** (PREREG section 5's rule, unchanged; the same five strategies,
  regenerated bit for bit; seeds 1,300,591 to 1,300,593; 2^24 decisions): uniform **0.994**,
  call **0.998**, raise **0.964**, dirichlet **0.975**, es-mccfr **0.890**: **passes**.
  - Reported: es-mccfr-1e6 0.172 (was 0.167).
  - The diagnosis: against always-call the immediate regret fell from 3.43 to under 0.02, and a
    card pairing the board is now raised. Against es-mccfr it fell from about 10.5 to 1.8.
  - ES-MCCFR's curves were still rising at the end.
  - 3.2 CPU hours for the 16 runs.
- **Lab ranking rerun** (new lab files by the same recipe, sha256s in PREREG_FIX):
  - BR6 224.2 ± 4.4 and 37.6 ± 2.1 bb/100.
  - **ABR6-wide-T (T3) 740.8 ± 5.8 and 427.6 ± 3.7, D +313.2 ± 5.9 (z +53.2): ranks as BR6,
    passes.**
  - T2 beside it: D +292.9 ± 5.7. T3 - T2 paired by deal: +11.6 ± 3.3 bb/100 (1M) and
    -8.7 ± 2.5 (16M); greedy +28.8 ± 3.3 and +1.3 ± 2.5. About even at the table.
  - ABR6-menu (T3): D +52.5 ± 4.4. LBR6-wide-T: D +77.3 ± 17.4. LBR6 fcpa6 reverses again
    (-10.7 ± 3.2).
  - Every training curve still rose at the end.
  - A6 minus all-in equity within 1.4 SE of 0 in all twelve ABR6 matches.
- **What follows.** By the manager's decision ABR6's Leduc condition is met with the fix, and
  T3 is ABR6's table learner. Mark 3's paid ranking check (the condition's other half),
  question 36 and wide-T or wide-H are for Kevin and the manager; T3 trains at T2's speed, so
  the README's sizing holds.
- **Tests** (CI, `tools/abr6/tests`, now 14 tests in 20 cases):
  - the fix is off in L2 and T2, and its schedules;
  - the fix's loss on on-policy decisions is N0's;
  - the explored weight in five cases;
  - a run with the fix stopped and resumed bit for bit;
  - the fixed learner raises a pair against always-call (0.99 where L2 reaches 0.74).
- **Cost**: $0.
  - The counted runs: 3 hours 11 minutes on 4 cores (Leduc 3.2 CPU hours; lab training 5.3,
    its matches, LBR6 and BR6 about 1.5).
  - The screen and the table pilot: about 3.4 CPU hours.
  - The lab files: 11 minutes.

## S1b limp review, design lane: the Mark 3 fallback, the full-scale design, the budget (19 Dec 2026, $0)

Items 7, 8 (draft) and 9 of the limp review Kevin asked for on 19 Dec; item 10 (the synthesis)
waits for the other lanes. `runs/s1b/limp_review/design/` (`PREREG.md` first, then
`FALLBACK.md`, `BENCH.md`, `DESIGN_DRAFT.md`, `ALTERNATIVES.md`). One container, no cloud spend,
nothing launched, no gate or rule changed. Seeds `s1b-limp-review-design`, 1,316,321 to 1,316,360.

- **Item 7, the fallback** (re-using published figures; `fallback.py`):
  - Mark 3's 2,048M is still "a candidate pending a repeat". The repeat is the cheapest stronger
    fallback by far: $0.3 to $0.6 (cap $2), pass probability about 0.7 at A0's 60,000 hands a
    table, about 0.9 at 120,000. Planned for Kevin, not launched.
  - 4,096M failing wide-T while 2,048M passed is mostly evaluation noise: the paired gap is
    +5.98 with an SE of 4.5 to 6.6 (z +0.9 to +1.3); with equal true excess, a split like this
    happens about 43% of the time. Under it, probably a real drift of off-menu exploitability with
    training (the lab control +8 a doubling early, A0 fits about +5; fcpa6 flat). Training
    variance cannot separate two files of one run. At 6,000 deals a file with a true excess of 10
    passes wide-T with P about 0.33.
- **Item 8, the benchmark** (pre-registered, read once): two k10 dense arms (S, L2) trained
  together on 2 threads each against alone on 4: efficiency 1.046 and 1.072, **no measurable
  difference** (band ±5%); makespan 0.97; oversubscribed 0.945 to 0.965. Memory adds (nothing
  shared). rho(L2) 1.13 to 1.22 at lab, about 1.09 at full scale by Route L's shrink. Phase 2's
  first start failed after training (the copy deleted the file the trainer compares with); fixed
  and rerun before any reading.
- **Item 8, the draft design**: fresh S and L2 (and a remedy arm if item 5 finds one) at k200,
  dense, unpruned, identical but for limps, interleaved stage by stage on one c4a-highcpu-64,
  read at 1,024M, 2,048M and 4,096M on the same decks, Route L's files as the M reference;
  futility-only interim stops; one seed each, a second only if the gap is ambiguous. Cost:
  $1.6 minimum, about $23 expected ($38.5 with the winner on to 16,384M), $62 maximum ($84 with a
  remedy arm); suggested caps $45 and $25.
- **Item 9**: limps mostly expose weak multiway play; search would keep their strength but can't
  be measured by today's exploiters. Best buys in order: the 2,048M repeat; a full-scale split of
  Route L's +4.61 by seat and line from x4's files (says whether L2 can keep it); more exploiter
  deals (Kevin's 6,000-deal setting); then the S against L2 run.
- **The x4 split's script** (`x4_split.py`, rules fixed in `PREREG.md` amendment 2): replays each
  x4 hand exactly as the run played it, finds where L4096 and Mark 3 part and who limped, checks
  both recorded results hand by hand, and splits the +4.61 into what L2's tree keeps and what it
  loses. Tested on synthetic rows, a compare.py round trip, and 240 hands of two lab files (every
  hand reproduced; figures not read). Not run: the Mac doesn't have the disk (item 10).
- **For Kevin**: the repeat (cap $2); more exploiter deals at 4,096M; the full-scale caps once
  the other lanes report.
- **Outcome of item 7's forecast (22 Dec)**: the 2,048M repeat failed (+0.79 ± 0.33, z 2.40,
  #307). The forecast took the first reading, read because it had cleared a bar, as the truth.
- **Item 10, the synthesis, as a draft (23 Dec)** (`SYNTHESIS.md`, arithmetic `synthesis.py`):
  one plain page for Kevin, then the evidence, against S1b's base candidate, Mark 3's 4,096M
  (#311). Item 5, the remedies screen (#302), is folded in.
  - **Recommendation**: nothing is trained or bought now. The candidate is M with the pot-size
    multiway raise (MW), or with both fixes (MWI); L2 with the raise (L2W) is the cheap fallback.
    One arm, judged against 4,096M, only after the remedies' next rung (`RUNG.md`, parts A and B).
    Which tree each outcome picks (MWI, MW, L2W, SW or S) is written in section 9.1 before any part
    was read.
  - **Open after the screen**: the repair was tested against the one raise size it was taught; a
    second hole in limp-raised pots (wide-T, after the fact, one seed) that MW doesn't touch; no
    limping arm beats S in strength at 64M.
  - **Price to 4,096M**, from sizes counted at 200 buckets and the screen's visits an iteration:
    MWI $17.4 central, $23.7 slow; MW $18.8, $25.6; L2W $10.3, $13.9. At most, with the continuation
    to 16,384M, $65.7, $69.6 and $37.5. **Corrected**: the draft before this said $12.0 for MW, on a
    machine too small to save its file (about 181 GB).
  - **All four conditions**, if half of x4 is kept / three quarters or more: MW and MWI 0.64 / 0.70,
    L2W 0.77 / 0.84. MWI's fcpa6 is taken as MW's until it is read.
  - **L4096 as it is** ($0.67 to $1.40, all four 0.24): not now, by the rule written before the
    screen, since a repair that needs training was found. It returns only if the repair fails.
  - **The router** (4,096M, with L4096 after an opponent's limp): $0.68 to $1.44, about 0.6 on
    strength. fcpa6 and wide-T never limp first, so today's exploiter condition would pass it
    without testing it. Proposed beside it, not adopted: fcpa6 with L4096's own preflop, 100,000
    deals, De + 1.96 SE < 5. Not recommended now.
  - **The x4 split** can't run on the Mac (disk): $0.38 to $0.56 as an add-on to a paid reading.
  - **Corrected from the first draft**: L4096's fcpa6 chance (0.07 took one reading as exact; now
    0.33); "long files of every kind fail wide-T about half the time" (4,096M's fresh +0.78 ± 3.52
    doesn't support it, nor item 7's drift of about +5 a doubling).
  - Gaps: the rung, item 1 (#297) at 512M and the split, each with what its outcomes would change.
    `fallback.py` now uses item 6's final fcpa6 tau (1.16).
- **Spend**: $0.

## S1b limp review, items 2 and 3: the mechanism and the excluded limp lines (19 to 22 Dec 2026, $0)

Kevin's independent review of the S1b limp decision, items 2 (does L2 fix the limped multiway
weakness or only avoid it?) and 3 (every limp line a tree leaves out, for S, M and L2). Not a
gate: nothing promotes, stops or changes an agent, B0, a gate or a rule. The held-out tables
were not used.

Files: `runs/s1b/limp_review/mechanism/`. Its `README.md` has every table; `PREREG.md` was pushed
before any reading (amended once before any reading to name the read rules). Seeds:
`s1b-limp-review-mechanism` in `seeds.json`, 1,316,161 to 1,316,200 (a dry test before
registration also used 1,316,201 to 1,316,205, never read; disclosed in the README). Two new
trainings an arm at lab scale (S_3, M_3, L2_3, then S_4, M_4, L2_4; k10, 64M), the diagnosis's and
the remedies' reports for seeds 1 and 2. Everything ran in one cloud session's container: **$0**.
On 22 Dec `potbet6` was registered (`PREREG.md`, section 9) before it was played, to split the
exploiter's pot-size first bet from its pot-size raise.

New tools: `force:LINE:SPEC` in `lbr6` (a seat that takes a given limp line with every hand,
`src/force.rs`), the `play6`, `fca6`, `menu6` and `potbet6` settings, `--row-detail` (hole cards and the
preflop moves in the line rows), and `examples/translation_audit.rs` (walks preflop sequences
through a tree and compares the abstract hand with the real one).

**Results** (seed 3, then seed 4, where both are given).

- **L2 avoids, it doesn't fix (H1 holds).** In `limped` pots with three or more at the flop, the
  exploiter's gain a hand against L2 is no smaller than against M: in the big blind +2.03 ± 0.11
  against +1.82 ± 0.08 bb a hand, four seeds pooled. L2 reaches those pots in 3.7 and 4.0% of LBR6's
  hands, M in 9.2 and 9.3%; the frequency accounts for all of M's extra excess there.
- **The loss per hand is mostly one size: the pot-size raise.** Held to the multiway menu's own
  sizes, LBR6 keeps 0.29 and 0.34 (L2), 0.42 and 0.47 (M) of its `limped` 3+ edge (H2 holds for L2
  on seed 3 only). `potbet6`, both replicates pooled, `limped` 3+: the pot-size raise is worth
  +3.99 ± 0.31 (M) and +1.92 ± 0.21 (L2) bb/100, the pot-size first bet +0.01 ± 0.23 and +0.25 ± 0.15.
  By the registered rule the raise carries the edge for both. This shows sensitivity to the
  attacker's sizes; whether a pot-size raise on our own menu repairs it takes a training run.
- **Translation costs in heads-up limp-raised pots.** An isolation raise of 3.3 to 3.7bb is read as
  2.5bb; those hands carry +4.58 and +5.62 (M), +2.31 and +2.31 (L2) bb/100. Playing the arm's own
  preflop, LBR6 gains more (M 2.2 and 1.9 times, L2 4.1 and 1.4): the errors are postflop, in the
  agent's own limped pots.
- **Excluded lines.** S's reading of other players' limps as opens costs at most 1.65 bb per
  occurrence, close to M's on-tree play of the same spots, and almost never leaves its tree. L2's
  one tree gap (the small blind completing behind CO and button limps) costs 31 ± 5 and 28 ± 4 bb
  per occurrence taken with every hand, in 0.17 and 0.21% of LBR6's hands (registered worst case
  +2.07 ± 0.57 and +2.35 ± 0.61 bb/100). 8bb isolation raises over the agent's own limp gain LBR6
  +19.9 and +16.4 (M), +12.6 and +14.0 (L2) bb/100 (on the tree, resized). No line is material at the
  tuning tables, and none is catastrophic by the registered measure (H3 not supported as
  registered).
- **No translation bug** in any tree: every exact reading of the 255 catalogued and about 45,000
  observed sequences keeps players, seat to act, pot, contributions and stacks equal to the real
  game.
- Deeper stacks enlarge the limped multiway excess (200bb: L2 +5.17 and +5.62, M +10.73 and +13.00
  bb/100, against +2.49 and +3.72, +8.42 and +6.50 at 100bb on the same deals).
- L2's overall excess over S moves between trainings (+1.80 ± 1.36, +4.41 ± 1.38); M's doesn't show it
  (+7.09 ± 1.42, +7.52 ± 1.43).

Lab scale only. The second replicates' readings stopped three times (a usage limit and two
container restarts) and resumed at the first step without a report (README, section 9).

## S1b limp review, items 4 and 6: the LBR6 audit and the gate's power (19 to 22 Dec 2026, $0)

`docs/research/runs/s1b/limp_review/lbr6_power/` (PREREG.md committed before any reading; seeds
1,316,201 to 1,316,240). Three new lab files (k10, 64M): S_a, M_a (limps from every seat), L2_a
(limits limps to CO, BTN, SB, two a pot). No gate, rule, B0 or LBR6 gate changed.

- **Item 4, verdict "both" for M_a and L2_a.** The fcpa6 excess over S is a real local weakness in
  limped flops of three or more (M_a +6.34 ± 0.40 of e1's +5.77 ± 1.43; L2_a +3.47 ± 0.29 of +4.89
  ± 1.38): twice as large when LBR6 plays the target's own preflop (e2 +11.45 ± 1.54, +7.42 ±
  1.48), found by fcpa-all and pooled wide-T in the same flops, unchanged with one limper among four
  S (R6), and LBR6's estimate errors (new `lbr6 --decision-rows`) are the same against S. As
  overall exploitability it is one-sided: fcpa6 plays the incumbent's preflop, and exploiters with
  their own preflop find S's preflop much weaker and M no more exploitable (wide-T -29.86 ± 6.60,
  ABR6 -10.33 ± 4.20); L2_a unresolved (wide-T -6.86 ± 6.33, ABR6 +7.85 ± 3.81).
- **Item 6.** The external review's four claims are correct on their own assumptions. With the
  repository's SDs and the training spread, a candidate as robust as the incumbent fails at least
  one exploiter condition with chance 0.49 at today's 20,000 / 6,000 deals; the whole gate passes
  a +2 bb/100 file with no robustness loss with chance 0.37 to 0.47. 100,000 fcpa6, 22,000 wide-T
  and 150,000 strength hands a table give 0.81 for about $0.99 of reading a gate (the design lane's
  choice; the grid's cheapest, 90,000 / 34,000 / 130,000, is 5 cents less). Sequential strength
  reads keep the power and cut the expected hands by about a quarter at +2.
- Cost: $0 (this container; about 4 hours of training and 11 hours of readings on 4 cores).

## Mark 3's 2,048M strength repeat: did not repeat (22 Dec 2026, about $0.30)

A0's pending repeat (`runs/s1b/blueprint2/a0r/PREREG.md`; Kevin, 22 Dec, cap $2). Mark 3's 2,048M file
against R+ (1,024M), seven tuning tables, 150,000 hands a table on fresh decks (seeds 1,316,441 to
1,316,447), read once by rule `a0r` on the machine. bb/100, 2,048M minus R+.

- **Result: +0.79 ± 0.33, z +2.40, under the 2.5 SE bar.** 2,048M did not repeat; **R+ stays the
  comparator**. A near miss is a miss: no extension and no second reading.
- By table, with A0's reading (17 Dec, 60,000 hands a table) beside it:

| Table | This repeat | A0's d2 |
| --- | --- | --- |
| mixed | +0.80 ± 0.75 | +0.67 ± 1.15 |
| stations | **+5.39 ± 1.60** | **+10.14 ± 2.37** |
| nits | -0.49 ± 0.31 | -0.21 ± 0.60 |
| tags | +0.23 ± 0.45 | +0.40 ± 0.66 |
| lags | -0.08 ± 0.67 | +2.15 ± 1.09 |
| maniacs | -0.83 ± 0.99 | -2.61 ± 1.61 |
| fish247 | +0.49 ± 0.64 | +1.61 ± 0.99 |
| **Pooled** | **+0.79 ± 0.33** | **+1.73 ± 0.51** |

- **Not a rule, noted:** nearly all of the pooled gain is one table, stations (+0.77 of +0.79 here); the
  other six add up to about nothing. A0's 4,096M readings lean the same way: stations +13.6 ± 2.9 and
  +10.5 ± 3.2, about 73% and 61% of their pooled gains. More training of this game shows mostly
  against bots that call too much.
- **Checks**: both files' sha256s are A0's; 4 of 3,040,031 decisions unreplayable; no preemption, no
  crash. One c4a-highcpu-64 Spot machine, about 12 minutes, **about $0.30** at the last report. The
  first launch command was cut off while uploading, before any machine existed. The machine is
  deleted; the records are in the bucket, and the reading is on Kevin's Mac (`~/s1b-bp2/a0r/`).

## Mark 3's 4,096M on fresh deals: passes, S1b's base candidate (23 Dec 2026, about $0.60)

`runs/s1b/blueprint2/m4r/PREREG.md` (Kevin, 22 Dec, cap $3): the 4,096M file against R+ (1,024M) at the
formal sizes of 22 Dec, on fresh deals, read once by the frozen reader's rule `final` on the machine.
bb/100, 4,096M minus R+; De is what the exploiter wins from 4,096M minus from R+.

| Condition | Value | Bar | Holds |
| --- | --- | --- | --- |
| y, seven tuning tables, 150,000 hands a table | **+1.93 ± 0.39** (z +4.96) | >= 2.5 SE | yes |
| y', the repeat on fresh decks | **+1.55 ± 0.39** (z +3.96) | >= 2.5 SE | yes |
| De fcpa6, 100,000 deals | **+0.00 ± 1.27** (bound 2.49) | < 10 | yes |
| De wide-T, 22,000 deals | **+0.78 ± 3.52** (bound 7.68) | < 20 | yes |

- **Result: 4,096M is S1b's base candidate**, in place of R+. Not a new agent: search on it needs
  its own leaf tables (the ones in the bucket were built on R+), and S1b's gate judges the agent.
- **A0's fail on 17 Dec stands as read** (wide-T +10.32 ± 6.59 at 6,000 deals). The fresh reading, 3.7
  times the deals, puts the excess near 0: no sign that this file is easier to exploit than R+ by
  either LBR6. Both play R+'s preflop or their own local one from one seat; they are lower bounds.
- By table:

| Table | y | y' | A0's d4, d4' (17 Dec, 60,000 hands) |
| --- | --- | --- | --- |
| mixed | +1.94 ± 0.89 | -0.44 ± 0.87 | -0.46, +0.59 |
| stations | **+10.64 ± 1.89** | **+10.30 ± 1.95** | +13.64, +10.48 |
| nits | +0.39 ± 0.38 | +1.16 ± 0.36 | +0.07, +1.15 |
| tags | +0.24 ± 0.54 | +0.04 ± 0.50 | +0.70, +0.55 |
| lags | -0.89 ± 0.76 | +0.19 ± 0.81 | +1.48, +1.95 |
| maniacs | -1.42 ± 1.16 | **-3.50 ± 1.12** | -1.51, -2.46 |
| fish247 | +2.64 ± 0.84 | +3.09 ± 0.78 | +4.65, +4.98 |

- **Not a rule, noted: where it gains.** Stations gives 79% and 95% of the two pooled gains; the other
  six average +0.48 and +0.09. The head-to-head reading is independent of that: one seat among
  five R+, +1.46 ± 0.17 (A0, 3M deals).
- **Not a rule, for Kevin: maniacs.** 4,096M is behind R+ there in all four readings, pooled -2.35 ± 0.68
  (z -3.4; the two fresh ones -2.50 ± 0.80, z -3.1). ROADMAP 2.7 sends a loss at z <= -2.5 on a reported
  board to Kevin before any promotion; it doesn't block. Picked out of seven tables after looking, so
  its size may be flattered. The cause is not known; the limp review's training-length lane (#297) reads
  the same tables at four training lengths, so it can show at $0 whether this comes with training.
- **Checks**: both files' sha256s as pinned; 15 of 6,146,627 decisions unreplayable; no preemption, no
  crash. One c4a-highcpu-64 Spot machine, 01:03 to 01:27 UTC, **about $0.60** at the last report; the
  machine and its disk are deleted. A first launch on 22 Dec was cut off while uploading, before any
  machine existed and before any hand. The reading is on Kevin's Mac (`~/s1b-bp2/m4r/`) and the records in
  the bucket.

## S1b, the searcher check on Mark 3: plan, dry run and free check (22 and 23 Dec 2026, $0)

Plan and prep only; nothing launched. `docs/research/runs/s1b/searcher_check/` (`PLAN.md`; since 23 Dec in
two ways, on Mark 3's 4,096M file or on R+ first, every cap proposed and not approved), tools `tools/s1b_sc/`, seeds
1,316,451 to 1,316,480. S_off (search in two-player pots only) is the baseline searcher, S_fix (the lab's
multiway fix) its challenger. S as judged gets no new reading.

- **Dry run** (1M-iteration lab file): 36 of 36 shards end to end; the judged run's code and today's give S
  the same values to the bit on 294 of 294 hands. `dry_run/README.md`.
- **Free check** (six-lean, k10, 64M), read once: 237 of 237 shards, no fallback, no illegal action.

| Reading, bb/100 | S_off | S_fix |
| --- | --- | --- |
| The seven tuning tables, minus R+ (560 decks) | +7.5 ± 6.7 | +17.8 ± 9.0 |
| One seat among five R+, minus R+ (500 deals) | +5.0 ± 11.5 | +7.3 ± 13.1 |
| De, LBR6-wide-T (120 deals) | -235 ± 68 | |
| De, LBR6-fcpa6 (200 deals) | -10 ± 31 | |

  S_fix minus S_off: +10.3 ± 6.7 at the tables, +2.3 ± 5.4 among copies. Too small to choose anything; it
  gave the plan its spreads and speeds. `free_check/README.md`.
- **The bucket probe** (`bucket_probe/`, 23 Dec, $0): does S_fix still train its model of the opponents with
  Mark 3's 200 buckets instead of the lab's 10? Bar, written first: more than half of the opponents' rows at 10
  or more regret updates. Passed. On Mark 3's menu 64% on the flop and 80% on the turn (10 buckets: 77% and
  89%); on the engine's small test spot 74% and 84%. S_fix stays in the plan, in the arena only.
- **The independent review** (`REVIEW.md`) said not ready, on eight findings. The largest: the rule let
  winnings from bots outweigh a loss among copies. All eight are answered in `PLAN.md`, "The four
  safeguards".
- **Replanned on the 4,096M file** (R4, S1b's base candidate since its formal test; 23 Dec, $0). Run 1 builds
  its leaf tables (central $7.64), run 2 plays the check on them ($18.26). Checks at $0: today's leaf builder
  and the judged run's write the same lab table (73,598,400 of 73,598,400 values); both
  jobs ran one after the other on lab files, 36 of 36 shards; the check between the runs catches a table with the
  seats swapped, which 1,680 hands of play don't show (+5.6 ± 11.2). `dry_run/README.md`.
- **The second review** (`REVIEW_2.md`, PR #312) said ready after named fixes, seven findings, no blocker. In answer to
  it (23 Dec, $0): the play is split in strength first and the exploiters only after a gain; strength on R+ first,
  whose tables exist until 12 Jan 2027, is planned beside the 4,096M file's own build; the build's machine keeps its disk;
  the check of its table reads all 16 lanes, stops on five bad starts in a row and compares the bucket tables. Average cost
  if S_off gains 3 from bots and nothing among copies: $19.86 all on the 4,096M file, $15.25 on R+ first. If
  search gains nothing: $16.10 and $8.26. Central costs: strength $8.39 or $8.12 on R+, exploiters $8.88, build $7.64.
  Checks at $0: on two sound lab tables every one of the 16 lanes passes the 99% bar (at most 3 of 1,000 starts at or
  below 0); all five damaged tables of the review now stop; the reader gives the judged +8.72 ± 1.23 and -14.63 ± 1.13 again
  from the archive; both ways ran end to end on lab files, 71 of 71 shards, and today's code repeated 14 of 14 small
  shards of S that the judged run's code had played.

## S1b limp review, item 5: the targeted remedies screen (19 to 24 Dec 2026, $0)

`docs/research/runs/s1b/limp_review/remedies_screen/` (PREREG.md committed before any reading; seeds
1,316,241 to 1,316,270; analysis run once, on 23 Dec). Lab scale (k10, 64M), two trainings an arm: S,
M, L2; MW, L2W and SW (M, L2 and S with a one-pot raise on the menu in pots of three or more); MI (M
with isolation raises that grow with the limpers). At play time: the router R (S, with M after an
opponent's limp) and `last-node`. X3 is LBR6-fcpa6's gain over S in flops of three or more, bb/100. No
gate, rule, B0 or LBR6 gate changed.

- **A multiway pot-size raise closes the hole by the registered rule, and it repairs.** X3: M +6.87 ±
  0.58, MW +2.10 ± 0.58 (minus M, z -7.6), L2 +3.78 ± 0.53, L2W +0.09 ± 0.55 (minus L2, z -6.5). After
  the fact: LBR6 reaches limped pots of three or more as often against MW as M and wins 0.42, not 0.77 bb
  a hand; +3.85 of M's +7.04 stays. Against SW, which has the raise too, MW is still +4.77 ± 0.60.
- **The leak is a general multiway one**: SW is 2.55 ± 0.95 less exploitable than S (z -2.7). Without
  its own bets and raises (`fc6`) LBR6 keeps 0.18 of M's X3.
- **MI fails the rule** (X3 +5.65 ± 0.55). After the fact, on one seed, it cuts a second hole the raise
  leaves alone: wide-T in limp-raised pots, M +56.1 ± 4.6, MW +58.8 ± 4.6, MI +22.3 ± 3.4 over S.
- **R passes as written**, but gives up our own limps, and fcpa6 and wide-T never limp first, so they
  read it as S. **`last-node` is worse** (+0.74 ± 0.17 for the exploiter).
- **Strength is not settled at 64M**: no arm differs from S (MW minus M -1.28 ± 1.39).
- **Missing size or misread size? Leans to misread** (`SPLIT.md`, read once on 23 Dec): with the misreading
  switched back on, MW loses about what M loses. Share of the repair from reading the raise right 0.85 ± 0.09 (95%
  0.66 to 1.03; known to be biased up).
- **Part A of the addendum (`RUNG.md`), read once on 23 Dec. Both fixes together (MWI) pass every rule**: X3
  +0.67 ± 0.56 (minus M, z -10.0), strength against M -1.22 ± 1.43, no wide-T flag, tree 3.15 times S's (MW
  3.94). MI's result repeats on seed 2 (-26.0 ± 3.6, z -7.2); MWI cuts the second hole by almost half, M +56.2 ±
  2.7 to +31.2 ± 2.1.
- **Whether the repair holds off its own size is not settled**: against wide-T, MW minus M in flops of three or
  more is -4.86 ± 2.55 (z -1.91, the bar was -2), all of it in raised pots. wide-T plays a limped pot of three
  or more in 0.8% of its hands, so it can't test the hole.
- **One raise size is a partial fix** (`OFFSIZE.md`, read once on 23 Dec). Against `off6` (fcpa6 with 0.5 and 2
  pots in place of one), limped pots of three or more: M +9.16 ± 0.35 (one pot: +7.04), MW +6.92, MWI +5.31. Share
  repaired: MW 0.24 (95% 0.17 to 0.32; 0.45 at one pot), **not settled, on the does-not-hold side**; MWI 0.42 (0.36
  to 0.48; 0.57), **holds**. After the fact, both play such a hand about a quarter better than M; MWI also meets
  fewer.
- **At those sizes MWI and L2W still pass the screen's rule, MW doesn't** (`OFFSIZE2.md`, read once on 23 Dec). X3
  over S: M +9.36 ± 0.63, MW +4.96 (0.53 of M's), MWI +2.52 ± 0.61 (0.27), L2 +4.39 (0.47), L2W +2.01 ± 0.59
  (0.21). **L2W's repair of limped pots does not hold** (0.10 of L2's loss, 95% -0.03 to 0.22; 0.42 at one pot). SW
  stays below S (total -2.44 ± 0.96).
- After the fact, a warning: the four trees with the multiway raise are 1.44 ± 0.68 weaker at the tables than
  the same trees without it (z -2.1, SE over decks only).
- **At 256M (part B of `RUNG.md`, read once on 24 Dec; one training an arm, 60,030 hands a table) MWI passes both
  rules: no loss of M's strength seen, and the hole stays closed.** Over S at the seven tuning tables: M +2.26 ± 0.71, MWI +2.30 ± 0.71 (minus M
  +0.04 ± 0.76), MW +1.48 ± 0.71, R +1.76 ± 0.47. **L2W (-0.28 ± 0.68) and SW (-0.37 ± 0.67) lose M's strength** (z -3.26
  and -3.34). MW minus SW +1.85 ± 0.78. X3: M +6.87 ± 0.74, MW +2.65 ± 0.77, MWI +0.26 ± 0.73, L2W -0.42 ± 0.71, SW
  -1.98 ± 0.65: "still closed" for all four. Limped pots of three or more didn't change with four times the
  training (M +6.47, then +6.51). The multiway raise's cost: MW minus M -0.78 ± 0.74.
- **A finer test sees MWI lose some of it.** The bigger tree's check (`big_tree/free_check/AT_256M.md`) played the same S,
  M and MWI files at ten weaker tables, 6 million hands each. Over S: M +2.25 ± 0.12, MWI +1.35 ± 0.12; at the exam's three
  kinds +2.78 ± 0.21 and +0.98 ± 0.20; against five pot raisers +11.7 ± 0.9 and +64.3 ± 0.9. **Its answer: the tables pass**, so its
  plan goes to the owner again. After the fact, MWI minus M is -0.91 ± 0.12 over the ten and -0.52 ± 0.15 at our seven, which our
  own test (+0.04 ± 0.76) was too coarse to see.
- Recommendation: MWI in the full-scale design. L2W is no longer an equal fallback. The other raise sizes and wide-T
  weren't read at 256M.
- Cost: $0 (this container).

## Neural ladder N1: heads-up short stacks, push-or-fold and 20bb pass (18 to 23 Dec 2026, $0)

`ROADMAP.md`, 5.2, arm (a) (N0's MMD self-play). Pre-registration `runs/n1/PREREG.md` with
Addenda 1 to 3, each committed before the runs it governs; results `runs/n1/RESULTS.md`; harness
`tools/n1`, `engine/crates/policynet`; seeds `gate-n1`, `n1-screen` and `n1-development` in
`seeds.json`. One 4-core container.

In plain words: a small network that learned only by playing itself plays push-or-fold almost
perfectly, and in the full 20bb heads-up game loses 4.8 bb/100 to the tabular reference, inside
the allowed 10, while an exploiter wins far less against it than against that reference. It is a
check that the method works on real cards, not a claim of strength.

- **Push-or-fold gates** (3 seeds a game, 2^25 decisions, bar: median exact exploitability of the
  late mixture at most 5 mbb a hand): 20bb 2.98, 3.23, 3.24, median 3.23, **pass**;
  10bb 1.91, 2.09, 1.78, median 1.91, **pass**. No flags.
- **Architecture screen** (HU20, 6 CPU hours a run, 2 seeds a form, 100,000 deals against the
  blueprint): feed-forward -7.06 ± 0.84 and -8.35 ± 0.85 (mean -7.71), transformer -11.00 ± 0.88
  and -7.81 ± 0.85 (mean -9.41). The feed-forward form goes to the gate. A screen, not a finding.
- **Exploiter pilot** (LBR against the blueprint twice): fcpa14 14.1 and 12.5, b56_14 137.4 and
  137.7 bb/100; Te 11.88 and 24.54.
- **HU20 gate** (3 seeds, feed-forward, 743 million decisions, 15.7 to 16.0 CPU hours each; bar:
  2 of 3 seeds pass both conditions, no instability flag): **3 of 3 pass, no flag: pass**.
  - Head to head, 200,000 hands duplicate, lower bound above -10 bb/100: -5.48 ± 0.80, -3.86 ± 0.79, -5.11 ± 0.82;
    lower bounds -7.05, -5.42, -6.72.
  - Exploiter, network less blueprint, paired: fcpa14 -11.3 ± 3.1, -10.6 ± 3.1, -19.9 ± 3.2;
    b56_14 -131.5 ± 7.9, -117.7 ± 7.7, -126.2 ± 7.9. In absolute terms LBR wins +1.6, +2.3, -7.0 (fcpa14)
    and +5.5, +19.2, +10.8 (b56_14) bb/100 against the networks, +12.9 and +136.9 against the
    blueprint. LBR is a lower limit on exploitability; no robustness claim rests on this.
- **Decision speed** (reported): p50 0.12 ms, p95 0.16, p99 0.17, worst 1.62, one thread, no time
  limit, 0 fallbacks.
- **Trend**: the loss to the blueprint fell from 59 bb/100 untrained to about 10 within the first
  sixteenth of training and to about 6 at the end (development matches). More compute still
  helps, slowly.
- **Not done**: the 10bb full game (HU10, the pre-registration's step 5, "only if time allows"),
  stopped in its development runs when the project was paused on 23 Dec 2026, nothing of it read;
  the roadmap's 300 core-hours a seed (16 used); an independent replication.
- **Parked** (23 Dec 2026): how to pick it up is in `runs/n1/PARKED.md`.
- **Events**: two container restarts, every run resumed from its saved state.
- **Cost**: $0, about 98 core-hours.

## L3: the free check under Amendment 1: FC-T, FC-E1 and FC-E2 no stop, stopped at FC-A (16 to 23 Dec 2026)

The L3 worker session, `runs/l3/PREREG_FC.md` Amendment 1 (Kevin, 16 Dec 2026: materiality's
n_eff counted through the class hierarchy, `n_eff_min` kept at 10) at $0 in the worker's
container (4 cores, 15.7 GB, a 13.4 GB memory limit), on `claude/l3-free-check` at `6c8a2a5e`
(main `dfbd21e0` with the change and its tests). Write-up: `runs/l3/RESULTS_FC.md`, "Under
Amendment 1"; results `runs/l3/fc/results/a1/`. Nothing promoted, tuned or certified; the
held-out tables untouched. **FC-A stopped the check on 23 Dec**: FC-A2, FC-M, FC-S and FC-K did not
run, and what follows is Kevin's decision.

- **Pilot** (16 Dec, 02:34 to 03:29 UTC): passed. S_pf's old rows equal the archive byte for
  byte on the new build (main's design B parts leave lab_n's play as it was); X frozen and empty
  equals S on the three hosts; sizes kept.
- **Development round** (03:30 to 09:50): no change. The book restricted 490 of X's 2,203
  commits (2 before the amendment); X mixed in 48.4% of the stations second halves; X's play
  differed from S's in 50 of 10,800 hands. X - S stations +1.1 ± 3.1, nits +0.03 ± 0.05,
  maniacs -1.0 ± 0.8 bb/100. No rule fired; `l3.json` frozen (sha256 `77f4b45d...`).
- **FC-T** (16 Dec 09:54 to 17 Dec 16:08; 62.9 CPU-hours): no stop. X - S at the seven training
  tables, 10,800 hands each: **+0.92 ± 0.33 bb/100 pooled** (42 sessions, z +2.68 under
  t(41)); stations +1.95 ± 1.73, fish247 +0.34 ± 0.45, nits +0.00 ± 0.02, tags -0.10 ± 0.06,
  lags +0.28 ± 0.16, maniacs +1.66 ± 1.15, mixed +2.32 ± 0.60 (lowest deck-unit z -0.80). X's
  play differed from S's in 479 of 75,600 hands; X - S by hands into the stream rises to +4.51 ±
  1.63 in hands 250 to 299. A stop condition on the training tables, not a strength claim.
- **Found in FC-T**: the change detector declared 45 changes on bots that keep one style (3.6%
  of 1,260 bot-streams of 300 hands, mostly lags and maniacs; the same rate in the development
  round). Read as reported, not as a stop: an eighth of its prior rate, and a declared change
  lowers what X risks (the ledger is kept). Kevin's decision, 17 Dec 2026: a finding, not a
  stop (the rate about eight times below the detector's design rate; a false alarm only makes
  X adjust less for a while). `PREREG_FC.md`.
- **FC-B** (17 Dec 16:08 to 19 Dec 01:59; 72.6 CPU-hours): reported. X - B0 and S - B0 at the
  seven training tables, 3,600 hands a table each, on the same deals: **X - B0 -11.45 ± 7.60,
  S - B0 -11.34 ± 7.48 bb/100 pooled** (14 sessions each); stations -69.9 and -69.3, fish247
  -26.9 and -25.4, nits +10.5 and +10.5, tags +10.5 and +10.5, lags -6.3 and -5.9, maniacs +5.4
  and +5.9, mixed -3.4 and -5.7. X - S on these deals -0.11 ± 0.50 (descriptive,
  `b_difference.py`). B0's edge at stations is its exploitation of the calling stations, as at
  full scale. Reported, never judged.
- **FC-E1** (19 Dec 01:59 to 11:29; 28.2 CPU-hours): no stop. LBR6-wide-T against a learning
  X minus against S_pf, 2,400 deals paired with S_pf's old rows: **Δ +0.69 ± 6.69 bb/100**
  (all-in equity; +50.67 against X, +49.98 against S_pf); the stop needs Δ + 1.96 SE ≥ 20, it
  is +13.8. X restricted 47.8% of its commits against LBR6 and mixed in 23.1% of its decisions
  in pots of two; no fallback or clock skip.
- **FC-E2** (19 Dec 11:29 to 23 Dec 05:52; 81.4 CPU-hours): no stop. LBR6-wide-T against X frozen with
  a bait book minus against S_pf, 1,200 deals an arm: (a) stations **-13.34 ± 7.62**, nits 0.00,
  maniacs **+0.75 ± 7.48** bb/100, the largest Δ + 1.96 SE +15.4 against a stop at 20; (b), safety off,
  reported: -4.26 ± 8.20, 0.00, -12.35 ± 13.41. The nits book restricted nothing, so its arms test
  nothing. (b) couldn't open the bait books at first (they record the safety-on constants); the
  runner now plays it on a copy that records none. Two gaps (the weekly usage limit, 20 to 22 Dec; a
  container restart, 23 Dec) cut off six shards, played again on the same seeds.
- **FC-A** (23 Dec 05:52 to 06:59; 3.0 CPU-hours): **stop**. X at one seat among five R (σ* itself), 1,215
  deals: the book restricted **24.9%** of X's commits, the bar 5%. X - S +1.09 ± 1.42 bb/100, no loss
  measured. The ledgers also credit R +14.2 ± 1.8 bb of gifts a stream, positive in all 18.
- **Why** (a diagnostic after the stop, $0, seeds 7 and 8): five bots playing σ* exactly, watched by X's
  model, have 24.1% of their decisions in material classes at 405 hands, and 26.5% with the model's
  floor taken out: noise passes the sign bar (P from 0.80), which n_eff hid before Amendment 1. The
  floor (0.02) is a second, slower bias: at 10,000 hands without forgetting the model puts σ* at
  aggression -0.34 ± 0.04 and size -0.56 ± 0.05, both -0.01 without the floor. A sign ramp of 0.95 to
  0.99 leaves 0.1% at 405 hands and keeps stations (89.3%) and nits (20.4%), at a cost at maniacs (34.3%
  to 10.2%); read on the same books, so a pointer, not a test. Options and a recommendation:
  `RESULTS_FC.md`, "The options after FC-A".
- **Runner**: a fish247 session needs about 6 GB (the runner had planned 4.5); the memory limit
  killed one, and the runner was restarted with 6.5 GB for it; the infrastructure restarted the
  container once in FC-T and twice in FC-B. Each time the stopped sessions played again from
  their first hand on the same seeds; nothing played changed. FC-B took 72.6 CPU-hours against
  the pilot's 16: compare.py's registered six plays replay the hands where the agents part
  ways, 23.3% of hands against B0 (0.6% between X and S), which the pilot (X against S) didn't
  time.

## L3: Amendment 2 written, not run; L3 paused by the owner (23 Dec 2026, $0)

After FC-A's stop. `docs/research/runs/l3/PARKED.md` says where L3 stands and how to pick it up;
`PREREG_FC.md`, "Amendment 2", has the numbers. Diagnostics only (seeds 7 to 9 and a replay of FC-A's
streams), no condition:

- *The gifts credited to R were part accounting error.* Of +14.24 ± 1.83 bb a stream, +4.22 ± 0.51 was credit that
  a player following the solve exactly would also have got, from the 2% floor on every action. Fixed in both
  solvers (`subgame::exploit::centre_gifts`), with tests at every floor. R's actions really cost it 46.66 ± 7.42
  in the reference solve's values. FC-T, FC-B, FC-E1, FC-E2 and FC-A were played before this fix.
- *A higher sign bar.* At 0.95 to 0.99 (0.80 to 0.95 in every run so far) σ*'s own play has 0.5% of its decisions in
  material classes, against 20.4%; stations 91.0% as before, nits 19.4% (20.0%), maniacs 14.4% (38.3%).
- *A lower model floor*, 0.01 for 0.02: less drift against σ* in long streams, 2 to 8% of the model's fit lost at
  the real opponents.
- *Amendment 2's pilot* was stopped after six minutes with no command finished; nothing was read or kept.

## S1b, the searcher check on R+: S_off gains, the exploiters not read yet (23 Dec 2026, about $8.0)

Way (B) of `runs/s1b/searcher_check/PLAN.md` (Kevin, 23 Dec, cap $15): strength of S_off and S_fix on R+, run
`s1b-sc-rplus`, read once by the registered reader. **All figures, checks and speeds:
`runs/s1b/searcher_check/RESULTS_RPLUS.md`.** bb/100.

- **Result: "S_off gains; it goes forward only once LBR6 (wide-t and fcpa6) on S_off is read".** S_off minus R+ is
  **+4.82 ± 0.75** at the seven tuning tables and **+8.04 ± 2.00** at one seat among five R+. Nothing is promoted.
- **S_fix is not chosen**: +2.32 ± 1.02 over S_off among copies, z +2.3 against the 2.5 bar.
- **Against B0** S_off is still at -9.81 ± 1.29 at these tables, about where the plan expected it. S1b's launch
  is not opened.
- **Caution:** the arena's other seats are copies of R+, so a win there isn't proof of strength against strong
  files with other card tables. A free lab test of that (X32) was read the same evening: it carries over, below.
- **The raw results** and `read.json` are in `runs/s1b/searcher_check/results_rplus.tar.xz` (added the same evening).
- **Next, not launched:** R4's leaf tables and the exploiters wait for Kevin's decision about the base file.

## Today's trainer, three small speed-ups: about 1.7 times faster, the same bytes (23 Dec 2026, $0)

Part 2 of the faster trainer (the audit's decision 2): `docs/research/runs/fast_trainer/SPEEDUPS.md`.

- Cards are looked up only when they're needed (saves about 27%), moves are taken back instead of
  copied (about 20%), only the trained player is paid (about 6%, close to the 5% line).
- **Together:** 1.71 ± 0.02 times on 4 threads at 200 card groups, 1.71 for the trained attacker.
  Not measured on 64 cores.
- **The files are the same, bit for bit:** checked against the program from `main` at 10 and at 200
  card groups, and for the attacker.
- **From now on an attacker trained for a set time is stronger.** Compare BR6 numbers only when both
  sides were trained by the same program, or by iterations.

## S0.3: which abstraction costs the most on the turn and river, stage 1 (23 Dec 2026, $0)

- **In plain words**: of the three ways the blueprint simplifies the game after the flop, reading
  an opponent's odd bet as a size it knows costs the most on the turn and river, too few bet sizes
  comes next and card buckets last. All three are small there, under 2 bb/100 together. By the rule
  written down beforehand the first two are not separated yet; the spot bank is paused there
  (Kevin, 23 Dec), its second stage unread. Most of the bet reading's cost is one mistake that
  needs no training to try to repair: a bet that isn't all in is read as an all-in where the menu
  has no other size left.
- **Question and design** (`runs/s0/s0_3/PREREG.md`, committed before any error was measured; three
  amendments): the EV loss at the decision when one abstraction is changed and everything else held
  fixed, against the bank's reference solves. Spots: a lab stand-in of Route L's game (its files are
  not in the container) against the training set's five tables, 1,000,000 hands, one decision in ten
  a candidate, 18 strata by street, players, pot type and on or off the menu. The abstractions are
  the real ones: k200 tables byte for byte, `six-lean`, both reading rules. Seeds 1,316,401 to
  1,316,407 (moved after a clash with S0.4's; everything on the old ones set aside unread).
- **Result** (198 spots; bb/100 of the stand-in's hands, mean ± SE):

  | | Card buckets | Bet menu | Translation, Route L's rule | By the rule |
  | --- | ---: | ---: | ---: | --- |
  | all | 0.38 ± 0.09 | 0.50 ± 0.14 | 0.97 ± 0.26 | translation and menu not separated |
  | turn | 0.22 ± 0.08 | 0.30 ± 0.06 | 0.39 ± 0.19 | not separated |
  | river | 0.17 ± 0.02 | 0.20 ± 0.13 | 0.57 ± 0.18 | translation dominates |
  | 3-bet pots | 0.11 ± 0.02 | 0.13 ± 0.04 | 0.66 ± 0.22 | translation dominates |
  | facing a bet off the menu | 0.18 ± 0.08 | 0.38 ± 0.14 | 0.97 ± 0.26 | translation dominates |

  Paired: translation minus menu +0.47 ± 0.24, minus buckets +0.58 ± 0.28; buckets minus menu -0.12
  ± 0.16. Mark 3's rule gives 0.98 ± 0.26 and the same readings. Limped and raised pots, and players
  apart: not separated. Only three strata's means are over their references' own error; no error on
  three-way rivers is.
- **Remarks found afterwards** (not tested yet; stage 2's new spots would): 0.75 of translation's 0.97 is
  the all-in reading, in 14 of 98 spots (Route L's `never-all-in` doesn't apply where the all-in is
  the menu's only size); 0.94 comes from the two tables with a `random` or `minraise` bot; picking
  the better of the menu's two neighbouring sizes would still lose 0.96.
- **Coverage**: 82% of the stand-in's turn and river decisions. Not multiway turns (15.4%), rivers
  with four or more, the flop or anything before it. Stand-in ranges; lower bounds (buckets on the
  current street only, the real pot, a finite rich menu).
- **For the next paid training run**: not more card buckets for the turn and river; no training to
  repair bet reading before the two free repairs are tried (a reading rule where the all-in is the
  menu's only size; search at the real size); if sizes are bought there, the turn before the river.
  Nothing measured here is large enough to lead a training run by itself.
- **The real-file version**, sized and not launched (`runs/s0/s0_3/README.md`): 198 spots about
  $3.70, 492 about $5, 2,000 about $14. Recommendation: not now.
- **Cost**: $0, one container (4 cores); stage 1 took 11 h 26 min after a suspension of 8.6 hours
  that cost no figure.
- **Paused** (Kevin, 23 Dec 2026): stage 2 was stopped with 60 of its 294 new spots measured and
  none of them read. Where it stands and how to go on: `runs/s0/SPOT_BANK_PARKED.md`.

## The faster blueprint trainer, part 1: it agrees with today's on a small game (23 Dec 2026, $0)

The audit's decision 2. The new trainer updates every hand the trained player could hold, not only
the one that was dealt. It's a mode of `blueprint train` (`"every_hand": true`). Tolerances were
written before the runs: `docs/research/runs/fast_trainer/README.md`.

- **Small hold'em game (3 players, 10 big blinds):** new minus today's +0.51 ± 0.11 bb/100 (limit
  1.0) after the long runs. A trained attacker wins 0.23 from the new file and 0.80 from today's.
- **The fast version of the test failed its first reading:** +3.15 ± 0.34, limit 3.0, the new file
  too good because today's was still short of rest. The training budgets went up on fresh seeds, the
  limit stayed: +1.71 ± 0.33.
- **Leduc, 1M iterations:** 0.016 from perfect play, today's trainer 0.043.
- **Not shown:** anything at full size, or how much faster it is. No strength claim.

## The council on the full-size file: passes, the real build begins (23 Dec 2026, about $2.50)

The audit's step 3 (Kevin's decision 3, cap $5). Plan and reading fixed beforehand:
`runs/council_full_size/PLAN.md`. **The whole table: `RESULTS.md` there.** bb/100 over the same file (R4) without
the council, same deals, ± one standard error. Seeds 1,316,951 to 1,316,982.

- **Result: "GO ON. Build: the council."** Both versions pass every condition, and both halves agree everywhere.
- **Weaker players:** ahead at all 12 kinds of table, +7.3 ± 0.6 to +42.2 ± 6.3, average +22.3 ± 0.8. Priced, at copies
  of single real people: +9.2 ± 0.1.
- **Strong opponents:** -0.5 ± 0.4 to +0.6 ± 0.7, with at most 7 moves in 1,000 changed. **Players who change:** no loss
  after the change (worst -0.4 ± 1.0).
- **Which version:** with notes and gate, by the rule (+0.4 ± 0.1 ahead at single real people). The simpler one is
  better where players change and reads +3.5 ± 0.8 at the strong opponents, mostly relatives of our file, so that isn't
  strength. Both get built, one inside the other. The choice for the exam is made on tuning seeds.
- **Limits:** people of 2009, no attacker yet, one small stranger, and sessions cut short by the clock at slow tables.
- Nothing is adopted. Next: the council in the real code (step 5.1), $0.

## The council in the real code, part 2: a fixed strategy that loses nothing (23 Dec 2026, $0)

Plan, rules and the whole tables: `runs/council/PLAN.md`. The fixed version always gives the same answer in the same spot.
Against the audit's version, whose dice come from the deal, at the exam's three weak kinds (tuning seeds), on a lab file with 200 card
groups. Same cards and dice, sessions of 300 hands, 100,200 hands a version and kind. bb/100, priced, average of the three kinds.

- **With 6 models of each kind** (tables 1,316,611, cards 1,317,121): +1.2 ± 0.5 over the audit's version. The salt doesn't matter
  (three tried, at most 0.4 ± 0.3 apart). **Which six does:** one set is +1.9 ± 0.3 ahead of the other two. By the rule written before,
  the set grew.
- **With 12** (tables 1,316,607, cards 1,317,122): **+1.7 ± 0.5** over the audit's version, and no set of three differs (at most
  0.5 ± 0.4). In chips won +0.8 ± 0.7, so no proof of a gain, but no loss either. 24 win no more (+0.2) and take a fifth longer.
- **Taken:** 12 of each kind, set 0, salt 1. A move takes 2.4 ms on average, the audit's version 7.3.
- **No peeking:** on the real file, the hidden cards dealt again and the chairs moved at 9,529 spots, with notes and without: no answer differs.
- **Limits:** the lab file had 16 million rounds of training, not the 80 million of a real one, because of memory and time.

## The council in the real code, parts 4 and 5: attackers and decision times (24 Dec 2026, $0)

Plan, rules and the whole tables: `runs/council/PLAN.md`. The lab file with 200 card groups, LBR6 fcpa6, bb/100, all-in equity. Two versions: *with* notes and
gate, and *without*. Seeds 1,317,131 to 1,317,140 and 1,317,161 to 1,317,200.

- ***Without* gives an attacker +14.9 ± 2.7 more** than the plain file (20,000 deals). The exam allows 10. *With* gives -0.3 ± 0.2: the attacker is a
  stranger in every hand, so the gate stays shut.
- **The two-step attack on *with*** (act weak, then strike while the notes stand still; the line is +5 over a session of 300 hands). After 50, 150 and 300
  hands: at most +0.9 ± 7.5. After 10 hands, added after that look: **+6.5 ± 1.8, above the line**. One odd hand opens the gate.
- **A first cure, a cap on what one hand may say:** the same attack falls to -0.9 ± 0.8. It costs 2.6 ± 0.5 against weak players. **But somebody who
  knows it** limps at every chance for 20 hands, and then the attack is worth **+16.0 ± 4.3** (without the cap +18.4 ± 4.3 after 5 hands). So it is no cure.
- **Decision times**, one thread, about 150,000 decisions: middle 2 ms, 99% under 6 ms, slowest 14 ms. Notes add about 6 ms a decision, after the hand.
- **A second cure, a heavier hedge** (seed 1,317,135, the same 20,000 deals; the line, written before, was +5): fcpa6 still wins **+12.5 ± 2.6** more from *without* at
  0.6 and **+11.4 ± 2.5** at 0.9. At the three weak kinds (seed 1,317,123, 167 sessions a kind, priced, average) *without* wins +16.1 ± 1.0 at 0.3, +15.1 ± 0.9 at 0.6 and
  +14.2 ± 0.9 at 0.9; *with* +17.3 ± 1.0, +15.6 ± 0.9 and +14.7 ± 0.9. Cheap, but no cure. Not taken, and no third cure was tried.
- **By opponent it is nearly even:** *with* wins about 3 from each weak player and gives about 3.7 to each faker who has our file and knows the rule.
- **Limits:** a lab file; notes that stand still make the strikes read high; eight sessions a kind.
- **Frozen: *with* memory, hedge 0.3** (`runs/council/FROZEN.md`). It passed step 1 of its rule: **+16.4 ± 0.5** at the three weak kinds (500 sessions a kind,
  seeds 1,317,141 to 143; *without* +16.1 ± 0.6; with 100 more sessions a kind the rule as first written picks *with* too), +0.4 ± 0.3 among five strong strangers (200 sessions, seed 1,317,144), and nothing lost to
  players who turn into our own file after 150 hands (seeds 1,317,151 to 153).
- **The blind check holds: +32.3 ± 2.8** priced (chips +39.9 ± 5.2) at a fourth kind of weak player, written by a session that knew nothing of the council and opened after the freeze (167 sessions, cards
  1,317,126, tables 1,316,619; the bar, written before, was +7.5). Read once.
- Nothing is adopted. Whether *with* may sit the exam with the attack on its label is the owner's decision.

## May a council spend only what a player has given away in shown hands? Not proven (24 Dec 2026, $0)

Plan and rule, written before: `runs/council/PLAN.md`, "Pay first with shown cards". No council at the table; seven kinds of player with five copies of our file, 200 sessions of 300 hands
each (cards 1,317,119, weak tables 1,316,618). Each move is priced against our file's own, with the player's cards and with what our file would hold in the other seats.

- **The bar isn't met.** The first book (gifts and gains, two errors off) would open the council in 1.5% of the hands with the weak kinds; two thirds were asked for.
- **The strict book**, read beside it (only moves worse than every move our file would make): 69.6% with the weak kinds, 5.3 ± 0.9% with our own file and 8.3 ± 1.1% with somebody who limped for 20 hands and stopped (5% was the
  line). It books 10.3 ± 0.9 big blinds a session for a good player who gives only 5.9 ± 2.6, so it isn't honest yet.
- **The prices check out:** formula gives 0.33 a hand by the sums and loses 0.30 ± 0.04 at the table, amateur 0.17 and 0.16 ± 0.05, learned 0.34 and 0.41 ± 0.05.
- Nothing is built. It is the best next idea if a safer council is wanted.

## "Pays first": a safer council passes its three bars (24 Dec 2026, $0)

The frozen council with one rule more: it acts only against players who have paid for it with mistakes in shown hands (`pays=0.06&credit=7.5`, off by default). Plan and bars, written before: `runs/council/PLAN.md`, "Pays first".
Lab file, bb/100, one standard error, seeds 1,317,117, 1,317,128 to 130 and 1,317,148 to 158.

- **Weak players: +12.2 ± 0.6**, the frozen version +16.6 ± 0.7 on the same cards (three kinds, 300 sessions each). It keeps 73.4% ± 2.0%; two thirds were asked for.
- **Strong strangers: +0.28 ± 0.16** (200 sessions).
- **The two-step attack: at most +1.6 ± 1.0**, five allowed, from the best of 21 attacks; the frozen version loses +18.4 ± 4.3. The best one lives on the credit of 7.5 big blinds and stops. Paying for more hands loses.
- **A kind of weak player it wasn't built on: +30.3 ± 2.9**, 84% ± 4% of the frozen version's win (167 sessions, read once, after the freeze).
- **One council among four weak players and a faker:** a strike wins +0.011 ± 0.010 big blinds a hand (216,000 hands a side). So alone, the frozen version loses only about 1.1 ± 0.9 a session, this one 0.5 ± 0.4. The 18.4 needs five of
  them at one table.
- **Who leaves and comes back under a new name** gets the credit again: about 2 per 100 hands from one council alone (+1.7 ± 1.5, the highest row +2.4 ± 2.7), 7 to 11 from five. A credit that grows with the hands would close it.
- **It costs 4.4 at the weak tables**, more than 2, so which of the two is used is the owner's decision. Frozen at 97198bb2 (`runs/council/FROZEN_PAYS.md`). Nothing is adopted.
- **The attack test with search on the river in the same bot** (`&river=0.2`, code on a branch, not in main; the same deals, seeds 1,317,150, 155 and 156): the bar of 5 holds, **+3.6 ± 1.3** for the best of three attacks, counted against
  the same bot with its gate shut; +1.4 ± 1.2 against the plain file, where the version without the river has +1.6 ± 1.1. River search makes the shut bot harder to hit (fcpa6 wins 0.20 ± 0.04 big blinds a hand less from five) and a faker who
  limps switches most of that off. `runs/council/PLAN.md`, "The attack test again".

## X32: does search beat strong strangers? It carries over, in the lab (23 Dec 2026, $0)

S_off against its own base file in the same seat, on the same deals, among five strangers (files that sort cards
differently) and among five copies. Lab files, the base with 10 card groups. The reading was written down before the
start. **Table, raw lines and limits: `runs/audit_2026_12_23/programs/x32/README.md`.** Seeds 3,200,000 to 3,260,015.

- **Result: "carries over".** Among strangers +4.33 ± 1.69 (34,000 deals, z +2.6, the bar was 2), among copies +5.57 ±
  2.55 (15,000 deals). AIVAT, shown beside it: +4.23 ± 1.18 and +6.79 ± 1.80.
- By kind of stranger: 200 card groups +7.3 ± 2.6; 10 other groups +7.6 ± 4.0, -0.0 ± 4.2, -1.1 ± 3.5. Luck alone
  explains the spread (chance 14%).
- **Limits:** lab size, one reading, under the 2.5 bar twice that adopting needs. A coarse base leaves search more to
  repair. Nothing is promoted.
- **What it decides:** search on the new base file (phase 6 of the audit's plan) stays on.

## The outside bot: a strong six-player bot made by somebody else at our table (23 Dec 2026, $0)

Poker Sharingan (open licence), its smallest plain file, run untouched and offline on a free container. The adapter is
`engine/crates/outside`; steps, rule check and results are in `runs/outside_bot/README.md`. Seeds 1,316,901 to 1,316,912.

- **Proof.** 10,200 hands among bots that bet odd sizes without an illegal move, and the same match twice gives the same
  digits. Against itself -0.74 ± 1.50 bb/100. Against five calling stations +852.7 ± 16.1 in our arena and +849.7 ± 18.3
  in its author's own program, same code and file. (The author's older log says +375.)
- **First reading**, search off on both sides, 200,000 duplicate deals and as many fresh ones a seating, against a file of today's tree
  with 200 card groups trained for one hour on 4 cores: one of ours among five of theirs **-3.38 ± 0.49**, one of theirs
  among five of ours **+1.99 ± 0.49**. After 15 minutes of training it was -5.80 ± 0.71 and +4.62 ± 0.72 on the first deals.
- **Not shown:** our full-size file against it, and search. The plan is `runs/outside_bot/PLAN_FULL_SIZE.md`, not launched. A reading, not a gate.

## Is the new trainer really that much faster? It repeats, about 23 times (23 Dec 2026, $0)

The audit's step 1.0, asked for by an outside reviewer: two new training seeds against another old file (S_3), alone on a
free machine. Plan written beforehand. **`runs/trainer_repeat/RESULTS.md`.** Seeds 1,317,101 to 1,317,110.

- **Result: "it repeats".** Factor in processor time 22.7 and 22.6 (the bar was 4), with the first test **22.9 (lowest 22.6,
  highest 23.5)**. By the clock 24.7 and 24.5. The project's own evaluator: +0.06 ± 0.22 and +0.13 ± 0.22.
- **Attackers, three seeds:** fcpa6 +0.2 ± 0.7; wide-T +7.4 ± 4.6 from the new file, 1.6 errors, under the bar of 2.
- **Limits:** lab size (10 card groups, 4 threads). Part of the old file's processor time is an estimate.
- Next: the full-size run (step 1.3, cap $5), which has its own pass mark.

## Which tree should the next full-size file use? MWI (23 Dec 2026, $0)

The audit's step 4.2: today's tree (S), MW and MWI, each trained once on each of four free machines. Rule written
beforehand. **`runs/tree_choice/RESULTS.md`.** Seeds 1,317,001 to 1,317,094.

- **Result: MWI** (limps from every seat, a pot-size raise in pots of three or more, raises that grow with the limpers).
- **MWI minus today's tree:** strangers +0.09 ± 0.12 (+0.68 ± 0.17 where they know limps, -0.51 ± 0.11 where they don't), ten
  weaker tables +3.66 ± 0.33 and behind at none, fcpa6 -0.42 ± 0.50, wide-T -13.4 ± 3.4.
- **Against MW:** +0.50 ± 0.08 among strangers, -1.65 ± 0.34 at the weaker tables. By the rule strangers decide first.
- **Read with care:** at the four tables learned from recorded hands the gain is +1.4 ± 0.4, at the six invented ones about
  +5. Among strong players it's a draw at lab size, still improving with training.
- Nothing is adopted. Next: one full-size training of MWI (step 4.3, up to $25), after the trainer's full-size run has passed.

## The faster trainer at full size: it misses its mark (24 Dec 2026, $0.63)

The audit's steps 1.3 and 1.4: one training of the new trainer on today's tree with all 200 card groups, on 64 cores, four
files, each against R+. Rule written beforehand. **`runs/fast_trainer/full_size/RESULTS.md`.** Seeds 1,316,530 to 1,316,538.

- **Result: stop.** The pass mark's file (18M rounds, 6.8 times less computing than R+) is behind R+ by 1.73 ± 0.17 and
  1.41 ± 0.17 in the two seatings. Twice as many rounds (4.2 times less): still 0.59 ± 0.17 and 0.42 ± 0.17 behind.
- **So the next full-size files use today's trainer** with its new speed-ups: a file like R+ now costs about $0.60, one
  like R4 about $2.30 (estimated from one minute's speed). In the lab, with 10 card groups, the new trainer stays: there its 22.9 stands.
- **Likely reason, being tested for free:** the exported average only learns from the one hand each other player was
  dealt, one card group in 200 at full size. 54% of the situations p3 visited have no average, against 18% in R+.
- The attackers didn't run (they waited for a pass). Nothing is adopted.

## The new exam passes its own trial (24 Dec 2026, $1.00)

The audit's step 2.5: the exam sits an exam. Known good files must fail nothing, known bad versions must be refused. Rule written
beforehand, reviewed by a fresh session. **`runs/exam/trial/RESULTS.md`.** Judging seeds 1,316,701 to 1,316,703, ledger `exam_ledger.csv`.

- **Result: passed, so the exam is in force.** The three good files failed nothing and R4 was found better. All four bad versions were
  refused. A second copy of R+ read exactly 0, and the old known reading came out the same to the last digit.
- **One warning:** the mildest bad version was refused by BR6 only, at +5.93 ± 0.67 with a limit of 5. A smaller hole would pass.
- **More than R+, bb/100** (strong files / the stranger / weak tables): R4 +1.23 ± 0.11, +0.96 ± 0.19, +0.78 ± 0.11. **L4096, the tree with limps:
  +1.78 ± 0.14, +1.67 ± 0.24, +4.26 ± 0.15.** The first sign at full size that a tree with limps is worth it.
- R4 and the 2,048M file are 0.5 to 0.65 behind R+ at the tables learned from recorded hands.
- Nobody is adopted: two full-size strangers are still missing.

## The exam with both seatings: the small whole run is sound (24 Dec 2026, $0)

- **What**: the exam now also seats one strong file among five of the new version, and plays the seven old tables for
  the record. Small files on 4 cores, tuning seeds 1,316,620 to 1,316,625.
- **Result**: a longer-trained small file reads +3.09 ± 0.16 in the first seating. In the other, a strong file wins 3.11 ± 0.18
  less from five of it. The four known bad versions were refused, and `twin` read exactly 0.
- **The quick thinking step fails the new limit too**: a stranger wins 10.2 ± 2.2 more from five of it.
- **The chance that a good version passes** stays 1.00 with both full-size strangers in, as in the exam that decides. One better
  only at the weak tables goes from 0.87 to 0.73 while the small stranger is the only one.
- **B0 beside it** (`tools/exam/b0.py`, 1.1 core hours): at the three weak kinds B0 wins 30.1, 23.4 and 35.9 bb/100, and is ahead
  of the same small file by 9.2 ± 1.2 (`formula`), 17.6 ± 1.5 (`amateur`) and 7.8 ± 1.5 (`learned`).
- Practice files: this says that the exam works, and nothing about a real version.
  `docs/research/runs/exam/both_seatings/README.md`.

## Our full-size files against the outside bot: both behind (24 Dec 2026, $1.09)

The audit's step 2.6: R4 and R+ against Poker Sharingan's file B on a rented machine, both seatings, 1,000,000 deals a match, twice on fresh
deals, search off. Reading rule written beforehand. **`runs/outside_bot/full_size/RESULTS.md`.** Seeds 1,316,913 to 1,316,917.

- **Result: "behind", both files, in both tests and both seatings.** R4 **-1.41 ± 0.15** bb/100, R+ **-2.16 ± 0.16** (AIVAT -1.43 ± 0.11 and
  -2.20 ± 0.11).
- **R4 minus R+ on the same deals: +0.75 ± 0.12.** Four times the training helps against a stranger too.
- **Where:** ours is 1.30 ahead in hands that end before the flop, 0.96 behind in those that end on the turn and 1.85 on the river. The blinds
  are more than half of the gap. It shows where hands end, not where the mistake is made.
- **The two files differ in training (4.1 against 20 billion rounds), in the tree (1.39 against 2.38 billion situations, limps) and in the card
  groups' recipe.** Which of them counts wasn't tested.
- 226 million questions to the outside bot, none refused, no bad answer, no illegal move.
- **Cost:** $0.16 for a first start that found no `rustc`, $0.93 for the second. Cap $5.
- A reading, not a gate. The match with its author's biggest file isn't bought: it was meant only if this one came out level or better.

## Our own second stranger for the exam: the free check (24 Dec 2026, $0)

The exam needs two strong strangers before it can adopt anybody. This is the check before paying for our own: a file with 200
card groups sorted another way (strength against a random hand only, another seed). Today's tree and trainer, two trainings of 40M iterations
on 4 cores, one on R+'s cards and one on the new ones. **`runs/exam/strangers/second/PLAN.md`.** Seeds 1,317,261 and 1,317,268 to 1,317,274.

- **The new cards are as good, as far as this shows:** new minus R+'s cards -0.15 ± 0.14 at 40M iterations, +0.15 ± 0.15 at 20M (3 million
  deals a seating, both seatings).
- **They sort hands really differently:** two hands in one of R+'s river groups are together in the new tables 12% of the time. With
  R+'s own recipe on another seed it is 51%.
- **The quick thinking step loses its win there, but doesn't clearly lose:** +25.24 ± 0.60 among copies, +0.05 ± 0.58 among the new files (40M).
  At 20M +1.89 ± 0.58. With the fast trainer +25.17 ± 0.62 and +1.23 ± 0.58.
- **The second mark was changed after these figures were read, and before the run** (24 December, by the manager; the owner is told before
  saying yes). It asked for a clear loss of the thinking step. Now it asks that the win is gone: the upper end of the 95% range below +2
  bb/100, on 45,000 sessions instead of 15,000. The strict reading is still printed. The full-size run is the next entry.

## Our own second stranger for the exam: it is one (24 Dec 2026, $1.67)

One training of 2,048M iterations with today's trainer and tree on the new cards, then matches in the same job. Marks fixed before the run.
**`runs/exam/strangers/second/RESULTS.md`.** Seeds 1,317,262 to 1,317,264; the thinking step on 1,316,645 to 1,316,649.

- **Result: a stranger.** Against R+ it is at -0.25 ± 0.18 alone among five and -0.32 ± 0.18 in the other seating (each had to be above -2 at worst).
  The thinking step wins +0.44 ± 0.25 among five of it, at best +0.93 (had to be below +2). Among copies of R+ it won +25.16 ± 0.67.
- **By the second mark as first written it would have failed:** the thinking step doesn't clearly lose. The mark was changed before the run, by the
  manager.
- **The exam has its two full-size strangers** and can adopt a version from now on. This file itself is only an opponent.
- **A hint about the cards:** at R+'s length (1,024M) the file is 0.73 ± 0.13 behind R+, so R+'s way of describing hands looks better at full size.
  At 40M iterations there was no difference. One seed of each, so not a finding.
- **The second half of the training** brought +0.44 ± 0.10. Speed 641,000 iterations a second over the whole training, 15% under the first minute's figure.
- Launched from a branch before its merge, because the Mac's battery was nearly empty. Main was the same code afterwards. 65 minutes, no Spot stop.

## The first real exam: R4 is adopted, L4096 is refused (24 Dec 2026, $1.94)

L4096 (the tree with limps) and R4 (today's tree), both 4,096M iterations, in the same seat on the same cards. Today's best and the fixed file:
R+. Rule written beforehand. **`runs/exam/first/RESULTS.md`.** Judging seeds 1,316,710 to 1,316,712, ledger `exam_ledger.csv`.

- **Result: the new base is R4**, the first file the exam adopts. Over R+: +1.11 ± 0.11 among strong files (+1.00 ± 0.12 among strangers),
  +0.75 ± 0.11 at the weak tables, both tests alike. Attackers: fcpa6 -2.58 ± 2.50, wide-T +3.54 ± 4.97, BR6 -0.35 ± 0.62. It is 0.51 ± 0.20 behind at the
  tables learned from recorded hands, inside the limit.
- **L4096 is refused by fcpa6 alone:** +8.04 ± 1.51 more than from R+, where 10 is the limit with the error in it. Otherwise +0.85 ± 0.13 among strong files and
  **+4.09 ± 0.15** at the weak tables.
- **Limps from every seat pay against weaker players only:** L4096 minus R4 is +3.33 ± 0.15 there and -0.25 ± 0.12 among strong files. Among five
  outside bots L4096 is -0.57 ± 0.32 against R+, R4 +0.84 ± 0.25. So the trial's hint that limps help among strong files didn't hold.
- **The lab's figure for this tree came true:** fcpa6 +6.4 ± 1.1 there. For the bigger tree with two extra raises the lab said 0.0 ± 1.1.
- BR6 in L4096's own tree: -1.15 ± 0.43, R+ in its own -1.28 ± 0.44. Reported only.
- The four known bad versions were refused, each by its own check. `cut` again only just: BR6 +5.55 ± 0.67, limit 5.
- **R4 is today's best in the exams that follow.** R+ stays the fixed file. 77 minutes, no Spot stop.
- **B0 beside it ($0): the old rule engine still beats weak players better.** On the same cards R4 is 6.3 ± 0.8 behind it over the three kinds (-6.2, -9.0
  and -3.7), L4096 3.1 ± 0.8.

## The new trainer's average isn't too thin (24 Dec 2026, $0)

Why did the every-hand trainer miss its mark at 200 card groups? The suspect was its average, which only gets the hand each other player was dealt. Tested on today's tree, all 200
groups, 18M rounds on 4 threads, several averages from one training. Rule written beforehand. **`runs/trainer_average/RESULTS.md`.** Seeds 1,317,361 to 1,317,392.

- **Result: neither repair is built.** An average that every hand adds to: **-0.03 ± 0.01** bb/100 against today's at 18M (-0.06 at 4.5M, -0.02 at 9M), for 2.40 times the time a round.
- **A weight that grows with the round:** +1.82 ± 0.02 against today's average and 1.01 ± 0.06 better against a stranger file, but fcpa6 wins **5.71 ± 0.83** more from it on the same 100,000 deals. The last
  strategy: +5.56 head to head, and fcpa6 wins 36.6 ± 1.2 more. By matches alone both would have looked like progress.
- **A longer discount (27% or 100% of the run, not 7%)** is worth about 0.25 against the stranger (+0.27 and +0.25, ± 0.06), with nothing seen by fcpa6 or wide-T. Real or luck between trainings: not measured. Not the main bottleneck.
- **Next suspect, not tested:** in one round all card groups learn from the same board and opposing hands, so they err together.
- The engine is unchanged. The two repairs are kept as patches with their tests.

## Search checks: one page that says whether a searcher is any good (24 Dec 2026, $0)

- **What**: `search quality --agent NAME` gives three checks without a match: what a played move gives up on real spots (A), how well
  the searcher guesses the others' cards (B), thin rows and all-ins (C). Bars written beforehand, a lab file with 10 card groups,
  seeds 1,317,281 to 1,317,340. **`runs/search_next/README.md`.**
- **The two known faults fail it.** On rivers with three players the searcher of 13 December gives up 76.4 ± 15.5% of the pot, the
  repaired one with 4,096 iterations 14.2 ± 2.8%. The bar is 5%.
- **Pots of two are fine**: 0.3 to 0.6% of the pot on every street, where the plain file gives up 1.8 to 3.3%.
- **The card reading is bad outside copies and tight players**: at stations about 5 bits worse than a blind guess, and more than half of
  the hands they really hold are left out of the solve. Lab file only: the next base file comes from another trainer.
- Nothing is adopted, and the searchers play as before, to the bit.

## Four repairs of search in big pots, one at a time (24 Dec 2026, $0)

- **What**: the four repairs of the audit's step 6.2, each a setting that is off by default. File 1 chooses, file 2 confirms on fresh
  spots. Rules written beforehand. **`runs/search_next/README.md`.**
- **Kept: 32,768 iterations on rivers of three** instead of 4,096. It gives up 3.3 ± 0.7% of the pot instead of 16.1 ± 4.4%, and on file 2
  4.3 ± 0.9% instead of 13.0 ± 2.8%. It passes the bar and costs 0.4 seconds a solve.
- **Kept, but short of its bar: 20% blind guess in the reading of the others.** It gains 3.00 ± 0.16 bits, 3.09 ± 0.15 on file 2. No fixed share
  passes. A share that grows with what a player does comes much closer (+0.13 ± 0.08 bits on average) and still misses at three places,
  so it stays off.
- **Nothing to repair: limps.** A tree with limps reads none of 8,200 as raises. A tree without them, like R4's, is another matter.
- **Not kept: turns of three cut at the river card.** 1.3 ± 1.3% of the pot better, 6 seconds a solve more.

## The next exam is ready: R4 is today's best, and BR6 trains longer (24 Dec 2026, $0)

Tools and a kit, no new strength result. `engine/crates/exam/README.md`, "Today's best and the fixed file"; `runs/exam/br6_length/`; `runs/exam/next/`.

- **R4 is the file to beat, R+ stays the fixed file.** The next adoption is a change of one line. The configs of the trial and of the first exam come out as before, to
  the last byte.
- **BR6 trains for 1,800M iterations now, not 600M**, by a rule written down before anything was measured. At 600M the known bad file `cut` would have slipped through in
  21% of exams (its two readings, +5.93 and +5.55, were just over the limit of 5). Now in 0.7%. That is stricter for every file, never looser. About $0.66 more an exam.
- **Measured on two small files, seeds 1,316,629 and 1,316,630:** twice the training finds 1.20 and 1.24 times the hole, four times 1.44 and 1.41 times. BR6 still finds more at the
  longest length, so its figure isn't the real size of a hole.
- **The kit for the bigger tree's file is ready** (`runs/exam/next/`, about $3.25, cap $4). Not launched. Its chances with R4 as the best agree with the training plan's own:
  adopted 1.00, 0.90 or 0.25, by three guesses.
- **A small whole run with today's best and the fixed file different** (72 minutes on 4 cores, small files, seeds 1,316,631 to 1,316,634, practice only):
  - today's best under a second name reads exactly 0 at every table and seating, and isn't adopted;
  - a version that beats the fixed file (+1.10 ± 0.12 among strong files) but not today's best (-0.99 ± 0.10) isn't adopted: four limits refuse it;
  - a version better than both wins both questions and fails nothing. It ends at "not yet", because two attackers play too few deals at this size to settle;
  - the four bad versions are refused, `twin` reads 0, the known reading is the same, no illegal moves.

## The council's exam: the kit and the small whole run (24 Dec 2026, $0)

R4 with the council (*with* memory, hedge 0.3, frozen that morning) against R4 alone. Not launched, and on hold since 13:13 UTC: the next exam is #362. Plan, launch page and every figure:
`runs/exam/council/`. Small lab files, tuning seeds 1,316,642 to 1,316,649. bb/100, one standard error.

- **The small whole run is sound:** 81 minutes on a free container, from the first step to the page. The four known bad versions were refused, each by its own check. The fixed file under a second
  name and a council without models read exactly 0, and the known reading repeated.
- **The other seating refuses the council *without* memory.** One strong file among five of it wins +8.2 ± 1.6 more than among five plain files (a copy of ours, 360 sessions, hedge 0.6), +8.5 ± 1.8 at
  0.9, and a stranger +4.4 ± 2.1. The exam allows 0.75. Yet one such council among five files wins +6.4 ± 2.7: **a win in one seating says nothing about the other.** *With* memory: 0.00 and -0.35 ± 0.22.
- **A figure doesn't depend on the order or the threads,** and the notes begin empty at every new table. Tests hold that.
- **The attackers nearly always meet the file underneath:** 9 of 4,000 deals changed at fcpa6, 6 of 200 at wide-T, where odd sizes can open the gate within one hand.
- **Price:** 73 core hours for the council, the whole exam about 2 hours 10 and $3.30, cap $5. A rented core was 1.6 times as fast as the lab's at the same table.
- **The free check with the frozen settings passed** (seed 1,316,648, 300 sessions a table): 0.00 among copies, +0.49 ± 0.40 among strangers, 0.00 and -0.27 ± 0.35 in the other seating (limits 0.75), and
  +18.6, +18.0 and +15.3 at the weak tables.
- **The chance that it is adopted: a little over 4 in 5.** The question is what it loses to full-size strangers. Five readings at small ones average +0.1 ± 0.2.
- **What the exam can't see** stands beside every verdict: somebody who has our file and fakes weakness wins +18.4 ± 4.3 more from five councils, about 3.7 from each.

## The next exam's kit: the outside bot's file with the council or with river search, and R4 with river search (24 Dec 2026, $0)

A kit, no strength result, and nothing launched. `runs/exam/outside/`.

- **Two versions are proposed, on the same cards as R4**: B with the safer council, and R4 with search on the river. The kit can seat B alone and B with search on the river too. **B with search is out: its own free
  match failed** (`runs/outside_bot/river/`). One switch each, and one left out changes nothing for the others.
- **B is read by our own reader.** Who is a stranger is now asked for each version by itself. To B all our files are strangers. To R4 with search, B is the second full-size one.
- **Results can be read in two steps**: what is added to B on a few sessions, and how B does by itself on many cheap ones. The council's chance goes from 0.73 to 0.96, for less than half the time.
  Off until the owner's word.
- **B alone is likely to be refused (2 in 3)**, for the players learned from recorded hands: it is 1.45 ± 0.58 behind R4 there, and at most about 1.2 can pass.
- **fcpa6 plays up to 300,000 deals in this exam, not 100,000**, fixed before any judging deal. Two readings say that it wins 2.46 ± 1.61 and 5.67 ± 1.72 more from B than from a lab file of ours, and the limit is 10 more
  than from R+. With 100,000 deals it would stop a version on B in 1 exam of 6 by bad luck, with 300,000 in 1 of 25. One that is really past the limit gets through as rarely as before.
- **If two or three pass**, the largest average over R4 leads, half strong files and half weak kinds. Whoever is less than two errors behind counts as level, and of those the simplest is the bot. A yes to a bot on B changes
  nothing for our own files. The version after these, the council and search in one, needs one page and no code: seeds 1,316,722 to 1,316,724 are kept for it.
- **R4 with river search** is played only if R4's own river has 1.0 bb/100 or more to repair on paper; the job looks first. It passes 19 times in 20 if it gains as much as the lab files did (+1.8 among strangers, +1.3 at the weak kinds), 3 in 5 with half of that. It is held to a
  plain file's limits. It searches in pots of two only: the match's better version searches big pots in the way that `tools/multiway_guard.py` forbids. One session says 20 to 29 bb/100, measured on a lab file (seed 1,316,639): 3.7 to 4.8 core seconds a session, 16 with five of it at the table.
- **A small whole run with B's real file** (seeds 1,316,635 to 1,316,637, small files of ours, practice only) found one fault: the attackers' usual program can't open B's file, so the job stopped
  there. It takes the one that can now, and the run went on to its end. The known reading is the same, `twin` reads 0, no illegal moves. `likeliest`, `cut` and `thinker` are refused. **`big-pot` was
  not:** -3.7 ± 1.5 in 240 sessions, where the run before read -9.9 ± 2.0. The real exam plays 800 on a kept file. So the page said that this exam can't be trusted, as it should.
- **A second small whole run**, over exactly the frozen code (main at `97198bb2`), with the safer council and both searches, went through: the known reading repeats, `twin` reads 0, no illegal move, three of the four bad files refused, `big-pot` again not
  settled in 240 sessions (-5.8 ± 1.9). What the council adds to B differs by 10 to 14 bb/100 a session among strong files.
- **The safer council thinks 1.8 times as long as the other one**, and twice as long where five of it sit. So the exam costs about $3.25 with both versions and $2.30 with the council alone, at the speed of the first exam. Cap $5.

## A fourth kind of weak player, written blind (24 Dec 2026, $0)

`engine/crates/gut` (pull request 339). A session that knew nothing of the council wrote it, so that the council could be judged on players its makers had never seen. No strength result of its own.

- **Who they are:** players who go by feeling. They picture a few hands, hate losing more than they like winning, and have good and bad evenings. No rule about any kind of hand.
- **They look like loose real players** (39% of hands played, real loose ones 45%; 40% see a flop, real 39%; 30% of flops go to a showdown, real 29%), and unlike the exam's three kinds (23% to 28% played).
- Seeds 1,317,341 to 1,317,348; 1,317,349 to 1,317,360 are unused. They aren't in the exam.
- **What they were for:** the council, frozen before anybody on its side opened this, wins 32.3 ± 2.8 more from them than the plain file (`runs/council/PLAN.md`, "The blind check").

## The outside bot's file at our weak tables: close behind R4 (24 Dec 2026, $0)

Could the outside bot's file B be the base of our own bot? Plan, rule and figures: `runs/outside_bot/AS_BASE.md`; raw results in its `as_base/results/`.

- **Weak tables** (the exam's, seeds 1,316,710 and 1,316,711, 6,000 sessions a kind and seed, 36,000 in all): B minus R4 is -0.36 ± 0.50 (formula),
  -0.23 ± 0.58 (amateur), -1.45 ± 0.58 (learned), together **-0.68 ± 0.32**. No illegal move, no unusable answer.
- **By the rule fixed before:** "Only with the council on top", if fcpa6 wins at most 10 more from B than from R+. That isn't measured, so the answer is open.
- **B's server doesn't say when it has no stored answer.** The adapter counts it now: 34.08% against five calling stations (the author's program: 34.16%), and
  0.17 to 0.29% at our weak tables.
- **Attackers, speed only** (seed 1,316,640): fcpa6 needs 0.44 s a deal on 4 cores, wide-T 2.3 s.

## Our own reader of the outside bot's file: the same answers as its server (24 Dec 2026, $0)

B needs no server any more: `plcp:FILE?tables=DIR` seats it in the exam, the attackers, the council and the table match. `runs/outside_bot/READER.md`; raw results in `reader/` there.

- **Against the server, no difference:** 238,132 decisions without strange bets and 573,546 with any bets (seed 1,316,912), 1,320,136 in real matches
  (1,316,902 and 1,316,904 to 1,316,906). Every chance to the last digit sent, and the same move drawn.
- **Played again:** all 36,000 sessions of the weak tables the same, in 2.4 minutes. The match of #346 wasn't: R4's and R+'s files aren't on that machine.
- **Speed, file in memory:** all 1,326 hands at a new situation in 56 (before the flop) to 170 microseconds (river), one thread. fcpa6 0.024 s a deal on 4 cores
  (over the server 0.44), wide-T 0.31 s (2.3).
- **A mistake:** the first run of two checks used 1,316,800 (the exam's judging range) and 1,316,801 (its **sealed** range). Random players only, no version and no
  score. Repeated on 1,316,912. Both seeds are left out of the exam for good (`seeds.json`).

## The council on the outside bot's file: it pays there too, and so does its safer version (24 Dec 2026, $0)

Our council on top of file B, read by our own reader. Page, rule and raw results: `runs/outside_bot/COUNCIL_ON_B.md`, `council_on_b/` there. The code is on main (#367).

- **The council (frozen, *with* memory) against plain B at the three weak kinds: +14.3 ± 0.9 priced** (formula +14.8 ± 1.4, amateur +16.0 ± 1.7, learned +12.0 ± 1.3), chips +13.0 ± 1.3.
  167 sessions a kind, tuning tables 1,316,636, cards 1,317,191. The rule was pushed before it ran. Nothing is adopted by it.
- **Fresh sessions say the same: +14.3 ± 1.2** (80 a kind, tables 1,316,638, cards 1,317,130). They were played because the 8 sessions a kind before them, for the time, had said +1.6 ± 3.8.
- **The safer version (`pays=0.06&credit=7.5`), same tables and cards: +10.6 ± 0.8 priced** (formula +11.5 ± 1.3, amateur +11.8 ± 1.4, learned +8.5 ± 1.3), chips +10.0 ± 1.1. It pays by the same rule. The safety costs
  3.7 ± 0.4 and leaves 74% ± 2% of the gain (73% on our lab file).
- **Where B has no stored answer it plays a rule**, and the council took equally good players for weak ones because of it (on a toy 94% of them after 300 hands). Now such a move never speaks against
  anybody and the council is quiet for the rest of the hand: 0 of 200. On B that is 0.24 to 0.32% of the decisions at the weak kinds, 35% among five calling stations.
- **Tried and worse:** writing nothing into the notes about such a hand. The gate then opened against 0.5 to 1% of the good players.
- **The faker who knows the rule and holds B** (`council_on_b/FAKER.md`, seeds 1,317,159 and 1,317,160): the better of two tricks is worth **+1.3 ± 1.1 bb/100** over a session against five of the safer version, 5 are allowed. On our
  lab file it was +1.6 ± 0.9.
- Not measured there: strong players and attackers. The exam has asked about both since (below).
- **B needs a machine that holds its 28 GB in memory.** With 14 GB the safer version's trial took 2 hours 50 minutes, most of it waiting for the disk.

## The bigger tree's free check says stop: no full-size training (24 Dec 2026, $0)

Should `six-mwi` (today's tree, limps from every seat, two extra raises) be trained once at full size, for about $10? Six trainings at 10 card groups with today's trainer, 83 million
iterations each (117 million for today's tree, the same time). Rules written beforehand. **`runs/big_tree/free_check/README.md`**, plan in `runs/big_tree/PLAN.md`. Seeds 1,317,204 to 1,317,253.

- **Result: stop, by two rules. Nothing is trained.** The tree is **2.44 ± 0.13** behind today's of the same time over ten weaker tables, by 3 errors at five of them, and 1.69 ± 0.22 behind at
  the exam's three kinds. Winning there is all it could be adopted for. Also 29.6 ± 1.0 behind against five bots that always raise the pot.
- **Weak evidence against the tree, though: the check was too short.** It also has limps alone behind (-2.7 at the seven old tables), and at full size they are +4.2 ahead (L4096 minus R4). #297 had it: in the lab
  limps pay from about 256 million iterations (preliminary). **Lesson: a free check needs a question with a known answer, and has to get it right first.**
- **What held:** fcpa6 wins 6.75 ± 1.10 less from this tree than from Route L's. The two extra raises cost nothing seen among strangers (+0.28 ± 0.16), and 0.65 ± 0.14 at the ten tables. No illegal move, and
  search runs on it.
- **Discounts to 27% of the training, not 8%, on today's trainer:** +1.04 ± 0.15 between four pairs of files, +0.77 ± 0.16 among strangers, about +1.0 at the weak tables, and fcpa6 wins no more (+0.60 ± 1.07).
- **After the fact, deciding nothing:** against today's early file, with as much training a situation, this tree is ahead at all ten tables (+6.69 ± 0.14).
- **Next, $0:** the same tables with #302's files at 256 million iterations, by four rules written before anybody read that tree there (`runs/big_tree/free_check/AT_256M.md`).

## S1b limp review, item 1: does longer training change the picture? (19 to 24 Dec 2026, $0)

S (only the small blind may limp, today's rule), M (every seat) and L2 (cutoff, button and small blind, two a pot), each trained
to 64M, 128M, 256M and 512M at lab scale. Not a gate: nothing is promoted, stopped or changed. **`runs/s1b/blueprint2/limp_remedies/length/README.md`**,
pre-registered in `../PREREG_LENGTH.md`. Seeds 1, 3 and 4 at 512M, 1 to 4 below it (`s1b-limp-length`, 1,316,101 to 1,316,160).

- **M's lead over S grows with training:** +0.47 ± 0.36 at 64M, +2.03 ± 0.25 at 256M, +2.59 ± 0.31 at 512M against the fixed reference at
  the tables of bots (change +2.15 ± 0.37). The crossover's finding repeats on fresh seeds.
- **No sign that L2 matures later:** +1.25 ± 0.43, +1.05 ± 0.34, +1.09 ± 0.37 (change -0.04 ± 0.78). It is behind M from 256M on (-0.98 ± 0.21,
  -1.50 ± 0.34). By the registered rule its growth against M's reads "no clear difference" to 512M (-2.18 ± 0.85, 95% -4.95 to +0.58, three
  L2 runs); to 256M, with four, it is less (-1.76 ± 0.55).
- **Training doesn't remove what the exploiter wins.** fcpa6's excess over S in flops of three or more, 64M to 512M: M +7.59 ± 0.41 to +7.47 ±
  0.12, L2 +3.28 ± 0.23 to +2.60 ± 0.35, no clear change for either. It dips at 128M and 256M and comes partly back.
- **At 512M L2 is a smaller version of M's trade:** 0.4 of its lead for 0.4 of its extra loss to fcpa6.
- **It fits L4096's exam** (24 Dec): better against weak players, refused by fcpa6. The lab's strength figures are against bots only, so they
  say nothing about strong opponents, where L4096 gained nothing.
- **After the fact, by table:** longer training gains most at stations at every length. At maniacs it gains to 256M, nearly stops by 512M and
  points down after it (-2.26 ± 0.98 to 2,048M, 95% -4.8 to +0.3).
- `analyze.py`'s rules block stops at 256M while seed 2 has no 512M; `rules_512.py` applies the same rules at the registered top.
- Seed 2 at 512M, a registered extra, was called off after this reading (no new limp work) and stopped unread. What the reading changes in
  the synthesis draft (#299) is in the README.
- Cost: $0 (three containers). Five gaps, no reading opened twice (the README's table).

## Where the outside bot's file has nothing stored: its own rule is hard to beat (24 Dec 2026, $0)

Page and raw results: `runs/outside_bot/GAPS.md`. Tuning seeds 1,316,672 to 1,316,675, the three weak kinds, on the same cards.

- **0.16% of the hands.** 38% of them: a fourth raise before the flop that isn't all in, which B's game doesn't have.
- **Other answers against B's rule** (trial seed): always check or fold -3.01 ± 0.13 bb/100, the nearest stored hand -0.29 ± 0.05, the rule against stronger hands
  -0.62 ± 0.09, such a raise read as all in (`shove`) +0.12 ± 0.08.
- **`shove`, chosen before the fresh seeds: +0.14 ± 0.03** (36,000 sessions a kind, 4.3 errors). The hoped-for 1 bb/100 isn't there.
- **wide-T wins 12.7 ± 5.2 less from B with it** (4,200 deals, the trial seed, not repeated), fcpa6 the same. Nothing is adopted.

## The attackers on the outside bot's file, a first look: doubtful, not hopeless (24 Dec 2026, $0)

Page and raw results: `runs/outside_bot/ATTACKERS.md`. Tuning seeds 1,316,676 and 1,316,677, B (our reader) against a lab file of ours with 10 card groups, the same deals.
R+ wasn't on the machine, so this isn't the exam's figure.

- **fcpa6, 100,000 deals: +2.46 ± 1.61 bb/100 more from B** (37.75 against 35.29). By the rule written before: doubtful (fine if the range ends at +5 or below, hopeless above +12).
- **fcpa6 with B's own play before the flop, 100,000 deals: +5.67 ± 1.72** (45.34 against 39.66). Doubtful too, and a clear difference by itself.
- **wide-T, 5,000 deals: 137.8 ± 11.7 less from B** (193.1 against 330.9). About 120 ± 13 less than from R+ in the first exam, on other deals.

## One bot with both, the council and search on the river: not shown (24 Dec 2026, $0)

`docs/research/runs/search_next/both/RESULTS.md`, rule and sizes in `PLAN.md` there. Six lab bases, 5,880 sessions of 300 hands (tuning seed 1,316,683), read once, no illegal move.

- **Both minus the council alone:** formula +0.9 ± 0.7, amateur -0.8 ± 0.8, learned +2.1 ± 0.8, strangers +1.8 ± 0.3. The rule asked for more than -1 at every weak kind with two errors counted. `amateur` fails it.
- **Both minus river search alone:** +10.6 to +14.0 at the weak kinds, +0.2 ± 0.1 among strangers.
- The plan's shortcut (the river's gain taken from the river match) made the reading less exact, not more. This match alone says +0.2 ± 0.5 at `amateur`, which would have passed. The rule stands as it was written.
- Nothing is adopted, and the code stays out of main (commit `2cb995e5`, `claude/council-river-1`). It is worth asking again only if river search wins something on R4.

## Search on the river on top of the outside bot's file: it fails (24 Dec 2026, $0)

Plan, results, raw lines: `runs/outside_bot/river/`. Tuning seed 1,316,681, one seat of six, the same cards, 10,800 sessions of 300 hands. The rule was written before the first hand and read once.

- **Failed.** River search minus the plain file, bb/100: five copies +3.63 ± 0.58, five of our lab file **-1.26 ± 0.58**, `formula` -0.19 ± 0.49, `amateur` +0.06 ± 0.58,
  `learned` **-1.64 ± 0.41**. It had to be ahead at the lab file's table, and above -1 with 2 errors off at each weak table.
- **The gain is only among copies.** Likely because the search takes the others for players of the same file. Not tested.
- It doesn't go into the exam. Nothing here is about river search on R4.

## The safer council on the outside bot's file loses nothing to strong strangers (24 Dec 2026, $0)

Rule, results, raw lines: `runs/outside_bot/council_on_b/STRONG.md`. Tuning seed 1,316,684, one seat among five of our lab file (another tree than the bot's), the same cards, 1,200 sessions.

- **The council minus the bot's plain file: +0.28 ± 0.28 bb/100.** It holds: the bar was above -1 with two errors off, and it is -0.28.
- It plays differently in 7 of 10 sessions there, so its gate isn't shut against strangers. That costs nothing visible.
- One lab file, weaker than R4 and R+. Not the exam's answer.

## Which street brings search's gain, on paper (24 Dec 2026, $0)

- **What**: at every pot of two that one seat reaches, a long solve says what the file's play on that street gives up and what the searcher's does. Lab file with 10 card groups, five copies of it at the table.
  Method written first. **`runs/search_next/streets/PAPER.md`.**
- **River +3.6 ± 0.4, turn +1.9 ± 0.3, flop +4.1 ± 0.9 bb/100.** About half of a paper gain has reached the chips so far. A river solve costs a tenth of a core second, a flop solve 1.7, a turn solve 14.

## What a wrong guess of the others' hands costs river search (24 Dec 2026, $0)

`docs/research/runs/search_next/river/truth/RESULTS.md`, plan and bars in `river/TRUTH.md`. 17,894 rivers of two from ten tables (tuning seed 1,316,685), each played on in three ways and worked out over all hands: the plain file, today's search
(20% blind guess), and the same search told what the others really hold. Read once.

- **The outside bot's file at `learned`:** the guess costs 1.57 ± 0.17, but the truth beats the plain file by only 0.21 ± 0.22. Not above zero, so a better reading of weak players stops here.
- **The same file among five of our lab file:** the guess costs 3.09 ± 0.21, the truth beats the plain file by 1.30 ± 0.28. Both bars hold, so a next step may be proposed. By the rule on bet sizes their reading comes first. In % of the pot,
  though, the guess costs as much after known sizes (1.7) as after odd ones (1.9).
- **Our lab file:** the truth beats it by 1.1 to 6.0, today's search by 0.5 to 2.3.
- The instrument agreed with all five matches of the outside bot's file, within 1.2 joint errors.
- **Next, proposed:** the same test with R4 in the seat, about an hour on 4 cores, $0. Nothing is adopted.

## Search on the river alone: passes on our lab files, fails on the outside bot's (24 Dec 2026, $0)

- **What**: the plain file, the same with search on the river in pots of two, and with search in bigger pots on the river too. One seat of six, the same cards, 12,000 sessions of 300 hands on six free machines, each with a base
  and a stranger of its own (51.2 million iterations, 10 card groups). Rule written first, read once. Seed 1,316,678. **`runs/search_next/river/RESULTS.md`.**
- **Among strangers +1.8 ± 0.3, with big pots +1.9 ± 0.3.** Stations +2.4 and +22.1, formula +0.7 and +1.6, amateur +0.8 and +2.3, learned +2.4 and +2.5. **Both pass, and big pots go with it.** All six bases agree. No illegal move.
- **On the outside bot's file the same search failed on the same day** (`runs/outside_bot/river/RESULTS.md`): +3.6 among its copies, -1.3 among our lab file, -1.6 at the learned players. Our strangers share our tree and trainer, so there the guess at the
  others' hands is nearly right.
- **Our searcher among five of the outside bot: +2.19 ± 0.54, with big pots +2.38 ± 0.55. The gain holds** (2,400 sessions, seed 1,316,669, the lab file of training 1,317,333, rule written first, read once;
  `river/AMONG_B.md`). So what made it lose on the outside bot's own file isn't simply that the others play differently. That file's river leaves less to repair.
- Nothing is adopted.

## The new trainer, how many hands a deal: 128 beat all 666 (24 Dec 2026, $0)

Today's trainer updates one hand of the trained player on each deal, the new one all 666. With 200 card groups, is a handful on more deals better? Edge over a stranger that sorts cards differently, bb/100,
all at the same processor time. **`runs/trainer_hands/RESULTS.md`**, plan and rules in `PLAN.md` there. One training of each at six and three players, two at four. Seeds 1,317,401 to 1,317,440.

- **Six players, 40 minutes on 4 threads:** today's trainer +1.27, 8 hands +7.58, 32 hands +8.58, **128 hands +8.63**, all hands +8.12 (± 0.04 to 0.05 each, the cards only). 128 minus all hands on the same deals +0.51 ± 0.03.
- **Four players:** 128 hands are +1.30 and +1.26 ahead of all hands in two trainings.
- **The lead shrinks and lasts.** Three players, 128 hands over today's trainer after 22, 45, 67 and 90 minutes: +9.85, +6.01, +4.58, +3.83 (± 0.05 to 0.07). Each doubling leaves 0.61 to 0.68 of it at three, four and six players.
  A quarter of the time with 128 hands beats today's trainer after all of it: more than 4 times less computing at three players.
- **fcpa6 sees no price:** it wins +0.85 ± 1.28 more from 128 hands than from today's trainer's file (100,000 deals).
- **On today's tree it isn't worth a paid file:** carried on to R4's length the gain is about +0.5 (+0.4 to +0.8, estimated), at the line, not above it.
- **So the question is the bigger tree**, which today's trainer learns too slowly. Six pairs of trainings on six free machines, rules written before (`runs/trainer_hands/pairs/README.md`), 60 card groups, 40 minutes each.
  **Read once, part B holds.** Bigger tree minus today's: ten weaker tables **+3.31 ± 0.24**, the exam's three weak kinds **+1.85 ± 0.30**, among strangers +0.11 ± 0.07, fcpa6 wins 2.84 ± 0.50 less. Bots that always raise the pot: +33 ± 23, the pairs from -64 to +99, so not known.
  Seeds 1,317,461 to 1,317,575 and 1,316,686 to 1,316,691. Still open: the same with the safer council on both files (part C).
- The paid plan for that case is ready, reviewed and rehearsed, not launched (`runs/trainer_hands/full_size/`): 120 minutes, about $5.08, cap $7.

## The outside exam: the outside bot's file with the safer council passes, R4 with river search doesn't (24 Dec 2026, $2.95)

Two versions, against R4, on fresh cards. The outside bot's file (B) with our safer council on top, and R4 with search on the river. Rules and chances written before. Seeds 1,316,719 to 1,316,721. **`runs/exam/outside/RESULTS.md`**, plan in `PLAN.md` there.
bb/100 over R4 in the same seat, both tests together:

- **B with the council: adopt.** +0.85 ± 0.15 among strong files (all strangers to it), **+9.57 ± 0.32 at the weak tables**, clear in each test, nothing failed. fcpa6 wins +0.03 ± 2.72 more from it than from R+ (limit 10), wide-T far less.
- **The council brings the whole gain at weak tables** (+10.11 ± 0.31 on the same cards) and costs nothing among strong files (+0.06 ± 0.07). B alone is -0.55 ± 0.11 at the weak tables and +0.79 ± 0.13 among strong files.
- **R4 with river search: not adopted.** Nothing failed, no clear win: +3.34 ± 0.40 among five of R4, -1.74 ± 0.39 among five of the small stranger, +0.23 ± 0.22 among all strangers, +0.28 ± 0.22 at the weak tables.
- **Beside B0** (it decides nothing): B with the council is ahead at `formula` (+7.4 ± 1.2) and `learned` (+4.2 ± 1.3) and level at `amateur` (-1.6 ± 1.5). In the first exam B0 led R4 by 6.3 ± 0.8.
- **The exam is sound:** the four known bad versions refused, a second copy of R+ read 0, the known reading repeated.
- **Not seen by it:** B is public and can't be trained further; no bot of somebody else sat there; the attackers test the file and not the council; nobody who fakes weakness (in the lab +1.3 ± 1.1 on B, 5 are allowed).
- The owner was asked whether it becomes our bot. Nothing changes for our own files either way: they are compared with R4.

## A better guess of the others' hands for river search: three tries, all far from the bar (24 Dec 2026, $0)

Plan, results, raw lines: `runs/search_next/river/better/`. Tuning seed 1,316,692, the truth test's instrument, 8,571 rivers of two from five tables, every way of playing on the same rivers.

- **None comes near.** The bar asked for a third of what the wrong guess costs among strong strangers (0.9 to 1.6 bb/100). The best of seven settings wins back 0.13 ± 0.08 at any such table. All are 8 to 15 errors below it.
- The three: reading an odd raise only as "a raise"; the safeguard (safe re-solving: a wrong guess can't make us easier to beat than the file); less blind guess after known sizes, more after odd ones.
- **Stopped after the choosing step.** The long test (seeds 1,316,693 and 1,316,694) was not played: it could only have confirmed the fail. The plan had no such stop, the page says so.
- **On the outside bot's file river search still loses 2.1 to 2.3 to the plain file** with every candidate, and even the truth wins only 0.6 ± 0.4 there. One suspect left: the solve doesn't offer the raises that file makes. Not tested.
- Less blind guess wins 0.4 to 0.7 among copies and nothing sure among strangers. Not strength. Nothing is adopted.

## The limp review is answered: everyone may limp, with two raises the tree was missing (24 Dec 2026, $0)

All ten checks of 22 December's review are in. **`runs/s1b/limp_review/README.md`** is the answer on one page.

- **The choice, by the rule written on 23 December before the results:** MWI, today's `six-mwi`: limps from every seat, a pot-size raise in pots of three or more, and raises over limpers that grow with their number.
- **What limps alone do:** they win more from weaker players the longer the training (+2.59 ± 0.31 in the lab at 512M), and open a hole that doesn't close with training. Limping from fewer seats only avoids it.
- **What the two raises do:** the attacker's extra win falls from +6.87 ± 0.74 to +0.26 ± 0.73 at 256M. They cost 0.91 ± 0.12 of the 2.25 ± 0.12 that limps win at ten weaker tables.
- A small lab, one training of each tree at 256M. The six pairs with the new trainer ask the same tree again (`runs/trainer_hands/pairs/`).

## The bigger tree keeps its lead with the safer council on top: part C holds (24 Dec 2026, $0)

The six pairs of trainings again (bigger tree and today's, 128 hands a deal, 60 card groups, 40 minutes each), now with the safer council on both files. Rule written before: ahead by 2 errors over the exam's three weak kinds together.
200 sessions of 300 hands a kind with the council, 20,000 without, on each of six machines. Seeds 1,316,686 to 1,316,691. **`runs/trainer_hands/pairs/COUNCIL.md`**, bb/100, bigger tree minus today's:

- **It holds: +3.03 ± 0.45** (0.89 needed), ahead in every pair, +1.38 to +4.30. `formula` +4.16 ± 0.75, `amateur` +2.96 ± 0.92, `learned` +1.96 ± 0.48. By the plain chips +3.14 ± 0.56.
- **The council takes nothing of the lead away.** Without it the lead is +1.81 ± 0.09 on the same machines. The council adds +12.33 ± 0.30 to today's tree and +13.54 ± 0.32 to the bigger one.
- That it adds more to the bigger tree (+1.21 ± 0.46) wasn't the question, and two pairs show about none of it: not proven.
- **Not measured:** full-size files with 200 card groups, and the council among strong players on this tree.

## The safer council on the bigger tree's file: no trick pays, nothing lost among strong files (25 Dec 2026, $0)

The two free tests that the council passed on the other files, now on `six-mwi` (128 hands a deal, 60 card groups, 40 minutes; one new pair, because the six pairs' files are on other machines). Rules, sizes and the second trick were fixed before.
Seeds 1,317,781 to 1,317,800. **`runs/trainer_hands/council_tricks/README.md`**, bb/100:

- **The trick holds: +0.8 ± 0.5** over a session for the best of ten (upper 95% bound +1.7, 5 allowed): acts weak, then strikes as fcpa6 for as long as the account pays. Live -1.3 ± 1.5 and -1.7 ± 1.5.
- **Limps look less odd on this tree:** 43% of the councils are open after five limps, 74% after ten (77% after five on the outside bot's file). The cheapest other way, checking and calling at most one big blind, opens 80% after five. A strike wins as much as elsewhere.
- **Who leaves and comes back under a new name,** no bar: +2.7 ± 1.5 per 100 hands from one council alone, +10.2 ± 5.7 from five.
- **Among strong files it holds: +0.11 ± 0.12** in chips, -0.02 ± 0.06 priced, 1,200 sessions (above -1 after two errors). Half of them were among today's tree with the same card groups, an easy test. The small stranger alone: +0.22 ± 0.24 and -0.06 ± 0.13.
- **Not shown:** a second training, a full-size file, other attackers than fcpa6.

## The small bot for the play table: near R4 at weak tables, made in minutes (24 Dec 2026, $0)

The play table (`docs/PLAY_TABLE.md`) needs a strategy that the owner's laptop can make and hold. `engine/crates/play`'s `small-bot`: 10 card groups by the chance to win, `six-lean`, every hand at once, 6 million
rounds. The recipe of the council's lab stranger, without the checkpoint (1.9 GB, twice during a save). Only a size and a strength for a page, no version and no gate. Seeds 1,317,701 to 1,317,704, the exam's tuning seeds 1,316,654 and 1,316,655.

- **Size and time:** strategy 321 MB, card groups 138 MB, 1.7 GB of memory at the peak. 4 threads: 12.6 minutes beside other work, about 11,000 rounds a second on an idle machine.
- **At the exam's weak tables** (1,500 sessions of 300 hands each, bb/100): `formula` +24.3 ± 1.2, `amateur` +6.8 ± 1.5, `learned` +28.1 ± 1.4. R4 read +24.2, +12.8 and +34.1 in the first exam, on other cards.
- **Rounds:** 1 and 2.5 million on the same cards: `amateur` -0.9 and +2.4, the other two tables level with 6 million within 2 errors.
- **With the frozen "pays first" council on top** (100 sessions each, same cards): +14.6 ± 2.4, +14.0 ± 2.7 and +10.1 ± 2.2 more.
- **At the table:** five councils answer in 0.4 ms in the middle and 0.7 s at worst (4 busy cores), with 0.55 GB of memory, mostly the mapped file.
- **One of it among five B0** (2,000 deals, each in every seat, seeds 1,317,703 and 1,317,704): -5.1 ± 6.0. Mark 3 read +2.5 ± 3.2 and +8.4 ± 3.2 there. Too few deals to say more than "somewhat weaker".
- **The council's code was moved, not changed** (`Seated::answers`, so that it can also advise): 12 sessions of 300 hands at `learned` with main's code and with this one, the file and the council on it: every row the same.

## The next exam's kit judges two versions: the bigger tree's file, alone and with the safer council (25 Dec 2026, $0)

A kit, no strength result, and nothing launched. `runs/exam/next/PLAN.md` and `LAUNCH.md`.

- **Two versions, one exam, cap $4 as before.** `big-tree` is the plain new file. `big-tree-council` is the same file with the frozen council that passed on the outside bot's file, read in two steps through the plain
  file. A switch in `settings.json` turns it on, "no" until two free lab tests have passed. With "no" the plain file sees the same cards.
- **The outside bot plays through our own reader**, the same bot to the last digit. That saves its locked-up server and about 35 minutes, which pays for the council. The seven old tables are gone, after two exams as planned.
- **What each pair of verdicts means is fixed before any hand**, in the plan and in code with tests. A limit broken by the file refuses the council's version too, except at the weak tables alone. Which bot is fielded is the
  owner's word; one table sets it beside the outside bot's file with the council, from the second exam.
- **Time, estimated:** all that decides after about 86 minutes, or 117 at the lab's speed; the whole run about 136 minutes and $3.45. BR6 in the new tree is last and may be cut.
- **The chances, by the training's own plan** (`chances.py`): the file adopted 0.93, with the council 0.77, if it is 0.2 behind R4 among strong files, +2.4 at the weak tables. At 0.5 behind: 0.31 and 0.11. The loss among strong files decides.
- **A small whole run** with lab files, 81 minutes on 4 cores, tuning seeds 1,316,654 to 1,316,657: the job works from start to end, all four bad versions refused, `twin` 0, the known reading the same, the plain tables
  the same to the last digit with the switch on "no". Today's engine plays the frozen council's very hands: 528 sessions at 14 tables, the same as with the build it was frozen in.
- **Later that day:** the two free tests on the bigger tree hold, so the switch is on "yes". The engine with the play table (#383) and with the trainer's repair for many cores (#386) plays the council's hands to the last digit too, on new lab files (seeds 1,316,654 and
  1,316,655 again), 528 sessions each.

## The bigger tree's full-size training stopped itself: 64 cores do a quarter of the planned work (25 Dec 2026, $0.84)

No file and no strength result. `runs/trainer_hands/full_size/RESULTS.md`.

- **37,329 rounds a second on 64 cores, steady for 12 minutes.** Planned were 155,000, from 4 threads. The plan's floor is 40,000, so the job stopped, and the machine deleted itself.
- **Likely reason: a jam.** All cores pass the same few first decisions behind simple spin locks, 4.2 waits a round. On 24 December 32 cores were faster than 64 there.
- **Huge pages never worked on the rented machine:** 1 GB of 103. Its Linux 6.1 splits a huge page that is read before it is written. Our test machines have a newer one.
- **Next:** a repair of the trainer, a short speed test on 64 real cores, then the same training again, all inside the owner's $7 for it.

## Training on from a strategy file alone: strong enough, but the attacker wins more, so it fails its bar (25 Dec 2026, $0)

A lab test, nothing adopted. `runs/trainer_hands/train_on/README.md`; what it would take for the outside bot's file B is in `FROM_B.md` there. Seeds 1,317,601 to 1,317,700.

- **The question:** a file holds only the finished strategy. Can a training start from it, as if it had the numbers behind it? X is a file from the old way of training, 60 million rounds, stored like B, with holes. Then 1.5 million rounds of the new trainer.
- **The way that works on strength:** look up what real regrets look like, in a table learned on one small file whose real numbers we have, by the chance X gives the move and by what a short hold says about it. The ways known from the literature lost to X itself.
- **The bar, read once on four fresh trainings.** 1. Ahead of X among strangers: +2.10 ± 0.02, holds. 2. At least half of what X's real numbers give (+2.62 ± 0.02): 80%, holds. 3. fcpa6 doesn't win 2.5 errors more: **+6.07 ± 0.79 more, fails.**
- **Beside it:** the exam's three weak kinds +3.65 ± 0.25, at one table with X +3.17 ± 0.06, a training from nothing with the same rounds is 1.83 ± 0.03 behind X.
- **With harder holes** (5.5% of the decisions unanswered) it fails the second rule too: 41%.
- **Why, measured afterwards, no second try:** fcpa6 wins only 1.22 ± 0.62 more from a training from nothing than from X. From X's real numbers it wins 18.0 ± 1.2 more after 1.5 million rounds and 9.6 ± 1.2 after 4.5 million, from the file alone 4.4 and 2.6 ± 1.1 (one training).
  So it is the price of going on from an old file, not of the missing numbers. Three times the rounds lower it clearly from the real numbers (-8.45 ± 0.97), not clearly from the file (-1.77 ± 0.99). The pilot had chosen its settings by strength alone.
- **For the outside bot's file:** possible at about $7 for a billion rounds (estimated, at the repaired trainer's speed), but nothing to buy before a way holds against the attacker too.

## The trainer on 64 cores: the full-size run stopped itself, a new way to share the busiest rows, a speed test ready (25 Dec 2026, $0; the stopped run $0.84)

**`runs/many_cores/README.md`.** The full-size training of the bigger tree ran at 37,329 rounds a second on 64 cores, not the 155,000 planned, and stopped itself after 12 minutes by its own rule (40,000 at least). No file came of it.

- **Probable cause, not proven:** all threads queue for the same few rows, the first decisions before the flop: 4.2 waits a round. The memory also got almost no huge pages (1 GB of 22), which on that system comes from reading it before writing it.
- **Built, off unless asked for:** each thread works on its own copies of the busiest rows and merges them every 64 rounds; locks that hold up under many waiting threads; memory written before the first round.
- **Checked:** no update is lost, compared as whole numbers at every stop, save, resume and SIGTERM, and the tests fail when the merge is broken on purpose. One thread's run is the same bit for bit as before.
- **On 4 cores:** waits 0.30 to 0.02 a round, speed 4% lower (9% lower on 2 threads, the same on 1). There is no queue to cure there, so this says nothing about 64.
- **Next, ready and not launched:** `runs/many_cores/PLAN.md`, one 64-core machine for about 26 minutes, about $0.65, cap $1.50. Its rules are fixed: 150,000 rounds a second or more, and the training goes as planned.
- **The second start of the training is built too, and waits:** new sharing, one speed stop of 78,000, a name of its own, cap $6.15, dry run passed. The test's threads, rounds between two merges, memory and speed go in with one step, and nothing launches before. If the machine makes only 80,000 to 125,000 rounds a second, the file is worth what 62 to 97 of the 120 planned minutes were (`runs/trainer_hands/full_size/PLAN.md`).
- **What old numbers cost:** the threads play from copies that lack the others' last rounds. The loss hangs on how many times the busiest rows can change in a run. On a toy game it is about 40 / the changes. In poker, 64 threads that take turns on 4 cores for 5 million rounds lose 1.44 bb/100 to today's way with 76 changes, 0.57 with 305 and 0.18 with 1,221 (each ± 0.17, two trainings a lag, half of them by the manager on another machine). The full-size run has 272,000: at most about 0.02 (estimated).
- **On 4 threads with 1,221 changes** the new way is 0.19 ± 0.06 behind today's in four matches of the two against each other, so by the rule written before the runs it costs strength in a run that short (0.18 ± 0.18 over a stranger). With 19,531 changes 0.10 ± 0.06 is left: by the rule fixed beforehand (0.12) the loss fades, but narrowly, and it could still be a loss of about 0.1 that stays (`runs/many_cores/strength.sh`).
- **How often to merge** (every 64, 16 or 8 rounds) is chosen by the speed test: the fewest rounds within 3% of the best speed. Seeds 1,317,801 to 1,317,840.

## How much is left at weak tables, and what leaves it there: the four kinds should vote, not agree (25 Dec 2026, $0)

Our council plays another move than the file's only if all four kinds of model say that it gains. How much would somebody win who knows the very players, and what do we lose on the way? All on the same cards, each other move priced against the
very players. bb/100 more than the plain file, sessions of 300 hands, two lab files. Seeds 1,317,721 to 1,317,780. **`runs/council/room/README.md`**, plan and every change in `PLAN.md` there.

- **The ceiling:** +259 ± 5 at the three weak kinds together, for knowing how they play and never their cards. The same on a second training. Today's safer council: +12 ± 2.
- **The dearest step:** our models aren't the right people, 106 ± 8 (and 49 ± 7 for the right maker with other people). **Then our own caution:** all four kinds must agree, 64 ± 6. One error off, the hedge, the gate and the account together 25.
- **More than half of it is on the flop,** and most in betting more, with weak hands (+68) and good ones (+42).
- **More hands alone don't help:** without caution the four kinds win as much in hands 1 to 30 as in 101 to 300.
- **The proposal:** the plain average of the four kinds decides, all other cautions stay (`salt=1&home=seat&pays=0.06&credit=7.5&agree=off`). It leads the safer council by +25 ± 3, on the second file by +28 ± 3, at the blind kind by +33 ± 6, among very loose players by +19 ± 6.
- **Confirmed on fresh cards,** without the kind of model that knows the players: **+11.2 ± 1.6**, 160 sessions a kind, rule written before. Nearly all of it at the formula players (+32.2 ± 3.6); learned +3.0 ± 1.3, amateurs -1.7 ± 3.0.
- **The other candidate,** one pot of all models weighted by fit, passed the same tests and lost the choice by 12.2 ± 4.0.
- **B0 still leads at very loose tables:** +56 ± 2 more than the plain file, the proposal +42 ± 6, the truth +259 ± 13.
- **Not tested: safety.** It plays another move than the file's in 12 to 17% of its moves, today's in 3 to 4%. Next: somebody who fakes weakness (5 bb/100 allowed), five strong strangers, the outside bot's file, a fresh blind kind. No new version, nothing adopted.

## The outside bot's file in a seventh of the room, without changing one answer (25 Dec 2026, $0)

- **The file B, 28.3 GB, now also comes as 4.22 GB.** The old one keeps an 8-byte key for every entry. The new one keeps every betting line once, with its card groups and their chances. Nothing is rounded.
- **Exactly the same:** all 2,375,883,342 entries, one by one, and nothing more in the new file. 2,131,814 decisions against the bot's own server, 6,000 plain and 240 council sessions, 1,100 attackers' deals: no
  difference.
- **Faster where memory is short.** The council on B, 8 sessions with nothing read before: 20 s instead of 129 on a machine with 16 GB, 18 s instead of 276 with 6 GB free.
- **Making it:** 34 minutes, 9.5 GB of memory, no disk but the result. Made again straight from the download (48 minutes), it is byte for byte the same. So a Mac with 8 GB can use it but not make it.
- No strength question was asked, nothing is adopted, and no part of B is in the repository. `runs/outside_bot/SMALL.md`; seeds 1,316,902 to 906 and 912, and the exam's tuning seed 1,316,672 again.
- **Their biggest file** would shrink from 170 GB to about 26, an estimate. A plan only: `runs/outside_bot/BIGGEST.md`.

## The trainer on 64 real cores: six times faster than before, and no update missing (25 Dec 2026, two runs, $0.54)

**`runs/many_cores/RESULTS.md`.** The speed test of the entry before. Its rules were fixed beforehand. **The answer: train as planned.**

- **The new way does 224,000 to 266,000 rounds a second on 64 cores**, where 150,000 were needed and 155,000 planned. Today's way does 34,000 to 51,000, and is nearly three times as fast on 32 threads as on 64.
- **The jam was the cause:** 88% of the time of today's way goes into waiting for locks. In the new way it is 5%.
- **The training would get** 62 threads that merge every 64 rounds, with the memory written first: 1.6 billion rounds in two hours, not 1.1.
- **The first run still said "don't train", by the rule that one missing update is enough:** 0.04% of the regret units weren't in the rows. Not one of 2.2 billion strategies was missing.
- **The count was at fault.** A stored regret ends at -2^31 units, and at 100 units a big blind five million rounds get there. One single thread, which nobody can clash with, "loses" regrets in the same way when the end is near, and nothing at 1 unit a big blind (`runs/many_cores/count/`, $0).
- **The second run, at 1 unit a big blind and with nothing else changed:** 0 of 2,064,394,395,876 regret units missing, 0 of 2,184,954,749 strategies, and every speed of the new way within 3% of the first run. The rule was the same.

## Does training past 3 rounds a situation still pay? Yes, in the lab (25 Dec 2026, $0)

- **Question:** the next full-size training would see every situation about 3 times. Would more bring anything? One long training with today's trainer at lab size (10 card groups, 1,132 million
  rounds), read at 1.5, 3, 6 and 15 rounds a situation against two strangers from the new trainer. Four matches a file, 8 million deals each, on the same deals.
- **Read by the rule written before the training: still pays.** 3 to 15 rounds: **+1.28 ± 0.06 bb/100**, 21.9 errors (the bar: 0.4 and 2.5 errors). Every match alone says the same (+1.14 to +1.42).
- **A doubling brings less each time:** +1.01, then +0.70, then +0.44 (errors 0.03 to 0.05).
- **Not in the error: the luck of a training.** Files of one recipe have differed by 0.3 to 0.5. A second training came out **0.08 ± 0.07** (1.5 rounds) and
  **0.06 ± 0.05** (3 rounds) from the first: next to no luck seen. It is one pair only, so 0.3 isn't ruled out. Not shown: that 200 card groups behave the same.
- **Weaker tables (reported only):** 3 to 15 rounds brings +5.2 ± 0.5 on average over ten. Nearly all of it comes from three tables of made-up weak players (+11 to +25). The two of average real people
  gain 2 to 3 (2.4 and 3.3 errors), the other five show nothing.
- Adopts nothing. `runs/trainer_length/README.md`, seeds 1,316,923 to 1,316,930.

## The bigger tree at full size: trained in two hours, 0.64 ahead of R4 beside it (25 Dec 2026, about $4.2)

**`runs/trainer_hands/full_size/RESULTS.md`.** The second start. 1,438.5 million rounds with the new trainer on the repaired 64 cores, no Spot stop. **Its exam runs since 08:22 UTC** (cap $4). Nothing is adopted.

- **Beside R4, both seatings:** +0.40 ± 0.14 bb/100 after 409 million rounds (half an hour), +0.76 after 818, +0.57 after 1,128, **+0.64 ± 0.14 at the end**. Both files sort cards the same way, so this isn't called strength.
- **After 818 million rounds no more gain can be seen in this match.** Whether that's true or the match is blind to it has to be known before anybody buys more rounds.
- 227,144 rounds a second, 110.8 GB of memory, the highest number at 7.5% of the largest.

## Four more hours for the bigger tree's file: ready, and the advice is not to buy (25 Dec 2026, $0)

**`runs/trainer_hands/full_size/LONGER.md`,** the lab in `longer/README.md` beside it. A kit that lets the same training go on from its own last checkpoint: 4.3 billion rounds in all, $8.66, cap $9.95. Nothing is launched and nothing adopted. Seeds 1,317,827 to 1,317,840.

- **The advice: don't buy.** By the first run's own files four more hours bring about +0.1 bb/100, by training alone +0.23 to +0.47. My best guess is +0.15 (0 to +0.3). The exam compares it with `big-tree` now and would pass it with chance 0.01, over the whole range 0.03. An even chance needs +0.44 (`longer/chances.py`).
- **A cheap question first, about $0.45 as a step of another rented job:** the first run's four files at nine of the exam's tables, on the same cards (`longer/four_files.py`, tuning seed 1,316,658). It could still change the advice (+0.20 or more, last file over second, among strangers, or +0.5 at the weak tables), and it says whether the next training needs two hours or one. The whole rule was written before anybody played.
- **The exam's figures speak against "a match beside R4 is blind":** the last file is +0.69 ± 0.15 over R4 beside R4 and +0.34 ± 0.08 among the three strangers.
- **Going on costs nothing** (real cards, three players, all 200 card groups, two trainings a way, rules written first): against a training planned that long from the start **-0.03 ± 0.02**, with a unit four times as coarse, which leaves room for larger numbers, **+0.01 ± 0.02**. The last doubling brought +0.61 ± 0.02.
- **The floor under the regrets costs strength once the largest regrets reach it:** 0.33 ± 0.02 bb/100 with the floor at half of the largest regret, and it doesn't fade with length. Lowering it on the way wins two thirds back. In the full-size run it was still far enough away (1.9 times), in a longer one it wouldn't be, so the kit lowers it.
- **The attacker finds no more in a file that went on:** fcpa6 wins 0.89 ± 0.74 less than from the file before, and 2.40 ± 0.73 less than from one planned that long (three players, two trainings a way, rule written first). So the harm in `runs/trainer_hands/train_on/` came from its way of going on.

## A second file for open hands, at full size: the kit (25 Dec 2026, $0)

**`runs/trainer_hands/second_file_full/README.md`.** `big-tree`'s training with weak players at the practice table (`"weak_seats"`), for another purpose: this file never plays alone. The council would take it for a hand only when everybody still in is surely unlike us and has paid for it. **Not launched, $0:** the lab of the two files (`runs/council/two_files/`) decides whether it is bought and chooses the form. 818 million rounds, about $4, cap $5.00. It adopts nothing. Seeds 1,318,276 to 1,318,295.

- **Other stops.** None for a seat lost among strong players and none for what attackers win. Those for speed, time and the cap stay, and a file that isn't clearly ahead of `big-tree` at the exam's three weak kinds is broken and ends the run.
- **Measured instead:** what fcpa6, off6 and trap6 win more from it than from `big-tree`, on the same deals. The council's job sets the price of an open hand from them, and from BR6 on this file, its own first step.
- **A practised file needs its rounds more than `big-tree` did** (a lab test, 20 card groups, three trainings, bb/100 at the three weak kinds). The doubling from 3 to 6 million rounds brings +1.64 ± 0.15 with nobody weak, **+3.88 ± 0.18 with a chance of 0.2 and +5.12 ± 0.21 with 0.4.** So half the length would save $1.10 to $1.30 and may cost 0.4 to 1.8 at the weak tables, and 818 instead of 1,190 million costs 0.1 to 0.8 (estimates).
- **Both files fit on one machine:** 33 GB raw, shared by all programs, of 134. The small form's builder takes such a file as it is, every number the same. It gets 1.3 to 1.4 times as big as a plain one in the lab.
- **`TD` or `GR`, not all four kinds:** after all four no weak table of the exam is honest for the file any more, and the form step refuses it. `result` prints the honest tables apart.
- **It can't run out of memory,** however many places the weak players lead it into: all 99.0 GB of numbers are written before the first round, 110.9 GB in all, of 134.8.
- **New in the engine:** `trainer exam`, the exam's own program inside the rented machine's program (`engine/crates/exam/src/cli.rs`). It plays the weak tables beside the training, on tuning seeds only.
- **The dry run passed at the first try** on the real engine and the real tree with 10 card groups: three weak tables, three attackers, one Spot stop. A second one passed with the disk kept and the training cut at the cap.

## The next tree at full size: the kit (25 Dec 2026, $0)

**`runs/next_tree/full_size/README.md`.** `big-tree`'s training once more in a tree that knows more bet sizes (`wide`, or `between` as a second file beside `big-tree`; 11.4 billion places for a number instead of 8.25). **Not launched, $0:** the lab said no to both forms (18:00 UTC, `runs/next_tree/`): `wide` is 0.40 ± 0.15 behind at the strong tables, `two` 1.10 ± 0.13. The kit is parked, and its form is empty. 818 million rounds, about $6.05, cap $7.50: `big-tree`'s own last 620 million rounds brought nothing (`runs/exam/after2/RESULTS.md`). **The whole answer costs about $12 to $13:** the exam (about $4) and BR6 (about $2 to $2.70) come after it, and only the exam can say whether the file is better.

- **It needs the machine with 256 GB:** 137 GB of numbers, about 152 GB in all (estimated).
- **Saved states no longer have to fit on the disk four times.** The trainer looks for room and puts a save off while there is none (`CHECKPOINTS_ON_DISK` in tools/cloud). A second thread writes them, 1.5 times as fast, the same bytes.
- **Speed:** `wide` makes about 0.77 of today's rounds a second, `between` about 0.89 (4 threads, 10 card groups, 100 seconds from nothing).
- **A second attacker plays the last file:** off6, who also raises half the pot and two pots. It stops nothing.
- **The dry run passed with both trees,** the second attacker included. The first try found that a strategy file didn't look for room on the disk; it does now. The real tree with 200 card groups was trained for 60 rounds here, and its strategy file (22.8 GB) has every touched number right.
- **Two fresh readers found seven and ten things.** The worst are fixed: the second attacker lacked its play before the flop, and every good run would have ended as failed. The last figures of a run that is cut off could stay behind on a stopped machine. And hours of waiting after a Spot stop could cost the last file.
- **One change in tools/cloud helps every job:** a finished run's small results go up beside a big upload, not behind it.
- **What the kits share is one module now** (`tools/full_size/kit.py`, `rehearsal.py`).

## Weak players at the practice table, at full size: the kit (25 Dec 2026, $0)

**`runs/trainer_hands/weak_seats_full/README.md`.** `big-tree`'s two hours of training once more, with one change: with a chance of 0.1, and for a whole deal, each other seat is one of the council's models of weak players (`"weak_seats"` in the trainer's spec, the new program `engine/crates/trainer`). About $4.60 to $5.30, cap $6.00. **Not launched, $0:** the free check chose no form (13:35 UTC, `runs/trainer_hands/weak_seats/`). fcpa6 won 7.5 ± 1.4 more from the file with a chance of 0.1, where 4 was allowed. The kit is parked, and its setting is off. Seeds 1,318,276 to 1,318,295.

- **Off, it is today's trainer,** bit for bit, with 62 threads and their own copies. On, no update is lost on 64 threads, and a restart keeps its weak players or is refused.
- **About 17% fewer rounds in the same time** (18% in two trainings of 9 minutes on 4 threads). So the last file comes after 1,190 million rounds, not 1,438.5: the same time as `big-tree`, not the same rounds.
- **More situations met, but no more memory:** all of it is taken and written before the first round. The weak players take 0.13 GB.
- **New stop: the attacker.** After each file fcpa6 plays 600,000 deals against it and against the finished `big-tree`. The run ends if it wins clearly over 8 more from the first file or 5 more from the second.
- **The dry run passed:** two machines, one Spot stop, three files with the right checksums, on the bigger tree with 10 card groups. A fresh reader looked at the differences; the findings are fixed.
- **The job is general now** (`tools/full_size/job.py`): one new file beside a finished one, whatever the one change is.

## A trembling hand at full size: the kit (25 Dec 2026, $0)

**`runs/trainer_hands/tremble_full/README.md`.** `big-tree`'s two hours of training once more, with one change: the others at the table make a random move now and then (`cfr::Tremble`, `"tremble"` in the trainer's spec). About $4.20 to $5.00, cap $6.00. **Not launched, $0 spent:** the free check failed its own rule (`runs/trainer_hands/tremble/`, below). The kit is parked, and its job lives on in the next one (`runs/trainer_hands/weak_seats_full/`).

- **Off, it is today's trainer:** the trainer from main and this one wrote the same checkpoint and files, with 62 threads and their own copies. On, no update is lost on 64 threads, and a restart trembles on.
- **No cost in speed that 4 threads can show** (15,300 rounds a second without it, 14,500 to 15,500 with it, the legs differ by up to 30%). 82.7% of the visits fall outside the threads' own copies, with it and without.
- **Same rounds as `big-tree`**, so that the exam compares two files that differ in one thing. Each early file plays the finished `big-tree`, and each seating is read by itself.
- **The dry run passed:** two machines, one Spot stop, three files with the right checksums, on the bigger tree with 10 card groups.
- **The open risk:** somebody who doesn't err may take more from a file that learned among players who do. BR6 in the same tree, for both files, is what can show it.
- **The price doesn't grow with more training** (a lab at three players, `grows/` there, read at 16:22 UTC): for the hand of 0.005 it is -0.36, -0.81 and -0.29 ± 0.04 after 0.25, 1.25 and 6.25 million rounds, for 0.02 it falls from -3.43 to -1.82. fcpa6 wins 2.36 ± 0.93 more from the longest files with 0.005, as in the free check. The kit stays parked.

## Reading weak players better: corrected models help a little, and only where we don't know the maker (25 Dec 2026, $0)

The four kinds of model in our council aren't the right people, and weighing them by a session's notes is worse than their plain average. Can the notes be used better? First by bits (how well a player's moves are foretold), then in chips, priced against the very players. bb/100, tuning seeds only, 1,317,881 to 1,317,940.
**`runs/council/reading/README.md`**, rules and every change in `PLAN.md` there.

- **Softer weights** (between the average and the pot): a few bits, no chips (+2 ± 7 at our own players), and up to 286 less when the kinds are weighed by fit as well.
- **Fitted models** (`pull=B:A:F`: every model is corrected towards how often this player folds, calls and raises). The first setting had the fewest bits and lost 37 ± 7.5 to the average at the exam's tuning players. The second, a floor of 0.03, chosen at our own players:
  - no caution, without the related kind of model: +19.8 ± 6.5, then **the repeat fails, +7.5 ± 5.3**;
  - **with today's caution +11.8 ± 3.0, with the account +7.7 ± 2.5**, 80 unread sessions a kind, rule written before, without the related kind. Most of it at the formula players;
  - **with all four kinds nothing shows:** +0.9 ± 4.0, with the account +3.7 ± 3.0. At `gut` +0.9 ± 8.3 and +14.2 ± 7.4, one reading.
- **Bits:** the right maker loses 0.12 a decision, our average 0.35, the fitted models 0.01 less than that. The right maker is that far ahead before the first hand. So it matters who our models are, more than what a session tells.
- **A related kind in the vote** is worth +27 ± 4 with the usual caution, +13 ± 3 with the account.
- **A trap:** bits from sessions of the plain file miss what people do against the council's many raises. Bits from sessions that the council plays are a little better, and chips have the last word.
- **Not built:** a learned reader (one network, trained on many makers and recorded hands). A guess: 10 to 15 with the account if it closes half of the open bits. Proposed first: more makers of our own.
- **Not tested: safety.** Corrected models are easier to fool: ten faked folds in a row move a model from 50% to 79%. Nothing is adopted, every switch is off by default.

## The council's version after the next one: neither single people nor single people with fitted models passed (25 Dec 2026, $0)

**`runs/council/after_next/README.md`.** V1b (`agree=off&bluffs=agree`) against X1 (the same with 200 single real people as a fifth kind) and X2 (X1 with `pull=1:1:0.03`, models fitted to each player). Rule, sizes and seeds (1,318,461 to 1,318,520) written first, each candidate at its own safe price, 680 fresh sessions of 300 hands, read once. bb/100, priced. The figure that chooses is half the folk, half the mean of the four other places; the bar was 2.5 errors over V1b.

| | Price | Less V1b | In errors |
| --- | --- | --- | --- |
| X1 | 0.16 | +1.8 ± 1.2 | 1.5: no |
| X2 | 0.17 | +3.4 ± 1.5 | 2.3: no |

- **X1's no is a real one:** a true lead of +5 would have passed with a chance of about 0.95.
- **X2's no is a narrow one.** What it adds over X1 is the fitting (+1.6 ± 1.5 over all, +4.1 ± 1.3 over V1b at the learned players, where single people sit out). That split was looked for afterwards, so it is asked again alone on fresh cards: `runs/council/fitting/`.
- **V1b here weighs an agreed bluff the first way** (by the average of the kinds). Main weighs it by the kind that sees the least since commit 5903579d0. So these prices aren't carried over.

## What the exam would see of the next council: a clear lead, but the amateurs may stop it (25 Dec 2026, $0)

1,200 sessions of 300 hands at the exam's three weak kinds, lab file, both councils with all four kinds of model as an exam seats them, seed 1,316,680, planned before the first figure, read once. It decides nothing. **`runs/council/next_version/EXAM_KINDS.md`**, bb/100:

- **The next council (no extra bluffs, price 0.15) minus today's: +6.1 ± 1.2 over the three kinds.** Formula +8.8 ± 2.1, learned +11.6 ± 2.1, amateur -2.1 ± 2.1.
- **The exam lets no weak kind fall behind by 2 or more, its error included.** With these figures its own reader would adopt the next council about one time in four, and the true figure at amateurs decides: 0.96 at +1, 0.76 at 0, 0.27 at -1, 0.02 at -2.
- So the chance rule for buying the exam is worked out by kind from now on, not from the mean.
## A fifth kind of model for the council, made of single people: not shown at real people, so it stays out (25 Dec 2026, $0)

**`runs/council/people/README.md`.** 200 single people learned from five other sites, as a fifth kind beside our four. Rules and seeds (1,317,986 to 1,318,045) written first, every figure read once. bb/100, priced, 80 sessions of 300 hands a place, the usual caution, price 0.06.

- **At the folk's tuning people the average of five wins 2.6 ± 3.2 more than the average of four** (+36.7 ± 5.3 against +34.1 ± 5.4). 2.5 errors were asked, so it stays out. Even the folk's own network, a ceiling, brings only +6.3 ± 3.6. The 600 tables beside B0 weren't played.
- **Elsewhere it doesn't hurt, it helps:** +7.5 ± 2.1 over formula, amateur, learned and `gut` (+1.8, +10.7, +14.7, +2.7). It is a relative at the learned kind; without that place +5.1 ± 2.6.
- **More played-out hands don't help a council with caution:** four times as many, -1.5 ± 3.7. Without caution +24.5 ± 8.0.
- **Knowing the five exactly is worth much more:** 42.4 ± 9.1 over the average of four with the same number of hands in all, both without caution.
- **In bits it is by far the best guess at the folk:** 0.083 lost alone, 0.202 for the average of four, 0.066 for the right maker. That this doesn't show in chips is the open question.
- **Bugs and guards:** notes on paper now keep what a player has been through, or a council with single people would play another move after them (5 of 103). The exam's list of files that must not change after a freeze has the new crate.

## The new council on the outside bot's file, against single real people: +3.4 ± 2.2, not shown (25 Dec 2026, $0)

600 tables of 300 hands, seed 1,317,844, tuning people, planned before the first figure, nothing chosen or adopted. **`runs/council/folk/ON_B.md`**, bb/100:

- **The average with its safe price (0.24) minus today's safer council, on B: +3.4 ± 2.2** (1.6 errors). On a lab file it was +7.4 ± 2.3 at the same tables.
- B alone +20.3 ± 2.7, with today's council +37.1 ± 2.7, with the new one +40.5 ± 2.9. At the price of 0.06, which isn't safe, +50.8 ± 3.0. B0 won +45.3 ± 3.0 there.
- **Tables 600 to 999 on their own, later the same day: +8.4 ± 3.0;** all 1,000: +5.4 ± 1.8. The answer fixed beforehand stays the 600's. Over all 1,000 B0 is 6.2 ± 2.6 ahead of the average at 0.24 on B, 11.6 ± 2.5 ahead of today's council there.
- Whether 0.24 is safe on B was not asked.

## The new council can be milked at today's price; without extra bluffs it is safe at 0.15 (25 Dec 2026, $0)

**`runs/council/room_safety/README.md`**, on the bigger tree's lab file. Every rule and size stood there before the first counted hand, and each part was read once, but the best trick on paper, whose first sample was too small. Nothing adopted.

- **The average of the four kinds without agreement, at `pays=0.06`: stop.** Five open councils lose +0.92 ± 0.13 big blinds a hand to `trap6` and +0.48 ± 0.12 to `fcpa6`; an open hand costs a faker 0.30. Today's council loses +0.30 ± 0.07 and +0.11 ± 0.05 (16 sessions).
- **A safe price** (the loss and two errors, divided by five): the average 0.24, with two errors off a gain 0.21, no extra bluffs and no extra folds 0.16, **no extra bluffs 0.15**, today's 0.09.
- **Weak tables, 80 sessions a kind, minus today's council, all four kinds:** no extra bluffs at 0.15 **+9.2 ± 2.0**, the average at 0.24 +3.2 ± 2.0. Over the first three kinds, the exam's, +1.2 ± 1.8 and -2.9 ± 1.8 (bb/100; corrected on 25 Dec, they stood here three times too large, as blinds a session of 300 hands). The best of five on these cards, so it has to repeat on fresh ones.
- **The best trick on paper, 4,000 sessions of acting weak:** every version at its safe price is below the bar of +5 bb/100 (upper bounds +1.2 to +1.5; today's at 0.06 +2.8). The average at 0.06 isn't (+13.0 ± 6.7).
- **Who calls everything never gains,** against any version.
- **Not covered: an attacker who plans a whole session ahead.** Next: the real file, on a rented machine (`runs/council/next_version/council_1/`).
- Seeds 1,317,941 to 1,317,980, players 1,316,696 and 1,316,697.

## The council without extra bluffs against single real people: 12.1 more than today's at its safe price (25 Dec 2026, $0)

**`runs/council/folk/README.md`, "A third look".** The same 600 tables and cards as below, planned before the first figure, read once. It decides nothing.

- **The average of the four kinds that never adds a bluff, at its safe price of 0.15, wins 12.1 ± 2.2 more than today's council** (+44.2 ± 2.8 against +32.1 ± 2.8), level with B0 (+45.3 ± 3.0). At 0.06, not safe, it is 16.7 ± 2.5.
- Leaving the bluffs out costs about 4 of the 20 that the average brings, the higher price for the average alone costs 13.

## The new council against single real people: 7.4 more than today's with a safe price, 20.3 without (25 Dec 2026, $0)

**`runs/council/folk/README.md`, "A second look".** 600 of the same tables, four versions on the same cards, planned before the first figure, read once. It decides nothing.

- Today's safer council +32.1 ± 2.8 bb/100. **The average of the four kinds with its safe price (0.24) wins 7.4 ± 2.3 more, at today's price (0.06, not safe) 20.3 ± 2.7 more.** At +52.4 ± 3.0 that one is the first of ours that isn't behind B0 (+45.3 ± 3.0 at the same tables; the lead of 7 is about 1.7 errors, so not clear).
- A safe price for today's council (0.09) costs only 1.3 ± 0.4.

## Today's safer council against single real people: 18.9 more than its file (25 Dec 2026, $0)

**`runs/council/folk/README.md`.** A first look, planned before its first figure, that decides nothing. The tuning people of the folk (below), 1,000 tables of 300 hands, seed 1,317,844, a lab file with all 200 card groups.

- **The safer council wins +18.9 ± 1.2 bb/100 on top of its file** (+30.1 ± 2.2 against +11.2 ± 2.2), from people that neither the council nor its models were made with.
- **B0 still wins more there: +45.7 ± 2.2.** Real people limp a lot, and this file knows limps from the small blind only. To be played next: files that know limps from every seat.

## A new kind of weak player, made of single real people: the folk (25 Dec 2026, $0)

A judge for an agent that adapts to weaker players, written without knowing how that agent works. Crate:
`engine/crates/folk` (README for the tables, `DECISIONS.md` for what was decided before any figure and what changed).

- **What it is**: five invented people a table. One small network gives fold, call or raise and the size from the spot, the
  player's own cards, their mood and a style of 32 numbers. Styles were fitted to single real people, then smoothed
  into two or three bell curves. New people are drawn from those. No row of any real person is kept.
- **Hands**: the HandHQ part of Zenodo 13997158 (CC BY 4.0), July 2009, six players, $1 to $10 a big blind. No file and
  no person the exam's ranges used. 1,664 people for tuning, 1,778 others for the sealed range, 866 in no fit.
- **Bits to foretell a hand of the 866** (117,763 hands, errors by person): this model 1.418 ± 0.024. One style for
  everybody needs 0.132 ± 0.004 more. The exam's own 12 types need 0.124 ± 0.006 more, and 12 types learned from the same
  people 0.084 ± 0.003 more.
- **Spread between people** (what repeats between two halves of a person's hands): 80 to 110% of the real one in fifteen
  habits. They play 36.7% of hands (real 35.8%), spread 13.7 (real 13.8).
- **Solid players**: 25.0% of the seats in tuning, 15.2% in the sealed range. Everybody else is weak.
- **Moods**: people play looser after a big loss (+2.6 ± 0.35 points) and while they are down (+1.3 ± 0.21). That is in.
  Long rows of folds and big wins change next to nothing.
- **What simple players win** (seed 1,317,844, 1,000 sessions of 300 hands, bb/100): `tag` +27.2 ± 1.8, `b0` +45.7 ± 2.2,
  somebody who calls everything -1,109 ± 9, a very small strategy file +7.2 ± 2.2
  (8 million rounds; at the exam's learned players the same file wins +29.1 ± 1.9). These people limp a lot, and the small file
  knows little about limped pots.
- **Speed**: five of them play 300 hands in 20 to 24 ms on one core.
- **Weak about it**: no stacks in the hands, so everybody plays as if 100 big blinds were normal. Nobody from tables under
  $1 a big blind. They limp a little too often (23.8%, real 21.2%). Cards were seen only at showdowns, so bluffs are the
  least sure part.
- **Seeds**: 1,317,841 to 1,317,860 tuning, 1,317,861 to 1,317,880 sealed. Nobody has played the sealed ones.

## The new attacker against the safer council on the outside bot's file: exactly on the line (25 Dec 2026, $0)

- **`trap6`** checks and calls on the flop and the turn, lets the council bluff, and bets on the river. On our lab file it wins +0.298 ± 0.066 big blinds a hand from five open safer councils; an open hand costs a faker 0.30.
- **On B: +0.301 ± 0.020** (100 sessions of 300 deals from six seats, read once). By the rule written before, the plain figure decides: a strike pays for itself, by 0.001. `fcpa6`: +0.096 ± 0.034, it doesn't.
- **Worth to a faker, on paper:** +2.1 ± 0.2 bb/100 over a session, mostly the credit; +5 is the bar of the council's test of tricks. But no reserve is left. A price of 0.07 instead of 0.06 an open hand would cover it with one error to spare; its cost at weak tables isn't measured here.
- `trap6` is also better than `fcpa6` against B alone: 0.524 ± 0.021 against 0.433 ± 0.024 a hand from five of them.
- Nothing adopted. `runs/outside_bot/council_on_b/trap/README.md`, seeds 1,317,981 to 1,317,983.

## Somebody who plans a whole session around the council's account: every price so far was too low (25 Dec 2026, $0)

**`runs/council/planner/README.md`**, on the bigger tree's lab file. The attacker knows our file, the council's play, its notes and its account, but no hidden card. Figures are what they win more from five councils than from five plain files, bb/100 over a session of 300 hands. The bar: the upper 95% bound under +5. Nothing adopted.

- **No way of paying is a bargain by itself.** A player who counts what every move will be booked for gets 1.3 to 1.5 blinds in the books for each blind truly lost; who limps, calls small bets or raises small gets 0.1 to 0.45 (300 sessions each).
- **The best plan is no plan:** play one's best all the time and strike whenever the account covers a hand. It lives on the credit of 7.5 and on an account that forgets bad luck, because it never goes below 0. A plan worked out hand by hand did no better on fresh sessions.
- **V1b at 0.15: +4.9, upper bound +8.5. Today's council at 0.06: +5.7, upper bound +10.9.** Both miss the bar. If strikes are worth two errors more than measured, paying on purpose begins to pay, and the bound counts that.
- **The best strike stays `trap6`:** +0.623 ± 0.077 big blinds an open hand at V1b, 16 sessions. wide-T wins 0.68 ± 0.34 less from open councils than from plain files.
- **Live, 40 sessions of V1b at 0.15:** +7.6 ± 4.1, open in 7.4% of the hands, as on paper.
- **What mends it:** a price of 0.20, or an account that may go below 0 at 0.17 (new word `debts=on`, off by default). 
- **The account chosen for the next version (`ACCOUNT.md` there): a credit of 5 instead of 7.5, at 0.19.** Four forms, each at its lowest safe price, 80 sessions at each of five weak kinds, priced, more than the plain file: +26.1 ± 2.0 for it, +24.0 ± 1.9 as it is at 0.20, +23.3 ± 1.8 with both changes at 0.16, +22.1 ± 1.8 with debts at 0.17. The lead comes from `gut`; without it the four are level. Its safety costs nothing we can see (+0.3 ± 1.3 beside V1b at 0.15).
- **But today's council (+18.3 ± 1.3) is only beaten at the two kinds that were written blind** (`gut` +36.0 ± 7.2, `folk` +8.3 ± 3.5). At the exam's three kinds the new form is -1.6 ± 1.9, at `learned` -5.9 ± 2.2.
- **Its test on fresh cards, three machines with a lab file each, 120 sessions a kind (`V2_TEST.md`): passed.** +7.7 ± 1.4 over today's council over the five kinds, +0.9 ± 0.6 over V1b at 0.20, nowhere behind by 2.5 errors (`amateur` -6.2 ± 2.8, `learned` -1.8 ± 1.3, `formula` +5.2 ± 3.0, `gut` +31.1 ± 4.7, `folk` +10.0 ± 3.1). V1b at 0.20 fails the same rule at `amateur` (-7.5 ± 2.8). Both tests together: `learned` -3.5 ± 1.2, `amateur` -5.7 ± 2.4, the exam's three kinds -1.2 ± 1.2. So what V2 brings is safety and unknown kinds, not a better exam. Live against the planner, 40 sessions: -5.2 ± 3.9, upper bound +2.5, open in 5.0% of the hands.
- **On paper, a second file that plays a hand alone out of the same account** is safe at 0.035 beside V2's 0.19 if it gives 0.137 ± 0.014 a hand (`TWO_MODES.md`).
- Seeds 1,318,561, 1,318,563, 1,318,564, 1,318,566; tables on players 1,316,671 and 1,317,849, cards 1,318,601 to 1,318,610.

## The third exam: our own bigger bot passes, alone and with the safer council (25 Dec 2026, $2.09)

The bigger tree's full-size file (`big-tree`), and the same file with the safer council on top, against R4 on fresh cards. Rules and chances written before. Seeds 1,316,713 to 1,316,715. **`runs/exam/next/RESULTS.md`**, plan in `PLAN.md` there.
bb/100 over R4 in the same seat, both tests together:

- **`big-tree`: adopt.** +0.51 ± 0.10 among strong files (strangers alone +0.39 ± 0.12), +2.44 ± 0.13 at the weak tables (`formula` +3.36, `amateur` +3.55, `learned` +0.39 ± 0.22). fcpa6 wins 1.21 ± 2.88 less than from R+, wide-T 1.20 ± 4.19 more.
- **With the council: adopt.** +0.56 ± 0.12 among strong files, **+15.21 ± 0.54 at the weak tables** (+17.07, +17.50, +11.06), the most of any version so far. The council itself adds +12.77 ± 0.53 there and +0.05 ± 0.06 among strong files.
- **Head to head the outside bot stays ahead:** one `big-tree` among five of it -1.29 ± 0.32, one of it among five of `big-tree` +1.27 ± 0.31. R4 was 1.58 behind in the same seat.
- **Beside the outside bot's file with the council** (second exam, other cards): level among the three strong files that sat in both (-0.23 ± 0.20), 5.64 ± 0.63 ahead at the weak tables.
- **BR6 in the new tree didn't play:** it stopped at once on a bug (`blueprint respond` kept the file's 128 hands a deal). Repaired, with a test; it plays in the next rented job if the owner approves that one. The dry run missed it because its stand-in file was trained the old way.
- **Beside B0, on the same cards:** with the council +12.6 ± 1.7, +6.0 ± 2.1 and +5.9 ± 2.0 ahead of it at `formula`, `amateur` and `learned`. The first version of ours that is clearly ahead at all three. The file alone is not (-0.9 ± 1.2, -6.5 ± 1.5, -2.8 ± 1.4).
- `off6`, with sizes neither tree has, wins about 55 from both files: 0.99 ± 1.20 less from `big-tree`.
- **The exam is sound:** the four known bad versions refused, a second copy of R+ read 0, the known reading repeated.
- **Switched on the owner's word** (25 December, 10:00 UTC, "Make ours the best bot"): `big-tree` with the safer council is our best bot, and new files of ours are compared with `big-tree`, no longer with R4.

## A trembling hand in the trainer: wins more from weak players, but the attackers win more too, so it fails (25 Dec 2026, $0)

A lab test in the bigger tree with 20 card groups, nothing adopted. `runs/trainer_hands/tremble/README.md`, seeds 1,318,046 to 1,318,105.

- **The question:** the trainer draws the others' moves from their strategy only, so answers to moves that nobody makes are hardly trained. Does it help if the others now and then make any move at random (chance e)?
- **There is almost nothing to repair.** At the exam's weak tables 0.07% of a lab file's decisions are on situations never met, against fcpa6 0.002%. A form that corrects for the random moves gained about 1 bb/100 at the weak tables at e = 0.02 (one training).
- **Uncorrected, it teaches another game,** one whose players make mistakes. In the pilot the gain at weak tables grew with e (+2.9, +5.2, +10.0 for 0.005, 0.01, 0.02), the price among strangers much faster (at 0.05 the file loses 19 alone).
- **The reading, once, four fresh pairs, e = 0.005:** weak tables **+2.36 ± 0.15**; among strangers level at equal rounds (+0.06 ± 0.02), -0.16 ± 0.16 at equal time; **fcpa6 wins 2.83 ± 1.09 more, off6 3.31 ± 0.88 more.** Three lines of the rule fail, each narrowly.
- **With the council on both files** the gain stays so far: +3.1 ± 0.9 (two pairs).
- **A trap in the measuring:** half of (a file alone among five strangers, minus a stranger alone among five of it) said +46 for a file that loses 19 alone. Five copies of a file from another game pull the stranger into pots it doesn't know. Read both seatings, each on its own.

## The small bot among five of the outside bot: it loses 7.3 (25 Dec 2026, $0)

A reading, not a gate, made for the page on which the owner watches it play (`docs/research/runs/watch_bot/README.md`). One small bot of the play table
(10 card groups, 6 million rounds, no council) among five of the outside bot's file B, 6 million hands on seed 1,318,247, search off: **-7.30 ± 0.30**
bb/100 with all-in luck removed, -7.43 ± 0.32 in plain chips. No illegal move. Our best big file was 1.41 ± 0.15 behind B.

**Among everyday players the same small bot wins 10.4 ± 2.1** (26 December, $0): the folk's 1,000 tables of seed 1,317,844, 300 hands each, no rake, plain
chips, where our best bot was read at +41.8 ± 2.2 on the same cards. A reading for the page, nothing is decided on it.

## Our best bot at tables of single real people: level with the old rule engine, and the last attacker (25 Dec 2026, $1.22)

A rented job after the third exam, planned and with its bars written before the launch. It adopts and drops nothing. **`runs/exam/after/RESULTS.md`**, bb/100:

- **1,000 tables of single real people (the folk, tuning people, no rake):** `big-tree` with today's council +41.8 ± 2.2, alone +24.2 ± 2.0, R4 alone +16.6 ± 2.1, B0 +45.7 ± 2.2.
- **Our best bot minus B0: -3.8 ± 2.3**, not to be told apart (-8.4 to +0.7). Minus the outside bot's file with the same council: **+7.7 ± 2.4** over all 1,000 tables, clearly ahead (complete at 19:07 UTC, once its last 400 tables were in; the first reading had 600: +5.6 ± 3.0, not told apart).
- Today's council adds +17.6 ± 1.2 to the file. The council that votes by the average, at 0.24, wins 8.3 ± 1.9 more than today's (not chosen, not safe-tested on this file). `big-tree` alone minus R4 alone +7.6 ± 1.8.
- **BR6, the attacker that learns, finds no hole in our best bot's file:** +1.66 ± 0.44 from `big-tree` in its own tree, +1.18 ± 0.46 from R+ in R+'s, so 0.48 more. The bar, written before the exam, allows 5. That was the one check the third exam had missed, so our best bot stays.
- Both known readings came out the same to the last digit, on another kind of processor. 5.05 billion rounds of BR6 in 34 minutes, 78 GB at most. The job took about 50 minutes in all, no Spot stop.

## Extra bluffs only where all four kinds agree: 2.5 more for the next council (25 Dec 2026, $0)

320 fresh sessions of 300 hands at the exam's three weak kinds, lab file, tuning players 1,316,681, cards 1,318,431 to 1,318,433, exploratory. It adopts nothing. **`runs/council/next_version/AGREED_BLUFFS.md`**, bb/100 with all-in luck removed, on the same cards:

- **The form that fits (V1b: the average decides, but an extra bluff needs all four kinds) minus the next council (V1: no extra bluffs): +2.5 ± 0.8 over the three kinds.** Amateur +3.6 ± 1.2, formula +2.5 ± 1.8, learned +1.6 ± 1.0. Minus today's council +11.0 ± 1.9.
- **Why the amateurs held V1 back:** today's council wins 1.6 from bluffs that all kinds agree on, and V1 had given them up together with the bad ones.
- **All kinds must agree before the flop, the average after it: out.** 6.9 ± 1.3 behind V1b, worst at the amateurs (-8.1 ± 2.0). The price of single moves had pointed the other way: calls that lose a little by themselves bring the council into pots where it wins more later.
- Its safe price and the attacker who waits for bluffs come next, on the real file (`council_1/`).

## Our own files in a small form, without changing one answer (25 Dec 2026, $0)

- **Why:** the bigger tree's file has 16.5 GB, too big for the owner's laptop. In our files about nine of ten situations were never reached in training and hold only zeros.
- **The small bot's file: 36.4 MB instead of 320.8. A lab file of the bigger tree with 60 card groups: 219 MB instead of 5,098.** Nothing is rounded. For the 16.5 GB file 0.8 to 1.9 GB are expected, most likely 1.3. It came
  out at 0.99, made and checked on the rented machine later that day (`runs/exam/after2/RESULTS.md`).
- **Exactly the same:** 160,397,865 and 2,548,872,495 numbers asked, 0 different, and the old files come back byte for byte. 320 council sessions, 1,600 at strong tables, 4,000 deals of fcpa6 and 200 of wide-T,
  the ordinary file with the old programs against the small one with the new: the same to the last digit. BR6 on the small bot finds the very same response.
- **Speed:** level where both fit into memory, a bit faster with 6 GB free. With 200 card groups the council is level too.
- **Today's council plays its very hands with this build:** 14 tables, 528 sessions, the same to the last digit as with the frozen one. The code's mark was `1a17907c9208ed61`; the changes for Windows below made another.
- **The play table** opens the small file with the council in about 10 seconds, takes 1.1 GB of memory, and a bot thinks half a second at the longest. Tried on Linux only.
- No strength question was asked, nothing is adopted. `runs/small_own_file/RESULTS.md`; seeds 1,318,226 and 1,318,229 to 233, and the exam's tuning seed 1,316,672 again.

## Where the outside bot's lead comes from: three quarters of it is bet sizes our file doesn't know (25 Dec 2026, $0)

Our lab file (`big-tree`'s tree, 60 card groups, 40 minutes on 4 cores) asks B's file at decisions of one kind (`borrow:`, `engine/crates/search/src/borrow.rs`). 2,000,000 deals a version and table, shares averaged over every order of repair. A reading:
nothing is adopted. Page, programs and rows: `runs/outside_bot/WHERE.md`.

- **B is 3.75 ± 0.21 ahead of the lab file.** Before the flop 1.40 ± 0.14 of it, the flop 0.61 ± 0.09, the turn 0.71 ± 0.08, the river 1.03 ± 0.07.
- **Foreign sizes explain 74% ± 5% of it** (2.94 ± 0.24 among five of B, 2.63 ± 0.16 among five of ours). Against players who know them, the same sizes bring B nothing (+0.04 ± 0.17).
- **Which ones:** re-raises before the flop 1.37 ± 0.11, first raises 0.73 ± 0.14, bets on the flop 0.65 ± 0.06, on the turn and river 0.10 ± 0.02. B re-raises to 1.25 pots and opens to 2 big blinds; our tree knows neither.
- **Borrowing as a bot:** B wherever nobody else limped gains 3.51 ± 0.19 among strong files and isn't better than ours at the exam's weak kinds (-0.93 ± 0.49). B only after a foreign size gains 1.58 ± 0.12 (3.16 of B's 4.13 among five of B), with no loss shown at weak tables
  (-0.23 ± 0.51, folk -1.51 ± 2.14) or to fcpa6 (+2.44 ± 1.68). B only after the flop loses 4.88 ± 1.72 more to fcpa6 than ours.
- **With `big-tree` itself** the sizes hold and the streets don't: "at full size", below. The borrowing bot is closed.

## Does knowing more bet sizes cost money at weak tables? Only large opens (25 Dec 2026, $0)

B's file against the same file that hears others' raises before the flop as our tree does. 40,000 tables of 300 hands for each of the exam's three kinds, 4,000 of the folk, 1,000,000 deals among five of B, three times on fresh cards. Nothing is adopted.
Page: `runs/outside_bot/FOREIGN_AT_WEAK_TABLES.md`.

- **Knowing costs B 1.24 ± 0.10, 1.36 ± 0.10 and (opens only) 1.20 ± 0.10 at the weak kinds**, and pays 1.55 ± 0.23, 1.67 ± 0.23 and 0.72 ± 0.18 among five of B.
- **All of the cost is in large opens** (3.5 and 6 big blinds): -1.38 ± 0.09. The open to 2 brings +0.18 ± 0.03 at weak tables and +0.63 ± 0.18 among B; re-raises of 1.25 pots -0.05 ± 0.03 and +0.79 ± 0.17.
- Holes in B's file aren't the reason: its own rule there does 0.75 ± 0.04 better than our file.
- **Not shown:** what an attacker who opens large wins from a tree that doesn't know such opens, and what a bigger tree loses by thinner training.

## Where the outside bot's lead comes from, at full size, and our best bot in 0.99 GB (25 Dec 2026, $2.18)

The second rented job of the day, planned and with its bars written before the launch. It adopts and trains nothing. **`runs/exam/after2/RESULTS.md`**, bb/100:

- **The file in a small form:** `big-tree` has 0.99 GB instead of 16.5. All 8,250,834,215 numbers were asked, none is different.
- **The outside bot's file B is +1.23 ± 0.10 ahead of `big-tree` head to head, and that is bet sizes our file never learned to answer.** Where B bets only our sizes, ours wins 1.95 ± 0.11 and B itself 0.20 ± 0.08: ours is 1.75 ahead.
- B's foreign sizes cost ours 3.14 ± 0.12 (an upper limit, it holds a cost of B's too): 73% before the flop, 23% on the flop, 4% later. By streets the whole lead is before the flop (+1.26 ± 0.07); on the turn ours is better (-0.19 ± 0.04).
- **Borrowing B's play at some places is closed.** Every version that wins among strong files (up to +0.91 ± 0.17) loses 1.7 to 2.6 at the exam's three weak kinds, and two of them give fcpa6 more than both their parts do. After a size that ours doesn't know, B's play brings +0.18 ± 0.06 among strong files and -2.14 ± 0.16 at the weak kinds: a caution for the next tree.
- **Longer training doesn't pay any more.** `big-tree`'s file after 1,438 million rounds is -0.02 ± 0.02 against the one after 818 among three strangers, and +0.08 ± 0.04 at the three weak kinds. The rule written before says "don't buy", so the next training of this kind is the short one. What is left to win lies in the tree and the card groups.
- 8,000,000 deals a version and table, 64 cores, about 86 minutes in all, no Spot stop. Seeds 1,318,170, 1,318,172, 1,318,176 to 178, and the open weak players 1,316,700 and 1,317,851.

## The play table on a Windows PC (25 Dec 2026, $0)

- **It works there,** on rented machines at GitHub: one script, `play_windows.cmd`, does everything once Python and Rust are installed, and without Visual Studio. The first time takes 13 to 18 minutes with 4 processor threads and
  about 3 GB of disk, of which about 2 stay in use.
- **The same bot as on Linux,** number for number, when it is made with one thread. The robot's 40 hands against it are the same too, and so are those from the small form.
- **A new check, `windows-play.yml`,** by hand and on pull requests that touch the table or the engine under it: the owner's script on a fresh machine, then all 34 tests of the table.
- **Nothing changes for the engine on Linux.** `exam`, `lbr6`, `blueprint` and `search` are the same programs before and after, byte for byte. The code's mark changes all the same, to `7794dcccda40b7aa`: the fourth exam needs
  the new one before it starts.
- **Not shown:** a real PC at home, Windows 10 or 11, the big file, a Mac. No strength question was asked. `runs/small_own_file/WINDOWS.md`; no seeds.
## More makers of model: a third kind still brings a little, players with wrong goals bring nothing (25 Dec 2026, $0)

**`runs/council/kinds/README.md`.** Lab file, tuning players of the exam, only kinds of model that aren't related to the players' maker, usual caution, plain average. Plans written before each counted figure, each read once. Nothing adopted.

- **From two to three unrelated kinds, at the same number of deals in all: +4.9 ± 1.8 bb/100** (formula and amateur players, 200 sessions each; 2.7 errors, 2.5 were asked). At the formula players with the usual deals the second kind brought +33.1 ± 3.6 and the third +5.7 ± 3.5. So a sixth kind would bring about 1 or less.
- **A new kind, W: 48 players who think a hand through but want the wrong thing** (curious, bored, stubborn, scared, proud, greedy, blind to size), made by our own fast trainer with bent results. `training.goal` in the blueprint's config, off by default.
- **W doesn't help: +1.5 ± 1.1 over three makers together** (400 sessions each; 1.3 errors, 2.5 were asked). -3.1 ± 2.1 at formula players, **-6.5 ± 2.1** at amateurs, **+14.0 ± 1.4** at learned players. The bits had said the right way at all three.
- **A kind helps where it is nearer the player than the others are, and harms where it is further away.** So the next question was a say that follows how well a kind has foretold the player (below, `runs/council/say/`).
- Seeds 1,318,106 to 1,318,165.

## A say for the kinds of model that have foretold the player best: far fewer bits, but stopped by its guard in chips (25 Dec 2026, $0)

**`runs/council/say/README.md`.** Six kinds of model, without those related to the players' maker. A kind's say is its likelihood of the player's own hands so far, one hand ahead, to a power t, and every kind keeps a floor. Plan, rule and guard written before each counted figure. Lab file, nothing adopted, the switch (`between=`, `keep=`) is off and no agent's name can ask for it.

- **Bits: clearly better.** Of 15 forms the rule picked t = 0.1 with a floor of a quarter of an equal say: -0.026 ± 0.002 bits a decision against the plain average (formula, amateur, learned players and real people, 40 sessions each), behind at none. At the blind kind, form frozen before: -0.048 ± 0.006.
- **The strict rule of chances (t = 1, no floor) foretells worse than the plain average,** +0.035 ± 0.006: after 200 hands one kind has 0.90 to 0.96 of the say, and none of them is right about a stranger.
- **Chips at our own practice players, the guard (40 sessions a maker): stop.** At the invented players G -28.3 ± 9.3 bb/100 (3.0 errors, 2.5 were the limit), T -3.5 ± 2.9, D 0.0 ± 0.6, R +14.6 ± 7.3, together -4.3 ± 3.1. So the chips at fresh players and the strikes for its safety weren't played. Their cards are unread.
- **Afterwards, deciding nothing:** the whole loss is in our bets of more than three pots (-28.5 ± 7.0), which the say makes less often. The plain average believes too often that huge bets get called (0.21 against the truth's 0.15 at formula players), the say is nearer the truth, and wins less. A better forecast isn't always more chips.
- Seeds 1,318,521 to 1,318,526. 1,318,531 to 1,318,545 were never played.

## Real people call big bets far less often than our models think, but putting that right wins no chips (25 Dec 2026, $0)

**`runs/council/big_bets/README.md`.** 1.9 million recorded hands of 2009, nameless, no IPN folder. Plan, rules and the correction's check written before each counted figure, each read once. Nothing adopted, `shy=` is off by default.

- **The gap is clear.** Against bets of more than 1.5 pots after the flop people stay in 0.097 ± 0.006 less often than the average of our four kinds foretells (14,382 cases, 6,144 people; 0.05 and 2.5 errors were asked). Over six pots they stay in 0.10 of the time, our models say 0.22. The doubles and the single people (D, P) are nearly right, the invented players (G) are furthest off, and the river is worst.
- **A control of the way itself:** practice players with known strategies went down the same path, off by 0.001 to 0.003. It first showed two faults, mended before the reading.
- **How much hangs on it:** bets of more than three pots carry 28 to 47% of V1b's gain where it gains, and 9 to 39% of today's council's. At the amateurs V1b's lose 9.1 ± 1.8 bb/100.
- **A correction by size of bet, learned on half of the people, is right about the other half:** the gap goes from -0.0997 to 0.0000 ± 0.0086, with 0.033 ± 0.004 fewer bits a decision.
- **In chips it stops** (V1b with it less V1b, both with V1b's first weighing of bluffs, 120 sessions a table): formula **-7.5 ± 2.8**, amateur +5.2 ± 2.4, folk's open people -2.6 ± 3.3, together -1.7 ± 1.6. The rule was none behind by 2.5 errors. Beside it, after the stop: with all four kinds sitting, as in the exam, -2.3 ± 1.3 over formula, amateur, learned and the folk, and -4.3 ± 1.7 at learned.
- **Afterwards, deciding nothing:** it halves our huge bets after the flop. On the flop, where most of them are, those that stay win as much apiece as all of them did. So it costs where they win and helps where they lose. After the say it is the second better forecast that wins less at invented players.
- Seeds 1,318,531 to 1,318,541. 1,318,542 to 1,318,545 were never played.

## What the council believes about its bets of more than three pots: wrong in opposite ways at different tables (25 Dec 2026, $0)

**`runs/council/huge_bets/README.md`.** V1b on the players and cards of the study above, played again with a diary (`diary=`, off by default, changes no move: 16,444 moves the same to the last digit). Then once more with the V1b that is on main, whose bluffs count by the kind that sees the least: the same answer, and its figures stand here. Plan and rule before each reading. Nothing adopted, no idea for a new version.

- **Believed +10.9 ± 0.2 bb a bet over the file's move, won +4.6 ± 0.7** (plain mean of four tables). Formula 7.9 believed and 10.6 ± 1.7 won, amateur 12.0 and **-3.2 ± 0.7**, learned 11.6 and 7.5 ± 1.7, the folk's open people 12.0 and 3.5 ± 0.8.
- **Too high at the amateurs and the folk, not at formula.** The biggest part is what a call brings: whoever stays in has better hands than the models think at the amateurs (+9.0 ± 1.6 bb a bet) and the folk (+6.4 ± 1.1), and worse ones at formula (-4.1 ± 1.2). So the rule names no culprit.
- **The chance of a call is about right at three tables** (the folk stay in 0.32 of the time, 0.29 believed). Only the amateurs fold far more than believed (0.11, 0.28).
- **Wrong the same way at every table, but small:** the luck of choosing the best of several moves (0.8 ± 0.1 bb) and the file's own move, worth 2.0 ± 0.4 more than the play-outs say.
- One number for all tables, on the call or on the price, can't mend this. No new seeds.

## The exam would refuse the better council: it is 4.4 behind at the amateurs (25 Dec 2026, $0)

1,320 sessions of 300 hands at the exam's three weak kinds, all four kinds of model at the table as an exam seats them, three lab files on three machines, players 1,316,684 of the tuning range, cards 1,318,511 to 513. Planned before the first counted hand,
read once at 18:53 UTC. It adopts nothing. **`runs/council/next_version/EXAM_KINDS_2.md`**, bb/100 with every changed move played out 60 times:

- **V2 (the average of the kinds, agreed bluffs, a credit of 5 at a price of 0.19) minus today's council: +2.9 ± 0.9 over the three kinds.** Formula +6.9 ± 2.0, amateur -4.4 ± 1.3, learned +6.3 ± 1.2.
- **The exam lets no kind fall behind by 2, so its chance to pass is 0.00** (`exam/fourth/chances.py by-kind`). Rule 4 of `next_version/PLAN.md` asks for one half: neither its council job nor its exam is bought.
- V1b at a price of 0.20: +3.8 ± 0.9, the amateurs -3.9 ± 1.3. V2's smaller credit costs 0.9 ± 0.3 here.
- Today's council wins 19.3 ± 0.6 more than its file at these tables.
- **What follows:** the council with a second file is tried with today's rule too.

## A next tree that knows foreign bet sizes, in the lab: no (25 Dec 2026, $0)

Can our next file learn to answer the bet sizes that others use, for the least memory and training? Two forms against today's bigger tree, at equal memory in training and equal time (40 minutes on 4 cores), four pairs of trainings on four free machines.
The rule was written before any figure and read once (`runs/next_tree/README.md`, `runs/next_tree/PLAN.md`). bb/100 minus today's tree:

| Form | Strong tables | Outside bot | `third`, sizes nobody knows | Weak tables | wide-T wins more |
| --- | --- | --- | --- | --- | --- |
| One bigger tree (`wide`) | -0.40 ± 0.15 | -0.03 ± 0.19 | -0.53 ± 0.28 | -0.34 ± 0.18 | -21 ± 7 |
| Two files, the nearer one answers (20 + 20 minutes) | -1.10 ± 0.13 | -0.34 ± 0.18 | -1.86 ± 0.27 | -2.03 ± 0.17 | -39 ± 9 |
| The same with twice the training (40 + 40) | -0.08 ± 0.12 | +0.99 ± 0.16 | -1.11 ± 0.22 | -0.68 ± 0.27 | -31 ± 5 |

- **Neither form passes, so the full-size training (about $6) isn't proposed.** Knowing sizes pays against the opponent who bets them, not over all opponents.
- Open: `wide` is still catching up (0.83 ± 0.21 behind after 20 minutes, 0.40 ± 0.15 after 40), and it had 42 card groups against 60. Two points can't say whether it would be ahead at full size.
- Another reading of foreign sizes (`+nearest`) is worth 0.07 ± 0.10: nothing.

### The same tree at equal card groups with four times the training: yes (26 Dec 2026, $0)

36 card groups for both, 160 minutes each on 4 cores, four pairs on four free machines, the rule written before any file was trained and read once (`runs/next_tree/longer/PLAN.md`). bb/100, `wide` minus today's tree:

| Among strangers | Weak tables | fcpa6 wins more | wide-T wins more |
| --- | --- | --- | --- |
| **+1.26 ± 0.11** | +0.31 ± 0.12 (amateurs -0.36 ± 0.19) | -0.0 ± 0.6 (38.3 outright) | -29 ± 4 (306.6 outright) |

- **All four lines pass: a full-size training may be proposed to the owner.** At equal speed (one machine was slow for the second file) the answer is the same.
- **Why the first look said no:** 42 card groups against 60. On the same cards today's tree loses 0.70 ± 0.21 when it goes from 60 groups to 36.
- **So the yes holds at equal card groups, not at equal memory.** Whether the lead survives finer cards is tested with 60 groups for both (one pair, running).

## A lab on the big machine: one job for every test that has a script (25 Dec 2026, $0)

Until now every test on the rented 64-core machine needed a program of its own. Now a test needs its own shell script and a page of steps with minutes, a limit and what happens if one fails (`runs/lab_machine/README.md`). Nothing was launched.

- **One hour costs $1.51 with everything.** Each plan has its own cap, checked at launch: never above $5.00 and never more than three hours.
- **The dry run passed in all four cases,** with the real supervisor and the real bundle: a Spot stop with an empty and with a kept disk (13 and 7 of 20 rows, none played twice), the cut at the cap, and a first step that breaks. In the Spot cases one step failed and one ran too long, and the job went on.
- It found two faults on the way: after a Spot stop the programs weren't built again, and the page didn't say that it was the cap that had ended a step.
- **First example, not launched:** the council with a second file on the full-size files, about 76 minutes and $1.92 by the core seconds of a small run here. It waits for that file, which isn't trained.

## Search on the river with our best bot's own file: a gain at all five tables (26 Dec 2026, $0)

The river's truth test (`truth.rs`) with `big-tree` in the seat, two free machines, 7,000 table numbers of 30 hands, 15,402 rivers of two players. **The answer, by the rule: yes, and today's search gets some of it.** A match may be proposed; it plays the same night as one arm of the test of full search. Nothing is adopted.
Page: `runs/search_next/river/truth/BIG_TREE_RESULTS.md`, bb/100:

- **Today's river search is ahead of the plain file by** +1.35 ± 0.27 at `learned`, +1.36 ± 0.33 at `formula`, +0.99 ± 0.54 at `amateur`, **+1.04 ± 0.26 among five of the outside bot** and +2.29 ± 0.30 among five of itself.
- **With the others' true hands it would be** +2.47 ± 0.28, +5.49 ± 0.39, +6.31 ± 0.61, +5.11 ± 0.30 and +3.22 ± 0.33. `learned`, `formula` and the outside bot's table decide, and all three are far above the bar of 2 errors.
- **The wrong guess about the others' hands costs more than the search wins,** at weak tables and among strong strangers: 4.1 ± 0.3 at `formula`, 5.3 ± 0.4 at `amateur`, 4.1 ± 0.2 among five of the outside bot. Next idea for this instrument: hands from the council's models of the players (weak tables), and from more than one strong file (strangers).
- On the outside bot's file the same search lost at `learned`. No match with `big-tree` stands beside the instrument yet.
- Seed 1,318,641, practice 1,318,650.

## Full search on our best file: two jobs, rented or free (26 Dec 2026, $0)

A plan with prices for one question: what does full search (flop, turn, river, pots of two) win more than `big-tree`'s plain file? Only the moves where it leaves the file are counted. Times and spreads were measured on 4 free cores and scaled; nothing was launched (`runs/lab_machine/search/README.md`).

- **With the setting that is being tested** (`big-tree` among the outside bot: 5.2 core seconds a decision, 0.72 a hand with small pots looked at less often; times only, no win was read) there are two jobs. `plan.json`: the three strangers together to ± 0.21, the three weak kinds to ± 0.43. `attackers.json`: `fcpa6` to ± 2.1, `wide-T` to ± 5.9, against the exam's limits.
- **On ten free machines both take about 6 hours and $0,** about 9 with the first one played twice. Rented $2.93 and $3.81.
- `wide-T` costs half of it. His time is a guess still (3.0 to 4.0 times that of a quicker setting). If search changes nothing for him, the bot passes his limit 75 times in 100 with these 32,768 hands and 95 with twice as many.
- No leaf tables are needed (304 GB for this tree). The job wants about 5 to 8 GB of memory of its own.
- **Money buys time, not a better answer.** `free.sh` splits either job over free machines.
- Both wait for the free lab test of search. A rented one also needs the owner's yes.
- What search won in these rows was on a coarse lab file. It isn't reported and says nothing about `big-tree`.

## Models fitted to each player win a little more, just enough for a yes, mostly from one kind (26 Dec 2026, $0)

**Question:** is the next council (V2) worth more if each of its models is corrected towards what the player really does (`pull=1:1:0.03`)? `docs/research/runs/council/fitting/`. Plan, rule, sizes and seeds (1,318,771 to 1,318,800) before the first counted hand. Lab file, offline.

- **The answer is yes by 2.59 errors, 2.5 asked: +1.9 ± 0.75 bb/100** over the five kinds, each counted once, on 1,650 fresh sessions of 300 hands (priced: every changed move played out 60 times). In chips +1.8 ± 1.1. Behind at no kind.
- **Most of it is one kind:** `gut` +6.7 ± 2.4. Formula +0.8 ± 1.4, amateur +1.5 ± 1.4, learned +0.0 ± 0.9, folk +0.7 ± 1.8. At the exam's three kinds +0.8 ± 0.7.
- **It costs safety:** five open councils lose more to an attacker with the fitting than without, at the worst strike +0.065 ± 0.035 a hand, so it paid 0.23 for an open hand and V2 0.20. On this lab file V2's own 0.20 looks too cheap too (about 0.24 to 0.29 by the planner's bound, 8 to 16 sessions).
- **What it changes:** the version after the next one starts from V2 with the fitting, at a price from its own strikes on the real file. It doesn't make V2 good enough at the amateurs for the exam, and it adopts nothing.

## River search that asks the council what the others hold: better, but nothing over our best bot (26 Dec 2026, $0)

**`runs/council_river/README.md`.** River search guesses the other player's cards from our own file. Here it gets them from the council's models of weak players, only where the council is open. `big-tree` in the seat, 200 fresh sessions of 300 hands at each weak table, 12,353 rivers of two worked out over all hands; rule, sizes and the way of putting the kinds together written first. bb/100:

| | `formula` | `amateur` | `learned` | Mean |
| --- | --- | --- | --- | --- |
| Search with the council's guess, more than today's search | +0.72 ± 0.18 | +2.21 ± 0.22 | +0.08 ± 0.10 | |
| less the bar, a third of what the wrong guess costs | -0.41 ± 0.17 | +0.27 ± 0.16 | | |
| The same with the council on top | +0.41 ± 0.11 | +0.86 ± 0.15 | -0.02 ± 0.05 | **+0.41 ± 0.06** |

- **Point 1 (the bar at `formula` and `amateur` by 2 errors): no. Point 2 (with the council on top, 2.5 errors): yes, 6.5.** So it doesn't pass as a whole.
- **Beside the rule:** today's river search under the council is 0.39 ± 0.15 *behind* the council alone, 1.65 ± 0.26 at `amateur`. With the council's guess it is level (+0.03 ± 0.15). Even with the true hands it would win only 1.01 ± 0.15.
- No bot changes. What is left to ask: the same with search that keeps away from moves the file hardly ever makes (`runs/anchored/` on `claude/anchored-1`).
- Seeds 1,319,171 to 1,319,173, practice 1,319,200.

## River search under our best bot's council: it wins if it keeps away from moves the file hardly ever makes (26 Dec 2026, $0)

**`runs/council_river/README.md`, "Search under the council".** The bot with full search under the council lost 3.47 ± 1.03 at the amateurs' table. So: what does river search cost or win under the council, in which form? The same 12,353 rivers as in the entry above, 200 sessions at each weak table, eight free machines, rule written before any row was opened. bb/100 more than the council alone, our best bot:

| | `amateur` | `formula` | `learned` | Mean |
| --- | --- | --- | --- | --- |
| Today's river search | -1.65 ± 0.26 | +0.11 ± 0.30 | +0.37 ± 0.23 | -0.39 ± 0.15 |
| The same, the file's move wherever the council is open | +0.02 ± 0.17 | +0.63 ± 0.24 | +0.36 ± 0.19 | +0.34 ± 0.12 |
| **`known=0.01`: never a move that the file makes under 1% of the time** | +0.67 ± 0.14 | +0.47 ± 0.14 | +1.11 ± 0.14 | **+0.75 ± 0.08** |
| `known=0.01&only=raises`: the same for bets and raises alone | -0.71 ± 0.25 | -0.18 ± 0.19 | -0.39 ± 0.21 | -0.42 ± 0.13 |

- **Yes for `known=0.01`** (9 errors, 2.5 asked, ahead at every table). Resting where the council is open adds nothing to it (-0.15 ± 0.05).
- Today's search loses where the council is open, by overruling it. Holding back only rare bets and raises isn't enough: 1.17 ± 0.09 behind.
- No bot changes. It says nothing about the turn, the flop or strong tables. Whether such a bot is adopted is for the exam.
- **A smaller blind share, 5% instead of 20%, stays out** (the same rivers, rule written before): +0.09 ± 0.02 at `amateur`, +0.04 ± 0.03 at `formula` (120 sessions), but -0.23 ± 0.04 at `learned` (100). Without a council it had won 0.20 ± 0.09 among the outside bot.
- Seeds 1,319,171 to 1,319,173, practice 1,319,200.

## One tree after the flop shared by many lines: more bet sizes for less memory, but a near miss (26 Dec 2026, $0)

`runs/shared_tree/README.md`. Two hands that reach the flop with the same players, the same last raiser and about the same money use one copy of everything that comes after. The engine's part, with limped hands, is tested and in `abstract_game` and `blueprint`. Four free machines, 40 minutes a file, 60 card groups, the rule written before any file was trained and read once (06:47 UTC). bb/100 minus today's tree:

| | Sharing alone (`mwi-s`) | With more re-raises and flop bets (`rich`) | And an open to 2 (`rich2`) |
| --- | --- | --- | --- |
| Billion places at 200 card groups (today's 8.25) | 5.20 | 5.44 | 9.15 |
| Among strangers | +0.10 ± 0.13 | **+0.30 ± 0.14** (0.35 asked: no) | -0.49 ± 0.15 |
| Weak tables, mean | +0.16 ± 0.16 | **+0.84 ± 0.17** | -1.59 ± 0.17 |
| fcpa6 wins more | +1.6 ± 0.8 | +0.7 ± 0.9 | -0.5 ± 1.1 |
| wide-T wins more | +10.0 ± 4.6 | **-39.1 ± 5.5** | -47.4 ± 5.7 |

- **By its rule: no.** The rule isn't softened afterwards. A tree that is truly 0.3 ahead passes it about 1 time in 3.
- **The open to 2 is out** for trainings of this length.
- **What follows** (`DECIDE.md`, written before any of these rows was opened): `six`, which is `rich` with a first raise to 6 blinds and a re-raise of 2 pots, 160 minutes each against the plain bigger tree `wide` on three machines. Until that is read `wide` stays the tree to propose.

## A training round that does more at 200 card groups: nothing on the list is worth it (26 Dec 2026, $0)

`runs/trainer_more/README.md`. The fast trainer's lead shrinks from 23 times to about 4 with 200 card groups. Eight ideas for more out of a round were weighed; the best one was built and tried on three players, 200 groups, one thread.

- **Paying every all-in by five boards instead of one** (exact on average, tested over 6 million deals): +0.48 ± 0.07 after 1.65 million rounds and **+0.20 ± 0.05** after 6.6 million, at equal rounds, against a stranger. That is worth about 10% more training (estimated), and it costs 12% more time
  (measured). By the rule written before the last pair: no.
- **With 10 blinds, all in or fold, it is worth about four times the training for 38% more time.** Kept as a patch for a tournament file, not in the engine.
- So the proposed full-size training needn't wait for the trainer.
## Can the council be kept safe at a lower cost? Not by enough to show (25 Dec 2026, $0)

**`runs/council/cheaper_safety/README.md`.** The council charges everybody it is open against a flat price a hand, so that somebody who fakes weakness can't win from it. That caution costs most of what it could win at weak tables. Is there a way of charging as safe, that leaves more hands open?
On paper (20 sessions a kind, every rule on the same hands, equal upper bound for an attacker against five councils):

| Rule | bb/100 less the flat price |
| --- | --- |
| Charge only hands in which it could act, or only changed moves | about -19, about -16 |
| What was charged early counts anew once we know who is no council (`counts=now`) | +3.1 ± 1.1 |
| A cheaper ticket for pots with several players in | safe: 0 or less; paying: not safe |
| A bill afterwards for what our being open really won | right on average, but one bill jumps by 20 to 30 blinds; with a reserve that makes it safe it hardly ever opens |

**Fresh cards, 80 sessions of 300 hands at each of five weak kinds, each rule read once: `counts=now` is ahead of the flat price by +1.4 ± 1.3, and `counts=now&own=0.75` (the table may pay a quarter of a player's price once everybody else is surely no council) by +3.0 ± 1.6. 2.5 errors were asked. Neither passes,** and the flat price stays. Both words are built and off by default. The first is safe by proof, the second keeps an attacker who sits with one of ours just within today's bot's own bound. The live run at five councils wasn't played, and has to be before anybody takes them up.
**Beside it, on the same cards:** the plain average of the kinds of model at a price as safe as today's (`pays=0.13&credit=5&agree=off&bluffs=agree`) wins +9.5 ± 1.9 more than today's bot in the mean, but -6.7 ± 3.2 at the amateurs. Lab file, and nothing is adopted.

## Weak seats at the practice table: wins much more from weak players it never met, but the attackers win more too, so no form passes (25 Dec 2026, $0)

A lab pilot in the trembling hand's lab, one training a form, nothing adopted. `runs/trainer_hands/weak_seats/README.md`, seeds 1,318,296 to 1,318,301.

- **The question:** at the start of each deal every other seat is, with chance p, one of the council's models of weak players. Does a file win more at weak tables for the same loss among strong ones than with the trembling hand?
- **It learns something general.** Files that practised without a table's maker win 6 to 19 bb/100 more there: +11.9 ± 0.4 over four tables at p = 0.1, 0.84 of what the file with all four kinds wins there.
- **The price is paid to attackers.** With all kinds at p = 0.1: 0.26 ± 0.04 lost alone among strangers, but fcpa6 wins 7.5 ± 1.4 more (4 allowed) and off6 13.7 ± 1.4 more. At p = 0.05 fcpa6 wins 4.6 ± 1.3 more, at p = 0.2 the file loses 3.7 alone.
- **Whoever sits there, the price goes with the gain:** models of real people +7.9 at the weak tables and about 4.6 to the attackers, formula players and amateurs +18.6 and about 16.
- **The rule, written before the figures: none passes,** so no reading and no big training.
- **With our best bot's council on both files** 11.3 ± 1.1 of the 11.9 is left (100 sessions a table): the two win different money, as far as this can see.
- **Why the attackers win:** nobody at the practice table punishes our strategy for squeezing the weak players (the review, next to this). A second pilot gives that job to a free opponent with numbers of its own: `runs/trainer_hands/weak_seats/PILOT2.md`.

## A review of the weak seats: the code holds, but it isn't the restricted Nash response (25 Dec 2026, $0)

`docs/research/runs/trainer_hands/weak_seats/REVIEW.md`, of `claude/weak-seats-1` at `52b4da36`, before any money. In Leduc, where the best answer can be computed.

- **The code holds:** against players whose moves give their hands away the every-hand trainer comes as close to the perfect answer as today's trainer does with nobody weak (two and three players, 1 and 4 threads).
- **It isn't the restricted Nash response it was called.** Solved exactly for two players at p = 0.1: a perfect attacker wins 0.154 and 0.168 chips a hand from the form as built, 0.006 and 0.010 from the real one, for about the same gain from the weak player. With three players a second set of numbers for the free opponents cuts it to a half (p = 0.1) and to a fifth or a half (p = 0.3).
- **Before money:** the attackers decide, a stopped run must not go on without its weak seats, and the exam's weak tables are relatives of the practice players.
- **Clock:** 17 to 20% fewer rounds a second at p = 0.1, the same on 1, 2 and 4 threads; the weak players' own code is 11% of a round.
- **What came of it:** the pilot on `claude/weak-seats-1` then chose no form. At p = 0.1 the attacker fcpa6 won 7.5 ± 1.4 more, where 4 was allowed.

## Weak seats with a free opponent: no form passes, the second set of numbers costs more than it gives back in 12 minutes (25 Dec 2026, $0)

The second pilot in the same lab, one training a form, nothing adopted. `runs/trainer_hands/weak_seats/PILOT2.md`, seeds 1,318,302, 1,318,303, 1,318,306 and 1,318,309.

- **The question:** does somebody at the practice table whose only job is to punish our strategy take the attackers' price away? He has numbers of his own and learns in every second round.
- **The code is right.** Switched off it is the old trainer byte for byte, and in the small game with two players it comes near the exact answer.
- **Every form fails the rule written before.** Alone among strangers -1.77, -1.96 and -4.26 bb/100 at p = 0.05, 0.1 and 0.2 (-0.4 allowed). At p = 0.1 fcpa6 wins 8.0 ± 1.3 more and off6 10.7 ± 1.4 (4 allowed). Without a free opponent it was 7.5 and 13.7.
- **The likely reason:** ours learns in only half of the rounds. With nobody weak at all, such a file already wins 0.5 to 5.0 less at the weak tables than one trained as today.
- **What it doesn't say:** all of it is after equal time, 12 minutes. A long training may pay for the second set. Nobody has measured that.

## Bolder files for the council's switch: twice the weak players, 1.7 times the gain and 1.7 times the price (25 Dec 2026, $0)

Files that practised with weak seats, for single hands against players who are surely unlike us. No rule and no strength claim here. `runs/trainer_hands/weak_seats/BOLDER.md`, seeds 1,318,310 to 1,318,312.

- **The price** of a file is what the worst of fcpa6, off6 and trap6 wins more a hand from it than from the base, two errors on top, by 3.25: 0.028 big blinds for td10, 0.050 for td20, 0.051 for a10, 0.072 for gr10, 0.122 for gr20. What the attackers are booked more comes on top, from the switch's own script.
- **The gain at tables whose makers a file never met,** bb/100 more than the base: td10 6.2 and 6.4, td20 10.8 and 11.1, gr10 15.6 and 19.2, gr20 33.0 and 27.0 (errors 0.3 to 0.6).
- **Bolder isn't better value.** From p = 0.1 to 0.2 price and gain both grow about 1.7 times.
- **The loss among strong strangers grows much faster:** gr10 1.8, gr20 9.7, td10 0.1, td20 1.8. With at most 0.4 bb/100 allowed in all, gr20 may play in 4% of their hands, gr10 and td20 in 22%.
- **`gut` was played and not read:** it judges the switch's second reading.

## council-3, the council with two files on the real files: built, not launched, parked (25 Dec 2026, $0)

**`runs/council/next_version/council_3/README.md`.** One rented job of about two hours (about $3.13) that would have measured the lab's winner of "two files" on the full-size files: BR6 against the second file, strikes, the two prices, the bound of somebody who plans a session, weak tables and strong strangers. Seeds 1,318,741 to 1,318,770, all unused.
It took four dry runs with small files; in the last one all eleven steps went through, with a stop in the middle. **The lab's one reading chose neither form, so it wasn't launched and is parked.** New and of use elsewhere: `engine/crates/council/examples/account/` works out the planner's bound without numpy, to the sixth decimal of `planner/read.py`.

## A bet that isn't all in but is read as all in: the parked repair fails (25 Dec 2026, $0)

**`runs/s0/all_in_reading/README.md`.** Where all in is the only size our tree knows, every bet is heard as all in. The spot bank had left one cheap idea for that: call whenever the real price is right. The test was written before any figure.

- **On the 14 known spots it saves 4% of the loss, one half was asked** (0.728 instead of 0.755 bb/100). With any two cards for the others it is a little worse than today. The loss comes almost all from never raising there, and a rule about prices can't mend that.
- **How often it happens to today's tree and words:** 0.2 of 1,000 hands against the outside bot, never against another file of ours, 0.8 to 1.8 at the weak kinds.
- The most that anybody could win there who sees the others' cards: 0.55 ± 0.12 bb/100 at the outside bot, 4.0 ± 0.2 at the weak tables. A rule without their cards, thought of afterwards: about +0.1 and +0.8.
- **What follows:** no repair now. Whoever plans the next tree should give those places a second size.

## Two files: a practised strategy for hands against players who are surely unlike us doesn't pay for its own safety (25 Dec 2026, $0)

**`runs/council/two_files/README.md`.** At our first decision of a hand, if everybody still in is surely unlike us and has paid a small price, the whole hand is played from a second file that practised with weak players (`second=`, `second-pays=`, off by default). Lab files, four candidates, one reading over six machines. Plan, prices and rule written before any figure. Nothing adopted.

- **Nobody passes.** On today's council T with `gr10` wins +3.4 ± 1.2 bb/100 more at the three tables whose makers it never met (2.9 errors) and is as safe as today's bot, but its chance to pass the exam is 0.10 where one half was asked. With `td20` +1.4 ± 1.2.
- **On the next council it wins nothing:** +1.1 ± 1.5 with `gr10`, -2.5 ± 1.4 with `td20`, against the same council without a second file at the same safety.
- **Why:** the second file's own hands win +5 to +8 bb/100. But an attacker wins more from an open hand on top of it, so the council's price goes from 0.06 to 0.11 (T) or from 0.16 to 0.20 (V) blinds a hand, and that costs 4 to 8.
- **Safety held at the prices played,** by strikes at each candidate's own five councils: the best plan +4.8 to +7.2 bb/100 against +8.1 at today's bot. The second file plays 0.1 to 0.5% of the hands among strong strangers and costs nothing there.
- Two or three trainings of each file agree within their errors.
- **To be worth asking again** two things have to change together: a safety that costs half as much, and no loss among strong strangers (0.5 ± 0.2 now, from the council's own moves). Then the chance would be about 0.9 instead of 0.10. One of them alone isn't enough.
- **The next council alone** (P 0.16) against today's bot: formula +4.7 ± 2.3, amateur **-7.0 ± 2.2,** learned -2.4 ± 1.0, folk +5.2 ± 2.7, gut +26.1 ± 2.9. So it can't go to the exam alone either.
- Seeds 1,318,651 to 1,318,700; weak players 1,316,628 and the folk's open people of 1,317,856.

## 26 December 2026: fewer folds to every small bet, what it costs elsewhere ($0): no

`runs/adapting/small_bets_lab/README.md`. The rule was written before a hand was played, three free machines, read once at 07:20 UTC. The reading
`small-bets` (a tiny bet is read as a check, and folds to every bet below the menu's smallest are cut) minus the plain reading, on the same cards:
strangers -0.37 ± 0.01, four weak kinds -2.42 ± 0.06 (amateur -5.26 ± 0.12), fcpa6 the same (+0.45 ± 0.23), wide-T wins 80.9 ± 5.7 less. Out. The
bets that ordinary people make small are honest. The narrower `tiny-bets` is judged in `runs/adapting/`, step O.
## Full search on `big-tree`, the deciding lab test: yes against the outside bot (26 Dec 2026, $0)

**`runs/search_road/README.md`.** `big-tree` plays its hands and works its move out anew on the flop, turn and river of a pot of two, with leaf values made on the spot (no tables). Counted at the forks, against the plain file on the same cards. Rule, sizes and seeds first (`PLAN.md`), reviewed, opened once at 09:00 UTC. It adopts nothing: the exam judges. bb/100:

| Table | Hands | Full search | River search alone | Full minus river |
| --- | --- | --- | --- | --- |
| Five of the outside bot (decides) | 40,000 | **+2.25 ± 0.47** | +1.18 ± 0.45 | +1.07 ± 0.52 |
| Five of our own stranger | 20,000 | +1.70 ± 0.60 | +0.24 ± 0.56 | +1.46 ± 0.75 |
| Formula, amateur, learned | 9,000 each | +2.64 ± 1.41, -0.45 ± 1.50, +5.48 ± 1.03 | +0.68 ± 0.95, -0.53 ± 0.86, +0.44 ± 1.02 | +1.96 ± 1.47, +0.08 ± 1.47, +5.05 ± 1.12 |

- **A yes about one strong stranger.** The quick thinker wins +3.13 ± 0.37 at the same table. At `amateur` a loss of 2, which the exam refuses, isn't ruled out.
- **The wrong guess about the others' hands costs 5.68 ± 0.89 there** (12,000 of the same hands): told the outside bot's true chances, full search wins 8.69 ± 0.82 instead of 3.01 ± 0.80. That is the biggest thing left to win.
- **Attackers win less from it than from the file:** `fcpa6` 45.3 ± 3.9 less (10,000 hands), `wide-t` 291 ± 52 less (200 hands).
- Explaining rows: copies +5.48 ± 0.99, a coarse file among the outside bot +4.94 ± 0.76, the outside bot's file among our stranger +0.61 ± 0.78.
- **Speed:** 5.7 s a decision on average on a busy 4-core machine; a hand in which it thinks 12 s at p50, 41 s at p95, 71 s at p99, the longest 557 s. No limit was set, so there were no fallbacks for time.
- Seeds 1,318,931 to 1,318,942, practice 1,318,951 to 1,318,953.

## The word `tiny-bets` among five of the outside bot: not one hand differs (26 Dec 2026, $0)

`runs/adapting/among_b/README.md`. Reading a tiny bet as a check repairs a hole that ordinary people can use. Among five of the outside bot it changes nothing in 15 million hands: that bot bets half the pot, the pot or all in. Seed 1,316,640, sessions 300,000 to 349,999.

## Knowing a first raise to 6 blinds costs 3 bb/100 at the weak tables (26 Dec 2026, $0)

**Question:** may the shared tree know a first raise to 6 blinds? `docs/research/runs/shared_tree/DECIDE.md`, rule before the trainings. `six` (the shared tree `rich`, a re-raise of 2 pots, a first raise to 6) against `five` (without the 6), 40 minutes, 60 card groups, three machines, read once.

- **No: `six` is -3.02 ± 0.20 behind `five` at the weak tables** (folk -4.26, formula -2.72, amateur -3.60, learned -1.51) and -0.16 ± 0.16 among strangers. So `five` takes its place in the search for the next tree.
- **It has a use:** wide-T wins 64 ± 6 less from `six` than from `five`. The hole for large first raises stays open without it.
- **The re-raise of 2 pots is free:** `five` minus `rich` -0.13 ± 0.19 at weak tables, +0.17 ± 0.15 among strangers, wide-T wins 41 ± 6 less.
- `five` against today's tree (shown, no rule): +0.48 ± 0.16 among strangers, +0.82 ± 0.20 at weak tables. It meets the bigger tree `wide` after 160 minutes next.
- **A learner of a million hands doesn't win clearly less because of the 6** (`GAIN.md`, 09:23 UTC, two trainings): with the free rule `tiny-check` he wins 126 ± 6 from `five` and 94 ± 7 from `six`, 31.5 ± 13.5 less, 2.3 errors where 2.5 were asked. Before the flop, where the 6 should help, nothing. Without the rule 298 ± 4 and 226 ± 3.

## One bot with both: full search under the council loses about 3.5 at the amateurs (26 Dec 2026, $0)

**Question:** `big-tree` with the council, and full search wherever the council says nothing: is it behind the council alone at the weak tables? `docs/research/runs/one_bot/`, answer in `RESULTS.md`. Plan and rule before the first counted hand, seeds 1,319,481 to 1,319,520, the exam's tuning players, one bot among five weak ones, 300 hands a table, forks, read once at 09:00 UTC. bb/100:

| Kind | Sessions | `both` minus the council | The answer |
| --- | --- | --- | --- |
| `formula` | 95 | +1.23 ± 0.68 | Not behind |
| `amateur` | 82 | **-3.47 ± 1.03** | **It loses something** |
| `learned` | 100 | +3.76 ± 0.70 | Ahead |

- **As it stands it would most likely fail the exam at the amateurs:** the bar there is a lower bound above -2.
- **The loss at the amateurs sits in the hands where search thought and the council knew the players** (it would have changed the move with some hand): -3.12 ± 0.98. Where it would have changed nothing with any hand: -0.21 ± 0.29. That split was looked for afterwards. By street it is the turn and the river; the river is negative at all three kinds.
- **So a second try is planned:** search rests while the council is open in the hand (`rest=open`, `rest=late`), and two milder searchers. Arms, rule and commands are in `SECOND.md`, written before any of its figures.
- Adopts nothing.

## A better guess of the others' cards: five ideas that don't work, and a smaller share of "any hand" that does (26 Dec 2026, $0)

**`runs/strong_guess/README.md`.** River search guesses the other player's cards by our own file, with 20% of "any hand" mixed in. Among five of the outside bot that wrong guess costs 4.07 ± 0.18 bb/100. How much can be won back without knowing the stranger's file? A lab file in the seat, 9,000 hands a table, seed 1,319,211, each plan written before its figures. bb/100:

- **Doesn't work:** doubt by street (-0.87 ± 0.11 among copies in its strong form), a library of four files (+0.38 ± 0.15 at the outside bot's table, no better than our file alone with +0.46 ± 0.14), a solve of the turn beside our file (nothing more). A twin of the stranger, his own recipe trained a second time, wins 60% of the cost back at a lab table; nobody has one of a real stranger.
- **Why:** after the flop two strong files make the same move with different hands. Our file catches less than a fifth of what such a move says; the turn is the worst.
- **Beside `known=0.01`** (search makes no move that the file makes less than 1 time in 100) half of the prize is left (+2.43 ± 0.30), and the smaller share is better. Against 20%:

| Share of "any hand" | Outside bot | Copies | Formula | Amateur | Learned | An attacker who knows all of it wins more |
| --- | --- | --- | --- | --- | --- | --- |
| 5% | +0.32 ± 0.09 | +0.54 ± 0.08 | -0.13 ± 0.11 | +0.56 ± 0.15 | +0.10 ± 0.05 | 0.8 to 2.9 |
| None | +0.41 ± 0.12 | +0.74 ± 0.11 | -0.06 ± 0.17 | +0.80 ± 0.21 | +0.08 ± 0.06 | 1.3 to 4.6 |

- **`known=0.01` for bets and raises alone (`only=raises`): no as first choice.** At the weak tables it loses 0.91 ± 0.31, 2.63 ± 0.86 and 1.68 ± 0.30 against the whole rule. Among strong players it is the better half (+0.68 ± 0.33 at the outside bot's table), and an attacker finds 24% of the plain file's holes instead of 59%.
- Nothing is adopted. The 5% share plays on fresh cards (seed 1,319,221) and under the council on `big-tree`.

## Thinking on the river in big pots, on `big-tree`: the ban's four points hold, but it wins nothing at weak tables, so no (26 Dec 2026, $0)

**`runs/big_pots/README.md`.** May the bot also think when three or more came to the river? `big-tree` thinking on the river in every pot, minus thinking in pots of two, on the same cards, counted at the forks. Rule, sizes and seeds first, every row read once at full length. Nothing adopted, and the guard (`tools/multiway_guard.py`) stays. bb/100:

| Point of the ban | Result | Bar |
| --- | --- | --- |
| 1. It thinks long enough | 0.7% of its rows learned fewer than 50 times | under 10% |
| 2. It plays better than the file | gives up 1.0, 0.7, 1.3 and 0.7% of the pot; the file 2.4, 1.8, 7.1 and 1.9% (rivers of three at stations, among copies; of four at stations, among copies) | 2 errors less than the file, at most 5% |
| 3. The old fault (-24) is gone | among five copies +0.18 ± 0.10 (lab file), +0.10 ± 0.06 (`big-tree`) | not under -2 |
| 4. Attackers win no more | `fcpa6` -0.64 ± 0.37, `wide-t` +0.07 ± 0.08 (hardly ever in a big river, so he says little); both on the lab file | under 3.5 |

| Worth, `all` minus `two` | formula | amateur | learned | **The three together** |
| --- | --- | --- | --- | --- |
| **The council in the seat** (decides, 120,000 hands each) | +0.60 ± 0.31 | -0.61 ± 0.34 | -0.24 ± 0.16 | **-0.08 ± 0.16**; at least +1 was asked |
| The file alone (60,000 each) | -0.01 ± 0.32 | +0.06 ± 0.55 | +0.27 ± 0.13 | +0.11 ± 0.22 |

- **It has to think 524,288 rounds,** 16 times the ban page's 32,768. With those it plays big rivers worse than the file at three of the four places. A solve takes 3 to 5 s on one thread.
- **Among strangers +0.13 ± 0.05:** real, and tiny. The older +2.3 ± 1.0 was among five of R+.
- **To ask again, one of these has to change:** a base file that plays big rivers worse than this one, tables where big pots are common, or thinking on the turn and flop in big pots, which needs values on the spot for three players.
- The code (rivers of four in `search quality`, a faster judge) stays on `claude/big-pots-1`, commit 9c9e57b91. Seeds 1,319,321 to 1,319,360. The council's row among strangers was closed half played and unread.

## River search held to the moves its file knows: twice today's river search, and still short of its own line (26 Dec 2026, $0)

`docs/research/runs/anchored/README.md`, `big-tree` in the seat, wins over the plain file in bb/100, one standard error. Rivers of two, worked out exactly over all hands of both. C is `over:streets=river&blind=0.2&known=0.01@NAME`: today's river search without the moves the file makes less than 1 time in 100 with this hand.

| The five others | Seed | Hands | Today's river search | **C** | C more than today's search |
| --- | --- | --- | --- | --- | --- |
| The outside bot (this table decides) | 1,319,443 | 120,000 | +0.92 ± 0.16 | **+1.80 ± 0.12** | **+0.88 ± 0.10** (asked: +1) |
| `formula` | 1,319,444 to 1,319,448 with the rows below | 30,000 each | +0.21 ± 0.42 | +1.36 ± 0.29 | +1.15 ± 0.29 |
| `amateur` | | | -0.01 ± 0.51 | +2.71 ± 0.36 | +2.72 ± 0.36 |
| `learned` | | | +1.61 ± 0.35 | +2.03 ± 0.21 | +0.42 ± 0.21 |
| Copies of `big-tree` | | | +3.09 ± 0.34 | +2.76 ± 0.23 | -0.33 ± 0.30 |
| Our own stranger | | | -0.07 ± 0.27 | +2.01 ± 0.18 | +2.08 ± 0.21 |

- **By its own line C is a no** (+0.88 where +1 was asked), every other line holds. Two attackers alone among five of it win less than from the file: `fcpa6` -5.49 ± 1.83, `wide-t` -27.91 ± 2.58.
- **Where the quick thinker's win comes from** (seed 1,319,431, 500,000 hands): the river, big pots, against one other player, by betting less often than the file and by better folds and calls. The bets the file hardly makes cost today's search 0.67 ± 0.04 there, and 0.81 ± 0.05 among our own stranger, where the quick thinker wins too (+2.82 ± 0.42).
- **What it leaves open:** an attacker who knows our river exactly keeps 61% of what the plain file gives him beyond today's search, 25% if only the rare bets and raises are held back (`only=raises`), 55% if only the rest is.
- **Not done:** the two other forms, a small step (`step=`) and an anchor (`anchor=`), rest at 750 of 2,000 table numbers, unread.

## Full search held to the moves its file knows (D): yes against the outside bot, and ahead of full search there (26 Dec 2026, $0)

`docs/research/runs/anchored/full/README.md`. D is `full` of the deciding lab test with `known=0.01`: on the flop, the turn and the river it never makes a move the file makes less than 1 time in 100 with this hand. The same seeds and hands as `full` (1,318,931 to 1,318,936), plan and rule written first, opened once at 10:09 UTC. bb/100 over `big-tree`'s plain file, one standard error.

| Table | Hands of D | **D** | C, the rule on the river alone | D minus C | D minus `full` (hands of both) |
| --- | --- | --- | --- | --- | --- |
| Five of the outside bot (decides) | 40,000 | **+3.50 ± 0.37** | +1.61 ± 0.32 | **+1.90 ± 0.39** | **+1.25 ± 0.47** (40,000) |
| Five of our own stranger | 5,000 | +3.84 ± 0.82 | +2.20 ± 0.89 | +1.64 ± 0.99 | +1.95 ± 1.26 (5,000) |
| Formula | 2,000 | -0.82 ± 1.42 | +0.14 ± 1.36 | -0.97 ± 1.10 | -2.32 ± 1.08 (9,000) |
| Amateur | 2,000 | +2.73 ± 4.45 | -1.05 ± 3.94 | +3.78 ± 2.35 | +4.51 ± 5.54 (2,000) |
| Learned | 2,000 | +2.60 ± 0.67 | +1.77 ± 0.55 | +0.82 ± 0.72 | -1.32 ± 1.55 (3,000) |

- **A yes about one strong stranger, by the lines of the deciding test**, also at 2.8 errors, the bar for a second try. It adopts nothing.
- **The weak rows are thin** (2,000 hands each) and rule out no loss. At `formula` D is 2.1 errors behind `full`: there the moves the file hardly makes were worth money, on the flop and the turn.
- D under the council, which is what sits the exam, isn't part of this. Practice seed 1,319,651.

## Learned answers to foreign raises before the flop, beside our best file: ahead among the outside bot, behind at the weak tables: no (26 Dec 2026, $0)

`runs/preflop_search/README.md`. bb/100 more than the plain file, priced at the forks, ± one error.

- **The question.** The outside bot leads our best file, `big-tree`, by 1.23 ± 0.10, because it bets sizes before the flop that ours never learned. Can a search at the table, or a patch of learned answers with every old answer frozen, close that?
- **The census, on a lab file:** only 7% of the decisions after a foreign raise are where the built search starts (pots of two, more than a blind from ours). 75% are in pots of three or more.
- **The search in the lab:** -0.08 ± 0.06 among a stranger of ours. No.
- **The patch on `big-tree`** (48 minutes on 4 cores, 7.8 MB): **+0.22 ± 0.08 among the outside bot, and +0.27 ± 0.08 on fresh cards** (600,000 hands each, both seatings). It passes the rule written before (2.5 errors, twice).
- **All of it is won in pots of two after a big re-raise (+0.42 ± 0.04).** In pots of three or more it loses 0.12 ± 0.03 at sizes near ours. New answers to small opens don't help: -0.16 ± 0.03.
- **The patch cut down to that place** (pots of two after a big re-raise), on cards of its own: +0.27 ± 0.06 and +0.31 ± 0.06 among the outside bot.
- **But both lose at the weak tables,** the full one 0.10 ± 0.03 and the cut one 0.05 ± 0.02 on average (0.22 ± 0.06 at the learned kind), and among another stranger of ours (0.14 ± 0.06). The right answer to a big re-raise depends on who makes it. By the rule neither goes on. Nothing is adopted here.
- Next, on the same page: a patch for raises of 1.6 times ours and more, with which a learner who never saw our file wins 247 to 568 from five of it.

## The big-raise patch: learned answers to raises of 1.6 times ours and more, beside our best file (26 Dec 2026, $0): a yes for the file alone, one weak kind open under the council

`runs/preflop_search/README.md`, part 7. A learner who never saw our file wins 488 bb/100 from five of it after a million hands, because he raises to 6 blinds and our file answers as if it were 2.5. A patch holds answers to such raises (150 minutes on 4 cores, 15 MB); before the flop only, and everything else is the file's. Rule and seeds (1,319,015 to 1,319,028) first. bb/100, ± one error:

| | The plain file | With the patch, `from=1.6` |
| --- | --- | --- |
| A learner, 100,000 hands, wins | 247 ± 19 | **110 ± 13** |
| A learner, a million hands, wins | 488 ± 9 | **339 ± 6** |
| The same with the reading rule `tiny-first` too | 372 ± 12 | **+11 ± 11** |
| LBR6-wide-T, 22,000 deals, wins | 311.2 ± 4.4 | **176.7 ± 4.6** |
| Three weak tables, 900,000 hands, against the plain file | | +0.10 ± 0.04 |
| Among the outside bot, 1.2 million hands, against the plain file | | +0.11 ± 0.03 |
| Among copies | | no fork |

- **Answers from 1.3 times on are out:** -3.29 ± 0.07 at `formula`. The weak players raise to 3.25 to 4 blinds with many more hands than the practice partners.
- **Under today's council** the patch changes -0.09 ± 0.09 at `formula`, **-1.02 ± 0.64 at `amateur`**, +0.47 ± 0.71 at `learned` (about 11,000 hands each). The bar was that less 2 errors no kind is under -2, and `amateur` reaches -2.29: a no by the rule, from few hands. It is asked again on 48,000 fresh hands. Nothing is adopted here.
- **With the reading rule `tiny-first` on both sides, under the council** (a look, fresh tables, 11,400 to 14,400 hands a kind): -0.13 ± 0.24 at `formula`, -0.06 ± 0.57 at `amateur`, -0.62 ± 0.47 at `learned`. The two mends go together.

## Opponents who learn while they play: our file had a hole after the flop, and one word closes it (26 Dec 2026, $0)

**Question (the owner's): how much do we lose when the others adapt to the bot?** Page: `docs/research/runs/adapting/README.md`, plan `PLAN.md` there, seeds 1,319,241 to 1,319,280. All figures bb/100. Not finished: the ordinary people who learn by themselves and the file that thinks are still being played.

- **Somebody who starts with nothing** and learns only by playing against five of `big-tree`'s file (ABR6) wins 247 ± 19 after 100,000 hands, 488 ± 9 after a million and 568 ± 10 after ten million, if they may bet any size. With the file's own sizes they never win (-16 ± 1 after ten million).
- **Half of it was tiny bets after the flop.** The file read a bet of one big blind as a third of the pot and folded as often as against that. Five ordinary people who are told so turn the file's +22.7 ± 0.8 into -7.6 ± 0.7, and the whole best bot's +36.3 ± 3.8 into +13.7 ± 3.3. The council doesn't notice.
- **The mend is a reading rule, `tiny-first`** (`ReadRules` in `engine/crates/blueprint/src/table_play.rs`, off unless named, with tests): a tiny first bet is read as a check, and folds to it are cut to what its price deserves. With it: the told people lose 26.7 ± 0.8 to the file and 37.9 ± 3.9 to the whole bot, ordinary people +0.94 ± 0.19 more than before, the four weak kinds +0.35 ± 0.04 more and none less, copies and LBR6-fcpa6 exactly the same, LBR6-wide-T 57.9 ± 3.3 less. A new learner with foreign sizes after the flop loses 24 ± 3 where he won 257 ± 4.
- **Three other forms were tried first and are out,** by rules written before: folding less to every small bet costs 1.9 to 3 with ordinary people, cutting folds to tiny raises too costs 0.16 to 0.21 at the amateurs, and reading alone (`tiny-check`) leaves a part of the trick.
- **What it doesn't mend:** big raises before the flop. With any size on every street the learner still wins 372 ± 12. The big-raise patch (`docs/research/runs/preflop_search/README.md`, part 7) is for that half.
- The owner said yes to the word on 26 December, 09:28 UTC, if the last checks hold, and they held (10:06 UTC).

## Our best bot no longer folds to tiny bets: the owner's yes, built in (26 Dec 2026, $0)

**`runs/council/FROZEN_TINY_FIRST.md`** (the study: `runs/adapting/README.md`). One word more in the name, `read=...+tiny-first`: a street's first bet after the flop that is far smaller than any the file learned is read as a check, and folds to it are cut to its price. The owner's yes of 09:28 UTC asked that the last three checks show no loss; read whole at 10:07 UTC:

- **Copies of the file:** 0 to the last digit in 300 sessions.
- **wide-T, any size:** 57.9 ± 3.3 less from the mended file: 270.5 instead of 328.4 (22,000 deals).
- **fcpa6, the usual sizes:** 0 exactly (100,000 deals: this attacker never bets so small, so the word never speaks).
- **The whole best bot with the word and without it:** people as they always play +0.1 ± 0.9 (36.5 against 36.3); people who know the trick: it wins 37.9 ± 3.9 instead of 13.7 ± 3.3, +24.2 ± 2.6; people with tiny bets and big raises: 30.3 ± 4.5 instead of 0.0 ± 3.9, +30.3 ± 3.5 (100 sessions of 1,000 hands).

Before them, file alone: ordinary people who know the trick lose 26.7 ± 0.8 to it instead of winning 7.6 ± 0.7; as they always play +0.94 ± 0.19; the exam's weak kinds +0.35 ± 0.04 in the mean, none behind; a learner with a million hands and any size after the flop loses 24 ± 3 instead of winning 257 ± 4.

The play table takes the word at once. An engine module from before today counts as none there (`PLAY_TABLE`), because it doesn't know the word.

## What the one-week bot does better: dropping rare moves is no gift for our file (26 Dec 2026, $0)

**`runs/quick_bot/README.md`.** A bot that an AI made alone in two hours (`runs/week_bot/`) wins more than `big-tree` at some weak tables. It drops every move that it plays under a fifth of the time. Should our file do that too? bb/100, `big-tree` with that rule against `big-tree` as it is, plan first:

| | |
| --- | --- |
| Four weak tables together | +0.56 ± 0.19 (amateur +2.69 ± 0.37, folk +1.73 ± 0.46, formula -1.35 ± 0.31, learned -0.82 ± 0.36) |
| **The attacker with ordinary bets, fcpa6, wins** | **10.93 ± 1.50 more** (five of it, 50,000 deals) |
| The attacker with any bets | -7.25 ± 3.75, so not more |

- **No for the file.** The exam allows fcpa6 10 more, and it costs far more against somebody who looks for the hole than it brings. The mild form (under 5%) costs 1.96 ± 0.77 for 0.31 ± 0.11.
- **In the council, only against recognised amateurs and folk,** it would bring about 1 in the mean of the four. Worth a try, not built.
- **The two-hour bot itself is easy to take apart:** fcpa6 wins 102.3 ± 1.4 from five of it and 40.3 ± 1.3 from five of ours on the same deals, wide-T 332 ± 6 and 324 ± 5. Dropping rare moves is a part of that hole, its training the bigger one.
- **`cut:SHARE:NAME` is one rule for both bots now** (`lbr6::cut`). Making it one had left an edge: a move with exactly the limit's share fell or stayed by rounding. It stays, as in the bot and as written; a test holds it.
- The rest of the rows (the other weak tables of the two-hour bot, a trained attacker, longer trainings) are still being played. Seeds: block `quick-bot`.

## The exam of a bot that thinks has begun: the river alone, without rare moves (26 Dec 2026, $0)

**`runs/exam/thinker/PLAN.md` and `kit/README.md`.** The owner's yes: 08:46 UTC. Our best bot against the same bot with a thinker in pots of two on the river (`C`: `over:streets=river&blind=0.2&known=0.01` on the file, the council on top, `tiny-first` in both). Ten free machines play since 10:42 UTC.

- **Closed at commit 0a654b59c**, the engine as practised (753 tests), confirmed by the reviewer before the start: no mixed row can get in unseen, the candidate is what it says, and no page comes out without both of our own strangers' files.
- **Size:** 50,000 hands a table and test, twice, on fresh deals (1,319,621 to 1,319,650), weak players 1,316,725 and 1,316,726. About 93 core hours.
- **Read in two steps.** A first page without our two older strangers (their files wait for the owner's computer) can refuse the bot and can't pass it. Then the whole page, once: that is the verdict. The two steps were written down at 10:46 UTC, four minutes after the start, before anybody had opened a row.
- **Next in line: `D`,** the same on every street (`D.md`): deals 1,319,791 to 1,319,820, weak players 1,316,727 and 1,316,728.

## The one-week bot, final answer: our file alone is hardly better (26 Dec 2026, $0)

**`runs/week_bot/README.md` (page closed at 12:02 UTC).** An AI that knew nothing of our bot built one alone in two hours. bb/100, one standard error:

| | |
| --- | --- |
| It, among five of our file | **-1.74 ± 0.37** (7.2 million hands) |
| Our file, among five of it | **-0.52 ± 0.51** (3.6 million): no win, though a truly better bot should win there too |
| Four weak kinds, less rake: our best bot less it | +6.4 ± 1.3 on average, clearly ahead at two, clearly behind at one (formula, -7.8 ± 2.1) |
| Four weak kinds: our file alone less it | behind at three of four |

So "ours is better than a quick bot" holds for a table full of ours and for the bot with its council after rake, not in general. What closes the gap is being measured: the two bots that think among five of it (same branch, about 14:30 UTC), and the council's new gate for raises (`runs/council/own_plan/`).

## The bot that sits the exam has no hidden hole on the last two cards, and its notes can't be fooled for more (26 Dec 2026, $0)

**`runs/exam/thinker/holes/README.md` and `runs/one_bot/FOOLED.md`.** Two checks beside the thinker's exam, for `C` (`over:streets=river&blind=0.2&known=0.01`), each by a rule written before its figures.

| Check | Figure | Line | |
| --- | --- | --- | --- |
| A perfect opponent from the river on wins from `C`, less from its file | **-13.96 ± 0.36** bb/100 (80,000 deals) | Not above 0, two errors included | Passed |
| The same from the turn on | **-12.98 ± 0.74** (6,000 deals) | The same | Passed |
| Somebody who fools the council's notes wins from `C`, less from today's best, `trap6` | **-0.105 ± 0.030** big blinds a hand | At most 5 bb/100 over a session (it is -0.44) | Passed |
| The same, `fcpa6` | **-0.023 ± 0.013** | The same (-0.02) | Passed |

- **He still wins a lot from it:** 31.5 ± 0.5 from `C` and 42.4 ± 0.6 from the file on the river, 50.1 and 59.9 from the turn on. Nobody at a table knows what he knows.
- **Not seen by the first check:** holes on the flop and before it, and in pots of three or more. `C` plays as its file there.
- **Today's best bot itself is a little too cheap to fool:** 0.368 ± 0.037 a hand with `trap6` where the price asks 0.30. That is for the council's next version.
- `D` gets both checks next.

## A bot by Pluribus's published recipe on our own file: about level with ours among strong players, far behind it at weak tables (26 Dec 2026, $0)

**`runs/pluribus_yardstick/README.md`; first reading, by the rule in its `PLAN.md`.** The yardstick is our best file with the paper's way of thinking on top. It isn't Pluribus. bb/100, one standard error:

| Ours less the yardstick | `full` | `D` |
| --- | --- | --- |
| Among five of the outside bot (10,200 hands) | +1.07 ± 1.19 | **+3.34 ± 1.16** |
| Three weak kinds (8,000 hands), no council | +2.69 ± 1.81 | +3.33 ± 2.20 |
| Face to face (6,640 hands) | **-3.51 ± 1.11** | Plays now |

- **Face to face `full` is behind,** mostly on the river. All of it lies in the second half of the hands, so chance has a part in it. `D` meets the yardstick next.
- **Estimate against the real one** (it is +2.40 ± 1.27 above the yardstick, and that is all guesses): with the council about +12 at weak tables (+8 to +16), among strong strangers `full` -1.3 (-4.8 to +2.2), `D` +0.9 (-2.5 to +4.4). So nobody can say yet which side of level.
- **What the recipe does and ours doesn't brought nothing here:** thinking in pots of three and more -0.80 ± 0.43, before the flop after a strange raise a loss.
- Its engine part stays on claude/pluribus-yardstick-1 until the second reading.

## The fast trainer takes more than 256 card groups on a street (26 Dec 2026, $0)

**`runs/shared_tree/FINER_FIVE.md`.** Found while a test of finer cards was being prepared: with 1,000 groups on the flop the trainer that the full-size kit uses stops at once. Every page of ours that offered finer cards had only counted the memory.

- **Mended:** with at most 256 hands a deal (the kit deals 128) up to 65,534 groups. With all the hands the limit stays 256. The table of groups by board takes 405 MB instead of 202.
- **Nothing changes with 200 groups:** the same file to the byte (one thread, 60,000 rounds). 740 groups of which 720 are empty give the same training as 20, to the bit (new test `many_buckets_are_the_same_run`).
- **In the engine before its test is read,** so that a yes costs no time. Which finer cards the tree `five` should get, if any, is trained and played on four free machines and read once at 17:05 UTC. "None" is a likely answer.

## Learned answers to foreign raises before the flop, beside our best file: ahead among the outside bot, behind at the weak tables: no (26 Dec 2026, $0)

`runs/preflop_search/README.md`. bb/100 more than the plain file, priced at the forks, ± one error.

- **The question.** The outside bot leads our best file, `big-tree`, by 1.23 ± 0.10, because it bets sizes before the flop that ours never learned. Can a search at the table, or a patch of learned answers with every old answer frozen, close that?
- **The census, on a lab file:** only 7% of the decisions after a foreign raise are where the built search starts (pots of two, more than a blind from ours). 75% are in pots of three or more.
- **The search in the lab:** -0.08 ± 0.06 among a stranger of ours. No.
- **The patch on `big-tree`** (48 minutes on 4 cores, 7.8 MB): **+0.22 ± 0.08 among the outside bot, and +0.27 ± 0.08 on fresh cards** (600,000 hands each, both seatings). It passes the rule written before (2.5 errors, twice).
- **All of it is won in pots of two after a big re-raise (+0.42 ± 0.04).** In pots of three or more it loses 0.12 ± 0.03 at sizes near ours. New answers to small opens don't help: -0.16 ± 0.03.
- **The patch cut down to that place** (pots of two after a big re-raise), on cards of its own: +0.27 ± 0.06 and +0.31 ± 0.06 among the outside bot.
- **But both lose at the weak tables,** the full one 0.10 ± 0.03 and the cut one 0.05 ± 0.02 on average (0.22 ± 0.06 at the learned kind), and among another stranger of ours (0.14 ± 0.06). The right answer to a big re-raise depends on who makes it. By the rule neither goes on. Nothing is adopted here.
- Next, on the same page: a patch for raises of 1.6 times ours and more, with which a learner who never saw our file wins 247 to 568 from five of it.

## The big-raise patch: learned answers to raises of 1.6 times ours and more, beside our best file (26 Dec 2026, $0): it has passed, one question at the second asking

`runs/preflop_search/README.md`, part 7. A learner who never saw our file wins 488 bb/100 from five of it after a million hands, because he raises to 6 blinds and our file answers as if it were 2.5. A patch holds answers to such raises (150 minutes on 4 cores, 15 MB); before the flop only, and everything else is the file's. Rule and seeds (1,319,015 to 1,319,028) first. bb/100, ± one error:

| | The plain file | With the patch, `from=1.6` |
| --- | --- | --- |
| A learner, 100,000 hands, wins | 247 ± 19 | **110 ± 13** |
| A learner, a million hands, wins | 488 ± 9 | **339 ± 6** |
| The same with the reading rule `tiny-first` too | 372 ± 12 | **+11 ± 11** |
| A learner with many sizes only before the flop, a million hands, wins | 389 ± 12 | **+20 ± 7** |
| LBR6-wide-T, 22,000 deals, wins | 311.2 ± 4.4 | **176.7 ± 4.6** |
| Three weak tables, 900,000 hands, against the plain file | | +0.10 ± 0.04 |
| Among the outside bot, 1.2 million hands, against the plain file | | +0.11 ± 0.03 |
| Among copies | | no fork |

- **Answers from 1.3 times on are out:** -3.29 ± 0.07 at `formula`. The weak players raise to 3.25 to 4 blinds with many more hands than the practice partners.
- **Under today's council** the patch changes -0.09 ± 0.09 at `formula`, **-1.02 ± 0.64 at `amateur`**, +0.47 ± 0.71 at `learned` (about 11,000 hands each). The bar was that less 2 errors no kind is under -2, and `amateur` reaches -2.29: a no by the rule, from few hands. **Asked again on 48,000 fresh hands, written down before they were played: -0.51 ± 0.56, down to -1.64, a yes.** It isn't shown that the patch is free there, only that it costs less than 2. Nothing is adopted here.

## Research notes (paraphrased, with sources)

- **Big stack pressure.** A big stack should stay active and attack short stacks: open
  and re-raise wider against them, since they must fold or risk everything. Avoid big
  pots with other big stacks. The source gives no numbers.
  ([PokerNews: Playing the Big Stack in Tournament Poker](https://www.pokernews.com/strategy/playing-the-big-stack-in-tournament-poker-20436.htm))
  - Most of this is about tournament payouts (ICM). In chip terms (cash games,
    play-money tables) it is an exploit of short stacks that fold too much, not a rule.
  - The `bully` option tests it with normal sizes. It never goes all in because a stack is
    short.
- **Stack-to-pot ratio.** SPR is the effective stack divided by the pot on the flop.
  - Low is about 0 to 6. With top pair or an overpair at SPR about 3, getting all in is
    easy.
  - Medium is about 7 to 16; high is 17 or more and wants near-nut hands.
  - [The Poker Bank: SPR](https://www.thepokerbank.com/strategy/concepts/spr/)
  - This is the `commit` option.
- **Push or fold.** No-ante equilibrium shares by seat at 10 big blinds: early seats about
  18 to 25%, cutoff 34%, button 44%. Above about 15 to 20 big blinds, open-raising is
  better. The 15 and 20 big blind rows on that page are estimates.
  ([PokerSkill: Push/fold charts](https://www.pokerskill.com/charts/push-fold/))
  - The heads-up small blind shoves about 58% at 10 big blinds and 62% at 8 (The
    Mathematics of Poker, from the integrator's summary). That is the heads-up row of
    `PUSH_SHARE`.
  - Only the smaller stack needs to be short. That is what `eff_push` tests: raise the
    size of the short stacks, never more.
- **Minimum defence frequency.** MDF = pot / (pot + bet): 75% against a third of the pot,
  67% against half, 60% against two thirds, 50% against the pot.
  ([PokerListings: MDF](https://www.pokerlistings.com/poker-terms/mdf))
  - The app calls on pot odds against the hands that bet, which already defends wide
    against small bets.
  - Against opponents who rarely bluff, folding more than MDF is the exploit. The
    `balanced_river` option (bluff share s/(1+2s), a balanced river bettor) tests the
    other view.
- **Stealing and re-stealing.** Steal from the hijack, cutoff and button. At 1/2, a raise
  to 5 to win 3 breaks even if it works 60% of the time. Re-steal against players who
  steal.
  ([PokerNews: Stealing and Restealing](https://www.pokernews.com/strategy/10-more-hold-em-tips-stealing-and-restealing-25606.htm))
  - The opening charts already steal wide from late seats. `reshove` tests the short-stack
    re-steal.
- **Low-stakes mistakes.**
  - Slowplaying on dry boards: check-raise strong hands instead.
  - Betting too small when the opponent is capped.
  - Not betting weak made hands to take pots early.
  - [PokerNews: GTO Wizard, 3 Mistakes Low-Stakes Players Make](https://www.pokernews.com/strategy/gto-wizard-low-stakes-mistakes-47867.htm)
- **The Mathematics of Poker** (Chen and Ankenman, from the integrator's summary):
  - balanced river bluff share s/(1+2s);
  - thin river value bets in position;
  - geometric sizing, (1+2f)^n = 1 + 2 SPR;
  - jam or fold to about 10 or 11 big blinds;
  - draws near 50% want the money in early.

  These became `balanced_river`, `river_ip_call_share`, `geometric`, `push_chart` and
  `commit_draws`.
- **Modern Poker Theory** (Acevedo, from the integrator's summary):
  - equity buckets, so good hands bet small: `bucket_sizing`, `small_bet_from`;
  - check out of position on boards that favour the raiser: `oop_lead`;
  - no bluffs into calling stations: semi-bluffs no longer go into a player labelled a
    station.

# Group-sequential gates: the proposal (idea A2)

**Status: adopted by Kevin on 3 Dec 2026** (relayed by Manager Fred), with its eight sacrifices
(section 4), for gates on fixed files (case A) pre-registered on or after 3 Dec 2026, with the
futility stop as an option for each pre-registration (Kevin's choice, 3 Dec 2026). The rule
is rule 1 in `docs/research/README.md` and a ground rule in `CLAUDE.md` (section 5 lists how
the applied text differs from the proposal). Prospective only: no gate pre-registered before
3 Dec 2026, running or read, and no completed experiment is reinterpreted. Comparisons of
training configurations (case B, `EVALUATION.md`) read each run on a fixed number of deals
(section 7). Kevin approved the work on A2 from `IDEAS.md` on 1 Dec 2026, on one condition: any
sacrifice is reported to the manager first so that he can decide. Written by the variance
worker session for Manager Fred, 1 Dec 2026, adopted 3 Dec 2026. $0 spent.

## Summary

- **The design.** A condition that today reads z once, at a fixed N, is read at up to four looks
  instead: after 25%, 50%, 75% and 100% of a largest N that is 1.02 times today's N. It passes at
  the first look where z reaches that look's bar: **5.35, 3.70, 2.96, 2.53** (Lan-DeMets
  O'Brien-Fleming spending of the same one-sided 0.62% that "z ≥ 2.5 once" allows). As an option
  its pre-registration may take (Kevin chose to allow it on 3 Dec 2026), a run stops and fails at
  look 2 or 3 if z is below 0.
- **False passes: unchanged.** Exactly 0.621% in theory, as today. On our own deals (heavy tails,
  excess kurtosis 11 to 60, the SE estimated at each look from the deals so far, first looks as
  small as 1,020 deals), 1,360,000 simulated gates with no edge passed 0.609% ± 0.007% of the time,
  against 0.607% for today's rule on the same deals.
- **Chance of passing at the edge a gate is sized for: unchanged** (50.4% against 50.0% in
  theory; 49.9% to 51.5% against 49.5% to 51.2% for today's rule on the same simulated deals).
- **Deals, as a share of today's N** (with the futility stop): 0.74 with no edge, 0.94 at the
  sized edge, 0.82 at 1.5 times it, 0.67 at twice, 0.51 at three times, 0.30 at five times.
  Without the futility stop a gate with no edge plays 1.02 times today's N.
- **On Phase 7's own chunks** (an illustration; Phase 7 stands as read): the gate would have
  stopped after 24,000 of its 30,000 deals and the repeat after 16,000: 40,000 deals in place of
  60,000, about 3.2 of the 9.7 machine hours.
- **Sacrifices** (section 4): largest N 2% higher (more with coarse chunks); last bar 2.53, not
  2.50; an edge read at an early stop overstates the true edge more than today's does; the
  futility option can fail a gate whose edge is real (0.1 point of chance at the sized edge);
  no-loss conditions and BR6 don't shrink; the jobs need a stop rule.
- **The wording** for rule 1 and for `CLAUDE.md`: section 5, applied on 3 Dec 2026, the
  futility option included.
- **Case A only** (section 7): in a comparison of training configurations each run is read on
  a fixed number of deals; EVALUATION.md's looks over runs keep their calibrated levels.

## 1. The design

**Looks.** Four, at 25%, 50%, 75% and 100% of the largest N, rounded to whole chunks; the deals
are played in seed order, so a look is a prefix of the run. The looks and the chunk they fall on
are fixed in the pre-registration, before the run. A look may be missed (a crash, a lost chunk):
the next look's bar then comes from the spending at its own fraction, so nothing is gained by
missing one. No look is added after the run starts, and a run that ends without passing is not
extended (as today: "a result that misses is not run again with more deals").

**Bars.** Lan and DeMets' (1983) O'Brien-Fleming-type spending function,
alpha(t) = 2 (1 - Φ(Φ⁻¹(1 - α/2) / √t)) with α = Φ(-2.5) = 0.621%, the one-sided chance of a false
pass that today's "z ≥ 2.5 once" has. alpha(t) is the chance that a gate with no edge has passed by
the fraction t of its largest N, so the whole run's chance is alpha(1) = 0.621% wherever the looks
fall. The bars at four equal looks are 5.35, 3.70, 2.96 and 2.53; for other fractions
`python tools/sequential.py --deals N --chunk C` prints the look table and the bars, computed
exactly (numerical integration, Jennison and Turnbull 2000, chapter 19). The tests check them
against published values (gsDesign's 4.3326, 2.9631, 2.3590, 2.0141 at one-sided 2.5%; the
O'Brien-Fleming and Pocock constants in Jennison and Turnbull's tables 2.1 and 2.3). O'Brien-
Fleming spending was chosen because it spends almost nothing early (of the 0.621%, look 1
uses 7 parts in a million, look 2 under 2%, look 3 a quarter), so the last bar stays near 2.5
and the largest N barely grows. Pocock-type spending (bars 2.85 to 2.88 at every look) would need
a largest N of 1.22 times today's, and a gate at the sized edge would play 1.03 times today's N on
average. `design.md` has 2 to 5 looks; 4 gives most of the saving (5 looks save 1 to 4 points
more at most edges and raise the largest N to 1.015).

**Largest N.** 1.02 times the N today's sizing rule gives (Phase 7: "the deals that see an edge of
10 bb/100 at 2.5 SE"; Phase 8: the same at 3 or 10 bb/100), rounded up to whole chunks. The
factor keeps today's chance of passing at the edge the gate is sized for: four looks need 1.011
(sized for 50%, as our gates are) or 1.010 (for 80%), and 1.013 with the futility stop; 1.02
covers them all. Rounding up to whole chunks adds at most one chunk, so chunks of 1,000 deals or
less are best: Phase 7's 30,600 would be 31,000 with them, 32,000 with its 2,000-deal chunks.

**Futility (an option for each pre-registration; Kevin chose to allow it on 3 Dec 2026).** Stop
and fail at look 2 or 3 if z < 0. It is non-binding: the
bars are computed as if it were never used, so using it, or ignoring it in a given run, can never
raise the chance of a false pass. With it, a gate with no edge plays 0.74 of today's N, not 1.02.
At the same largest N it costs 0.1 point of chance at the sized edge (49.9% against 50.0% at
1.011); 1.013 wins it back, inside the 1.02 (`design.md`). A bar at z < 0.5 saves more (0.65
of today's N with no edge) but costs 0.5 point and needs 1.021.

**The paired SE at each look.** One SE sample per deal, as today: a deal's replays (the seat
rotations, the duplicate replays) are one sample, and a chunk always holds whole deals, so a look
keeps the pairing. At each look the gate's own estimator (AIVAT or the plain figure, as
pre-registered) is computed over the deals played so far, and its SE from those deals alone: not
pooled with the sizing match, and not carried over from an earlier look. That is the end-of-run
computation applied to a prefix. The fraction t at a look is deals so far over the largest N.

**The measure and its checks at a look.** A gate whose rule picks the measure by a check (Phase
8: "read on AIVAT if its check passed, else on the plain figure") stops early only at a look where
that check passes on the deals so far, on the pre-registered measure; otherwise the run goes on.
The last look reads as today's rule does. An early stop is then a subset of the pre-registered
measure's crossings, so the false-pass chance is never above today's rule's.

**Which conditions are read sequentially.**

| Condition today | Sequential? | How |
| --- | --- | --- |
| Beats by 2.5 SE (z ≥ 2.5): arena or simulator, paired | Yes | As above |
| The no-worse bar: x - 2.5 SE > -2.0 bb/100 | Yes | z' = (x + 2.0) / SE against the same bars |
| LBR wins less, paired, at z ≤ -2.5 (Phase 7's preflop check) | Yes | -z against the same bars; LBR's hands run in seed chunks |
| The repeat on fresh seeds | Yes, on its own | Its own looks and bars; it may run beside the first run; both must pass |
| No checkpoint loses by 2.5 SE; LBR doesn't win more (no-worse) | No | Read once, at today's N: a no-loss check passes by not failing, so an early stop would be a different test |
| BR6 wins less (unpaired; Phase 8 G3) | No | The cost is the training (618 s a seat), not the measuring (5 s); nothing to save |
| Reported, not judged (per seat, reversed lineups) | Not judged | Reported on the deals played |

Each sequential condition is its own test at 0.621%, as each condition is its own 2.5 SE test
today; a gate passes when all its conditions pass. A condition whose deals are shared with a
no-loss condition (Phase 8's G1 and G2 on the same seeds, in different lineups) can still stop
early; the no-loss condition plays on to today's N.

**What a stop reports.** The edge read at the stop, and beside it the bias-adjusted
(median-unbiased) edge, in the stage-wise order (Jennison and Turnbull 2000, section 8.3;
`tools/sequential.py`, `median_unbiased`), with the deals played and the look. The claim is the
pass; the edge read at an early stop overstates the true edge (section 4).

## 2. Error rates and savings, with our own figures

**Exact, normal theory** (`design.py`, `design.md`; the chance of passing in brackets):

| Sized for | Futility | No edge | 0.5 x the sized edge | Sized edge | 1.5 x | 2 x | 3 x | 5 x |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50% | today (fixed N) | 1.00 (0.6%) | 1.00 (10.6%) | 1.00 (50.0%) | 1.00 (89.4%) | 1.00 (99.4%) | 1.00 (100%) | 1.00 (100%) |
| 50% | none | 1.02 (0.6%) | 1.01 (10.6%) | 0.96 (50.4%) | 0.82 (89.8%) | 0.67 (99.4%) | 0.51 (100%) | 0.30 (100%) |
| 50% | z < 0 at looks 2, 3 | 0.74 (0.6%) | 0.91 (10.6%) | 0.94 (50.4%) | 0.82 (89.7%) | 0.67 (99.4%) | 0.51 (100%) | 0.30 (100%) |

Our gates are sized for 50% at the edge (expected z 2.5 at that edge). The design is for that
sizing; `design.md` has the 80% sizing too (0.87 at the sized edge, 0.54 at twice).

**On our own deals** (`bootstrap.py`, `bootstrap.md`). Normal theory assumes z is normal with a
known SE. A real gate estimates its SE from its deals, our deals have heavy tails, and the first
look sees only a quarter of them. So each simulated gate draws its deals with replacement from a
real identical-agent match (six-max: `six-identical-4m`, 200,000 deals; heads-up:
`hu-identical-16m`, 500,000 deals; both from `runs/variance/explore/`, on lab blueprints that go
all in far more often than the real ones, so their tails are if anything heavier), centred so
the true edge is exactly 0, then shifted by the edge wanted; today's rule and the proposed one
read the same deals. The real gates' rows weren't kept, only their reports. Two measures (AIVAT and main), today's N of 4,000, 10,000 and 40,000 deals:

| | Today's rule | Proposed (futility at z < 0) |
| --- | ---: | ---: |
| False passes, no edge (1,360,000 gates; theory 0.621%) | 0.607% | 0.609% ± 0.007% |
| Passes at the sized edge (12 rows of 20,000 gates) | 49.5% to 51.2% | 49.9% to 51.5% |
| Passes at twice the sized edge | 99.3% to 99.5% | 99.3% to 99.5% |
| Deals at no edge, sized edge, twice it (share of today's N) | 1, 1, 1 | 0.74, 0.94, 0.67 |

No row departs from theory beyond its noise, at excess kurtosis up to 60 (heads-up AIVAT) and
first looks of 1,020 deals. A look needs at least 1,000 deals: no smaller look was checked.

**In deals, for our gates.** Today's N from `runs/variance/hands.md` (the sd of a deal pooled from
the gates' own reports) and the variance proposal (`runs/variance/README.md`); expected deals
with the futility stop:

| Gate | Today's N | No edge | Sized edge | 2 x | 3 x |
| --- | ---: | ---: | ---: | ---: | ---: |
| Heads-up search, 10 bb/100, AIVAT (Phase 7) | 30,000 | 22,200 | 28,200 | 20,100 | 15,300 |
| Six-max, 3 bb/100, main (Phase 8 G1's sizing) | 80,000 | 59,200 | 75,200 | 53,600 | 40,800 |
| The same on AIVAT with shared randomness (the variance proposal) | 27,000 | 20,000 | 25,400 | 18,100 | 13,800 |

Where it pays: gates whose matches are the cost (search on every decision: Phase 7 played 0.58 s
a deal, 4.9 hours a run; Phase 8b's six-max search, Phase 9's value networks). Phase 8's
blueprint matches took 94 seconds in all, so there it saves nothing worth having. Our gates have
passed at 2 to 7 times the sized edge so far (Phase 7: z 5.30 and 5.07 against the 2.5 it was
sized for; Phase 8 G1: +21.9 and +18.0 bb/100 against 3), where the saving is a third to three
quarters. The two savings multiply: a six-max search
gate at 3 bb/100 that today needs 80,000 deals on main would need about 27,000 on shared AIVAT,
and about 18,000 expected if its edge is twice the sized one.

## 3. Phase 7's run, read look by look (`phase7_replay.py`, `phase7_replay.md`)

An illustration only: Phase 7's gate was fixed-N and its result stands. With its 2,000-deal
chunks the largest N would have been 32,000, looks after chunks 4, 8, 12 and 16:

| Run | Look 1 (8,000) | Look 2 (16,000) | Look 3 (24,000) | Stops | Reports (bias-adjusted) | As played (30,000) |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| The gate | z 2.12 (bar 5.35) | z 3.25 (3.70) | z 3.79 (2.96) | look 3, 24,000 deals | +16.5 (+16.3) | +20.9 ± 3.9, z 5.30 |
| The repeat | z 4.44 | z 5.05 | | look 2, 16,000 deals | +28.7 (+28.7) | +21.0 ± 4.1, z 5.07 |

Both pass, as they did. The repeat's +28.7 at 16,000 deals against +21.0 at 30,000 is mostly
chance in its early chunks (z 5.05 is far above the bar, so the stage-wise adjustment is small),
and it shows the edge read at an early stop is the least reliable figure a gate gives.

## 4. The sacrifices, for Kevin to decide

1. **The largest N is 2% above today's N**, plus the rounding up to whole chunks (at most one
   chunk; Phase 7 with 1,000-deal chunks: 31,000 for 30,000, 3.3% in all). A gate that reaches the last look plays that many more deals than
   today; without the futility stop, so does every gate with no edge.
2. **The last bar is 2.53, not 2.50.** A run that reaches its last look with z between 2.50 and
   2.53 fails where a fixed run of today's N might pass. The extra 2% of deals makes up for it
   exactly: the chance of passing at the sized edge is today's.
3. **An edge read at an early stop overstates the true edge**, more than today's (which already
   overstates it among gates that pass). Mean ratio of the edge read to the true edge, among
   runs that pass (`design.md`): at the sized edge 1.40 (today 1.32); at 1.5 times 1.12 (1.05);
   at twice 1.05 (1.00); at three times 1.02 (1.00). Among runs that stop early at the sized
   edge, 1.67. Hence the bias-adjusted edge beside it, and an experiments.md entry that never
   quotes an early-stop edge alone.
4. **The futility option can fail a real edge.** 0.1 point of chance at the sized edge, a little
   more below it (at half the sized edge: 10.6% either way at 1.02). A failed gate is not
   re-run (today's rule), so a futility stop is final.
5. **Not everything shrinks.** No-loss conditions (no checkpoint loses by 2.5 SE; LBR doesn't win
   more) and BR6 stay at today's N and cost. A gate made mostly of those saves little.
6. **The figures reported beside the judged one get fewer deals** at an early stop (per seat,
   reversed lineups, AIVAT minus plain, the AIVAT check). They are reported on the deals played,
   with wider SEs.
7. **The jobs change.** Each judged match must save a report per chunk (Phase 7's job already
   does), read z at the pre-registered looks and stop there; the checker must read prefixes;
   `tools/compare.py` must read the simulator's seeds in the same prefixes. About 1 to 2 days, $0.
   A cloud job that stops early wastes at most the chunk in flight.
8. **The SE at look 1 rests on a quarter of the deals.** Checked down to 1,020 deals on our
   heaviest tails (above); a look needs at least 1,000 deals.

## 5. The wording, exact (as proposed on 1 Dec 2026)

**Applied on 3 Dec 2026** (Kevin's adoption, relayed by Manager Fred) to rule 1 in
`docs/research/README.md` and to `CLAUDE.md`'s ground rules, with these changes from the text
below, and no others:

- DATE is 3 Dec 2026, and "after DATE" reads "on or after 3 Dec 2026" (from the adoption day).
- Rule 1's own text changed on 2 Dec 2026 (Kevin): "LBR wins less against it" became the
  exploiter condition (`ROADMAP.md` section 2.2). The paragraph follows the current text, and
  names the exploiter condition among the conditions read once: it is a tolerance bound at 1.96
  with a family-wise false-fail rate, not a 2.5 SE test, so the looks never applied to it.
- The prospective clause says it in full: gates pre-registered before 3 Dec 2026 and every
  completed experiment stand as read, and none is re-read with looks.
- Case A only, with case B's rule (section 7), added at Kevin's request.
- The futility option (in brackets below) is included (Kevin, 3 Dec 2026) as an option each
  pre-registration takes or not, with its cost stated: about 0.1 point of chance of passing at
  the sized edge (0.07 at the largest N of 1.02, `app/tests/test_sequential.py`), and a gate
  with no edge plays about 0.74 of the fixed N in expectation instead of 1.02. Rule 1 says that
  it is non-binding; `CLAUDE.md` gives it as one clause.

The proposal as it stood:

**Rule 1 in `docs/research/README.md`**, today:

> 1. B0 is the floor. A new agent version replaces the previous one only if it beats it by 2.5 SE,
>    LBR wins less against it, and the result repeats on fresh seeds. A change that only saves
>    memory or time may pass a no-worse bar instead, never a claim of strength (Kevin, 29 Nov
>    2026): in paired simulation against the previous version, x - 2.5 SE > -2.0 bb/100 (x its
>    edge), LBR doesn't win more against it (paired), and the result repeats on fresh seeds.

Proposed (the text above unchanged, then one paragraph added; DATE is the day Kevin adopts it):

> 1. B0 is the floor. A new agent version replaces the previous one only if it beats it by 2.5 SE,
>    LBR wins less against it, and the result repeats on fresh seeds. A change that only saves
>    memory or time may pass a no-worse bar instead, never a claim of strength (Kevin, 29 Nov
>    2026): in paired simulation against the previous version, x - 2.5 SE > -2.0 bb/100 (x its
>    edge), LBR doesn't win more against it (paired), and the result repeats on fresh seeds.
>
>    Group-sequential reading (Kevin, DATE; `runs/sequential/README.md`): a gate pre-registered
>    after DATE may read any condition that passes at 2.5 SE (z ≥ 2.5; z ≤ -2.5 when LBR must win
>    less; (x + 2.0) / SE ≥ 2.5 for the no-worse bar) at up to four looks instead of once. The
>    pre-registration fixes the looks (at whole chunks, the first after at least 1,000 deals) and
>    the largest N: 1.02 times the N its sizing rule gives, rounded up to whole chunks. At each
>    look z is read on the pre-registered measure over the deals played so far, with its SE from
>    those deals alone.
>    The condition passes at the first look where z reaches that look's bar, given by Lan-DeMets
>    O'Brien-Fleming spending of the one-sided 0.62% that z ≥ 2.5 allows (5.35, 3.70, 2.96 and
>    2.53 at four equal looks; `tools/sequential.py` for other looks), and its run stops there.
>    [If the futility option is chosen:] It stops and fails at the second or third look if z is
>    below 0. A look where the measure's own check fails can't stop the run. The repeat is read the
>    same way on its own seeds. Conditions that pass by not losing, and BR6, are read once at the
>    N their rule gives. An edge read at an early stop is reported with its bias-adjusted
>    (median-unbiased) value beside it. It never applies to a gate already running or read.

**`CLAUDE.md`, "Ground rules"**: one bullet added after the no-worse bar's bullet:

> - A gate pre-registered after DATE may read its 2.5 SE conditions group-sequentially (Kevin,
>   DATE; rule 1 in `docs/research/README.md`, `docs/research/runs/sequential/README.md`): up to
>   four looks fixed in advance, largest N 1.02 times the fixed N, Lan-DeMets O'Brien-Fleming
>   bars (5.35, 3.70, 2.96, 2.53 at equal looks) from `tools/sequential.py`, the SE at each look
>   from the deals so far[, stop and fail below z 0 at looks 2 and 3]. No-loss conditions and BR6
>   are read once. Never for a gate already running or read.

**In each pre-registration** that uses it, a table like this one (Phase 7's numbers as the
example; `python tools/sequential.py --deals 30000 --chunk 1000 --futility` gives the rest,
and without `--futility` its futility entries are null):

| Condition | Fixed N (sizing rule) | Largest N | Looks after (deals) | Bars | Futility | Measure, and its check at a look |
| --- | ---: | ---: | --- | --- | --- | --- |
| Search beats the blueprint | 30,000 | 31,000 | 8,000; 16,000; 23,000; 31,000 | 5.26, 3.63, 2.98, 2.53 | z < 0 at looks 2, 3 | AIVAT, no unexplained decisions |

## 6. Files

| File | What |
| --- | --- |
| `tools/sequential.py` | Spending functions, the bars, a design's chances and expected deals (exact), the inflation factor, the median-unbiased edge, the futility bars (`futility_bars`), one look's verdict (`decide`: pass, fail or continue), a gate's look table (`--deals`, `--chunk`, `--futility`). numpy only |
| `app/tests/test_sequential.py` | Published bars and constants as anchors, a brute-force simulation, non-binding futility, the stage-wise chance uniform at the true edge (with and without futility stops), `decide` against the exact chances, the futility stop's stated cost |
| `design.py`, `design.md` | The exact tables: bars for 2 to 5 looks, largest N, expected deals, futility, the proposed design, the overstatement at a stop |
| `bootstrap.py`, `bootstrap.md` | The design on our own deals, the SE estimated at each look (about 4 minutes) |
| `phase7_replay.py`, `phase7_replay.md` | Phase 7's chunks read look by look |
| `compat.py`, `compat.md` | Case A beside case B (section 7): the case-B levels recomputed with `calibrate.py`'s functions, and the two stacked uncorrected (about 20 s) |

`bootstrap.py` reads rows files from the variance work (`tools/variance.py`'s format); the two it
used (125 MB and 104 MB) stay out of the repository, as the variance work's rows do;
`runs/variance/explore.sh` and `explore2.sh` make them again.

**Differences from `IDEAS.md`'s sketch.** It used classic O'Brien-Fleming bars (5.08, 3.59, 2.93,
2.54) and a gate sized for 80% (largest N 1.04). Here the spending-function form is used, so the
looks can fall on whole chunks at any fractions, and the factor is computed for our 50% sizing
(1.011, rounded to 1.02 to cover the other cases).

## 7. Case A and case B: A2 beside EVALUATION.md (Kevin's condition, 3 Dec 2026)

Two kinds of looks now exist, and they answer different questions (`EVALUATION.md`, section 2):

- **A2's looks are over evaluation deals**, in a gate that compares fixed files (case A: "is
  this file better?"). The bars above control the chance that a file with no edge passes.
- **EVALUATION.md's looks are over training runs** (case B: "is this training configuration
  better?"): candidate runs at 1, 3 and 5, read against a bank of reference runs with a pooled
  two-sample t, one level a look calibrated by simulation (`runs/s0/evaluation/calibrate.py`).

**The rule** (rule 1, `CLAUDE.md`, ROADMAP 2.1 and 2.11, EVALUATION.md section 6): they are not
stacked uncorrected. In a case-B comparison each run is read on a fixed number of deals, set in
its pre-registration, with no early stop over deals; early stopping happens only across runs,
at EVALUATION.md's calibrated levels. A2's z bars apply only to case-A gates, including the
case-A gates that a case-B PASS leads to (EVALUATION.md, "No winner's curse"), which are gates
on fixed files of their own. Anyone who later wants both at once calibrates the combined error
rate by simulation first, in that comparison's pre-registration. The futility stop is part of
A2, so it too is for case-A gates only: a case-B run is never stopped for futility over deals.

**The check** (`compat.py`, output `compat.md`, about 20 s, numpy only):

1. **The case-B levels stay as calibrated.** `calibrate.py`'s model gives each run's score a
   training effect and an evaluation error of fixed sd: every run on a fixed number of deals.
   Under the null the pooled t is then pivotal, so its per-look level depends only on α, the
   looks and the bank's size, none of which A2 touches. Recomputed with `calibrate.py`'s own
   functions: **0.0107 a look** (recorded 0.0105 and 0.0107, two Monte Carlo estimates) and
   **0.0154 with the guard** (recorded 0.0153). Nothing in `runs/s0/evaluation/` uses
   `tools/sequential.py`, and A2's bars appear in no case-B rule.
2. **Stacked uncorrected, the level breaks.** EVALUATION.md's three-look procedure on the
   blueprint arena (σ_E 0.29 a run, margin 1 bb/100), with each candidate run's arena edge read
   at A2's four looks and its score taken where it stops, the bank on the fixed deals, against
   the same draws with every run on the fixed deals (200,000 draws a row; a run's arena edge
   carries the reference file's own training effect, and ρ is the share of the per-deal
   variance common to every run):

   | σ_T | ρ | False PASS, PASS rule alone: fixed deals | stacked | Full procedure: fixed | stacked | Deals a candidate run, stacked |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
   | 0.21 | 0 | 2.48% | 2.55% | 1.57% | 1.67% | 1.016 |
   | 0.21 | 0.5 | 2.48% | 2.66% | 1.29% | 1.45% | 1.016 |
   | 1.0 | 0 | 2.49% | 2.70% | 2.46% | 2.67% | 0.911 |
   | 1.0 | 0.5 | 2.51% | 2.76% | 2.49% | 2.75% | 0.912 |

   On fixed deals the PASS rule holds the 2.5% it was calibrated for (Monte Carlo sd 0.03
   points). Stacked, every row is above it: a run that stops early is read where its estimate
   is high, and a run that doesn't reads 1.02 times the deals the bank's runs read. The excess
   is small here (up to 0.27 points), but nothing guarantees it stays small on another metric
   or design, and at the arena's point estimate the stacked reading saves no deals at all
   (1.016 of the fixed N: a run with no edge over the reference file rarely stops). One
   illustration on one metric; that is why a combined design needs its own calibration.

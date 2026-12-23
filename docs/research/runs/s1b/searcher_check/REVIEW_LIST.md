# For the independent review (safeguard 4)

**The first review** (PR #310, `REVIEW.md`) read `5ae04f9` and said "not ready". Its findings are answered in
`PLAN.md`, "The four safeguards".

**The second is owed before any launch, and is meant to be short.** `PLAN.md` ends with what changed since:
part the answers to the first review, part the move to Mark 3's 4,096M file (R4). Where to look first:

1. **The choice of (2)** ("Two ways to get there"). Is the comparison fair to (1), a check on R+ first?
2. **The leaf build** (`leaf-build.json`, `tools/s1b_sc/leaf_build.py`). It is the judged job with another file, a
   new seed, no preflop tables and one step after it. Is one Spot machine that deletes itself right for a
   118 GB upload?
3. **The check between the runs** (`prepare.py table`, `leaf_build.values`). Would it catch a bad table? Is
   anything in it too strict for a sound one: the bars were set on 10-bucket tables, R4's has 200 buckets and a
   median of about 30 deals a cell. A false stop costs a delay, not money.
4. **The exploiters' reference and preflop.** The screen's De is from R4, the gate's anchor is R+, and fcpa6
   plays R+'s preflop against all three. Is that said clearly, and is it the right difference for the rule?
5. **B0 played again** on the judged decks, instead of pairing through R+. Is S_off minus B0 (`read.tables`, a
   sum of two differences by deck) right?
6. **The projection against B0** (about -10), the cost, the two caps ($38 together).
7. **The rule** (`read.rule`, `outcomes.py`), changed on the first review's findings and not since: is there
   still a way for winnings from bots to carry a loss among copies? Is stopping a searcher that gains nothing
   among copies more than half the time the right price?
8. **S_fix at 200 buckets** (`bucket_probe/`): do the counts support keeping it as an arena-only arm?
9. **`LAUNCH.md`**: two launches, one checkout, the stop between.

## The list the first review was given (on the plan for R+)

A fresh session, given only `PLAN.md`, `LAUNCH.md` and the code, looks for quality risks. Where to look
first:

1. **The judged decks used again.** Is pairing with the judged S and B0 sound, given that 14 replayed
   shards of 1,750 (and 294 lab hands, `dry_run/README.md`) are what shows
   that S still plays the same? Is anything read there presented as a repeat? (`read.judged_units`, PLAN.md "The readings")
2. **The rule.** S_fix needs one z ≥ 2.5 and the other above -2, and a gain needs one of two readings.
   Are the chance of a false gain (about 1.2%, plus the choice of X on the same data) and the default to
   S_off acceptable? Do the four states of an exploiter (passes, open, fails, not read) leave a gap?
   (`read.rule`, its tests, `outcomes.py`)
3. **The exploiters as a screen.** An open exploiter doesn't hold X back; only a failure does, and S1b's
   gate decides robustness. Is what the screen can miss (PLAN.md, "What the screen sees") acceptable,
   and is it stated plainly enough beside the outcome? Is stopping X nearly half the time at a true De
   of +10 too strict?
4. **Coverage.** S_fix's exploiter reading is owed, not run, and the arena's opponents share its menu.
   Is that enough to choose S_fix?
5. **Reading a stopped run.** The prefix rule and the order (`job.order`, `read.prefix`): can a shard
   that fails twice, or a cap stop, bias a figure?
6. **The pins.** The strategy, leaf tables, archive, sources and seeds against `judged.json` and
   `docs/research/seeds.json`; the refusal to build leaf tables (`job.link_leaf`).
7. **Memory and packing.** 172 GB kept for the mapped files and 5 GB a shard, from the judged run's
   private peaks (4.13 GB for S). S_fix's 32-round cache was measured in the lab only.
8. **The settings.** Rust 1.100.1 is the judged run's; the dry run here used 1.97.0. `REUSE_ARTIFACTS`
   takes the leaf tables and their record and nothing else of the build run.
9. **The cost.** The high case, and what the cap does if the arena or LBR6 is slower on Mark 3 than in
   the lab: those rates come from a container, only the tables' from the judged run.

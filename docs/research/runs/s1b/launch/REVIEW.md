# S1b launch: the independent review (safeguard 4) and the answers

The plan leads to more than $10, so a fresh session was given only `PLAN.md`, `LAUNCH.md`,
`dry_run/` and the code (`tools/s1b_launch/`, its tests), with no conclusions of mine, and
asked for quality risks (8 Dec 2026). It read the branch at d06d8bfd (64 tests passing there)
and recomputed the money table and the exploiter sizes by running `make_config` itself.

Its findings are below in its own order, each with the answer. **Fixed** means changed in the
code or the documents, with a test where one applies; **answered** means no change, with the
reason. The fixes are in 6cbb91b0 (code), 0d80f311 (documents and the minor findings),
99a4c0e8 (M2), 9febcadb (the dry run's script) and 8bc5dbf3 (the stop lines' figures); the
tests went from 64 to 78, all passing.

## Blocking

**B1. The free check ran Development exploiters (fcpa6, wide-H) on the candidate before the
gate.** Fixed. ROADMAP 2.6 keeps wide-H for gates and reports ("never run before a gate"), and
fcpa6 is in the Development set too. The free check now meets the training set only: the tuning
tables, B0, our own agents, LBR6-wide-T and bets off the menu (PLAN.md, "Safeguard 2"). The
bench (A) still plays fcpa6 on C and on R0-P, 8 × 15 deals, for one purpose: its CPU seconds a
deal and its paired sd, which price and size the gate. `read.py` never prints fcpa6's mean
against C at the bench and no stop reads it; A plays no wide-H and no held-out table (PLAN.md,
"The bench and the Development set").

**B2. The bench reading could not evaluate the stops.** Fixed. `read.bench_stops` checks stops
1 to 4 on A's results (illegal actions and failed shards; fallbacks over 1%; C against B0
pooled at z < -2, a table under -2.5 SE, or C trailing R by more than 3 SE; fewer than
min(32, slots) LBR6 shards fitting in memory, or a shard over 10,000 major faults), and prints
each with its figure, its bar and PASS or STOP, then `verdict: GO` or `verdict: STOP`. Stop 5
is `make_config --cap` (exit 2 with a "STOP: the projection ..." line). Tests:
`test_the_bench_reading_checks_the_stops`, `test_a_projection_over_the_cap_exits_2`.

**B3. The dry run was described as done when its record was not.** Fixed. The dry run was run
again in full at the launch commit (9febcadb, a clean checkout, after every code fix above but
the stop lines' printing): bench, leave-one-out and gate each exit 0 and are read, the gate
through a SIGTERM and a restart. Its readings were done again at 8bc5dbf3 and are identical.
The leaf check is done: the leaf job and `search leaf --work` give the same tables sha256 for
the leaf and the pfleaf. `dry_run/README.md` records each with its figures, `dry_run/run.log`
is the run's log, and `dry_run/run.sh` takes its folders from variables, with no session
paths.

## Should fix

**S1. Memory admission rests on short bench shards; no record of major faults; no warm step.**
Partly fixed. Each shard now records `ru_majflt` (`major_faults` in its done.json, the largest
by condition in the summary), and stop 4 stops on more than 10,000 in any bench shard. The warm
read is already there: the job reads the whole leaf file for its sha256 before any shard (about
2 minutes for 119 GB), which leaves it in the page cache, and the memory budget reserves the
mapped files in full (124 GB, 125.4 with the pfleaf) apart from the shards' private memory, so
a short shard's low count of mapped pages doesn't enter the budget. What stays open: a bench
shard (15 deals) is shorter than a gate shard, so a private peak that grows with the length of
a shard would be understated. The 1.25 margin, the 480 GB stop in LAUNCH.md step 6 and the
major-fault count in the gate's own summary are the guard; I did not lengthen the bench shards
(each costs CPU on C, the dearest side).

**S2. A shard failing twice did not stop the pool.** Fixed. The pool is fail-fast: on the first
`.failed.json` it starts nothing more, lets the shards already running finish (their results
are kept for a restart), and exits 2. Tests: `test_a_shard_failing_once_is_rerun`,
`test_a_shard_failing_twice_is_recorded_and_nothing_starts_after_it`.

**S3. The cap used incomplete rates.** Fixed. Every later condition is priced from its own
bench row: the comparison against B0 from `bench-b`, each leave-one-out comparison from
`bench-loo-x-t`, each C-x exploiter side from `bench-loo-x-e`, fcpa6 from its own rows.
`make_config` refuses (exit 2) a missing summary, an incomplete bench or a missing row. Test:
`test_the_later_launches_are_priced_by_their_own_bench_rows`.

**S4. LBR6 fcpa6 had no explicit `--play`.** Fixed. Every fcpa6 command passes `--play R0L`
(R0-P's blueprint with the never-all-in read): one exploiter preflop against C, R0 and R, so
Δe compares one exploiter. `check_config` refuses a config without that agent. PLAN.md,
safeguard 1, row p. Tested in the end-to-end gate test.

**S5. The edge's default, the hardcoded switches and the stated power.** Fixed. `--edge` has no
default and the gate refuses without it. LAUNCH.md's commands name each of Kevin's values at
their start (`S`, `CAP`, `EDGE`, `EXPLOITERS`, `REG`, `LOO_HANDS`, `LOO_DEALS`, `WITHOUT`), the
gate's `EDGE` is left empty and the command won't run without it, and B's and C's caps are a
placeholder 0 that always stops. PLAN.md, "The gate's power, as a whole", gives the whole-gate
pass chance: sized for 10, a real +5 passes about 0.0001, +10 about 0.21, +15 about 0.77; sized
for 5, a real +5 about 0.21 and +10 or more about 0.80. Edge 10 is safeguard 1's row k, over the
line, for Kevin. Test: `test_the_gate_has_no_default_edge`.

**S6. Reporting gaps.** Fixed for the gate: `read_gate` now gives the held-out tables one by
one beside the pooled figure, the arena's illegal actions, and for each exploiter Δe on A6, the
illegal actions on each side and the figures by players at the flop. Answered for the
leave-one-out: it reads the training side only on purpose. ROADMAP 2.6 and 2.9 keep the
development opponents (the held-out tables among them) for judging and reporting, never for
choosing, and the leave-one-out chooses. PLAN.md, "The reading".

**S7. REFER for mixed signs was not registered.** Fixed. The reading is ROADMAP 2.9 as written,
which AMENDMENT.md applies to N ("N's rule"): KEEP only if every figure is above 0 in both
runs, DROP otherwise, with a `mixed` flag beside a DROP whose figures disagree in sign.
Referring a mixed reading to Kevin would be his change to the rule: proposed in PLAN.md, not
adopted. Test: `test_the_leave_one_out_rule_is_roadmap_2_9_as_written`.

**S8. No pre-registration entry.** Fixed as a step. B's and C's configs exist only after A's
measured rates and Kevin's switches, so their entries can't be written now. LAUNCH.md has a
step before B and before C that prints the config's sha256, the commit and the config's agents,
sizes, seeds and leaf digests; the manager session writes the experiments.md entry from it
(PLAN.md, "Pre-registration") and the launch waits for that entry to be merged. The pipeline's
own entry (this preparation and its $0 dry run) is in experiments.md now.

**S9. The paired projection's assumptions.** Fixed. PLAN.md now says which sd each exploiter
uses: fcpa6 the lab's 410, wide-T the lab's 783, and wide-H wide-T's 783 as a stand-in (wide-H
is never run before the gate, so it has no sd of its own until then). With 783 for every
exploiter, C costs $247.31 instead of $147.54; both figures are given, and the bench measures
fcpa6's and wide-T's.

## Minor

**M1. `done_shards` trusted done.json alone.** Fixed. `read.py` checks every downloaded file
against the sha256 its shard's done.json kept and refuses the reading otherwise ("isn't the
file its shard kept"). The job writes done.json last, after its files.

**M2. `merge_lbr6` checks the arms by deal count only.** Answered. The reading sorts each side's
shards by the first deal in their reports and `merge_lbr6` refuses a side whose deals don't
line up with C's, deal by deal, in the deal rows (each row carries its deal number). Seeds are
in the config, one a condition, the same for C's side and the anchor's (`same_deals` copies
it); the test below checks it.

**M3. No test that R0's and R's shard boundaries match C's when the deals aren't a multiple of
the shard size.** Fixed: `test_the_anchor_and_r_sides_play_cs_deals_shard_for_shard`, with
paired sizes that aren't multiples and with two shard lengths.

**M4. The env example's "about 140 GB otherwise" had no source; ARTIFACTS_GB 2 looked small.**
Fixed. The comment now adds the files' own sizes (leaf tables 117.8 GB, Mark 3 5.9, pfleaf 1.4,
the Rust builds about 5, the image and system about 10: about 140; 260 with the leaf's parts
while A builds them). The artifacts are small: about 2 KB a comparison whatever its size and
about 35 bytes a deal of LBR6 deal rows (about 30 MB for the unpaired gate over both runs),
measured in the dry run.

**M5. A wrong kept-leaf path costs nothing at upload and fails only at the job's sha256.**
Answered. LAUNCH.md step 4 lists the kept copies by name and size from the bucket and compares
them with their records before the launch.

**M6. The test count changed three times.** Fixed: PLAN.md gives the count with the commit it
was measured at.

**M7. The $5 cap assumes the kept copy passes its sha256.** Fixed. PLAN.md now says what a bad
copy costs: the job refuses and builds nothing (about 30 minutes, $1.20), and building the leaf
then needs Kevin's $21 cap in a new launch. The job never rebuilds on its own.

**M8. No record of the binaries' sha256.** Fixed. The sources record now holds the search
binary's sha256 and bytes (`engine_binary`); the bindings record already held the module's.
They are recorded, not checked against a value fixed in advance: each launch builds them on its
own machine and a build need not be byte-identical. What the pre-registration freezes is the
engine source digest and the Python files' sha256s, which the job does check.

**M9. No em dashes; scratch paths in `dry_run/run.sh`; no names.** Fixed with B3.

## What the review checked and found correct

The signs of every comparison, Δe and its pass rule, the unpaired SE; seed disjointness across
conditions and runs; the exploiter sizes (Te ≥ 3.753 SE; 47,000, 43,000, 43,000 deals as
registered); the regression trigger as AMENDMENT section 5; every figure of the money table,
recomputed; the leave-one-out's pricing; the leaf checks by tables sha256 for a build and by
whole-file sha256 for a kept copy.

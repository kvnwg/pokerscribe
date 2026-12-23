# Second independent review: the searcher check on Mark 3's 4,096M file (23 Dec 2026)

Safeguard 4, by a fresh session with no part in the plan. Read at `0529378`, against `5ae04f9` (what the first
review, `REVIEW.md`, read). $0: nothing launched or rented, no held-out table run. The plan and the code are not
changed. The scripts behind findings 1, 3 and 4 are in `review_2/`, with their output. bb/100, ± one
standard error.

## Verdict

- **Run 1 (the leaf build, cap $10): ready after the fixes in findings 1 and 3.** It is the right build. But the
  plan's settings delete the machine and its disk even when the table never reached the bucket, and the check
  after it lets some damaged tables through.
- **Run 2 (the play, cap $28): ready after finding 6's text fix, once run 1's table has passed the improved
  check.** Before its cap is set, Kevin should have findings 2 and 4 in front of him: what the answer can lead
  to, and an order that costs less when no gain shows. Neither is a fault in the code.

No finding blocks a launch outright. The base really is R4 everywhere, and the rule does what the plan says.

| # | Finding | Run | Mark |
| --- | --- | --- | --- |
| 1 | The plan's settings delete the only copy of the table when the upload fails, or of the parts at the cap | 1 | fix before launch |
| 2 | No outcome opens a paid S1b step, and the plan doesn't say that a new training would make the tables stale | 1 and 2 | fix before launch (text), then Kevin |
| 3 | The check between the runs passes a table with 15 of its 16 lanes empty, one with a bad part, and one built on other bucket tables | 1 | fix before launch |
| 4 | The exploiters cost about half of run 2 and decide nothing when no gain shows | 2 | fix before launch (price it), then Kevin |
| 5 | S_fix's arena arm can hardly change the outcome | 2 | note |
| 6 | One answer to the first review is marked done and is only half done | 2 | fix before launch (text) |
| 7 | Smaller points | both | note |

## Findings

### 1. Run 1's machine deletes the only copy when it ends badly (run 1, fix before launch)

**What is wrong.** `DELETE_WHEN_FINISHED=true` deletes the machine and its disk at every final state: done,
failed, budget or stopped (`tools/cloud/supervisor.py`, `_finish`). Two of those can come without the table in
the bucket:

- **The upload fails three times.** `flush_big` gives up, and the run is "done", with the message "not uploaded:
  the disk keeps them". Then the disk is deleted.
- **The cap comes during the build.** The state is "budget", and the parts, which are only on the disk, go.

`LAUNCH.md` says the opposite in the table after step 6: "The parts are on its disk, which bills until `cleanup`
deletes it", and for a cut-off upload "don't clean up the disk". By then there is no disk.

**Evidence.** `review_2/self_delete.py` runs the real supervisor on a folder as disk and a folder as bucket:

| Case | `DELETE_WHEN_FINISHED` | Table in the bucket | Disk |
| --- | --- | --- | --- |
| The cap comes during the build | true (the plan) | no | **deleted** |
| | false | no | kept, with its parts |
| The upload fails | true (the plan) | no | **deleted** |
| | false | no | kept, with the table |

A Spot stop, or Google's own stop at the time limit, is not a final state and keeps the disk.

**Cost.** Up to about $9.60 with nothing left, and a new cap to ask for. It is unlikely: the cap leaves 1.5 hours
over the central case, and I have no measured failure rate for the upload.

**Fix.** Set `DELETE_WHEN_FINISHED=false` for run 1. In `LAUNCH.md`, make `cleanup` a step of its own, right after
`table ready` and the size of the bucket's copy, and correct the two rows. The stopped disk costs about $0.09
an hour, $2.14 a day, so the clean-up has to be done the same day (R+'s was left for 17 hours). Run 2 can keep
`true`: its results are small and go up as it plays.

### 2. What the money can decide (both runs, fix before launch, then Kevin's decision)

**What is wrong.** The plan is honest that S_off will land near -10 against B0. It leaves out two things that
matter for the decision.

**First, no outcome opens the next paid step.** R4 starts near -12.9 (-14.63 + 1.74), so S_off needs about
**+14.4** over R4 to reach S1b's +1.5. The plan expects about +3, and the judged S gained 8.72. In plain
words:

| Outcome | What the project can do next | What it can't |
| --- | --- | --- |
| S_off goes forward | name S_off on R4 as S1b's candidate C, in place of the defective S | launch S1b: at about -10 it goes back to Kevin under ROADMAP's rule |
| S_fix goes forward | plan its table and exploiter readings, a new cost | name it as C yet |
| No gain, or a loss | take search out of S1b's plan and put the money into the blueprint | say search can't help: a true +3 from bots with 0 among copies ends here 57% of the time |
| An exploiter fails | look for the cause at $0; no launch with a searcher | |
| An exploiter isn't read | ask for more deals and a new cap | name C yet |

S_off is already the baseline searcher (`MANAGER.md`, 22 Dec), so the outcome that would change the plan most
is "no gain".

**Second, the tables may not last.** The re-check's order of work puts the multiway menu next, "if it helps, a
full-scale training", and only then "the validated searcher on the best blueprint, gated"
(`RECHECK_2026-12-22.md`, steps 3 and 4). A new training gives a new file, and leaf tables fit one file only.
R4's would then be as useless as R+'s are now, and the strength reading would be about a file no longer in use.
`PLAN.md` says R4's tables "are S1b's too if a searcher goes forward" and doesn't mention this.

**"Leans pessimistic"** (`PLAN.md:160`) is a hypothesis in ROADMAP. The one reading that bears on it is small: R0-P
was -18.3 ± 2.5 at the training tables and -14.9 ± 3.5 at the held-out ones, a difference of +3.4 ± 4.3. Even
taken whole, that doesn't close a gap of 11.5.

**Is it still worth it?** I think so, for one reason: no sound searcher has been read at full scale, and
whether search adds anything decides what S1b looks like. It is worth it as a question about search, not as a
step towards S1b's bar.

**Cost.** Up to $26 on a file that may be replaced. bb/100: none, since nothing is promoted.

**Fix.** Put the two points and the table above in "In short". Ask Kevin, with the caps, whether to run now or
after the multiway menu's $0 screen (#302) has reported.

### 3. The check between the runs has three blind spots (run 1, fix before launch)

**What is wrong.** `prepare.py table` is good on the header and the size. On the values it is weaker than the
plan says:

- **It reads one lane of 16.** `leaf_build.values` looks at lane 0 only. The search uses all 16.
- **A whole bad part passes.** The table is built in parts of 256 turn starts. One part is 5 or 6 of the 1,000
  starts looked at, so 99.5% are still above 0, and the bar is 99%. The number is also printed rounded to two
  decimals.
- **The bucket tables aren't compared.** Run 1 records the sha256s of the three k200 files it was given (from a
  folder on the Mac), but the job checks only their sizes and `table_checks` never looks at the sha256s.

**Evidence.** `review_2/stop_blind_spots.py` puts stand-in tables (45,999 starts, 16 lanes, 8 buckets) through the
plan's own two functions:

| Table | Median | Above 0 | `prepare.py table` |
| --- | --- | --- | --- |
| Sound | +0.96 | 1.000 | table ready |
| Built with other bucket tables of the same sizes | +0.96 | 1.000 | **table ready** |
| Lanes 1 to 15 all zero | +0.96 | 1.000 | **table ready** |
| One part of 256 starts with the seats swapped | +0.96 | 0.995 | **table ready** |
| Two parts swapped | +0.96 | 0.989 | STOP |
| Every start swapped | -0.96 | 0.000 | STOP |

**How likely.** Not very. Each part has a checksum, both versions of the builder gave equal lab tables, and the
k200 folder is the one earlier runs used. I found no sign that any of the three has happened.

**Cost.** Run 2's $18.26, and worse, a wrong answer about search with nothing to show it was wrong. How many
bb/100 depends on the damage.

**Fix.** All cheap, and `leaf-build.json` has to be made again because it pins `leaf_build.py`:

1. Move through the lanes with the sample: the i-th start looked at reads lane i mod 16 (not the start's own
   number, which goes up by 46 and would reach only the even lanes). One bad lane is then 6% of the sample and
   fails the 99% bar. Check the bar on a sound lab table first: other lanes may follow the hands less closely.
2. List every start at or below 0, and say STOP if five sampled ones in a row are.
3. Compare the record's `tables` with the judged build's sha256s, already in the repo
   (`../r0_search/judged_results/build/s1b-r0s-sources.json`; `../blueprint2/m4r/m4r.json` pins the same).
   Checking the Mac's folder in `prepare.py sources` as well would catch it before any money is spent.

### 4. Half of run 2 is spent before anyone knows whether it is needed (run 2, fix before launch, then Kevin)

**What is wrong.** LBR6 on S_off is 195 of run 2's 405 core-hours. By the rule it matters only if S_off or S_fix
gains (steps 3 and 4). S1b's own plan already reads the strength first and launches the exploiters only on a pass
(`../launch/PLAN.md`, row q, "built"). This plan doesn't price that order.

**Evidence.** `review_2/order_cost.py`, with the plan's rates and its real rule. Strength alone is $9.86, the
exploiters alone $9.21 (a second start costs about $0.80). Average cost with run 1:

| Truth: S_off against R4 | Chance of a gain | (2) as planned | (2), exploiters only after a gain | Strength on R+ first, then all of it on R4 |
| --- | --- | --- | --- | --- |
| Nothing gains anything | 1% | $25.90 | $17.59 | $10.04 |
| +3 from bots, -2 among copies | 13% | $25.90 | $18.68 | $12.26 |
| +3 from bots, 0 among copies | 43% | $25.90 | **$21.44** | $19.03 |
| +3 from bots, +5 among copies | 93% | $25.90 | $26.06 | $34.08 |

**The second launch changes no chance in the plan's tables**: the exploiters' deals play no part in steps 1 and 2.
What is lost is S_off's robustness reading when no gain shows, which is one of the plan's three answers.

**The last column** is a fairer version of the plan's way (1), which priced the exploiters into the first check.
It needs no build before the first answer, since R+'s tables exist until 12 Jan. But it takes a "no" on R+ as the
answer for R4, and a real gain has to show twice: at +3 and 0 it gets through both about 1 time in 5, not 2 in 5.

**Cost.** About $4.50 on average at +3 and 0, $8.30 if search gains nothing; $0.80 lost at most.

**Fix.** Split run 2's config in two, as `make_config --part` does for S1b's gate, with a cap for each (the high
cases are about $13.70 each). I would keep way (2) and split it. If Kevin mainly wants to know whether search adds
anything before the menu is settled (finding 2), strength on R+ alone answers that for about $10.

### 5. S_fix's arena arm can hardly change the outcome (run 2, note)

The lab read S_fix minus S_off at +0.5 ± 3.9 on V128, which has about 108 searched multiway decisions per 1,000
hands. Mark 3's menu had 25 to 40. Scaled down, the expected difference is a few tenths, as the plan says. This
arena detects 4.6. In the plan's own simulation S_fix is chosen under 2% of the time unless it is truly about
5 better.

**Cost.** About 45 core-hours, $1.95. **No fix needed**: the plan says that a flat S_fix proves nothing. If the caps
have to come down, this is the first thing to drop.

### 6. The first review's finding 6 is only half answered (run 2, fix before launch, text only)

`PLAN.md:363` says "both lab readings cited; the reader prints multiway decisions per 1,000 hands". Neither is quite
so:

- The lab reading on the menu closest to Mark 3's, **+0.07 ± 3.67** among copies (`../b_lab/results_n/README.md`),
  is nowhere in `PLAN.md`. Only V128's are.
- The count is worked out (`read.py`, `multiway_per_1000_hands`) and saved in `read.json`, but
  `prepare.py result` doesn't print it.

**Cost.** None in dollars. A reader would expect more from the arena than the closest evidence supports. **Fix.**
Cite the reading, saying it was S and not S_off, and print the count beside Da.

### 7. Smaller points (notes)

- **The packing** (run 2). "The judged run's 85% packing" is that run's planning figure. Its shard records give
  **96.6%** (3,851 shards, 4.59 hours). At that, run 2 is about $16.20 central and $23.20 high, so the $28 cap has
  more room than stated.
- **Only the procedure stops run 2** (run 2). Its job checks the table's record, sha256 and header, but not that
  `prepare.py table` said `table ready`. The value look is seen by whoever runs step 6 and by nothing else.
- **After a cap stop** (run 1). `LAUNCH.md` says never to `resume` then. With finding 1 fixed, kept parts are useful
  only if Kevin sets a new cap, so that row should say so.

## Checked and found sound

**The leaf build**
- `leaf-build.json` against the judged build's config, key by key: they differ in the file, the seed, the preflop
  tables, the text and the source digests, as the plan says. Same menu, buckets, 16M deals and 16 lanes.
- Run 2 can play only R4's tables: it checks the record, header and sha256, never builds, and the engine refuses
  tables made from another strategy file (`engine/crates/search/src/agent.rs:344`).
- 320 GB holds the parts and the table together (about 280 GB). A Spot stop during the build or the upload goes on
  from the disk.

**The new base**
- Every arm, field, base and difference reads R4. R+ is left only as LBR6's third target and as fcpa6's preflop,
  the same exploiter as in the formal test and the gate. I found nothing still read against R+ by accident.
- S_off minus B0 is the right sum, deck by deck, of two differences on the same decks.
- R4's figures match `experiments.md`: +1.93 ± 0.39, +1.55 ± 0.39, maniacs -2.35 ± 0.68, De +0.00 ± 1.27 and
  +0.78 ± 3.52.
- The plan's list of changes matches the diff from `5ae04f9` in `tools/s1b_sc/`. Outside this folder and
  `tools/s1b_sc/` I compared the list of changed files only.

**The rule**
- `outcomes.py` gives the plan's three tables again, exactly. Every outcome can be reached. The truths are gains
  over the base, so the move to R4 doesn't change them.
- Winnings from bots can't carry a loss among copies that the arena can see. What is left, a true -2 going forward 12% of
  the time, is stated and goes to Kevin.

**The first review's answers.** 1 to 5 and 8 are done as described. 6 is half done (finding 6). 7 is settled for R+'s
tables, and finding 2 is its new form. The bucket probe supports keeping S_fix as an arena-only arm.

**Cost and rules**
- Both cost tables add up by hand, and both high cases fit their caps.
- `prepare.py sources` and both config checks match, and the tests in `tools/s1b_sc` pass.
- Seeds are registered, both budgets are marked not approved, no gate or B0 setting is changed, and the one unknown
  cost (S_fix unread by the exploiters) is sent to Kevin.

## Verified, suspected, not checked

- **Verified** by running it: findings 1, 3 and 4, the packing, and everything above that names a command or a script.
- **By reading only**: findings 2, 5 and 6, and the statements about Spot stops.
- **Suspected**: that lanes 1 to 15 of a sound table would pass the same bar as lane 0, and that the 0.5 median isn't
  too strict at 200 buckets.
- **Not checked**: the leaf builder's code changes since the judged build (this clone is shallow; the plan's evidence
  is one lab table with all 73,598,400 values equal), today's Spot prices, and anything on the cloud.

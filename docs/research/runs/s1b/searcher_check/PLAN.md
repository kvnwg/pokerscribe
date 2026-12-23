# The searcher check on Mark 3's 4,096M file: which searcher, and how good is it (plan, 23 Dec 2026)

**Status: proposed. Nothing here is launched, rented or paid; both caps are Kevin's.** bb/100
throughout, ± one standard error. The runs' sizes, seeds and rule are fixed in
`tools/s1b_sc/make_config.py`, `leaf-build.json` and `searcher-check.json` before them; the reader is
`tools/s1b_sc/read.py`, pinned by the config's sources. First planned on R+ (22 Dec), reviewed
(`REVIEW.md`, PR #310), then moved to the new base; the last section lists what changed since that review.

## In short

- **The question.** Which multiway setting should the six-max searcher use, and how good is the finished
  agent? The judged run (13 Dec, `../r0_search/`) read S minus R+ at +8.72 ± 1.23 at the seven tuning tables;
  the lab then found S's multiway setting defective (`../multiway_fix/RESULTS.md`).
- **The new base.** Mark 3's 4,096M file (**R4** here) passed its formal test against the 1,024M file (**R+**)
  on 23 Dec: +1.93 ± 0.39, repeat +1.55 ± 0.39, no more exploitable by LBR6 (`../blueprint2/m4r/`, PR #311).
  It is S1b's base candidate, so every arm, opponent and difference here is on it. Search needs leaf tables
  built from the file it plays, and R+'s don't fit: the engine refuses them.
- **Two runs, with a stop between.** Run 1 builds R4's leaf tables and plays nothing. Its records are
  checked. Run 2 then plays S_off (the baseline searcher) at the tables, among five R4 and against LBR6,
  and S_fix (its challenger) among the same five R4.
- **Three answers, never one score:** winnings at the bot tables, general strength, robustness.
- **The money.** Central $7.64 + $18.26 = $26, high $35. Proposed caps **$10** and
  **$28** (neither approved).
- **What it can't change.** S_off will most likely land near **-10** against B0 at these tables ("What to
  expect against B0"), far below S1b's +1.5 bar. "Goes forward" names the searcher to carry; it is **not** a
  reason to launch S1b, whose own bars (`../../../ROADMAP.md`, "Before any paid S1b step";
  `../launch/PLAN.md`, the gain-per-dollar bar) go to Kevin first.
- **It promotes nothing**, and the judged reading stands as it was read.

## Two ways to get there

| | (1) Check on R+ now, then again on R4 | (2) Build R4's tables, then one check on R4 |
| --- | --- | --- |
| First | the check as planned on 22 Dec, $17.87 central | the build, $7.64 |
| Then | if a searcher goes forward: the build and a second check, $26 | the check, $18.26 |
| Central, in all | **$44** (or $17.87 if nothing goes forward) | **$26** |
| What it tells | the setting on R+; the final agent's strength only after the second check | both, on the file S1b would use |
| Deadline | 12 Jan 2027, when R+'s tables are deleted | none |

**Recommended: (2).** (1) costs less on average only if its first check has a chance under about 31% of
ending "goes forward", **and** a "no" on R+ is then taken as the answer for R4 without reading it. The rule
goes forward 43% of the time even for a searcher that gains 3 from the bots and nothing among copies ("What
each outcome's chance is"). If search gains nothing at all, (1) stops $7.64 sooner; that is its one
advantage. Building R4's tables after a check on R+, without the second check, costs the same as (2)
($26) and leaves the final agent unread.

**One machine for both steps** would be the 512 GB one: about $28, and no natural place to stop. The
128 GB machine that built R+'s tables does the build for two thirds of the price an hour, but can't play on
them (117.8 GB of tables).

## The arms

All searchers on `strategy-4096000000.bps` (R4, sha256 `6941478e...aecf8`), k200, its own new leaf tables
and the read `never-all-in+near-all-in`. Two-player search is the same in both: 400/300/1000 iterations.

| Arm | Pots of three or more | Read at | Role |
| --- | --- | --- | --- |
| R4 | the blueprint | everywhere | the base of every difference, and the arena's field |
| S_off | `multi=off`: R4 plays them | tables, arena, LBR6 | the baseline searcher |
| S_fix | S's budget with `mcache=32&mfocus=on&mkeys=bucket` (the lab's fix) | arena | the challenger |
| R+ | the 1,024M blueprint | LBR6 only | the anchor of S1b's exploiter condition (below) |
| B0 | | the tables, against R4 | the floor |

**S_fix at 200 buckets.** The lab's fix pools the opponents' hands by bucket, and Mark 3's 200 buckets
make smaller pools than the lab's 10 (review, finding 4). Counted at $0 on the real 200-bucket tables,
with the bar written first (more than half of the opponents' rows at 10 or more updates, the fix's own
M1): **it passes**, on both streets, on the engine's small test spot and on Mark 3's own menu (added after
the first had passed, because the first is the easier one). On Mark 3's menu 64% of the flop rows and 80%
of the turn rows got there; with the lab's 10 buckets, 77% and 89% (`bucket_probe/`). So S_fix is in, but
trained about a third to a half as much as in the lab.

**S as judged is out**, and so is the comparison with it. Its judged shards were played on R+ with R+'s
tables, so S_off minus that S would mix the base and the searcher. S can't go forward anyway.

**S_pf is left out.** The judged run read S_pf minus S at -0.75 ± 0.56 on 35,000 decks (97.5% upper end
about +0.35). Its preflop search is the same code under S_off or S_fix.

## The three answers

Reported apart, each with its 95% interval (`read.ANSWERS`), and never added or averaged. An agent can
win from bots and still be weak or exploitable, which is what S's defect looked like.

| Answer | Figures | What it can't say |
| --- | --- | --- |
| **Winnings at the seven bot tables** | S_off minus R4, S_off minus B0, R4 minus B0; each table apart, **maniacs on its own line** | strength against good players: rule bots pay for mistakes a blueprint doesn't make |
| **General strength** | S_off and S_fix minus R4, at one seat among five R4; S_fix minus S_off there, with how often S_fix searched a pot of three or more | play against any other strategy: the opponents are copies of one blueprint, on the same menu |
| **Robustness** | what LBR6-wide-T and LBR6-fcpa6 win from **S_off, the finished agent**; beside it, what they win from R4 and from R+, and the differences De | S_fix's robustness; that S_off is hard to exploit: LBR6 is a lower bound, from one seat |

**Maniacs.** R4 has been behind R+ there in all four readings, -2.35 ± 0.68 pooled (picked out of seven tables
after looking, so perhaps flattered). S_off minus R4 at that table alone has an SE of about 3.8: it shows
whether search changes play there by a lot, as the judged S did on R+ (+17.2 ± 3.4), not whether it makes up
2 points. No rule reads it.

## The readings

| Reading | Unit, pairing | Size | Seed |
| --- | --- | --- | --- |
| Tables: S_off against R4 at the seven tuning tables (`compare.py`, "replayed 6 times") | a deck of six hands, R4 on the same deck | 30,000 hands a table | 1,301,833 to 1,301,839, the judged run's decks |
| Tables: R4 against B0 | the same decks | the same | the same |
| Arena: each arm alone at one seat among five R4, all-in equity | a deal (the arm in every seat), all arms on the same deals | R4, S_off, S_fix 24,000 deals each | 1,316,451 |
| LBR6-wide-T against S_off, R4 and R+ | a deal, paired | 9,000 deals | 1,316,452 |
| LBR6-fcpa6 against S_off, R4 and R+ | a deal, paired | 14,000 deals | 1,316,453 |
| Decision speed of S_off and S_fix (p50, p95, p99, worst; reported, never a bar) | a decision | 600 deals (about 85 decisions in pots of three or more) | 1,316,454 |

**B0 is played again, and nothing of the judged run is reused.** The judged R+ and B0 rows could still be
paired, but only through R+: S_off minus R4, plus R4 minus R+, plus R+ minus B0. That needs R4 against R+ on the
same decks, which costs as much as R4 against B0 (**$0.35**). Playing B0 leaves two terms instead of three
and makes the replay check unnecessary. The decks stay the judged run's, so anyone can still set the judged
R+ minus B0 beside this one deck by deck.

**The exploiters read S_off only.** Against S_fix, LBR6 needs about 1,000 solves for each multiway decision
(`../multiway_fix/DESIGN.md`, section 4), which no budget here covers.

**Which preflop, and which reference.** S1b's gate compares the candidate's exploiter readings with a fixed
anchor, R+ with these reads (`../../../ROADMAP.md`, question 32), and its fcpa6 plays R+'s preflop against
every target (`../launch/PLAN.md`, row p). So here:

- fcpa6 plays **R+'s preflop** against all three targets, as in the gate and in R4's formal test. wide-T works
  out its own.
- The screen's De is **S_off minus R4**: what search adds to the exploiters' winnings, on one file.
- **S_off minus R+**, the gate's own difference, is reported beside it and decides nothing here. R4 minus R+
  was read at +0.00 ± 1.27 (fcpa6) and +0.78 ± 3.52 (wide-T), so the two should be close. The R+ sides
  cost under $0.10.

## What each size can see

The 95% interval is the figure plus or minus the half-width given (1.96 SE). Detectable is the effect
read at 2.5 SE with 80% power (3.34 SE).

| Comparison | SD a unit (source) | SE | 95% interval | Detectable |
| --- | --- | --- | --- | --- |
| S_off - R4, tables | 158 a deck (the free check, 560 decks) | 0.84 | ± 1.7 | 2.8 |
| S_off - B0, tables | 250 a deck (an estimate: S minus B0 measured 290 in the judged run, and S_off differs from its blueprint less than S does) | 1.34 | ± 2.6 | 4.5 |
| R4 - B0, tables | 211 a deck (the judged run, R+ minus B0) | 1.13 | ± 2.2 | 3.8 |
| S_off - R4, maniacs alone | 270 a deck (the free check, 80 decks) | 3.82 | ± 7.5 | 12.8 |
| S_off - R4, arena | 301 a deal (`../multiway_fix/`; the free check gave 257) | 1.94 | ± 3.8 | 6.5 |
| S_fix - R4, arena | 356 a deal (`../multiway_fix/`; the free check gave 293) | 2.30 | ± 4.5 | 7.7 |
| Da = S_fix - S_off, arena | 214 a deal (`../multiway_fix/`, 3,000 deals; the free check's 500 gave 121) | 1.38 | ± 2.7 | 4.6 |
| De wide-T on S_off | 783 a deal (`../launch/PLAN.md`; the free check gave 741) | 8.25 | ± 16.2 | 27.6 |
| De fcpa6 on S_off | 470 a deal (`../launch/PLAN.md`; the free check gave 444) | 3.97 | ± 7.8 | 13.3 |
| The same two from R+, wide-T | 941 a deal (at most: 783 with the 522 measured between 4,096M and R+) | 9.92 | ± 19.4 | 33.1 |
| The same two from R+, fcpa6 | 618 a deal (at most: 470 with the 402 measured between them) | 5.22 | ± 10.2 | 17.4 |
| wide-T against S_off, on its own | 816 a deal (the free check, 120 deals) | 8.60 | ± 16.9 | 28.7 |
| fcpa6 against S_off, on its own | 377 a deal (the free check, 200 deals) | 3.19 | ± 6.2 | 10.6 |

For scale, the judged S minus R+ had an SD of 230 a deck and an SE of 1.23. If S_off gains at full scale
what it did in the lab beside S (+4.34 against +13.68, `../blueprint2/route_l/free_check/`), it would be near +3
at the tables: just above what this size detects.

**What to expect in the arena** is less clear than the lab's figures suggest. V128's +10.0 ± 5.5 for S_off
and 34.5 ± 5.5 for the fix come from a game with far more pots of three or more. On Mark 3's own menu
those are rare (25 to 40 searched decisions per 1,000 hands in two lab runs, against 108 on V128), so
S_fix minus S_off may well be a few tenths, and "S_off, because it is simpler" is then the expected
answer, not a finding about multiway search.

**What to expect against B0.** R+ minus B0 was -14.63 ± 1.13 at these tables (the judged run) and R4 is
+1.74 ± 0.28 better than R+ (its two readings), so R4 starts near -12.9. With +3 from search, S_off lands
near **-10**; to reach S1b's +1.5 it would have to gain about 14. The judged S read -5.91 ± 1.55 on R+, so S_off
may well read below it here: S won more from the bots, and lost among copies in the lab. These are B0's own
tuning tables, so the projection leans pessimistic.

## The rule, fixed in advance

`read.rule`, on the prefix of shards every table has. z is the figure over its SE. **Winnings from bots
never outweigh a loss among copies.**

1. **Setting.** X is **S_fix** only if S_fix minus S_off and S_fix minus R4 both have z ≥ 2.5 in the
   arena. Otherwise, a tie included, it is **S_off**: simpler, cheaper, and the one the exploiters can
   read.
2. **Gain.** S_off **loses** if S_off minus R4 has z ≤ -2 in the arena or at the tables. Otherwise it
   **gains** if the arena's z is ≥ 2.5, or if the tables' z is ≥ 2.5 and the arena's estimate is at least 0.
   Otherwise no gain is shown. S_fix gains by step 1.
3. **Exploiters**, on S_off: a screen for a collapse, not a proof of robustness. De is what LBR6 wins
   from S_off minus what it wins from R4. An exploiter **passes** if De + 1.96 SE < Te (wide-T 20,
   fcpa6 10), **fails** if De is at least Te and De - 1.96 SE > 0, and is **open** otherwise. One that
   is missing, or whose SE is still above its Te when the cap stops the run, is **not read**.
4. **Forward.** X goes forward if it gains, both exploiters are read and neither fails. Forward means
   the searcher S1b would carry; S1b's gate decides its robustness at its own sizes. An open exploiter is
   named in the outcome and in the report.

The rule is read once, after run 2 ends or its cap stops it. There are no looks. The rule is the one the
review led to on 23 Dec, with R4 in R+'s place: the new base gave no reason to change it, the sizes or the
arms' split. It was written before anything ran on Mark 3; the free check, read before its last change,
decides nothing.

**What each outcome's chance is** (`outcomes.py`, 20,000 simulated runs a row through the real rule, with
the SDs above):

| Truth against R4, bb/100 (LBR6 wins nothing more: De 0) | S_off forward | S_fix forward | Stopped by an exploiter | No gain shown, or loses |
| --- | --- | --- | --- | --- |
| Nothing gains anything | 0.8% | <0.1% | <0.1% | 99% |
| S_off +3 from the bots, 0 among copies | 43% | 0.1% | 0.6% | 57% |
| S_off +3 from the bots, **-2 among copies** | 12% | <0.1% | 0.2% | 87% |
| S_off +3 from the bots, **-3 among copies** | 4.9% | 0 | 0.1% | 95% |
| S_off +3 from the bots, **-5 among copies** | 0.3% | 0 | <0.1% | 100% |
| S_off +3 from the bots, +5 among copies | 91% | 0.6% | 1.2% | 7.4% |
| S_off +4.3 and +10, S_fix +0.5 on it (the V128 lab) | 97% | 1.7% | 1.4% | 0 |
| S_off +3 and +5, S_fix 5 better than S_off among copies | 13% | 84% | 1.2% | 1.3% |
| S_off +3 and +5, S_fix 5 worse than S_off among copies | 91% | 0 | 1.3% | 7.4% |

The new base changes none of these chances: they depend on the sizes, the SDs and the rule, and the truths
are gains over whatever the base is. The price of protecting play among copies is in the second row: a
searcher that gains 3 from the bots and nothing among copies goes forward less than half the time. The
third row is what it still lets through: a loss of 2 among copies is too small for this arena to see
reliably.

| True De, wide-T and fcpa6 (the gain as in the V128 lab) | Forward | of which with an exploiter open | Stopped by an exploiter |
| --- | --- | --- | --- |
| 0 and 0 | 99% | 51% | 1.3% |
| +10 and +5, inside both limits | 80% | 75% | 20% |
| +20 and +10, at both limits | 25% | 25% | 75% |
| +30 and 0 | 12% | 11% | 88% |
| 0 and +15 | 11% | 10% | 89% |

**What the screen sees:**

| Screen | SE | Fails from an estimate of | Chance it fails at a true De of 0 | +5 | +10 | +20 | +30 | Caught 4 times in 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wide-t, 9,000 deals | 8.3 | +20 | 0.8% | 3.5% | 11% | 50% | 89% | +27 |
| fcpa6, 14,000 deals | 4.0 | +10 | 0.6% | 10% | 50% | 99% | 100% | +13 |

It can miss a moderate weakness: a De between fcpa6's limit of 10 and about +13, or wide-T's 20 and about
+27, can go forward and be found by S1b's gate, at the cost of that gate's run.

| Outcome | What it changes |
| --- | --- |
| S_off goes forward | S_off on R4 is the searcher to carry: C in `../launch/PLAN.md` becomes S_off on R4. Whether S1b launches at all is a separate decision, Kevin's, with S_off minus B0 in front of it |
| S_fix goes forward | S_fix is the searcher to carry, but its table and exploiter readings are owed first, in a plan of their own |
| An exploiter is open | as the two rows above; it is named, and S1b's gate reads it at its own size |
| X gains, an exploiter is not read (the cap stopped it too early) | C waits for that reading on more deals (a new plan and a cap) |
| X gains, an exploiter fails | no launch with a searcher; the cause is looked for at $0 first |
| No gain shown, or S_off loses | no searcher on R4 goes to S1b's launch; the money goes to the blueprint (`../blueprint2/`), and search is read again only after a lab gain |
| S_fix is flat or behind | this setting stays out on Mark 3. It says nothing about multiway search in general (above, "S_fix at 200 buckets") |
| The check between the runs says stop | no answer; the leaf tables are looked at on a lab file at $0 before any other build |

**The leaf tables.** R4's (117.8 GB, about $2.40 a month in the bucket) are S1b's too if a searcher goes
forward. Kevin is asked, with the result, for a date to delete them or to keep them until S1b. R+'s old ones
aren't needed here any more and go on 12 Jan 2027 as he already agreed.

Whatever the outcome, S (`multi=average` without the fix) must not be launched: the dated note in
`../launch/PLAN.md`.

## Two runs, and the stop between

**Run 1, the build** (`leaf-build.json`, `cloud-s1b-sc-leaf.env.example`). It is the job that built R+'s
tables on 11 Dec, `tools/s1b_r0s/job.py` on a c4a-highcpu-64, unchanged, with one small step after it (below).
Its config differs in the file, a new deal seed (1,316,456) and no preflop tables; a test compares the two. The
builder's code has changed since then (other table kinds were added), so both versions built one lab table:
all 73,598,400 values are equal. The table goes to the bucket **once**: the double upload that took R+'s
build over its cap is fixed (#246), and the machine now deletes itself when it's done.

**The stop.** `prepare.py table` reads run 1's records before anyone starts run 2, and says `table ready` or
`STOP`:

- *Is it whole, and the right one?* R4's tree is R+'s, so R+'s own build is the measure: the same 45,999 turn
  starts one by one, 200 buckets, 16M deals and the new seed, deals a cell within 5%, a size within 100 bytes of
  117,757,797,630, a recorded sha256, and the pinned strategy file. The bucket's copy must show the same size.
- *Do its numbers mean what they should?* Buckets are numbered by strength, so at every turn start a
  player's share of the pot must rise with their own bucket and fall with the other's. Run 1's last step
  (`tools/s1b_sc/leaf_build.py`) looks at 1,000 starts. The median correlation must be at least 0.5, and
  99% of the starts above 0. Two sound lab tables gave medians of 0.91 and 0.88; one with the seats
  swapped -0.91; a flat one 0. Values given to the neighbouring start pass it (0.91): the list of starts
  is the check for that.

**A few hands of play would be the weaker check.** It was tried first: with the seats swapped in the lab file's
table, S_off against its blueprint read +5.6 ± 11.2 on 1,680 hands at the seven
tables: no visible loss, and a reading sharp enough to show one takes tens of thousands of hands.

**Run 2, the play** (`searcher-check.json`, `cloud-s1b-sc.env.example`), on a c4a-highmem-64. It checks the
table's record and sha256 again, refuses to build one, and plays.

**The upload.** 117.8 GB took 26 minutes, and run 2 reads it back in 3. Both are inside the bucket's
region, so neither costs egress.

## Cost

**Run 1**: c4a-highcpu-64 Spot at $1.537 an hour with its disk and address. R+'s build took 4.35 hours (894,783
core-seconds); with the start, the checksum and one upload, 5.0 hours: **$7.64** central, **$9.07** high
(10% slower, and one Spot stop). R+'s build cost $9.85, because of the second upload and a disk left for 17
hours. Proposed cap: **$10**, which buys 6.5 hours.

**Run 2**: c4a-highmem-64 Spot at $2.342 an hour with its disk and address, 64 slots at the judged run's 85%
packing: 54.4 core-hours an hour, about $0.043 a core-hour.

| Part | Central, core-hours | High | From |
| --- | --- | --- | --- |
| Tables, S_off, 210,000 hands | 92 | 110 | the judged run's 2.25 CPU seconds a hand of S, times the free check's 0.70 for S_off; high, times 1.2 |
| Tables, R4 against B0, the same hands | 8 | 10 | the judged run's 0.145 CPU seconds a hand of R+ against B0 |
| Arena, 24,000 deals each of S_off and S_fix | 89 | 133 | the free check's 8.2 and 8.5 CPU seconds a deal, times 0.80 (S's CPU a hand in the judged run over the lab's); high, 1.2 instead |
| LBR6 on S_off, 9,000 wide-T and 14,000 fcpa6 | 195 | 292 | the free check's 43 and 35 CPU seconds a deal, the same way |
| The blueprints' sides (R4; R+ for LBR6), and the speed run on 600 deals an arm | 7 | 9 | the free check |
| Loading the files, 1,152 arena and LBR6 shards | 14 | 28 | 45 seconds a shard, an estimate; high, twice that |
| **Total** | **405** | **582** | |
| Hours, with 0.35 (high 0.50) to boot, build and load | 7.8 | 11.2 | the judged play run |
| **Cost** | **$18.26** | **$26.23** | |

Proposed cap: **$28** (`BUDGET_USD`, marked not approved), which buys 12.0 hours. The high case fits with
about 45 minutes to spare, enough for a Spot stop or two. The arena's and LBR6's speeds on Mark 3 are not
measured, only the tables'.

**Both**: $26 central, $35 high, caps of $38 in all. That is over the $35 the brief aimed for; the
check alone is the $18 it was.

**A $15 version of run 2** halves the tables to 15,000 hands and the arena to 12,000 deals, and cuts the
exploiters to 6,000 and 9,000 (about $11 central). It would lose: a small S_off gain at the tables (a
true +3 is read at 2.5 SE about 50% of the time, against 85%), any S_fix minus S_off under about
6.5 in the arena, and a little of the screen (+29 and +14 caught 4 times in 5, against +27 and
+13). The likely answer would be "S_off, no gain shown", which costs a second run.

If the cap stops run 2, every condition stops at about the same share (the order interleaves them),
and the rule is read on that. Below about half of wide-T's deals the screen isn't read at all; the high
case is inside the cap, so this is unlikely.

**What S1b's gate would pay for a searcher.** The formal sizes of 22 Dec (`CLAUDE.md`: fcpa6 100,000 deals,
wide-T 22,000) were measured on blueprints. At this plan's rates S_off's side alone is about $33 and
$9 a reading. This run's measured rates will price them properly.

## The four safeguards

1. **Trade-offs.**

| Choice | Saves | Possible cost to play | How it is measured |
| --- | --- | --- | --- |
| Step 2 can pass a searcher that loses a little among copies | nothing: a stricter bar would stop good ones more often | a true -2 among copies goes forward about 1 time in 8, -3 1 in 20, -5 under 1% (first table above) | S1b's equilibrium condition, one seat among five |
| Step 2 needs an arena estimate of at least 0 | protects play among copies | a searcher that gains 3 from bots and nothing among copies is stopped more than half the time | reported either way; a new plan could read more deals |
| S_fix's table and exploiter readings left out | about $4, and a reading no budget here covers | **unknown** if S_fix is chosen: over the 2 bb/100 line, so it is Kevin's to accept | both owed before S_fix can go to S1b's gate |
| S_fix at 200 buckets, its opponents trained a third to a half as much as in the lab | an engine change and a lab check first | none to what goes forward (S_off is the default); S_fix may look worse than a retuned one would | the arena here; a coarser pooling in the lab, at $0, if multiway search is taken up again |
| S_pf left out | $2 to $4 | at most about 0.35 (97.5%) | the judged run, S_pf minus S |
| fcpa6 plays R+'s preflop, not R4's | nothing; it is the gate's exploiter and the formal test's | small: the two files are 1.7 bb/100 apart at the tables and fcpa6 wins the same from both. It could understate what an exploiter with R4's own preflop wins | not measured; the gate has the same choice (`../launch/PLAN.md`, row p) |
| R4's leaf tables at 16M deals, as R+'s | a longer build | the same noise as in the judged run, inside every reading | S_off minus R4 itself |
| The table's values are looked at, not played, before run 2 | about $1 | values given to a neighbouring turn start would pass the look; the header's list of starts is the check for that | the reading itself, and a session looks at the logs after 40 minutes |
| 9,000 and 14,000 LBR6 deals, a screen, not the formal sizes of 22 Dec (22,000 and 100,000) | about $34 | a De up to about +13 (fcpa6) or +27 (wide-T) slips past at least 1 time in 5. Nothing is promoted on it | S1b's gate at its own sizes, before any promotion |

2. **Free check.** `free_check/README.md`, done on 22 Dec at $0. On a lab file with Mark 3's menu (k10,
   64M iterations), 237 of 237 shards ran: no fallback, no illegal action, no arm clearly losing. S_off
   minus the blueprint was +7.5 ± 6.7 at the tables and +5.0 ± 11.5 among copies; S_fix +17.8 ± 9.0 and
   +7.3 ± 13.1. Against bets off the menu, wide-T won 235 ± 68 less from S_off than from the blueprint;
   fcpa6 10 ± 31 less. The blueprint lost its place in the abstract tree in 0.5% of its decisions at the
   tables. The sizes are too small to choose a searcher, and a 10-bucket file can't show finding 4 below.
   The lab file stood in for R+ then and stands in for R4 now: it has the same menu and tree, and the
   searchers' code is the same. Its shards read with today's reader give the same figures.
3. **Coverage.**

| Reading | Opponents | Bets off the agent's menu | Not covered |
| --- | --- | --- | --- |
| Tables | the tuning tables' rule bots | yes, their own sizes | the held-out tables (S1b's gate) |
| Arena | copies of R4 | no | any other strategy; the shared menu flatters the leaf values |
| LBR6-wide-T | a local best response, one seat | yes, seven sizes | only S_off; a lower bound on exploitability |
| LBR6-fcpa6 | the same, fold, call, pot, all-in | few | only S_off; its preflop is R+'s, not R4's |

   ABR6 and BR6 are not run; S1b's gate decides on them.
4. **Independent review.** Done once by a fresh session on the plan for R+: `REVIEW.md` (PR #310), verdict
   "not ready" on `5ae04f9`. Its eight findings and what was done are below. A second, short one of what
   changed since is owed before any launch (`REVIEW_LIST.md`).

| # | Finding | Answer |
| --- | --- | --- |
| 1 | the rule let bot winnings outweigh a loss among copies | fixed as proposed: steps 1 and 2 above; the simulation now has those cases |
| 2 | the free check had no results | done: `free_check/` |
| 3 | the plan left out the reading against B0 | in "In short" and in the outcome table |
| 4 | at 200 buckets S_fix is not the lab's S_fix | counted on the real 200-bucket tables, with the bar written first: it passes (`bucket_probe/`), so S_fix stays, in the arena only. The plan says a flat S_fix says nothing about multiway search in general |
| 5 | S_fix's table money would do more on the exploiters | done as its split A: S_fix in the arena only, wide-T 9,000 and fcpa6 14,000 deals, a failure needs De at or over Te |
| 6 | the arena's expected effects come from another game | both lab readings cited; the reader prints multiway decisions per 1,000 hands |
| 7 | the next step needs the leaf tables too | settled by the new base: R4's are new and have no date yet; Kevin is asked for one with the result |
| 8 | smaller points | formal sizes priced; the date fixed; the screen's cut-off stated (the replays are gone); S_fix's cost now concerns the arena only |

## Seeds

`docs/research/seeds.json`, `s1b-searcher-check`, 1,316,451 to 1,316,480; the build's is 1,316,456. The judged
run's table seeds are used again on purpose, as above. The latency harness deals from seed + d, for timing only.

## What changed since `REVIEW.md`

It read `5ae04f9`. The second review needs only this list.

**In answer to it** (23 Dec, before the new base):

1. The rule's steps 1 and 2: S_fix is chosen among copies only, and a table gain counts only with an arena
   estimate of at least 0. An exploiter fails only at or over its Te.
2. Sizes: S_fix's table hands were dropped, wide-T went to 9,000 deals and fcpa6 to 14,000.
3. The free check's results, the bucket probe, and rates from the free check in the cost table.

**For the new base** (23 Dec):

4. The base and the field are R4 in every arm and difference. S as judged, its replays and the judged archive
   are out of the config, the job and the reader.
5. R4 against B0 is played on the same decks ($0.35), so S_off minus B0 is two terms and needs no old shard.
6. R+ is the exploiters' third target. fcpa6 still plays R+'s preflop; the screen's De is from R4; the
   anchor's De is reported only.
7. Run 1 and the stop: `leaf-build.json`, `leaf_build.py`, its settings, `prepare.py table`.
8. Maniacs has its own line. The projection against B0, the cost and the two caps are new.
9. `LAUNCH.md` has two launches; `lab.sh` runs both jobs one after the other, and the dry run was done again.

**Unchanged**: S_off's and S_fix's settings, the rule's bars, every size, the tables, the decks, the four
other paid seeds, the order of the shards, and the machine and packing of run 2. `main` was merged in,
with an engine change that replays identically (`free_check/README.md`).

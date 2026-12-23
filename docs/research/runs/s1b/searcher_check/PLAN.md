# The searcher check on Mark 3: which searcher, and how good is it (plan, 22 Dec 2026, revised 23 Dec)

**Status: proposed. Nothing here is launched, rented or paid; the cap is Kevin's.** bb/100
throughout, ± one standard error. The run's sizes, seeds and rule are fixed in
`tools/s1b_sc/make_config.py` and `searcher-check.json` before it; the reader is
`tools/s1b_sc/read.py`, pinned by the config's sources. The independent review (`REVIEW.md`, PR
#310) is answered at the end.

## In short

- **The question.** The judged run (13 Dec, `../r0_search/`) read S minus R+ at +8.72 ± 1.23 at the
  seven tuning tables. The lab then found S's multiway setting defective (`../multiway_fix/RESULTS.md`:
  among copies of a lab blueprint S lost 24.0 ± 7.4, and S_fix was 34.5 ± 5.5 better). No searcher has
  been read at full scale among copies of Mark 3 or by an exploiter.
- **The run.** S_off, the baseline searcher, on Mark 3's 1,024M file at the tuning tables, at one seat
  among five R+, and against LBR6. S_fix, its challenger, among the same R+ only: that is where the defect
  showed. S_fix is chosen only if it beats S_off there; otherwise S_off, simpler and cheaper. If S_fix is
  flat or behind, that says nothing about multiway search in general.
- **Three answers, never one score:** winnings at the bot tables, general strength, robustness.
- **What it can't change.** Against B0 at these tables the judged S read **-5.91 ± 1.55** ("falls short"
  of S1b's +1.5 bar) and R+ -14.63 ± 1.13. If S_off gains +3 on R+, it lands near **-12** against B0,
  below S. So "goes forward" names the searcher to carry; it is **not** a reason to launch S1b, whose own
  bars (`../../../ROADMAP.md`, "Before any paid S1b step"; `../launch/PLAN.md`, the gain-per-dollar bar)
  go to Kevin first. These are B0's own tuning tables, so that projection leans pessimistic.
- **The money.** Central $18, high $26; proposed cap **$28** (not approved). By 12 Jan 2027:
  the leaf tables it reuses are deleted then, and building them again costs about $10.
- **It promotes nothing.** The judged reading stands as it was read; this run is reported beside it.
- **If the base changes.** Mark 3's 4,096M file is being tested against R+ (`../blueprint2/m4r/`). If it
  becomes the base candidate, this check still says which multiway setting the searcher should use;
  it no longer gives the final agent's strength, which needs leaf tables built on that file.

## The arms

All on `strategy-1024000000.bps` (sha256 `0b20bc0b...75817445`), k200, with its kept leaf tables
(`90e1639f...8dc7`) and the read `never-all-in+near-all-in`. Two-player search is the same in every
searcher: 400/300/1000 iterations.

| Arm | Pots of three or more | Read at | Role |
| --- | --- | --- | --- |
| R+ | the blueprint | everywhere | the base of every difference |
| S_off | `multi=off`: R+ plays them | tables, arena, LBR6 | the baseline searcher |
| S_fix | S's budget with `mcache=32&mfocus=on&mkeys=bucket` (the lab's fix) | arena | the challenger |
| S | `multi=average&miters=6976/33984/4096`, exact-hand keys: the judged run's string | tables, the judged shards | no new reading; can't go forward |

**S_fix at 200 buckets.** The lab's fix pools the opponents' hands by bucket, and Mark 3's 200 buckets
make smaller pools than the lab's 10 (review, finding 4). Counted at $0 on the real 200-bucket tables,
with the bar written first (more than half of the opponents' rows at 10 or more updates, the fix's own
M1): **it passes**, on both streets, on the engine's small test spot and on Mark 3's own menu (added after
the first had passed, because the first is the easier one). On Mark 3's menu 64% of the flop rows and 80%
of the turn rows got there; with the lab's 10 buckets, 77% and 89% (`bucket_probe/`). So S_fix is in, but
trained about a third to a half as much as in the lab.

**S_pf is left out.** The judged run read S_pf minus S at -0.75 ± 0.56 on 35,000 decks, so its 97.5%
upper end is about +0.35. Its preflop search is the same code under S_off or S_fix. Reading it again
costs about $2 (arena) to $4 (tables) for an effect that small.

## The three answers

Reported apart, each with its 95% interval (`read.ANSWERS`), and never added or averaged. An agent can
win from bots and still be weak or exploitable, which is what S's defect looked like.

| Answer | Figures | What it can't say |
| --- | --- | --- |
| **Winnings at the seven bot tables** | S_off and the judged S minus R+; S_off minus the judged S; S_off minus B0; each table apart | strength against good players: rule bots pay for mistakes a blueprint doesn't make |
| **General strength** | S_off and S_fix minus R+, at one seat among five R+; S_fix minus S_off there, with how often S_fix searched a pot of three or more | play against any other strategy: the opponents are copies of one blueprint, on the same menu |
| **Robustness** | what LBR6-wide-T and LBR6-fcpa6 win from **S_off, the finished agent**; beside it, what they win from R+ and the difference De | S_fix's robustness; that S_off is hard to exploit: LBR6 is a lower bound, from one seat |

## The readings

| Reading | Unit, pairing | Size | Fresh or reused |
| --- | --- | --- | --- |
| Tables: S_off against R+ at the seven tuning tables (`compare.py`, "replayed 6 times") | a deck of six hands, R+ on the same deck | 30,000 hands a table | fresh play on the judged run's own decks (seeds 1,301,833 to 1,301,839) |
| Tables: S and B0 | the same decks | the judged run's shards | reused, if they replay (below) |
| Arena: each arm alone at one seat among five R+, all-in equity | a deal (the arm in every seat), all arms on the same deals | R+, S_off, S_fix 24,000 deals each | fresh, seed 1,316,451 |
| LBR6-wide-T against S_off and R+ | a deal, paired | 9,000 deals | fresh, 1,316,452 |
| LBR6-fcpa6 against S_off and R+ (R+'s preflop for both) | a deal, paired | 14,000 deals | fresh, 1,316,453 |
| Decision speed of S_off and S_fix (p50, p95, p99, worst; reported, never a bar) | a decision | 600 deals (about 85 decisions in pots of three or more) | 1,316,454 |

**Why the judged decks.** Pairing with the judged S and B0 deck by deck saves playing S again (about
$5.60). The cost: these decks have been read once, so nothing here is a repeat, and nothing claims to be
one. **The check that makes it valid:** the engine and `compare.py` have changed since the judged build
(`d0a6d568`, ten days ago), so the run first plays S's first 240 hands a table again (14 shards). Only if
all 14 equal the judged shards value by value does the reader give any figure that uses the judged S or
B0. If one differs, S_off against R+ still stands (its R+ side is fresh), and the judged figure is only
quoted, unpaired. On a small lab file today's code and the judged run's give the same values to the bit,
294 of 294 hands (`dry_run/README.md`). A change that touches under about 0.2% of S's hands would usually
slip past 1,680 hands; its effect would be small.

**S as judged gets no new reading.** The replays are the one place it plays: about 1 core-hour,
**$0.05**, priced apart in the cost table. Without them a difference from the judged S or B0 could come
from the code changes and not from the searcher. S's strength among copies of Mark 3 stays **unknown**: the
lab read it at -24.0 ± 7.4 on V128's game (merged limps, 1,949 multiway decisions in 18,000 hands), but at
+0.07 ± 3.67 on a file with Mark 3's own menu (`../b_lab/results_n/README.md`; 1,256 in 48,600). Reading
it at full scale would cost about $1 for 8,000 deals and change no decision.

**The exploiters read S_off only.** Where S_off plays R+ in pots of three or more, LBR6 needs one solve
a decision it weighs. Against S_fix it needs about 1,000 solves for each multiway decision
(`../multiway_fix/DESIGN.md`, section 4), which no budget here covers.

## What each size can see

The 95% interval is the figure plus or minus the half-width given (1.96 SE). Detectable is the effect
read at 2.5 SE with 80% power (3.34 SE).

| Comparison | SD a unit (source) | SE | 95% interval | Detectable |
| --- | --- | --- | --- | --- |
| S_off - R+, tables | 158 a deck (the free check, 560 decks) | 0.84 | ± 1.7 | 2.8 |
| S_off - judged S, tables | 178 a deck (the free check, 560 decks, against its S) | 0.95 | ± 1.9 | 3.2 |
| S_off - B0, tables | 250 a deck (an estimate: S minus B0 measured 290 in the judged run, and S_off differs from R+ less than S does) | 1.34 | ± 2.6 | 4.5 |
| S_off - R+, arena | 301 a deal (`../multiway_fix/`; the free check gave 257) | 1.94 | ± 3.8 | 6.5 |
| S_fix - R+, arena | 356 a deal (`../multiway_fix/`; the free check gave 293) | 2.30 | ± 4.5 | 7.7 |
| Da = S_fix - S_off, arena | 214 a deal (`../multiway_fix/`, 3,000 deals; the free check's 500 gave 121) | 1.38 | ± 2.7 | 4.6 |
| De wide-T on S_off | 783 a deal (`../launch/PLAN.md`; the free check gave 741) | 8.25 | ± 16.2 | 27.6 |
| De fcpa6 on S_off | 470 a deal (`../launch/PLAN.md`; the free check gave 444) | 3.97 | ± 7.8 | 13.3 |
| wide-T against S_off, on its own | 816 a deal (the free check, 120 deals) | 8.60 | ± 16.9 | 28.7 |
| fcpa6 against S_off, on its own | 377 a deal (the free check, 200 deals) | 3.19 | ± 6.2 | 10.6 |

The judged G for scale: SD 230 a deck, SE 1.23, and the free check's S gave the same 230. If S_off gains
at full scale what it did in the lab beside S (+4.34 against +13.68, `../blueprint2/route_l/free_check/`),
it would be near +3 at the tables: just above what this size detects.

**What to expect in the arena** is less clear than the lab's figures suggest. V128's +10.0 ± 5.5 for S_off
and 34.5 ± 5.5 for the fix come from a game with far more pots of three or more. On Mark 3's own menu
those are rare (25 to 40 searched decisions per 1,000 hands in two lab runs, against 108 on V128), so
S_fix minus S_off may well be a few tenths, and "S_off, because it is simpler" is then the expected
answer, not a finding about multiway search.

## The rule, fixed in advance

`read.rule`, on the prefix of shards every table has. z is the figure over its SE. **Winnings from bots
never outweigh a loss among copies.**

1. **Setting.** X is **S_fix** only if S_fix minus S_off and S_fix minus R+ both have z ≥ 2.5 in the
   arena. Otherwise, a tie included, it is **S_off**: simpler, cheaper, and the one the exploiters can
   read.
2. **Gain.** S_off **loses** if S_off minus R+ has z ≤ -2 in the arena or at the tables. Otherwise it
   **gains** if the arena's z is ≥ 2.5, or if the tables' z is ≥ 2.5 and the arena's estimate is at least 0.
   Otherwise no gain is shown. S_fix gains by step 1.
3. **Exploiters**, on S_off: a screen for a collapse, not a proof of robustness. De is what LBR6 wins
   from S_off minus what it wins from R+. An exploiter **passes** if De + 1.96 SE < Te (wide-T 20,
   fcpa6 10), **fails** if De is at least Te and De - 1.96 SE > 0, and is **open** otherwise. One that
   is missing, or whose SE is still above its Te when the cap stops the run, is **not read**.
4. **Forward.** X goes forward if it gains, both exploiters are read and neither fails. Forward means
   the searcher S1b would carry; S1b's gate decides its robustness at its own sizes. An open exploiter is
   named in the outcome and in the report.

The rule is read once, after the run ends or its cap stops it. There are no looks. It was changed twice,
on 22 and 23 Dec, both times before anything ran on Mark 3: first LBR6 became a screen (before the free
check was read; as first written, both exploiters had to pass, which a searcher with De 0 did 1 time in
9), then steps 1 and 2 and the sizes, on the review's findings 1 and 5 (after the free check was read; its
figures decide nothing).

**What each outcome's chance is** (`outcomes.py`, 20,000 simulated runs a row through the real rule, with
the SDs above):

| Truth against R+, bb/100 (LBR6 wins nothing more: De 0) | S_off forward | S_fix forward | Stopped by an exploiter | No gain shown, or loses |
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

The price of protecting play among copies is in the second row: a searcher that gains 3 from the bots and
nothing among copies goes forward less than half the time. The third row is what it still lets through: a
loss of 2 among copies is too small for this arena to see reliably.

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
| S_off goes forward | S_off is the searcher to carry: C in `../launch/PLAN.md` becomes S_off. Whether S1b launches at all is a separate decision, Kevin's, with S_off minus B0 in front of it |
| S_fix goes forward | S_fix is the searcher to carry, but its table and exploiter readings are owed first, in a plan of their own |
| An exploiter is open | as the two rows above; it is named, and S1b's gate reads it at its own size |
| X gains, an exploiter is not read (the cap stopped it too early) | C waits for that reading on more deals (a new plan and a cap) |
| X gains, an exploiter fails | no launch with a searcher; the cause is looked for at $0 first |
| No gain shown, or S_off loses | no searcher on Mark 3 goes to S1b's launch; the money goes to the blueprint (`../blueprint2/`), and search is read again on the next one only after a lab gain |
| S_fix is flat or behind | this setting stays out on Mark 3. It says nothing about multiway search in general (above, "S_fix at 200 buckets") |
| The judged S is above S_off at the tables | reported under the first answer only. S goes nowhere |

**The leaf tables** (119.1 GB) are deleted on 12 Jan 2027. "Goes forward" and "not read" both need them
again, so on either outcome Kevin is asked before that date to keep them for a stated time: about $2.40 a
month, against about $10 to build them again.

Whatever the outcome, S (`multi=average` without the fix) must not be launched: the dated note in
`../launch/PLAN.md`.

## Cost

c4a-highmem-64 Spot at $2.342 an hour with its disk and address, 64 slots at the judged run's 85%
packing: 54.4 core-hours an hour, about $0.043 a core-hour.

| Part | Central, core-hours | High | From |
| --- | --- | --- | --- |
| Tables, S_off, 210,000 hands | 92 | 110 | the judged run's 2.25 CPU seconds a hand of S, times the free check's 0.70 for S_off; high, times 1.2 |
| Arena, 24,000 deals each of S_off and S_fix | 89 | 133 | the free check's 8.2 and 8.5 CPU seconds a deal, times 0.80 (S's CPU a hand in the judged run over the lab's); high, 1.2 instead |
| LBR6 on S_off, 9,000 wide-T and 14,000 fcpa6 | 195 | 292 | the free check's 43 and 35 CPU seconds a deal, the same way |
| R+'s sides, and the speed run on 600 deals an arm | 5 | 7 | the free check |
| S's 14 replayed shards (not a reading) | 1 | 1 | measured; $0.05 |
| Loading the files, 1,120 arena and LBR6 shards | 14 | 28 | 45 seconds a shard, an estimate; high, twice that |
| **Total** | **396** | **571** | |
| Hours, with 0.35 (high 0.50) to boot, build and load | 7.6 | 11.0 | the judged play run |
| **Cost** | **$17.87** | **$25.76** | |

Proposed cap: **$28** (`BUDGET_USD`, marked not approved), which buys 12.0 hours. The high case fits with
about an hour to spare, enough for a Spot stop or two. The arena's and LBR6's speeds on Mark 3 are not
measured, only the tables'.

**A $15 version** halves the tables to 15,000 hands and the arena to 12,000 deals, and cuts the
exploiters to 6,000 and 9,000 (about $11 central). It would lose: a small S_off gain at the tables (a
true +3 is read at 2.5 SE about 50% of the time, against 85%), any S_fix minus S_off under about
6.5 in the arena, and a little of the screen (+29 and +14 caught 4 times in 5, against +27 and
+13). The likely answer would be "S_off, no gain shown", which costs a second run.

If the cap stops the run, every condition stops at about the same share (the order interleaves them),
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
| No fresh arena reading of S | about $1 | none: S can't go forward | unknown on Mark 3; the lab's two readings above |
| Judged decks reused, not fresh ones | $5.60 | none if the replays match; a chance good draw on these decks stays in every arm | S1b's gate on fresh seeds |
| 9,000 and 14,000 LBR6 deals, a screen, not the formal sizes of 22 Dec (22,000 and 100,000) | about $34 | a De up to about +13 (fcpa6) or +27 (wide-T) slips past at least 1 time in 5. Nothing is promoted on it | S1b's gate at its own sizes, before any promotion |

2. **Free check.** `free_check/README.md`, done on 22 Dec at $0. On a lab file with Mark 3's menu (k10,
   64M iterations), 237 of 237 shards ran: no fallback, no illegal action, no arm clearly losing. S_off
   minus R+ was +7.5 ± 6.7 at the tables and +5.0 ± 11.5 among copies; S_fix +17.8 ± 9.0 and +7.3 ± 13.1.
   Against bets off the menu, wide-T won 235 ± 68 less from S_off than from R+; fcpa6 10 ± 31 less. R+
   lost its place in the abstract tree in 0.5% of its decisions at the tables. The sizes are too small to
   choose a searcher, and a 10-bucket file can't show finding 4 below.
3. **Coverage.**

| Reading | Opponents | Bets off the agent's menu | Not covered |
| --- | --- | --- | --- |
| Tables | the tuning tables' rule bots | yes, their own sizes | the held-out tables (S1b's gate) |
| Arena | copies of Mark 3 | no | any other strategy; the shared menu flatters the leaf values |
| LBR6-wide-T | a local best response, one seat | yes, seven sizes | only S_off; a lower bound on exploitability |
| LBR6-fcpa6 | the same, fold, call, pot, all-in | few | only S_off |

   ABR6 and BR6 are not run; S1b's gate decides on them.
4. **Independent review.** Done by a fresh session: `REVIEW.md` (PR #310), verdict "not ready" on `5ae04f9`. Its
   eight findings and what was done:

| # | Finding | Answer |
| --- | --- | --- |
| 1 | the rule let bot winnings outweigh a loss among copies | fixed as proposed: steps 1 and 2 above; the simulation now has those cases |
| 2 | the free check had no results | done: `free_check/` |
| 3 | the plan left out the reading against B0 | in "In short" and in the outcome table |
| 4 | at 200 buckets S_fix is not the lab's S_fix | counted on the real 200-bucket tables, with the bar written first: it passes (`bucket_probe/`), so S_fix stays, in the arena only. The plan says a flat S_fix says nothing about multiway search in general |
| 5 | S_fix's table money would do more on the exploiters | done as its split A: S_fix in the arena only, wide-T 9,000 and fcpa6 14,000 deals, a failure needs De at or over Te |
| 6 | the arena's expected effects come from another game | both lab readings cited; the reader prints multiway decisions per 1,000 hands |
| 7 | the next step needs the leaf tables too | asked of Kevin on "forward" and "not read" |
| 8 | smaller points | formal sizes priced; the date fixed; the replays' limit and the screen's cut-off stated; S_fix's cost now concerns the arena only |

## Seeds

`docs/research/seeds.json`, `s1b-searcher-check`, 1,316,451 to 1,316,480. The judged run's table seeds
are used again on purpose, as above. The latency harness deals from seed + d, for timing only.

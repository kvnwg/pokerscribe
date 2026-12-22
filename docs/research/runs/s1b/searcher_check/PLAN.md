# The searcher check on Mark 3: which searcher, and how good is it (plan, 22 Dec 2026)

**Status: proposed. Nothing here is launched, rented or paid; the cap is Kevin's.** bb/100
throughout, ± one standard error. The run's sizes, seeds and rule are fixed in
`tools/s1b_sc/make_config.py` and `searcher-check.json` before it; the reader is
`tools/s1b_sc/read.py`, pinned by the config's sources.

## In short

- **The question.** The judged run (13 Dec, `../r0_search/`) read S minus R+ at +8.72 ± 1.23 at the
  seven tuning tables. The lab then found S's multiway setting defective (`../multiway_fix/RESULTS.md`:
  among copies of its blueprint S lost 24.0 ± 7.4, and S_fix was 34.5 ± 5.5 better). No searcher has
  been read at full scale among copies of Mark 3 or by an exploiter.
- **The run.** S_off is the baseline searcher and S_fix its challenger, on Mark 3's 1,024M file: at the
  tuning tables, in the arena at one seat among five R+, and (S_off) against LBR6. S_fix goes forward
  only if it beats S_off by the rule below; if they can't be told apart, S_off does, because it is
  simpler and cheaper.
- **Three answers, never one score:** winnings at the bot tables, general strength, robustness.
- **The money.** Central $19, high $26; proposed cap **$28** (not approved). By 12 Jan 2027:
  the leaf tables it reuses are deleted then, and building them again costs about $10.
- **It promotes nothing.** A searcher that goes forward becomes candidate C of S1b's launch
  (`../launch/PLAN.md`), whose gate and fresh-seed repeat stay as registered. The judged reading stands
  as it was read; this run is reported beside it.
- **If the base changes.** Mark 3's 4,096M file is being tested against R+ (`../blueprint2/m4r/`). If it
  becomes the base candidate, this check still says which multiway setting the searcher should use;
  it no longer gives the final agent's strength, which needs leaf tables built on that file.

## The arms

All on `strategy-1024000000.bps` (sha256 `0b20bc0b...75817445`), k200, with its kept leaf tables
(`90e1639f...8dc7`) and the read `never-all-in+near-all-in`. Two-player search is the same in every
searcher: 400/300/1000 iterations.

| Arm | Pots of three or more | Role |
| --- | --- | --- |
| R+ | the blueprint | the base of every difference |
| S_off | `multi=off`: R+ plays them | the baseline searcher |
| S_fix | S's budget with `mcache=32&mfocus=on&mkeys=bucket` (the lab's fix) | the challenger |
| S | `multi=average&miters=6976/33984/4096`, exact-hand keys: the judged run's string | no new reading: the judged run's shards, beside the others at the tables; can't go forward |

**S_pf is left out.** The judged run read S_pf minus S at -0.75 ± 0.56 on 35,000 decks, so its 97.5%
upper end is about +0.35. Its preflop search is the same code under S_off or S_fix. Reading it again
costs $3 (arena) to $5 (tables) for an effect that small.

## The three answers

Reported apart, each with its 95% interval (`read.ANSWERS`), and never added or averaged. An agent can
win from bots and still be weak or exploitable, which is what S's defect looked like.

| Answer | Figures | What it can't say |
| --- | --- | --- |
| **Winnings at the seven bot tables** | S_off, S_fix and the judged S minus R+; S_fix minus S_off; S_off and S_fix minus the judged S; S_off and S_fix minus B0 | strength against good players: rule bots pay for mistakes a blueprint doesn't make |
| **General strength** | S_off and S_fix minus R+, at one seat among five R+; S_fix minus S_off there | play against any other strategy: the opponents are copies of one blueprint |
| **Robustness** | what LBR6-wide-T and LBR6-fcpa6 win from **S_off, the finished agent**; beside it, what they win from R+ and the difference De | S_fix's robustness (below); a stronger exploiter than LBR6 |

## The readings

| Reading | Unit, pairing | Size | Fresh or reused |
| --- | --- | --- | --- |
| Tables: S_off, S_fix against R+ at the seven tuning tables (`compare.py`, "replayed 6 times") | a deck of six hands, R+ on the same deck | 30,000 hands a table each | fresh play on the judged run's own decks (seeds 1,301,833 to 1,301,839) |
| Tables: S and B0 | the same decks | the judged run's shards | reused, if they replay (below) |
| Arena: each arm alone at one seat among five R+, all-in equity | a deal (the arm in every seat), all arms on the same deals | R+, S_off, S_fix 24,000 deals each | fresh, seed 1,316,451 |
| LBR6-wide-T against S_off and R+ | a deal, paired | 3,000 deals | fresh, 1,316,452 |
| LBR6-fcpa6 against S_off and R+ (R+'s preflop for both) | a deal, paired | 6,000 deals | fresh, 1,316,453 |
| Decision speed of S_off and S_fix (p50, p95, p99, worst; reported, never a bar) | a decision | 300 deals | 1,316,454 |

**Why the judged decks.** Pairing with the judged S and B0 deck by deck saves playing S again (about
$5.60). The cost: these decks have been read once, so nothing here is a repeat, and nothing claims to
be one. **The check that makes it valid:** the engine and `compare.py` have changed since the judged
build (`d0a6d568`), so the run first plays S's first 240 hands a table again (14 shards). Only if all
14 equal the judged shards value by value does the reader give any figure that uses the judged S or
B0. If one differs, S_off and S_fix against R+ still stand (their R+ side is fresh), and the judged
figure is only quoted, unpaired. On a small lab file today's code and the judged run's give the same values to the bit, 294 of 294 hands (`dry_run/README.md`).

**S as judged gets no new reading.** The replays are the one place it plays: 1,680 hands, about
1 core-hour, **$0.05**, priced apart in the cost table. They are needed because without them a
difference from the judged S or B0 could come from two months of code changes and not from the
searcher. S's strength among copies stays the lab's figure (-24.0 ± 7.4); reading it at full scale
would cost about $1 for 8,000 deals and change no decision, since S can't go forward either way.

**The exploiters read S_off only.** Where S_off plays R+ in pots of three or more, LBR6 needs one solve
a decision it weighs. Against S_fix it needs about 1,000 solves for each multiway decision
(`../multiway_fix/DESIGN.md`, section 4), which no budget here covers.

## What each size can see

The 95% interval is the figure plus or minus the half-width given (1.96 SE). Detectable is the effect
read at 2.5 SE with 80% power (3.34 SE).

| Comparison | SD a unit (source) | SE | 95% interval | Detectable |
| --- | --- | --- | --- | --- |
| S_off - R+, tables | 126 a deck (the lab's S_off spread against S's, times the judged S's 230) | 0.67 | ± 1.3 | 2.2 |
| S_fix - R+, tables | 207 a deck (the lab arena's ratio of S_fix to S, times 230) | 1.11 | ± 2.2 | 3.7 |
| Dt = S_fix - S_off, tables | 180 a deck (an estimate; the free check measures it) | 0.96 | ± 1.9 | 3.2 |
| S_off - judged S, tables | 210 a deck (an estimate; the free check measures it) | 1.12 | ± 2.2 | 3.7 |
| Da = S_fix - S_off, arena | 214 a deal (`../multiway_fix/`) | 1.38 | ± 2.7 | 4.6 |
| S_off - R+, arena | 301 a deal (`../multiway_fix/`) | 1.94 | ± 3.8 | 6.5 |
| S_fix - R+, arena | 356 a deal (`../multiway_fix/`) | 2.30 | ± 4.5 | 7.7 |
| De wide-T on S_off | 783 a deal (`../launch/PLAN.md`) | 14.30 | ± 28.0 | 47.7 |
| De fcpa6 on S_off | 470 a deal (`../launch/PLAN.md`, a stand-in) | 6.07 | ± 11.9 | 20.3 |

The judged G for scale: SD 230 a deck, SE 1.23. If S_off gains at full scale what it did in the lab
beside S (+4.34 against +13.68, `../blueprint2/route_l/free_check/`), it would be near +3 at the
tables: above what this size detects, not a $15 version.

## The rule, fixed in advance

`read.rule`, on the prefix of shards every table has. z is the figure over its SE.

1. **Setting.** Da and Dt are S_fix minus S_off in the arena and at the tables. The setting X is
   **S_fix** only if one of them has z ≥ 2.5 and the other z > -2. Otherwise, a tie included, it is
   **S_off**: simpler, cheaper, and the one the exploiters can read.
2. **Gain.** X **loses** if X minus R+ has z ≤ -2 in the arena or at the tables; otherwise it **gains**
   if one of the two has z ≥ 2.5; otherwise no gain is shown.
3. **Exploiters**, on S_off: a screen for a collapse, not a proof of robustness. De is what LBR6 wins
   from S_off minus what it wins from R+. An exploiter **passes** if De + 1.96 SE < Te (wide-T 20,
   fcpa6 10), **fails** if it doesn't pass and De - 1.96 SE > 0, and is **open** otherwise. One that
   is missing, or whose SE is still above its Te when the cap stops the run, is **not read**.
4. **Forward.** X goes forward if it gains, both exploiters are read and neither fails. Forward means
   to S1b's gate, which decides robustness at its own sizes; an open exploiter is named in the
   outcome and in the report.

With no true effect anywhere, step 2 shows a gain about 1.2% of the time (two readings, one-sided
0.62% each); choosing X from the same data adds a little, which S1b's gate on fresh seeds covers. The
rule is read once, after the run ends or its cap stops it. There are no looks.

**Why a screen.** Step 4 first asked both exploiters to pass. At these sizes that can hardly happen: a
searcher LBR6 wins nothing more from (De 0) passes wide-T 29% of the time and fcpa6 38%, so both
11%. Making both reachable (90% each at De 0) takes 16,100 wide-T and 23,200 fcpa6 deals, about $11.4
instead of $2.5, to answer a question S1b's gate asks again of candidate C at its own sizes before
anything is promoted. So this run chooses the setting and shows the gain, and LBR6 looks for a
collapse. The change was made on 22 Dec, before the free check was read.

**What each outcome's chance is** (`outcomes.py`, 20,000 simulated runs a row through the real rule, with
the SDs above; the last column is the rule as first written):

| Truth (bb/100) | True De, both exploiters | S_off forward | S_fix forward | Gains, stopped by an exploiter | No gain shown, or loses | Forward if both had to pass |
| --- | --- | --- | --- | --- | --- | --- |
| No searcher gains anything | +0 | 1.0% | 0.3% | 0.0% | 99% | 0.2% |
|  | +10 | 0.7% | 0.2% | 0.6% | 99% | 0.0% |
|  | +20 | 0.0% | 0.0% | 1.4% | 99% | 0% |
| S_off +3 at the tables, 0 in the arena | +0 | 89% | 1.0% | 4.6% | 4.9% | 11% |
|  | +10 | 53% | 0.6% | 42% | 4.8% | 0.3% |
|  | +20 | 5.9% | 0.1% | 89% | 5.0% | 0% |
| S_off +3 at the tables, +5 in the arena | +0 | 93% | 1.2% | 5.0% | 1.1% | 11% |
|  | +10 | 54% | 0.7% | 44% | 1.2% | 0.2% |
|  | +20 | 6.4% | 0.1% | 92% | 1.2% | 0% |
| The lab's figures: S_off +4.3 and +10, S_fix 0.5 better in the arena | +0 | 93% | 2.2% | 4.8% | 0% | 11% |
|  | +10 | 54% | 1.3% | 44% | 0% | 0.2% |
|  | +20 | 6.0% | 0.2% | 94% | 0% | 0% |
| S_off +3 and +5, S_fix 5 better in both | +0 | 0.0% | 95% | 5.1% | 0% | 11% |
|  | +10 | 0.1% | 56% | 44% | 0% | 0.3% |
|  | +20 | 0% | 6.5% | 93% | 0% | 0% |

**What the screen sees.** It fails an exploiter from the estimate given, which is above the exploiter's
limit in both cases:

| Screen | SE | Fails from an estimate of | Chance it fails at a true De of 0 | +10 | +20 | +30 | +40 | +60 | Caught 80% of the time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | 
| wide-t, 3,000 deals | 14.3 | +28 | 2.5% | 10% | 29% | 56% | 80% | 99% | +40 |
| fcpa6, 6,000 deals | 6.1 | +12 | 2.5% | 38% | 91% | 100% | 100% | 100% | +17 |

It catches a large weakness (4 times in 5 at the De in the last column). It can miss a
moderate one: a De between fcpa6's limit of 10 and about +17, or wide-T's 20 and about +40, can go
forward and be found by S1b's gate, at the cost of that gate's run. And at a true De of +10, inside
wide-T's limit but at fcpa6's, it stops a searcher that gains nearly half the time.

| Outcome | What it changes |
| --- | --- |
| S_off goes forward | C in `../launch/PLAN.md` becomes S_off; pots of three or more are the blueprint's, so further multiway search work needs a new lab reason |
| S_fix goes forward | C becomes S_fix, and `../launch/PLAN.md`'s exploiter budget must first be replanned: its own exploiter reading is owed |
| X gains, an exploiter is open | as the two rows above; the open one is named, and S1b's gate reads it at its own size |
| X gains, an exploiter is not read (the cap stopped it too early) | C waits for that reading on more deals (a new plan and a cap) |
| X gains, an exploiter fails | no launch with a searcher; the cause is looked for at $0 first |
| No gain shown, or X loses | no searcher on Mark 3 goes to S1b's launch; the money goes to the blueprint (`../blueprint2/`), and search is read again on the next one only after a lab gain |
| The judged S is above S_off at the tables | reported under the first answer only: the bots pay for S's all-ins in pots of three or more, and among copies the same setting lost 24. S goes nowhere |

Whatever the outcome, S (`multi=average` without the fix) must not be launched: the dated note in
`../launch/PLAN.md`.

## Cost

c4a-highmem-64 Spot at $2.342 an hour with its disk and address, 64 slots at the judged run's 85%
packing: 54.4 core-hours an hour, about $0.043 a core-hour.

| Part | Central, core-hours | High | From |
| --- | --- | --- | --- |
| Tables, S_off and S_fix, 420,000 hands | 227 | 272 | the judged run's 2.25 CPU seconds a hand of S, times the lab's 0.83 and 0.90 for S_off and S_fix; high, times 1.2 |
| Arena, 24,000 deals each of S_off and S_fix | 125 | 188 | 9.0 and 9.8 CPU seconds a deal in a lab container; high, times 1.5 |
| LBR6 on S_off, 3,000 wide-T and 6,000 fcpa6 | 59 | 88 | 32 and 19 CPU seconds a deal, wide-T's from c4a; high, times 1.5 |
| R+'s sides and the speed run | 3 | 6 | measured |
| S's 14 replayed shards (not a reading) | 1 | 1 | measured; $0.05 |
| Loading the files, 730 arena and LBR6 shards | 9 | 18 | 45 seconds a shard, an estimate; high, twice that |
| **Total** | **424** | **573** | |
| Hours, with 0.35 (high 0.50) to boot, build and load | 8.1 | 11.0 | the judged play run |
| **Cost** | **$19.08** | **$25.84** | |

Proposed cap: **$28** (`BUDGET_USD`, marked not approved), which buys 12.0 hours. The high case and one Spot stop fit in it; the central case leaves about a quarter.

**A $15 version** halves the tables to 15,000 hands and the arena to 12,000 deals, and cuts the
exploiters to 2,000 and 4,000 (about $10 central). Every interval grows by 1.2 to 1.4. It would
still see a gain the size of the judged one. It would lose: a small S_off gain at the tables (a true
+3 is read at 2.5 SE about 74% of the time, against 97%), any S_fix minus S_off under about
6.5 in the arena, and part of the screen (80% caught at a De of +49 for wide-T and +21 for fcpa6,
against +40 and +17). The likely answer would be "S_off, no gain shown", which costs a second run.

If the cap stops the run, every condition stops at about the same share (the order interleaves them),
and the rule is read on that.

## The four safeguards

1. **Trade-offs.**

| Choice | Saves | Possible cost to play | How it is measured |
| --- | --- | --- | --- |
| S_fix's exploiter reading left out | a reading no budget here covers | **unknown** if S_fix is chosen: over the 2 bb/100 line, so it is Kevin's to accept | owed before S_fix can pass S1b's gate |
| S_pf left out | $3 to $5 | at most about 0.35 (97.5%) | the judged run, S_pf minus S |
| No fresh arena reading of S | about $1 | none: S can't go forward | the lab's -24.0 ± 7.4 |
| Judged decks reused, not fresh ones | $5.60 | none if the replays match; a chance good draw on these decks stays in every arm | S1b's gate on fresh seeds |
| 3,000 and 6,000 LBR6 deals, a screen, not the formal sizes of 22 Dec (22,000 wide-T, 100,000 fcpa6: `CLAUDE.md`) | about $29 | a moderate weakness can go forward unseen: a De up to about +17 (fcpa6) or +40 (wide-T) slips past at least 1 time in 5. Nothing is promoted on it | S1b's gate at its own sizes, before any promotion |

2. **Free check.** `free_check/README.md`: the same job and reader in miniature on a lab file, every
   arm, at $0. In progress.
3. **Coverage.**

| Reading | Opponents | Bets off the agent's menu | Not covered |
| --- | --- | --- | --- |
| Tables | the tuning tables' rule bots | yes, their own sizes | the held-out tables (S1b's gate) |
| Arena | copies of Mark 3 | no | any other strategy; the shared menu flatters the leaf values |
| LBR6-wide-T | a local best response, one seat | yes, seven sizes | only S_off; a lower bound on exploitability |
| LBR6-fcpa6 | the same, fold, call, pot, all-in | few | only S_off |

   ABR6 and BR6 are not run; S1b's gate decides on them.
4. **Independent review.** The cap is over $10, so a fresh session reviews this plan and the code
   before any launch. What to look at: `REVIEW_LIST.md`.

## Seeds

`docs/research/seeds.json`, `s1b-searcher-check`, 1,316,451 to 1,316,480. The judged run's table seeds
are used again on purpose, as above.

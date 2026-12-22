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
- **The run.** Four arms on Mark 3's 1,024M file: at the tuning tables, in the arena at one seat among
  five R+, and (S_off) against LBR6. It chooses between S_off and S_fix, says whether the choice gains
  over R+, and prices what S's defect cost.
- **The money.** Central $20, high $27; proposed cap **$28** (not approved). By 12 Jan 2027:
  the leaf tables it reuses are deleted then, and building them again costs about $10.
- **It promotes nothing.** A searcher that goes forward becomes candidate C of S1b's launch
  (`../launch/PLAN.md`), whose gate and fresh-seed repeat stay as registered. The judged reading stands
  as it was read; this run is reported beside it.

## The arms

All on `strategy-1024000000.bps` (sha256 `0b20bc0b...75817445`), k200, with its kept leaf tables
(`90e1639f...8dc7`) and the read `never-all-in+near-all-in`. Two-player search is the same in every
searcher: 400/300/1000 iterations.

| Arm | Pots of three or more | Role |
| --- | --- | --- |
| R+ | the blueprint | the base of every difference |
| S | `multi=average&miters=6976/33984/4096`, exact-hand keys: the judged run's string, letter for letter | what the defect costs at full scale; can't go forward |
| S_off | `multi=off`: R+ plays them | candidate |
| S_fix | S's budget with `mcache=32&mfocus=on&mkeys=bucket` (the lab's fix) | candidate |

**S_pf is left out.** The judged run read S_pf minus S at -0.75 ± 0.56 on 35,000 decks, so its 97.5%
upper end is about +0.35. Its preflop search is the same code under S_off or S_fix. Reading it again
costs $3 (arena) to $5 (tables) for an effect that small.

## The readings

| Reading | Unit, pairing | Size | Fresh or reused |
| --- | --- | --- | --- |
| Tables: S_off, S_fix against R+ at the seven tuning tables (`compare.py`, "replayed 6 times") | a deck of six hands, R+ on the same deck | 30,000 hands a table each | fresh play on the judged run's own decks (seeds 1,301,833 to 1,301,839) |
| Tables: S and B0 | the same decks | the judged run's shards | reused, if they replay (below) |
| Arena: each arm alone at one seat among five R+, all-in equity | a deal (the arm in every seat), all arms on the same deals | R+, S_off, S_fix 24,000 deals; S 8,000 | fresh, seed 1,316,451 |
| LBR6-wide-T against S_off and R+ | a deal, paired | 3,000 deals | fresh, 1,316,452 |
| LBR6-fcpa6 against S_off and R+ (R+'s preflop for both) | a deal, paired | 6,000 deals | fresh, 1,316,453 |
| Decision speed of S_off and S_fix (p50, p95, p99, worst; reported, never a bar) | a decision | 300 deals | 1,316,454 |

**Why the judged decks.** Pairing with the judged S and B0 deck by deck saves playing S again (about
$5.60). The cost: these decks have been read once, so nothing here is a repeat, and nothing claims to
be one. **The check that makes it valid:** the engine and `compare.py` have changed since the judged
build (`d0a6d568`), so the run first plays S's first 240 hands a table again (14 shards). Only if all
14 equal the judged shards value by value does the reader give any figure that uses the judged S or
B0. If one differs, S_off and S_fix against R+ still stand (their R+ side is fresh), and S is read in
the arena only. In progress: the judged build against today's on a small file.

**The exploiters read S_off only.** Where S_off plays R+ in pots of three or more, LBR6 needs one solve
a decision it weighs. Against S_fix it needs about 1,000 solves for each multiway decision
(`../multiway_fix/DESIGN.md`, section 4), which no budget here covers.

## What each size can see

Detectable: the effect read at 2.5 SE with 80% power (3.34 SE).

| Figure | SD a unit (source) | SE | Detectable |
| --- | --- | --- | --- |
| S_off - R+, tables | 126 a deck (the lab's S_off spread against S's, times the judged S's 230) | 0.67 | 2.2 |
| S_fix - R+, tables | 207 a deck (the lab arena's ratio of S_fix to S, times 230) | 1.11 | 3.7 |
| Dt = S_fix - S_off, tables | 180 a deck (an estimate; the free check measures it) | 0.96 | 3.2 |
| Da = S_fix - S_off, arena | 214 a deal (`../multiway_fix/`) | 1.38 | 4.6 |
| S_off - R+, arena | 301 a deal (`../multiway_fix/`) | 1.94 | 6.5 |
| S_fix - R+, arena | 356 a deal (`../multiway_fix/`) | 2.30 | 7.7 |
| S - R+, arena | 405 a deal (`../multiway_fix/`) | 4.53 | 15.1 |
| De wide-T on S_off | 783 a deal (`../launch/PLAN.md`) | 14.30 | 47.7 |
| De fcpa6 on S_off | 470 a deal (`../launch/PLAN.md`, a stand-in) | 6.07 | 20.3 |

The judged G for scale: SD 230 a deck, SE 1.23. If S_off gains at full scale what it did in the lab
beside S (+4.34 against +13.68, `../blueprint2/route_l/free_check/`), it would be near +3 at the
tables: above what this size detects, not a $15 version.

## The rule, fixed in advance

`read.rule`, on the prefix of shards every table has. z is the figure over its SE.

1. **Setting.** Da and Dt are S_fix minus S_off in the arena and at the tables. The setting X is
   **S_fix** if one of them has z ≥ 2.5 and the other z > -2; otherwise **S_off**, the cheaper and
   simpler one, and the one the exploiters can read.
2. **Gain.** X **loses** if X minus R+ has z ≤ -2 in the arena or at the tables; otherwise it **gains**
   if one of the two has z ≥ 2.5; otherwise no gain is shown.
3. **Exploiters**, on S_off. De is what LBR6 wins from S_off minus what it wins from R+. An exploiter
   **passes** if De + 1.96 SE < Te (wide-T 20, fcpa6 10), **fails** if it doesn't pass and
   De - 1.96 SE > 0, and is **open** otherwise.
4. **Forward.** X goes forward if it gains and both exploiters pass.

With no true effect anywhere, step 2 shows a gain about 1.2% of the time (two readings, one-sided
0.62% each); choosing X from the same data adds a little, which S1b's gate on fresh seeds covers. The
rule is read once, after the run ends or its cap stops it. There are no looks.

| Outcome | What it changes |
| --- | --- |
| S_off goes forward | C in `../launch/PLAN.md` becomes S_off; pots of three or more are the blueprint's, so further multiway search work needs a new lab reason |
| S_fix goes forward | C becomes S_fix, and `../launch/PLAN.md`'s exploiter budget must first be replanned: its own exploiter reading is owed |
| X gains, an exploiter is open | C waits for that reading on more deals (a new plan and a cap) |
| X gains, an exploiter fails | no launch with a searcher; the cause is looked for at $0 first |
| No gain shown, or X loses | no searcher on Mark 3 goes to S1b's launch; the money goes to the blueprint (`../blueprint2/`), and search is read again on the next one only after a lab gain |
| S beats S_off at the tables and loses in the arena | reported to Kevin as what the tables can't show: gains there come from the bots, not from a sound multiway solve. S goes nowhere |

Whatever the outcome, S (`multi=average` without the fix) must not be launched: the dated note in
`../launch/PLAN.md`.

## Cost

c4a-highmem-64 Spot at $2.342 an hour with its disk and address, 64 slots at the judged run's 85%
packing: 54.4 core-hours an hour, about $0.043 a core-hour.

| Part | Central, core-hours | High | From |
| --- | --- | --- | --- |
| Tables, S_off and S_fix, 420,000 hands | 227 | 272 | the judged run's 2.25 CPU seconds a hand of S, times the lab's 0.83 and 0.90 for S_off and S_fix; high, times 1.2 |
| Arena, 24,000 deals of S_off and S_fix, 8,000 of S | 149 | 224 | 9.0, 9.8 and 10.8 CPU seconds a deal in a lab container; high, times 1.5 |
| LBR6 on S_off, 3,000 wide-T and 6,000 fcpa6 | 59 | 88 | 32 and 19 CPU seconds a deal, wide-T's from c4a; high, times 1.5 |
| R+'s sides, S's replays, the speed run | 5 | 8 | measured |
| **Total** | **440** | **592** | |
| Hours, with 0.35 (high 0.50) to boot, build and load | 8.4 | 11.4 | the judged play run |
| **Cost** | **$19.76** | **$26.66** | |

Proposed cap: **$28** (`BUDGET_USD`, marked not approved), which buys 12.0 hours. The high case and one Spot stop fit in it; the central case leaves about a quarter.

**A $15 version** halves the tables to 15,000 hands and the arena to 12,000 deals, S's to 4,000, and
the exploiters to 2,000 and 4,000. Every SE grows by 1.2 to 1.4. It would still see S's defect in the
arena and a gain the size of the judged one. It would lose: a small S_off gain at the tables (a true
+3 is read at 2.5 SE about 74% of the time, against 97%), any S_fix minus S_off under about
6.5 in the arena, and fcpa6's chance to pass at a De near 0. The likely answer would be "S_off, no
gain shown", which costs a second run.

If the cap stops the run, every condition stops at about the same share (the order interleaves them),
and the rule is read on that.

## The four safeguards

1. **Trade-offs.** 

| Choice | Saves | Possible cost to play | How it is measured |
| --- | --- | --- | --- |
| S_fix's exploiter reading left out | a reading no budget here covers | **unknown** if S_fix is chosen: over the 2 bb/100 line, so it is Kevin's to accept | owed before S_fix can pass S1b's gate |
| S_pf left out | $3 to $5 | at most about 0.35 (97.5%) | the judged run, S_pf minus S |
| S at 8,000 deals, a third of the others | $2 | none: S can't go forward | its defect was 24 in the lab, SE here about 4.5 |
| Judged decks reused, not fresh ones | $5.60 | none if the replays match; a chance good draw on these decks stays in every arm | S1b's gate on fresh seeds |
| 3,000 and 6,000 LBR6 deals, not the gate's 43,000 and 47,000 | about $25 | none here: an open reading doesn't pass | the gate's own size |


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

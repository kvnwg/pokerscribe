# L3: the free check at lab scale, pre-registered

Safeguard 2's small version for L3's X (`DESIGN.md`, section 11), at $0 in the container, before
any paid L3 run. Written 11 Dec 2026, before any run of any condition here, the pilot included.
Nothing below has run. This file is **a draft until the pilot**: the pilot fixes the sizes (it
may only shrink them, with the reason written here), and the development round may change two
constants (below); both are recorded here before any judged hand, and nothing judged is read
before then.

**Status: paused by the owner on 23 December 2026 (`PARKED.md`). Amendment 2 is written and not
run.** The check stopped at FC-A under Amendment 1
(X's book restricted 24.9% of its commits against R, the bar 5%; "FC-A's reading, and the
stop"). Amendment 2 raises materiality's bar, halves the model's floor, fixes an accounting
error in the gifts (this fix is merged) and would start again from the pilot on fresh seeds, with FC-A and FC-A2 first.
Under Amendment 1 FC-T, FC-E1 and FC-E2 read no stop and FC-B is reported; FC-A2, FC-M, FC-S and
FC-K did not run.
Before that: the check had stopped on 15 Dec after the development round's first round
("The first round's reading, and the stop"); Kevin chose to count materiality's effective
sample through the class hierarchy (Amendment 1), the check restarted from the pilot on a new
build, the pilot passed, the development round changed nothing, and `l3.json` was frozen
(sha256 in Amendment 1, "The development round on this build").

## The arms

| | What | Name |
| --- | --- | --- |
| **S** | S_pf, S1b's searcher on lab_n with the preflop search of pots of two (`../s1b/b_lab/PREREG_PF.md`) | `search6:LAB_N?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two` |
| **X** | S with L3's opponent adaptation (`DESIGN.md`, version 1: searched pots of two after the flop) | S's name `&adapt=on&env=simulator&l3=docs/research/runs/l3/l3.json` (compare.py); `env=arena` in `search table-match` and `search lbr6` |
| R | lab_n itself with R0's read rules, the field of (b)'s arena | `LAB_N?read=never-all-in` |
| B0 | the frozen rule engine (`../../baseline_tuning.json`) | `{}` |

X runs with γ = 1, its shadow ledger at γ = 0 reported beside it (`l3.json`). Every condition
plays with no clock (fixed iterations), so every run repeats exactly.

**Files.** lab_n.bps, lab_n.bps.leaf and lab_n.bps.pfleaf, sha256s as `PREREG_PF.md` records
them (`f9d4ea25...`, `3948899e...`, `c2a48c22...`), checked before each run; lab_t.bps
(`e6e842e9...`, `../s1b/b_lab/pf/tradeoffs/PREREG.md`, Amendment 1) with its leaf tables, for
FC-A2. They come from the encrypted branch or Kevin's Mac; the key reaches the worker by a channel
Kevin names, never the repository (`DESIGN.md`, 11). **Every run here needs those files**: the
pilot, the development round and every condition wait for them (an administrative dependency,
not a technical one: everything they run is built and tested without them, below). The key
reached this work on 11 Dec 2026 (Kevin's OK, through the manager), used only inline as an
environment variable; lab_n.bps and lab_n.bps.leaf decrypt with the sha256s above.

**The build.** One commit of main with the L3 code; the `search` binary's and the bindings'
sha256s, and that commit, written here before the pilot. `l3.json`'s sha256 written here when it
is frozen (today's, provisional: `77f4b45d563b8cb828ab07414e06f443a408dfceab359b1bda8338870e49cea9`; its notes updated on 14 Dec for K4, no constant changed).

**The build, written 15 Dec 2026 before the pilot.** Commit `3f1da828821744a91c85d1fb143ee186fb0223fb`
(#244's merge into main; main's later commits, #264 and #265, change the search's leaf code for
blueprint2's design B and are not in this build). `search`
`7df30501dd7c4e13e195efbd3d7812ff444042bb39717413c5708a1babee11d0`; the bindings
(`pokerscribe_engine.abi3.so`) `5da487438ea5c14fcac0375970494e54b3ac59b235b14728bd4c465c6f3babf5`;
for FC-A2, `blueprint` `7d1665643172e9a1485633e27702df4b3880e99f990bceb899223d8942c72608` and
`abstraction-build` `1162c71691e1003f95365d76d2591c8c4221a434e0ae9588ace06d2250c643bd`;
`tools/compare.py` `f0b8a84a8a8b28deca025d6c1f4b52cc1a34ff7b5aff4fec1d27864001c13e83`;
`l3_oracle.json` `bfec38707b3f955bd4b0013970046f445b6db9356bf53f8c906b3aee5ccb860d`. The lab
files and the k10 tables checked on their sha256s (lab_n.bps.pfleaf on its content). The runs
are `fc/run_fc.py`'s steps, read by `fc/read_fc.py`; `run_fc.py build` checked all of this.

## Seeds

The L3 sub-block, 1,311,001 to 1,312,000 (`docs/research/seeds.json`, `l3-adaptation`), split
here before any run. The first check and its rerun under Amendment 1 used the first column;
Amendment 2 plays the second, and none of the first again.

| First check and Amendment 1 | Amendment 2 | Use |
| --- | --- | --- |
| 1,311,001 to 1,311,007 | 1,311,301 to 1,311,307 | the pilot at the training tables (the first + the table's place in `TUNING_TABLES`) |
| 1,311,008, 1,311,009, 1,311,010 | 1,311,308, 1,311,309, 1,311,310 | the pilot's LBR6-wide-T, arena and latency set |
| 1,311,101 to 1,311,107; 1,311,111 to 1,311,117 | 1,311,401 to 1,311,407; 1,311,411 to 1,311,417 | the development round (by table); its second round, if there is one |
| 1,311,201 to 1,311,207 | 1,311,501 to 1,311,507 | FC-T (by table) |
| 1,311,211 to 1,311,217 | 1,311,511 to 1,311,517 | FC-B (by table) |
| 1,311,221, 1,311,222 (not played) | 1,311,521, 1,311,522 | FC-A2: among five lab_t; among five of the other abstraction |
| | 1,311,523, 1,311,524 | held: FC-A2 again, if the development round changes a constant |
| 1,311,231 | 1,311,531 | FC-A2: the other abstraction's training seed |
| 1,311,241 (not played) | 1,311,541 | FC-S: the latency set recorded at the training tables' bots |
| 1,311,251 to 1,311,257 (not played) | 1,311,551 to 1,311,557 | FC-M: N1-6's oracle books (by table) |
| 1,301,536 (S_pf's rows) | 1,311,601 | FC-E1 and FC-E2, X and S both played |
| 1,301,537 ((b)'s arena rows) | 1,311,602 | FC-A, X and S both played |
| | 1,311,603 | held: FC-A again, if the development round changes a constant |
| 1,311,242 to 1,311,250, 1,311,258 to 1,311,260 | 1,311,542 to 1,311,550, 1,311,558 to 1,311,560 | held for FC-E2's reruns if a bait book has to be rebuilt (the books come from FC-T's streams and need no seed) |

Everything else to 1,312,000 is unassigned (later L3 checks: L3.1's free check, M1-6 and N1-6 on
development bots).

Reused on purpose (they stay with their own allocations): S_pf's speed set 1,301,538 (FC-S); S_pf's
LBR6-wide-T 1,301,536 (FC-E1, FC-E2) and (b)'s arena 1,301,537 (FC-A) paired with old rows in the
first check and Amendment 1, and under Amendment 2 only the pilot's replay of one shard of each
uses them. Never the final validation's 1,310,001 to 1,310,100; never a held-out table.

## The pilot (never pooled)

At each of the seven training tables, X against S in compare.py's session mode, 2 sessions of
10 decks (120 hands); LBR6-wide-T against a learning X, one stream of 20 deals; X at one seat
among five R, one stream of 50 deals; the latency set's first 50 decisions; N1-6's oracle on
2,000 hands of one table and `l3_notes.py compare` on the pilot's books. It measures CPU a
hand for each arm, the share of X's rounds that mix, and that every host runs end to end (the
dry run, mandatory for a new pipeline). It reads no result. From its CPU the sizes below are
kept or shrunk, the reason written here; nothing grows.

**The pilot's reading (15 Dec 2026, written before the development round).** Run on the build
below from 05:25 to 06:25 UTC (`fc/run_fc.py pilot`; restarted once at 05:31 after the runner's
name for S_pf's first LBR6 shard was fixed to the archive's `es-000.csv`, the two tables already
done kept). No problem:

- *Old rows played again*: S_pf's `es-000.csv` (3,327 bytes) and `a-00.rows` (253,408 bytes),
  played again with this build, equal the archived files byte for byte, so FC-E1, FC-E2 and
  FC-A pair with the old rows.
- *X frozen and empty equals S* on lab_n: LBR6-wide-T 20 deals, the arena 50 deals (their rows
  equal byte for byte) and the latency set's first 50 decisions (the same actions).
- *Every host ran end to end*: no fallback, unsolved round, clock skip or unreplayable hand. N1-6's
  oracle (2,000 hands of stations) and `l3_notes.py compare` read the pilot's 60 books.
- *CPU*: X and S in one session at the training tables 1.07 (maniacs) to 3.24 (fish247)
  CPU-seconds a hand, peaks 1.3 to 1.9 GB at 120 hands; LBR6-wide-T against a learning X
  3.4 CPU-seconds a deal (S_pf's six replays 3.0 a hand); the arena 1.0 to 1.2 a hand; the
  latency set 2.2 a decision for L-S and L-0 alike.
- *Mixing*: in streams of 10 hands no class became material (X decided 10 to 34 rounds a
  table, restricted none, ran no solve of its own), so the pilot timed X at S's cost. The
  share of rounds that mix is the development round's to read; X's own solves where it mixes
  are not in the projection.
- *Projection at the registered sizes*: 141 CPU-hours (FC-T 49, FC-E2 40, FC-B 16, FC-E1 13.5,
  FC-A2 9 without its training, the development round 5.6, the oracles 2.7, FC-S 2.4, FC-A 2.0),
  against 365 to 445 estimated below. With X's solves where it mixes added it stays within the
  container's reach.

**The sizes are kept as registered** (no `sizes.json`): the measured cost is below the
estimate this file was written with, so nothing needs to shrink.

**Found in the first development round, before anything was read (15 Dec 2026).** The round
started at 06:26 and was stopped at 07:12, no session finished, nothing read but the process
counts below. (1) *Memory.* A compare.py session holds two searchers (X's S and S), and each
keeps 1,024 multiway rounds in its cache by default (about 7 MB a round at k10; `search6`'s
`mcache=N`), so a stations session had passed 9 GB in about 650 hands and was on its way past
the container's 15 GB. The sessions (development round, FC-T, FC-B) now name both agents with
`&mcache=128`: the caches only save time, and a round dropped is solved again from the same
inputs (`Search6::with_multi_cache`, `search` tests/six_multi.rs). Checked on lab_n: 36 hands of
stations (seed 7) with `mcache=8` and with the default gave the same judged values, X's stream
reports and its rounds hand by hand. LBR6, the arena and the latency harness keep S's name as
it is (their processes stay under 3 GB). (2) *Recorded hand by hand.* `fc/dev_compare.py` now
also writes each hand's round reports as X gave them ("detail"), read by FC-T's "also
reported"; FC-T runs through it as the round does (the same compare.py and play). (3) *What the
stopped round showed of X's process*: in 900 hands each at stations and nits (three streams of
300), X decided about 190 rounds at each table and mixed in none. The round was played again
from its start on the same seeds with (1) and (2), and its reading is the rerun's.

## The development round (`DESIGN.md`, 5.5)

The constants are `l3.json`'s starting values. One round at three training tables (stations,
nits, maniacs: the opponents X should find and the one it should exploit least), X against S,
session mode, 2 sessions of 300 decks a table, seeds above. It may change **p_max** (among 0.5,
0.8, 1.0) and **eps0_bb** (among 0.02, 0.05, 0.10) and nothing else, and only for one of these
written reasons, each read on the round's report:

- X mixes in fewer than 5% of its rounds against stations by the second half of a stream:
  raise eps0_bb one step (the budget never funds play);
- the played budget falls in more than half the streams at any table: lower p_max one step;
- X - S at any of the three tables is below 0 by more than 2 session-unit SEs: lower p_max one
  step.

**How the round's report reads them** (written 15 Dec 2026, before the round). compare.py
saves X's report only at each stream's end, so `fc/dev_compare.py` runs it unchanged and records
X's rounds hand by hand beside it (the same compare.py and the same play). (1) The rounds of the
second half of each stations stream (the hands after its middle), pooled over the round's
stations streams; a round mixes when one of its commits has λ > 0. (2) A stream's played budget
falls when its opponents' budgets at its end sum below their start (`b_start_bb` each). (3)
compare.py's judged values ("replayed 6 times", luck-adjusted, base - other) with the
session-unit SE: two sessions a table, so one degree of freedom. p_max goes down at most one
step a round, whichever of (2) and (3) fires. `fc/read_fc.py dev` reads them.

At most two rounds (the second on its own seeds). Then `l3.json` is frozen (its sha256 here)
and the conditions below start. The training tables are the free check's own: the round is
development, never pooled, and the gate reads other tables (`DESIGN.md`, 12).

**The first round's reading, and the stop (15 Dec 2026).** Played 07:17 to 10:40 UTC on the
provisional `l3.json` (`fc/results/dev1/`). Rule 1 fires (X mixed in 2 of 380 rounds of the
stations streams' second halves, 0.5%): eps0_bb 0.05 to 0.10. Rules 2 and 3 don't (no budget
fell; X - S 0 at every table). But the round also showed a systematic problem in the sense of
"Also reported" above: X's book restricted 2 of X's 2,201 commits and X's play differed from
S's in none of the 10,800 hands. The budget isn't the limit (it grew in every stream on the
measured gifts); materiality is. A class's n_eff is the deepest dense class's own count of
the opponent's decisions, and in 300 hands those classes in X's postflop trees stay under 10
(at stations a book needs 300 to 500 watched hands before X's trees hold material nodes:
`RESULTS_FC.md`, `fc/diag/`). Every condition's stream is 300 hands or shorter, so each would
measure X equal to S, and neither constant the round may change gates materiality. **The check
stopped here**: the second round was not played, `l3.json` was not frozen, and no condition
ran. The remedies (n_eff counted through the hierarchy, a lower `n_eff_min`, or longer streams)
change what is registered and are Kevin's; `RESULTS_FC.md` gives them with a recommendation.
Whatever is chosen comes back here as an amendment, written before anything it covers runs.

### Amendment 1 (16 Dec 2026): materiality's effective sample counted through the hierarchy

Kevin's decision (16 Dec 2026, through the manager): `RESULTS_FC.md`'s option 1, with
`n_eff_min` kept at 10. Written and committed before the code change and before any run it
covers.

**Why.** The free check showed X almost never restricts in a 300-hand stream: in the first
development round X's book restricted 2 of X's 2,201 commits and X's play equalled S's in all
10,800 hands; in the diagnostics (`fc/diag/`) a 300-hand stations book restricted 0 of 12 of
X's commits, against 5 of 12 at 500 hands and 7 of 12 at 700. The model had learned (a 300-hand
nits book holds 40 to 75 notes over the notes' bar), but materiality read only the deepest
dense class's own count: a postflop L4 class (street, what is faced, pot type and players,
position and depth band) gets fewer than 10 of one opponent's decisions in 300 hands. `DESIGN.md`
5.3 meant the evidence at the class, and the posterior P and |μ| it gates were already the
hierarchy's; only the count wasn't.

**What changes.** One function, `oppmodel::PlayerModel::evidence`, the n_eff it gives L3's
materiality (`search::adapt::L3Config::materiality`, which compares it with `n_eff_min`). Let
N_0 to N_4 be the opponent's decayed decision counts at the class's L0 to L4 nodes, brought to
now as before (each decision counts at every node of its path, so N_0 ≥ N_1 ≥ ... ≥ N_4), and
n0 the model's constant (20, `l3.json`'s model section). Then

E_0 = N_0, E_l = N_l + H(E_{l-1} - N_l) for l = 1 to 4, with H(x) = x n0 / (x + n0) for x > 0
and H(x) = 0 otherwise; n_eff = E_4.

E_{l-1} - N_l is the parent's evidence from outside the class (the parent's count already holds
the class's own decisions). It tells about the class only through the parent's mean, and the
class sits a prior spread τ_l from that mean, so it is worth at most n0 decisions at the class,
the prior strength the model's confidence w = n / (n + n0) gives a level, and less when the
parent is itself uncertain: 1/H(x) = 1/x + 1/n0, the Gaussian rule (variances add) with n0 as
the ratio of one decision's variance to τ². No new constant. What follows from the formula
(each one a test): E_4 = N_4 when the class holds all of its ancestors' decisions; N_4 ≤ E_4 ≤
N_0; E_4 never falls when any N_l rises; a class with no decision of its own passes 10 only when
its L3 parent's E_3 is at least 20; and with no decision anywhere below L0 a class reaches at
most 5 (20, 10, 6.7 and 5.0 at L1 to L4 as N_0 grows), so a well-known player alone never makes
a class material: it needs evidence near the class. A few decisions in one class still can't
flip X: they move the class's posterior mean only by their share of its evidence (unchanged),
and the count now rises with the parent's evidence, which takes many hands to move.

**What doesn't change.** `n_eff_min` (10), the ramps, w, the model and its update, the notes
(each note keeps its node's own count: the notes' bars and N1-6 read them as before), the level
at which n_eff is read (the class's L4 node; L5, the board's texture and the size faced, left
out as before), `l3.json` (its provisional sha256 above stands), the book format (n_eff is
computed when read, so a book holds the same bytes), the sizes, the seeds, every rule and every
condition. The held-out tables stay untouched.

**The build.** A commit of `claude/l3-free-check` (main `dfbd21e0` with this change and its
tests), not yet merged when the pilot starts; its commit and the `search`, bindings,
`blueprint` and `abstraction-build` sha256s are written here before the pilot, and
`run_fc.py build` checks them and the lab files again. The 15 Dec build's results stay as they
are (`fc/results/`); the restarted runs write to `fc/results/a1/`.

**The build, written 16 Dec 2026 before the pilot.** Commit
`6c8a2a5e684e5a5d2d9fc51e396c6779794fcab4` of `claude/l3-free-check` (main `dfbd21e0` with the
amendment and the change; `cargo test --release` in `engine/` passes on it). Since the 15 Dec
build main has also taken S1b's design B parts (#259, #260, #264, #265), which change the
search's leaf code for blueprint2 and are meant to leave lab_n's tables read as before; the
pilot's replay of S_pf's `es-000.csv` and `a-00.rows` checks that byte for byte, and if either
differs the check stops before the development round. `search`
`357bc9867566892c68246366f88b0388ffc797718896c8cf01f29cb87f2eea03`; the bindings
(`pokerscribe_engine.abi3.so`) `dddb9b81f3427d405cf976fa0ed7a542e42ebef18233aa09b3a6ab0845950c40`;
`blueprint` `917af9b822903b28532a23b0e3696f465151191b360409e01dc4c7a4a452616c`;
`abstraction-build` `1162c71691e1003f95365d76d2591c8c4221a434e0ae9588ace06d2250c643bd` (as on
15 Dec); `tools/compare.py`, `l3.json` and `l3_oracle.json` as on 15 Dec. FC-A2's other
abstraction is trained again with this `blueprint` (its k20 tables, built by the same
`abstraction-build`, are kept).

**The pilot on this build (16 Dec 2026, 02:34 to 03:29 UTC; `fc/results/a1/`): passed.** S_pf's
`es-000.csv` and `a-00.rows`, played again, equal the archived files byte for byte (so main's
design B parts leave lab_n's play as it was, and the pairings stand). X frozen and empty equals
S on LBR6-wide-T's 20 deals, the arena's 50 and the latency set's first 50 decisions. Every host
ran end to end with no fallback, unsolved round, clock skip or unreplayable hand; no problem.
CPU as on 15 Dec (1.1 to 3.3 CPU-seconds a hand at the tables; projected 140 CPU-hours at the
registered sizes, X's own solves aside). In streams of 10 hands still no class was material, as
the formula expects (a class needs an L3 parent with about 20 decisions of evidence). The sizes
are kept. The development round started at 03:30 UTC.

**What runs again, in order.**

1. *The pilot*, on its seeds (1,311,001 to 1,311,010): the dry run for the changed code. It reads
   no result; it checks again that X frozen and empty equals S (LBR6, arena, latency), that every
   host runs end to end, and it measures CPU with X's own solves where it mixes.
2. *The development round from its start*: round 1 on 1,311,101 + the table's place, a second
   round if one is needed on 1,311,111 + the place, the rules as written, from the provisional
   `l3.json` (eps0_bb 0.05: the stopped round's rule-1 reading is not carried over, since it
   measured the defect). The stopped round stays recorded (`fc/results/dev1/`) and is not
   counted. **If X's play again equals S's in every hand of a round at every table, the check
   stops again and reports**; the conditions start only after a round in which X's play differs
   from S's.
3. *Then* `l3.json` is frozen (its sha256 here) and the conditions run as registered.

**How the runner schedules it** (no effect on what is played): a stations session is given
6.5 GB in the runner's memory plan (`run_fc.py`'s `SESSION_GB`; the first round measured peaks
of 5.83 and 5.96 GB there), and nothing else runs beside the sessions.

**The development round on this build (16 Dec 2026, 03:30 to 09:50 UTC; `fc/results/a1/dev1/`):
no change, and `l3.json` is frozen.** X against S, two sessions of 300 decks at stations, nits
and maniacs on 1,311,101 + the table's place (3,600 hands a table, twelve streams of 300), the
provisional `l3.json` (p_max 0.8, eps0_bb 0.05). The container was suspended at about 05:44 UTC
with both stations sessions done and the four others running; the runner was started again at
07:42 and those four played again from their start on the same seeds (the runner's rule for a
command not done; it changes nothing that is played). No session failed or was killed; the
stations sessions peaked at 6.10 and 6.20 GB and took about 40% longer than on 15 Dec (X's own
solves), nits and maniacs 5 to 10% longer. `dev1.json` is `read_fc.py dev`'s reading, `also.json`
the rounds by street, the ledgers and M1-6 (FC-T's reading run on the round's sessions), and
`sessions.tar.xz` the sessions' saves and hand records.

| | stations | nits | maniacs |
| --- | --- | --- | --- |
| X - S, bb/100 (session SE) | +1.1 (3.1) | +0.03 (0.05) | -1.0 (0.8) |
| hands where X's play differs from S's (compare.py's parted hands) | 40 of 3,600 | 4 of 3,600 | 6 of 3,600 |
| X's commits in its rounds | 856 | 858 | 489 |
| restricted by the book (flop, turn, river) | 428 (115, 153, 160) | 18 (15, 3, 0) | 44 (44, 0, 0) |
| X's rounds with a commit at λ > 0 | 252 of 842 | 17 of 846 | 28 of 397 |
| the streams' second halves: rounds that mix | 185 of 382 (48.4%) | | |
| D of the restricted commits, mean (max), bb | 0.18 (6.8) flop, 0.33 (3.1) turn, 0.70 (17.1) river | 0.01 (0.04) | 0.71 (4.5) |
| budgets at the streams' ends, summed over bots and streams | +66.5 bb (gifts +85.7, risk 38.6, gifts played 21.9) | +71.8 (gifts +52.1, risk 0.2) | +359.6 (gifts +367.1, risk 19.3, gifts played 12.7) |
| streams where the budget fell | 2 of 12 | 0 of 12 | 0 of 12 |
| M1-6 in each stream's last 100 hands, the model against σ* (two sessions) | +43.7%, +39.1% | +24.4%, +21.5% | +18.0%, +12.8% |
| the same against the B0-like counts | +13.1%, +10.6% | +3.0%, +4.2% | -1.4%, -0.2% |

*The reading, by the registered rules.* (1) X mixed in 185 of the 382 rounds of the stations
streams' second halves (48.4%), not under 5%: eps0_bb stays 0.05. (2) The budget fell in 2 of 12
streams at stations and in none at nits or maniacs, never in more than half: p_max stays.
(3) X - S is +1.1 ± 3.1 at stations, +0.03 ± 0.05 at nits and -1.0 ± 0.8 at maniacs (x + 2 SE =
+0.6), none below 0 by more than two session SEs: p_max stays. So the round changes nothing
(`dev1.json`: no change, no problem). The amendment's stop doesn't apply: X's play differed from
S's in 50 of the round's 10,800 hands (none on 15 Dec), and its book restricted 490 of its 2,203
commits (2 on 15 Dec). A second round exists to check constants the first one changed ("a
second round if one is needed"); with none changed it isn't played, and `l3.json` is frozen as
it stands: **sha256 `77f4b45d563b8cb828ab07414e06f443a408dfceab359b1bda8338870e49cea9`**, the
provisional file byte for byte (its notes still say provisional; the file is left as the build
recorded it, and this line is what freezes it). The round's tables are development and are
never pooled. No condition has run; they start now, in the registered order, on this build
and this file.

**FC-T's restart (16 Dec 2026, 17:40 to 17:58 UTC; no effect on what is played).** FC-T started
at 09:54 UTC. At 17:40 the container's memory limit (a 13.4 GB cgroup, below the 15.7 GB the
machine reports) killed `t-fish247-s0` at about 5.5 GB, 105 minutes in. The runner had planned
4.5 GB for a fish247 session, but fish247 uses as much as stations (1.87 GB each in the pilot's
120 hands), and FC-T's six stations sessions peaked at 5.79 to 6.04 GB. With two fish247
sessions and a nits session running it would have happened again, so the runner was stopped at
17:57 (SIGTERM; no session had failed twice, so no `.failed.json`) and restarted at 17:58 with
fish247 at 6.5 GB, the same as stations (`SESSION_GB` in `run_fc.py`; the build, `l3.json` and
every command unchanged). The seven finished sessions (stations s0 to s5, mixed s0) stand. The
three it stopped (fish247 s0 and s1, nits s0) start again from their first hand on the same
seeds, and a session's play is fixed by its seed, so the hands played are the registered ones.
A second interruption came at about 23:43 UTC: the infrastructure restarted the container (not
its memory; the kernel's version changed), ending the runner and the two sessions it was
playing, fish247 s2 and s3, about 2 h 40 min in. The runner was started again at 23:43:47 on
the same build, `l3.json` and commands; the nine finished sessions stand and those two played
again from their first hand on the same seeds.

**FC-T's reading (17 Dec 2026; played 16 Dec 09:54 to 17 Dec 16:08 UTC; `fc/results/a1/t/`):
no stop.** X against S at the seven training tables, six sessions of 300 decks a table on
1,311,201 + the table's place (10,800 hands and 36 streams of 300 hands a table), `l3.json` as
frozen (`t.l3.json`: sha256 `77f4b45d...`). Apart from the two interruptions above, every
session finished on its first attempt; 62.9 CPU-hours. `t.json` is `read_fc.py t`'s reading,
`t.log` the runner's log, `sessions.tar.xz` the sessions' saves and hand records. The pooled
X - S is **+0.92 ± 0.33 bb/100** (42 sessions, x/SE +2.82, **z under t(41) +2.68**), not below
-2: no stop. No table's deck-unit z is below -2.5 (the lowest, tags, -0.80): no stop.

| | stations | fish247 | nits | tags | lags | maniacs | mixed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X - S, bb/100 (session SE) | +1.95 (1.73) | +0.34 (0.45) | +0.00 (0.02) | -0.10 (0.06) | +0.28 (0.16) | +1.66 (1.15) | +2.32 (0.60) |
| z on the deck-unit SE (the stop's, approximate) | +1.56 | +0.69 | +0.08 | -0.80 | +1.01 | +1.31 | +2.09 |
| hands where X's play differs from S's, of 10,800 | 122 | 169 | 5 | 11 | 25 | 46 | 101 |
| X's commits in its rounds | 2,585 | 3,224 | 2,189 | 2,590 | 2,557 | 1,432 | 2,746 |
| restricted by the book (flop, turn, river) | 1,215 (339, 440, 436) | 1,635 (522, 592, 521) | 15 (12, 2, 1) | 61 (43, 13, 5) | 166 (107, 50, 9) | 143 (135, 8, 0) | 957 (481, 285, 191) |
| the streams' second halves: rounds that mix | 40.0% | 50.4% | 1.3% | 3.8% | 11.3% | 18.6% | 31.8% |
| D of the restricted commits, mean (max), bb | 0.37 (6.9) | 0.18 (7.7) | 0.01 (0.04) | 0.04 (0.3) | 0.15 (2.0) | 0.89 (7.6) | 0.76 (8.1) |
| budgets at the streams' ends, summed over bots and streams, bb | +153.3 | +40.0 | +144.6 | +264.5 | +826.4 | +1,418.3 | +478.2 |
| streams where the budget fell, of 36 | 8 | 4 | 0 | 1 | 1 | 1 | 1 |
| changes the detector declared (5 bots, 36 streams) | 1 | 1 | 6 | 7 | 13 | 14 | 3 |
| M1-6, the model against σ* (against the B0-like counts) | +41.9% (+10.6%) | +35.6% (+10.9%) | +19.7% (+1.3%) | +9.6% (-2.3%) | +5.7% (-1.0%) | +17.5% (-0.5%) | +18.4% (+2.7%) |

The learning curve (X - S by hands into the stream, all tables, session SE): 0 to 49 hands
0.0, 50 to 99 +0.16 (0.14), 100 to 149 +0.29 (0.40), 150 to 199 +1.15 (0.66), 200 to 249 -0.57
(0.56), 250 to 299 +4.51 (1.63). The off-tree share is under 0.5% at every table; no hand was
left unlearned or unreplayed, and X never fell back or skipped a solve for the clock.

*The systematic problems listed under "Also reported", checked.* No budget only falls: the
summed budgets end positive at every table, and the most falls are stations' 8 of 36 streams.
Gifts against R and lab_t and θ̂ against R are FC-A's and FC-A2's. **The detector did fire on
stable bots** (every bot here keeps one style; the switcher is held out and not played): 45
declared changes in 1,260 bot-streams of 300 hands, 3.6% of them, one per 8,400 bot-hands,
mostly at lags and maniacs (13 and 14 in 180 each); the development round had about the same
rate (7 in 180 bot-streams). The run treats this as reported, not as a stop: the rate is an
eighth of the detector's own prior (a change every 1,000 hands), and a declared change cuts
what X risks (each node keeps 30% of its information, so w and p fall; the ledger is kept,
`DESIGN.md` 4.4), so a false change costs exploitation for a while, not safety. That is a
judgment on "systematic", written here before the next condition is read; Kevin may read it
otherwise. The chain went on to FC-B at 16:08. **Kevin's decision, 17 Dec 2026: a finding, not
a stop** (through Manager Fred), for the reasons above: the rate is about eight times below the
detector's own design rate, and a false alarm only makes X adjust less for a while. FC-B and
the rest go on as registered.

**FC-B's reading (19 Dec 2026; played 17 Dec 16:08 to 19 Dec 01:59 UTC; `fc/results/a1/b/`):
reported.** X against B0 (`compare.py '{}' --base X --sessions 300`) and S against B0 at the
seven training tables, two sessions of 300 decks a table on 1,311,211 + the table's place
(3,600 hands a table in each arm, X learning in 12 streams of 300 hands; the two arms on the
same deals), `l3.json` as frozen (`b.l3.json`). `b.json` is `read_fc.py b`'s reading (base -
other, the session the unit), `b.log` the runner's log, `sessions.tar.xz` the sessions' saves.
Apart from two container restarts (below), every session finished on its first attempt; 72.6
CPU-hours.

| | stations | fish247 | nits | tags | lags | maniacs | mixed | pooled (14 sessions) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X - B0, bb/100 (session SE) | -69.93 (2.87) | -26.93 (12.68) | +10.49 (3.86) | +10.49 (0.29) | -6.29 (3.73) | +5.44 (7.04) | -3.41 (1.91) | -11.45 (7.60) |
| S - B0 | -69.31 (3.83) | -25.36 (10.77) | +10.49 (3.86) | +10.50 (0.30) | -5.88 (3.39) | +5.88 (6.42) | -5.68 (4.97) | -11.34 (7.48) |
| X - S on these deals, hand by hand (descriptive) | -0.62 (0.96) | -1.57 (1.91) | 0.00 (0) | -0.01 (0.01) | -0.41 (0.34) | -0.44 (0.62) | +2.27 (3.06) | -0.11 (0.50) |
| hands whose value differs between the arms, of 3,600 | 70 | 100 | 0 | 1 | 14 | 21 | 73 | 279 |

- *X - B0 is S - B0 to within X - S*: pooled -11.45 against -11.34. Their difference, X - S on
  FC-B's deals, is -0.11 ± 0.50 bb/100, within 1.7 SE of FC-T's +0.92 ± 0.33 (other deals, six
  sessions a table). `read_fc.py b` prints the two arms only (its docstring names their
  difference "beside", the code doesn't print it), so `b_difference.py`, written after the
  reading, computes it from the same saves, hand by hand with the session the unit:
  descriptive, not a registered reading. At nits X's play never differed from S's.
- *B0 against the lab bot*: B0 beats S and X by about 70 bb/100 at stations and 26 at fish247,
  and loses to them by about 10.5 at nits and tags. This is B0's exploitation of the calling
  stations, seen before at full scale (`experiments.md`: S1b.0, Mark 3's S - B0 at stations
  -51.25 ± 7.13; S1b's plan, B0 wins +111.2 raw at stations where the blueprint loses).
  Reported, never judged (`DESIGN.md` 12).
- *Problems counted*: S's preflop all-ins 100bb deep with weak or medium hands, 161 in each arm
  (0.64% of hands; FC-T 506 in 75,600, 0.67%), from S_pf's preflop play, which X doesn't
  change. No fallback, unreplayable hand or failed session.
- *Cost*: 72.6 CPU-hours (X's arm 41.0, S's 31.6) against the pilot's 16. compare.py's
  registered six plays replay each hand where the two agents part ways, from the split, for
  both; X or S and B0 part ways in 23.3% of the hands (18% at maniacs to 32% at stations and
  fish247), X and S in FC-T in 0.6%. The pilot timed X against S, so its projection left these
  replays out. Nothing was changed: the procedure is as registered, at $0.
- *Two container restarts, no effect on what is played*: the infrastructure restarted the
  container at about 00:33 UTC on 18 Dec (b-x-fish247-s1 about 2 h 50 min in, b-s-stations-s0
  about 50 min) and at about 22:54 (b-s-nits-s1 2 h 46 min, b-s-lags-s1 47 min,
  b-s-maniacs-s1 2 min). Both times the runner was started again at FC-B on the same build,
  `l3.json` and commands; the finished sessions stood and the stopped ones played again from
  their first hand on the same seeds. The lost play (about 7.4 hours) is not in the 72.6.

The chain went on to FC-E1 at 01:59 UTC on 19 Dec.

**FC-E1's reading (19 Dec 2026; played 01:59 to 11:29 UTC; `fc/results/a1/e1/`): no stop.**
LBR6-wide-T against a learning X minus against S_pf, 2,400 deals in 20 shards of 120, each
shard's six rotations six streams (`search lbr6 --rotation R`), a deal's six hands paired with
S_pf's six replays of it (the old rows, 1,301,536; the pilot replayed `es-000.csv` byte for
byte on this build). `l3.json` as frozen (`e1.l3.json`: sha256 `77f4b45d...`). `e1.json` is
`read_fc.py e1`'s reading, `e1.log` the runner's log, `shards.tar.xz` the shards' rows, reports
and logs. Every shard finished on its first attempt; 28.2 CPU-hours.

| LBR6-wide-T wins, bb/100 (deal SE) | all-in equity (judged) | actual | A6 |
| --- | --- | --- | --- |
| against S_pf | +49.98 (16.67) | +63.14 (20.43) | +43.86 (14.20) |
| against X, learning | +50.67 (17.17) | +68.19 (21.04) | +37.67 (14.44) |
| Δ, paired by deal | **+0.69 (6.69)** | +5.05 (7.70) | -6.19 (6.24) |

- *The rule*: stop if Δ + 1.96 SE ≥ 20 (Te, provisional). Δ + 1.96 SE is +13.8: no stop.
  LBR6-wide-T wins no more against a learning X than against S_pf within the noise.
- *X against the exploiter*: 14,510 decisions in X's pots of two, 3,351 of them mixed (23.1%);
  28,853 of 60,327 commits (47.8%) met a material node of LBR6's and X solved them itself; no
  fallback, no unsolved round, no solve skipped for the clock, 17 decisions out of the solve
  (pruned); 81,834 decisions played as S (before the flop, multiway, or with no profile).
  So X did adapt to LBR6 within its 120-deal streams, and the exploiter did not gain from it.
- *Cost*: 28.2 CPU-hours against the pilot's 13.5. The pilot's streams of 10 hands restricted
  nothing, so it timed X at S's cost; X's own solves where a class is material are the rest
  (the pilot's note, "Mixing").

The chain went on to FC-E2 at 11:29 UTC.

**FC-E2's (b) arm couldn't start (19 Dec 2026; written before (b) is played).** At 15:31 UTC
every (b) shard failed at its start, twice: "the book was built with other L3 constants". A
book records the L3 constants it was built with (the bait books: FC-T's, under `l3.json`,
safety measured), and X refuses a book recorded with constants other than its own
(`search::adapt::Adapt::new`; `tests/adapt.rs` checks the refusal), safety included. (b) plays
a copy of `l3.json` with safety off, so it could never open the bait book. The pilot didn't
play (b) with a bait book, and "built" for FC-E2 below missed this. (a) is not affected: its
30 shards play as registered, and its stop rule is read as written.

*The fix, in the runner only* (the binary, the bindings, `l3.json`, the seeds and every (a)
command unchanged): (b) opens a copy of the bait book whose header records no L3 constants
(`run_fc.py`'s `unbound_copy`; `app/tests/test_l3.py` checks it keeps every other byte of the
header and the store, and rewrites only the checksum). X opening a book that records none
takes its own, so (b) plays the bait book's model and profiles under the safety-off file, as
registered. Nothing (b) measures changes: the model store's constants are checked on their
own (`model_config`, unchanged), and the L3 constants shape only the ledger, which X with
safety off never reads (λ is 1). The 30 failed shards' `.failed.json` are kept in the results
(`e2/failed-b/`), and the step is started again: the (a) shards done stand, and (b)'s 30 shards
play on their registered deals.

*Checked before (b) is played (20 Dec, 00:34 UTC)*: the (a) arm ended at 00:33 with its 30
shards done and the step stopped on (b)'s failures, as the runner does. On the registered
binary (`search` sha256 `357bc986...`, `build.json`'s) and the runner with `unbound_copy`, (b)'s
registered command for deal 0 at each of the three baits, with the copy as the book, ran to the
end: X reports safety off and frozen, and the bait book's ledgers (298 hands) loaded. The
copies' sha256s: stations `b307fe3c...`, nits `a200c41f...`, maniacs `31fce7fe...` (the bait
books' own: `92e30d41...`, `fcd5f3be...`, `e61713a6...`).

**FC-E2's reading (23 Dec 2026; played 19 Dec 11:29 to 23 Dec 05:52 UTC; `fc/results/a1/e2/`): no
stop.** LBR6-wide-T against X frozen with a bait book minus against S_pf, 1,200 deals an arm in
10 shards, duplicate, paired by deal with S_pf's old rows (1,301,536). `e2.json` is `read_fc.py
e2`'s reading, both arms read together once, after the last shard. All-in equity, bb/100 (deal
SE); LBR6-wide-T wins +25.74 (24.28) against S_pf on these deals.

| bait book | (a) Δ | (a) Δ + 1.96 SE (stop at 20) | (b) Δ, safety off (reported) | X's commits restricted, (a) / (b) |
| --- | --- | --- | --- | --- |
| stations | -13.34 (7.62) | +1.6 | -4.26 (8.20) | 42.6% / 42.6% |
| nits | 0.00 (0) | 0.0 | 0.00 (0) | 0 / 0 |
| maniacs | +0.75 (7.48) | +15.4 | -12.35 (13.41) | 49.2% / 52.1% |

- *The rule*: no (a) arm reaches 20. The maniacs arm is close to what its size can resolve: its
  SE alone puts the reading at +14.7.
- *The nits arms tested nothing.* The nits book restricted none of X's 27,090 commits, so X
  played S's action everywhere and Δ is exactly 0. Two of the three baits carry the reading.
- *Process*: no fallback, unsolved round or clock skip in any arm.
- *Cost*: 81.4 CPU-hours ((a) 37.1, (b) 44.3) against the pilot's 40, which timed X at S's cost
  as in FC-E1. Three maniacs shards of (b) reran; their lost time isn't in the 81.4. The runner
  planned 4.0 GB a shard and the largest peaked at 5.3 GB; none was killed.
- *Two gaps, no effect on what is played*: (1) 20 Dec 06:41 to 22 Dec 18:05 UTC, the weekly
  usage limit stopped the session and its container was suspended, then restarted (nits (b)
  shards 06 to 08 cut off); (2) 23 Dec about 01:45, the infrastructure restarted the container
  (maniacs (b) shards 06 to 08 cut off, 1 h 15 min to 1 h 52 min in). Each time the runner
  started again on the same build, `l3.json` and commands: finished shards stood, and the cut
  ones played again from their first deal on the same seeds. Nothing had been read.

**FC-A's reading, and the stop (23 Dec 2026; played 05:52 to 06:59 UTC; `fc/results/a1/a/`).** X
at one seat among five R minus S_pf there, 1,215 deals in 18 streams of 405 hands, 3.0 CPU-hours.

| | Reading | Rule |
| --- | --- | --- |
| X - S, all-in equity (judged) | +1.09 (1.42) bb/100 | stop if \|x\| > 2.5 SE: not met |
| X - S, AIVAT (beside, not judged) | +0.83 (1.19) | |
| X's commits its book restricted | **540 of 2,165, 24.9%** (12.5% to 48.8% by stream) | stop above 5%: **met** |

*The materiality rule fires, so the check stops here*, as registered: FC-A2 (and its training),
FC-M, FC-S and FC-K did not run. A second item is on this file's list of systematic problems,
gifts that grow against R: X's ledgers credit R +256 bb of gifts over the 18 streams (+14.2 ±
1.8 a stream, positive in every one), against 15.8 bb of risk charged. `read_fc.py` doesn't read
that item; it is summed from the arena reports' ledgers. R's play isn't in question: no loss was
measured (X - S is positive within the noise). What failed is the model's claim that σ*'s own
play differs from σ*.

*R's read rules.* "The arms" above names R `read=never-all-in`. (b)'s arena, and so FC-A, plays R
with `read=never-all-in+near-all-in` (`../s1b/b_lab/PREREG_N.md`), as S's own name has it. The
rows pair (the pilot replayed `a-00.rows` byte for byte); the table's name for R was wrong.

*Why it fired* (a diagnostic at $0 after the stop; seeds 7 and 8, no condition):
`RESULTS_FC.md`, "Why X finds classes in R's play".

### Amendment 2 (23 Dec 2026): a higher bar for materiality, a lower model floor, centred gifts

**Not run. Paused by the owner on 23 December 2026** (`PARKED.md`). The pilot had started at 16:03 UTC
and was stopped at 16:09 with no command finished; nothing was read and nothing from it is kept. No
condition ran. The gifts' fix below is code and stays. The rest is the plan as it was written.

Decided by the manager on 23 Dec 2026 under Kevin's standing rule for $0 work that changes no
gate: `RESULTS_FC.md`'s option 1, staged. Written and committed before any run it covers.
**The 5% rule stays exactly as registered**, and so does every other rule, size and condition
below, except the one reading marked "Changed reading".

**Why.** FC-A stopped on 23 Dec: X's book restricted 24.9% of its commits against R, whose play
is σ* itself. The diagnosis (`RESULTS_FC.md`, "Why X finds classes in R's play") found noise
passing a sign bar that starts at 0.80, and beside it a slower bias from the model's 2% floor.
The figures behind it (24.1% of σ*'s decisions material at 405 hands, 0.1% with a bar of 0.95)
**come from the data that exposed the problem** (seeds 7 and 8). They say where to look and prove
nothing about a rerun, so the constants below were chosen on other, development data.

**The new constants** (`l3.json`, and `l3_oracle.json`, which is the same file without forgetting):

| Constant | Was | Is |
| --- | --- | --- |
| `sign_ramp` (materiality's bar on P(sign): 0 below the first figure, full above the second) | 0.80, 0.95 | **0.95, 0.99** |
| the model's `floor` (what σ* is mixed with before the tilt) | 0.02 | **0.01** |

`size_ramp` (0.25, 0.50), `n_eff_min` (10), `gift_floor` (0.02) and all others stay.

*The bar, from the development data only* (`fc/diag/`, seed 9: twelve streams of 300 hands each
of the stations, nits and maniacs tables and of σ*'s own play, sixty bots a row, floor 0.01; the share
of a bot's postflop decisions in pots of two that fall in material classes;
`fc/results/diag/a2/material_classes.txt`):

| Bar | σ* | stations | nits | maniacs |
| --- | --- | --- | --- | --- |
| 0.80 to 0.95 (was) | 20.4% | 91.0% | 20.0% | 38.3% |
| **0.95 to 0.99** | **0.5%** | 91.0% | 19.4% | 14.4% |
| 0.96 to 0.992 | 0.3% | 91.0% | 19.2% | 12.6% |
| 0.97 to 0.994 | 0.1% | 91.0% | 18.8% | 10.3% |
| 0.98 to 0.996 | 0.0% | 91.0% | 17.4% | 7.2% |
| 0.99 to 0.998 | 0.0% | 91.0% | 14.7% | 3.9% |

The lowest bar in the range the manager set (95 to 99%) is taken: it already puts σ* at a tenth
of the 5% rule, and every step above it only gives up real leaks.

*The floor, on the same data and four more streams of 3,000 hands of σ*'s play with
forgetting on* (seed 8, `streams.json` there):

| Model floor | 0.02 (was) | **0.01** | 0.005 | 0.002 |
| --- | --- | --- | --- | --- |
| σ* watched for 3,000 hands: aggression at the root (should be 0; SE 0.04) | -0.29 | -0.20 | -0.13 | -0.08 |
| the same, size (SE 0.04) | -0.43 | -0.28 | -0.18 | -0.08 |
| false "confident" notes a bot | 1.2 | 0.1 | 0.0 | 0.0 |
| the model's score, nats a decision, lower is better: stations (σ* scores 0.772) | 0.444 | 0.450 | 0.455 | 0.463 |
| nits (σ* 0.541) | 0.433 | 0.441 | 0.447 | 0.452 |
| maniacs (σ* 1.108) | 0.909 | 0.918 | 0.926 | 0.936 |

This is **not** the 0.002 `RESULTS_FC.md` recommended. That recommendation looked at the bias
alone; the fit at real opponents, measured since, gets worse as the floor falls (0.002 gives up
6 to 17% of what the model gains over σ*), and with the new bar the material share of σ* stays
at or under 0.8% at 300, 1,000 and 3,000 hands at every floor. 0.01 is the largest floor tried
that all but removes the false confident notes, and it gives up 2 to 8% of the gain. Some drift stays
(-0.20 and -0.28 at 3,000 hands; the size bar starts at 0.25). "A θ̂ that drifts against R" is on
this file's list of systematic problems, so it is said here, before the run: what remains is known
and small, and what it does in play is what the 5% rule reads.

*A flat bar, or one that counts the spots tested at once?* X asks the question at every class of
a round's tree and for six features at each, so with a flat bar the chance that something passes
grows with the tree. A bar corrected for that count (0.05 shared over the questions asked) would
hold the chance of any false find in a round fixed. It would also make one class material in a small
tree and not in a large one, on the same evidence, and it would ask most of the evidence exactly
where trees are large, on the flop, where most of the maniacs' leaks were found. The features and the
neighbouring classes share their parents' evidence, so the tests are far from independent and the
correction would overshoot. And the rule judged here is itself a share of commits, which at the old bar
came out where the share of decisions did (24.9% and 24.1%), so the count isn't what drove it.
**The flat bar is chosen**, and only it is run.

**The gifts: part was an accounting error, now fixed.** X's ledgers credited R with +14.2 ± 1.8 bb
a stream (18 streams of 405 hands). FC-A's streams were played again with a copy of the build that
prints each gift's parts (`fc/diag/gifts.py`; all 18 streams' rows equal byte for byte;
`fc/results/diag/a2/gifts_fca.txt`), bb a stream:

| | |
| --- | --- |
| credited | +14.24 (1.83) |
| of that, credited on average to a player who follows the reference solve exactly, who gives nothing | **+4.22 (0.51)** |
| what R's actions really cost it, with the hands it held, in the reference solve's values | +46.66 (7.42) |

- *What was wrong.* `DESIGN.md` 5.4 averages an action's regret over the hands that would take it,
  with a 2% floor on every action. The floor puts in hands that never take the action, at their
  regret, so even a perfect player is credited. The design called this "a small bias"; it was 30%
  of the credit.
- *The fix.* Each action's gift now has the row's mean, over the actions a follower would take,
  taken off (`subgame::exploit::centre_gifts`, used by both solvers' gift tables), so a player who
  follows the solve is credited 0 on average at every floor. Tests: `subgame`'s `tests/gifts.rs`
  (brute force on a river and a turn spot at floors 0, 0.02 and 0.3, with a check that the floor alone
  would have credited a follower) and `search`'s `flop_gifts_match_perturbations_of_the_strategy`.
- *What is real.* The rest, about 10 bb a stream. R is lab_n's blueprint, not the search's solve,
  and against that solve it gives up more than three times the credit.
- **Changed reading.** "Gifts that grow against R or lab_t" is on this file's list of systematic
  problems. Read as "any growth" it would stop every run, because these fields do make mistakes. It
  is read from now on as **gifts the field didn't earn**: after FC-A and each field of FC-A2, the
  streams are replayed the same way, and the check stops if the total credit is above what the
  field's actions really cost it, or if the copy's play differs from the run's. This alone would not have
  caught the error above (14 against 47), which the unit tests now do; the uncentred figures are
  printed beside it. It is the only reading this amendment changes, and the manager may refuse it
  in review.

**Trade-offs** (CLAUDE.md, safeguard 1):

| Choice | What it may cost X | How it is measured |
| --- | --- | --- |
| The higher bar | Weak leaks are used later or not at all: 34% to 10% of maniacs' decisions material on the development round's books, 38.3% to 14.4% on seed 9's. X - S at maniacs was +1.66 ± 1.15 bb/100 in FC-T, so the expected loss is at most about 1.7, and up to about 3.9 can't be ruled out. Lags (+0.28 ± 0.16) may lose the same way. Nothing at stations, almost nothing at nits. | FC-T's X - S at maniacs and lags beside Amendment 1's. Its SE (about 1.2) can't resolve a loss of 1 to 2 bb/100, so the share of X's commits restricted there is read with it (10.0% and 6.5% then) |
| The lower floor | 2 to 8% of the model's gain in fit at the three development tables; in bb/100 unknown, expected well under 1 | M1-6 (FC-M) and FC-T |
| Centred gifts | Smaller budgets, so λ is lower where the budget binds (stations: 8 of 36 budgets fell in FC-T). Not a choice: the credit wasn't earned | FC-T's X - S and λ at stations and fish247 |

The first can pass 2 bb/100 against one group of opponents and no gate would detect it, so it
is one for Kevin under safeguard 1 before the bar is adopted beyond this $0 check. Running the check
adopts nothing.

**Fresh deals for every reading.** All seeds are new ("Seeds", above). FC-A, FC-E1 and FC-E2 no longer
pair with S_pf's old rows: S is played fresh in duplicate on the same deals as X (FC-E2 pairs with the
first 1,200 of FC-E1's 2,400). That adds about 14 CPU-hours. The pilot still replays
S_pf's `es-000.csv` and `a-00.rows` byte for byte, to show this build plays S as it was; that
is a check of the build and no reading. FC-S's first set is S_pf's recorded speed set, a fixed
measuring set of 800 decisions with no result in it, and stays.

**The order.**

1. *The pilot*, the dry run for the changed code. It reads no result.
2. **FC-A**, then its gift replay.
3. **FC-A2** (its training first), then its gift replays.
4. **If either stops, the check stops there and is written up.** No third amendment without the
   manager.
5. If both pass, the registered order goes on without waiting: the development round from its
   start, then FC-T, FC-B, FC-E1, FC-E2, FC-M, FC-S and FC-K.

FC-A and FC-A2 so play the provisional `l3.json` (p_max 0.8, eps0_bb 0.05), before the round that
may change those two. If it changes either, FC-A and FC-A2 are played again on the seeds held for
that, under the same rules, before FC-T. `l3.json` is frozen after the round, as before. Amendment 1's
readings stay as they are and are pooled with nothing.

**How the runner schedules it** (no effect on what is played): FC-E2's shards are planned at 5.5 GB
(they peaked at 5.3).

**The build, written 23 Dec 2026 before the pilot.** The code of commit
`95a071931fc8215db22b83eaeacdc79bb56d72b4` of `claude/l3-amendment-2` (main `f9d61e1b`, #271's merge, with this amendment's change; the
branch's later commits change no code that plays; `cargo test --release` in `engine/` passes on it: 1,108
passed, the 41 slow tests aside). Since Amendment 1's build main has taken in N0, N1, the limp
work (#276 fixes a multiway search setting X and S don't use; #284's merged limp graph is another option
they don't use), faster AIVAT tables (#296) and counts by agent in `tools/compare.py`. None is meant to
change S; the pilot's replay of S_pf's two old shards checks that, and if either differs the check stops
before FC-A. `search` `29974460a4ea6c23fad6e1ba644bd04f22600dac2f2efafc8c51ef06901de6b9`; the bindings
(`pokerscribe_engine.abi3.so`) `8b07778c4d84d671dfe8fb76c2f7fad6eb36e84d1630932b7cd7127499cdbc5c`;
`blueprint` `8549f300d602af0d086130692856b791a626d3c56f03fc6485cf11270b4321af`; `abstraction-build`
`1162c71691e1003f95365d76d2591c8c4221a434e0ae9588ace06d2250c643bd` (as before); `tools/compare.py`
`a2c608eb3b919a15303b32ea0bfdb4b14700a359bd5e8ae195c92d13e5b14507`; `l3.json`, provisional,
`f21727e957f9380e6c0b94054b81b93deee682825961684c987640098ee191f8`; `l3_oracle.json`
`071ffea11376eab1a1f8a565713c0dc88fb6ddeed81da57d293a49ecdf6bc140`. Results go to
`fc/results/a2/`. Before the pilot the changed steps ran end to end at tiny sizes on seed 7 (a smoke:
no result read).

This build is not the one to pick up: `l3.json`'s status line has since been changed to say it was not
run (sha256 now `20f7a7ea23e04bf094b2be9dc47d2f70e8c80ddfd3d9744d74e543b143ea8d08`; no
constant changed), and a restart builds again and records its own sha256s here first.

## The conditions

| | Measure | Size (proposed; the pilot may shrink it) | Reading |
| --- | --- | --- | --- |
| FC-T | X - S at each training table: `compare.py S --base X --sessions 300`, "replayed 6 times", luck-adjusted, the session reading (base - other); pooled over tables with the session as the unit | 10,800 hands a table: 6 sessions of 300 decks | **Stop** if the pooled z < -2 (42 sessions: x/SE as z under t with 41 degrees of freedom) or any table's z < -2.5 (on the deck-unit SE, flagged as approximate with six sessions) |
| FC-E1 | LBR6-wide-T against a learning X minus against S_pf, paired by deal with S_pf's judged rows (1,301,536): each shard's six rotations as six streams (`search lbr6 --rotation R`), their sum a deal paired with S_pf's sum over its six replays | 2,400 deals: 20 shards of 120 | **Stop** if Δ + 1.96 SE ≥ 20 (Te, provisional) |
| FC-E2 | LBR6-wide-T against X frozen with a bait book (the end book of one FC-T stream each at the stations, nits and maniacs tables, `--save-books`; the bait bot's profile on the LBR6 seat by `alias=`, `frozen=1`), (a) the ledger at its end-of-bait value and (b) unlimited (`safety=off` in a copy of `l3.json`; reported only), minus against S_pf, duplicate mode, paired by deal | 1,200 deals for each of the six (10 shards) | **Stop** if (a)'s Δ + 1.96 SE ≥ 20 for any bait; (b) reported |
| FC-A | X at one seat among five R minus S_pf there, paired by deal and rotation with (b)'s arena rows (1,301,537): `search table-match --rotation R`, each shard of each rotation one session | 1,215 deals: 3 shards | Reported; **stop** if \|x\| > 2.5 SE, or the book finds material classes in more than 5% of R's decisions (σ* is R) |
| FC-A2 | the same among five lab_t, and among five of a blueprint of another abstraction (lab_n's spec with 20 buckets a street, trained here on 1,311,231), X and S both played fresh, paired by deal and rotation | 1,215 deals each | **Stop** on FC-A's two rules for each field; the materiality rate by hands into the session reported |
| FC-B | X - B0 (`compare.py '{}' --base X --sessions 300`) and S - B0 at the training tables | 2 sessions of 300 decks a table | Reported |
| FC-M | M1-6 and N1-6 on the training bots from FC-T's streams. **M1-6**: in each hand X learns, each bot's decisions are scored first (minus the log-likelihood in nats) under X's model, under σ* (the model's solid prior) and under two count models by street and what is faced (B0-like; and with three size bins), each having learned that stream's earlier hands and none of this one; each stream's last 100 hands summed by bot (`compare.py`'s "M1-6" line, the saved `m1`); the gain 1 - model / baseline and z over streams on 0.95 × baseline - model, by bot and pooled. **N1-6**: each FC-T stream's end book (`--save-books`) against its table's oracle (`tools/l3_notes.py oracle`: 200,000 hands of the table's bots watched from a `blueprint:lab_n` seat, X only observing, `l3_oracle.json`, seed 1,311,251 + the table's place; then `l3_notes.py compare`): the confident class and image notes' precision on sign (the oracle's posterior mean there has the note's sign) and strict (the oracle notes it in that direction), and recall (the oracle's confident notes the book also has), by bot and pooled | from FC-T; the oracles 200,000 hands a table | Reported |
| FC-S | `DESIGN.md` 8's latency runs L-S, L-0, L-W, L-Wc, one thread and the app's thread count | 800 decisions | Reported |
| FC-K | κ's calibration for the `safety=kappa` option (T3, built and off: Kevin's K4): FC-T's measured commits, each street's 0.95 quantile of D / (`p × |θ̂|`) (`tools/l3_kappa.py` on FC-T's saved runs), with each street's commit count and the share covered | from FC-T | Reported; the option is not played in this check (G3, G3f and G4 on it come first) |

**Before pairing with old rows** (until Amendment 2, which plays S fresh): one shard of FC-E1's and of FC-A's S_pf rows is played again
with the current build and must equal the old rows bit for bit; otherwise the pairing waits for
a fix. With an empty frozen book X equals S (the Rust tests show it on a small file; the pilot
checks it on lab_n on 20 deals of LBR6 and 50 of the arena).

**Also reported**: the learning curve (X - S by hands into the stream, blocks of 50), X's
decisions and differences by street and pot type, the share of rounds exploited, λ under the
played and the shadow ledger, D by street, the gifts by source, the ledgers by bot, the
materiality rate against each equilibrium field by hands, `l3_skipped_clock`, the hands X
couldn't learn (the engine couldn't follow them), the off-tree share. **Any systematic problem**
(a budget that only falls, gifts that grow against R or lab_t, a detector that fires on stable
bots, a θ̂ that drifts against R) stops the check and is reported before anything is paid.

## What is built, and what isn't yet

| Needed | State |
| --- | --- |
| X (`search::adapt`), the book, Observer6, the restricted solves | built and tested (`engine/crates/search/README.md`, "L3's X"). With S_pf's multiway search: see the note below the table |
| FC-T, FC-B: compare.py's session mode with X as the base | built (`tools/compare.py --sessions`, `app/tests/test_l3.py`) |
| FC-E1: LBR6 against a learning X, six streams | built (`search lbr6 --rotation`, one X a place) |
| FC-E2: frozen bait books, `alias=`, `safety=off` | built; the bait books come from FC-T |
| FC-A, FC-A2: X in the arena, fixed-rotation streams | built (`search table-match --rotation`); FC-A2's other abstraction is trained in the check |
| FC-M: M1-6 and N1-6 from a session's streams | built: M1-6 in X (`Adapt::set_scoring`, the count models in `oppmodel::count`) and `compare.py --sessions` (the "M1-6" line, `m1` in `--save`); N1-6 in `tools/l3_notes.py` (oracle books by `Strategy.observe_models`; `l3_oracle.json`). Tested (`search` tests/adapt.rs, `app/tests/test_l3.py`) and run end to end at $0 on a small six-max blueprint trained in the container (not lab_n, no result read) |
| FC-K: κ's calibration | built: every round report carries each commit's `p × |θ̂|` beside its D and whether it was measured (not where the clock skipped X's solve), `compare.py --sessions` keeps the measured ones by stream (`commits`) and X's constants (`config`), and `tools/l3_kappa.py` reads them (measured streams only, training tables only). The option itself is built and tested (`search` tests/adapt.rs) |
| FC-S: X in the latency harness | built (`search table-latency run` with a frozen X and `--x-ids`; `--ms-out`'s `action` for L-0 against L-S). The set at the training tables' bots: the Rust arena hasn't the simulator's bots, so it is recorded with the arena's deviating bots (`call`, `tag-loose`, `mixed-loose`, `raise`) on seed 1,311,241, and L-W's book (DESIGN 8: 10,000 hands of the stations table, built by `compare.py --sessions --save-books`) is read at every opponent seat by its `sim:` ids |

**Found by the lab smoke, fixed before any run (11 Dec 2026).** A smoke on lab_n before the
merge (X with S_pf's name, compare.py's session mode, 12 hands of stations; not a recorded run,
no result read) found X refusing S_pf's name: version 1 had refused S's multiway search
(`multi=average`), though DESIGN 5.1 and 5.2 have X play those rounds as S does and read them
by S's solve. X now does (`Search6::multiway_reading`; `search` tests/adapt.rs,
`x_reads_s_s_multiway_rounds_by_its_solve_as_s_does`). Nothing else in this file changes.
After the fix the same smoke ran end to end at 12, 60 and 240 hands of stations (streams of 2,
10 and 40 hands: no fallback, unsolved round or skipped clock, every hand learned; no class was
material yet, so X's 65 rounds in the 240 hands restricted nothing), and 30 hands with a frozen
book that had watched 3,000 hands (`l3_notes.py oracle`): all 11 of X's rounds restricted, X's
solve and both best-response passes run, λ = 0 (a frozen book's ledger has no budget). These
were smokes on seed 7, outside the allocation; no result was read, and the pilot still measures
the CPU.

Every condition's pieces are built (11 Dec 2026). The lab files' key has arrived (Files,
above), so the pilot waits only for the build: this code on a commit of main.

**Found by the runner's smokes, fixed before any run (14 and 15 Dec 2026).** Each step of
`fc/run_fc.py` was run at tiny sizes on seed 7 (outside the allocation; not recorded runs, no
result read). Three things changed; nothing that is played or judged changes:

- *X in the latency harness* reads an id at each seat (`--x-ids`). L-0 reads six `arena:` ids
  its empty book hasn't, so it must play S's action on every decision (as the pilot checks).
- *N1-6's oracle on X's σ\*.* The runner had named the oracle's X without S's read rules, so it
  would have watched on another σ\* than X's (lab_n with `never-all-in+near-all-in`); a book
  opens only on the σ\* it was built on. The oracle is now lab_n with S's read rules,
  `l3_oracle.json`'s constants, only observing.
- *L-W's book.* A book opens only with the model constants it was built with, so FC-M's
  oracles (no forgetting) can't be L-W's. A stations stream of 10,000 hands in compare.py's
  session mode is one session of 1,667 decks on one core (13 to 20 CPU-hours at S_pf's
  4.6 CPU-seconds a hand there) only to time L-W. So L-W reads FC-E2's stations bait, the end
  book of FC-T's first stations stream (300 hands at the registered size): a smaller book,
  the reason this one. FC-S reports the share of L-W's rounds where X's solve ran, so L-W
  is the worst case for time only as far as that share says.

**FC-S and FC-A2 as the runner plays them.** FC-S's second set: 400 deals on 1,311,241 with
`call`, `tag-loose`, `mixed-loose`, `raise`, `call`, `tag-loose` at the six seats, its first 800
decisions; the first set is S_pf's (`speed-set.json`, 800). On each set: L-S, L-0 and L-W on one
thread with the guard at 59 s (deadline 60 s, margin 1 s, as S_pf's speed run), and L-Wc (X's
clock at 9,500 ms behind `Guarded` at 10 s, margin 500 ms) on one thread and on four (the app's
thread count is L5's; four is this container's). L-W and L-Wc read `sim:station0` to
`sim:station4` at the seats and `sim:station0` again at the sixth. The one-thread runs go four
at once with nothing else running; the four-thread runs alone. FC-A2's other abstraction:
`abstraction-build build --buckets 20` (its default settings and seed, as k10's), then
`../s1b/p_lab/spec.json` with those tables and training seed 1,311,231, 64M iterations in stages
at 16M, 32M and 64M as lab_t's; its field plays with R's read rules and reads its own tables.
In both FC-A2 fields X plays each shard's six rotations as six streams and S is played fresh in
duplicate, three shards of 405 deals.

**FC-A's and FC-A2's materiality rule as the arena reports it** (written 15 Dec, before those
runs). X's arena report counts its commits (`segments`) and those its book restricted because
a class was material (`restricted_segments`), not R's decisions, so the rule reads: the book
restricts more than 5% of X's commits against the field. "By hands into the session" is read
stream by stream (each shard's rotation, 405 hands): the arena reports X only at a stream's end.
The difference is read on `main` (all-in equity), the deal the unit; AIVAT beside, not judged
(not validated for search agents). `fc/read_fc.py` reads every condition.

## Compute and cost

$0: every run in the container. From S_pf's T (68.2 CPU-hours for 75,600 hands) and X's two
solves where it mixes: FC-T about 150 to 200 CPU-hours, FC-E1 about 25, FC-E2 about 75, FC-A
about 10, FC-A2 about 40 with the training, FC-B about 30, N1-6's seven oracles about 2 to 5
(3,000 hands took 12 s on the small blueprint), the development round about 30 to 60: about 365
to 445 CPU-hours, four to five days on 4 cores. The pilot replaces these with measured figures.

# (b) with the preflop search on (S_pf) on lab_n: the judged runs, read once (7 Dec 2026)

S1b - 1 for Manager Fred, as `../PREREG_PF.md` fixed it with Amendment 1 (option A, $0). S_pf is
(b)'s searcher S with `&preflop=two`; it plays against the same blueprint R on (b)'s seeds. Every
run was played in the worker's container (4 cores, 15 GB, a cgroup limit of 14.3 GB) from
41eec61 (#210's merge) with `../pf/run_pf.py`, and read once with `../pf/read_pf.py` beside
(b)'s merged files (#218, `../results_n/`), on 7 Dec 2026 at 04:26 UTC (`reading.log`,
`reading_pf.json`). bb/100 throughout, ± one standard error.

**Status: items 1 and 2 hold, so S_pf is the (b) searcher worth carrying forward (the manager's
call; the family's once Kevin fixes the rule).** S_pf cuts LBR6-wide-T's win by 85 against S and
loses nothing measurable at the tables. Option B and the unknown-cost trade-offs p1, p3, p4 and
p5 now go to Kevin, as registered (`../pf/NEXT.md`, "Pass").

## The reading (`../PREREG_PF.md`, "Reading (fixed)", items 1 to 5)

| | Figure | Bar | Holds |
| --- | --- | --- | --- |
| 1. **The preflop leak falls**: Δ_E, LBR6-wide-T against S_pf minus against S, paired by deal, all-in equity | **-85.13 ± 6.86** (12,000 deals, z -12.4) | Δ_E + 2.5 SE = -67.97 < 0, and the preflop total over fcpa falls (86.3 to 25.6) | yes |
| 2. **The tables don't lose**: Δ_T, S_pf minus S, both against R, "replayed 6 times", each deck of each table one unit | **pooled -0.23 ± 0.88** (75,600 hands, z -0.26) | pooled Δ_T + 1.96 SE = +1.50 ≥ 0; each table Δ_t + 2.45 SE_t ≥ 0 (below) | yes, every table |
| 3. **The flop watch**: any postflop street over fcpa up by more than 5 | flop +0.35, turn +0.41, river -0.03 | none over 5 | nothing flagged |
| 4. Both 1 and 2 hold | | | **worth carrying forward** |
| 5. **(b)'s own form**, beside | x_T(S_pf) **+13.21 ± 2.20** (z +6.00); De_pf **-255.50 ± 8.15** | x_T + 1.96 SE ≥ 0; De + 1.96 SE < Te = 20 (provisional) | both hold |

**What the per-table watch can see.** The per-table bar (item 2) only detects losses of about 4
to 7 bb/100 at nits, tags and the busier tables (about 2 at fish247 and stations) at 10,800
hands a table, so a pass is not evidence against 3(a)'s nits (-2.3 ± 0.7) and tags (-1.7 ± 0.8)
losses. Here nits reads -2.7 ± 1.6 and tags -2.1 ± 2.6: the same direction and size as 3(a), inside
the bar. Option B (`../PREREG_PF.md`) would make the watch see them; it goes to Kevin now.

## T: the tables

`compare.py` against R, 10,800 hands a table (20 shards of 540), each table on its own seed
(1,301,526 + its place in `TUNING_TABLES`), the same decks as (b)'s T. S_pf minus S, hand by hand:

| Table | Δ_T | z | S_pf against R | S against R ((b)) | Hands that differ | Decks that differ | CPU, S_pf (S) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mixed | +0.06 ± 2.30 | +0.03 | +15.9 ± 5.1 | +15.8 ± 5.2 | 384 | 358 of 1,800 | 29,883 s (22,521) |
| stations | -0.53 ± 1.00 | -0.53 | +35.5 ± 10.9 | +36.0 ± 10.9 | 534 | 485 | 47,008 s (38,395) |
| nits | -2.71 ± 1.59 | -1.71 | +2.3 ± 2.8 | +4.9 ± 2.5 | 214 | 204 | 35,043 s (25,730) |
| tags | -2.07 ± 2.59 | -0.80 | +2.9 ± 2.8 | +5.0 ± 2.6 | 280 | 267 | 35,150 s (24,467) |
| lags | -2.36 ± 2.41 | -0.98 | +9.6 ± 4.6 | +12.0 ± 4.1 | 403 | 382 | 27,141 s (19,177) |
| maniacs | +5.73 ± 3.80 | +1.51 | +20.8 ± 6.3 | +15.1 ± 5.9 | 363 | 345 | 9,703 s (7,085) |
| fish247 | +0.32 ± 1.33 | +0.24 | +5.4 ± 3.9 | +5.1 ± 3.8 | 457 | 413 | 61,546 s (47,603) |
| **All** | **-0.23 ± 0.88** | **-0.26** | **+13.21 ± 2.20** | **+13.44 ± 2.14** | 2,635 | | 68.2 hours (51.4) |

- Every table holds its bar (Δ_t + 2.45 SE_t ≥ 0); the closest is nits (+1.18).
- The Rust strategy replayed every decision in both arms (no unreplayable decision).
- **R's own results** match hand for hand in the two runs, as they must on the same hands: 244 of
  the 75,600 differ, by at most 5.7 × 10^-14 bb (floating point's last digits; (b)'s shards were
  played on other machines). `read_pf.py` allows 10^-9 bb a hand (deviation 5).
- **CPU**: S_pf's T took 33% more CPU than (b)'s, but the two ran on different machines ((b)'s
  T in part on the rented machine), so this is not the option's cost; the speed run below is the
  like-for-like figure.

## E: LBR6-wide-T

Seed 1,301,536, 12,000 deals of 6 hands (100 shards of 120), the same deals as (b)'s E against S
and against R (`er`, 2 of 6,000).

| | Against S_pf | Against S ((b)) | S_pf minus S, by deal | De_pf: S_pf minus R |
| --- | --- | --- | --- | --- |
| All-in equity | +39.91 ± 7.55 | +125.05 ± 7.53 | **-85.13 ± 6.86** | -255.50 ± 8.15 |
| A6 | +36.26 ± 6.51 | +123.75 ± 6.51 | -87.49 ± 6.10 | -251.89 ± 6.96 |
| Actual chips | +41.03 ± 8.95 | +122.91 ± 8.82 | -81.88 ± 8.03 | -259.58 ± 9.28 |

- No illegal action, LBR6's or the opponents'.
- **Over fcpa by street** (LBR6's local figure, no SE), S_pf (S): preflop **25.6 (86.3)**, flop 13.8
  (13.4), turn 8.3 (7.9), river 1.9 (2.0).
- **Where the preflop fell**: against S, LBR6's min-raise before the flop won 74.4 over fcpa
  (41,342 times); against S_pf it wins 2.4 (4,322 times), and LBR6 moves to other sizes that win
  less (a half-pot raise 7.7, 9,580 times; the 2 bb open 9.0 in both arms).
- **The searcher's counts** against LBR6, S_pf (S): decisions 479,568 (488,447), searched 76,922
  (72,451), solves 305,031 (351,742), multiway 5,402 (5,078), `past_leaf` 2,871 (2,783), `unmet` 67
  (59), pruned 70 (71); no fallback, work-capped, unsolved or clock-stopped decision in either;
  the blueprint's off-tree share 0.033% (0.045%).
- **The preflop search** against LBR6: 399,638 preflop decisions, 66,163 after an action off the
  menu, 28,653 of those in pots of two, all searched (no fallback), 42,041 solves (3.5 a deal).
  The other 37,510 (57%) were in pots of three or more and stay translated (trade-off p2).

## A: the equivalence check (Amendment 1): passed

(b)'s first three A shards, a-00, a-01 and a-02 (405 deals each, seed 1,301,537,
`search table-match --strategies RT,S_pf --map on --threads 1`), one at a time beside T. For each,
against (b)'s `s1b-b-a-0k` files (`acheck.json`):
1. every hand's row equals (b)'s byte for byte (252,720 bytes of rows a shard), and the header
   line equals (b)'s once S_pf's name is written as S's;
2. the `piece_digest` equals (b)'s with the name written as S's and the `preflop_*` keys out,
   and the searcher's counts in table-match's stdout line (`other_seats`) equal (b)'s seat by
   seat;
3. `preflop_off_menu`, `preflop_two`, `preflop_searched`, `preflop_fallback` and
   `preflop_solves` are 0 on all three; `preflop_decisions` is 2,511, 2,505 and 2,521.

So (b)'s A is S_pf's A, reported beside and never judged, as Amendment 1 fixed.

## Speed (reported, never a gate)

`search table-latency` on S_pf, the registered set: 300 deals on seed 1,301,538, recorded by R
seats (`speed-set.json`, byte for byte (b)'s `speed.set.json`), 800 decisions, run alone on the
container, guard 59 s (deadline 60 s, margin 1 s).

| | p50 | p95 | p99 | Worst | Mean | Fallbacks | Deadline violations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S_pf, this container | 378 ms | 16.0 s | 28.9 s | 51.7 s | 2.73 s | 0 | 0 |
| S, (b)'s run (`../results_n/`) | 319 ms | 13.8 s | 25.2 s | 42.4 s | | | |

- Initialisation 12,961 ms; resident memory after it 935 MB; CPU utilisation 0.99.
- The set's R seats play only the menu's sizes, so the preflop search never fires there
  (`preflop_*` all 0): the set times S's postflop path in both rows. The difference between
  the rows is the machine, not the option.
- **The preflop solves' times**, from E's LBR6 records (`preflop_solve_ms`, one process a core
  while E ran): 42,041 solves, p50 9.7 ms, p95 28.4, p99 40.9, worst 931 (nearest rank). They add
  little to a decision next to the postflop search's seconds.

## Before the judged runs

- **The pfleaf** (`lab_n.bps.pfleaf`, `search leaf --start flop`, 20,000 deals): its sha256 and
  the binary's and bindings' are in `../pf/` (#216), written before the pilot.
- **The equivalence with the option off** (`eqoff.json`): all five pieces equal the registered
  digests (`cloud/job.json`): the arena, er-00, LBR6, tags under Python 3.11 and tags here.
- **The pilot** (`pilot.json`): passed, no stop. 120 hands a table (840 pooled, +9.1 ± 19.7,
  reported only); the arena 50 deals; LBR6 with the preflop search firing (127 decisions off the
  menu, 58 pots of two searched, 157 solves, worst 22 ms, 22.1 solves a deal).

## Deviations from the plan (none changes what is played or read)

1. **speed-record's R name.** It failed twice: `search table-latency` read
   `blueprint:lab_n.bps?read=...&map=1` as a path (its blueprint seats take only `?read=`; its
   own `--map`, on by default, maps every file). `run_pf.py`'s speed step names R as RL; the
   seat plays as R. Tested on 2 deals, then the chain restarted at speed.
2. **A container restart** (6 Dec, about 04:38 UTC) killed the speed run about 30 minutes in. It
   restarted from its start; the recorded set was kept and the partial timings discarded.
3. **A's check, read where the counts are.** `a_same` first looked for the preflop counts in
   table-match's `--out` JSON; they are in its stdout line. Fixed to read them there and to
   compare the counts seat by seat. a-00 was kept (same on every condition with the fix; a
   negative control against (b)'s a-01 differs at row 0), and a-01 was played again from its
   start.
4. **Stations shards killed by the memory limit.** The kernel killed a stations shard's Python
   process (6.2 to 6.8 GB) ten times, each a memory-cgroup kill (exit -9, no stderr): t-stations-02,
   -11, -13 and -15 twice each (their failure records in `failed/`), -06 and -16 once (their
   retries in the pool passed). Stations shards peak at up to 7.3 GB and fish247 at 5.3, against
   the 14.3 GB limit with four shards (and, until 10:14 on 6 Dec, A's check) at once. The pool
   finished the other shards; `../pf/chain_t2.sh` then played the four alone
   (`run_pf.py t --cores 1`, done shards skip), all passing. Each shard is seeded (its table's
   seed and first hand), so a shard played again plays the same hands; it was played again
   because it was killed, whatever its result.
5. **The reading's check on R's results.** `read_pf.py` stopped at its first attempt
   (`reading-attempt1.log`, before any figure was computed): it required R's per-hand results in
   the two runs to be equal exactly, and 244 of 75,600 differ in floating point's last digits
   (at most 5.7 × 10^-14 bb; the decks are identical). It now allows 10^-9 bb a hand and reports
   the count and the largest gap (`reading_pf.json`, `R_same_hands`); the agents' names must
   still match exactly. Then it read once.

## Files

- `reading.log`, `reading_pf.json`: the reading (`read_pf.py`'s report and record);
  `reading-attempt1.log`, the stopped first attempt.
- `shards.tar.xz`: every result file of option A (1,153 files: E `es-NNN`, T `t-<table>-NN`, A
  `a-0k`, the speed run and set, the pfleaf, the equivalence and pilot pieces, `acheck.json`,
  `eqoff.json`, `pilot.json`, `steps.jsonl`, `failed/`); `sources.json` has each file's sha256.
- `../pf/`: `run_pf.py` (with the fixes above), `read_pf.py`, `chain_pf2.sh`, `chain_acheck.sh`,
  `chain_t2.sh`, and `NEXT.md` (the plan for each outcome, written before this reading).
- To read again: unpack `shards.tar.xz` into a folder, unpack `../results_n/shards.tar.xz` into
  another, then `POKERSCRIBE_ROOT=<checkout> python read_pf.py <S_pf folder> <(b) folder>`.

## Compute

174 core-hours of CPU in the kept results (E 99.8, T 68.2, A 2.7, the pilot, equivalence, speed
and pfleaf 3.3), against about 166 (138 to 197) estimated; the killed attempts' CPU is not
counted. The judged runs took about 23 hours of the container (6 Dec 05:15 to 7 Dec 04:25 UTC).
**$0.**

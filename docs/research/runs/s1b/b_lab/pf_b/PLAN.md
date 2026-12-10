# S_pf, option B at $0: the shard plan (pre-registered)

7 Dec 2026, for Manager Fred. **Draft: fixed when the free check is reported and before any
judged hand** (the line "Fixed" at the end records when). Drafted by the option B worker; owned
and run by S1b - 1 (part 0, the free check, the merge and the reading), with four shard runners
the manager started with the key on Kevin's OK (parts 1 to 4; 7 Dec). Option B as `../pf/NEXT.md` ("Pass")
and `../PREREG_PF.md` ("Option B, for Kevin") write it, run at $0 in cloud containers instead of
the rented machine (Kevin's approval of more $0 work in parallel, 7 Dec; nothing paid: no cloud
machine, no GCP). bb/100 throughout, ± one standard error.

## What is measured

`compare.py S_pf --base S` at the seven training tables (mixed, stations, nits, tags, lags,
maniacs, fish247; never the held-out ones), 60,000 hands a table (10,000 decks, each played six
times with the seats rotated), "replayed 6 times", fresh seeds.

| | |
| --- | --- |
| **S** | `search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1`, (b)'s searcher (`../PREREG_N.md`) |
| **S_pf** | S with `&preflop=two` (`../PREREG_PF.md`, #210) |
| Base | S (both arms search postflop on every hand; compare.py plays the hand with S and asks S_pf at each decision, replaying a hand from where they part) |

## The reading (fixed; `read_b.py`, read once)

- **Δ_t**, S_pf minus S at each table: compare.py's "replayed 6 times" figure over the table's
  60,000 hands, each deck one unit (compare.py's `summary`). **Holds if Δ_t + 2.45 SE_t ≥ 0**
  (one-sided 5% across the seven, Bonferroni; item 2's per-table bar).
- **Δ pooled** over the seven tables, each deck of each table one unit. **Holds if
  Δ + 1.96 SE ≥ 0.**
- **Pass** if every table and the pool hold, **Fail** otherwise. What follows each outcome is
  `../pf/NEXT.md`'s; option A's reading (#221) stands and is not re-read, and nothing here is
  pooled with option A's T (a different comparison on different seeds).
- Reported beside, never judged: the raw and luck-adjusted differences, the hands and decks
  where S_pf and S part, the Rust strategy's decisions and those the engine could not replay,
  both arms' problems, CPU and peak memory a table.

What it can see: option A's per-table SEs for Δ at 10,800 hands (1.0 at stations to 3.8 at
maniacs; nits 1.6, tags 2.6) scale by √(10,800 / 60,000) = 0.42 to about 0.4 to 1.6, so the
per-table bar (2.45 SE) catches a loss of about 1 to 4 bb/100: about 1.7 at nits and 2.7 at
tags. 3(a)'s nits loss (-2.3 ± 0.7) is in range; its tags loss (-1.7 ± 0.8) is under the tags
bar's reach unless option B's direct comparison has a smaller SE than option A's difference of
two runs (it replays from where the arms part, so it may).

## Seeds (new; split from `roadmap-s1b0-comparisons` in seeds.json, 7 Dec 2026)

`s1b0-b-lab-n-pfsearch-b`, 1,301,566 to 1,301,581, from `roadmap-s1b0-comparisons`'s rest
(1,301,566 to 1,301,600; the rest, 1,301,582 to 1,301,600, stays there):

| Seed | Use |
| --- | --- |
| 1,301,566 + i | the free check, table i of TUNING_TABLES (mixed 0, stations 1, nits 2, tags 3, lags 4, maniacs 5, fish247 6); the canary is maniacs's, 1,301,571, hands 0 to 59 |
| 1,301,573 + i | **the judged run**, table i |
| 1,301,580 | the merge test (maniacs) |
| 1,301,581 | held |

## Shards

- **Judged**: each table's 60,000 hands in **100 shards of 600 hands** (100 decks), named
  `t-<table>-<kkk>` (k = 000 to 099), shard k playing hands 600k to 600k + 599 of the table's
  seed (`compare.py ... --first-hand 600k`). 700 shards in all.
- **The command**, the form option A's T used (`tools/s1b_b/job.py`'s `compare`, base S in R's
  place): `python tools/compare.py S_pf 600 --base S --tables <table> --seed <1,301,573 + i>
  --jobs 1 --first-hand <600k> --save <work>/result.json`, run in the folder with lab_n.bps,
  lab_n.bps.leaf and lab_n.bps.pfleaf, with `PYTHONPATH` the bindings' folder then the checkout.
- **Why shards merge bit for bit**: compare.py's `--first-hand H` with N hands plays hands H to
  H + N - 1 of the seed's whole run (whole decks; every bot decision has its own seed), so the
  shards' per-hand lists put end to end are the whole run's. Checked here twice before the judged
  run: the merge test (maniacs, 120 hands as one run against two shards of 60: every per-hand
  list equal) and the canary below.
- **A shard played again plays the same hands**: its table, seed and first hand fix them. A
  killed shard (a container restart, the memory limit) is played again from its start with the
  same command; a partial run is discarded, never joined. A shard played in two containers must
  give the same file's per-hand lists (the merge refuses otherwise).
- **Where**: five containers (S1b - 1's, part 0, and the four runners, parts 1 to 4), part p = the shards whose k has
  k mod 5 = p (140 shards each, 20 a table). Any container may play any shard (`run_b.py judged
  --shards ...`) if one falls behind: the result doesn't depend on where it runs.
- **The canary**: every container first plays `cn-maniacs` (maniacs, 60 hands from hand 0 on the
  free check's seed) and checks that its per-hand lists equal those in `CANARY.json`
  (written here from the free check's `fc-maniacs-0`, whose first 60 hands are the same hands).
  Any difference stops that container before its judged shards.
- **Merging**: each container commits its shards' files (`<name>.json`, `.out`, `.err`,
  `.done.json`) to its own branch `claude/s1b-pf-b-part-<p>` as they finish. This container
  fetches them, checks each file against its done record's sha256, and `read_b.py` joins each
  table's 100 shards in hand order (tools/shards.py's contiguity check: every hand once, none
  missing), checks every shard's arguments (S_pf against S, the seed, the first hand, the
  registered options), and reads once.

## Memory and pacing

Option A's stations shards (one searcher each) peaked near 7.3 GB of the Python process (8.05 GB
resident at most, counting mapped file pages) and fish247's near 5.9, against a 14.3 GB
container limit; ten stations shards were killed by the limit with four at once. Option B's
shards carry two searchers (S and S_pf in one process), so `run_b.py` starts a shard only if the
memory estimates of the shards running plus its own stay within a budget, and plays a shard the
limit killed again alone. The estimates and the budget are set from the free check's measured
peaks (below); they change only the order and the overlap of shards, never a result.

Set from the free check (7 Dec): each estimate is 1.1 times the table's larger shard peak
(resident, two shards of 600 hands), rounded up to 0.1 GB; the budget is **13.0 GB** of the
container's 16.5 GB. Shards start largest estimate first, then longest: simulated on these
figures for one part's 140 shards, about 25 hours of a 4-core container, against 33 for longest
first (the heavy shards crowd the end) and 19 with no memory limit.

| Table | Peak a shard, measured (GB) | Estimate a shard (GB) | CPU a hand (core-s) |
| --- | --- | --- | --- |
| mixed | 2.17 | 2.4 | 3.51 |
| stations | 6.82 | 7.6 | 3.79 |
| nits | 2.19 | 2.5 | 3.89 |
| tags | 1.99 | 2.2 | 3.50 |
| lags | 2.10 | 2.4 | 2.70 |
| maniacs | 1.81 | 2.0 | 0.72 |
| fish247 | 5.19 | 5.8 | 5.07 |

## The free check (safeguard 2), before the judged run

`fc-<table>-<k>`, 1,200 hands a table (two shards of 600), the judged command on the free check's
seeds, at $0. Spread over part 0 and the runners ready on 7 Dec (`run_b.py free --shards`; the
shards are seeded, so where one runs changes nothing), the runners' files sent on their part
branches. Reported to the manager before any judged hand: the CPU a hand
and in all, the peak memory a shard, the hands where S_pf and S part, the Rust strategy's
decisions and those the engine could not replay, both arms' problems, and each table's Δ.
**Stops** (for the manager) on: a decision the engine could not replay; a table where S_pf
loses to S by more than 3 SE. Fallbacks, the preflop search's counts and the off-tree shares
are not observable at the tables: compare.py and the bindings save no searcher counts (as for
option A's pilot); option A's E (the same build, file and agent) had no fallback, no preflop
fallback and an off-tree share of 0.033%. Never pooled with the judged run.

**Result** (7 Dec, `results/free/free_check.json`; 14 shards in four containers, every file
checked against its done record): **no stop.** No decision the engine could not replay at any
table; the largest loss is lags, -13.4 ± 7.6 (z -1.76), short of 3 SE. Δ_t: mixed +3.1 ± 3.5,
stations +0.2 ± 0.6, nits -4.7 ± 4.3, tags +13.4 ± 8.3, lags -13.4 ± 7.6, maniacs
+15.1 ± 11.0, fish247 -1.8 ± 1.6; pooled +1.7 ± 2.4 over 8,400 hands (a check, never judged).
The hands where the arms part: 8 to 28 a table of 1,200. CPU 7.7 core-hours in all, 3.3
core-seconds a hand over the seven tables; peaks above. The canary (`cn-maniacs`, played in
part 0's container) equals `fc-maniacs-0`'s first 60 hands list by list; its digest is
`CANARY.json`'s.

## Files and build

| | sha256 |
| --- | --- |
| lab_n.bps | `f9d4ea25...` (as `../PREREG_PF.md`) |
| lab_n.bps.leaf | `3948899e...` |
| lab_n.bps.pfleaf (seed 1,301,558, 3(a)'s command) | `c2a48c22...` |
| `search`, from main (engine source identical to 41eec61's) | `f3c483a4...`, option A's |
| Bindings | `cce5eba2...`, option A's |
| The comparison's Python sources (88 files) | `plan.json`, `tools`; identical at 41eec61 and main |

`setup_b.sh` builds and checks all of them in a container; `run_b.py verify` checks them again
before every step. Part 0's container uses option A's own files (`../pf/`, #216), which verify
checked on 7 Dec.

## Compute and cost

Measured in the free check: 3.3 core-seconds a hand over the seven tables (both arms; the
draft's 6.5 counted each arm's search in full), so the judged 420,000 hands take **about 385
core-hours**, about 25 hours of five 4-core containers with the memory budget above (77
core-hours a part). **$0**: no cloud machine, no GCP.

## Safeguards

1. Trade-offs: none new. Option B removes p4 (option A's per-table blind spot); p1, p2, p3, p5
   and p6 stay as `../PREREG_PF.md` lists them, for Kevin before S_pf is adopted.
2. Free check: above.
3. Coverage: the seven training tables play their own sizes, off S_pf's menu, and trigger the
   preflop search; the held-out tables are never played.
4. Independent review: not needed at $0 (the rule is for plans over $10 of cloud spend).

**Fixed** 7 Dec 2026, 22:55 UTC, after the free check was read and before any judged hand: the
seeds, the reading, the shards and the estimates above, in the commit that adds this line.

**Read** 9 Dec 2026, 05:29 UTC, at 91cc048 (all 700 shards merged and checked): **Pass**.
`results/README.md`.

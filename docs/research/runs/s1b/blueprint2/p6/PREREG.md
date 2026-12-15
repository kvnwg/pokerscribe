# Part 6: the representative's error at lab scale (pre-registration)

15 Dec 2026, the part 6 worker session of S1b's design B. `../INTERFACES.md`, section 3, part 6,
"Measurement for Kevin" (safeguard 1; review finding 7 of #242): with shared storage, a group's
leaf table is solved at one member, the one with the median stack-to-pot ratio, and read at every
member. Members differ in stacks behind within a band, so their all-in lines differ, and what
that costs in play is unknown until measured. This run measures it at lab scale, at $0 in the
part's container (4 cores, 15 GB), and the result goes to Kevin before design B's tables are
built at full scale. Nothing is promoted, tuned or certified on it.

Written and committed before any judged hand. The training, the table builds, the table report
and the timing pilot read no judged hand and run first.

## Files

| | |
| --- | --- |
| Spec | `spec.json` (sha256 `b7a5f8d3f3babee82c763d02e52fc3e8f94fb060d1801153a292f97e5fc6fe13`): the lab's spec (`../../../phase8b/s1a/lab_dense_spec.json`: six-lean, six players, 100bb, k10 tables, training seed 1, 4 threads, the dense layout, linear weighting from 7M, pruning from 140M) with `"share": "spr13"` (DESIGN.md 3.3's 13 bands) and `"dense": {}`: the trainer refuses the lab spec's snapshot mean (dropped on 2 Dec 2026, it failed BR6) and keeps the full average, as every lab file since |
| Training | `blueprint train --spec spec.json --dir RUN --until 64000000`, L1's first reading point (`../INTERFACES.md`, section 8). Four threads are not bit-reproducible, so the file is **B** by its sha256, recorded in `results/` before any table is built |
| k10 tables | `abstraction-build build --out /root/abstraction/k10 --buckets 10`; their checksums recorded |
| **R.leaf** | `search leaf --strategy B --tables k10 --lanes 16 --deals 20000 --threads 4 --seed 1302901`: the turn starts' tables, one per group, each solved at its median member (`MedianSpr`) |
| **E.leaf** | `leaf_rep build --strategy B --tables k10 --start turn --lanes 16 --deals 20000 --threads 4 --seed 1302901` (`engine/crates/search/examples/leaf_rep.rs`): one table per turn start, solved there (`every_member()`) |
| **R.pfleaf**, **E.pfleaf** | the same two with `--start flop`, seed 1302902, at the default 7 lanes (the preflop search's leaf choice is the opponent's) |
| **Rx.leaf**, **Rx.pfleaf** | `leaf_rep report --expand`: R's tables keyed by decision point, every member holding its group's table. Today's search reads tables by decision point (part 7 reads them by group and is not in yet), so the match plays R's values through these. Each is read back and checked against R, every member, bit for bit |
| Noise builds | `leaf_rep build` as E, seeds 1302903 (turn) and 1302904 (flop): the tables' own Monte Carlo noise, for scale beside the report |
| Binaries | `blueprint`, `search`, `abstraction-build`, the `leaf_rep` example and the bindings (`pip install ./engine/crates/py`, for `compare.py`), built from the commit that runs them; sha256 recorded in `results/` before the pilot |

Why these sizes: 16 lanes because the gate's settings pick the leaf strategies of both seats
(`SixSettings::gate()`, leaf choice both); 20,000 deals as the lab's earlier leaf builds
(`../../b_lab/PREREG.md`: 20,000 deals, 16 lanes; `../../preflop/PREREG.md`: the flop starts,
20,000 deals). R and E of a start use one seed, so the deals are the same and a group's table in
R is, bit for bit, E's table at its representative.

## The table report (fixed)

`leaf_rep report --strategy B --tables k10 --start S --rep R --every E --noise E' --expand Rx
--json results/report_S.json` for S turn and flop. It first checks the files: R is the plan by
group and E the plan at every member, of B, on the same deals; every group's table in R equals
E's table at its representative, bit for bit. A failed check stops the run before the pilot (the
build would not be what the plan says). Then, by start and by stack-to-pot band (spr13's 13
bands, a member's own band at its start: the number of edges h with 2 behind > h pot, behind
the smaller stack behind of the two seats, pot every chip in), over every cell and lane:

- the mean and the largest |E(member) - E(representative)|, over the members that are not their
  group's representative, in shares of the pot and in big blinds at the member's pot;
- the same for |E(member) - E'(member)|, the build's noise, over every member;
- the groups, the members, the group sizes and the worst member of each band.

Cells count alike, whatever their deals; this is a description of the tables, not of play.

## The match

Both arms are the same search agent with the gate's settings (`SixSettings::gate()`: the pots of
two searched after the flop, 400/300/1000 iterations, at least 32, leaf choice both; multiway pots
played by the blueprint) and the preflop search of pots of two at its defaults (`preflop=two`:
the trigger more than 1 big blind from every menu size, the opponent picking at the leaves), read
with S1b's read rules, memory-mapped. They differ only in the two table files:

- **R**: `search6:B?tables=k10&read=never-all-in+near-all-in&leaf=Rx.leaf&preflop=two&pf-leaf=Rx.pfleaf&map=1`
- **E**: `search6:B?tables=k10&read=never-all-in+near-all-in&leaf=E.leaf&preflop=two&pf-leaf=E.pfleaf&map=1`

`.leaf` (turn starts) is read by the flop search of a pot of two; `.pfleaf` (flop starts) by the
preflop search, which runs after another seat's raise off the menu leaves a pot of two.

**Measure**: `tools/compare.py R HANDS --base E --tables T --seed SEED --first-hand H --jobs 1
--save NAME.json` at each of the seven training tables (`TUNING_TABLES`: mixed, stations, nits,
tags, lags, maniacs, fish247; never the held-out ones), duplicate decks of six with the seats
rotated, every hand where the arms part replayed 6 times from where they part (compare.py's
defaults). The figure is **R minus E**, bb/100, "replayed 6 times", each deck one unit: the
representative's cost in play (negative: R loses to E). The decks are the same for both arms, so
the match is paired by deal.

**Shards**: each table's hands in shards of 600 hands (100 decks), shard k playing hands 600k to
600k + 599 of the table's seed, up to four at a time while the machine has 4 GB free
(`run_p6.py`; lab shards were killed by the memory limit with four at once). A killed shard is
played again from its start with the same command; a partial shard is discarded, never joined.
The order and overlap of shards change no result.

## Seeds

`s1b-bp2-p6-representative`, 1,302,901 to 1,302,920 (`../../../../seeds.json`):

| Seed | Use |
| --- | --- |
| 1,302,901 | the turn starts' tables, R and E |
| 1,302,902 | the flop starts' tables, R and E |
| 1,302,903, 1,302,904 | the noise builds at every member, turn and flop |
| 1,302,905 | the timing pilot, every table |
| 1,302,906 + i | **the judged match**, table i of `TUNING_TABLES` from 0 (mixed 906, stations 907, nits 908, tags 909, lags 910, maniacs 911, fish247 912) |
| 1,302,913 to 1,302,920 | held for reruns of a failed or killed run only |

## The length, from the timing pilot

**Pilot** (never pooled, never read as a result): R against E at each of the seven tables, 120
hands (20 decks), seed 1,302,905, one shard a table, four at a time. From it, c_t, table t's
CPU seconds a hand (its shard's CPU over 120 hands, the loading included, so the projection is
high), and the sd of a deck (pooled over the tables).

**N**, the hands a table, the same at every table: 60,000 if the seven tables project at most 10
container-hours at four shards at a time (sum of c_t times N, over 4 cores), else the largest
multiple of 600 within 10, at least 1,200. With it, the projected SE pooled and its MDE (3.34
SE). N goes into this file and the PR description before the first judged shard starts.

**The pilot stops the run** before any judged hand on a crash, a decision the engine could not
replay, or an illegal action by either arm (compare.py's problems "call with nothing to call",
"check facing a bet", "below the minimum bet or raise", "more than the stack"; its other flags,
such as "all in 100bb deep preflop", describe play and are reported). A large loss is not a
stop: here it would be the finding. `read_p6.py pilot` applies the rule and the stops.

### Set from the pilot (15 Dec 2026, before any judged hand)

- **The pilot** (`results/pilot/`, `pilot.json`): 840 hands, every shard exit 0, **no stop**:
  2,287 decisions of the base arm, none the engine could not replay, no illegal action by either
  arm. Flags of play: "all in 100bb deep preflop" 9 times, in both arms alike.
- **c_t**, CPU seconds a hand, the loading included: mixed 3.02, stations 1.49, nits 3.34, tags
  2.28, lags 0.98, maniacs 0.76, fish247 3.38 (15.25 summed). Peak 1.52 GB a shard.
- **N = 9,000 hands a table** (1,500 decks of six): 60,000 would project 63.5 container-hours;
  9,000 projects 9.53, and 9,600 would be over 10. 63,000 hands in all, in 105 shards of 600
  (15 a table, `t-<table>-000` to `t-<table>-014`, first hands 0, 600, ..., 8,400), on
  1,302,906 + i as above.
- **Projected SE and MDE: 0.00**, because the arms parted in none of the 840 pilot hands (every
  deck's difference 0). Two diagnostics outside the reading (`results/probe/`) show why:
  - `probe_arms.py` replays the pilot's first 36 hands at mixed and asks both arms at each of the
    base's 55 decisions. Their chances differ at 3, the three decisions of one hand in a pot
    of two (the largest change in one action's probability: 0.141 preflop in a re-raised pot, 0.014
    on the flop, 0.055 on the turn, which reads no table but follows the arms' different flop
    strategies), and the keyed draw fell on the same action each time. At the 52 others they are
    equal bit for bit, including every flop decision of a single-raised pot of two.
  - `equal_members.py`: R equals E bit for bit at 7,247 representatives and 7,452 other members
    of the 45,999 turn starts, and at 141 and 187 of the 1,701 flop starts. Every turn start at
    a stack-to-pot ratio above 6 is its group's only member (the table report), so a search
    that reaches only such starts (a single-raised pot checked or called down) reads the same
    tables in both arms.

  So the arms part only in hands whose search reaches a shared group, mostly re-raised pots and
  big flop bets, and then only when the draw falls between their chances. The judged hands give
  the SE. If too few hands part for an SE to mean much, the reading says so beside the line,
  with the hands and decks where the arms part.

## The reading (fixed; `read_p6.py`, read once when every shard is in)

- **x**, R minus E pooled over the seven tables (each deck of each table one unit), and x_t at
  each table, bb/100 ± one SE.
- **Against safeguard 1's line** (2 bb/100), in the form of the no-worse rule (CLAUDE.md, 29 Nov
  2026), pooled and at each table: **within 2 bb/100** if x - 2.5 SE > -2.0; **more than 2
  bb/100** if x + 2.5 SE < -2.0; otherwise **not resolved at this length**. A table's own line
  is reported beside, never the decision: the per-table SEs are wide by design.
- Reported beside: the raw and luck-adjusted differences, the hands and decks where the arms
  part, the decisions, both arms' problems, the CPU, and the table report by band.
- What follows is Kevin's (safeguard 1): the representative as it is, a finer rule for it, or
  tables at every member (the files are about 45,999 / groups times larger at the turn).

## Safeguards (CLAUDE.md, 1 Dec 2026)

**1. Trade-offs of this measurement**, each a way the figure can differ from full scale:

| | Trade-off | Cost, how measured |
| --- | --- | --- |
| t1 | Lab scale: 10 buckets, 64M iterations, one training run | unknown; the lab's standing caveat. The table report's differences against the noise builds show how much of the tables' difference is systematic |
| t2 | 20,000 deals a build: the tables carry Monte Carlo noise, and a member's table differs from its representative's by noise too | the noise builds (E against E'), reported beside the representative's differences |
| t3 | Multiway pots played by the blueprint in both arms (the gate's default), not the multiway search | none on what the tables feed: they are read only in pots of two; the arms part only through them |
| t4 | The length N from the pilot's rule, 10 container-hours | its SE and MDE, reported |
| t5 | One shared blueprint: the representative's error on another run or at full scale may differ | unknown; reported as a lab figure |

None of these saves money: every run is $0.

**2. Free check before paying.** Nothing here is paid.

**3. Coverage.** The seven training tables' bots, whose sizes are mostly off the menu, so the
preflop search (flop starts' tables) is exercised as well as the flop search (turn starts'
tables). The held-out tables never. No LBR6: the measurement asks what the representative costs
against the bots of the tables, as part 6 writes it.

**4. Independent review.** Not needed at $0.

## Order

1. The k10 tables and B's training; B's sha256 into `results/`.
2. The table builds (R and E at each start, the noise builds), then the report and the
   expansion; their sha256 into `results/`.
3. The binaries' sha256, the timing pilot, N into this file and the PR description.
4. The judged shards, then `read_p6.py`, `experiments.md`, and the figure in the PR description
   for Kevin.

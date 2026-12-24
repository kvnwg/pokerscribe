# Handover, 24 December 2026

**Where it stands: the plan and the bars are written. No check is built, no repair is tried, nothing has been measured.** The first
session's conversation passed the 150,000 token limit of its brief (about 228,000), mostly from tool lists and long source files. So it
stopped early. Nothing runs any more and $0 was spent. A fresh session goes on from here, on this branch.

## Done

- Seeds 1,317,281 to 1,317,340 are registered (`audit-search-next`).
- `PLAN.md`: the three checks, the kinds of spots with and without a reference, every bar, and the rule for keeping a repair.
- `lab.sh` makes the lab files. Its card tables took 34 seconds. The training was started twice and stopped both times (70 seconds on
  4 threads, about a minute on 3), and no file was kept or read. The rest of the script has not run.
- Speed: 9,700 to 12,300 iterations a second on 4 threads, so 24 million take about 40 minutes (E). Memory peaked at 7.5 GB, a
  checkpoint is 6.1 GB, a strategy file 1.0 GB.

## Next, in this order

1. Start `lab.sh` in the background with 3 threads, which leaves a core for building.
2. Build the checks (step 6.1): `search quality --agent NAME`, in a new module `engine/crates/search/src/quality/`.
3. Show that both known faults fail bar A, then open the results. Only then the repairs (`claude/search-next-2`).
4. `MATCH.md` and its `run.sh` (`claude/search-next-3`). It isn't started. Price it from a small pilot on the lab file.

## Decided for the checks, so it needn't be thought out again

- **Check A** takes the settings from the searcher's name and calls the same functions the searcher calls for a round (menu ladder, focus,
  keys, iterations). Ranges come from its own reader. About 6 hands a spot, each with its own solve when the solve depends on the hand.
  Every searcher gets the same spots, so differences are paired. Rivers of three come from a table of five stations, to sit beside the
  audit's 61.5, 12.6 and 3.6%.
- **Check B** and check A take the ranges from one function, so that the blind share can later be added in one place. The share is mixed in
  only when a round's ranges are used. The tracked range stays pure, which is what the audit measured.
- **The audit's programs** are on branch `claude/gifted-hypatia-gvgjrh`, in `docs/research/runs/audit_2026_12_23/programs/search_checks/`.
  Take the maths of `river_spots.rs` and `range_miss.rs`, but the bots from `engine/crates/arena/src/simbots.rs`.
- Useful places: names are read in `search/src/seat6.rs` (`miters`, `mturn`, `mfocus`, `mkeys`); ranges and rounds in `search/src/six.rs`
  (`round_ranges_for`, `multiway_reading`, `multi_plan_for`, `row_class`); limps in `blueprint/src/table_play.rs`
  (`mapped_action_prob_for_range`).

## Found while reading

- **Repairs 1 and 4 already have a switch** (`miters` and `mturn`). They need a judge and a reading, probably no new solver code.
- **Bar B may be out of reach for one fixed share.** In the audit's table, 20% blind keeps about 91% of the score among copies, but
  stations stay at -0.28 to -0.50 bits. 50% brings stations to about 0, but keeps only about 70% among copies. If that repeats, keep the
  bar and say so. One idea outside the brief: let the share grow when a player does things the file would rarely do.
- **`six-mwi` isn't in main yet** (#336 is open), so this branch contains its two commits.
- The tests were not run on this branch, apart from the seed registry's own check. It holds no code change of its own, only #336's.

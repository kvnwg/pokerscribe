# Search, made ready for the next base file: what was found

The plan and its bars are in `PLAN.md`, written before anything ran. $0, one free machine with 4 cores, lab files of `six-mwi`
with 10 card groups. Nothing here adopts a version. ± is one standard error.

## Step 6.1: one page that says whether a searcher is any good

`search quality --agent NAME` runs three checks on a searcher and prints one page (`engine/crates/search/src/quality/`).

### First, the known faults: both fail bar A

This was read before any other result (24 December, 02:27 UTC). 20 real rivers with three players, at a table of stations, the same
rivers for both. What the played move gives up, in % of the pot:

| Searcher | It gives up | The file on the same spots | Bar A |
| --- | --- | --- | --- |
| The one judged on 13 December: exact hands, no focus | 76.4 ± 15.5 | 7.4 ± 0.9 | **fails** |
| The repaired one, 4,096 iterations on the river | 14.2 ± 2.8 | 8.7 ± 1.8 | **fails** |

The audit's own program found 61.5 ± 17.4 and 12.6 ± 5.3 on another file. So the check sees what it has to see, and it wasn't
changed. (`results/faults-1.md`)

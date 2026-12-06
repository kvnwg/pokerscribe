# search6's caches: a memory probe (4 Dec 2026, $0)

Why L's arms grew in Phase 8b's leaf-load run C (`../judged_C/memory.log`). The probe runs C's
L command against S (`run.sh`: LBR6-wide-T, 100 deals, seed 1,301,632, 2 threads) twice, on a
build of 4add526 with `probe.diff`:

- each cache counts its entries and inserts, and `S6_CACHE` sets every cache's size (default
  1,024);
- every 200 solves, stderr gets a `MEMPROBE` line: the process's RSS and each cache's
  entries/inserts.

A keeps the default 1,024 entries; B keeps 8. `rss.log` samples both processes every 20 s (its
`rows` column stays 0: the deal rows are written at the end).

| | A (1,024) | B (8) |
| --- | --- | --- |
| RSS at the last `MEMPROBE` line | 1.72 GB (3,000 solves) | 0.88 GB (3,200 solves) |
| Seconds | 2,706 | 3,083 |
| Solves run | 3,017 | 3,315 |

The deal rows (`A.csv`, `B.csv`) are the same bit for bit, and so is every figure of the
reports but the clocks, the solve count and `stats.by_size`'s sums, which differ in the last
place (lbr6's README, "To do"). Over the 100 deals, A's caches received:

- two-player solves: 3,225 inserts (full at 1,024 from about deal 30);
- ranges: 468;
- multiway rounds: 116.

Between solves 1,000 and 3,000, A grew by 467 MB while its multiway cache went from 55 to 116
entries and its ranges from 168 to 468 (64 kB each). That gives about 7 MB a multiway entry.
RSS is noisy: B's swings between 0.75 and 1.1 GB with solves in flight.

A process of this command holds 0.52 GB before any entry (`RssAnon`, the file and leaf tables
read in). The conclusions are in the search crate's README, "To do".

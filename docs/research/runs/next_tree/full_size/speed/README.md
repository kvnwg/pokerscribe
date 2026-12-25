# How fast the new trees train (25 December 2026, $0)

Three trainings from nothing, 100 seconds each, on this container's 4 cores: today's tree (`mwi`), `wide` and `between`. 10 card groups, 128 hands a deal, the threads' own copies, all memory written first, a save after 42 seconds. Seed 1,318,292, never read for strength.

| | `mwi` | `wide` | `between` |
| --- | --- | --- | --- |
| Rounds in 100 seconds | 1,048,036 | 708,302 (0.68) | 787,369 (0.75) |
| Rounds a second in the reports after the save | 11,707 to 15,544 | 10,521 to 11,090 (**0.77** on average) | 12,031 to 13,360 (0.89) |
| Numbers written first | 6.10 GB | 9.15 GB | 8.68 GB |
| The most memory | 7.87 GB | 11.43 GB | 10.95 GB |

- **The first minute flatters no big tree:** its threads fill their own copies, and a bigger tree has more to fill. A training of hours is like the later reports.
- **Two things this can't show:** 62 threads, and 200 card groups, where the new trees are 1.38 times as big and not 1.5 times as here. So the job reads the speed in its first 12 minutes. The lab's trainings (40 minutes, 60 against 42 groups) will say more.

**Writing a saved state:** 1.92 GB into memory in 1.32 to 1.50 seconds before, 0.81 to 1.02 with the second thread. For 137 GB that is about 64 seconds instead of 96.

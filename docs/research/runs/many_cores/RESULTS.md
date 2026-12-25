# The speed test on 64 cores: results

**First run, 25 December 2026, 15 minutes, $0.27 (`many-cores-1`, commit `98f2d443`). The new way for threads to share the busiest rows does 224,000 to 266,000 rounds a second. The training needs 150,000 and was planned at 155,000. Today's way does 34,000 to 51,000.**
By the rules fixed beforehand (`PLAN.md`) the answer was still **don't train**: the count missed regrets. The count itself was at fault, shown at $0 (`PLAN.md`, "The first run, and why it runs again"), so the test runs once more, inside the same $1.50.

## Every leg of the first run

| Memory | Leg | Rounds a second | Nodes a second | Waits a round | Taken off its core |
| --- | --- | --- | --- | --- | --- |
| As it comes | **Today's way, 64 threads** (the stopped training's start) | **39,636** | 31 million | 4.04 | 8,041 |
| | The new way on the same numbers, right after | 236,280 | 231 million | 0.49 | 4,366 |
| | Today's way again | 40,507 | 41 million | 3.98 | 3,785 |
| As it comes | The new way from nothing | 242,568 | 233 million | 0.49 | 5,919 |
| Written first | The new way from nothing | 253,084 | 244 million | 0.48 | 7,631 |
| | A minute later | 226,558 | 242 million | 0.53 | 8,046 |
| | **The new way, 64 threads** | **223,902** | 243 million | 0.55 | 2,433 |
| | Today's way, 64 | 50,891 | 55 million | 4.01 | 2,095 |
| | **The new way, 62** | **225,317** | 245 million | 0.54 | 866 |
| | Today's way, 62 | 47,363 | 52 million | 3.98 | 932 |
| | The new way, 48 | 180,288 | 197 million | 0.40 | 465 |
| | Today's way, 48 | 120,441 | 132 million | 4.95 | 417 |
| | The new way, 32 | 124,801 | 137 million | 0.26 | 315 |
| | Today's way, 32 | 141,426 | 155 million | 3.33 | 231 |
| | Patient locks alone, 64 | 192,270 | 211 million | 4.89 | 2,242 |
| | Merging every 16 rounds, 64 | 192,103 | 210 million | 1.11 | 40,930 |
| | Merging every 8 | 165,065 | 181 million | 1.80 | 3,305 |
| | Every 64 again | 230,130 | 252 million | 0.56 | 2,807 |
| Written first, counted | The new way, 64 | 266,155 | 238 million | 0.46 | 2,705 |
| | The new way, 48 | 191,180 | 191 million | 0.36 | 233 |
| Written first | Today's way from nothing, 64 | 34,088 | 26 million | 3.85 | 7,339 |

98.9 GB of numbers. A Google c4a-highcpu-64 in Iowa, Spot, Linux 6.1.

## What it says

- **The training gets 62 threads that merge every 64 rounds, with its memory written first.** By the rules: 62 is within 3% of the best; merging every 16 rounds costs 17% and every 8 rounds 28%; a fresh start is 4% faster with the memory written first.
- **The cause was the jam** (the first guess in `PLAN.md`). In today's way 53% of the time goes into waiting for a lock and 35% into trying to take one. In the new way it is 0.4% and 5%, and the rest is work: walking the tree 61%, reading strategies 20%, merging the
  copies 5%. Today's way is nearly three times as fast on 32 threads as on 64.
- **Patient locks alone would have done** (192,000), and the copies add another 17%.
- **Not huge pages, and not a thread taken off its core with a lock in its hand** (the second and third guess). Today's way is as slow with its memory written first, and as slow on 62 threads as on 64. Huge pages came and went between the legs, and the speed didn't follow them.
- **Two hours at 225,000 rounds a second make 1.6 billion rounds** in place of the 1.1 billion planned.

## The count of the first run

| | Added by the threads | In the rows | Missing |
| --- | --- | --- | --- |
| Regret units (1/100 big blind) | -208,570,348,657,488 | -208,487,500,842,683 | -82,847,814,805 |
| Strategies | 2,207,523,575 | 2,207,523,575 | **0** |

Only regrets are missing, all of them below zero, and they are 0.04% of the units. That is what the end of a 32-bit number cuts off.

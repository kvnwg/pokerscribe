# The speed test on 64 cores: results

**Passed, 25 December 2026: train as planned.** The new way for threads to share the busiest rows does about 225,000 rounds a second on 64 cores, where the training needs 150,000 and was planned at 155,000. Today's way does 34,000 to 51,000. **Not one update is
missing.** Two runs, $0.27 each, of the $1.50 for both.

| | First run (`many-cores-1`, commit `98f2d443`) | Second run (`many-cores-2`, commit `639868f1`) |
| --- | --- | --- |
| Units a big blind in the test | 100 | **1**, nothing else changed |
| The new way, 64 threads, warm | 223,902 rounds a second | **229,212** |
| 62 threads | 225,317 | **224,610** |
| Regrets missing | 82,847,814,805 units | **0** of 2,064,394,395,876 |
| Strategies missing | 0 of 2,207,523,575 | **0** of 2,184,954,749 |
| Answer by the rules fixed beforehand | Don't train: an update was lost | **Train as planned** |

The first count was at fault: a stored regret ends at -2^31 units, and at 100 units a big blind it got there. One thread alone shows the same (`PLAN.md`, "The first run, and why it runs again"). The rules were the same for both runs.

**The training gets 62 threads that merge every 64 rounds, with the memory written first, at 230,000 rounds a second for its discounts** (`../trainer_hands/full_size/speed-test.json`, written by its own step).

## The second run, every leg

| Memory | Leg | Rounds a second | Nodes a second | Waits a round |
| --- | --- | --- | --- | --- |
| As it comes | Today's way, 64 threads | 42,019 | 33 million | 4.03 |
| | The new way on the same numbers, right after | 232,860 | 228 million | 0.50 |
| | Today's way again | 43,186 | 44 million | 3.97 |
| As it comes | The new way from nothing | 236,735 | 228 million | 0.50 |
| Written first | The new way from nothing | 252,987 | 244 million | 0.49 |
| | A minute later | 233,093 | 250 million | 0.53 |
| | **The new way, 64 threads** | **229,212** | 250 million | 0.55 |
| | Today's way, 64 | 36,881 | 40 million | 4.03 |
| | **The new way, 62** | **224,610** | 245 million | 0.53 |
| | Today's way, 62 | 38,532 | 42 million | 4.01 |
| | The new way, 48 | 179,591 | 197 million | 0.40 |
| | Today's way, 48 | 57,151 | 63 million | 4.18 |
| | The new way, 32 | 124,330 | 136 million | 0.26 |
| | Today's way, 32 | 139,538 | 153 million | 3.27 |
| | Patient locks alone, 64 | 264,404 | 290 million | 4.90 |
| | Merging every 16 rounds, 64 | 192,242 | 211 million | 1.10 |
| | Merging every 8 | 164,866 | 181 million | 1.78 |
| | Every 64 again | 228,263 | 251 million | 0.57 |
| Written first, counted | The new way, 64 | 263,182 | 236 million | 0.46 |
| | The new way, 48 | 188,886 | 189 million | 0.36 |
| Written first | Today's way from nothing, 64 | 44,456 | 36 million | 3.73 |

- **The new way repeats to within 3%** in every leg. What still queues doesn't: today's way on 48 threads did 120,000 in the first run and 57,000 in the second, and the patient locks alone 192,000 and 264,000.
- **Worth knowing for later:** the patient locks alone were faster than the copies this time, and they play from the newest numbers. But they still queue 4.9 times a round, and their speed isn't steady. The training takes the copies, as the rules say.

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

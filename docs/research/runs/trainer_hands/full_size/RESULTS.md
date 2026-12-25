# The bigger tree at full size: trained, and 0.64 ahead of R4 beside it (25 December 2026)

**The longest file, 1,438.5 million rounds, is +0.64 ± 0.14 bb/100 ahead of R4 in their direct match. It isn't behind, so its exam was launched at 08:22 UTC (`../../exam/next/`).** That isn't strength yet: both files sort cards the same way, and only the exam's strangers can show it. Nothing is adopted.

## The second start: two hours of training, four files (about $4.2 of $6.15)

| Rounds, millions | Hours of training | Beside R4, both seatings | It alone among five R4 | R4 alone among five of it | A doubling brought |
| --- | --- | --- | --- | --- | --- |
| 408.75 | 0.56 | +0.40 ± 0.14 | +0.43 ± 0.20 | -0.38 ± 0.20 | |
| 817.75 | 1.13 | +0.76 ± 0.14 | +0.82 ± 0.20 | -0.70 ± 0.20 | +0.36 ± 0.20 |
| 1,128.25 | 1.52 | +0.57 ± 0.14 | +0.94 ± 0.20 | -0.20 ± 0.20 | -0.41 ± 0.43 |
| **1,438.5** | **1.97** | **+0.64 ± 0.14** | +0.56 ± 0.20 | -0.71 ± 0.20 | +0.19 ± 0.56 |

- **After half an hour it was level with R4 or a bit ahead.** R4 needed 3.2 hours on the same kind of machine with the trainer of that time, and in a smaller tree.
- **After 818 million rounds no more gain can be seen here.** That may be the truth, or this match can't show it: R4 sorts cards as this file does. Whoever wants to buy more rounds has to answer that first (`LONGER.md`, being written).
- **Speed:** 227,144 rounds a second warm, 198,613 between the first two files with saving and matches. So the job set its last two lengths again from its clock, as built: 1,128 and 1,438.5 million instead of 1,227 and 1,636.
- **Memory** 110.8 GB at the most. The highest number is at 7.5% of the largest, none cut off.
- **Price:** the machine ran from 05:25 to 08:07 UTC, 2.7 hours at $1.56. No Spot stop. It ended by itself, but the computer that clears it away had run out of battery, so its disk stood 12 minutes longer until `cleanup`.
- **Kept in the bucket:** the four files, the last checkpoint (99 GB, about $2 a month) and all small results. The raw match results aren't in the repo yet.

# The first start stopped itself after 12 minutes: 64 cores do a quarter of the planned work ($0.84)

25 December 2026. **No file, no strength result.** The run ended by its own stop rule for speed (`PLAN.md`: at least 40,000 rounds a second at minute 12). The machine and its disk deleted themselves.

| | Rounds a second |
| --- | --- |
| Expected (from 4 threads and the smaller tree) | 155,000 |
| The rule's floor | 40,000 |
| **Measured, 64 cores** | **37,329** |

**It was slow from start to end, not only at the start.** One report every 2 minutes:

| Rounds so far | Rounds a second | Waits for another core, a round | Memory in use, highest | Of it in huge pages |
| --- | --- | --- | --- | --- |
| 4.4M | 36,338 | 4.2 | 15.0 GB | 0.57 GB |
| 8.7M | 36,410 | 4.2 | 17.7 GB | 0.57 GB |
| 13.2M | 37,124 | 4.2 | 19.5 GB | 0.69 GB |
| 17.7M | 37,345 | 4.2 | 20.7 GB | 0.83 GB |
| 22.2M | 37,338 | 4.2 | 21.6 GB | 0.96 GB |
| 26.4M | 37,302 | 4.2 | 22.3 GB | 1.09 GB |

## Why, as far as we know

Not proven yet. Only 64 real cores can prove it, so a short speed test comes before the next start.

1. **A jam at the first decisions (likely).** Every core passes the same few decisions before the flop about six times a round, each behind a simple spin lock. When one core lets go, all the waiting ones grab at once, so a handover takes longer the more of
   them wait, and a queue that has formed stays. On 24 December 32 cores made 80,442 rounds a second and 64 only 51,454, in the smaller tree. The same 64 cores later reached 138,782 there, with as many waits a round: the two speeds of a jam and of free flow.
2. **Huge pages never worked on the rented machine (measured; the reason is likely).** 103 GB were marked for them and 1 GB got them. Its Linux 6.1 splits a huge page that is read before it is written, and our trainer reads first. Our own test machines run a newer
   Linux that doesn't, so nobody saw it. There huge pages make one thread 1.4 times as fast.
3. **It isn't memory that is touched for the first time**, the guess of 24 December (`../../fast_trainer/full_size/RESULTS.md`): the memory grew four times more slowly at the end than at the start, and the speed stayed.

## What it means

- **The estimate was wrong in one place:** from 4 threads to 64 cores. The plan called it an estimate, the review asked for a stop, and the stop kept the loss at $0.84.
- **At this speed the training isn't worth its price.** In 120 minutes it would get a quarter of its rounds.
- **If the repair works, every later training gets cheaper too**, four times or more.

Two tries before it had created no machine and cost nothing: once the launching computer went offline during the upload, and once Google refused the disk (520 GB, and the project may have 500). The kit says 500 now, and the launch check reads that limit.

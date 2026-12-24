# The exam passed its own trial (24 December 2026, $1.00)

**Answer: yes, by the rule written beforehand.** The good files failed nothing, the better one was found better, and all four bad
versions were refused. `prepare.py result` says: "everything is as it must be". The ledger lines are in
`docs/research/exam_ledger.csv`. The raw files (5.8 MB) are kept with the run.

| Row | What had to happen | What happened |
| --- | --- | --- |
| `r-plus` | Fails nothing | Failed nothing |
| `m2048` | Fails nothing | Failed nothing |
| `r4` | Fails nothing, and the rule says adopt | Failed nothing. The rule says adopt |
| `l4096` | Fails no limit at the tables | Failed nothing, its attackers included |
| `likeliest` (bad) | Refused by BR6 and fcpa6 | BR6 +242.8 ± 1.0 (limit 5), fcpa6 +41.7 ± 8.5 (limit 10) |
| `cut` (bad) | Refused by BR6 | BR6 **+5.93 ± 0.67**: over the limit of 5, but not by much. fcpa6 won +4.7 ± 1.6 more, under its limit of 10 |
| `thinker` (bad) | Refused by the strangers' own limit | -10.62 ± 0.68 against the stranger, while it won +7.27 ± 0.48 over all strong files |
| `big-pot` (bad) | Refused by the limit among strong files | -5.85 ± 0.88 |
| `twin` | Exactly 0 | Exactly 0 at every table |
| The known reading | The same to the last digit | The same |

**The exam is in force from now on, and still adopts nobody.** Two full-size strangers must sit in it first. That is why its page says "ready to adopt, strangers missing".

## What it read about our own files

Measured, bb/100 more than R+ in the same seat on the same cards, both tests together. The trial decides nothing about them.

| | `m2048` | `r4` | `l4096` |
| --- | --- | --- | --- |
| What it is | Today's tree, 2,048M iterations | Today's tree, 4,096M | Route L's tree with limps, 4,096M |
| Strong files | +0.87 ± 0.10 | +1.23 ± 0.11 | **+1.78 ± 0.14** |
| The stranger alone | +0.66 ± 0.17 | +0.96 ± 0.19 | **+1.67 ± 0.24** |
| `formula` | +0.36 ± 0.15 | +0.67 ± 0.17 | +5.57 ± 0.23 |
| `amateur` | +1.30 ± 0.17 | +2.32 ± 0.20 | +5.88 ± 0.29 |
| `learned` (from recorded hands) | **-0.49 ± 0.17** | **-0.65 ± 0.20** | +1.33 ± 0.27 |
| All weak tables | +0.39 ± 0.09 | +0.78 ± 0.11 | **+4.26 ± 0.15** |
| fcpa6 | -0.33 ± 2.28 | -1.27 ± 2.55 | +0.42 ± 3.01 |
| wide-T | -1.7 ± 6.0 | +10.5 ± 3.5 | -14.8 ± 9.2 |
| BR6 | -0.64 ± 0.62 | -0.36 ± 0.62 | not asked: another tree |

- **The tree with limps is ahead of today's at full size.** Both files had 4,096M iterations and 200 card groups. Until now that was only
  known from lab files with 10 groups. It's the best sign so far for training the bigger tree (step 4.3).
- **Longer training of today's tree wins among strong files and loses a little at the tables learned from real hands.** R4 and M2048 are both
  behind R+ there, by 0.5 to 0.65.
- **L4096's attackers aren't settled.** On 17 December fcpa6 won +9.27 ± 3.38 more from it than from R+, now +0.42 ± 3.01. The two readings
  together say about +4.3 ± 2.2 (worked out here), under the limit of 10. A real exam reads it again on fresh deals.
- **R4 and wide-T:** +10.5 ± 3.5 here, +0.8 ± 3.5 in its formal test of 23 December. Under the limit of 20 both times.

## What to keep in mind

- **BR6 only just saw `cut`.** It trains on 600M iterations. A hole somewhat smaller than `cut`'s would pass. That is written in the plan's
  trade-offs, and this is its first measured size.
- The stranger here is a lab file with 10 card groups. The two full-size ones are being made: the outside bot (#342) and one of our own.
- Weak players are models, not people.

## The run

One rented 64-core machine, 39 minutes, no restart, **$1.00** of the $4.00 allowed. The plan expected $1.65. The machine is gone. The
stranger, the small file and the two spoiled copies of R+ stay in the bucket, with their checksums in
`results/exam-prepared.json`: every later exam asks for these same files. Judging seeds 1,316,701 to 1,316,703 are used up.

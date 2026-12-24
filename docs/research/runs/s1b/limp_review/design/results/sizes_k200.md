# Full-scale (k200) size of every arm, counted 23 Dec 2026, $0

Trees of the remedies screen (#302, commit 686de763): `blueprint size --players 6 --stack 100 --menu MENU
--limp RULE --buckets 200`, the menus and rules from `remedies_screen/specs/ARM_1.json`. S and M repeat
Route L's published counts (`../../../blueprint2/crossover/results/size_k200.jsonl`) to the slot.
Two-player turn starts (one leaf table each for search) by `turn_starts.rs`, which gives the two known
counts, 45,999 for S (Mark 3's build) and 120,922 for M (PLAN.md, section 4).

| Arm | Slots | Times S | Times M | Uniform nodes an iteration | Dense, training | Export peak * | Strategy file | Two-player turn starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 2.94B | 1.00 | 0.40 | 144.0 | 35.5 GB | 52 GB | 5.9 GB | 45,999 |
| SW | 3.27B | 1.11 | 0.45 | 145.8 | 39.4 GB | 58 GB | 6.5 GB | 54,829 |
| L2 | 3.09B | 1.05 | 0.42 | 149.0 | 37.3 GB | 55 GB | 6.2 GB | 49,969 |
| L2W | 3.46B | 1.18 | 0.47 | 151.0 | 41.7 GB | 61 GB | 6.9 GB | 59,699 |
| MI | 5.96B | 2.03 | 0.81 | 184.8 | 71.8 GB | 106 GB | 11.9 GB | 96,127 |
| M | 7.33B | 2.49 | 1.00 | 188.0 | 88.4 GB | 130 GB | 14.7 GB | 120,922 |
| MWI | 8.25B | 2.81 | 1.13 | 187.7 | 99.5 GB | 146 GB | 16.5 GB | 118,590 |
| MW | 10.18B | 3.46 | 1.39 | 191.5 | 122.8 GB | 181 GB | 20.4 GB | 153,592 |

\* Dense array, file and weights at once: Route L's 130 GB over its 88.4 GB, the same ratio for every arm.
A c4a-highcpu-64 has 128 GB, a c4a-highmem-64 512 GB.

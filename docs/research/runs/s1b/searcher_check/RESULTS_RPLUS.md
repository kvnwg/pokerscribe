# The searcher check, way (B): strength on R+ (result, 23 Dec 2026)

**Outcome, in the reader's words: "S_off gains; it goes forward only once LBR6 (wide-t and fcpa6) on S_off is
read".** Its next step is the exploiters' run, on the file S1b would use. Nothing is promoted, and S_off is
not yet named as S1b's candidate C.

Run `s1b-sc-rplus`, config `strength-rplus.json`, rule and arms in `PLAN.md`. Read once by the registered reader
(`prepare.py result strength-rplus`). bb/100, ± one standard error, 95% interval in brackets. R+ is Mark 3's
1,024M blueprint. S_off searches two-player pots only. S_fix adds the lab's multiway fix. The judged S is the
searcher of 13 Dec, whose multiway setting was later found defective.

## Winnings at the seven bot tables

35,000 deals, 5,000 a table, on the judged run's decks.

| Difference | Value | z |
| --- | --- | --- |
| **S_off minus R+** | **+4.82 ± 0.75** (3.4 to 6.3) | +6.4 |
| S_off minus B0 | -9.81 ± 1.29 | -7.6 |
| R+ minus B0 | -14.63 ± 1.13 | -12.9 |
| Judged S minus R+ | +8.72 ± 1.23 | +7.1 |
| S_off minus judged S | -3.90 ± 1.07 | -3.6 |

| Table | S_off minus R+ |
| --- | --- |
| mixed | +2.31 ± 2.27 |
| stations | -0.22 ± 2.01 |
| nits | +7.65 ± 1.62 |
| tags | +6.13 ± 1.42 |
| lags | +5.38 ± 1.98 |
| fish247 | +2.83 ± 1.35 |
| **maniacs** | **+9.67 ± 2.79** (4.2 to 15.1) |

**Maniacs against B0:** S_off -15.89 ± 4.42, R+ -25.56 ± 3.86. No rule reads this table.

## General strength: one seat among five R+

24,000 deals, every arm on the same deals.

| Difference | Value | z |
| --- | --- | --- |
| **S_off minus R+** | **+8.04 ± 2.00** (4.1 to 12.0) | +4.0 |
| S_fix minus R+ | +10.36 ± 2.18 (6.1 to 14.6) | +4.8 |
| S_fix minus S_off | +2.32 ± 1.02 (0.3 to 4.3) | +2.3 |

S_fix searched 45.4 decisions in pots of three or more per 1,000 hands. The lab's V128 game had 108.

## Robustness

**Not read.** No exploiter plays in this run.

## What the rule says

1. **Setting: S_off.** S_fix needed z of at least 2.5 over both R+ and S_off. It has the first, not the second
   (+2.3). A near miss is a miss, so the simpler setting stays.
2. **Gain: yes.** S_off's z is over 2.5 in the arena, and at the tables too.
3. **Exploiters: not read yet**, so step 4 (forward) can't be answered.

## What it means, and what it doesn't

- Two-player search adds to a fully trained Mark 3 blueprint, both against the bots and among copies.
- **S_off is still well behind B0 at these tables.** That is close to the plan's guess of -10, and far from S1b's
  bar of +1.5. This result does not open S1b's launch.
- The judged S won 3.90 more than S_off from the bots, with the defective setting. That is winnings from bots only:
  the judged S was not in this arena. It must still not be launched (`PLAN.md`).
- **Caution: the arena's five other seats are copies of R+.** A win there isn't proof of strength against strong
  files with other card tables. A free lab test of exactly that is running on 23 Dec; its result comes separately.
- The size of the gain on the 4,096M file is not known from this run (`PLAN.md`, "What a gain on R+ says").

## Checks

- Shards: 1,377 of 1,377, none failed. Conditions not whole: none.
- Replays of the judged S: 14 of 14 the same, so its rows and B0's can be used deck by deck.
- The manager read the three arena figures again from the raw rows, with separate code: the same.

## Decision speed

Reported, never a bar. The reference cloud machine, 1,699 decisions an arm. No fallbacks and no deadline violations;
no deadline was set.

| Arm | p50 | p95 | p99 | Worst |
| --- | --- | --- | --- | --- |
| S_off | 0.19 s | 11.3 s | 34.4 s | 48.5 s |
| S_fix | 0.29 s | 11.0 s | 34.7 s | 48.2 s |
| S_fix, pots of three or more only | 2.2 s | | | 5.0 s |

## Cost

**About $8.0 of the $15 cap** (the plan's central figure was $8.12). The tool's meter said $7.59 at the run's end,
07:12 to 10:26 UTC, with one Spot stop that restarted by itself after about 2 minutes. The disk until clean-up at
15:32 UTC added about $0.45. The machine and its disk are deleted; the bucket is kept.

## Where the files are, and what is next

- **The raw results and `read.json`** are in `results_rplus.tar.xz` here (3,733 files, 1.9 MB, sha256
  `465fb3299ad18f7c4feb5acba280fd4b086c051f0e21d62003fdb59551de19c8`). Unpack it and run
  `prepare.py result strength-rplus FOLDER/rplus`: it prints the figures above again. It holds every file of the
  run's download except the compiled engine.
- **The plan's next two runs are not launched**: R4's leaf tables, then the exploiters. They wait for Kevin's
  decision about the base file, and each needs its own cap.

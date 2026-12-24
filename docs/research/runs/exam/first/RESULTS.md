# The first real exam: R4 is the new base, L4096 is refused (24 December 2026, $1.94)

**Answer, by the rule in `PLAN.md`: the new base is R4.** It clearly beats R+ among strong files and at the weak tables, in both tests, and
fails nothing. It is the first file the exam adopts. **L4096 is refused**: the attacker fcpa6 wins too much from it.

Measured, bb/100 more than R+ in the same seat on the same cards, both tests together, one standard error after the ±:

| | R4 | L4096 |
| --- | --- | --- |
| What it is | Today's tree, 4,096M iterations | Route L's tree with limps from every seat, 4,096M |
| **Strong files, all four** | **+1.11 ± 0.11** (tests: +1.26, +0.95) | +0.85 ± 0.13 (+0.81, +0.89) |
| R+ itself | +1.42 ± 0.20 | +1.38 ± 0.24 |
| The small stranger | +1.02 ± 0.19 | +1.66 ± 0.24 |
| The outside bot | +0.84 ± 0.25 | **-0.57 ± 0.32** |
| Our own second stranger | +1.15 ± 0.20 | +0.95 ± 0.24 |
| The three strangers alone | +1.00 ± 0.12 | +0.68 ± 0.16 |
| **Weak tables, all three** | +0.75 ± 0.11 (+0.81, +0.70) | **+4.09 ± 0.15** (+4.22, +3.95) |
| `formula` | +0.37 ± 0.17 | +5.35 ± 0.23 |
| `amateur` | +2.40 ± 0.20 | +5.96 ± 0.29 |
| `learned` (from recorded hands) | **-0.51 ± 0.20** | +0.96 ± 0.27 |
| One strong file among five of it (less is better) | -1.00 ± 0.11 | -1.58 ± 0.14 |
| fcpa6 wins more (limit 10, error included) | -2.58 ± 2.50 | **+8.04 ± 1.51: over the limit** |
| wide-T wins more (limit 20, error included) | +3.54 ± 4.97 | -8.54 ± 9.27 |
| BR6 wins more (limit 5) | -0.35 ± 0.62 | Not comparable, another tree |
| The seven old tables (reported) | +2.11 ± 0.20 | +6.28 ± 0.26 |

L4096 minus R4 on the same cards: **-0.25 ± 0.12** among strong files, **+3.33 ± 0.15** at the weak tables.

## What it means

- **R4 is "today's best" in every exam from now on.** R+ stays the fixed file that the attackers' limits are read against.
- **R4 isn't unbeatable.** The outside bot is still ahead of it (1.41 ± 0.15 in the match of the same day). And at the tables learned from
  recorded hands it is a little behind R+, for the second time (-0.65 ± 0.20 in the trial).
- **Limps from every seat pay against weaker players, not against strong ones.** The trial had L4096 0.55 ahead of R4 among strong files, but only
  two of them sat there. With four it is 0.25 behind. Against the outside bot it is about 1.4 behind R4.
- **fcpa6 stopped L4096, and not by much.** The exam adds 2.06 errors to the figure: 11.1 against a limit of 10. It is the third reading of
  the same thing: +9.27 ± 3.38 on 17 December, +0.42 ± 3.01 in the trial, +8.04 ± 1.51 now. There is no second try on other seeds (`PLAN.md`).
- **The lab had seen this coming.** There fcpa6 won 6.4 ± 1.1 more from Route L's tree than from today's, and nothing more from the bigger
  tree with two extra raises (0.0 ± 1.1). That is the main reason to train that one (`../../big_tree/PLAN.md`, in review).
- **BR6 in L4096's own tree finds nothing**: -1.15 ± 0.43, as R+'s -1.28 ± 0.44 in its own. BR6 only knows the bets of the tree. So the hole is
  probably in bets that Route L's tree doesn't have. That is a reading, not a test.

## Can the exam be trusted?

Yes. The four known bad versions were each refused by the check that is there for them:

| Bad version | Refused by | Figure | Limit |
| --- | --- | --- | --- |
| `likeliest` | BR6, and fcpa6 | +243.8 ± 1.0 | 5 |
| `cut` | BR6, only just again | +5.55 ± 0.67 | 5 |
| `thinker` | The strangers' limit. Among copies of R+ it won 25.15 ± 0.69 | -9.58 ± 0.69 | -0.75 |
| `big-pot` | The limit among strong files | -7.11 ± 0.88 | -3 |

A second copy of R+ read exactly 0 everywhere, and the known reading came out the same to the last digit. The outside bot decided 156.8 million times,
and no answer was unusable. (The page below says that none came without a stored answer. That isn't shown: its answers name their source as
"blueprint" even when its file holds nothing for the situation. Found the same day, `../../outside_bot/AS_BASE.md`, being written. No score changes.)

## B0 beside it: our old rule engine still beats weak players better

B0 in the same seat on the same cards, 600,000 hands a kind, both tests together. $0, 1.7 core hours, no illegal move. It decides nothing.

| | R4 | L4096 | B0 | R4 minus B0 | L4096 minus B0 |
| --- | --- | --- | --- | --- | --- |
| `formula` | +24.2 ± 1.0 | +29.2 ± 1.1 | +30.3 ± 1.1 | **-6.2 ± 1.2** | -1.1 ± 1.2 |
| `amateur` | +12.8 ± 1.3 | +16.6 ± 1.4 | +21.8 ± 1.4 | **-9.0 ± 1.5** | **-5.2 ± 1.5** |
| `learned` | +34.1 ± 1.3 | +34.9 ± 1.3 | +37.8 ± 1.2 | **-3.7 ± 1.4** | **-2.9 ± 1.4** |
| All three | | | | **-6.3 ± 0.8** | **-3.1 ± 0.8** |

So R4 is the best base we have, and **nobody may say that it beats weak players well**: B0 wins 6 bb/100 more from them. It is the gap that the
council was meant to close (+13.7 at these kinds of tables in the lab, but it can't be used before somebody who fakes weakness can no longer beat it).

## The files

`results/raw.tar.xz` holds all 148 small result files, every session of every table (sha256 `5734b04d...`), `results/b0.tar.xz` B0's, `results/reading.txt` the page
that the exam's own program prints from both. It was printed again from these files, with the same result.

## The run

One rented c4a-highcpu-64 on Spot, never stopped. 06:14 to 07:31 UTC, **$1.94** of the $4.00 allowed. The plan expected $1.80. The page was there
after an hour, and BR6 in L4096's own tree took the rest. Launched from main `434a1c2c` with our second stranger's `file.json` beside it, as `LAUNCH.md` says.
Judging seeds 1,316,710 to 1,316,712 are used up. Nothing is left running. The ledger lines are in `docs/research/exam_ledger.csv`.

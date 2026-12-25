# The outside exam: the outside bot's file with our safer council passes, R4 with search on the river doesn't (24 December 2026, $2.95)

**Answer, by the rule in `PLAN.md`: the bot is the outside bot's file (B) with our safer council on top.** It clearly beats R4 among strong files and at the weak tables, in both tests, and fails nothing. **R4 with search on the river is not adopted:** it breaks no limit, but
it has no clear win. **Nothing is switched before the owner says yes.** He was asked on 24 December, 22:07 UTC.

Measured, bb/100 more than R4 in the same seat on the same cards, both tests together, one standard error after the ±:

| | B with the council | R4 with river search | B alone (only measured) |
| --- | --- | --- | --- |
| **Strong files, all that sat there** | **+0.85 ± 0.15** (tests: +1.00, +0.69) | +1.01 ± 0.20 (+1.05, +0.96) | +0.79 ± 0.13 |
| R4 itself | +1.55 ± 0.25 | +3.34 ± 0.40 | +1.49 ± 0.22 |
| The small stranger | -0.03 ± 0.28 | **-1.74 ± 0.39** | -0.09 ± 0.22 |
| Our own second stranger | +1.02 ± 0.24 | +0.82 ± 0.39 | +0.95 ± 0.22 |
| The outside bot | Can't sit: it is the version itself | +1.61 ± 0.38 | |
| The strangers alone | **+0.85 ± 0.15** | +0.23 ± 0.22 | +0.79 ± 0.13 |
| **Weak tables, all three** | **+9.57 ± 0.32** (+9.94, +9.20) | +0.28 ± 0.22 (+0.12, +0.44) | -0.55 ± 0.11 |
| `formula` | +11.37 ± 0.51 | +0.32 ± 0.32 | +0.32 ± 0.19 |
| `amateur` | +10.67 ± 0.64 | -0.29 ± 0.38 | -0.50 ± 0.23 |
| `learned` (from recorded hands) | +6.66 ± 0.51 | +0.81 ± 0.42 | **-1.45 ± 0.11** |
| One strong file among five of it (less is better) | -1.52 ± 0.24 | -0.95 ± 0.49 | -1.21 ± 0.13 |
| fcpa6 wins more than from R+ (limit 10, error included) | +0.03 ± 2.72 | -19.07 ± 3.23 | The same as with the council |
| wide-T wins more than from R+ (limit 20, error included) | -125.9 ± 33.2 | -63.7 ± 13.0 | The same as with the council |
| The seven old tables (reported) | +17.73 ± 0.60 | +0.52 ± 0.75 | +3.17 ± 0.30 |

Every limit is read against R+ too, and holds there as well.

## What it means

- **The council brings the whole gain at weak tables.** On the same cards it adds +10.11 ± 0.31 to B there, and changes nothing among strong files (+0.06 ± 0.07). It is the largest gain any version has made in this project.
- **The outside file brings the gain among strong files.** Alone it is a little worse than R4 at weak tables, and 1.45 worse at the players learned from recorded hands. So B alone isn't the bot, and nobody asked about it.
- **R4's search works among its own kind and not among strangers.** Against five of R4 it wins 3.34, against five of the small stranger it loses 1.74. That is what the truth test of the same day would expect: the search guesses the others' hands as if they played R4's
  file (`../../search_next/river/truth/RESULTS.md`). On paper its river had 2.55 ± 0.29 to repair.
- **Nothing changes for our own files.** New ones are trained and compared as before, with R4, and B stays one of the strangers for them.

## What this exam can't see, and the owner should know

- **B is public.** Anybody can download it and practise against it. We can't train it further, and BR6 can't look for holes in it.
- **No bot of somebody else sat here** against B with the council, because the only one we have is B itself. All its strong files are ours, from one trainer, with one betting tree.
- **Somebody who has our whole bot and fakes weakness didn't sit here.** In the lab such a player wins 1.3 ± 1.1 more over a session from five of it than from five of B alone (`../../outside_bot/council_on_b/FAKER.md`); on our lab file it was 1.6 ± 0.9. Five were allowed.
- **"Passed the attackers" is a sentence about B, not about the council:** the attackers are strangers to it in every hand, so it nearly always plays the file underneath. The owner launched the exam knowing this.
- **B's file has 28.3 GB.** It doesn't fit on the owner's Mac today.

## Can the exam be trusted?

Yes. The four known bad versions were each refused by the check that is there for them:

| Bad version | Refused by | Figure | Limit |
| --- | --- | --- | --- |
| `likeliest` | BR6, and fcpa6 | +253.7 ± 1.0 | 5 |
| `cut` | BR6 | +6.82 ± 0.70 | 5 |
| `thinker` | The strangers' limit. Among copies of R+ it won 24.56 ± 0.69 | -9.69 ± 0.68 | -0.75 |
| `big-pot` | The limit among strong files | -6.64 ± 0.86 | -3 |

A second copy of R+ read exactly 0 everywhere, and the known reading came out the same to the last digit.

**The chances written down before:** 19 in 20 for B with the council, about 1 in 4 for R4 with search. The free tests had expected +10.6 ± 0.8 at the weak tables, and got +9.57.

## B0 beside it: our old rule engine no longer leads

B0 in the same seat on the same cards, 600,000 hands a kind, both tests together. $0, on a free container, no illegal move. It decides nothing.

| | B with the council | B0 | Minus B0 | R4 with search minus B0 |
| --- | --- | --- | --- | --- |
| `formula` | +38.1 ± 1.1 | +30.7 ± 1.1 | **+7.4 ± 1.2** | -3.5 ± 1.2 |
| `amateur` | +21.7 ± 1.3 | +23.3 ± 1.5 | -1.6 ± 1.5 | -12.9 ± 1.5 |
| `learned` | +40.3 ± 1.2 | +36.1 ± 1.3 | **+4.2 ± 1.3** | -3.0 ± 1.5 |

In the first exam B0 won 6.3 ± 0.8 more than R4 at these tables. That gap is closed: ahead at two kinds, level at the third. By the exam's own rule the words "it beats weak players" still need a clear lead at all three, so they aren't used.

## The files

`results/raw.tar.xz` holds all 180 small result files, every session of every table (sha256 `45923fc6...`), `results/b0.tar.xz` B0's, `results/reading.txt` the page that the exam's own program prints from both, `results/exam-outside.json` the config. The page was
printed on the Mac from the downloaded files and again on another machine from these, with the same result. The ledger lines are in `docs/research/exam_ledger.csv`.

## The run

One rented c4a-highcpu-64 on Spot, never stopped. 19:59 to 21:56 UTC, **$2.95** of the $5.00 allowed. The plan expected $3.25 and 2 hours 8 minutes. Launched from main `c366ebab0` with the owner's word of 24 December, 19:30 UTC. Judging seeds 1,316,719 to 1,316,721 are used
up. The machine and its disk are gone.

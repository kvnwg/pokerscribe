# Going on: four more hours of the same training (for the owner's decision; nothing is launched)

**In plain words.** Our new file practises for two hours. This lets the same file practise for four hours more, from exactly where it stopped, so nothing already paid for is lost. **It costs about $8.70, and never more than $9.95.** It should make the
file **about 0.35 bb/100 better against strong players (0.2 to 0.5)**, about a third of what our last step up brought. **What can go wrong:** the gain is so small that an exam could probably not prove it over the file we already have, so we could pay and
still not be allowed to switch. And more practice doesn't mend everything: at the outside bot's own table the file would stay behind. **My advice: decide after the first file's exam.** If the first file just misses there because of the strong
players, these $8.70 are the best next money. If it passes, or fails for another reason, something else probably is.

| If the first file's exam says | Then going on |
| --- | --- |
| **Just missed among strong files** (truly 0.5 behind R4, for example) | **Worth it.** The chance to be adopted goes from about 0.31 to about 0.95. From 0.75 behind it goes from 0.01 to about 0.55 |
| Adopted | A better file, but probably without proof: the chance that an exam shows +0.35 twice over the first file is about 0.15 (0.01 at +0.2, 0.55 at +0.5) |
| Refused by an attacker, or no win at the weak tables | Not worth it. More training doesn't aim at either |

The chances are the next exam's own (`../../exam/next/PLAN.md`, "The chances"), read off between its rows, and for a second exam its errors: 0.16 on the strong files in each of two tests. Everything on this page that says "expected" is an estimate.

**What is ready:** the job, its config, the launch steps and their tests, a dry run on the real engine under the real cloud supervisor (`longer/dry_run/README.md`), and a lab answer to the two open questions (`longer/README.md`).
**What is missing:** the first run's own numbers, one command (`longer/LAUNCH.md`, step 0), and the review by a fresh session that a plan over $10 with its exam needs.

## 1. Is there room for the numbers? Yes, in another unit

Regrets are whole numbers with a largest value. At today's 100 units a big blind that is 21.5 million big blinds. **The run goes on at 25 units, so the largest value is four times as high.** The floor stays at 3.1 million big blinds below zero.

| The largest regret when the first run ends (`result` prints it) | When this run ends, in the old unit | **In the new unit** | In the new unit, if it grew in a straight line |
| --- | --- | --- | --- |
| 21% of the most it can be | 40% | **10%** | 16% |
| 32% | 61% | **15%** | 24% |
| 42% | 80% | **20%** | 31% |

Expected: 1.5 times as high for each doubling, as measured in `../../fast_trainer/full_size/ceiling/`. That page asks for a test of the smaller unit first once a run could pass half of the top. The test is the lab's first question below.

- **How it is done:** the engine reads the first run's checkpoint only if it stands at exactly the round and the settings that the config names. Then it turns every regret into the new unit once, rounded to the nearest. Later starts find the new unit and
  change nothing (`goes_on_from`, `engine/crates/blueprint/README.md`).
- **Nothing else changes:** the same seed, tree, 200 card groups, 128 hands a deal, 62 threads, floor. The strategy's own sums are floating-point numbers and have room anyway.
- **If the first run already cut numbers off at the top**, `prepare.py numbers` says `ASK THE OWNER FIRST`: going on doesn't mend those.

## 2. Is going on as good as planning it that long?

**In the toy game, yes** (`longer/README.md`, 16 seeds a way, measured): a training that went on after a third of its length ended as close to perfect play as one planned for all of it (0.0003 ± 0.0002 closer), at a quarter of the units too.
Discounts that start again for a while change nothing; discounts that run on for long make it worse.

**In the lab (real cards, three players): not read yet.** Six trainings are running. The rule for reading them was written first and is in `longer/README.md`. Until it is read, this page isn't finished.

## 3. Copies or patient locks? Copies

**My word: the copies stay, merged every 64 rounds.**

- **Speed is what the money buys, and the copies are steady.** On the 64 cores they did 224,000 to 230,000 rounds a second in every warm stretch. Patient locks alone did 192,000 once and 264,000 once, and nobody knows why. Over four hours that
  gap is worth 0.1 bb/100 either way, and a jam like the first start's (37,000) would cost the run.
- **The lag fades with length.** A thread's copies lack up to 4,000 rounds of the others' work. What that costs falls with the number of times the busiest rows have changed (`../../many_cores/README.md`): this run adds about 800,000 changes to the first
  one's 400,000. Expected cost: under 0.01.
- **Patient locks have never been timed from a start on a loaded checkpoint.** The kit would be testing them with the owner's money.

**The rule for a run that merely gets slower: it loses rounds, never money.** Each file's length is fixed from the clock of the stretch before it, so 80 minutes stay 80 minutes. A stretch that takes a quarter more than its time is told to save, and its file is
written right there. Under **110,000 rounds a second**, half of the first run's speed, at the start or over a whole stretch, the run ends by itself. Why half: at half the speed the four hours still bring two thirds of the gain, below that the price of the rest
isn't worth it.

## 4. Length and price

**240 minutes of training, three files after 80, 160 and 240 minutes, about 333 minutes in all, $8.66. Cap $9.95.** (`python3 longer/length.py`, estimated.)

| Hours of training | Rounds in all | Expected gain over the first file | The whole run | Price | For each 0.1 bb/100 |
| --- | --- | --- | --- | --- | --- |
| 2 | 3.2 billion | +0.16 to +0.32 | 213 min | $5.54 | $2.30 |
| 3 | 4.0 billion | +0.19 to +0.38 | 273 min | $7.10 | $2.50 |
| **4** | **4.9 billion** | **+0.21 to +0.43** | **333 min** | **$8.66** | **$2.70** |
| 5 | 5.7 billion | +0.23 to +0.48 | 393 min | $10.22 | $2.90 |

- **Under $10 is honest, but only just.** The four hours leave 37 minutes to lose before the training is stopped, 30 minutes before the cap. A Spot stop costs 6 to 40. If the bucket is as slow downwards as it is upwards (75 MB/s), 25 minutes are left. If the
  cap comes first, the files so far and the last checkpoint are there, and the last file is missing.
- **Where the other 93 minutes go:** 15 to start and build, 16 to fetch the checkpoint and two files (122 GB, not measured at this size), 10 to read the checkpoint again at four starts, 10 to write and check three files, 25 of matches, 17 for the last uploads.
- **A file every hour doesn't fit.** Google allows this project 500 GB of disk. Four checkpoints' room, three new files, the first run's file and R4 need 498. So three files, not four.

**What each file is asked.** It plays R4 (2 million deals in both seatings) and the file that this run started from (4 million in both). All three files play the same deals.

| When | The run ends if | Spent by then |
| --- | --- | --- |
| 12 minutes in | Under 110,000 rounds a second | $1.74 |
| The first file, 80 minutes | It is clearly behind the file it started from (2.5 errors): something is broken. Or the stretch was under 110,000 | $3.76 |
| The second file, 160 minutes | It is less than 0.15 ahead of the file it started from, where 0.2 to 0.4 is expected. Or under 110,000 | $6.21 |

**Why not "stop if an hour brings nothing":** an hour is expected to bring 0.1 to 0.2, and matches that cost 8 minutes have an error of about 0.1. So one hour's gain can't be told from none. After two files the gain is large enough to be seen, and only then
does a small one stop the run. If the truth is +0.3, that stop is wrong about once in 15 times. A stop keeps the files. Whether one of them sits an exam is then the owner's word.

## 5. What it should bring, and how sure that is

**By training alone, among strong files (`longer/length.py`):**

| | The first file | After four more hours |
| --- | --- | --- |
| Training a situation, R4's = 1 | 1.0 to 1.85 | 3.1 to 5.5 |
| Against R4 | 0.0 to +0.2 | +0.3 to +0.6 |
| Against the outside bot's file, which has 2.8 | -0.3 to -0.1 | 0.0 to +0.25 |
| The three estimates of the gain | | +0.21 to +0.34 by the curve that chose the bigger tree's length; +0.32 to +0.43 by the lab's table (`../../trainer_length/README.md`) at the 0.46 of it that the step from R+ to R4 brought at full size; +0.7 to +0.95 if the lab's table held as it is |

**What this leaves out, and it is more than the gain:**

- **The limps.** Among strong files the bigger tree may lose what training alone gives: L4096, the only full-size file with limps, was 0.25 ± 0.12 behind R4, and 1.41 behind at the outside bot's table. This file is expected to be about 1 behind there. Four more
  hours should make that about 0.65, not zero.
- **The luck of one training**, 0.3 to 0.5. Going on keeps the first run's luck, good or bad. It doesn't draw again.
- **The weak tables:** nothing is expected there. R4 over R+, four times the training, was +0.4, +2.4 and -0.5 at the three kinds.

**How sure:** that more training helps, nearly certain (every doubling so far did, in the lab and at full size). That it is at least 0.2: likely, about 4 in 5. That it is over 0.5: about 1 in 6. These three are my judgement, not sums.

## The four safeguards

**1. Trade-offs.** None is expected to cost more than 0.5 bb/100. Two costs are unknown, so they are the owner's to accept.

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 25 units a big blind, not 100 | Not read yet (toy game: none) | The lab, then the first file's match against its start |
| Discounts that were made for two hours | Not read yet (toy game: none) | The lab only |
| Four hours, not six | 0.04 to 0.09 (estimated) | Nobody. Six hours cost $11.80 |
| Three files, not one an hour | No strength. A run that brings nothing ends up to 80 minutes later, about $2 | The bill |
| The stop at the second file | About 0.1 if it is wrong, once in 15 times | Nobody |
| Copies, not patient locks | Under 0.01 (estimated), 0.1 if the lab's rest of 0.10 ± 0.06 stays for good | `../../many_cores/README.md` |
| **More regrets at the floor** as the run gets longer | **Unknown.** It holds actions that have done very badly. R4 trained 4.1 billion rounds with the same floor, but this trainer's numbers grow faster | Every file counts them. The exam |
| **One training, not two** | **Unknown which way:** two files of one recipe differ by 0.3 to 0.5 | Nobody. A second training costs as much again |
| Those of the first run's plan (tree, 200 groups, one raise size in the attacker) | As written there (`PLAN.md`) | The exam |

**2. The free check:** the lab at three players and 200 card groups (`longer/README.md`), the toy game, and the first file itself, which will have sat a full exam against every kind of opponent before this is decided.

**3. Coverage:** the job meets only R4 and its own first file, both with our card groups. So its figures say "more of the same training helps" and never "stronger". Strangers, weak players, attackers and bets off the menu are met in the exam, not here.

**4. The independent review:** the run alone stays under $10. With its exam (about $3.30, cap $4) it comes to about $14 in caps, so a fresh session has to review this page and the code before the launch. **Not done yet.**

**The audit's money:** the trainer has used about $2 of its $30, and $6.15 more is the first file's cap. With this run at most $18.10.

## Launch

`longer/LAUNCH.md`. Not before the next exam has started: this kit changes the engine, and that exam refuses a checkout with another one. And not beside an exam: both need the 64 cores.

Seeds: the training goes on with the first run's own (1,317,451). Matches 1,317,833 to 1,317,836, tests and dry runs 1,317,831 and 1,317,837 to 1,317,840 (`docs/research/seeds.json`, "many-cores"). The held-out tables and judging seeds are never used.

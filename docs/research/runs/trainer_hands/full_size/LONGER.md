# Going on: four more hours of the same training (for the owner's decision; nothing is launched)

**In plain words.** Our new file practises for two hours. This lets the same file practise for four hours more, from exactly where it stopped, so nothing already paid for is lost. **It costs about $8.70, and never more than $9.95.** It should make the
file **about 0.3 bb/100 better against strong players (0.2 to 0.45)**, about a quarter of what our last step up brought. **What can go wrong:** the gain is so small that an exam could probably not prove it over the
file we already have, so we could pay and still not be allowed to switch. And more practice doesn't mend everything: at the outside bot's own table the file would stay behind. **My advice: decide after the first file's exam.** If the first file just misses there because of the
strong players, this is the best next money. If it passes, or fails for another reason, something else probably is.

| If the first file's exam says | Then going on |
| --- | --- |
| **Just missed among strong files** | **Worth it.** If the file is truly 0.5 behind R4 there, its chance to be adopted goes from about 0.31 to between 0.8 and 0.98. If it is 0.75 behind, from 0.01 to between 0.2 and 0.8 |
| Adopted | A better file, but probably without proof: the chance that an exam shows the gain twice over the first file is about 0.01 if it is +0.2, 0.15 at +0.35, 0.4 at +0.45 |
| Refused by an attacker, or no win at the weak tables | Not worth it. More training doesn't aim at either |

These chances are the next exam's own (`../../exam/next/PLAN.md`, "The chances"), read off between its rows, and for a second exam its errors: 0.16 on the strong files in each of two tests. They start from the true distance to R4. Nobody will know that: the exam measures it to about 0.16 a test. They also
take the win at the weak tables as given. Everything on this page that says "expected" is an estimate.

**What is ready:** the job, its config, the launch steps and their tests, and a dry run on the real engine under the real cloud supervisor. **What is missing:** the lab's answers with real cards (trainings are running, parts 1 to 3 wait for them), and the first run's own numbers, one command (`longer/LAUNCH.md`, step 0).

**Keep until the owner has answered:** the first run's last checkpoint (99 GB, about $2 a month), its `log.jsonl` and its last strategy file. Without the checkpoint the first two hours would have to be paid again.

## 1. Is there room for the numbers? Yes

Regrets are whole numbers with a largest value. At today's 100 units a big blind that is 21.5 million big blinds. **The first run's largest regret was at 2.5% of that after 409 million rounds** (measured), far less than we had feared before it ran (21 to 42% at its end). From there (estimated, `longer/length.py`):

| If it grows | At the end of the first run | At the end of this one, in the old unit | In the new unit |
| --- | --- | --- | --- |
| 1.5 times a doubling, as in `../../fast_trainer/full_size/ceiling/` | 6% | 11% | **3%** |
| 1.7 times, as in the lab once the discounts had ended | 7% | 17% | **4%** |
| In a straight line, the worst case | 17% | 57% | **14%** |

**So the old unit would probably do. The run still goes on at 25 units a big blind, which leaves four times the room**, because the ceiling's page asks for that once a run could pass half of the top, and because it makes room for a lower floor (part 2). The lab says what it costs (part 3).

- **How it is done:** the engine reads the first run's checkpoint only if it stands at exactly the round and the settings that the config names. Then it turns every regret into the new unit once, rounded to the nearest. Later starts find the new unit and
  change nothing (`goes_on_from`, `engine/crates/blueprint/README.md`).
- **Nothing else changes but the floor:** the same seed, tree, 200 card groups, 128 hands a deal, 62 threads. The strategy's own sums are floating-point numbers and have room anyway.
- **If the first run did cut numbers off at the top**, `prepare.py numbers` says `ASK THE OWNER FIRST`: going on doesn't mend those.

## 2. The floor: harmless in the first run, lowered for the longer one

**No regret may fall below 3.1 million big blinds under zero. All our trainers have had this floor.** It lets a bad action come back sooner than it should. That costs nothing while the floor is well past the largest regret, and it costs strength once it isn't:

- **In the toy game** (measured, `longer/README.md`): a floor three times as far down as the largest regret costs nothing. One just as far makes play 10% worse, one at half of it 19%, one at a quarter 28%, about what 0.7 of a doubling of the training is worth. It doesn't fade with length. Lowering it after a third of the
  training mends most of that.
- **With real cards, three players** (measured): a training whose floor sat at half of its largest regret came out **0.33 ± 0.03 bb/100 weaker** than the same training with the floor out of reach, 0.34 and 0.32 in the two trainings. There that is worth about a third of a doubling. What a floor costs over the longer run, and what a floor as near as expected here costs, isn't read yet.
- **In the first run it should do no harm:** the floor should still be 2 to 2.6 times as far down as the largest regret when it ends (estimated from the 2.5%). **An earlier version of this page said that its file probably loses 0.05 to 0.1 to it. That was wrong:** it rested on the old guess for the largest regret.
- **After four more hours it would be at 0.9 to 1.3 times the largest regret**, where the toy game begins to lose. **So this run lowers it to 80 million**, which the new unit has room for: more than 20 times the largest regret expected. It costs nothing.
- `prepare.py numbers` and every file's line of `result` say how many numbers sit at the floor.

## 3. Is going on as good as planning it that long?

**In the toy game, yes** (measured, 16 seeds a way): a training that went on after a third of its length ended as close to perfect play as one planned for all of it (0.0003 ± 0.0002 closer), at a quarter of the units too. Discounts that start again for a while change nothing, and
discounts that run on for long make it worse. So they stay off.

**With real cards:** not read yet. The rule for reading was written first (`longer/README.md`).

## 4. Copies or patient locks? Copies

**My word: the copies stay, merged every 64 rounds.**

- **Speed is what the money buys, and the copies are steady.** On the 64 cores they did 224,000 to 230,000 rounds a second in every warm stretch. Patient locks alone did 192,000 once and 264,000 once, and nobody knows why. Over four hours that
  gap is worth 0.1 bb/100 either way, and a jam like the first start's (37,000) would cost the run.
- **The lag fades with length.** A thread's copies lack up to 4,000 rounds of the others' work. What that costs falls with the number of times the busiest rows have changed (`../../many_cores/README.md`): this run adds about 800,000 changes to the first
  one's 400,000. Expected cost: under 0.01.
- **Patient locks have never been timed from a start on a loaded checkpoint.** The kit would be testing them with the owner's money.

**The rule for a run that merely gets slower: it loses rounds, never money.** Each file's length is fixed from the clock of the stretch before it, so 80 minutes stay 80 minutes. A stretch that takes a quarter more than its time is told to save, and its file is
written right there. Under **110,000 rounds a second**, half of the first run's speed, at the start or over a whole stretch, the run ends by itself. Why half: at half the speed the four hours still bring two thirds of the gain, below that the price of the rest
isn't worth it.

## 5. Length and price

**240 minutes of training, three files after 80, 160 and 240 minutes, about 333 minutes in all, $8.66. Cap $9.95.** (`python3 longer/length.py`, estimated.)

| Hours of training | Rounds in all | Expected gain over the first file | What the last hour adds | The whole run | Price |
| --- | --- | --- | --- | --- | --- |
| 2 | 3.2 billion | +0.16 to +0.32 | +0.06 to +0.13 | 213 min | $5.54 |
| 3 | 4.0 billion | +0.19 to +0.38 | +0.03 to +0.06 | 273 min | $7.10 |
| **4** | **4.9 billion** | **+0.21 to +0.43** | +0.02 to +0.05 | **333 min** | **$8.66** |
| 5 | 5.7 billion | +0.23 to +0.48 | +0.02 to +0.05 | 393 min | $10.22 |

- **The first two hours bring three quarters of the gain.** Each hour after them costs $1.56 for 0.02 to 0.06. Two hours are the best value, four are the strongest file under $10. The kit does four, because a second launch for the rest would cost its $2.40 of fixed time again. **Two or three hours are
  a small change, if the owner prefers them.**
- **Under $10 is honest, but only just.** The four hours leave 37 minutes to lose before the training is stopped, 30 minutes before the cap. A Spot stop costs 6 to 40. If the bucket is as slow downwards as it is upwards (75 MB/s), 25 minutes are left.
- **Time lost to stops shortens the last stretch, so its file isn't lost.** All training ends by the machine's 318th minute. 40 minutes lost cost about 0.02 bb/100. If not even ten minutes of training fit any more, the run ends with the files it has.
- **Above $1.52 an hour for the machine there is no launch** (it is $1.45 on the price page): the plan wouldn't fit under its cap.
- **Where the other 93 minutes go:** 15 to start and build, 16 to fetch the checkpoint and two files (122 GB, not measured at this size), 10 to read the checkpoint again at four starts, 10 to write and check three files, 25 of matches, 17 for the last uploads.
- **A file every hour doesn't fit.** Google allows this project 500 GB of disk. Four checkpoints' room, three new files, the first run's file and R4 need 498. So three files, not four.

**What each file is asked.** It plays R4 (2 million deals in both seatings) and the file that this run started from (4 million in both). All three files play the same deals.

| When | The run ends if | Spent by then |
| --- | --- | --- |
| 12 minutes in | Under 110,000 rounds a second | $1.74 |
| The first file, 80 minutes | It is clearly behind the file it started from (2.5 errors): something is broken. Or the stretch was under 110,000 | $3.76 |
| The second file, 160 minutes | It is less than 0.05 ahead of the file it started from, where 0.18 to 0.36 is expected. Or under 110,000 | $6.21 |

**Why not "stop if an hour brings nothing":** matches that cost 8 minutes have an error of about 0.1. The first hour is expected to bring 0.1 to 0.2 and the later ones less, so one hour's gain can't be told from none. After two files it can, roughly: a run that has brought nothing is stopped with chance 0.68. One that has truly brought 0.18 is stopped
wrongly with chance 0.11, one that brought 0.27 with 0.02. A wrong stop saves $2.45 and loses 0.03 to 0.07. A stop keeps the files. Whether one of them sits an exam is then the owner's word.

## 6. What it should bring, and how sure that is

**The first run's own curve is the best guide.** Its files against R4, half of the difference between the new file alone among five R4 and R4 alone among five of it, bb/100. **Both sides use the same card groups, so this isn't strength before the exam's strangers have spoken.**

| Rounds | Beside R4 |
| --- | --- |
| 409 million | **+0.40 ± 0.14** |
| 818 million, 1,227 million, 1,636 million | Not in yet |

- **The first file is already further than the plan expected of the last one** (0.0 to +0.2). So a round of the new trainer teaches more than we had assumed, or the bigger tree itself is worth something against R4.
- **That cuts both ways for going on.** If the file is further along, each doubling has less left to bring. With one file nothing more can be said. Once all four are in, `length.py` draws the curve through them and carries it on.

**Estimates made before that file, by training alone (`longer/length.py`):**

| | The first file at its end | After four more hours |
| --- | --- | --- |
| Training a situation, R4's = 1 | 1.0 to 1.85 | 3.1 to 5.6 |
| Against R4, by the curve that chose the bigger tree's length | 0.0 to +0.2 | +0.35 to +0.45 |
| **The gain** by that curve | | +0.21 to +0.34 |
| The gain by the lab's table (`../../trainer_length/README.md`), cut to the 0.46 of it that the step from R+ to R4 brought at full size | | +0.32 to +0.43 |

**What this leaves out, and it is more than the gain:**

- **The limps.** Among strong files the bigger tree may lose what training alone gives: L4096, the only full-size file with limps, was 0.25 ± 0.12 behind R4, and 1.41 behind at the outside bot's table. This file is expected to be about 1 behind there. Four more
  hours should make that about 0.65, not zero.
- **The luck of one training**, 0.3 to 0.5. Going on keeps the first run's luck, good or bad. It doesn't draw again.
- **The weak tables:** nothing is expected there. R4 over R+, four times the training, was +0.4, +2.4 and -0.5 at the three kinds.

**How sure:** that more training helps, nearly certain (every doubling so far did, in the lab and at full size). That it is at least 0.2: likely, about 4 in 5. That it is over 0.5: about 1 in 6. These three are my judgement, not sums.

## The four safeguards

**1. Trade-offs.** None is expected to cost more than 0.5 bb/100. One cost is unknown, so it is the owner's to accept.

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 25 units a big blind, not 100 | Not read yet (toy game: none) | The lab, then the first file's match against its start |
| Discounts that were made for two hours | Not read yet (toy game: none) | The lab only |
| A floor of 80 million, not 3.1 | Not read yet (toy game: none) | The lab, then the first file's match against its start |
| Four hours, not six | 0.04 to 0.09 (estimated) | Nobody. Six hours cost $11.80 |
| Three files, not one an hour | No strength. A run that brings nothing ends up to 80 minutes later, about $2 | The bill |
| The stop at the second file | 0.03 to 0.07 if it is wrong, with chance 0.02 to 0.11 | Nobody |
| Less time in the last stretch after Spot stops | About 0.02 for 40 minutes lost | The clock in the results |
| Copies, not patient locks | Under 0.01 (estimated), 0.1 if the lab's rest of 0.10 ± 0.06 stays for good | `../../many_cores/README.md` |
| **One training, not two** | **Unknown which way:** two files of one recipe differ by 0.3 to 0.5 | Nobody. A second training costs as much again |
| Those of the first run's plan (tree, 200 groups, one raise size in the attacker) | As written there (`PLAN.md`) | The exam |

**2. The free check:** the lab at three players and 200 card groups (`longer/README.md`), the toy game, and the first file itself, which will have sat a full exam against every kind of opponent before this is decided.

**3. Coverage:** the job meets only R4 and its own first file, both with our card groups. So its figures say "more of the same training helps" and never "stronger". Strangers, weak players, attackers and bets off the menu are met in the exam, not here.

**4. The independent review:** the run alone stays under $10. With its exam (about $3.30, cap $4) it comes to about $14 in caps. A fresh session was given only the plan and the code: "launch after fixes, not as it is". Its twelve findings and the answers are in `longer/REVIEW.md`. It didn't see the floor's change in code, only heard of
it, and it ran no engine tests.

**The audit's money:** the trainer has used about $2 of its $30, and $6.15 more is the first file's cap. With this run at most $18.10.

## Launch

`longer/LAUNCH.md`. Not before the next exam has ended and been read: this kit changes the engine, and that exam refuses a checkout with another one. And not beside an exam: both need the 64 cores.

Seeds: the training goes on with the first run's own (1,317,451). Matches 1,317,833 to 1,317,836, the lab's attacker 1,317,831, tests and dry runs 1,317,837 to 1,317,840 (`docs/research/seeds.json`, "many-cores"). The held-out tables and judging seeds are never used.

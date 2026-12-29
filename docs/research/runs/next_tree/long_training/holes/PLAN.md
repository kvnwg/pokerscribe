# The check for holes in the new file: BR6 in its own tree, with finer cards

**STATE: READ on 28 December 2026 at 19:43 UTC, once, by the manager: A HOLE, by a hair.** BR6 wins **6.24 ± 0.29** bb/100 from the new file in its own tree and 1.18 ± 0.46 from R+. That is **5.06 more, and 5 are allowed.** So by the rule below it doesn't pass, there is no second try on another seed, and the file doesn't become ours without the owner's word. $4.04 of $10.50. All figures, seat by seat: [`RESULTS.md`](RESULTS.md).

- **The rule stands as it was written:** the figures as they are, no errors counted. 0.06 over is over.
- **Beside `five` it is +0.69 ± 0.62** (6.24 against 5.55). So nobody can say that it has a bigger hole than `five`, and nobody can say that it hasn't.
- **Its true figure is rather a little higher than lower:** BR6 met each place 8% less often here, about 0.3 in the file's favour ("Time and price").
- **The lab's word didn't carry over.** There BR6 won 3.26 ± 0.31 less from the finer file, here not less at all. The small tree has no shared lines, and this page had said that it doesn't replace the check. For the next file HELPS from that tree is no forecast of this check.

**LAUNCHED on 28 December 2026 at 11:17 UTC, on commit 539248d59, about 243 minutes and $7.25 expected, cap $10.50,** after the file had passed its exam ([`RESULTS.md`](../../../exam/fifth/RESULTS.md)). The owner had said yes to it on two conditions (the manager's message of 27 December, 22:47 UTC): that exam, and an independent reader, who has read it now. **His yes to BR6's practice, 14.3 billion rounds, is of 28 December, 02:31 UTC** ("yes", to "Is it OK that the robber in the hole check studies as long as last time, for the playbook's size?"). Planned were about $6.80.

- **The question:** does an attacker who learns for hours against this one file find a hole in it?
- **How:** as `five` was asked ([`../../one_tree/holes/PLAN.md`](../../one_tree/holes/PLAN.md), it ran for $2.43), **but one seat after the other** (the manager, 28 December). What isn't on this page is as it is there.
- **The rule, as in every exam:** BR6 may win at most 5 bb/100 more from the new file than from R+ (1.18). The figures count as they are, no errors added or taken off. The figure is the mean of the six seats. **So it passes at +6.18 or less.** Above that the owner hears it at once, and the file doesn't become ours without their word.
- **Two things are fixed before anybody sees a figure:** R+'s 1.18 stays, whatever the fifth exam reads for R+. And `A HOLE` gets no second try on another seed.
- **Beside it, no bar:** `five` stood at +5.55 ± 0.54, so 4.37 of the 5.

**What the lab said** (`LONG.md` on `claude/shared-tree-1`, "Holes and finer cards", read for the last time on 28 December at 00:40 UTC, five sets): **HELPS.** In the small tree BR6 wins 3.26 ± 0.31 bb/100 less from the finer file with more practice than from the stand-in for `five`, and less in all six seats. LBR6-wide-T, the attacker with bets of any size, wins +0.9 ± 1.8 more, no warning (20 allowed). The small tree has no shared lines, `five`'s and this one have. So it speaks for a pass and doesn't replace this check.

## What is different from `five`'s run

| | `five`, as it ran | The new file |
| --- | --- | --- |
| Card groups on the flop, the turn and the river | 200 / 200 / 200 | **1,000 / 550 / 200** |
| Numbers that BR6 learns, a copy for every line | 12.14 billion | **23.31 billion** |
| Rounds, all seats together | 7.46 billion | **14.27 billion** |
| Rounds for each number | 0.615 | 0.612 |
| How BR6 plays | All six seats in one run | **Six runs of one seat, a sixth of the rounds each** |
| Hands that value the answer | 6 million | **4 million a seat, so 24 million** |
| BR6's own unit and floor, taken from the file's header | 1/100 big blind, -3.1 million | **1/25, -80 million** |
| Memory at the most | 117 GB | **185 GB can't be passed** |
| Machine | c4a-standard-64 | the same |
| BR6 with its answers | 77 minutes | **about 223** |
| Seed | 1,316,724 | the exam's own for its attackers, 1,316,735 |
| Price | $2.43 of $5.00 | about $7.25 of $10.50 |

**The file's name, bytes, sha256 and card tables are never typed.** `../prepare.py holes` takes them from the training's own record and stops if that isn't the file on the exam's page.

## Seat by seat

**It is the same question, by the code:**

- **Nothing is shared between seats.** BR6 keeps its regrets by decision point and card group (`respond.rs`, `info_key`), and at a decision point only one seat ever acts. In one run each round draws one seat and changes only that seat's numbers. The other five play the fixed file.
- **The discounts sit at the same share of the rounds.** A sixth of the rounds, and each discount at a sixth of its round. There are 15, as R+ and `five` had. (By its own rounding the exam's formula would have dropped the last one here, as it did for `big-tree`. The step counts them.)
- **The mean weighs all seats the same.** `five`'s 6 million hands drew the seat at random, about a million each: its six seats' plain mean is +5.55, like its figure.
- **The hands' error halves,** from about 0.54 to about 0.27, because four times as many hands value each seat. The rule doesn't use it.

**And by a small run at $0** (`seats.sh`, all 14 rows in [`seats.jsonl`](seats.jsonl)): the lab's small file with finer cards, with the new unit and floor. One whole run of 128 million rounds against six runs of a sixth each, with every discount at a sixth of its round, on two seeds. 4 million hands a seat in both.

| BR6 in the seat | Whole run, seeds 1 / 2 | Seat alone, seeds 1 / 2 | Alone less whole, both seeds |
| --- | --- | --- | --- |
| Button | +16.88 / +15.65 | +16.88 / +15.04 | -0.31 ± 0.46 |
| Small blind | -33.08 / -34.14 | -34.43 / -32.83 | -0.02 ± 0.55 |
| Big blind | -66.21 / -66.51 | -65.59 / -64.36 | +1.38 ± 0.72 |
| First to act | +7.02 / +7.59 | +7.26 / +6.91 | -0.22 ± 0.29 |
| Second | +9.07 / +9.28 | +8.44 / +8.79 | -0.57 ± 0.34 |
| Third | +12.01 / +12.04 | +11.85 / +12.08 | -0.06 ± 0.38 |
| **Mean of the six** | **-9.05 / -9.35** | **-9.26 / -9.06** | **+0.03 ± 0.20** |

- **No difference shows,** not in the mean and not in a seat: all six together are as far apart as chance makes them (chi-square 7.6 on 6). An effect on the mean of more than about 0.4 bb/100 is unlikely.
- **BR6 met the same number of places:** 18.29 and 18.30 million in the whole runs, 18.30 and 18.30 million in the six together.
- **The errors count the hands only,** not the luck of the training. BR6 loses here because the run is short. For this question that doesn't matter.

## Memory: `c4a-standard-64` is enough

**This page said something wrong until 28 December, 00:07 UTC.** It took BR6's tables for a number for every place of the tree, and came to 214 to 282 GB and a larger machine. The code (`cfr/src/shared.rs`, `store.rs`) keeps **only the places that BR6 has met.** The larger arrays come at the end, with the answer. In GB, if every page of every array is used:

| | `big-tree` | `five` | The new file, one seat |
| --- | --- | --- | --- |
| The file, twice, and the card tables | 33.1 | 22.1 | 32.1 |
| The answer, 2 bytes a number | 16.5 | 24.3 | 46.6 |
| A weight for each place, 8 bytes | 31.1 | 45.8 | 87.6 |
| What BR6 keeps of the places that it met, 57 to 66 bytes each | 14.8 | 28.1 | under 18 |
| **At the most** | **95.5** | **120.3** | **185** |
| Really taken | 78.3 | 116.8 | |

- **A seat needs less than a sixth of the learning, but nearly all of the answer.** With huge pages the seats lie side by side, so I count every page as used. That is the safe side.
- **The machine has about 270 GB free, so about 85 stay.** Each seat asks for 185 before it starts. c4a-highmem-64 would cost about $2 more for nothing.

## Time and price

**At full size finer cards cost far more than the small tree's 2 to 4%** (the manager, 28 December, 00:12 UTC): the training itself does 123,226 rounds a second and 116,000 after it went on, `five` did 157,291. That is 1.28 to 1.35 times the time a round. **The whole training says more** (28 December, 09:04 UTC): 3,271 million rounds in 8.16 hours are 111,300 a second, so **1.41 times** on average, and 1.46 at its slowest. The program and its page still say 1.3, 228 minutes and $6.80. Expect the row with 1.41. `five`'s BR6 trained for 76 minutes, and 1.92 times the numbers make 146.

**What it really took: 122 minutes of training, 125 with the answers, and 115 GB.** That is 0.83 times `five`'s time a round, not 1.41. One seat alone goes faster a round than all six in one run, because it touches fewer places at a time (my reading, not measured). The shares of the time were 0.69, 1.38, 1.23, 0.98, 0.93 and 0.79 (button first), much nearer to the small tree than to phase 8. **For the next check: about 0.85 times `five`'s time a round, and the small tree's shares.** What follows was the plan.

| Finer cards cost a round | BR6's training | The whole run | Price |
| --- | --- | --- | --- |
| 1.3 times (what `price` says) | 190 minutes | 228 minutes | $6.80 |
| **1.41 times (expected now)** | 207 | **243** | **$7.25** |
| 1.5 times | 220 | 256 | $7.64 |
| 2.0 times | 293 | 329 | $9.82 |

- **The cap buys 352 minutes at $1.79 an hour, less 15.** So even at 2.0 times all six fit, without a stop.
- **One limit for every seat, 100 minutes.** It only ends a seat that hangs, and the cap guards the money. A seat that is ended there is lost for this run, so the limit is wide: no seat comes to it at 2.0 times.
- **The seats aren't equally long,** and two sources differ most about the small blind. The step takes a value between them. With another share single seats come sooner or later, the sum doesn't change.

| Share of the average seat's time | Button | Small blind | Big blind | First to act | Second | Third |
| --- | --- | --- | --- | --- | --- | --- |
| The lab's small tree, by the states a round | 0.72 | 1.31 | 1.38 | 0.92 | 0.87 | 0.80 |
| Phase 8's full-size files, by the time a round (30 rows of `gate1`, 64 threads) | 0.67 to 0.75 | 1.70 to 1.93 | 1.35 to 1.43 | 0.63 to 0.72 | 0.66 to 0.74 | 0.68 to 0.75 |
| **Reckoned with here** | 0.72 | **1.70** | 1.38 | 0.75 | 0.74 | 0.71 |

- **They play in this order:** big blind, small blind, first to act, second, third, button. Both sources agree on the big blind, so the first seat already says the speed well.
- **After the first seat the page says how fast it goes** and when the rest should be through (step 6 below, at any time during the run).
- **Fewer rounds aren't worth it.** In the lab ten times the rounds let BR6 win about 9 bb/100 more, from both files. **Half the rounds would hide about 2.7 bb/100,** and the room to the bar was 0.63 with `five`.
- **The same rounds a number isn't quite the same practice:** in the lab BR6 met each place 8% less often with finer cards. By the same curve that is about 0.3 bb/100 in the new file's favour. The exam counts by numbers, so it stays.
- **The exam's own formula would give 37.3 billion rounds, not 14.3,** because it takes the flop's 1,000 groups for every street ("never too little", `tools/exam/job.py`, `br6_bytes`). Here each street counts by its own groups.
- **That choice is worth more than the room to the bar.** With the formula's rounds BR6 would win about 2.3 to 3.7 bb/100 more (the independent reader; the lab's curve above gives the 3.7). **So a file just like `five` passes here and would fail there.**
- **Why the choice stands:** R+ (0.612 rounds for each number) and `five` (0.615) were measured with the same practice as the new file here (0.612). The bar is R+'s figure plus 5, so the bar and the figure belong together. With 2.6 times the practice on one side only, the new file would be held against an R+ whose BR6 had learned less.

## For a file with still finer cards

Written on 28 December 2026 for [`finer_still`](../../../shared_tree/finer_still/README.md), whose lab test doesn't ask about holes. Nothing here changes its rule.

- **Its check for holes would be cheaper than its page says,** by what this one really took (125 minutes for 14.3 billion rounds, 115 GB where 185 was the upper end). `turn15` (24.0 billion rounds): about 4 to 4.5 hours and $9 to $11, not $16 to $19. `all15` (34.6 billion): about 5.5 to 6.5 hours and $13 to $16, not $25 to $32. Both on c4a-highmem-64. That assumes at most 1.2 times the time a round of this run.
- **But the check is where such a file can fail.** `four-flopturn` won clearly at the tables and stands 0.06 over the bar. Whether finer cards or longer practice brought the 0.69 ± 0.62 over `five` isn't known. A still finer file starts from here and not from `five`'s 0.63 of room.
- **The lab can't forecast it:** it had said 3.26 less, and here it was 0.69 more. So before a full-size training is bought, the owner should hear that a yes from the lab says nothing about this check.

## The guards, and what a Spot stop costs

- **Each seat's result goes to the bucket as soon as it is there.** After a stop the next machine keeps those seats and goes on with the one that was under way.
- **A stop costs that seat and a new start,** 17 to 74 minutes, $0.50 to $2.20 (at 1.5 times up to 82). At 1.3 times the cap leaves 109 minutes for stops, at 1.41 it leaves 94: one at the worst moment, and a second only if it comes early in a seat. At 1.5 it leaves 81: one, but not in the small blind's last minutes.
- **No seat starts that can't be through under the cap,** reckoned at 1.5 times. Then a shorter one that still fits may play.
- **If a seat is missing at the end, there is no answer yet:** the page names it and says neither `No hole` nor `A HOLE`. A later run could play only the missing ones. That needs a new run name and a cap of its own, so the owner's word. Its results go into the same folder on the Mac as the first run's, and only all six together give a word.
- **Each seat is held against its own step:** the file's name, the rounds, the discounts, the seed and the hands. If one differs, the page gives no word at all.
- **BR6 says nothing while a seat plays.** The longest wait is about 57 minutes.
- **The machine and its disk** are deleted at every end.

## The unit and the floor: they change nothing that we can see

BR6 counts in the unit of the file that it attacks and stops its regrets at that file's floor (`spec.rs`, `of_a_response`). The new file was trained with others than `five`, so BR6 will count four times more coarsely and forget bad moves later. **Measured at $0** (`unit.sh`, rows in [`unit.jsonl`](unit.jsonl)): the lab's own attack on its finer file, set 2, with only those two numbers changed in the file's header. The same rounds, seeds and 4 million hands.

| BR6 in the seat | Wins with `five`'s unit and floor | With the new ones | Difference |
| --- | --- | --- | --- |
| Third | +19.82 ± 0.45 | +19.66 ± 0.45 | -0.16 |
| First to act | +12.83 ± 0.37 | +12.80 ± 0.37 | -0.03 |
| Button | +25.75 ± 0.51 | +25.72 ± 0.51 | -0.04 |
| **Mean of the three** | | | **-0.08 ± 0.37** |

- **So an effect of more than about 0.8 bb/100 is unlikely, and none shows.** The error counts both rows' hands as if they were different ones. They are the same deals, so the true one is smaller.
- **Not measured:** the two blinds, and the regrets at full size, which grow about eleven times as large before the flop.

## The dry run

**Passed on 28 December 2026, 01:29 UTC,** on commit `9dac81b96`, with main and the exam's kit (#444) in it, after the review's repairs. [`dry_run.py`](dry_run.py) builds everything from the committed files and runs the job's own program on this container. The report is [`dry_run_report.json`](dry_run_report.json).

- **The steps come from a record like the training's,** at the full size: 23,308,017,345 numbers, 14,265,462,710 rounds, a sixth a seat, seed 1,316,735, 228 minutes, $6.80. The runs themselves use a small file with 1,000/550/200 groups and the new unit and floor, and 4.755 million rounds a seat.
- **Machine 1 was stopped in the third seat.** The big and the small blind were in the bucket, and the page said `NO ANSWER YET`, named the four missing seats and gave the speed.
- **Machine 2 kept those two as they were** and played the other four. The page then gave the mean of six.
- **Machine 3 had 39 minutes left under the cap.** It didn't start the two blinds (`it needs 53`, `it needs 65`), played the four shorter seats, and the page named the two that were missing.
- **A later run with only those two seats** gave no word by itself, and the mean of six together with machine 3's four.
- **The page also warns when BR6 loses to the file,** as it does after so little practice: `DON'T BELIEVE IT YET` stands in the same line as the word.
- **What it can't show:** the full size itself, so the memory, the speed and the download on the rented machine.

## The review

**An independent reader read commit `7f6dd45d8` with the code on 28 December: "NOTHING THAT STOPS THE LAUNCH"** (the manager's message of 01:23 UTC). They confirmed that seat by seat is the same question, the memory, the disk, the time, the prices and the bar, and that no wrong file and no half-written row gives `No hole` in this launch. What they asked for, all done:

| Found | Repaired |
| --- | --- |
| A later run with only the missing seats would have said `No hole, +3.15` from two seats, where all six are `A HOLE, +10.82` | The page looks for all six seats, whatever that run plays. A case like it is a test now |
| The small blind takes longer in full-size files than in the small tree, so its limit came too early, and a seat that is ended is lost | One limit of 100 minutes for all, the small blind's share 1.70 |
| No figure for the choice of 14.3 billion rounds | "Time and price": 2.3 to 3.7 bb/100, and why it stands |
| When step 1 has to come | Two lines above step 1 |
| Seats were only compared with each other | Each is held against `steps.json` |
| The warning stood below the word | It stands beside it |
| Whether 1.18 stays, and a second try after `A HOLE` | At the top, "The rule" |

**What the reader was asked to look at.** These files: this page, `../prepare.py` (`holes`, `seat`, `most_gb`), `../../one_tree/prepare.py` (`holes`), the settings example and `readers.py` here, `engine/crates/blueprint/src/respond.rs`, `spec.rs` (`of_a_response`) and `file.rs` (`from_file_game`), and the last six tests in `tools/full_size/tests/test_longer.py`.

1. **Is seat by seat the same question?** Nothing shared, the discounts at the same share, the plain mean of six. And do the rows of the small comparison say so?
2. **Is it `five`'s question?** The rounds count each street by its own groups, not by the exam's formula. The unit and the floor come from the file's header and differ from `five`'s.
3. **Could it pass a file with a hole?** 8% less practice for each place, and a coarser unit. Could it refuse a good one? The hands alone move `five`'s figure by 0.54 and this one by 0.27.
4. **Can the wrong file be checked, or an answer come from fewer than six seats?** The record, the exam's page, the bucket's size and the sha256 on the machine have to agree. The page wants six seats of one file, with the same rounds and seed.
5. **Does the memory's upper end hold,** 185 GB of about 270? I was wrong about it once. And the disk: 16 + 47 + about 42 of 180?
6. **Is the money right?** 228 minutes at 1.3 times, and the cap.
7. **What it can't see,** as always: an attacker who plans against the council on top, and big first raises that the file's own tree doesn't have.

## The commands on the Mac, in this order

Only after the exam's yes. Stop at anything that isn't as described. The project, the bucket and the account are (as in the settings file).

**Before step 1:** this folder and the new `../prepare.py` are on main.

**Step 1 comes before the exam's "Afterwards" pull request** (`../../../exam/fifth/LAUNCH.md`). Once `SAT` names the new file, step 1 refuses it, and once the next exam's seed has moved, it would write another seed.

**1. The steps, from the training's record.** The words in quotes are where the exam's yes stands. It must print `wrote`, `four-flopturn`, `long-tree-3271000000.bps`, `k200-flopturn`, `14265462710 rounds for 23,308,017,345 numbers, a sixth in each of six seats` and `seed 1316735`.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/long_training/prepare.py holes ~/long-tree-1/results "docs/research/runs/exam/fifth/RESULTS.md"
```

**2. That page to main,** `holes/steps.json` alone, by a pull request with green checks. Nothing else in `engine` or `tools` changes from here to the launch.

```bash
cd ~/pokerscribe && git switch -c long-tree-holes-page && git add docs/research/runs/next_tree/long_training/holes/steps.json && git -c gc.auto=0 -c maintenance.auto=false commit -m "The new file passed its exam: the page of its check for holes" && git push -u origin long-tree-holes-page
```

After the merge:

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**3. The price, the settings, the sources, the file in the bucket.** `together about 228 minutes and $6.80, cap $10.50`, then `ready: br6-2, br6-1, br6-3, br6-4, br6-5, br6-0`, `sources match` with the commit, and `all 1 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes settings && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes sources
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes files
```

**Today's Spot price of c4a-standard-64 in us-central1** goes into `SPOT_PRICE_PER_HOUR` of `~/.config/pokerscribe/cloud-long-tree-holes.env` if it is above 1.714176. **Above $1.79 no launch, ask first** (it said $1.90 before the training's whole speed was known)**:** then a run at the expected speed with one Spot stop doesn't fit under the cap any more.

**4. The checks.** First the comparison with the dry run's commit: only `compared` may show. Then no machine and no disk, `all checks passed`, and `cap $10.50 buys about 5.9 h` with `(c4a-standard-64, SPOT)`.

```bash
cd ~/pokerscribe && C=9dac81b96ece148a1ebc946f10fad1523cf3d08f && git -c gc.auto=0 -c maintenance.auto=false fetch -q origin $C && git diff --stat $C -- engine tools/cloud tools/exam/steps.py tools/exam/job.py tools/exam/read.py tools/multiway_guard.py tools/s1b_b/job.py tools/outside_bot ':!engine/crates/play/*' ':!engine/crates/py/*' ':!tools/*/tests/*' ':!*.md' && echo compared
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env launch --dry-run | grep -v "^would upload"
```

**5. Launch. This spends the money.** The Mac on its charger, and nothing else of more than 8 vCPUs in the project until it is over. In the background, never under a 10-minute limit. It must end with `created`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env launch
```

At once, in its own window, until it says that the run finished:

```bash
cd ~/pokerscribe && mkdir -p ~/long-tree-holes && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env recover 2>&1 | tee -a ~/long-tree-holes/recover.log
```

After about 17 minutes the log says `br6-2: starts`, then the next seat after each one. In between it is quiet for up to 57 minutes. That is no fault.

**6. The answer.** During the run, from the first seat on, it says `NO ANSWER YET`, which seats are missing, and how fast it goes. At the end `No hole` or `A HOLE`. **If it says `A HOLE`, the owner hears that first and at once,** and there is no second try on another seed. **If the same line says `DON'T BELIEVE IT YET`, it is no pass:** the manager looks first. `NO ANSWER YET` at the end is no answer: then nobody says that the file passed.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env artifacts --download ~/long-tree-holes/results --only 'after-*.[jt]*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes result ~/long-tree-holes/results
```

**7. Nothing may stand there any more.** Then the result and the price go into `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-holes.env leftovers
```

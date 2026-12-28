# The check for holes in the new file: BR6 in its own tree, with finer cards

**STATE 28 December 2026, 00:05 UTC: READY FOR AN INDEPENDENT READER.** The kit is built, its dry run has passed, and the one thing that is new in BR6 itself is measured (below). **It waits for the training, a passed exam and the reader.**

**Not launched. It comes only after a passed exam and after an independent reader has checked this page.** The owner has said yes to it on those two conditions (the manager's message of 27 December, 22:47 UTC). About **$7.15** expected, **cap $10.50**.

- **The question:** does an attacker who learns for hours against this one file find a hole in it?
- **How:** exactly as `five` was asked ([`../../one_tree/holes/PLAN.md`](../../one_tree/holes/PLAN.md), it ran for $2.43). What isn't on this page is as it is there.
- **The rule, as in every exam:** BR6 may win at most 5 bb/100 more from the new file than from R+ (1.18). The figures count as they are, no errors added or taken off. **So it passes at +6.18 or less.** Above that the owner hears it at once, and the file doesn't become ours without their word.
- **Beside it, no bar:** `five` stood at +5.55 ± 0.54, so 4.37 of the 5.

**What the lab said** (`LONG.md` on `claude/shared-tree-1`, "Holes and finer cards", 22:40 UTC, provisional): **HELPS.** In the small tree BR6 wins 2.99 ± 0.35 bb/100 less from the finer file with more practice than from the stand-in for `five`, and less in all six seats. The small tree has no shared lines, `five`'s and this one have. So it speaks for a pass and doesn't replace this check.

## What is different from `five`'s run

| | `five`, as it ran | The new file |
| --- | --- | --- |
| Card groups on the flop, the turn and the river | 200 / 200 / 200 | **1,000 / 550 / 200** |
| Numbers that BR6 learns, a copy for every line | 12.14 billion | **23.31 billion** |
| Rounds | 7.46 billion | **14.27 billion** |
| Rounds for each number | 0.615 | 0.612 |
| BR6's own unit and floor, taken from the file's header | 1/100 big blind, -3.1 million | **1/25, -80 million** |
| Memory at the most | 117 GB used | **214 to 282 GB expected, 354 can't be passed** |
| Machine | c4a-standard-64 | **c4a-highmem-64** (549 GB) |
| BR6 with its answer | 77 minutes | **about 164,** ended after 234 |
| Disk | 140 GB | 180 GB |
| Seed | 1,316,724 | the exam's own for its attackers, 1,316,735 |
| Price | $2.43 of $5.00 | about $7.15 of $10.50 |

**The file's name, bytes, sha256 and card tables are never typed.** `../prepare.py holes` takes them from the training's own record and stops if that isn't the file on the exam's page.

## Memory: why the larger machine

From `five`'s own run (116.8 GB at the most) and the program: the file lies in memory twice, BR6's answer once, and the rest is what it touched of its own tables.

| GB | `big-tree`, 25 December | `five` | The new file |
| --- | --- | --- | --- |
| The file, twice | 33.0 | 22.0 | 31.9 |
| BR6's answer, 2 bytes a number | 16.5 | 24.3 | 46.6 |
| Its tables, as far as it touched them | 28.7 | 70.4 | 135 to 203 |
| **Together** | **78.3** | **116.8** | **214 to 282** |

- **The lower end** takes `five`'s 5.8 bytes a number. **The upper end** takes half as much more: in the small tree, at the same rounds a number, finer cards touched 2.9 to 3.2 bytes a number and 200 groups 1.8 to 1.9.
- **It can't take more than 354 GB:** 11.8 bytes a number is all that its tables have.
- **c4a-standard-64 has about 270 GB free.** It would save about $1.70 and could die in the last minutes, when the answer is written. c4a-highmem-64 holds the most that can ever be asked for. c4a-standard-72 has 309 GB, and the exam's own guard wants 315 free.

## Time and rounds

- **164 minutes** are `five`'s 77 times 1.92 for the numbers, and a tenth on top: `five` ran 8% fewer states a second than `big-tree` with 1.5 times the numbers. In the small tree finer cards cost 2 to 4% a round.
- **It ends itself after 234 minutes.** So it may be 1.4 times slower than expected. BR6 says nothing until it is through (more would be a change to the engine), so nobody sees earlier that it is too slow.
- **Fewer rounds aren't worth it.** In the lab ten times the rounds let BR6 win about 9 bb/100 more, from both files. **Half the rounds would hide about 2.7 bb/100,** and the room to the bar was 0.63 with `five`. It would save about $3.20.
- **The same rounds a number isn't quite the same practice:** in the lab BR6 met each place 8% less often with finer cards. By the same curve that is about 0.3 bb/100 in the new file's favour. The exam counts by numbers, so it stays.
- **The exam's own formula would give 37.3 billion rounds,** because it takes the flop's 1,000 groups for every street ("never too little", `tools/exam/job.py`, `br6_bytes`). Here each street counts by its own groups. That is `five`'s measure, and the formula's would cost about $17.

## The guards, and what a Spot stop costs

- **The cap buys 4.5 hours, less 15 minutes.** Start 17, BR6 at most 234, end 3: it fits.
- **BR6 can't go on from half.** After a stop the next machine begins again, but only if 174 minutes are left under the cap. **So a stop in about the first 64 minutes costs what has run and nothing else. After a later stop it doesn't start again:** the page then says `not started`, there is no answer, and what has run is lost ($2.50 to $7). A new try is then the owner's word.
- **Six runs of one seat each would make a stop cheaper.** I leave it: no exam ever asked BR6 that way, and the bar is close.
- **Too little memory:** it doesn't start under 315 GB free. **The machine and its disk** are deleted at every end.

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

`dry_run.py`, $0, on this branch's machine. **RESULT: PASSED at 23:41 UTC on 27 December, on commit c5021d948,** which has the fifth exam's kit from main ([`dry_run_report.json`](dry_run_report.json)), and before that at 23:04 and 23:30 UTC. The real step `prepare.py holes`, the real job and the real cloud supervisor, with rounds at a thousandth:

- **The step** wrote `four-flopturn`, 14,265,462,710 rounds for 23,308,017,345 numbers and the seed 1,316,735 from a made-up record and exam's page. That seed was never played: the dry run has its own, 1,320,109.
- **The real finer card tables** passed against their real sums, and BR6 learned with them on a small file whose header has the new unit and floor.
- **A Spot stop in the middle of BR6:** nothing of it stays. The second machine, with an empty disk, played it all once more and came to its end.
- **Too little left under the cap** (163 minutes, 174 needed): it didn't start, and says so.
- **Its own page:** after a thousandth of the rounds BR6 loses 20 bb/100. The page then says beside `No hole` that this can't be believed yet. That line is new: a BR6 that has learned nothing would pass every file.

It doesn't show the speed on 64 cores or the memory with 23 billion numbers. BR6 against a file with shared lines ran at full size with `five`.

## For the independent reader

These files: this page, `../prepare.py` (`holes`), `../../one_tree/prepare.py` (`holes`), the settings example here, `engine/crates/blueprint/src/respond.rs` and `spec.rs` (`of_a_response`), the last four tests in `tools/full_size/tests/test_longer.py`.

1. **Is it the same question as `five`'s?** The rounds count each street by its own groups, not by the exam's formula. The unit and the floor come from the file's header and differ from `five`'s.
2. **Could it pass a file with a hole?** 8% less practice for each place, and a coarser unit. Could it refuse a good one? Two readings of the same file differ by about 0.8 from the hands alone.
3. **Can the wrong file be checked?** The record, the exam's page, the bucket's size and the sha256 on the machine have to agree.
4. **Does the memory's upper end hold,** 354 GB on 549? And the disk: 16 + 47 + about 42 of 180?
5. **Is the money right?** The expected time leaves room for 1.4 times. A stop after the first hour gives no answer for up to $7.
6. **What it can't see,** as always: an attacker who plans against the council on top, and big first raises that the file's own tree doesn't have.

## The commands on the Mac, in this order

Only after the exam's yes. Stop at anything that isn't as described. The project, the bucket and the account are (as in the settings file).

**1. The steps, from the training's record.** The words in quotes are where the exam's yes stands. It must print `wrote`, `four-flopturn`, `long-tree-3271000000.bps`, `k200-flopturn`, `14,265,462,710 rounds for 23,308,017,345 numbers` and `seed 1,316,735`.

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

**3. The price, the settings, the sources, the file in the bucket.** `together about 184 minutes and $7.15, cap $10.50`, then `ready: br6`, `sources match` with the commit, and `all 1 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes settings && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes sources
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/long_training/holes files
```

**Today's Spot price of c4a-highmem-64 in us-central1** goes into `SPOT_PRICE_PER_HOUR` of `~/.config/pokerscribe/cloud-long-tree-holes.env` if it is above 2.2508. **Above $2.60 no launch, ask first:** then the cap leaves BR6 too little room.

**4. The checks.** First the comparison with the dry run's commit: only `compared` may show. Then no machine and no disk, `all checks passed`, and `cap $10.50 buys about 4.5 h` with `(c4a-highmem-64, SPOT)`.

```bash
cd ~/pokerscribe && C=c5021d94803ace694d65e1367d5f4bed0d49cd03 && git -c gc.auto=0 -c maintenance.auto=false fetch -q origin $C && git diff --stat $C -- engine tools/cloud tools/exam/steps.py tools/exam/job.py tools/exam/read.py tools/multiway_guard.py tools/s1b_b/job.py tools/outside_bot ':!engine/crates/play/*' ':!engine/crates/py/*' ':!tools/*/tests/*' ':!*.md' && echo compared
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

After about 17 minutes the log says `br6: starts`. Then it is quiet for about two hours and three quarters. That is no fault.

**6. The answer:** `No hole` or `A HOLE`. **If it says `A HOLE`, the owner hears that first and at once.** `not started` or `FAILED` is no answer: then nobody says that the file passed.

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

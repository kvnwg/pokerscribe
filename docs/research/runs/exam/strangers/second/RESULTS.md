# Our own stranger for the exam: the result (24 December 2026, $1.67)

**Answer: yes, it is a stranger, by the marks fixed before the run** (`PLAN.md`). It is strong enough, and the thinking step's win is gone among five of
it. The exam now has its two full-size strangers. **By the second mark as it was first written, the answer would have been no** (below).

| Mark, for the last file only | Must be | Reading, bb/100 | |
| --- | --- | --- | --- |
| Strong enough: alone among five of R+ | At worst above -2 | -0.25 ± 0.18, at worst -0.59 | holds |
| Strong enough: the other seating, seen from the new file | At worst above -2 | -0.32 ± 0.18, at worst -0.67 | holds |
| Really strange: what the thinking step still wins | At best below +2 | +0.44 ± 0.25, at best +0.93 | holds |

All measured. "At worst" and "at best" are the ends of the 95% range.

**The second mark was changed before the run.** First it asked that the thinking step clearly loses, by 2.5 standard errors or more. It doesn't: it is
level (+0.44 ± 0.25). The manager changed the mark on 24 December, after the free check was read and before the
launch. The reasons for and against are in `PLAN.md`, "The second mark was changed".

## What it means

- **The exam can adopt from now on.** `file.json` in this folder seats this file in every new version's exam, beside the outside bot.
- **The thinking step's win among copies is gone here.** The same thinking step on the same file won +25.16 ± 0.67 among five copies of R+
  in the exam's trial. Here it wins +0.44 ± 0.25.
- **It is a good opponent, not a better bot.** It had twice R+'s training and is still about 0.3 bb/100 behind R+.

**What it doesn't mean:**

- It isn't a new version, and nobody adopted it.
- Only one kind of trick was tried, this thinking step. Another idea that needs copies could still win something here.
- Attackers, weak players and bets off its tree weren't tested. The file is only an opponent, so the plan left them out.
- It is one training on one seed. Another seed with the same cards could read a little better or worse.

**A hint about the cards, not a finding.** At R+'s own length, 1,024M iterations, this file is 0.73 ± 0.13 behind R+. The two trainings differ in the
cards, the seed and the memory layout, and the layout shouldn't change play. So R+'s way of describing hands looks better at full size than strength against a
random hand alone. The free check at 40M iterations saw no difference (-0.15 ± 0.14). There is one seed of each, so luck between trainings is still possible.

## The half-way file, reported only

The same two matches on the same deals, from the file's side, in bb/100:

| File | Alone among five of R+ | The other seating | Both together |
| --- | --- | --- | --- |
| 1,024M iterations | -0.62 ± 0.18 | -0.84 ± 0.18 | -0.73 ± 0.13 |
| 2,048M iterations | -0.25 ± 0.18 | -0.32 ± 0.18 | -0.29 ± 0.12 |
| What the second half brought | +0.37 ± 0.13 | +0.51 ± 0.15 | +0.44 ± 0.10 |

## The thinking step, table by table

45,000 sessions of 300 hands in all, on the exam's tuning seeds:

| Seed | 1,316,645 | 1,316,646 | 1,316,647 | 1,316,648 | 1,316,649 |
| --- | --- | --- | --- | --- | --- |
| bb/100 | -0.44 | +0.46 | +1.17 | +0.71 | +0.31 |

## The run

| | |
| --- | --- |
| Machine | c4a-highcpu-64 on Spot, no restart |
| The whole run | 65 minutes, **$1.67** of the $4.00 allowed. The plan expected about 70 minutes and $1.80 |
| Training | 53 minutes for 2,048M iterations |
| Speed | 646,750 iterations a second in the first half, 636,694 in the second. The plan counted on 754,613, measured in a first minute. So a file of R+'s length takes 26 minutes, not 23 |
| Memory in training, at the highest | 37.2 GB of 128 |

| File | Bytes | sha256 |
| --- | --- | --- |
| `stranger-1024000000.bps` (half-way) | 5,881,958,721 | `8e8053659aed37187c27b5382731a775ad783be442a6423994ffeec35c2245e2` |
| `stranger-2048000000.bps` (the one judged) | 5,881,958,721 | `d6ae6db9a0b06fe8acaa91ba3a00c025c59d599c670110aced88b9ac23f49287` |

**One departure from `LAUNCH.md`.** It says that the kit must be on main before the launch. The run was started from commit `14265fae`, on the branch of
pull request #346, before that was merged, because the Mac's battery was nearly empty. The manager launched it after the owner's yes. The card tables, the
sources and all checks matched. The merge came at 05:25 UTC (`901bfe54`), and main was then file for file the same as the launched commit.

**Checked afterwards:** `write_up.py` worked the marks out a second time from the 240 small match files and the 5 tables of the thinking step. They agree
with what the job wrote. The packed files (`results/raw.tar.xz`) give `results/reading.txt` and `file.json` again, letter for letter. The two strategy files
stay in the bucket with the run.

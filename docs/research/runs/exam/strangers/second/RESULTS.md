# Our own stranger for the exam: the result (24 December 2026, $@COST@)

**Answer: @ANSWER@** By the marks fixed before the run (`PLAN.md`). `write_up.py` filled in every figure on this page from the run's own files,
except the cost, the minutes and the restarts, which `tools/cloud` gave.

| Mark, for the last file only | Must be | Reading, bb/100 | |
| --- | --- | --- | --- |
| Strong enough: alone among five of R+ | At worst above -2 | @N_A@, at worst @N_A_LOW@ | @N_A_OK@ |
| Strong enough: the other seating, seen from the new file | At worst above -2 | @N_B@, at worst @N_B_LOW@ | @N_B_OK@ |
| Really strange: what the thinking step still wins | At best below +2 | @T@, at best @T_HIGH@ | @T_OK@ |

All measured. "At worst" and "at best" are the ends of the 95% range.

**The strict reading, which decides nothing:** the thinking step @STRICT@ by 2.5 standard errors or more. That was the first second mark. It was changed on
24 December, after the free check was read and before the run, by the manager (`PLAN.md`, "The second mark was changed").

## What it means

@MEANS@

## The half-way file, reported only

The same two matches on the same deals, from the file's side, in bb/100:

| File | Alone among five of R+ | The other seating | Both together |
| --- | --- | --- | --- |
| 1,024M iterations | @H_A@ | @H_B@ | @H_BOTH@ |
| 2,048M iterations | @N_A@ | @N_B@ | @N_BOTH@ |
| What the second half brought | @G_A@ | @G_B@ | @G_BOTH@ |

## The thinking step, table by table

@T_SESSIONS@ sessions of 300 hands in all, on the exam's tuning seeds:

| Seed | 1,316,645 | 1,316,646 | 1,316,647 | 1,316,648 | 1,316,649 |
| --- | --- | --- | --- | --- | --- |
| bb/100 | @T_1@ | @T_2@ | @T_3@ | @T_4@ | @T_5@ |

## The run

| | |
| --- | --- |
| Machine | c4a-highcpu-64 on Spot, @RESTARTS@ |
| The whole run | @MINUTES@ minutes, **$@COST@** of the $4.00 allowed. The plan expected about 70 minutes and $1.80 |
| Training | @TRAIN@ minutes for 2,048M iterations |
| Speed | @SPEED_1@ iterations a second in the first half, @SPEED_2@ in the second. The plan counted on 754,613 |
| Memory in training, at the highest | @MEMORY@ GB of 128 |

| File | Bytes | sha256 |
| --- | --- | --- |
| `@F_1@` (half-way) | @B_1@ | `@S_1@` |
| `@F_2@` (the one judged) | @B_2@ | `@S_2@` |

**One departure from `LAUNCH.md`.** It says that the kit must be on main before the launch. The run was started from commit `14265fae`, on the branch of
pull request #346, before that was merged, because the Mac's battery was nearly empty. The manager launched it after the owner's yes. The card tables, the
sources and all checks matched. The merge came at 05:25 UTC (`901bfe54`), and
main was then file for file the same as the launched commit.

**Checked afterwards:** @RECHECK@

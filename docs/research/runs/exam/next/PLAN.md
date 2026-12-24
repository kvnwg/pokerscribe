# The next exam: is the bigger tree's file better than R4?

**The question.** The bigger tree's file, `big-tree` (`../../big_tree/PLAN.md`): is it today's best from now on, or does R4 stay? **Not launched,
and the file doesn't exist yet.** The owner says yes or no to its training first. Once that has passed, this exam takes minutes to start (`LAUNCH.md`).

| What | Setting |
| --- | --- |
| New file | `big-tree`: one plain file of about 16.5 GB, on R+'s card tables, in another betting tree. Its name, size and sha256 come from the training's own record |
| Today's best | R4, in the same seat on the same cards. A win is a win over R4 |
| The fixed file | R+, in the same seat too. The attackers are read against it |
| Strong files | R4, the small stranger, the outside bot, our second stranger. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported, for the second and last time |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. BR6 in the new tree, and after it `off6` against the new file and R4 (fcpa6 with half-pot and two-pot raises, which the new tree doesn't have): both reported only |
| Judging seeds, never used | 1,316,713 (test 1), 1,316,714 (test 2), 1,316,715 (attackers and BR6) |

The limits and the sizes are the first exam's. Two things are new since then: R4 sits where R+ sat (`engine/crates/exam/README.md`, "Today's best and
the fixed file"), and BR6 trains longer (`../br6_length/README.md`).

## What each verdict means, fixed now

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt | It clearly beats R4 among strong files or at the weak tables, twice on fresh cards, and breaks no limit against R4 or R+ | It is today's best, once BR6's figure below allows it |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win over R4, even if it beats R+ | R4 stays |
| not yet | Something is missing | No answer. The job goes on from where it was |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**BR6 can't be compared across trees**, so fcpa6 and wide-T decide. But today's best isn't switched before the owner has said yes, if BR6 wins over 5
bb/100 more from the new file in its tree than from R+ in R+'s, or if that figure couldn't be read. `prepare.py result` prints this
answer. It is code, with tests (`tools/exam/tests/test_next.py`). No second try on other seeds.

## The chances

The three guesses of the bigger tree's own plan, 4,000 made-up exams each, through the exam's own reader with the next exam's real config (`chances.py`):

| The truth | Against R4: strong files, weak tables | fcpa6 | Adopted | Wins the strong question | Wins the weak one | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. As in the lab | +0.1, +2.6 | +1.6 | **1.00** | 0.00 | 1.00 | nothing |
| 2. Half of the gains, all of the loss | -0.1, +2.4 | +4.8 | **0.90** | 0.00 | 1.00 | fcpa6 0.09, strangers 0.01 |
| 3. The two raises do nothing at full size | +0.1, +3.7 | +8.0 | **0.25** | 0.00 | 1.00 | fcpa6 0.75 |

**The two plans agree**, to the last digit shown. Theirs still had R+ at the table where R4 sits now, and the guess for that table is the same.

- **If it is adopted, then by the weak tables.** Among strong files it should be about level with R4.
- **fcpa6 decides.** With the first guess, but fcpa6 at +4, +5, +6, +7, +8 or +9, it is adopted with chance 0.97, 0.91, 0.73, 0.49, 0.25 or 0.09.

## Does it fit the machine? Yes

| | Memory, of 134 GB |
| --- | --- |
| At the tables | 46 GB of files, shared by all programs, and 28 GB for the outside bot |
| BR6 in the new tree, when nothing else runs | Expected 66 to 80 GB (four times the file in the first exam). It can't pass 109 (6.6 times the file), and the file itself is 16.5 |

BR6 in the new tree starts only if 114 GB are free. If it doesn't start, fails, or runs into its limit of 60 minutes, the page says why. Then fcpa6, wide-T and
the tables are all there is, and the owner decides on that.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. **About 2 hours 10 minutes and $3.30. Cap $4** (2.6 hours). From the first exam's real 77 minutes:

| Part | Minutes | Why |
| --- | --- | --- |
| Start, build, the known reading, the attackers | 12 | As in the first exam |
| The tables | 37 | The same three files at the same tables. The outside bot sets the pace |
| BR6 against R+, `likeliest` and `cut` | 30 | It trains three times as long now. It was 10 |
| **The page is there** | **about 80** | |
| `off6` against both files, 100,000 deals each | 1 | About $0.03. 4,000 hands a second on 4 threads (measured), 16 times that on 64 cores (estimated) |
| BR6 in the new tree | 49 | 5,060M iterations, for the larger file. An estimate: 1.75M a second, and it was 1.85M for L4096 |

If BR6 in the new tree is slow it stops after 60 minutes. That is still inside the cap.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| BR6 has no limit for a file in another tree | **Unknown**, so over the line of 2 | fcpa6 and wide-T decide. BR6 in its own tree is read, and over 5 more the owner decides |
| It passes fcpa6 with a true loss of up to about 7 | That much against such an attacker | Limit 10, error included, is the approved rule |
| No file of ours but R4 sits at the strong tables | Nothing known | R+ still plays the seat at every table |

**Coverage.** Strong files with another menu than the new file's (all four), weak players of three kinds, two attackers with bets off the menu. No strong
file here limps, and no real people play.

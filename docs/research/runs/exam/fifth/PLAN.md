# The fifth exam: is the longer-trained file better than `five`?

**Written on 27 December 2026, before the new file exists and before any judging hand. $0 so far.** The manager launches it, only after the training (`../../next_tree/long_training/PLAN.md`) says DONE and the owner has said yes to the cap.

**READY FOR MAIN: 27 December 2026, 23:10 UTC.** The small whole run passed. All tests of the tools folder are green on main (01838d62f) with only this kit's files on top, but for one that can't run on this free machine and doesn't touch the exam (`tools/ci`, the split of the test suite). What is left: the training itself, the page of its file, and a word on the cap.

**The questions, the limits, the sizes and the checks are the fourth exam's, word for word** (`../fourth/PLAN.md`: "The rules are the exam's rules", "A new file of ours in the same exam", "Card tables of its own", "Three steps"). This page has only what is new.

**In plain words.** Our best bot stands on the file `five` since today. Tonight's training makes a new file of the same tree, with four times the practice and finer card groups (1,000 on the flop, 550 on the turn, 200 on the river). This exam asks whether it is better, at $5.00 at the most.

## What is new

| | The fourth exam | **The fifth** |
| --- | --- | --- |
| The new file | `five` | The training's last file, `long-tree-*.bps`. **Its name, bytes, sha256 and card tables come from the training's own record, never typed** (`prepare.py page`). It will be called `four-flopturn` |
| It is held against | `big-tree`, and `big-tree` with today's council | **`five`, and `five` with today's council**, in three steps as before |
| At the strong tables | `big-tree`, the small stranger, our second stranger, the outside bot | **`five` and the same three strangers** |
| Weak tables, attackers, bad files, R+ | | The same |
| Card tables of its own | None | `k200-flopturn`. `five` keeps `k200` in all its seats |
| Counts as a stranger | The three | The three **and `five`**, because it sorts hands in another way. So "strangers alone" says the same as "all strong files". No bar changes |
| Judging seeds | 1,316,722 to 1,316,724 | **1,316,733 (test 1), 1,316,734 (test 2), 1,316,735 (attackers and BR6)** |
| Cap | $4.50 | **$5.00** ("Price", below) |

**`big-tree` doesn't sit.** The fourth exam didn't seat R4 at its strong tables either: when `big-tree` replaced it as our best file, it took R4's seat there. R4 is still on the machine, but only for the known reading that the exam checks itself with. So `five` takes `big-tree`'s seat now, and the number of tables,
hands and errors stays what it was. A seat for `big-tree` as well would be a fifth strong table, about 20 more minutes with the councils, and it would weigh our own family more against the strangers.

**No mends and no thinking, on either side.** Our best bot at a real table is `five` with the council, the thinking and its own mend for very big raises. Here both sides sit without them, as in the fourth exam. The page says so in its answer.

**How bets are read:** `five` and the new file with `tiny-first`, alone and under the council. R+, R4 and the strangers as in every exam before.

## What the answer means, fixed now

| The page says | What we then have |
| --- | --- |
| The new file alone: adopt | It is the better file. New files of ours are then compared with it (`BEST`) |
| The new file with today's council: adopt | The pair beats `five` with the same council. **It changes our best bot only with** the check for holes in its own tree (a job of its own, cap $10.50), its own mend for very big raises, the exam of the whole bot that thinks on free machines, and the owner's yes |
| don't adopt, or not yet with everything played | A no. `five` stays |
| Something is missing, or the exam itself is at fault | No answer about anybody. `five` stays |

No second try on other seeds.

**wide-T's limit says little here, and the card says so:** it won 131 ± 35 less from `five` than from R+, because `five` reads a tiny first bet as a check and R+ doesn't. A new file that is 80 worse than `five` there could still stay under the limit. So its figure is read beside `five`'s -131.

## The chances

From the training's own plan (`../../next_tree/long_training/PLAN.md`), worked out with this exam's judge: **0.66** that the new file is adopted, at the +0.58 ± 0.08 over `five` among strangers that its direct test leads us to expect. **0.38 to 0.49 at its pessimistic end.** Together with the check for holes afterwards 0.48.
A file that is no better passes with a chance of 0.00.

## Price: 50 cents more than last time, and why

| Part | The fourth's page | **What the fourth really took** | **The fifth, expected** |
| --- | --- | --- | --- |
| Start, build, files, known reading, attackers, BR6 | 54 to 57 | about 40 (as in the third exam) | about 40 |
| The files' own tables | 9 | 10.3 | about 10 |
| **The councils' tables** | **91** | **113.0** | **about 118** |
| **The whole run, minutes** | 154 to 157 | about 163 | **about 169, $4.30** |

- **From the fourth exam's own records:** every table wrote down its seconds. The council on `five` thinks longer than on `big-tree` (119 minutes for two of it against 108), because `five`'s tree is larger. In this exam both councils sit on that tree.
- **$4.50 isn't enough:** the machine stops itself a quarter of an hour before the cap's money is gone, so after about 162 minutes. With **$5.00** it is about 181: twelve minutes of room.
- **The owner's yes of 27 December, 21:05 UTC, names $4.50 for this exam** (`../../../MANAGER.md`), and at most $34 for the four runs together. **He was told of the $5.00 at 22:36 UTC on 27 December, with room to say no,** and the run is within his rule for runs of $5 and three hours. The $34 still hold: the direct test took $0.42 of its $2.00, so the four caps come to $32.92.
- **The finer cards are not the reason.** The same council on two small lab files of the same tree, one with the usual groups and one with 1,000 / 550 / 200: 126 and 120 seconds for 96 sessions at `formula`, 123 and 117 at `amateur` (four cores, 27 December). So finer cards don't make it think longer.
- **A Spot stop in the councils' tables may still be too much.** Up to 34 minutes of play are lost then. If the time runs out, the finished tables stay in the bucket and there is no answer yet. Never raise the cap.

**Room:** about 104 of 140 GB on the disk, about 102 of 137 GB in memory. The new file is 5 GB larger than `five`, and `big-tree`'s 16.5 GB stay away.

## Seeds

1,316,733 to 1,316,735, the next free ones of the exam's own range: 1,316,725 to 1,316,732 belong to the exams of the bots that think. They stand in `../../../seeds.json` since 27 December. Nobody opens them before the exam. The small whole run plays on 1,316,654 to 1,316,656, tuning seeds that were used before.

## The four safeguards

- **Trade-offs:** the fourth's table holds. New: `big-tree` doesn't sit, so nobody sees how the new file does against it. Cost to play: none, no limit hangs on it.
- **The free check** is the training's (the lab's 8 sets, `../../shared_tree/LONG.md`), and the small whole run below.
- **Coverage:** four strong files with other menus or other cards, three kinds of weak players, two attackers with bets off the menu. No real people, no attacker who knows the council or plans a whole session.
- **An independent review** is asked for above $10. This run is under that.

## The small whole run

**Passed: 27 December 2026, 21:03 to 22:34 UTC, $0,** on commit 048855d26 (`dry_run.py`). After it no program that a rented machine runs was changed, only pages, tests, the Mac's small steps and how `dry_run.py` finds its neighbour.

- **Who stood in:** for the new file a small one of the long practice with **the real finer cards** (1,000 / 550 / 200 groups, 100 million rounds, card tables of its own). For `five` a small file in its tree with ten card groups.

| What was asked | What came out |
| --- | --- |
| The job from start to end | Exit 0, every step, the scorecards and the answer in words. 89 minutes by the clock, the build among them |
| The stop | One, in the councils' tables. Exit 75, 115 finished files kept, and it went on from them. Nothing finished was played again |
| The exam's checks on itself | "It is sound": the known reading came out the same (-2.95 ± 5.15), the four bad files were refused, `twin` is "the same". No illegal move at any of the 66 tables |
| Who sits | The new file, `five` and R+ in the same sessions. The new file with today's council, `five` with it, the new file, R+ and `five` in the same sessions. `big-tree` nowhere |
| Cards | The new file came with its own tables in every seat, `five` with the other ones, and `five` counts as a stranger |
| The answer | "newer is refused", because the few sessions leave the limits open, and because fcpa6 won 64 ± 18 more from it than from the small R+. **That says nothing about the real file:** it is a small training. The page also says what "our best bot" means here |
| B0 | Played the weak tables of both rows in 96 seconds. Its lines stand on both cards |

**What it didn't test:** the download of the outside bot's 28 GB, which doesn't fit on this free machine. Its small copy, which gives the same answer to every question (`../../outside_bot/SMALL.md`), lay in its place. The download is the same code that ran in the second, third and fourth exam. Also not tested: the speed and the memory at full size.

**The page for launch day:** with a made-up `four-flopturn` in `new_file.json` all tests of the exam, the training and the council stay green, so the small pull request in `LAUNCH.md`, A, gets green checks too.

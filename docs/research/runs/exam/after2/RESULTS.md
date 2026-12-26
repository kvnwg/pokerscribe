# The second rented job of 25 December 2026: what it found

Read by the programs and the bars that were written before the launch (`PLAN.md`). Nothing here adopts, drops or trains a bot.

**In plain words:** our best bot's file fits on a laptop now, and nothing in it changed. The outside bot beats ours only because it bets sizes that ours never learned to answer. Letting ours copy the outside bot at some places isn't worth it: it helps a little against strong players and costs more against weak ones. And training our file for longer doesn't make it better any more.

## 1. `small`: our best bot's file fits on a laptop now (done at about 12:59 UTC)

**16.5 GB became 0.99 GB, 16.7 times smaller, and not one number is different.** The check asked all 8,250,834,215 numbers of the old file in the new one.

It is another way to store `big-tree`, not another bot, so nothing is claimed about its strength. The table to play against it is prepared in `../../small_own_file/`.

## 2. `where`: the outside bot's lead is bet sizes that our file never learned (read at 13:56 UTC)

**In one sentence:** where nobody bets a size that our file doesn't know, our file is ahead of the outside bot's; its whole lead comes from sizes that ours answers badly, most of them before the flop.

B is the outside bot's file. 8,000,000 deals a version and table, every deal six times, bb/100, ± one error.

| | Among five of B | Among five of ours | Together |
| --- | --- | --- | --- |
| **B ahead of `big-tree`** | +1.38 ± 0.11 | +1.09 ± 0.11 | **+1.23 ± 0.10** |
| **What B's foreign sizes cost ours** | +3.14 ± 0.12 | +3.01 ± 0.08 | |

**The test that shows it:** five players who play B, but bet only our sizes. There ours wins 1.95 ± 0.11 and B itself 0.20 ± 0.08. So ours is 1.75 ahead, where it is 1.38 behind as soon as they bet their own sizes.

| Where the foreign size is bet | What it costs | Of it |
| --- | --- | --- |
| **Before the flop** | +2.24 ± 0.08 | **73%** |
| On the flop | +0.71 ± 0.03 | 23% |
| On the turn and river | +0.12 ± 0.01 | 4% |

| Ours borrows B's play | Share of the lead, both tables together | |
| --- | --- | --- |
| **Before the flop** | **+1.26 ± 0.07** | 102%, clear |
| On the flop | +0.03 ± 0.05 | Not seen |
| On the turn | -0.19 ± 0.04 | **Ours is better there** |
| On the river | +0.13 ± 0.04 | Not seen (the two tables disagree) |

- **The lab had said it too, but only in part:** 74% of the lead in sizes, and nearly half of it on the turn and river. At full size the turn and river are no weakness any more. Before the flop is.
- **What the +3.1 isn't:** it holds what we lose by reading a foreign size wrongly, and also what those players lose by using sizes that aren't their own. So it is an upper limit for the first. The next tree's test measures them apart (`../../next_tree/`).
- **For the next tree:** more sizes to answer before the flop, then on the flop. On the turn and river they would hardly pay.

**Should our bot borrow the outside bot's play at some places? No (read at 14:07 UTC).** Minus our file alone, bb/100, on the same cards: two million fresh deals among strong files, 40,000 sessions at the three weak kinds, 4,000 at the folk's open people, 400,000 deals of the attacker.

| Ours asks B | Among strong files | The exam's three weak kinds | The folk | fcpa6 wins more than from ours |
| --- | --- | --- | --- | --- |
| Always (that is B) | +0.68 ± 0.18 | **-2.64 ± 0.18** | -7.82 ± 1.15 | about +2.3 |
| Before the flop | +0.73 ± 0.14 | **-2.64 ± 0.14** | -5.74 ± 0.94 | +1.83 ± 0.63 |
| Before the flop, but where somebody limped | +0.75 ± 0.14 | **-1.70 ± 0.13** | -0.96 ± 0.76 | +1.87 ± 0.62 |
| Before the flop, on the flop and the river | +0.91 ± 0.17 | **-2.55 ± 0.17** | -7.90 ± 1.12 | +4.24 ± 0.72, **out** |
| On the flop and the river | -0.48 ± 0.13 | -0.01 ± 0.13 | -3.70 ± 0.94 | +4.51 ± 0.65, **out** |
| **After a size that ours doesn't know** | +0.18 ± 0.06 | **-2.14 ± 0.16** | -4.86 ± 1.04 | +1.42 ± 0.66 |

- **By the rule written before the launch the idea is closed:** no version is ahead among strong files without being behind at the weak ones. Each one that wins up to 0.9 among strong files loses 1.7 to 2.6 at the weak tables.
- **A caution for the next tree:** B knows the sizes that ours misreads, and still wins 2.1 less from weak players after them. Perhaps only because B is the poorer file against weak players in general. The next tree's test has to look at weak tables too.
- **Our play before the flop is worth something:** it wins 2.6 ± 0.1 more from weak players than B's.
- On the river alone B's play wins 0.85 ± 0.08 more at the weak kinds and 1.8 ± 0.5 from the folk. Nobody asked for that beforehand, and it is one figure out of about forty. A hint, nothing more.

## 3. `longer`: more hours of training don't pay any more (read at 15:18 UTC)

**The rule says DON'T BUY.** Our last training kept its file after 409, 818, 1,128 and 1,438 million rounds. All four sat in the same seat, on the same cards, at nine tables of the exam. bb/100, ± one error:

| Over the file after 818M | after 409M | after 1,128M | after 1,438M, our best bot's |
| --- | --- | --- | --- |
| **Among the three strangers** | -0.09 ± 0.02 | -0.01 ± 0.02 | **-0.02 ± 0.02** |
| **At the three weak kinds** | -0.15 ± 0.05 | +0.00 ± 0.04 | **+0.08 ± 0.04** |

- **The first half of the training did nearly everything.** From 409 to 818 million rounds the file still gained 0.09 among strangers. The next 620 million brought nothing there. Last over second plus two errors is +0.02, far under the +0.20 the rule asks for (its fourth line).
- At the weak kinds the last file is a little ahead, most at `amateur` (+0.15 ± 0.08). That is far under the +0.5 the rule asks for.
- **So four more hours for `big-tree` (about $8.70) aren't bought, and the next training of this kind is the short one:** 818 million rounds, cap $7.50 instead of $9.50 (`../../next_tree/`).
- **What it says about our bot:** on this tree and these 200 card groups the training is as good as finished. More strength has to come from another tree, or other card groups, not from more hours.
- Seed 1,316,658, one of the exam's tuning seeds. The whole table is at the end of `results/page.txt`.

## 4. The job itself

- **$2.18 of the $4 cap.** Seven minutes to come up, one for the small file, 67 for `where` (55 were planned), 13 for `longer`. No Spot stop, no step failed.
- `results/page.txt` is the reader's page, `results/after-small--check.json` the small file's check. `results/raw.tar.xz` holds all 55 result files with every row (10.5 MB, sha256 `2d0151a7...`). The page printed again from them is the same to the last line.
- **One thing went wrong, and it wasn't the job:** only the watching program kept the laptop awake, so the laptop fell asleep when the job was done, for 55 minutes, and the next job could not be launched. `../../../MANAGER.md` says how that is avoided.

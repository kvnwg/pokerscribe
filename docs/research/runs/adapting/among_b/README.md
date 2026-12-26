# The word `tiny-bets` among five of the outside bot: nothing changes, not one hand

26 December 2026, 07:51 UTC, $0, offline. Asked for by the manager for the page [`../README.md`](https://github.com/kvnwg/pokerscribe/blob/claude/people-kind-1/docs/research/runs/adapting/README.md) (branch `claude/people-kind-1`). It adopts nothing.

**In plain words:** our bot's book can be told to take a tiny bet for a check. That repairs a hole that ordinary people can use. Does the repair cost anything against a strong stranger? **No, exactly nothing: in 15 million hands both versions played every hand the same.** The strong stranger never makes a tiny bet, so the repair is never needed there.

| Five of the outside bot | Hands for each version | Plain file | With `tiny-bets` | The difference |
| --- | --- | --- | --- | --- |
| The 300 sessions that were asked for | 90,000 | -3.14 ± 3.08 | the same | 0 |
| All | 15,000,000 | -1.270 ± 0.245 | the same | **0, in every piece** |

bb/100, ± one standard error, a session of 300 hands as the unit. No illegal move. The plain file's figure agrees with the known one (-1.23 ± 0.10, `../../outside_bot/WHERE.md`).

- **Why exactly 0:** the outside bot's tree has two bets after the flop, half the pot and the pot, and all in (`../../outside_bot/COUNCIL_ON_B.md`). The word only touches a bet or raise that lies nearer to a check than to our file's smallest one, under about a seventh of the pot, and never an all-in.
- **Is the word really switched on in this program?** Yes. The same command at the weak tables, 100 sessions each at other session numbers (290,000 on), changed 35 sessions among the learned people and 14 among the amateurs. (It changed none among the formula players.) Only the count was read there: what the word wins or costs at weak tables is judged by its author's own plan.
- **What this can't say:** nothing about a strong player who does make tiny bets. The outside bot's biggest file has other sizes, but none under a third of the pot either (`../../outside_bot/BIGGEST.md`).

**How:** `play.sh` with the program `exam` of commit 67cd302a1, `big-tree-small` (sha256 05a2ae68...) and the outside bot's small file (`plcp:`, so without its servers; no answer differs). Seed 1,316,640, sessions 300,000 to 349,999. The size was fixed at 07:46:39 UTC, before anything was read: it is more than the 300 sessions asked for, because they took a tenth of a minute. `read.py` adds up `rows/`.

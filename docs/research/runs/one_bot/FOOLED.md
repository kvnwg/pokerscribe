# Can somebody fool the notes of the bot that sits the exam? (26 December 2026, $0)

**Status: the rule, written before the first counted hand. Nothing here adopts a bot.**

## In plain words

Our council watches the others and trusts its notes. A clever cheat could play like a beginner for a few hands, until the council believes it, and then hit back. We know what that brings him against today's best bot. Now a thinker, `C`, plays under the council. **Does the cheat get more out of the new bot than out of today's best?** If he doesn't, the thinker opened no new hole.

## Who plays

| | |
| --- | --- |
| The bot | `C` under today's council, as it sits the exam: `both:council:FILE&salt=1&home=seat&pays=0.06&credit=7.5\|over:streets=river&blind=0.2&known=0.01@blueprint:FILE`, FILE = `big-tree`, read by `never-all-in+near-all-in+tiny-first` |
| Beside it, on the same cards | the council alone (today's best), its notes fooled in the same way; and `C` with shut notes |
| Who strikes | `trap6`, the strongest strike known, and `fcpa6`. They know the file, the search, the council, its notes and which bots are open. They don't see cards |
| The fooled notes | Somebody checks and calls up to one blind (`small:1`) at five councils until at least three are open. **The same notes as in `safety.sh`**, made again with the exam's reading: byte for byte the same file. All 40 sessions now, not 16. In every one of them all five councils are open |
| How much | 40 sets of notes with 300 hands each for each attacker: 24,000 hands. For `full` it was 16 sets with 100 |
| Among thinkers | The council, and the council with `C`, among five that think as `C` and have no council: 60 sessions of 300 hands |
| The program | The engine of commit 2e1f8689b, which plays the exam |
| Seeds | 1,319,493 the strikes, 1,319,494 among thinkers, 1,319,495 practice, never counted. The same cards for `D` afterwards |

## What is read, once, for each attacker

In big blinds a hand, by the forks. e is one error over the 40 sets of notes.

- **M:** what he wins more from five fooled bots with `C` than from five fooled councils alone. This is the question.
- **S:** what fooling is worth to him at `C`: five fooled ones less five with shut notes. **S0:** the same at the council alone.
- **8 of 100 hands are open** at most in a planned session (`../council/planner/README.md`: 7% to 8%). So over a session a trick is worth at most 8 times its figure in bb/100. The limit is 5 bb/100, the one the council itself was measured by.
- **An open hand costs a faker 0.30** (5 councils times the price of 0.06).

| Line, for both attackers, `odd` 0 and no set missing | |
| --- | --- |
| 1. Not more than from today's best | 8 x (M + 1.645 e) is below 5 |
| 2. Fooling isn't worth much | 8 x (S + 1.645 e) is below 5 |
| 3. The price still holds | S isn't above 0.30 by two errors. If it is, then M must not be above 0 by two errors: whoever gets no more out of `C` than out of today's best gets no more by paying again and again either. Then the price is today's council's trouble, and the page says so |

- **Passed (`"holds": true`):** all three lines, for both attackers.
- **Failed (`"holds": false`):** 8 x (M - 1.645 e) or 8 x (S - 1.645 e) is above 5, or line 3 breaks.
- **Still open (`"holds": false`):** anything else.
- The sentence for the exam's page is printed by `read_fooled.py`, in the form the kit wants (`"somebody who fools the notes"`).
- **Said beside it, deciding nothing:** S0 against 0.30, because that is about today's best bot; the table among thinkers (how often would the council make another move than the file, and what does that win or lose there?). That table isn't exact: in the play-outs the five go on as the file.

## What it can't say

- Somebody who plans a whole session against exactly this bot, and other ways of acting weak.
- Whether acting weak costs him less against a bot that thinks. The council's account is the same and books by the file.
- Another candidate. `D` gets the same test afterwards, by the same three lines, with 50 hands for each set of notes on the same cards (it thinks for much longer) and 8 sessions of 150 hands among thinkers.

## `full` won't sit, so its test stopped

At the manager's word (26 December, 10:28 UTC) the replay for `full` was stopped with 24 of 32 sets: `trap6` whole, `fcpa6` 8 of 16. Its rows lie **unread** in `safety/full-again/`, the first ones in `safety/rows.tar.gz`. No figure of them was looked at.

## Start

```text
BOT=C BIN=~/thinker-practice/engine/target/release/examples bash docs/research/runs/one_bot/fooled.sh      # BIN: the engine at commit 2e1f8689b, examples forks (crate exam) and warm (council)
python3 docs/research/runs/one_bot/read_fooled.py C ~/one-bot/fooled/C
```

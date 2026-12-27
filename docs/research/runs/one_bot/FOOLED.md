# Can somebody fool the notes of the bot that sits the exam? (26 December 2026, $0)

**Status, 27 December, 08:16 UTC: `C` passed, `D` passed, and the new bot, `five` with `D`'s thinking, passed. Each was read once, by the same rule. Nothing here adopts a bot.** The rule below was written before the first counted hand.

## In plain words

Our council watches the others and trusts its notes. A clever cheat could play like a beginner for a few hands, until the council believes it, and then hit back. We know what that brings him against today's best bot. Now a thinker, `C`, plays under the council. **Does the cheat get more out of the new bot than out of today's best?** If he doesn't, the thinker opened no new hole.

## The answer for `C`: passed

**In plain words: no. The cheat gets a little less out of the new bot than out of today's best bot.** The thinker opened no new hole. But fooling the notes still pays a little with the stronger of the two strikes, about as it does against today's best.

What the attacker wins more a hand than from five plain files, in big blinds, on hands with open notes. 40 sets of notes, 12,000 hands for each attacker, `odd` 0:

| | `trap6` | `fcpa6` |
| --- | ---: | ---: |
| `C` with shut notes | -0.147 ± 0.025 | -0.076 ± 0.016 |
| `C` under the council, fooled | +0.264 ± 0.035 | +0.154 ± 0.044 |
| The council alone (today's best), fooled: **S0** | +0.368 ± 0.037 | +0.177 ± 0.041 |
| **M:** `C` less today's best, both fooled | **-0.105 ± 0.030** | **-0.023 ± 0.013** |
| **S:** what fooling is worth to him at `C` | +0.411 ± 0.034 | +0.230 ± 0.048 |

| Line | `trap6` | `fcpa6` | |
| --- | ---: | ---: | --- |
| 1. 8 x (M + 1.645 e), below 5 bb/100 | -0.44 | -0.02 | Holds |
| 2. 8 x (S + 1.645 e), below 5 bb/100 | +3.74 | +2.47 | Holds |
| 3. S not above 0.30 by two errors, or else M not above 0 by two errors | S is above, M isn't | S isn't above | Holds |

- **Line 3 held for `trap6` only by its second half.** Fooling is worth 0.41 a hand there and costs him 0.30. So against `C` it pays about 0.11 a hand on the open hands, some 0.9 bb/100 over a session. The reason is that an honest attacker does worse against `C` than against today's best (-0.147, there 0), so he has more to win back. In all he still takes less from `C`.
- **Today's best has the same trouble:** S0 is 0.368 ± 0.037 against the price of 0.30, 1.8 errors above it. That isn't clear by our bar, but the price (`pays=0.06`) looks a little too low for `trap6`. That is a matter for the council's next version, not for `C`.
- **By the chips the same signs:** M -0.14 ± 0.05 and -0.12 ± 0.04.
- **Among five that think as `C`** (60 sessions, 18,000 hands, decides nothing): the council never opened, so alone it plays as the file (+0.00). With `C` it wins +2.68 ± 0.36 bb/100 more than the file.
- A second small program, written apart from the reader, gives the same M, S and S0.
- Rows: `fooled/C/rows.tar.gz`. Engine 2e1f8689b, 10:31 to 12:15 UTC, $0.

For the kit's settings (`"somebody who fools the notes"`):

```json
{"holds": true, "said": "passed, 40 sets of fooled notes: trap6 wins -0.10 ± 0.03 big blinds a hand more from it than from today's best with the same fooled notes (at most -0.4 bb/100 over a session, 5 allowed); fcpa6 wins -0.02 ± 0.01 big blinds a hand more from it than from today's best with the same fooled notes (at most -0.0 bb/100 over a session, 5 allowed)."}
```

## The answer for `D`: passed

**In plain words: the bot that thinks on every street gives the cheat no more than today's best bot does.** It isn't better than `C` at this either. Fooling the notes pays about as much as before.

The same table as for `C`: 40 sets of notes, 6,000 hands for each attacker (the first half of `C`'s cards), `odd` 0:

| | `trap6` | `fcpa6` |
| --- | ---: | ---: |
| `D` with shut notes | -0.148 ± 0.041 | -0.119 ± 0.041 |
| `D` under the council, fooled | +0.278 ± 0.065 | +0.183 ± 0.071 |
| The council alone (today's best), fooled: **S0** | +0.376 ± 0.051 | +0.177 ± 0.055 |
| **M:** `D` less today's best, both fooled | **-0.098 ± 0.081** | **+0.005 ± 0.063** |
| **S:** what fooling is worth to him at `D` | +0.426 ± 0.063 | +0.302 ± 0.082 |

| Line | `trap6` | `fcpa6` | |
| --- | ---: | ---: | --- |
| 1. 8 x (M + 1.645 e), below 5 bb/100 | +0.29 | +0.87 | Holds |
| 2. 8 x (S + 1.645 e), below 5 bb/100 | +4.23 | +3.49 | Holds, for `trap6` with little to spare |
| 3. S not above 0.30 by two errors, or else M not above 0 by two errors | S is above by 2.0 errors, M isn't | S isn't above | Holds |

- **"No more" is known less sharply than for `C`.** The errors of M are 0.06 to 0.08 a hand, two to five times `C`'s. A difference of 0.1 a hand (0.8 bb/100 over a session) could hide here.
- **By the chips the same picture:** M -0.13 ± 0.12 and -0.14 ± 0.10.
- **About `D` without the patch for big raises and with the council's old gate.** If `D` sits with `raises=average`, or with the patch, this answer isn't about that bot. The new gate met attackers only without a thinker (`../council/own_plan/`, `trick`).
- A second small program, written apart from the reader, gives the same M, S and S0.
- **Among five that think as `D`** (12 sessions, 1,800 hands, decides nothing): the council never opened, so alone it plays as the file (+0.00). With `D` it wins +6.01 ± 1.41 bb/100 more than
  the file. That isn't exact: in the play-outs the five go on as the file.
- Rows: `fooled/D/rows.tar.gz`. Engine 2e1f8689b with the faster search, 12:34 to 16:42 UTC with a restart at 12:49, $0.

For the kit's settings:

```json
{"holds": true, "said": "passed, 40 sets of fooled notes: trap6 wins -0.10 ± 0.08 big blinds a hand more from it than from today's best with the same fooled notes (at most +0.3 bb/100 over a session, 5 allowed); fcpa6 wins +0.01 ± 0.06 big blinds a hand more from it than from today's best with the same fooled notes (at most +0.9 bb/100 over a session, 5 allowed)."}
```

## The answer for `five`: passed

**In plain words: no. The cheat gets no more out of the new bot because it thinks.** Fooling the notes pays about as much as it did against `D` on our old file, and the council's price still holds.

What the attacker wins more a hand than from five plain files (`five` itself), in big blinds, on hands with open notes. 40 sets of notes, 6,000 hands for each attacker, `odd` 0:

| | `trap6` | `fcpa6` | Beside it: `D` on `big-tree` |
| --- | ---: | ---: | ---: |
| The new bot with shut notes | -0.194 ± 0.043 | -0.147 ± 0.036 | -0.148, -0.119 |
| The new bot, fooled | +0.211 ± 0.065 | +0.147 ± 0.063 | +0.278, +0.183 |
| The council alone on `five`, fooled: **S0** | +0.320 ± 0.060 | +0.198 ± 0.064 | +0.376, +0.177 |
| **M:** the new bot less the council alone, both fooled | **-0.109 ± 0.075** | **-0.051 ± 0.056** | -0.098, +0.005 |
| **S:** what fooling is worth to him at the new bot | +0.405 ± 0.073 | +0.294 ± 0.063 | +0.426 ± 0.063, +0.302 ± 0.082 |

| Line | `trap6` | `fcpa6` | |
| --- | ---: | ---: | --- |
| 1. 8 x (M + 1.645 e), below 5 bb/100 | +0.11 | +0.33 | Holds |
| 2. 8 x (S + 1.645 e), below 5 bb/100 | +4.20 | +3.18 | Holds, for `trap6` with little to spare |
| 3. S not above 0.30 by two errors, or else M not above 0 by two errors | S isn't above (1.4 errors) | S isn't above | Holds |

- **How sharp it is:** the errors of M are 0.06 to 0.08 a hand, as for `D`. A difference of 0.1 a hand (0.8 bb/100 over a session) could hide here.
- **By the chips the same picture:** M -0.14 ± 0.11 and -0.15 ± 0.11.
- **The old warning stays:** against `trap6` fooling is worth 0.41 a hand and costs him 0.30. That isn't clear by our bar, but it is the third bot in a row where it looks so (`C` 0.41, `D` 0.43). The council's price (`pays=0.06`) looks a little too low for `trap6`. That is a matter for the council's next version.
- **It is about the bot as it sits its exam:** without the mend for very big raises and without the council's guess of the cards. With one of them it is another bot, and this answer isn't about it.
- **Among five that think as the bot does** (12 sessions, 1,800 hands, decides nothing): the council never opened, so alone it plays as the file (+0.00). With the thinking it wins +3.13 ± 1.33 bb/100 more than the file.
- A second small program, written apart from the reader before the reading, gives the same M, S and S0.
- Rows: `fooled/five/rows.tar.gz`. Engine 005f4eb0c, 03:17 to 08:16 UTC with a restart at 03:26 (whole rows kept, the four in play begun again), $0.

For the exam's settings (`kit/settings-FIVE.json`, `"somebody who fools the notes"`):

```json
{"holds": true, "said": "passed, 40 sets of fooled notes: trap6 wins -0.11 ± 0.07 big blinds a hand more from it than from the council alone on the same file, its notes fooled (at most +0.1 bb/100 over a session, 5 allowed); fcpa6 wins -0.05 ± 0.06 big blinds a hand more from it than from the council alone on the same file, its notes fooled (at most +0.3 bb/100 over a session, 5 allowed)."}
```

## The plan for `five`, the new bot (written on 27 December, before its first counted hand)

**In plain words:** `five` is our new file. With today's council and `D`'s thinking it sits its big exam now. Can a cheat who plays like a beginner first, and fools the council's notes, get more out of this bot because it thinks? The exam's page can't say "ready to adopt" before this is played.

| | |
| --- | --- |
| The bot | `five` (its small form, sha256 8853ca44...), read as in the exam, under today's council, with `D`'s thinking. The names are those of the exam's `kit/settings-FIVE.json`, every word written out. **Without** the mend for very big raises and **without** the council's guess of the cards, as the bot sits there |
| Beside it, on the same cards | the council alone **on the same file**, its notes fooled in the same way; and the thinker with shut notes |
| Who strikes | `trap6` and `fcpa6`, as before. They know the file `five`, the search, the council, its notes and which bots are open |
| The fooled notes | Made again with `five` as the council's file: the same beginner (`small:1`), the same 40 sessions of cards. In all 40 all five councils are open, 35 times after 5 hands and 5 times after 10 (`fooled_slots_five.txt`; sha256 of the notes 4f0c2464...) |
| How much | As for `D`: 40 sets of notes with 150 hands each for each attacker, 12,000 hands. Among five that think as the bot does: 12 sessions of 150 hands |
| The program | The exam's own engine, 005f4eb0c, for every row |
| Seeds | 1,319,967 the strikes, 1,319,968 among thinkers, 1,319,969 practice, never counted |

- **M** is what he wins more from five fooled bots than from five fooled councils alone on `five`. **S** is what fooling is worth to him at the bot: five fooled ones less five with shut notes. **S0** is the same at the council alone: five fooled councils on `five`.
- **The rule is the one below ("What is read, once, for each attacker"), word for word:** the same three lines for both attackers, `odd` 0, no set missing. Where it says "today's best", here it means the council alone on `five`.
- **Beside it, deciding nothing:** S of `D` on `big-tree`, +0.426 ± 0.063 (`trap6`) and +0.302 ± 0.082 (`fcpa6`). So one sees whether fooling pays more at the new file.
- **It is read once,** by `read_fooled.py five`, when all 40 sets are there.

**Is it the same program?** Yes, checked before the first counted hand:

- With this engine `D`'s practice hands on `big-tree` give the old engine's figures to the last digit (2e1f8689b, from before the faster search): 280 hands, both attackers and the thinkers.
- With the council's words written out it makes `big-tree`'s old notes again, byte for byte (367e56dd...), and the same 40 sets.

```text
BOT=five BIN=(the examples folder of the engine 005f4eb0c) bash docs/research/runs/one_bot/fooled.sh && python3 docs/research/runs/one_bot/read_fooled.py five ~/one-bot/fooled/five
```

## The same question for `D` that also hears the council's guess: played, read elsewhere

The guess stayed on the last card alone. 40 sets of notes on fresh cards, from the engine d2c4cd9fd: sets 0 to 19 on claude/cheaper-safety-1, sets 20 to 39 here (`../council_guess/safe-river/`). The rule and the answer stand on that branch: `../council_guess/README.md`, "Safety", read once with `safe.py`.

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
- Another candidate. `D` gets the same test afterwards, by the same three lines, on the same cards. Its size is in the next section.

## The size for `D`, changed before its first counted hand (12:26 UTC)

| | First plan | Now |
| --- | ---: | ---: |
| Hands for each set of notes and attacker | 50 | **150** (the first half of `C`'s cards) |
| Sessions of 150 hands among five that think as `D` | 8 | **12** |

- **Why:** `C`'s rows show the noise. With 50 hands a set, the error of S would be about 0.11, and then line 2 could hardly come out for a bot like `C` (S 0.41, the most that passes 0.44). With 150 it is about 0.05 to 0.06.
- **What makes it possible:** the faster search of `claude/weak-seats-1`. The engine is 2e1f8689b, as before, with the two files `flop.rs` and `live.rs` as commits 3ada7d042 and e607d24be change them, nothing else. On practice cards it has to give the old engine's figures to the last digit before a counted hand is played.
- **The rule stays**, all three lines and every number in it. The council alone is taken from `C`'s rows on the same hands.
- `D` is `streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01`, without the patch for big raises and without the council's new gate for raises. If one of them is switched on in `D`'s exam, this answer isn't about that bot.

## `full` won't sit, so its test stopped

At the manager's word (26 December, 10:28 UTC) the replay for `full` was stopped with 24 of 32 sets: `trap6` whole, `fcpa6` 8 of 16. Its rows lie **unread** in `safety/full-again/`, the first ones in `safety/rows.tar.gz`. No figure of them was looked at.

## Start

```text
BOT=C BIN=~/thinker-practice/engine/target/release/examples bash docs/research/runs/one_bot/fooled.sh      # BIN: the engine at commit 2e1f8689b, examples forks (crate exam) and warm (council)
python3 docs/research/runs/one_bot/read_fooled.py C ~/one-bot/fooled/C
BOT=D BIN=(the engine with the faster search) bash docs/research/runs/one_bot/fooled.sh && python3 docs/research/runs/one_bot/read_fooled.py D ~/one-bot/fooled/D ~/one-bot/fooled/C
```

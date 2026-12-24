# The council's exam: does the council on R4 beat R4 alone?

**The question.** The council (`engine/crates/council`) plays R4's strategy and leaves it when copies of weaker players say that another move
wins more. Is R4 with the council better than R4 alone? **Not launched. Two things are missing: its settings (`settings.json`, filled by its own session
once they are frozen) and the owner's decisions below.** After that the launch takes minutes (`LAUNCH.md`).

**Which council.** Only the version *with memory* is left: it keeps notes on each player, and a gate stays shut until somebody looks weak. The version without memory is out by
its own session's rule, because no weight of the hedge makes it safe against fcpa6 (`../../council/PLAN.md`, "The heavier hedge's result"). Here it would very probably fail twice: at fcpa6, and
at the other seating (below).

## Needs a decision (the owner)

1. **Is it enough that the attackers never see the council itself?** They are strangers in every hand, so its notes stay empty and they play against R4. The
   lab has played the attack that the exam can't: somebody who knows the council limps at every chance for 5 hands, then strikes. That wins **18.4 ± 4.3 bb/100 more**
   over the session, and the council's own line is 5. *My advice:* pay for this exam only if this sentence is worth having: "R4 with the council wins more from weaker
   players and loses nothing to strong ones, as long as nobody plays against the council on purpose." If the council must also hold against somebody who knows it, no exam
   is needed: the lab has already said no. The config is refused until the owner's word stands in `settings.json`.
2. **The cap: $5.** Expected $2.90. The usual sizes would cost about $18.
3. **What "today's best" is after an adoption.** *My advice:* the bot is then R4 with the council. But new files go on being compared with R4 alone, file against
   file, and `BEST` stays `r4`. When a new file is adopted, the council sits this exam again on top of it. Otherwise
   every new file would have to beat a council that it could use itself.

## What sits it

| What | Setting |
| --- | --- |
| The version | The council on R4, with memory. Its session names the exact settings |
| Today's best | R4 alone, in the same seat on the same cards. A win is a win over it |
| The fixed file | R+, in the same seat too. The attackers are read against it |
| Strong files | R4, the small stranger, the outside bot, our second stranger. Both seatings |
| Weak tables | The three kinds, new players every session. The seven old tables, reported |
| Attackers | fcpa6 100,000 deals, wide-T 22,000. No BR6 |
| Judging seeds, never used | 1,316,716 (test 1), 1,316,717 (test 2), 1,316,718 (attackers) |

The rules and the limits are the exam's own (`engine/crates/exam/README.md`). Nothing in them is changed. The questions a council raises that a plain file doesn't are
answered in `QUESTIONS.md`.

| Question | What it asks of the council |
| --- | --- |
| 1. Strong files | Does it stay out of the way? It isn't made to win here. A loss of 0.75 bb/100, error included, refuses it |
| The other seating | Five councils and one strong file: does that one win more than from five R4s? By more than 0.75, error included, refuses it. In the lab: 0.00 for a copy of our file (60 sessions), -0.35 ± 0.22 for a stranger (24). *Without* memory it was +8.2 ± 1.6 and +4.4 ± 2.1, and a heavier hedge didn't help |
| 2. Weak tables | What it is made for. Here it has to win |
| 3. Attackers | Nothing about the council (decision 1). It asks again whether R4 is safe |

## What each verdict means, fixed now

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt | It clearly beats R4 alone, twice on fresh cards, and breaks no limit | The bot is R4 with the council. The sentence about fakers below goes with every word about it |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win | R4 alone stays. The council isn't tried again with other settings on these seeds |
| not yet | Something is missing, or a figure is too loose to say | No answer. R4 alone stays. More cards only with a new plan |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**With every verdict stands what the exam can't see**, printed by the page itself (`beside` in the config):

- **Somebody who knows the council and fakes weakness doesn't sit here.** What the lab found, bb/100 over a session (the council's own line is 5):
  after acting weak for 10 hands +6.5 ± 1.8, after limping at every chance for 5 hands +18.4 ± 4.3. The notes stood still while the attacker struck, so this is on the
  high side. The figure for the frozen settings comes into `settings.json`.
- **"Passed the attackers" is a sentence about R4 and not about the council.** The page says it in those words.
- **The weak players are of the same three ideas as the council's own models**: formulas, written habits, players learned from hands. The numbers and the
  recorded hands are others (`engine/crates/council/data/README.md`), but the ideas aren't. So a win there is a win over players it can
  picture. The seven old tables stand beside it.

## The chances

Six guesses about the truth, 4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`).

| The truth | Over R4: weak tables, strangers | fcpa6 | Adopted | Refused | Not yet | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. With memory, as the lab and the paid test read it | +13.7, -0.5 | -0.3 | **0.78** | 0.22 | 0.00 | strangers 0.18, the other seating 0.03, wide-T 0.02 |
| 2. The same, but it loses nothing to strangers | +13.7, +0.0 | -0.3 | **0.96** | 0.04 | 0.00 | the other seating 0.03, wide-T 0.02 |
| 3. The same, but it loses 0.8 to strangers | +13.7, -0.8 | -0.3 | **0.00** | 1.00 | 0.00 | strangers 1.00, strong files 0.45, the other seating 0.03, wide-T 0.02 |
| 4. As 1, but half of the gain at the weak tables | +6.8, -0.5 | -0.3 | **0.78** | 0.22 | 0.00 | strangers 0.19, the other seating 0.02, wide-T 0.02 |
| 5. As 1, but one strong file wins 1 more from five of it | +13.7, -0.5 | -0.3 | **0.00** | 1.00 | 0.00 | the other seating 1.00, strangers 0.18, wide-T 0.02 |
| 6. Without memory, as in the lab (for the record) | +15.8, +1.3 | +14.9 | **0.00** | 1.00 | 0.00 | the other seating 1.00, fcpa6 1.00 |

**The strangers decide.** Case 1, but at strangers it is really so much worse than R4: 0.0: 0.95, 0.2: 0.96, 0.4: 0.93, 0.5: 0.80, 0.6: 0.39, 0.7: 0.07, 0.8: 0.00

**Over everything that the paid test leaves open there (-0.5 ± 0.4): 0.54**

- **The weak tables aren't in doubt.** The council wins there clearly in every case.
- **About one in two, because the limit is close to what it seems to lose.** At strangers the paid test read -0.5 ± 0.4 and this lab -0.6 ± 0.5. Both were small strangers. The limit is
  0.75, error included. The exam's outside bot and our second stranger have never met the council.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. **About 1.9 hours and $2.90. Cap $5** (3.3 hours). These are smaller sizes than a plain file's, because the council thinks for
thousandths of a second where a file needs millionths. What that costs in certainty, and the sum: `QUESTIONS.md`.

A small whole run of the job, $0, stands in `QUESTIONS.md`.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| Fewer sessions than usual | Nothing in play. More good councils get no yes (above) | The limits count the error |
| No BR6, and attackers with empty notes | Up to about 18 in the lab, against somebody who knows the council. **Over the line of 2** | Nothing in the exam. Decision 1 |
| A council made for weaker players at strong tables | About 0.5 | The limit at strangers, error included |

**Coverage.** Four strong files with other menus or other cards, weak players of three kinds and seven old bots, two attackers with bets off the menu. Nobody who changes
during a session, nobody who knows the council, no real people.

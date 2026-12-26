# The council's exam: does the council on R4 beat R4 alone?

**25 December 2026: not needed any more.** The council passed the exam on the outside bot's file and on `big-tree`, today's best (`../next/RESULTS.md`). Its seeds, 1,316,716 to 1,316,718, were never played. **24 December, 13:13 UTC: on hold.** The next exam is `../outside/` (#362). This kit is kept for the council on R4. The council's code changes on main from today on, so step 2 of `LAUNCH.md` will
say `THE COUNCIL CHANGED`, and rightly so: whoever launches this kit later freezes the council again first, and fills `settings.json` from that freeze.

**The question.** The council (`engine/crates/council`) plays R4's strategy and leaves it when copies of weaker players say that another move
wins more. Is R4 with the council better than R4 alone? **Not launched. Its settings are frozen (`../../council/FROZEN.md`,
24 December, 10:35 UTC) and stand in `settings.json`. Only the owner's word is missing (below).** After that the launch takes minutes (`LAUNCH.md`).

**Which council.** The one *with memory* at a hedge of 0.3: it keeps notes on each player, and a gate stays shut until somebody looks weak. 12 models of each kind, no time limit.
**The file underneath is R4, not R+.** The council's own page says "best the exam's fixed file, R+", and the manager's session asked. I agree with R4, for three reasons. The owner's question is whether the bot gets better, and
the bot is R4 since this morning. A council on R+ would have to beat R4 with a weaker file, and a win or a loss would mix two things. And its paid test at full size was on R4. What that page wants
is kept: plain R4 plays in the same seat on the same cards, so every difference to it comes from the council. R+ stays the fixed file.
The version without memory is out for good: whatever its hedge, fcpa6 wins 11 to 15 bb/100 more from it, and the exam allows 10 (`../../council/PLAN.md`).

## Needs a decision (the owner)

1. **Is it enough that the attackers never see the council itself?** They are strangers in every hand, so its notes begin empty and they nearly always play against R4. The
   lab has played the attack that the exam can't: somebody who has our file and knows the council limps at every chance for 5 hands, then strikes. That wins **18.4 ± 4.3 bb/100 more**
   over the session from five councils, so about 3.7 from each. The council's own line is 5 for all five. From each truly weak player one council wins about 3.3 more
   (16.4 ± 0.5 from five, in the lab). By that sum it pays as long as fewer than about 45 in 100 of the players who look weak are fakers. *My advice:* pay for this exam only if this sentence is worth having: "R4 with the council wins more from weaker
   players and loses nothing to strong ones, as long as nobody plays against the council on purpose." If the council must also hold against somebody who knows it, no exam
   is needed: the lab has already said no. The config is refused until the owner's word stands in `settings.json`.
2. **The cap: $5.** Expected about $3.30. The usual sizes would cost about $18. `MANAGER.md` records the owner's yes to $5 *if the council passes its free test*. It is over its own line against somebody
   who knows it (18.4, the line is 5), so that yes doesn't settle question 1.
3. **What "today's best" is after an adoption.** *My advice:* the bot is then R4 with the council. But new files go on being compared with R4 alone, file against
   file, and `BEST` stays `r4`. When a new file is adopted, the council sits this exam again on top of it. Otherwise
   every new file would have to beat a council that it could use itself.

## What sits it

| What | Setting |
| --- | --- |
| The version | The council on R4, with memory, as frozen in `../../council/FROZEN.md` |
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
| The other seating | Five councils and one strong file: does that one win more than from five R4s? By more than 0.75, error included, refuses it. In the lab: 0.00 for a copy of our file (60 sessions), -0.35 ± 0.22 for a stranger (24) |
| 2. Weak tables | What it is made for. Here it has to win |
| 3. Attackers | Nothing about the council (decision 1). It asks again whether R4 is safe |

## What each verdict means, fixed now

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt | It clearly beats R4 alone, twice on fresh cards, and breaks no limit | The bot is R4 with the council, for tables of weaker players. Its label: "Wins about 3 bb/100 from each weak player. Somebody who has our file and knows this rule can take about as much back. Off when that is possible." |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win | R4 alone stays. The council isn't tried again with other settings on these seeds |
| not yet | Something is missing, or a figure is too loose to say | No answer. R4 alone stays. More cards only with a new plan |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**With every verdict stands what the exam can't see**, printed by the page itself (`beside` in the config), for five opponents and for one. First comes the label above, word for word from the council's own
page (`../../council/FOR_THE_EXAM.md`), also beside a refusal:

- **Somebody who has our file, knows the council and fakes weakness doesn't sit here.** What the lab found, bb/100 over a session (the council's own line is 5):
  after acting weak for 10 hands +6.5 ± 1.8, after limping at every chance for 5 hands +18.4 ± 4.3. The notes stood still while the attacker struck, so this is on the
  high side.
- **All those figures are for five councils or five weak players together.** For one opponent it is about a fifth. For the faker that is a guess and
  maybe too low, because among weak players the gate is open more often (`QUESTIONS.md`, "For one opponent").
- **"Passed the attackers" is a sentence about R4 and not about the council.** The page says it in those words. In the small whole run 9 of 4,000 deals changed at fcpa6 and 6 of 200 at
  wide-T, because very odd play can open the gate within one hand.
- **The weak players are of the same three ideas as the council's own models**: formulas, written habits, players learned from hands. The numbers and the
  recorded hands are others (`engine/crates/council/data/README.md`), but the ideas aren't. So a win there is a win over players it can
  picture. This version was also measured at these three kinds before (on other seeds), so they aren't new to its makers. The seven old tables stand beside it. **The fairer question is
  answered already:** at a fourth kind, which nobody there had seen before the freeze, it won +32.3 ± 2.8 in the lab (`../../council/PLAN.md`, "The blind check's result").

## The chances

Five guesses about the truth, 4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`).

| The truth | Over R4: weak tables, strangers | fcpa6 | Adopted | Refused | Not yet | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. As the lab and the paid test read it | +16.4, -0.5 | -0.3 | **0.89** | 0.11 | 0.00 | the other seating 0.06, wide-T 0.03, strangers 0.03 |
| 2. The same, but it loses nothing to strangers | +16.4, +0.0 | -0.3 | **0.93** | 0.07 | 0.00 | the other seating 0.04, wide-T 0.03 |
| 3. The same, but it loses 0.8 to strangers | +16.4, -0.8 | -0.3 | **0.00** | 1.00 | 0.00 | strangers 1.00, strong files 0.24, the other seating 0.05, wide-T 0.03 |
| 4. As 1, but half of the gain at the weak tables | +8.2, -0.5 | -0.3 | **0.90** | 0.10 | 0.00 | the other seating 0.04, wide-T 0.03, strangers 0.03 |
| 5. As 1, but one strong file wins 1 more from five of it | +16.4, -0.5 | -0.3 | **0.00** | 1.00 | 0.00 | the other seating 1.00, wide-T 0.03, strangers 0.03 |

**The strangers decide.** The chance of adoption, if the council is really so much worse than R4 there:

| Worse by | 0.0 | 0.2 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Adopted | 0.93 | 0.92 | 0.92 | 0.90 | 0.60 | 0.11 | 0.00 |
| The same, if its results there vary as much as at the paid test's other table | 0.92 | 0.92 | 0.90 | 0.73 | 0.35 | 0.07 | 0.01 |

**How much does it lose there? Five readings so far**, all at small strangers, bb/100 against the file alone:

| Who read it | Reading |
| --- | --- |
| The paid test, on R4 at full size | -0.5 ± 0.4 |
| This folder's lab, hedge 0.6 and then 0.3 | -0.6 ± 0.5, +0.1 ± 0.7 |
| The council's own session, 200 sessions | +0.4 ± 0.3 |
| The free check with the frozen settings, 300 sessions (`QUESTIONS.md`) | +0.5 ± 0.4 |
| **Together** | **+0.1 ± 0.2** |

**So the chance that it is adopted is a little over 4 in 5 (0.86).** That lets the exam's full-size strangers differ from the small ones by 0.4 or so. If they don't differ, it is 0.92. With the paid test alone it
would be 0.57.

- **The weak tables aren't in doubt.** The council wins there clearly in every case.
- **The gate is nearly always shut among strangers:** 1 to 3 moves in 1,000 changed. The outside bot and our second stranger have never met the council, so that is the open question.
- **The sizes are set for the strangers.** 4,000 sessions a strong file instead of 3,000 brought case 1 from 0.78 to about 0.90, for fifteen cents. More of them would buy little: then
  the limit itself decides, 0.75 with the error included. The council's page proposed fewer (1,500). That is enough to see the gate stay shut, and not enough to pass that limit safely.
- **About 1 in 20 is plain bad luck** at the other seating. R+ is compared there too, and that figure is loose.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. **About 2 hours 10 and $3.30. Cap $5** (3.3 hours). If the rented cores are as fast as in the first exam, 1 hour 45 and $2.65. These are smaller sizes than a plain file's, because the council thinks for
thousandths of a second where a file needs millionths. What that costs in certainty, and the sum: `QUESTIONS.md`.

**A small whole run of the job, $0, was sound from the first step to the page** (`QUESTIONS.md`).

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| Fewer sessions than usual | Nothing in play. More good councils get no yes (above) | The limits count the error |
| No BR6, and attackers with empty notes | Up to about 18 in the lab, against somebody who knows the council (five of it, about 3.7 each). **Over the line of 2** | Nothing in the exam. Decision 1 |
| A council made for weaker players at strong tables | About 0.5 | The limit at strangers, error included |

**Coverage.** Four strong files with other menus or other cards, weak players of three kinds and seven old bots, two attackers with bets off the menu. Nobody who changes
during a session, nobody who knows the council, no real people.

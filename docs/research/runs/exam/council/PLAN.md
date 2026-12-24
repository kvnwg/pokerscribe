# The council's exam: does the council on R4 beat R4 alone?

**The question.** The council (`engine/crates/council`) plays R4's strategy and leaves it when copies of weaker players say that another move
wins more. Is R4 with the council better than R4 alone? **Not launched. Two things are missing: its settings (`settings.json`, filled by its own session
once they are frozen) and the owner's yes.** After that the launch takes minutes (`LAUNCH.md`).

## Needs a decision (the owner)

1. **The version without memory would very probably be refused, so don't pay for its exam unless a free check says otherwise.** The exam also seats one strong
   file among five councils. In the lab that file won more from five councils than from five plain files: **8.2 ± 1.6 bb/100 more** if it was a copy of ours, 4.4 ± 2.1 if
   it was a stranger. The limit is 0.75. A heavier hedge doesn't help (0.6 above; 0.9: +8.5 ± 1.8). No earlier reading of this seating was found. These were small files
   and made-up settings, so it isn't proof for R4. *My advice:* the council's session plays this seating with its frozen settings on its own larger lab file, $0, about an hour without memory
   (`free_check.py`, `LAUNCH.md`, step 0). If that says STOP, no launch.
2. **Only if the version with memory is chosen: is it enough that the attackers never see the council itself?** They are strangers in every hand, so
   its notes stay empty and it plays plain R4 against them. *My advice: only if the lab's own attack, where somebody acts weak first and then
   strikes, wins at most 5 bb/100 with the frozen settings.* Until now it wins more (below). Without the owner's word in `settings.json` the config is refused.
3. **The cap: $5**, for the smaller sizes below. The usual sizes would cost about $7 without memory and $18 with it.
4. **What "today's best" is after an adoption.** *My advice:* the bot is then R4 with the council. But new files go on being compared with R4 alone, file against
   file, and `BEST` stays `r4`. When a new file is adopted, the council sits this exam again on top of it. Otherwise
   every new file would have to beat a council that it could use itself.

## What sits it

| What | Setting |
| --- | --- |
| The version | The council on R4: *without memory*, or *with memory* (notes on each player, and a gate that keeps it shut until somebody looks weak). One of them, by its own rule in `../../council/PLAN.md` |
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
| The other seating | Five councils and one strong file: does that one win more than from five R4s? By more than 0.75, error included, refuses it. **The lab says yes for the version without memory** (decision 1), and exactly 0 for the version with memory, whose gate stayed shut |
| 2. Weak tables | What it is made for. Here it has to win |
| 3. Attackers | Do its other moves open a hole? The lab's fcpa6 won 14.9 ± 2.7 more from it without memory, and the limit is 10. A heavier hedge is being tried against that |

## What each verdict means, fixed now

| The page says | In plain words | What happens |
| --- | --- | --- |
| adopt | It clearly beats R4 alone, twice on fresh cards, and breaks no limit | The bot is R4 with the council. The sentence about fakers below goes with every word about it |
| don't adopt | **Refused**: it breaks a limit. Or **not shown**: no clear win | R4 alone stays. The council isn't tried again with other settings on these seeds |
| not yet | Something is missing, or a figure is too loose to say | No answer. R4 alone stays. More cards only with a new plan |
| (the exam itself is at fault) | A check of the exam on itself failed | No answer about anybody. The owner hears it first |

**With every verdict stands what the exam can't see**, printed by the page itself (`beside` in the config):

- **Somebody who knows the council and fakes weakness doesn't sit here.** What the lab found, at the hedge of 0.3, bb/100 over a session (its own line is 5):
  after acting weak for 10 hands +6.5 ± 1.8, after limping at every chance for 5 hands +18.4 ± 4.3. A cap on what one hand may say
  doesn't cure it (+16.0 ± 4.3 after 20 hands). That is the version *with* memory. *Without* memory there is nothing to fake: everybody meets the open council
  at once, and that is what fcpa6 and wide-T measure. The figure for the frozen settings comes into `settings.json`.
- **With memory, "passed the attackers" is a sentence about R4 and not about the council.** The page says it in those words.
- **The weak players are of the same three ideas as the council's own models**: formulas, written habits, players learned from hands. The numbers and the
  recorded hands are others (`engine/crates/council/data/README.md`), but the ideas aren't. So a win there is a win over players it can
  picture. The seven old tables stand beside it.

## The chances

Six guesses about the truth, 4,000 made-up exams each, through the exam's own reader with this exam's real config and sizes (`chances.py`). The gains at the weak
tables are two thirds of the lab's at the hedge of 0.3: the least its own rule asks for.

| The truth | Over R4: weak tables, strangers | fcpa6 | Adopted | Refused | Not yet | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Without memory, as in the lab, just as good as its own rule asks | +10.5, +0.9 | +5.0 | **0.00** | 1.00 | 0.00 | the other seating 1.00, fcpa6 0.12 |
| 2. The same, but the other seating costs only a quarter of it at full size | +10.5, +0.9 | +5.0 | **0.00** | 0.87 | 0.13 | the other seating 0.85, fcpa6 0.12 |
| 3. The same, and the other seating costs nothing | +10.5, +0.9 | +5.0 | **0.82** | 0.11 | 0.07 | fcpa6 0.11 |
| 4. As 3, and fcpa6 wins only 3 more | +10.5, +0.9 | +3.0 | **0.92** | 0.01 | 0.07 | fcpa6 0.01 |
| 5. With memory, as in the lab, two thirds of the gain | +9.1, -0.3 | -0.3 | **0.95** | 0.05 | 0.00 | the other seating 0.03, wide-T 0.02 |
| 6. The same, but at strangers as the paid test read it | +9.1, -0.5 | -0.3 | **0.79** | 0.21 | 0.00 | strangers 0.18, the other seating 0.02, wide-T 0.02 |

**fcpa6 decides, if the other seating doesn't.** Without memory, as in case 3, at fcpa6's truth of so much more than from R4: +3: 0.92, +4: 0.90, +5: 0.82, +6: 0.70, +7: 0.49, +8: 0.30, +9: 0.14.

- **The weak tables aren't in doubt.** The council wins there clearly in every case.
- **Without memory everything hangs on the other seating.** Even a quarter of what the lab read would refuse it.
- **With memory the strangers are the risk.** The paid test read -0.5 ± 0.4 there and this lab -0.6 ± 0.5. The limit is 0.75, error included.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. **About 2.2 hours and $3.40 without memory, 1.9 hours and $2.90 with it. Cap $5** (3.3 hours). These are smaller sizes than a
plain file's, because the council thinks for thousandths of a second where a file needs millionths. What that costs in certainty, and the sum: `QUESTIONS.md`.

A small whole run of the job, $0, stands in `QUESTIONS.md`.

## Trade-offs

| Choice | What it may cost, in bb/100 | What catches it |
| --- | --- | --- |
| Fewer sessions than usual | Nothing in play. More good councils get no yes (above) | The limits count the error |
| No BR6 | **Unknown**, so over the line of 2 | fcpa6 and wide-T. *With* memory nothing catches it: decision 2 |
| Attackers with empty notes, *with* memory | Up to about 18 in the lab, against somebody who knows it | Only the lab's own attack. Decision 2 |
| A council made for weaker players at strong tables | About 0.5 *with* memory. *Without*: 4 to 8 in the other seating | The strong limits, error included |

**Coverage.** Four strong files with other menus or other cards, weak players of three kinds and seven old bots, two attackers with bets off the menu. Nobody who changes
during a session, nobody who knows the council, no real people.

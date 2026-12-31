# The ruler's fewer questions: a second pair of eyes

30 December 2026, on 4ada705de and on the later form that asks about the dealt hand alone at five weak ones (1,326 parts). $0, practice seeds and lab games only. **Sound.** Nothing here has to stop the exam.

## Is the mean the same?

Yes. The parts are fixed before a card is dealt and hang on our own two cards alone. So, given the part, every hand in it is as likely as before, and each place that uses the hands divides by the chances of the same hands it adds up.

| Place | What was found |
| --- | --- |
| Forks (`moves_of_two`, `priced`) | Right: both add up and divide over the part alone |
| Whole rivers (`river_of_two`) | Right to the last digit without the cut-off for rare lines: the parts add up to all hands within 1e-12 chips on 69 rivers of the real file. The cards of those who folded and his hands stay as they were |
| Small pots looked at now and then | The die knows only the pot |
| Each bot by itself (`by_itself`) | Uses no part of it |
| Do the bots answer the same when fewer hands are asked about? | Yes: 4,354 answers at 44 decisions, bots that plan ahead (`ahead=12:2`) on the real file at five `formula`, two programs, one with all hands and one with 13 parts. None differs |

**One word too strong.** "Exactly the same mean" isn't exact in whole rivers, because lines rarer than 0.2% are played on by the file, and how rare a line is now depends on the part. On 69 real rivers that moves a river by 0.02 ± 0.02 chips in 4 parts and 0.00 ± 0.01 in 13. That is far below 0.01 bb/100. With the dealt hand alone the cut-off costs even less than before (0.00 beside 0.06 ± 0.10, 55 other rivers).

**A lean that was luck.** In the engine's own test all four tables lie below the figure from all hands in 13 parts (-224 ± 118, -149 ± 177, -113 ± 109, -183 ± 150 chips a session of 50 hands). They share their cards. On fresh hands it is gone. Less the figure from all hands, in the same unit:

| Table (lab game) | Sessions | 13 parts | Sessions | The dealt hand alone |
| --- | ---: | ---: | ---: | ---: |
| strong, forks | 8,000 | -32 ± 48 | 4,600 | 17 ± 84 |
| strong, whole rivers | 6,800 | -31 ± 57 | 4,000 | 58 ± 101 |
| `formula`, whole rivers | 2,800 | 5 ± 76 | 1,600 | -106 ± 132 |
| `amateur`, forks | 8,800 | -41 ± 66 | 5,000 | -94 ± 126 |

## The kit

- The option stands at every mixed table and at five weak ones, and nowhere else, also in the parts that are played twice and in the practice. `second` copies it for `EXAM=safe`. Another number changes the settings' sum, so such rows are refused.
- With 1,326 the test in `test_told.py` that asks for `13`, the words in `settings.json` and PLAN.md's paragraph have to change along.

## What PLAN.md should say

1. **The three check tables don't try the new form.** Their bot is `player:think`, not two bots in one chair, so the engine takes no notice of `--own-parts` there. At mixed tables the counted hands do try it (`looks`: the ruler and the plain chips). **At five weak ones nothing in the exam's look at itself does.** The proof there is the engine's test and this page.
2. In 13 parts the noise grew by 15 to 34% in the engine's test, so "a sixth to a third" and not "a fifth to a third".

## Not checked

- That every chip is the same on the real file with planning bots, beyond 14 hands in which no move differed. The engine's test asserts it in the lab, and the 40 hands in PLAN.md are the manager's.
- The seconds in PLAN.md.
- The manager's commit with 1,326 itself: I put the rule as described into my own copy (`checks.patch`, which holds the programs of the last form).

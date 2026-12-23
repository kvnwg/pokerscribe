# The outside review of the report, and what it changed (23 December 2026)

The owner said yes to all ten decisions, then passed on an outside review. The reviewer had read the report
but not the appendix, the programs or the raw results.

| What the reviewer said | Answer | What changes |
| --- | --- | --- |
| The 24 times faster trainer rests on one lab run. Full-size speed, memory and behaviour are uncertain | Agreed | It's repeated first, free, with new training seeds against another old file (S_3, not S_4). The full-size run (step 1.3) keeps a pass mark written down beforehand, and memory is logged in both |
| Keep two confirming tests. One stricter test raises false passes from 1 in 25,000 to 1 in 1,000 | Agreed | **Decision 6 isn't carried out. The rule stays: 2.5 standard errors, twice, on fresh deals** (`CLAUDE.md`). See below |
| The timeline is optimistic, because phases wait for results that aren't in | Agreed | 23 January is the best case, if every phase passes the first time. Early to mid February is more likely (a guess) |
| The budget is loose: the estimates total $51 to $171, and $75 a week could go well past that | Agreed | **One hard total: $170 for the whole roadmap, tests of ideas included.** $75 a week and $25 a job are limits inside it, not on top |
| Nobody has measured the bot's strength independently. The opponents are ours and the human hands are from 2009 | Agreed, and the report says so (section I) | The match against the outside bot moves from the end of phase 2 to its start |

## Why the second test can stay

The report asked for one test at 3.3 standard errors instead of two at 2.5. For the same total number of
hands, one pooled test finds more: a gain that each half would see at 3 standard errors passes 83% of the
time instead of 48%. That was the reason. But two facts count against it.

- **Hands are now nearly free for plain files.** With the bot tables in the fast engine, the way to find more is
  to play more, not to ask for less proof. If each test has a standard error of 0.22 or less, a file that is
  truly 1 bb/100 better passes both tests 95% of the time.

| Test | Each test needs | Both together, against the report's plan |
| --- | --- | --- |
| Among strong files | 1.7 million deals | 1.1 times |
| New weak tables | 3.2 million hands | 6 times, about 7 core hours |

- **A second test on other seeds, on another day, also catches faults** that a pooled number hides, such as a
  bad batch of deals.

For a bot that searches, the second test really costs something ($8 to $32). It stays anyway: such a version
comes along once or twice in the whole plan.

The rest of the new exam stands: three questions, real strangers, no clear loss at any kind of player, attackers
measured against one fixed file.

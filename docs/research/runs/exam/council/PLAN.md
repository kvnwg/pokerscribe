# The council's exam: does the council on R4 beat R4 alone?

**The question.** The council (`engine/crates/council`) plays R4's strategy and leaves it when copies of weaker players say that another move
wins more. Is R4 with the council better than R4 alone? **Not launched. Two things are missing: its settings (`settings.json`, filled by its own session
once they are frozen) and the owner's yes.** After that the launch takes minutes (`LAUNCH.md`).

## Needs a decision (the owner)

1. **The version without memory would very probably be refused, so don't pay for its exam unless a free check says otherwise.** The exam also seats one strong
   file among five councils. In the lab that file won more from five councils than from five plain files: **8.2 ± 1.6 bb/100 more** if it was a copy of ours, 4.4 ± 2.1 if
   it was a stranger. The limit is 0.75. A heavier hedge doesn't help (0.6 above; 0.9: +8.5 ± 1.8). Nobody had read this seating before. These were small files
   and made-up settings, so it isn't proof for R4. *My advice:* the council's session plays this seating with its frozen settings on its own larger lab file, $0, about an hour
   (`free_check.py`, `LAUNCH.md`, step 0). If that says STOP, no launch.
2. **Only if the version with memory is chosen: is it enough that the attackers never see the council itself?** They are strangers in every hand, so
   its notes stay empty and it plays plain R4 against them. *My advice: only if the lab's own attack, where somebody acts weak first and then
   strikes, wins at most 5 bb/100 with the frozen settings.* Until now it wins more (below). Without the owner's word in `settings.json` the config is refused.
3. **The cap: $__CAP__**, for the smaller sizes below. The usual sizes would cost about __USUAL__.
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

The rules and the limits are the exam's own (`engine/crates/exam/README.md`). Nothing in them is changed.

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

## The questions that a plain file doesn't raise

**Is it slower? Yes, about a hundred times and more.** R4 needs __FILEUS__ a hand. The council plays the rest of the hand out many times before it moves. Measured in the
lab on one core, a hand of the exam: __WOMS__ *without* memory, __WMS__ *with* it, because the notes after each hand cost more than the decisions. In
the other seating five councils think, so five times that. "Time and price" has the sum. No clock is involved: the council has no
time limit here, because then its moves would depend on the machine. A setting with a limit is refused.

**Does every new table start its memory fresh? Yes.** Each session of 300 hands makes its own players, and a council begins with empty notes. Five
councils at one table keep five separate notebooks. Tested in `engine/crates/exam/tests/council.rs`.

**Is a figure the same whatever the order and the number of threads? Yes, to the last digit.** The same sessions played together on 4 threads, and one by one
backwards on one thread by councils that had never played, gave the same results, in both seatings, with memory and without. Also with the
versions in another order. So it doesn't matter how the job splits the work, or whether a Spot stop falls in between. A council without a single model
is the file itself: it reads exactly 0 against it.

**BR6 can't run on it.** The owner's rule: plain files only. The page says "not asked" and why, and fcpa6 and wide-T decide.

**What can fcpa6 and wide-T see?**

| | What they meet | What a pass says |
| --- | --- | --- |
| *Without* memory | The very council we would field. Its answers to a spot are fixed, and the attacker is told the chances of every move, as with a file | Something about the council |
| *With* memory | A council with empty notes, in every hand. The gate stays shut: in the lab 0.1% of the deals changed and fcpa6 won -0.3 ± 0.2 more | **Something about R4 only.** Nothing about what happens once the notes say "weak" |

To see the second, the notes have to be frozen after some hands of acting weak, and the attacker then plays against that. The council's session has
done this in the lab (above). It isn't in the exam, because the exam's rules don't change for one version.

**What if somebody knows the council and fakes weakness?** Not in the exam. The lab's figure stands beside every verdict (above).

## The chances

__CHANCES__

## Time and price

__TIME__

## The small whole run

__DRY__

## Trade-offs

__TRADE__

# Before the exam: the form with its lock against cheats where everybody is weak ($0, the rule was written at 14:44 UTC on 30 December 2026, before its first hand)

**Like you're five.** The new robot gets a lock, so that a cheat can't fool it: whoever is too strange doesn't get to see its bold side. Now we look whether it still plays as boldly as today's robot where everybody is weak. If it plays boldly in fewer hands than today's, no computer starts the big exam with it.

[`FIVE_WEAK.md`](FIVE_WEAK.md) asked this of the form without a lock, and it didn't pass: at `amateur` it might be open in up to 2.5 hands of 100 fewer, because both doors paid from one purse. The new form's told door is shut against whoever is more unlike us than weak players ever are ([`../../council/alone/told_cheat/clean/README.md`](../../council/alone/told_cheat/clean/README.md), "an upper line"), and our best bot's door stays beside it.

**What is played** ([`five_next.sh`](five_next.sh)): the real file without the thinking, five weak ones of one kind, sessions of 300 hands on cards nobody has played (1,320,844 to 846): 64 sessions at `formula`, 96 at `amateur`, 144 at `learned`. Those numbers come from the last count, so that the error is about 0.6 hands of 100. The lock is the strictest of its three lines, `upper=6:0.3`: a higher line shuts the told door less often, so what holds for this one holds for the others. Three arms on the same cards: our best bot's council, the new form, and the new form with our own file as a fifth plan (`plans=file`), which is only a candidate if its own tests pass.

**The rule, for each of the two forms by itself, read once when every session is there** ([`five_next.py`](five_next.py)):

1. **It sits** if at each of the three kinds it is open in at most 2 hands of 100 fewer than our best bot, by session, error included (1.96).
2. **Chips are only an alarm:** 2.5 errors behind our best bot at one kind or in the plain mean of the three, and no machine starts.

It adopts nothing.

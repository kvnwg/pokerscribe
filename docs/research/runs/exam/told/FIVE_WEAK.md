# Before the exam: does the stricter line cost something where everybody is weak? ($0)

**Like you're five.** Our next robot is told "you are the only one of us here", so it dares more. So that it doesn't fall for strong strangers, it has to be surer and surer of a player the longer it watches them. But some weak players look nearly like strong ones. Against those it may now wait so long that it wins less than today's robot. The big exam says no to a robot that is worse against any kind of weak player. So we look at that first, before 18 computers play for six hours.

**Status, 30 December 2026, 14:25 UTC: read once. The form as it was doesn't start: at `amateur` it may be open in up to 2.5 hands of 100 fewer than our best bot, 2 are allowed.** The next form has a purse of its own for that and is asked again. (Written at 12:44 UTC, before its first hand.) It adopts nothing.

## Why

The exam's rule 4 ([`PLAN.md`](PLAN.md)): at five weak ones no kind may be 2 bb/100 worse than from today's best bot, error included. With an error of 0.67 a bot that is truly level passes at a kind 85 times in 100, one that is truly 0.7 worse every second time, one that is 2 worse nearly never.

The form that is typed in is `trim-rise-0.04-told`. Its line rises twice as fast as today's (`rise=0.04` for 0.02). Counted on other evenings ([`../../council/carried_files/results/afterwards.txt`](../../council/carried_files/results/afterwards.txt)), the notes are over the line in this share of the hands with five weak ones:

| | folk | formula | amateur | **learned** | gut |
| --- | ---: | ---: | ---: | ---: | ---: |
| `rise=0.02` | 91 | 92 | 94 | **48** | 95 |
| `rise=0.04` | 89 | 91 | 93 | **36** | 95 |

So at `learned` a quarter of the open hands would be gone. Being told makes a hand cheaper and gives some back. Nobody has played the two together at five weak ones.

## What is played

`room`, the real file with the exam's reading, without the thinking and without the mend, five weak ones of one kind, 300 hands, on the same cards: B (`trim-rise-0.02`, today's best bot's council), the typed form, and both once more with `draws=real` ([`../../council/draws/README.md`](../../council/draws/README.md)), because the answer on that word decides which pair counts. People by 1,316,671 (the tuning range) from session 160,000 on. Cards 1,320,841 (`learned`, every second block), 842 (`amateur`), 843 (`formula`); 849 practice, never counted. One container with 4 cores, until about 14:00 UTC.

## The rule, fixed now

Read once, when the clock has ended it, priced, by session, typed form less B, each kind by itself:

1. **If the form that would sit is more than 0.7 behind at any of the three kinds, it doesn't sit as it is.** Then it gets a second door: wherever today's council would be open, it is open too, as if it weren't told. By construction it can't play fewer hands than B then. That form needs its own proof before it sits.
2. If no kind is more than 0.7 behind, it sits as planned.
3. Which pair: the one with `draws=real` if that word goes into the exam, the one without if not. The other pair stands beside it and decides nothing here, and nothing here decides about the word.

## Changed at 12:55 UTC, before any figure was read

The second door is built already (`door=0.02`, `engine/crates/council/src/agent.rs`; its tests: `engine/crates/council/tests/door.rs`), and it holds what it promises: before the hand and at our turn that form is open exactly where the typed form or today's council would be, at the price of somebody who sits alone. So it is played here as well, from the second block of each kind on and on the first block's cards afterwards: **six forms**, B, the typed form and the typed form with `door=0.02`, each without and with `draws=real`. The clock runs until 14:20 UTC instead of 14:00.

**The rule was wrong for one container, and it is changed at 13:09 UTC, before any difference between two forms was seen.** Only the spread was looked at (`five_weak.py --spread`): one hand is off by 2.5 to 4 big blinds, so by 14:20 the mean of the three kinds is off by about 1.5 bb/100. A bar of 0.7 on it would stop a good form every third time and let a bad one through as often. (While looking up what the columns mean, one row was on the screen: B's own evening 160,000 at `learned`. It says nothing about the forms.)

What the steeper line does is shut hands, and hands can be counted without that noise. Each row says in how many of its 300 hands the council was open. So:

1. **The form with the door sits, if at each of the three kinds it is open in at most 2 hands of 100 fewer than B,** by session on the same cards, error included (1.96). Two hands of 100 are worth about 0.8 bb/100 there (at `learned` B wins 21.6 more than the plain file with about half of its hands open). And it may not be open in clearly fewer hands than the typed form (1.96 errors): its hands are open in every hand of that one, so then there would be a mistake in it. If one of the two isn't so, no machine starts before it is understood.
2. **Chips are only an alarm:** no machine starts if the form that would sit is 2.5 errors behind B at one kind or in the plain mean of the three.
3. Beside it, deciding nothing: the hands and the chips of the typed form without the door, and what real draws change.
4. Which pair counts, as before: the one with `draws=real` if that word goes into the exam.

What the door may cost, and where that would be seen: among five strong strangers B is open in 0.3% of the hands and the typed form in 1.3%, so the two together in 1.6% at most; the exam's strong tables see it. A cheat may strike in 97% of the typed form's hands already ([`../../council/alone/told_cheat/`](../../council/alone/told_cheat/)), so the door gives him at most three hands in a hundred more.

## The answer (read once, 14:25 UTC on 30 December): NO MACHINE STARTS with the form as it was

48 sessions at `formula`, 48 at `amateur`, 112 at `learned`, 300 hands each, the real file, without the thinking. Hands of 100 in which the council was open, beside our best bot's on the same cards:

| | `formula` | `amateur` | `learned` | mean |
| --- | ---: | ---: | ---: | ---: |
| `trim-rise-0.04-told` less B | -0.67 ± 0.61 | -2.11 ± 0.88 | **-5.82 ± 1.06** | -2.87 ± 0.50 |
| **the same with `door=0.02`, less B** | +0.40 ± 0.57 | **-0.84 ± 0.86** | +0.46 ± 0.91 | +0.00 ± 0.46 |
| what the door alone brings | +1.07 ± 0.31 | +1.27 ± 0.46 | +6.28 ± 0.72 | +2.87 ± 0.30 |

- **The door does what it is for:** the 5.8 hands lost at `learned` are back. In the mean the form is open as often as B.
- **It fails all the same, at `amateur`:** 0.84 fewer, and with the error it could be 2.5, where 2 are allowed. 48 sessions are too few to tell that from nothing.
- **Why it can be open less often than B at all:** both doors pay from one purse, and the told door is open in more hands, so the purse is empty sooner. The clean purse ([`../../council/alone/told_cheat/clean/README.md`](../../council/alone/told_cheat/clean/README.md)) gives B's door a purse of its own, charged as B's is, so this reason goes away. **The question is asked again with that form,** with enough sessions at every kind.
- **Chips** (priced, bb/100, only an alarm): with the door less B -0.28 ± 2.03, +1.41 ± 2.37, +2.16 ± 2.10, mean +1.10 ± 1.25. No alarm. With real draws the picture is the same (they stay out by their own test).
- The whole reading is what `five_weak.py` prints on the rows; those lie on the manager's machine.

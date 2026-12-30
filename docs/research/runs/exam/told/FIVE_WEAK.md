# Before the exam: does the stricter line cost something where everybody is weak? ($0)

**Like you're five.** Our next robot is told "you are the only one of us here", so it dares more. So that it doesn't fall for strong strangers, it has to be surer and surer of a player the longer it watches them. But some weak players look nearly like strong ones. Against those it may now wait so long that it wins less than today's robot. The big exam says no to a robot that is worse against any kind of weak player. So we look at that first, before 18 computers play for six hours.

**Status, 30 December 2026: written at 12:44 UTC, before its first hand.** It adopts nothing.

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

The rule instead of points 1 and 2 above:

1. **The form with the door sits, unless it wins less than the typed form in the plain mean of the three kinds.** Its hands are open in every hand in which the typed form's are, so this can only be bad luck or a mistake in it, and then the mistake is looked for first.
2. **No machine starts if the form that would sit is behind B by more than 0.7 in the plain mean of the three kinds, or at one kind by more than 0.7 and by more than 1.3 errors.** Then the trust line has to be thought through again. (Until 13:04 UTC this said "more than 0.7 behind at any kind". One container plays 50 to 110 sessions of a kind, so its error is 1.0 to 1.6 there, and of three kinds one would be 0.7 behind by luck alone more often than not. Changed before any figure was read.)
3. Which pair, as before.

What the door may cost, and where that would be seen: among five strong strangers B is open in 0.3% of the hands and the typed form in 1.3%, so the two together in 1.6% at most; the exam's strong tables see it. A cheat may strike in 97% of the typed form's hands already ([`../../council/alone/told_cheat/`](../../council/alone/told_cheat/)), so the door gives him at most three hands in a hundred more.

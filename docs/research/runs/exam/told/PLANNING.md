# Planning ahead goes into the exam behind the lock (`trust=`, $0, 30 December 2026)

**Like you're five.** Our robot has learned to ask itself "and what will I do after that?" before it moves against weak players. That wins three times as much as anything else we tried this week. But a clever player could pretend to be weak and wait for the big pots that such a plan builds. So the robot plans ahead only against people who really play like one of the weak kinds it knows. Everybody else meets today's best bot, move for move.

## What the word does

`ahead=12:2` lets the council plan its own later moves of a hand ([`../../council/rest/PLANNING_BUILD.md`](../../council/rest/PLANNING_BUILD.md)). `trust=FREE:RATE` says against whom, hand by hand, when the hand starts:

1. **A weak kind explains him.** For each of our four kinds of weak models we add up how much more his moves and shown hands surprised it than it expected of itself, in bits, never below 0. The least of the four has to be under FREE + RATE x the hands we hold on him. It is the same count as in `fits=`, the lock of the told form.
2. **He didn't come late.** Somebody who sat down 30 hands ago or less, and has fewer than half of the hands of whoever sits there longest, may be an old acquaintance under a new name.
3. **This holds for everybody who is still in the hand.** One who isn't explained is enough, and the council plays the hand as it does without the two words, to the letter. There is a test for that (`it_plans_only_against_those_whom_a_weak_kind_explains`).

It opens no door and shuts none: whether a hand is open at all is decided by the gate and the account as before. So it can't make our bot bolder than today's best in *how many* hands it leaves the book, only in what it does there.

## What is known

| | bb/100 |
| --- | ---: |
| Our best bot's council with planning ahead less the same without, five weak ones (520 evenings, the real file, no thinking) | **+33.1 ± 2.5** |
| ... at `formula`, `amateur`, `learned` | +47.5 ± 3.6, +43.4 ± 6.4, +15.4 ± 3.3 |
| ... at the folk, at `gut` | +26.2 ± 5.8, +62.5 ± 13.0 |

- **At the exam's three kinds the line takes away almost nothing:** with 10 + 0.3 x hands all the open hands at `formula`, `amateur` and `learned` are still explained, with 10 + 0.1 x hands 96, 86 and 88 of 100. At the folk, copies of single real people, 83 and 56 of 100.
- **Time:** 255 to 270 ms a move on one core, where today's best takes 22 to 30.

## What is asked before the exam starts

1. **What does somebody who only pretends to be weak take from it?** [`../../council/rest/planning_cheat_real/README.md`](../../council/rest/planning_cheat_real/README.md) has the rule, written before its first hand. Each of the two forms gets the loosest of four lines (0.3, 0.2, 0.15, 0.1) that holds at its own door; where none holds, that form sits without planning.
2. **What does the line cost at copies of real people?** `trust=10:0.3` at five of the folk, on the evenings that planning without it was played on.

## What it doesn't answer

Somebody strong who plays his own good game and only limps now and then is explained well enough by our weak kinds ([`../../council/alone/told_cheat/third/README.md`](../../council/alone/told_cheat/third/README.md)). How much may be taken by such a player is the owner's to say, so a pass of either form reads "not to be adopted yet" until the owner's line stands in the settings.

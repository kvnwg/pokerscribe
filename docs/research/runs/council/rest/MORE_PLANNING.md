# Does more planning win more? ($0, the lab file; the rule stands here before the first counted hand)

**Status, 30 December 2026, 21:12 UTC: the first look runs. No counted hand is played.** The manager's order of 20:33 UTC: planning ahead became twice as cheap ([PLANNING_FASTER.md](PLANNING_FASTER.md)), and `ahead=12:2` was chosen when it was dear.

**Like you're five:** when our robot asks itself "and what will I do then?", it throws the dice only 12 times and imagines only 2 kinds of each clumsy player. Would it win more if it threw them 24 times, or imagined 4 of each?

**Who sits:** B's council with `trust=10:0.15` (the untold form that sits the exam as `safe`), without the thinking on top. `12:2` is today's plan; against it `24:2` (twice the deals), `12:4` (twice the models) and `24:4` (both). Everything on the exam's engine, 451f69196.

## 1. The first look, free of chips

Nine councils sit behind one chair with the same notes, and each says what it would do; `12:2` moves ([more_look.rs](more_planning/more_look.rs)). Only decisions count at which all of them are open. Tables: five of each of the exam's three weak kinds, five of the folk, five of `gut`, and two `formula` beside three of a strong file; 2 evenings of 150 hands each, cards 1,321,901.

- **Read:** in how many of 100 open decisions `12:2` moves otherwise with other dice (`salt=2`); the same for B without a plan (its own judge throws those dice too) and for `24:4`; and in how many each bigger plan moves otherwise than `12:2`. By street.
- **Stop here** if `12:2` differs from itself with other dice in 2 of 100 open decisions or fewer. Then there is nothing to win.

## 2. The counted evenings

The exam's own ruler (`forks`), two bots in one chair on the same cards (`more:BIGGER than 12:2`): where they differ, both moves are played out. That is far calmer than two bots with evenings of their own. Weak players of the tuning seeds, 300 hands an evening, the same evenings for all three pairs, in whole rounds of all tables; how many rounds fit until the morning is written here before the first one, from the practice's seconds.

**The rule, read once when the last round is in:** a bigger plan is worth going on with if the best of the three wins at least **3 bb/100** more than `12:2` in the mean of `formula`, `amateur` and `learned`, and at least **2 errors**. Beside it stand the folk, `gut`, the mixed table, and ms a move of each. With three tries, one is over 2 errors by luck about 6 times in 100; so whatever passes is only a candidate and is played again on fresh cards before anything is built on it.

**Also read, no bar:** by street, how much of a bigger plan's gain, and of the plan's own (`12:2` over B without a plan, if there is time for that pair), comes before the flop, on the flop, the turn and the river. If nearly nothing comes late, a bigger plan is only needed early.

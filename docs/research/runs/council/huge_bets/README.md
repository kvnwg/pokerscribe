# Does the council believe too much in its bets of more than three pots?

25 December 2026, $0, one free container. **At some tables, not everywhere, and it is wrong in opposite ways. V1b believes that such a bet wins about 11 bb over the file's move, whoever sits there. It wins 11.5 at formula, 7.7 at learned, 3.4 at the folk, and at the amateurs it loses 3.2. Most of that is what happens when somebody stays in: at the amateurs and the folk the hands that stay in are better than our models think, at formula they are worse. So by the rule written before (`PLAN.md`) there is no one culprit, no idea comes out of it, and this stops.** Nothing is adopted.

Bets of more than three pots after the flop, in bb a bet over the file's own move. V1b, 120 sessions of 300 hands a table, the moves and prices of `../big_bets/` step 4 (`huge.txt`, read once, 17:55 UTC):

| | Formula | Amateur | Learned | Folk, open people | Plain mean |
| --- | --- | --- | --- | --- | --- |
| Bets | 462 | 637 | 144 | 954 | |
| **Believed** | +8.0 ± 0.3 | +12.0 ± 0.3 | +11.8 ± 0.7 | +11.8 ± 0.3 | +10.9 ± 0.2 |
| Asked anew, on other deals | +7.0 ± 0.3 | +11.3 ± 0.3 | +10.7 ± 0.7 | +11.3 ± 0.3 | +10.1 ± 0.2 |
| **Won** | +11.5 ± 1.9 | **-3.2 ± 0.7** | +7.7 ± 1.8 | +3.4 ± 0.8 | +4.8 ± 0.7 |
| **Believed less won** | -3.5 ± 1.8 | **+15.2 ± 0.8** | +4.1 ± 1.9 | **+8.5 ± 0.8** | **+6.1 ± 0.7** |
| of it: the luck of the choice | +0.9 ± 0.1 | +0.8 ± 0.1 | +1.1 ± 0.3 | +0.5 ± 0.1 | +0.8 ± 0.1 |
| of it: the chance of a call | -1.2 ± 1.1 | +2.6 ± 0.8 | -1.6 ± 0.9 | -0.7 ± 0.3 | -0.2 ± 0.4 |
| of it: what a call brings | **-4.9 ± 1.3** | **+8.7 ± 1.5** | +3.6 ± 2.5 | **+6.3 ± 1.1** | +3.4 ± 0.8 |
| of it: the file's own move | +1.6 ± 0.4 | +3.2 ± 0.6 | +1.0 ± 1.3 | +2.3 ± 0.5 | +2.0 ± 0.4 |
| Somebody stays in, believed and true | 0.19, 0.22 | **0.28, 0.11** | 0.28, 0.33 | 0.29, 0.31 | |
| Our chips when somebody does, believed and true | +34, +58 | **+43, -2** | +41, +29 | +42, +21 | |

**Is the belief too high everywhere?** No. It is clearly too high at the amateurs and the folk (20 and 10 errors). At learned it may be (2.1 errors, 2.5 were asked), and at formula it is rather too low.

**Is there one culprit?** No. What a call brings comes nearest: it is more than half of the gap and clear in the mean. But it goes the other way at formula, by 3.9 errors, and the rule asked for a part that is nowhere clearly the other way.

## What can be said

- **The council can't tell the tables apart.** At formula it believes the least and wins the most. A forecast in which every table looks the same can't be mended by one number for all of them. That is why `shy=` won at the amateurs and lost at formula.
- **It is rather the hands than the chance of a call.** At three of the four tables people stay in about as often as believed. The folk do it 31 times in 100 against 29 believed. So in the spots that the council picks, the gap of `../big_bets/` doesn't show at the folk. That fits with `shy=` winning nothing there. Only the amateurs fold far more often than believed, and then stay in with the best hands alone.
- **Two small things are wrong in the same way at every table:** the luck of the choice (0.8 bb a bet) and the file's own move, which is worth 2.0 bb more than the council's play-outs say. Together they are under half of the gap, so they are no culprit. Taking 3 bb off every huge bet would mostly hit bets that the council believes in only a little, and at formula just those win 8.5 ± 2.4.
- **At the amateurs no belief is high enough.** Huge bets lose there whether the council believes in up to 5 bb (-4.1 ± 2.7), 5 to 15 (-2.8 ± 0.7) or 15 to 40 (-3.9 ± 1.9). At the folk a higher belief does win more: -1.9 ± 2.2, +2.6 ± 0.9, +6.4 ± 1.5.
- **Its other moves are believed to be twice as good as they are too,** 3.7 ± 0.1 bb against 1.9 ± 0.2 won. But they win at every table, and mostly a higher belief wins more: 15 to 40 bb believed is 13 won at formula, 25 at the amateurs and 20 at the folk. Only at learned it is 0.6 ± 3.8.

**A hint, no more, and not tested:** what is missing is a sign at the table that tells players who stay in only with the best hands from players who stay in with worse ones. One number for everybody can't give it, whether it corrects the call or the price. Cards shown after a called huge bet are the plainest such sign, and they are rare: for any one player about once in two sessions of 300 hands at the folk, and once in six to thirteen at the others.

## Can the figures be trusted?

- **The diary changes nothing.** All 16,444 moves at the four tables and their prices are those of `../big_bets/`, to the last digit (`read.py same`).
- **"Believed" is what it chose by:** the same deals. A test shows that every move that leaves the file has its gain above one standard error there (`engine/crates/council/tests/diary.rs`).
- **The four parts add up** to believed less won at each table.
- The sessions are the ones where the question came up. So the table is a finding about these players and these cards, not a confirmed law.
- The price lets us play on by the file. The council would play on otherwise, but after a bet of more than three pots there is seldom anything left to play.
- The splitting of a call into "how often" and "what it brings" is one of several ways. It is done at the mean of both sides.

## To see it again

```
bash run.sh LAB PROGRAMS OUT && python3 read.py same OUT CHIPS && python3 read.py huge OUT
```

`CHIPS` are step 4's rows (`../big_bets/rows-chips.tgz`). `rows.tgz` has the diaries. The word `diary=4` is for trials only and off by default: `engine/crates/council/src/diary.rs`.

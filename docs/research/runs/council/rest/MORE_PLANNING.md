# Does more planning win more? ($0, the lab file; the rule stands here before the first counted hand)

**Status, 30 December 2026, 22:16 UTC: the first look says GO ON; the counted evenings run through the night and are read once.** The manager's order of 20:33 UTC: planning ahead became twice as cheap ([PLANNING_FASTER.md](PLANNING_FASTER.md)), and `ahead=12:2` was chosen when it was dear.

**Like you're five:** when our robot asks itself "and what will I do then?", it throws the dice only 12 times and imagines only 2 kinds of each clumsy player. Would it win more if it threw them 24 times, or imagined 4 of each?

**Who sits:** B's council with `trust=10:0.15` (the untold form that sits the exam as `safe`), without the thinking on top. `12:2` is today's plan; against it `24:2` (twice the deals), `12:4` (twice the models) and `24:4` (both). Everything on the exam's engine, 451f69196.

## 1. The first look, free of chips

Nine councils sit behind one chair with the same notes, and each says what it would do; `12:2` moves ([more_look.rs](more_planning/more_look.rs)). Only decisions count at which all of them are open. Tables: five of each of the exam's three weak kinds, five of the folk, five of `gut`, and two `formula` beside three of a strong file; 2 evenings of 150 hands each, cards 1,321,901.

- **Read:** in how many of 100 open decisions `12:2` moves otherwise with other dice (`salt=2`); the same for B without a plan (its own judge throws those dice too) and for `24:4`; and in how many each bigger plan moves otherwise than `12:2`. By street.
- **Stop here** if `12:2` differs from itself with other dice in 2 of 100 open decisions or fewer. Then there is nothing to win.

**What it said (21:50 UTC, 1,544 open decisions).** In how many of 100 open decisions the move is another one:

| | `formula` (340) | `amateur` (279) | `learned` (197) | Folk (318) | `gut` (404) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B without a plan, other dice | 15.6 | 11.8 | 12.2 | 12.6 | 13.4 |
| **`12:2`, other dice** | **30.6** | **24.4** | **17.3** | **19.8** | **20.5** |
| `24:4`, other dice | 25.6 | 24.0 | 16.8 | 19.8 | 19.1 |
| `12:2` beside B | 22.6 | 22.2 | 16.8 | 17.0 | 13.4 |
| `24:2` beside `12:2`, same dice | 15.6 | 13.3 | 7.1 | 11.3 | 7.4 |
| `12:4` beside `12:2` | 15.0 | 12.5 | 7.1 | 11.6 | 7.2 |
| `24:4` beside `12:2` | 14.1 | 13.6 | 7.6 | 9.7 | 8.2 |
| ms a decision: `12:2`, `24:2`, `12:4`, `24:4` | 279, 400, 302, 431 | 285, 399, 295, 428 | 118, 175, 131, 190 | 271, 386, 281, 407 | 169, 248, 185, 277 |

- **Go on:** `12:2` agrees with itself far less than nearly always.
- **But a bigger plan hardly wavers less** (`24:4` beside itself). The wavering comes from the judge around the plan, whose own dice are the same for all four, and from moves that are nearly worth the same. With twice and four times the judge's own deals (`deals=2`, `deals=4`, both with `12:2`; 168 open decisions at `formula`) it goes from 33 to 27 and 24 of 100, for twice and four times the time.
- Most of the wavering is before the flop (`formula` 44 of 100 there, 14 to 17 later).
- **At the mixed table nothing can be won:** `trust=` lets it plan almost nowhere (6 open decisions in 300 hands). It isn't played.

[look.tar.xz](more_planning/look.tar.xz), read with [look.py](more_planning/look.py) and [deals.py](more_planning/deals.py).

## 2. The counted evenings (written before the first one; no counted hand had been played)

**The ruler is changed, and why.** The plan was the exam's `forks`. Two practice evenings with it: one evening's figure for `24:4` was -100 bb/100, and two single hands made most of it; the best 230 evenings that fit into the night would be off by more than 3. So [more_price.rs](more_planning/more_price.rs) does this instead:

- All councils sit behind one chair with the same notes, `12:2` moves. Where they are open and differ, **each different move is played out on the same 200 deals.** The others' cards are drawn from what these very players' own ways make of everything they did in the hand (their strategies are open books; no council sees that), they move as they do, and B's council plays on for us.
- B plays on, and not our plain file, because a planned move counts on what we do later. With the plain file it would be told that nothing comes later. In one practice evening of 150 hands at `formula` that turned the answer around: by the file B's moves looked 89 bb/100 better than the plan's, by the council 10 worse (one evening, so only a hint of how much hangs on it).
- What a plan wins more than `12:2` is the sum over the decisions, in bb/100. It is right to the first order: the spots are those that `12:2` comes to.
- `gut` isn't priced: nobody opens its strategies. So it has only the look above.

**Who:** B, `12:2`, `24:2`, `12:4`, `24:4`, and one of mine that the manager didn't ask for: `deals=2` with `12:2`, because the look says that the judge's own dice waver most. It has no part in the rule.

**How many:** rounds of seven evenings of 300 hands, two each of `formula`, `amateur` and `learned`, one of the folk (1,317,841, 849 and 859 in turn). No round begins after 07:00 UTC on 31 December; the last one is played to its end. Cards 1,321,903, 904, 905 and 907. Nobody looks at a figure before.

**The rule, read once:**

1. **The ruler has to know what we know:** `12:2` ahead of B in the mean of `formula`, `amateur` and `learned` by 2 errors. If not, it can't judge plans, and nothing is said.
2. **A bigger plan is worth going on with** if the best of the three wins at least **3 bb/100** more than `12:2` in the mean of the three weak kinds, and at least **2 errors**. With three tries one is over 2 errors by luck about 6 times in 100, so whatever passes is a candidate and is played again on fresh cards before anything is built on it.
3. **Beside it, no bar:** the folk, `deals=2`, ms a move, and by street what `12:2` wins more than B and what a bigger plan adds. If nearly nothing comes late, a bigger plan is only needed early.

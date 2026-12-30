# The cheat's figures, checked by somebody who didn't write them

**First word, 30 December 2026, 02:30 UTC, on 1 and 2.** Read at d1f36fe7f, with the archives that were there at 02:14 UTC. $0. Own program: `check/figures.py`, which uses nothing of `read.py`, `pays.py`, `sums.py` or `paper.py`. bb/100, one standard error after the ±. A: `lent-rise-*`. B: `trim-rise-*`.

**Like you're five.** The adding up is right. But next to one of ours alone, the sum lets the cheat play in a silly way: he takes nine more from our robot and gives up a hundred and more that the weak players beside it would have paid him. No clever cheat does that. Played cleverly, he takes about two from B there and about nine from today's bot.

## In short

1. **What a strike is worth: right.** All 44 figures that exist for five and two of ours, and all for one alone, come out the same to the last digit, middle and error.
2. **The sum follows the account's rules: right.** My own sum gives today +13.5, +6.3 and B +0.8, +3.2 (five, two), as `menu` does.
3. **WRONG: the attacker that `menu` picks for one of ours alone.** For five and two an attacker is docked what he is behind at our plain file. For one alone nobody is docked. There it matters most (below). For B `menu` would print about +9 to +11 and the right figure is about **+2**. So B's rule ("no more than today's, with one alone too") would fail for no reason.
4. **WRONG, small: today's figures.** Two of ours: +7.7, not +6.3. One alone: +8.3, not +9.3.

## The attacker beside weak players

What each wins a hand at that table with **our plain file** in the chair, so without any council (32 sessions a kind):

| | `trap6` | `fcpa6` | `trap-all` |
| --- | ---: | ---: | ---: |
| `formula` | +1.032 ± 0.049 | +1.382 ± 0.059 | **+2.254 ± 0.071** |
| `amateur` | +1.298 ± 0.070 | +0.985 ± 0.057 | **+2.293 ± 0.093** |
| `learned` | +1.821 ± 0.053 | +1.498 ± 0.046 | **+4.311 ± 0.118** |

`trap-all` wins 100 to 250 bb/100 more there than `trap6`. For B `menu` would take `trap6`, who gets 0.094 ± 0.023 a hand more from B alone, and leaves 1.0 to 2.5 a hand lying at the same table. By the rule of the other two columns ("who is behind is docked that") only `trap-all` counts:

| One of ours alone, a hand | Today | A | B |
| --- | ---: | ---: | ---: |
| `trap-all` | +0.096 ± 0.038 (3 kinds, 8 sessions each) | +0.270 ± 0.085 (`learned` only) | **+0.023 ± 0.031** (`learned`, `amateur`) |
| `trap6`, not docked | +0.013 ± 0.026 | +0.132 ± 0.047 | +0.094 ± 0.023 |

**The mend:** in `menu`, for one alone, take `trap-all`'s row, or dock each attacker what he is behind at `with_file`. For today and for A nothing changes, they have `trap-all` already.

## Is today's council summed up by the same rule?

Yes in the main: the same program, the same payers, the same attackers, the same way to pick the worst. Four differences:

- **Alone, what a strike is booked is lent from five for today (+0.092) and measured for B.** Where it was measured it is about 0 (-0.009 to +0.025). With 0 today's figure is +8.3.
- **Two of ours: the worst is picked by the strike a hand, not by the evening.** `trap6` has 0.131 and `trap-all` 0.128, but `trap-all` is booked more, and his evening is +7.7. `trap6`'s is +6.3.
- **Five of ours: the account gets `trap6`'s bookings and `trap-all`'s difference.** `trap-all` is really booked less at our plain file (-0.085 a hand, `trap6` -0.034). With his own bookings today's figure is +10.6 and B's stays +0.8. On the safe side.
- **Today's has 8 sessions a kind alone, B 32.** Today's alone is +8.3 give or take 3.8, so the column can hardly tell two forms apart. **Worth playing now, $0:** today's way alone, sessions 8 to 31 (`strikes.sh formula ... today`, the same for `amateur` and `learned`), about 35 minutes a kind on the machines that just finished them. They stand on the same deals as B's 32.

The rest (upper bounds, guesses, the plans left out) follows at 04:30 UTC at the latest.

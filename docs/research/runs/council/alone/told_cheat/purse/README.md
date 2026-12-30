# The fallback: a told council with a smaller purse

**Status: rule written on 30 December 2026, 12:39 UTC, before the hands of our side were played and before any row of [`../`](../README.md) was read.** $0, on paper and in one container. It adopts nothing.

If the told form `trim-rise-0.04-told` gives a cheat too much, what could hold him? Not the line: it is open to him in 97% of the hands. The manager's idea is the purse: `credit=` is what the council trusts a player with before he has given anything, 60 blinds today, and every open hand costs 0.19.

## What he gets (his side, on paper)

An evening is worth 100 x s x g to him: g is what a strike is worth a hand (read in `../`), s the share of his 300 hands in which his purse covers one and the gate is open (after 9 hands).
His purse is filled by what the council books as his gifts. `cheat.py` counts s with the bookings of 160 evenings of `trap-all` among the lab's strangers (80 of `../count.sh`, 80 of `../../among_strangers/`). He may take a new name every 17, 30, 60 or 110 hands: then he starts with a new purse, and has to open the gate again. The largest s counts.

**Read at 12:42 UTC ([`cheat.txt`](cheat.txt)): a smaller purse hardly holds him.** The last column says up to which worth of a strike (upper figure, blinds a hand) the purse keeps the limit.

| Credit, at 0.19 a hand | He may strike in, one name | With the best new names | Holds up to |
| ---: | ---: | ---: | ---: |
| 60 (today) | 95% | 95% | 0.059 |
| 40 | 92% | 92% | 0.061 |
| 30 | 90% | 90% | 0.063 |
| 20 | 86% | 86% | 0.066 |
| 10 | 81% | 81% | 0.071 |
| 5 | 77% | 77% | 0.075 |
| 0 | 73% | 73% | 0.080 |

- **Why:** he pays by himself. His wild play is booked as a gift of 0.14 blinds a hand in the lab (0.10 among the real strangers), against a price of 0.19. And an account never falls below zero, so his bad luck is forgotten and his good luck counts.
- So a second limit on what the credit alone may cover is no way out either: that is the last line, 73%.
- **With `debts=on`** bad luck stays. Then 20 holds up to 0.068, 10 up to 0.078, 5 up to 0.090 and 0 up to 0.114.
- **A higher price** binds somebody who keeps his name (0.76 with a credit of 10: 34%), but with a new name every 30 hands he gets 52% again, because each name brings a new credit. Only a small credit helps there.

## What it costs us (our side, played)

The lab's mixed tables with two and with three weak ones of five, five kinds, beside each of two strong strangers, 12 sessions each, 240 in all ([`mixed.sh`](mixed.sh), seed 1,320,592; people by 1,316,671 from session 155,000 on, the folk's by 1,317,859 from 140,000 on).
One arm has a purse of 900, which never runs dry, and its book is kept hand by hand (`room --books`). From that book `ours.py` works out for any purse in which hands somebody's account wouldn't have covered, and what the council's own moves there were worth. Credits of 20 and 5, and 20 with `debts=on`, are played beside it on the same cards, to check the sum.

## The rule

1. **A purse holds** if 100 x s x g is at most 5 bb/100 more than what B untold gives him (100 x 0.105 x g), by the middle g and by the upper one, for the perfect and the clever cheat. So s may be at most 0.105 + 0.05 / g, with the upper g.
2. **The largest credit at price 0.19 that holds is the fallback.** If none does, that is said.
3. Beside it, by the same rule, two other ways to make the purse tighter, both words that the engine has: `debts=on` (the account remembers bad luck: today it never falls below zero, so a lucky streak after a bad one counts as new gifts), and a higher price a hand (0.38, 0.57, 0.76; 0.76 is what a council pays that suspects one copy of itself).
4. Among the ones that hold, the one that costs us least by `ours.py` is named. An error of its cost stands with it. It would need its own exam.

# Does the raise's repair hold off its own size? (registered 23 Dec 2026, before it ran)

Part A of `RUNG.md` read W2-a as **not settled**, and after the fact (`results/after_a.txt`, section 3)
LBR6-wide-T turned out to be a poor test of it: it raises over limpers, so it plays a limped pot of
three or more in 0.8% of its hands, against 9.2% for fcpa6. The hole is in those pots. This reads them
with raises of other sizes. A diagnostic: it promotes nothing and changes no registered rule. $0, no
training. It runs after `SPLIT.md`'s readings, beside the 256M rung.

## The exploiter

`off6`: fcpa6 with bets and raises of **0.5 and 2 pots** in place of one pot, all in as before, and
the same preflop play. So it meets the same pots as fcpa6 and never uses the one-pot raise that MW
and MWI train against. Both sizes are in wide-T's training grid; none is from the held-out grid. A
named setting of `lbr6`, unit-tested, in no gate, built apart from the rung's binaries (the build's
sha256 and a check that it plays fcpa6 as the screen's binary did are kept with the results).

## Readings

M, MW and MWI, 64M files, both seeds: 100,000 deals on 1,316,268 (the screen's), the exploiter's
preflop S of the same seed, by line. Six runs. S isn't needed: it never plays a limped pot of three
or more, so an arm's figure in that cell is its excess over S.

## What is read, once

In `line limped & players 3+`, bb/100, paired by deal, both seeds' mean. L(Y) is what `off6` wins there
from Y; the **share repaired** is (L(M) - L(Y)) / L(M), its SE from the deals. With fcpa6 it was 0.45
for MW and 0.57 for MWI (known, after the fact).

| 95% interval of the share, MW | Reading |
| --- | --- |
| all at or above 0.25 | The repair **holds** off its own size |
| all below 0.25 | It **does not hold** |
| else | **Not settled**, with the side the figure is on |

The same for MWI, whose share also counts meeting fewer of these pots. If L(M) is not above zero at
z >= 2.5, `off6` finds no hole to repair and the share is not read. Beside them: L(M) with `off6` against
`fcpa6` (is the hole as large?), and the same differences in all flops of three or more.

**What it can't show.** `off6` picks between two sizes and all in. Against an attacker free to pick
any size, one pot included, the loss is at least the larger of the two readings.

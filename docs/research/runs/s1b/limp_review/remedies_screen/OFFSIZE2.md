# The other arms off the raise's size (registered 23 Dec 2026, before it ran)

`OFFSIZE.md` was read once on 23 Dec (`results/offsize.txt`). In limped pots of three or more, against
an exploiter that bets half a pot or two pots (`off6`), MW repairs 0.24 of M's loss and MWI 0.42.
That test left S out, so it can't say whether MWI is still about as hard to exploit as S when the sizes
change, and it left out L2W, the cheap fallback. This reads both. A diagnostic: it promotes nothing
and changes no registered rule. $0, no training, beside the 256M rung.

**Known before this was written:** everything in `results/offsize.txt`, so the differences between M, MW
and MWI, and that condition 2 below holds for MW and MWI (z -6.65 and -10.35). **Not known:** any `off6`
figure for S, SW, L2 or L2W, so every X3 below.

## Readings

S, SW, L2 and L2W, 64M files, both seeds, exactly as `OFFSIZE.md` read M, MW and MWI: `off6`, the same
binary, 100,000 deals on 1,316,268, the exploiter's preflop S of the same seed. Eight runs of about 8
minutes.

## What is read, once

bb/100, paired by deal, both seeds' mean, SE over deals.

1. **X3 off the size**, for M, MW, MWI, L2 and L2W: what `off6` wins from the arm minus what it wins from S in
   flops of three or more. An arm **closes the hole off its size** by the screen's own rule (PREREG.md,
   section 6): X3(Y) at most half of X3(M), and X3(Y) - X3(M) at z -2.5 or below with both seeds below 0.
   If X3(M) is not above zero at z 2.5, the rule is not read.
2. **L2W's share repaired** in `line limped & players 3+`, (L(L2) - L(L2W)) / L(L2), with OFFSIZE.md's rule:
   95% interval all at or above 0.25 "holds", all below "does not hold", else "not settled". With fcpa6 it
   was 0.42 (known).
3. Beside them, no rule: the total over S for each arm, MWI and L2W minus SW, and the same lines with fcpa6
   (known, from the screen).

**What it can't show.** `off6` is one other set of sizes. An attacker free to pick any size wins at least the
larger of the two readings.

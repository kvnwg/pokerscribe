# Splitting the missing size from the misread size (registered 23 Dec 2026, before it ran)

The screen can't tell (a), the tree never having trained against a pot-size raise in pots of three or
more, from (b), such a raise being read as all in. MW mends both at once. This reads MW's two trained
64M files with the misreading switched back on. A diagnostic: it promotes nothing and changes no
registered rule. $0, no training. It runs after part A of `RUNG.md`, beside the 256M rung.

## The misreading arm, MWx

MW's file with the play-time rule `multiway-raise-all-in` added to the readings' `never-all-in+
near-all-in`: after the flop, with three or more players in, another seat's raise of a bet is read as
all in, as M's tree reads it (all in is M's only raise there). A first bet and the seat's own raises
are read as they are. The rule is off by default, unit-tested, and built apart from the rung's
binaries; the build's sha256 and a check that it plays MW exactly as the screen's binary did are
recorded with the results.

**A side effect, and its control.** MW's own seats raise the pot too, and MWx also misreads its
table-mates' raises, which never happens to M. So both files are also read with `menu6`, where the
exploiter never raises the pot: what MWx loses there more than MW is the side effect.

## Readings

100,000 deals on 1,316,268 (the screen's), the exploiter's preflop S of the same seed, by line, both
seeds: MWx with `fcpa6`; MW and MWx with `menu6`. M and MW with `fcpa6` are the screen's, already read.
Six runs of about 7.5 minutes.

## What is read, once

In `line limped & players 3+` (the leak), bb/100, paired by deal, the two seeds pooled; the same for all
flops of three or more beside it.

- **G** = M - MW with fcpa6: the whole repair (+3.19 ± 0.35, already read).
- **B** = (MWx - MW with fcpa6) - (MWx - MW with menu6): what misreading the exploiter's raise costs.
- **Share b = B / G**, its SE from the deals.

| Share b | Reading |
| --- | --- |
| at least 0.75 | Reading the raise as it is makes up most of the repair: (b) |
| at most 0.25 | Having trained against the raise makes up most of it: (a) |
| between | Both; the share is the split |

If the 95% interval of the share crosses 0.25 or 0.75, the reading is given as "leans to", not as
settled.

**Its known bias.** MW learned to answer an all-in raise in a game where a pot raise was also there, so
an all-in there means a stronger hand than in M's game, and MWx may fold more than M does to the same
misread raise. That pushes b up, past 1 if it is strong. A share above 0.75 therefore means "at most
that much is (b)"; a low share is the safer finding.

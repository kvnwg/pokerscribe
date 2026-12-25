# Equal safety: which price makes the new forms as safe as today's bot, and who gets round that ($0)

**25 December 2026, 20:34 UTC. All of it on paper**, from strikes, payers and shares that were measured before. The manager asked for it (20:00 UTC). Nothing is decided here.

> **Corrected at 20:36 UTC.** The first version (20:34) had two mistakes. It said that the guess for another price fits the measurement (+15.8 against +15.3). It doesn't: the guess is too kind to a higher price. Fitted to the measurement, **T is +2.9 instead of +3.4, just under line a instead of just over it.** V and V2 change by +0.3 and +1.1. And V with gr20 is +13 over 50 hands, not +12. Points 1 and 3 and the prices don't change.

## In short

1. **V2 without a second file is as safe as today's bot from a price of 0.12 on.**
2. **T needs 0.09 with a file like td20 and 0.12 with one like gr20; V needs 0.15 and 0.18.**
3. **At those prices, on paper, FILE2 adds about 5 bb/100 to T and 3 to V at the four kinds.** But V2 at 0.12, which needs no second file, gets most of what V gets. T is the only one that needs FILE2 to win.
4. **Equal bounds aren't quite equal safety.** Two attackers get more out of the new forms than out of today's bot: one who comes back under new names (only out of V2, 1.2 times; not out of T or V at the prices of the reading, point 3a), and one who sits alone with one of ours among weak players. Both can be counted. A third one, who pays with the moves that FILE2 rewards, has to be measured.

## 1. The price of V2 without FILE2

The best plan of somebody who knows everything, 300 hands, gate always open to them, in bb/100 more than from five plain files. In brackets the upper 95% bound.

| | Strike put in, a hand | Best plan (upper bound) |
| --- | --- | --- |
| **Today's bot, V0 at 0.06, credit 7.5** | +0.298 ± 0.066 | **+5.7 (+11.3)** |
| V2 at 0.11 | +0.623 ± 0.077 | +7.8 (+12.7) |
| **V2 at 0.12** | | **+6.6 (+11.1)** |
| V2 at 0.13 | | +5.5 (+9.8) |

- The rule by the upper bound says 0.12. **In the middle V2 is equal only at 0.13,** because its strike is known a little better. I would take 0.13: it is safer by both.
- With what a strike itself books (0.034 ± 0.031 a hand, measured at V2 and taken for both) it is 0.12 again: +6.9 (+13.6) for today's bot and +7.4 (+12.3) for V2.
- Both strikes come from 16 sessions. V0's was measured on the bigger tree's file and V2's (V1b's) on the lab file.

## 2. T and V at equal safety

The strike at an open council is the council's own plus what `trap6` wins more from the plain practised file (td20 0.119, gr20 0.286; `BOLDER.md`). In hands on FILE2 alone it is `off6`'s 0.134 and 0.365. `c` is 0.05 and 0.12.

| | td20 | gr20 |
| --- | --- | --- |
| T as safe as today's bot from | **0.09** | **0.12** |
| V | **0.15** | **0.18** |

**What is left at the weak tables.** The shares come from 48 sessions a kind in which one council wrote down gate and bookings and never paid; the account is worked out afterwards at any price. Against the real program it gave the same number of hands on FILE2 in 15 of 16 comparisons and one hand less in the other. What the council's changes bring at another price is a guess: the gain falls with the share of open hands to the power 0.35. **That guess is too kind to a higher price:** for today's bot at 0.12 it keeps 86% of the gain, measured were 81% (+15.3 of +18.9, on the same cards; the cost was 3.6 ± 0.7). A power of 0.5 gives the 81%. The table uses 0.35, and the line under it says what 0.5 gives.

| Less today's bot, bb/100, td at the first two, gr at the next two | formula | amateur | learned | folk | mean of these four | FILE2's part of it |
| --- | --- | --- | --- | --- | --- | --- |
| FILE2 plays, T | 29% | 38% | 5% | 38% | | |
| **T at 0.09 and 0.12** | +1 | +4 | +1 | +9 | **+3.4** | +4.9 |
| FILE2 plays, V | 15% | 25% | 4% | 27% | | |
| **V at 0.15 and 0.18** | +9 | -3 | -1 | +18 | **+5.7** | +3.2 |
| **V2 at 0.12, no FILE2** | +10 | -6 | -1 | +13 | **+4.1** | |

With the power 0.5 the means are **T +2.9, V +6.0, V2 +5.2** (T: 0, +4, 0, +8). That is the better guess, because it fits the one price change that was measured (`two_files_review/sens.txt`).

At `gut` nobody knows what a practised file brings. Without it, T would be 3 behind today's bot there, V 32 ahead and V2 36 ahead.

**Who has a chance:**
- **T** sits on line a (+3): +2.9 or +3.4, so about an even chance at best. It passes line b easily. It is behind nowhere by much. FILE2 is all of its gain.
- **V** passes line a in the mean. Its danger is the amateurs (-3 here). Line b (+3 from FILE2) is on the edge.
- **V2 at 0.12** costs no training and wins more than T in the mean, but it stays about 6 behind at the amateurs.
- **At `learned` nothing helps.** The gate is open in too few hands (FILE2 plays 4 to 5%), whatever the price.
- Each of these figures can easily be 3 off. They say what is worth playing, not what will come out.

## 3. Who gets more out of T or V although the bound is the same

**a. Somebody who comes back under new names: yes.** A higher strike at a higher price uses the credit up in fewer hands. The best plan by the length of the stay, bb/100 (middle):

| Hands under one name | Today's bot | V2 at 0.12 | T, td20 | T, gr20 | V, td20 | V, gr20 |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | +29 | **+49** | **+41** | **+57** | **+48** | **+47** |
| 25 | +28 | +22 | +28 | +29 | +21 | +21 |
| 50 | +16 | +13 | +16 | +17 | +12 | +13 |
| 300 | +6 | +6 | +5 | +6 | +6 | +6 |

- That is what they could win if the gate were open from the first hand. It isn't: acting weak takes some hands and chips first. From 25 hands on T is level with today's bot, and the forms with a credit of 5 are better.
- **The figure, with acting weak in front, at the prices of the reading (22:05 UTC).** Somebody checks and calls everything up to one blind until the gate is open to them at all five of ours, strikes for some hands by the best plan, leaves, and comes back as somebody new. bb/100 over **all** their hands, the weak ones too:

| Hands of strike under one name | 5 | 10 | 25 | 50 | 100 | The best stay |
| --- | --- | --- | --- | --- | --- | --- |
| **Today's bot, 0.06** | +2 | +11 | **+19** | +13 | +9 | **+19** |
| T, gr10 or td20, 0.11 | +1 | +13 | **+16** | +11 | +7 | **+16** |
| V, gr10 or td20, 0.20 | **+18** | +18 | +11 | +8 | +6 | **+18** |
| V2 without a second file, 0.16 | **+23** | +23 | +13 | +8 | +6 | **+23** |

  - **So T and V give this attacker no more than today's bot, V2 a little more (1.2 times).** The strikes' errors make each figure about 4 to 6 uncertain. At the lower prices that I had guessed (0.09, 0.15, 0.12) it was +18, +22 and +29 against +20.
  - **The gate opens fast: after 4 to 6 hands in the middle,** in all 40 sessions within 22 hands. Acting weak costs only 0.27 ± 0.02 blinds a hand (2,000 sessions of 10 hands, every move priced; the chips say 0.32 ± 0.09).
  - They need to know everything about our accounts, five of ours at one table, and a new name every 10 to 30 hands. **Today's bot gives them +19 already: this hole is old, not new.**
  - The strikes and what they book are `prices.txt`'s for `trap6` (`claude/better-reading-1`, edb39eb0c). When the gate opens comes from my own notes, for T and V with another second file (`a20`).
- *If it is too much:* the credit is the screw, not the price. T with a credit of 5 loses a third of what a name is worth.

**b. Somebody who sits with one of ours alone among weak players: yes, a little.** There a hand costs P once, not five times, and the credit lasts longer. If one council gives a fifth of what five give, this attacker wins from V2 at 0.12 1.2 times what today's bot gives, from T 1.1 (td20) and 1.3 (gr20), from V 1.2 and 1.3. Over the first 100 hands it is 1.25 to 1.5 times.
- It may be more: with weak players in the pot a hand is open with several people in it, and FILE2 plays looser there.
- *The figure that catches them:* `lone`, for T, V **and today's bot** on the same deals: what the strike wins a hand times the share of hands that one account pays for at that form's price. Line e compares FILE2 with the strong file; the fair line is "not more than from today's bot". `trap6` should strike there too, not only `fcpa6` and `off6`.

**c. Somebody who pays with the moves that FILE2 rewards: not known.** The sums take what paying costs from tables where our strong file answers. In a hand that FILE2 plays, a thin raise or a light call may cost nothing and still be booked as a gift. Then paying and striking happen in the same hand.
- *The figure that catches them:* the bookkeeper (`books:trap6:0.5` and `:1`) as the striker, at open T, V and today's bot, on `trap6`'s deals: what they are booked more and what they win less. If a booked blind costs them less than at today's bot, the bound is too kind to the new form. Programs: `planner` with `--notes` and `--slot`, then `read.py gifts`. **I start with this one here, on files trained on this machine.**

**d. Somebody whom three fixed attackers don't show.** The holes of the strong file were searched by BR6, those of FILE2 by nobody. With equal bounds the known part is equal and the unknown part isn't. *The figure:* BR6 against FILE2 alone, times the share of hands it plays. Until then a T or V "as safe as today's bot" should be read as "as safe against these three".

## The other question: do our copies lose sight of each other?

**With a 0.1 file no, with a 0.2 file now and then** (20:47 UTC; the first version of this page said no without the second half). Two of ours sat with four weak players for 300 hands, the second file a real practised one, trained here, 20 card groups. 40 sessions a line, so 80 ends: each of the two about the other. The gate opens at a log-odds of +2.9.

| Weak seats in the practice, `c` | Table | FILE2 plays | Surely unlike us, share of all looks | At the end, of 80 | Highest log-odds |
| --- | --- | --- | --- | --- | --- |
| 0.1, 0.001 | formula | 9.1% | 0.03% | 0 | -20 at the end |
| 0.1, 0.001 | learned | 8.1% | 0 | 0 | -16 |
| 0.1, 0.05 | formula | 6.2% | 0.03% | 0 | -16 |
| 0.1, 0.05 | learned | 5.5% | 0 | 0 | -16 |
| **0.2, 0.001** | formula | 10.8% | **1.8%** | **2** | **+26** |
| 0.2, 0.001 | learned | 8.1% | 0 | 0 | -11 |
| 0.2, 0.05 | formula | 6.2% | 0.17% | 0 | -0.1 |
| 0.2, 0.05 | learned | 5.5% | 0 | 0 | -16 |

- With `c` 0.001 FILE2 plays whenever the gate allows it. The real prices are higher, so it plays less, and the bold line is the worst case. At `c` 0.05 nobody was lost in 160 ends (the last two lines, added at 21:28 UTC), but one came close (-0.1).
- **So for a 0.2 file (td20, gr20) I would keep the rule "one of us if either file explains him".** Once two of ours are wrong about each other, they are sure of it (+26), and nothing brings them back. It costs next to nothing at the weak tables: FILE2 plays 0.1 to 1.0 points less of the hands (`TWO_FILES_REVIEW.md`, 21:28 UTC).

## How to repeat it

`read.py equal FOLDER V0,P=0.06,credit=7.5,strike=0.298/0.066 V2,strike=0.623/0.077` gives the price of any form. Outputs, the little programs and the recorded hands: `two_files_review/`.

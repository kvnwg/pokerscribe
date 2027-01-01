# The flop: the files know more than our thinking uses

**Plan and rule, 1 January 2027, 04:24 UTC, before the first counted hand.** $0. It changes no bot; what says yes goes into the whole evenings ([`evenings/`](evenings/README.md)).

**Like you're five.** When the first three cards lie on the table, our bot thinks. It also has five friends with playbooks. If it simply did what the friends find best on average, it would win about 3.5 more per 100 hands from strangers than by its own thinking. If it lets the friends help *inside* its thinking, it wins only 0.3 more. Why so little? Because the thinking stops when the next card comes, and for everything after that it expects the other player to do whatever hurts most. So good advice for this card drowns in fear of the next ones.

## What came out (read once, 1 January 2027, 07:09 UTC, by the rule below)

24,000 fresh hands a table, 14,418 flop decisions, one move at a time; the files are our own four and `five`, none of them sits at a table; bb/100 over today's thinking.

| | outside | second | small | the three alike | other moves in 100 hands |
| --- | ---: | ---: | ---: | ---: | ---: |
| a: half the trust, no brake | +0.50 ± 0.23 | +0.45 ± 0.25 | -0.09 ± 0.26 | +0.29 ± 0.14 | 4.5 |
| **b: and he goes on from the flop's end as our file does** | +0.62 ± 0.24 | +0.54 ± 0.24 | -0.03 ± 0.27 | **+0.38 ± 0.14** | 4.8 |
| c, d: three quarters, without and with that (looks) | | | | +0.57 ± 0.17, +0.70 ± 0.18 | 5.5, 6.2 |
| e, f: the whole trust, the same (looks) | | | | +0.21 ± 0.34, -0.41 ± 0.37 | 9.2, 10.5 |
| the files' own move, any lead | +2.95 ± 0.40 | +4.04 ± 0.44 | +3.54 ± 0.40 | +3.51 ± 0.24 | 7.5 |
| **the files' own move, a lead of half a blind or more** | +2.69 ± 0.39 | +3.29 ± 0.43 | +2.68 ± 0.40 | **+2.89 ± 0.23** | 3.0 |
| the same, a blind or more | +2.11 ± 0.37 | +2.39 ± 0.40 | +1.64 ± 0.37 | +2.05 ± 0.22 | 1.4 |
| `five` asked alone, any lead | +0.32 ± 0.51 | -0.45 ± 0.54 | -1.57 ± 0.51 | -0.57 ± 0.30 | 7.5 |

- **Rule 1: b goes into the whole evenings,** just (2.7 errors, and 0.3 was the least). **Rule 2: the round's end as our own file plays it isn't worth a word of its own:** b less a is +0.09 ± 0.05.
- **Rule 3: YES. The files know more than the thinking uses:** their own move, where it is half a blind ahead, wins +2.51 ± 0.23 more than b, at each of the three tables by more than 5 errors. It touches 3 hands in 100. So it sits in the whole evenings as an arm of its own. The look of the old rows (+3.15 ± 0.31, with other files) came out again on fresh hands with our own helpers.
- **Rule 4 (the dear form g) waits** for its own rows at the same hands.
- **What it doesn't say:** all three tables are files. Who stops to think on the flop may give much less, as on the river ([FREE.md](FREE.md)); the evenings' fourth table is there for that. And a move picked because five books like it can be learned by somebody who studies us: the attacker is asked before an exam.

## What we saw (a look, nothing is decided by it)

The flop's test of 31 December was broken off when the exam began. Its rows were read once on 1 January at 04:18 UTC, as the [page](README.md#the-flop-yes-it-can-lean-too-built-off-unless-named-not-tried-for-strength) says: 24,000 hands at the outside bot's table, 12,000 at `second`'s, 20,000 at `small`'s; the files that were asked are the strangers of the other tables and `five`; bb/100 over today's thinking, one move at a time.

| | outside | second | small | the three alike | other moves in 100 hands |
| --- | ---: | ---: | ---: | ---: | ---: |
| leaning, half, today's brake | +0.15 ± 0.12 | +0.07 ± 0.29 | +0.54 ± 0.17 | +0.25 ± 0.12 | 2.3 |
| leaning, three quarters, today's brake | +0.31 ± 0.22 | +0.18 ± 0.29 | +1.21 ± 0.30 | +0.57 ± 0.16 | 3.4 |
| **the files' own move, outright** | +2.35 ± 0.42 | +4.33 ± 0.66 | +3.80 ± 0.51 | **+3.49 ± 0.31** | 7.8 |
| the same, lead of a blind or more | +1.92 ± 0.40 | +3.31 ± 0.64 | +2.78 ± 0.49 | +2.67 ± 0.30 | 2.1 |
| `five` asked alone | -0.68 ± 0.49 | -0.14 ± 0.75 | -1.64 ± 0.64 | -0.82 ± 0.37 | |

- On the river it is the other way round: leaning three quarters +1.82 ± 0.13, the files' own move -0.04 ± 0.25 ([README.md](README.md)). On the turn they are alike (+0.87 ± 0.16 and +1.22 ± 0.37). So the earlier the card, the more leaning loses on the way, and what differs from street to street is how much of the hand comes after the solve's end.
- **A caution:** the files' leads are worked out with our plain file playing on afterwards, and so are the figures here. The real bot thinks again on the turn. So the outright move is flattered a little, and by how much only whole hands can say.

## What is played ([`flop.sh`](flop.sh))

Flop decisions in pots of two, five of the outside bot, of `second` and of `small`, 24,000 fresh hands a table, every move paid by 1,000 played-out deals against whoever really sits there. This time the files are those of our next version: `near`, `elder`, `other`, `coarse` and `five`; none of them sits at a table. No form has a brake ([BRAKE.md](BRAKE.md)).

| Form | Trust | After the flop |
| --- | --- | --- |
| a | 0.5 | he picks the way to go on that hurts most |
| b | 0.5 | **he goes on as our file does with the same chance** (`lean-ends=on`, [ENDS.md](ENDS.md)) |
| c | 0.75 | he picks |
| d | 0.75 | he goes on as our file does |
| e, f | 1, looks | he picks; he goes on as our file does |
| the files' own move, looks | | `five` and the four asked alike; played outright with a mean lead of at least 0, 0.25, 0.5 and 1 blind |

Seeds 1,323,561 (the outside bot), 562 (`second`), 563 (`small`), practice 36 above. Eighteen blocks of 4,000 hands on the free machines ([the queue](../queue/README.md)).

## The rule (read once, when all eighteen blocks are there: [`flop_read.py`](flop_read.py))

**05:33 UTC, before a row was read:** [FREE.md](FREE.md) lets the trust go to a half and no further. So of a to d only a and b can go on, and g beside them; c to f and h are looks.

1. **The form for the whole evenings:** of a to d, as far as [FREE.md](FREE.md) lets the trust go, the one that wins the most over today's thinking, if it is ahead by 2.5 errors at the three tables together, by at least 0.3, and at none 2 errors behind. If none is, nothing leans on the flop.
2. **The round's end** (b less a, d less c): yes if 2.5 errors over 0 together and at no table 2 errors behind; no if the figure plus 2 errors is under 0.3.
3. **What is left on the table:** if the files' own move with a lead of half a blind is ahead of the best of a to d by 2.5 errors, and nowhere 2 errors behind today, the files know more than the thinking uses. Then two things follow: the other player goes on from the flop's end as the **five** files do, each by its own cards (the dear form: new engine work, asked on these same hands), and the files' own move sits in the whole evenings as an arm of its own. Before an exam the attacker that reads our playbook is asked about whichever goes on ([ATTACKER.md](ATTACKER.md)).

4. **The dear form** (written 1 January 2027, 05:15 UTC, before a row of this page was read; it isn't waited for rule 3). **g** is a, and from the flop's end he goes on with the same chance as the five files do, each by its own card groups and as likely as it brought him there (`lean-ends=files`); where he picks, the files' ways are open to him too. It is asked on the same hands ([`flop_files.sh`](flop_files.sh)); the rows have what every move pays. (A look at the whole trust with that, h, is left out at 06:24 UTC, before a row of this page was read: it would cost as much as g, about 1.6 times today's thinking, and no rule hangs on it.) **g takes the place of the best of a and b** in the whole evenings if it is ahead of it by 2.5 errors at the three tables together and behind it at none by 2. Rule 3 is then asked of what is left: the files' own move less g.

**What I expect (the manager):** a +0.3, c +0.6, b and d about 0.5 more than those, the files' own move +3, and so a yes to 3. Of g +1 to +1.5.

## What it can't say

What an enemy wins who knows all this, on the flop: our program for him knows only rivers. Nothing about the weak tables. And the whole evenings decide, not this page.

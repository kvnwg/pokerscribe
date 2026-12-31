# Siblings: is a strong player's family worth knowing?

**Status, 31 December 2026, 20:30 UTC: read, all four parts. The idea is worth a lot (+18.8 ± 1.1 bb/100 of the knower's 70.1, +13.4 ± 1.0 of it only because it is the right family), but the moves don't tell the families apart within 150 hands. So by the written line it isn't a project.** After the fact: waiting for 99 to 1 is what costs most (section 6). $0, one container, lab files. A look: it adopted nothing.

**Like you're five.** Strong bots come out of a recipe: which bets they know, how they sort cards, how long they practise. Two bots from one recipe are like brothers. We can't have the very bot that sits across from us. But we could bake its brother ourselves. Does knowing the brother help? And can we see by the moves alone whose brother sits there?

**Why:** the map of strong tables ([`../strong_map/README.md`](https://github.com/kvnwg/pokerscribe/blob/claude/mixed-pots-1/docs/research/runs/strong_map/README.md), on `claude/mixed-pots-1`) says that somebody who knows the strangers by heart would win 68.5 ± 2.3 bb/100 more in pots of two after the flop, and that the *wrong* stranger's idea loses 13.5. Nobody has asked what lies between: a file of the same recipe with other dice.

## 1. The files

| Name | Recipe ([`files.sh`](programs/files.sh)) | Card seed | Practice seed |
| --- | --- | --- | --- |
| ours | tree `five`, 60 groups, an hour | 1 | 1,320,561 |
| A | tree `mwi-s`, 60 groups, 35 minutes | 1,317,628 | 1,320,562 |
| B | tree `third`, 40 groups, 4 minutes | 1,320,564 | 1,320,575 |
| **A', the sibling** | as A | **1,322,201** | **1,322,202** |
| **B', the sibling** | as B | **1,322,203** | **1,322,204** |

The map's files lie on another machine. So ours, A and B are made again here by the same recipe and the same seeds. Our file's mend for very big raises before the flop is made as in the other labs (`patch_make`, three minutes, seed 1,322,205). Practice is stopped by the clock, so they aren't the same to the last digit, and the knower's figure is measured again here beside the siblings'. **The sibling is the best case:** the same bets, the same number of groups, the same practice. Whoever guesses a real stranger's recipe gets only a part of it right.

## 2. How much of it does the sibling's idea win?

`strong_map.rs` as it stands on `claude/mixed-pots-1` (bc54c58de; the whole engine of that commit), `--part two --leads yes`: our bot with its thinking (the map's `BOT`) in one seat, five of the stranger in the others; every decision after the flop in a pot of two; each adviser says of every move how far it is ahead of our bot's own mix, on its own 4,000 draws; every move is paid on other draws, by those who really sit there. Fresh cards.

| Row | Table | Seed | Advisers |
| --- | --- | --- | --- |
| `two-a` | five of A, 24,000 hands | 1,322,211 | A itself, A', B', ours |
| `two-b` | five of B, 24,000 hands | 1,322,212 | B itself, B', A', ours |

**Forms, never an all-in.** A move is only played if it is ahead by more than one error; else our bot's own stands.

| Form | |
| --- | --- |
| alone | the best move by one adviser |
| agree | the adviser and our own file have the same favourite, each ahead by more than one error (today's pair) |
| least | the largest *smaller* lead of the two, both ahead by more than one error |
| mean | the largest *mean* lead of the two, ahead by more than one error of its own |

Each for three advisers: **the stranger itself** (the roof), **the sibling**, and **the wrong sibling** (B' at A's table, A' at B's). The unit is the map's: bb/100 over all hands, one decision at a time, not what a match would show.

**24,000 hands a table:** the map's figures had errors of about 2 bb/100 with 12,000 at each of two tables, so I reckon with 1 to 1.5 here. On practice cards (seeds 1,322,231 and 232, older lab files) the programs ran through; that took 0.34 s a hand on three cores, so the two rows take about five hours in all.

**The reading, once, when both rows are whole** ([`forms.py`](programs/forms.py); part 3 and 4 by [`tell.py`](programs/tell.py)):

1. **What would make it a project** (the manager's line): the sibling's best form wins at least 8 bb/100, both tables alike, and it is ahead of nothing by 2.5 errors. So that "best of four" isn't flattered, the form is picked on one half of the hands and paid on the other half, and the other way round; the mean of the two is the figure.
2. **Beside it, and I think as important: the sibling's form less the same form with the wrong sibling, hand by hand.** The map found +5.5 ± 1.1 for any second strong file that agrees with ours, without knowing anybody. Only what the sibling wins *more* than that is worth knowing a family for. If that isn't ahead by 2.5 errors, the family is worth nothing beyond a second file, whatever the first line says, and I will say so in the headline.

## 3. How fast do the moves tell the families apart?

[`families.rs`](../../../../engine/crates/exam/examples/families.rs): our file (without the thinking) and five of A, or five of B, 40 sessions of 300 hands, so 200 players a table. Seeds 1,322,213 and 1,322,214. After every move of theirs each file says how likely it was, over all hands that he could hold: we see our two cards, the board and the moves. The files asked: A', B', ours, and A or B itself (as the ceiling).

- **What decides is the kind of the move** (fold, check, call, raise), as the council's notes count, never less likely than 0.002. The machinery of `stranger=` counts like this inside the council; it can't write down what each file said by street, so the program counts it by itself.
- **Beside it, with the size of each raise too.** A and B know other bets than ours, so sizes give the recipe away at once. In real play that would be true as well, but only for somebody who bets from a fixed list.
- **Beside it, with the cards that were shown down,** as the notes do.
- **Bits a hand by street:** the sibling's lead over our own file and over the wrong sibling, for one player.
- **The line:** the first hand from which on 9 of 10 players have the sibling ahead of *both* others by 4.6 (99 to 1). **The project asks for at most 150 hands.** If it isn't reached in 300, it is told by the bits.

## 4. The honest catch: his family isn't in the library

Not the outside bot: its files need 31 GB and this container has 12. So B's table with only A' and ours known, and A's with only B' and ours known. From the rows of part 3: how often does the wrong sibling look likelier than our own file, by 0 and by 4.6, after 50, 100, 150 and 300 hands? From the rows of part 2: what do that sibling's forms win or lose there? **The product is what acting on the likeliest family costs** when nobody of his family is there.

- **Asked beside:** can the notes see that *neither* fits? Each file also says what it would expect of a player like itself, so a wrong one should be more surprised than it ought to be. For each player: (what the file said, less what it expects) over its own spread. Line, fixed now: the file may speak only while it is less than 2 spreads too surprised. How often does that stop the wrong sibling after 100 hands, and how often the right one?

## 5. Read: how fast the families part (16:35 UTC, once, both rows whole)

Both tables whole, 12,000 hands and 200 players each. Every table of figures: [`results/families.txt`](results/families.txt).

**The written line, by the kind of the move: no.** At B's table nine of ten players are told apart from hand **176** on. At A's it **isn't reached in 300 hands**: only 36% are.

| Sibling ahead of both others by 4.6 | after 50 | 100 | 150 | 300 | 9 of 10 from |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, kind of move (**decides**) | 2% | 7% | 20% | 36% | **not in 300** |
| B, kind of move (**decides**) | 10% | 58% | 81% | 100% | **176** |
| A, with shown cards too | 10% | 29% | 50% | 59% | not in 300 |
| B, with shown cards too | 24% | 63% | 82% | 98% | 195 |
| A, with the sizes | 33% | 74% | 90% | 100% | 155 |
| B, with the sizes | 100% | 100% | 100% | 100% | 14 |

- **What is hard at A's table is our own file, not the other family.** By kinds of moves A' is only 0.017 bits a hand ahead of ours, but 0.200 ahead of B'. At 0.017 the 6.6 bits of the line take about 390 hands for the *average* player.
- **Most of it is told before the flop:** 0.013 of the 0.017 at A's table, 0.089 of the 0.098 at B's. The river tells next to nothing.
- **The sibling is nearly as good as the stranger itself:** it is behind it by 0.021 bits a hand at A's table and 0.015 at B's. So the library's file isn't what is missing.
- **The sizes tell far more** (0.10 and 1.80 bits a hand over ours). But that is the recipe's list of bets, not a style: it only helps against somebody who bets from a fixed list that we know. With 200 players 155 and 150 hands aren't really apart.

**Part 4, first half: how often the wrong family looks likelier than our own file.** By kinds of moves:

| Table, wrong sibling | after 50, by 0 / 4.6 | 100 | 150 | 300 |
| --- | ---: | ---: | ---: | ---: |
| A, only B' known | 16% / 1% | 6% / 2% | 2% / 0% | 0% / 0% |
| B, only A' known | 66% / 0% | 74% / 4% | 78% / 15% | 88% / 44% |

**The surprise doesn't catch it where it matters.** After 100 hands the line of 2 spreads stops B' at A's table for 74% of the players, where it is hardly ever believed anyway, but A' at B's table for only 1%. (The right sibling is stopped for 5% and 2%.) What believing it costs comes from part 2.

**What it means for the project line:** it asked for both, 8 bb/100 and 150 hands. The second is missed at both tables. Part 2 is still read as written, because it says what a family would be worth if somebody knew it from elsewhere.

**The practice of the files:** A 25.2 million rounds and A' 26.8 (35 minutes each), B 5.6 and B' 5.3 (4 minutes each). So the siblings practised alike.

## 6. Read: what the sibling's idea wins (20:16 UTC, once, both rows whole)

24,000 hands a table; all of it in [`results/forms.txt`](results/forms.txt). bb/100 over all hands, one decision at a time, over the thinking bot (without the council). It isn't what a match would show.

| Adviser | alone | agree | least | mean |
| --- | ---: | ---: | ---: | ---: |
| the stranger itself (the roof) | +51.5 ± 1.3 | +15.9 ± 0.8 | +28.8 ± 1.0 | +39.7 ± 1.2 |
| **its sibling** | +17.4 ± 1.2 | +8.0 ± 0.7 | +15.6 ± 0.9 | **+18.8 ± 1.1** |
| the wrong sibling | -2.7 ± 1.3 | +4.1 ± 0.7 | +8.3 ± 0.9 | +5.4 ± 1.2 |
| *the sibling less the wrong one* | *+20.1 ± 1.4* | *+3.9 ± 0.7* | *+7.4 ± 0.8* | *+13.4 ± 1.0* |

Ours alone: +2.6 ± 1.3. The knower, all-ins included: +70.1 ± 1.6 (the map's 68.5 ± 2.3 comes back).

1. **The manager's line for the win, 8 bb/100: yes.** Picked on one half and paid on the other, the best form is `mean` both times: **+18.77 ± 1.13** (A +17.7 ± 1.5, B +19.9 ± 1.7), about a quarter of what the knower wins.
2. **More than any second strong file: yes.** The same form is **+13.41 ± 0.99** ahead of the wrong sibling's (A +9.2 ± 1.2, B +17.7 ± 1.6). Against the wrong sibling's own best form (`least`, +8.3) about 10 are left; that comparison wasn't planned.
3. **The line for the hands, 150: no** (section 5). **The project asked for both, so it isn't one by the written line.**

**Part 4, what the wrong family costs: next to nothing in `mean`, little in `alone`.** The share of players for whom A' looks likelier than ours at B's table, times what A' wins or loses there (bb/100):

| B's table, only A' known | after 100 hands, by 0 / 4.6 | 150 | 300 |
| --- | ---: | ---: | ---: |
| `mean` (+2.2 ± 1.9) | +1.6 / +0.1 | +1.7 / +0.3 | +1.9 / +1.0 |
| `alone` (-3.1 ± 2.0) | -2.3 / -0.1 | -2.4 / -0.5 | -2.8 / -1.4 |

At A's table B' is rarely believed: from 100 hands on that costs at most 0.1 in `alone` and wins up to 0.5 in `mean`. So our own file as the second voice is the brake: with it the wrong family didn't lose at either table.

**After the fact, not in the plan, and only an estimate** ([`worth.py`](programs/worth.py), [`results/worth.txt`](results/worth.txt)). If a mistake costs nothing, there is no reason to wait for 99 to 1. Each player judged hand by hand by his kinds of moves, the likeliest family's `mean` played, for a session of 300 hands:

| bb/100 over the whole session | A, sibling known | B, sibling known | A, not known | B, not known |
| --- | ---: | ---: | ---: | ---: |
| ahead by 4.6 (99 to 1) | +3.1 | +12.8 | +0.1 | +0.4 |
| ahead by 1 | +9.7 | +17.5 | +0.4 | +1.3 |
| the likeliest, whoever it is | +12.6 | +19.0 | +0.7 | +1.7 |

It takes part 2's figure as the same for every player, whether he is easy or hard to recognise. That is a guess.

**What it doesn't show.** (a) The siblings are the best case: the same bets, groups and practice. Nobody has a real stranger's recipe. (b) Two families, small lab files, five of the same stranger at the table. (c) One decision at a time, on lab files. Such leads can shrink a lot: thinking with three in the hand said +1.60 in the lab and +0.31 on the real file. (d) No weak players and no attackers: whoever knows our library could play like one family and then leave it.

**What I would do next, for the manager to decide, $0:** not a library yet. First the cheap finding: the second file's idea in the form `least` or `mean` instead of `agree`, without knowing anybody (the *wrong* sibling wins +8.3 ± 0.9 with `least` against +4.1 ± 0.7 with today's `agree`; seen after the fact, so it needs fresh hands). Then, if a library is wanted, a sibling with a *wrongly guessed* recipe (other bets or other groups), since that is what we would really have.

## Seeds

1,322,201 to 1,322,240 are this page's: 201 to 205 the files, 211 to 214 the counted rows, 231 to 240 practice, never counted. The rest is held.

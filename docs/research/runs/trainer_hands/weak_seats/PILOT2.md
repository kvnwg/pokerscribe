# The second pilot: weak seats with a free opponent ($0)

Written on 25 December 2026, 13:57 UTC, on the manager's word, **before I have seen a line of the new code and before any figure.** The first pilot is in `README.md`: none passed. **PILOT 2, THE ANSWER (18:10 UTC): no form passes, and it is over.** f05, f10 and f20 all lose far more among strong players than the rule allows, and the free opponent didn't take the attackers' price away in 12 minutes of training. Nothing is launched and nothing is adopted by this.

**Like you're five.** Our bot practised with some bad players at the table and learned to take their money. But nobody at the table told it off when it got greedy, so a clever player can now take money from it. This time somebody at the table has only that job.

**What is new.** The trainer keeps a second set of numbers, for a free opponent. In a round in which ours learns, every other seat is weak with chance p, or plays the free opponent's numbers. In a round in which the free opponent learns, all the others play ours. With two players that is the restricted Nash response (`REVIEW.md`, finding 1). With six nobody has a theorem. Another session builds it on `claude/trainer-average-1`.

## What I check in the code before I train with it (written before seeing it)

1. Switched off, a run is bit for bit today's. With p = 0 and the second set on, it still finds today's kind of answer.
2. No weak seat sits down in a round in which the free opponent learns, and nobody plays the free opponent's numbers there except the one that learns.
3. The free opponent's numbers never reach the file, neither its average nor the places that have no average.
4. Ours is averaged by its own chance to get there. Neither the weak seats' moves nor the free opponent's count for that.
5. In the small game Leduc with two players: what a perfect attacker wins from it at p = 0.1 is near the exact 0.006 and 0.010 of `REVIEW.md`, and not near 0.154 and 0.168.
6. Both sets get the same discounts, and "a round" means the same thing for the clock, the discounts and the page.
7. A run that is stopped can't quietly go on without one of the two (weak seats, second set).

If one of them fails, nothing is trained until it is repaired. **None failed.**

## What I found when I read it (15:13 UTC, their commit `cd715445`, no figure of the new form yet)

| Point | From reading the code and its tests | Run here, on the finished code (`55793983`, 15:29 to 15:40 UTC) |
| --- | --- | --- |
| 1. Off is today's | Their test holds fixed fingerprints, "taken from the trainer as it was before" | **Done, 15:16 UTC:** the same eight fingerprints come out of this branch's old code. And one short real run each with p = 0 and p = 0.1, 20,000 rounds on one thread, old program against new: the same strategy byte for byte. Only the header (it names the weak seats now) and the checksum over it differ |
| 2. Who sits where | Holds. In a round of theirs no weak seat is drawn and everybody else plays ours | Its test passes |
| 3. Not in the file | Holds. Their numbers lie behind ours, every count and every file stops before them. A test compares files byte for byte | The test passes |
| 4. The average | Holds. It is only filled in rounds of theirs, where all the others play ours. **One thing to measure, below** | Its test passes. The count comes with the files |
| 5. The small game | Their tests compare with the exact answer of another program | A perfect attacker wins 0.024 and 0.027 after 400,000 rounds, where the exact answers give away 0.006 and 0.010 and the first form 0.097 and 0.188. Near the exact ones, and still falling with more rounds (their page) |
| 6. Discounts and rounds | Holds. One counter for both sorts of round, both sets discounted together. So a round is half the learning for ours | |
| 7. Stopped runs | Holds. The file of a stopped run knows both, and refuses to go on without them or with others | Its tests pass |

**The thing to measure.** Our average now only grows where our own strategy goes. In the first pilot it also grew where weak players went. At a table of five weak players there are pots that ours would hardly ever build, say three limpers who all call the flop. There the new file's average may stand on very few visits, although its regrets were trained there. That isn't an error, but it could cost something at exactly the tables this is for. So I count how well trained the situations are that f10 and a10 play from at the weak tables (`lab.sh seen`, the trembling hand's counter). The figures to compare with (15:18 UTC, measured, 1,200 sessions a table, share of all decisions):

| Table | e0: never met or no average | e0: under 8 visits | a10: never met or no average | a10: under 8 visits |
| --- | --- | --- | --- | --- |
| formula | 0.11% | 0.23% | 0.06% | 0.16% |
| amateur | 0.16% | 0.32% | 0.06% | 0.20% |
| learned | 0.06% | 0.13% | 0.03% | 0.12% |
| folk | 0.50% | 0.72% | 0.24% | 0.49% |

So even at the folk's table it is about one decision in a hundred. If f10 stays near e0's shares, this costs next to nothing.

**There are two forms.** In a round of ours either every seat that isn't weak is a free opponent (`+all`, what I described above), or only one of them, and copies of ours sit in the rest (`+one`). A single attacker among five of ours is what fcpa6 and off6 are. The other session is measuring which is better in the small game with three players. **I train the form that its page recommends,** and say here which one before the first figure.

**Decided at 15:30 UTC, before any training and any figure of the new form: `+one`** (`TWO_SETS.md`). In a round in which ours learns, each other seat is weak with chance p. Of the seats that are left one, drawn at random, is the free opponent, and copies of ours sit in the others.

- **Why:** in the small game with three players the ordered form gave a perfect attacker 0.044 with nobody weak at all, where today's trainer gives 0.012 and `+one` 0.013. With weak players `+one` gives it less in all four cases (0.019 to 0.193 against 0.048 to 0.259), for as much or more from the weak ones. Their measurement, two runs each.
- **It is a change of my plan's sentence,** and of the manager's order. The rule, the seeds, the judges and the cards stay.
- **One training more, reported only:** `fall`, the ordered form (`0.1+all`), seed 1,318,308, after the others. It shows which form six players like. It can't be chosen in this pilot.
- **A cost that their page names:** after the same rounds only 5.8 million situations have an average, against 8.9 with one set of numbers. That is the thing to measure above.

## The trainings

The first pilot's lab, this machine: tree `six-mwi`, 20 card groups, 128 hands a deal, 4 threads, 12 minutes a training by the clock, nothing beside it. The base is e0 again, the same file.

| Training | Who sits there | p | Seed |
| --- | --- | --- | --- |
| f10 | All four kinds, and the free opponent | 0.1 | 1,318,302 |
| f20 | All four kinds, and the free opponent | 0.2 | 1,318,303 |
| fgr | G and R only, and the free opponent | The better p of the two | 1,318,304 |
| ftd | T and D only, and the free opponent | The same | 1,318,305 |

- **The better p** is that of the file with the larger mean gain at the four weak tables, among f10 and f20 if they are inside the limits of rule 1. If only one is inside, it is that one. **If none is inside,** fgr and ftd aren't trained, and one smaller p is tried (0.05, seed 1,318,306), decided by these same figures. If that fails too, it is over.
- **The discounts** end after 27% of the rounds that a file is expected to make: 9,000,000 times its speed against no weak seats, from the speed test. In the first pilot they ended a little late for the weak seats.
- **Is the machine as fast as this morning?** Before the first training I measure the rounds a second without weak seats once more (11,266 then). If it is more than 10% off, a fresh e0 is trained (seed 1,318,307), and all four are read against that one.

**The speed (15:38 UTC, nothing beside it).** This morning's program does 10,228 and 10,850 rounds a second without weak seats in this morning's test, 6% fewer than this morning (11,266). That is inside my 10%, so **e0 stays the base**. It is a small handicap for the new files.

| New program, three turns of 20 seconds | Rounds a second | Against nobody weak | Expected rounds, for the discounts |
| --- | --- | --- | --- |
| Nobody weak | 10,786 | | |
| `0.1+one` | 10,304 | 4% fewer | 8,600,000 |
| `0.2+one` | 9,882 | 8% fewer | 8,250,000 |

## f10 and f20: both outside the limits (17:10 UTC)

Minus e0, bb/100. In brackets the first pilot's file at the same p, which had no free opponent.

| Minus e0 | Limit | f10 | (a10) | f20 | (a20) |
| --- | --- | --- | --- | --- | --- |
| Alone among strangers | -0.4 or better | **-1.96 ± 0.04** | (-0.26) | **-4.26 ± 0.06** | (-3.73) |
| A stranger among five of it | at most +0.4 | **+0.55 ± 0.08** | (-2.98) | -2.72 ± 0.10 | (-8.01) |
| fcpa6 wins more | at most +4 | **+7.99 ± 1.33** | (+7.48) | **+11.76 ± 1.43** | (not read) |
| off6 wins more | at most +4 | **+10.68 ± 1.36** | (+13.67) | **+17.66 ± 1.49** | (not read) |
| The exam's three kinds | | +11.31 ± 0.37 | (+13.52) | +24.27 ± 0.44 | (+26.04) |
| folk | | +9.16 ± 0.47 | (+15.59) | +20.21 ± 0.52 | (+24.73) |

- **Every limit that f10 misses, it misses clearly,** except the stranger's (0.55 against 0.4). f20 misses three of four.
- **The free opponent did not take the attackers' price away.** fcpa6 wins as much more as it did without one, off6 a little less. And f10 loses 1.7 more among strangers than a10. At the weak tables it wins as much as a10 from `learned` (12.44 and 12.39), and 2.5 to 6.4 less at the other three.
- **Rounds in 12 minutes:** e0 9.2 million, a10 7.6, f10 and f20 7.1. In f10 and f20 only half of them teach ours. So ours had 3.5 million rounds of learning, where a10 had 7.6.

**What comes now, written before its figures (17:15 UTC):**

- **f05,** `0.05+one`, seed 1,318,306, as planned. It is decided by the same limits. If it fails, the pilot is over. Its discounts expect 8,800,000 rounds, read off between the speeds above, not measured.
- **f00,** `0+one`, seed 1,318,309, **reported only.** Nobody is weak, but the free opponent sits there and takes half of the rounds. It shows what the second set costs all by itself in 12 minutes. If f00 already loses about as much as f10 does, the bill is mostly the halved learning, and a longer training would shrink it. If f00 is near e0, the bill is the weak seats', and time would not help.
- **fall** (`0.1+all`) after them, reported only, as planned.

## f05, and the answer (18:10 UTC)

| Minus e0 | Limit | f05 | (a05) | f10 | f20 |
| --- | --- | --- | --- | --- | --- |
| Alone among strangers | -0.4 or better | **-1.77 ± 0.03** | (+0.23) | **-1.96** | **-4.26** |
| A stranger among five of it | at most +0.4 | **+1.48 ± 0.07** | (-0.95) | **+0.55** | -2.72 |
| fcpa6 wins more | at most +4 | +3.95 ± 1.28 | (+4.61) | **+7.99** | **+11.76** |
| off6 wins more | at most +4 | **+5.25 ± 1.29** | (not played) | **+10.68** | **+17.66** |
| The exam's three kinds | | +4.67 ± 0.34 | (+7.10) | +11.31 | +24.27 |
| folk | | +2.75 ± 0.45 | (+8.82) | +9.16 | +20.21 |

**f05 misses both limits among strangers, so rule 1 leaves nobody.** By the plan fgr and ftd aren't trained, and rules 2 and 3 are never asked. The unrelated gain of this form was never measured. fcpa6 and off6 are within 1.3 of their limits, so the plan asks for longer matches. They aren't played, because they can't change the answer.

**What I read from it**

- **The bill is mostly the second set's, not the weak seats'.** Beside the first pilot's file at the same p, the free opponent costs 2.0 alone among strangers at p = 0.05 and 1.7 at p = 0.1. From f05 to f10 the loss hardly moves.
- **f00 says the same.** Nobody is weak there, but the free opponent sits at the table. It wins less than e0 at every weak table: -1.95 at `formula`, -3.32 at `amateur`, -0.45 at `learned` and -4.98 at the folk's (± 0.3 to 0.4). So I think that the lost half of the learning costs more here than the free opponent gives back. The match that would show it among strangers wasn't played (below).
- **The thin average is real but small.** Decisions from places with no average or under 8 visits: f10 0.46% at `formula`, 0.57% at `amateur`, 0.31% at `learned`, 1.41% at the folk's. a10 has 0.22, 0.26, 0.15 and 0.73%, e0 0.34, 0.48, 0.19 and 1.22%. Against e0 that is 0.1 to 0.2 more such decisions in 100, about 0.2 to 0.3 in 100 hands. Even at a few big blinds each it stays under 1 bb/100 at these tables (estimated). Among strangers I haven't counted it.
- **What this doesn't say.** All of it is at equal time, 12 minutes, on a small lab. In a long training the halved learning may cost much less. Nobody has measured that, and in the small game the attackers' price did go away.

**Left out on the manager's word (18:03 UTC): f00's matches and fall.** They only matter for a file that sits at the table all the time. So does LBR6-wide-T for the new files, which wasn't played either. f00 was trained already, so its weak tables and its count are above. Its matches among strangers and against the attackers weren't played. fall wasn't trained.

**What comes instead:** the practised file sits down for a single hand, and only when everybody still in is surely unlike us. `BOLDER.md` has the figures for that.

## The judges, the same cards as in the first pilot

- Alone among five strangers and a stranger among five of it, 400,000 deals (1,318,055), each read by itself.
- The three weak kinds (1,316,699) and the folk (1,317,850), 24,000 sessions each.
- fcpa6 and off6, 100,000 deals each (1,318,056).
- **LBR6-wide-T,** 3,000 deals (1,318,056), for e0, a10 and every new file. It tries many more bet sizes on every street. Its error at that size is about 12 bb/100 (estimated), so it can only show a big hole. **Reported, no rule.**
- The council on top: 100 sessions a table and file, the same ones as in the first pilot.

## The rule, written before any figure

**1. Which form.** f10 or f20 (or f05), with the larger gain, out of those that, as plain figures,

- lose at most 0.4 alone among strangers,
- let a stranger among five of them win at most 0.4 more,
- give fcpa6 at most 4 more,
- give off6 at most 4 more (new).

If fcpa6 or off6 is within 1.3 of the limit, on either side, that match is played again with 200,000 deals, and the longer one counts.

**2. Is it above the trembling hand's curve?** The first pilot's rule with my own correction: **a gain counts at the price of the file that it was read on.**

- The unrelated gain is the mean of `learned` on fgr and of `formula` and `amateur` on ftd.
- The curve is read three times too, at the loss among strangers of the file behind each of the three figures, and averaged. It goes through -0.38 and 2.93, -0.10 and 5.19, 1.34 and 9.95, and for a larger loss on to 20.83 and 18.52 (the trembling hand with 5%).
- The unrelated gain must be at least 1.5 times that and at least 1 bb/100 more.

(With this correction the first pilot's a10 would have needed 10.8 instead of 9.6. It had 9.4.)

**3. With the council on top.** fgr at `learned` and the folk, ftd at `formula` and `amateur`, both against e0, all with the same council. Dead if the unrelated gain is then under 1 bb/100, or under 2 of its own errors when that error is 1 or less. If the error is above 1, up to two more hundreds of sessions are played, and then "not known yet" is the answer.

**Reported beside it:** f10 against a10 and f20 against a20, figure by figure: does the free opponent take the attackers' price away, and what does that cost at the weak tables? And what the attackers win from fgr and ftd. If the form is inside the attackers' limits and one of these two isn't, the page says so, because then the unrelated gain was bought at a price that the form doesn't show.

**If a form passes all three,** four fresh pairs are played as planned in `README.md` ("The reading"), with the new form in place of the old one. Its rule stays, and it reads the attackers.

## Trade-offs (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| Ours learns in only half of the rounds | Unknown. Half of the training at the same time | It is in every figure, because files are compared at equal time |
| One training a form | Its luck: about 0.05 among strangers, 0.3 at the weak kinds, 1.3 for the attackers | The four pairs, if it passes |
| The curve is the trembling hand's mean over three tables, and each of ours is one table | A few bb/100, either way | Not seen here |

**Seeds:** 1,318,302 to 1,318,308, and 1,318,342 to 1,318,345 for trials that are never read for strength, all from this lab's block.

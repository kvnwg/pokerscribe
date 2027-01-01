# THE BRAKE BESIDE LEANING: does our thinking still need it once it leans?

**Read once, 1 January 2027, 02:24 UTC: NO. Once the thinking leans, the brake only does harm, and without it we may trust our books more.** On the last card, without the brake and at three quarters of trust (way d), our bot wins 2.14 ± 0.18 bb/100 more than in tonight's exam, and the enemy who knows everything wins 6.91 ± 0.40 less. The answer stands under [What came out](#what-came-out). What is asked next: [FREE.md](FREE.md).

**Plan, 31 December 2026, 22:28 UTC, committed before the first counted hand.** $0, free machines. It adopts nothing.

**Like you're five.** When our bot thinks on the last card, it may not play a move that its book almost never makes. That old rule (`known=0.01`, "the brake") saves us when we guess the other one's cards wrongly. But somebody who knows our whole way of playing wins a lot from it, because he knows which moves can't come. Now the bot also leans: it believes, half of the time, that the other one plays like one of five books. Maybe leaning does the brake's job already, and better.

**Where the idea comes from.** An independent reader of the whole project (the review of 31 December, `../review_2026_12_31/`) saw that every newer part was only ever measured under the brake, and that the word `lean-known=` (a brake of its own for the solves that lean, 0 is none) was built and never played. Their look on 1,250 practice hands among five copies of our own file: with leaning 0.5 an enemy who knows everything wins **17.0 ± 4.0 bb/100 less** without the brake than with it. Copies say nothing about strangers, and among strangers the brake was worth 0.9 to 2.1 without leaning (`../anchored/README.md`).

## What is played

The river alone, pots of two, whole rivers worked out over all hands (`truth attack`, as in `enemy.sh`): [brake.sh](brake.sh). Our best bot's file with its mend. Around it five of the outside bot, of `second`, of `small`. All ways on the same rivers:

| Way | |
| --- | --- |
| today | today's thinking, with the brake |
| a | lean 0.5 on our own file and the four advisers, with the brake: the river of the pieces' exam |
| **b** | **the same without the brake (`lean-known=0`)** |
| c | the same with the brake for bets and raises alone (`only=raises`) |
| d | lean 0.75 without the brake |

20,000 hands a table, seeds 1,322,921 (outside bot), 922 (`second`), 923 (`small`). Practice: 1,322,957 to 959.

## The rule

E is what the enemy who knows everything wins from us (with his real hands), W what we win from who really sits there; both at the three tables together, each counted alike, less way a on the same rivers. e is one standard error.

- **YES for b:** E is at least 5 less, by 3 errors, **and** W - 2e is over -0.3, **and** at no single table W + 2e is under -0.5. Then b takes a's place in what is built next: the turn the same way, the three weak kinds (it matters there while the council is shut; at most 0.5 behind), whole evenings, and only then an exam.
- **NO:** W + 2e is under -0.3, or E isn't at least 2 less.
- **Between:** 40,000 fresh hands a table more, and the same lines over all 60,000. No third time.
- c and d are read by the same lines, beside b. If more than one passes, the one with the higher W goes on, and among those within one error of each other the one with the lower E.

**What I expect (the manager):** E about 10 to 15 less, W between -0.5 and +0.5. **What it can't say:** nothing about the flop and the turn, three or more in, or somebody who only watches us and doesn't know the file.

## What came out

Read once on 1 January 2027 at 02:24 UTC, all twelve blocks, 60,000 hands with 5,092 rivers, none of them left out. bb/100, all less today's thinking on the same rivers:

| Way | We win: the outside bot | `second` | `small` | **all alike** | **The enemy who knows everything wins** |
| --- | ---: | ---: | ---: | ---: | ---: |
| the plain file, no thinking | -1.29 ± 0.30 | -1.45 ± 0.29 | -2.61 ± 0.28 | -1.78 ± 0.17 | -10.35 |
| a: trust 0.5, the brake as today (tonight's exam) | +1.27 ± 0.22 | +1.44 ± 0.16 | +2.30 ± 0.23 | +1.67 ± 0.12 | +0.74 ± 0.17 |
| **b: trust 0.5, no brake** | +1.83 ± 0.35 | +2.05 ± 0.29 | +1.44 ± 0.34 | +1.77 ± 0.19 | **-15.63 ± 0.39** |
| c: trust 0.5, the brake for bets and raises alone | +1.77 ± 0.28 | +1.57 ± 0.25 | +2.05 ± 0.27 | +1.80 ± 0.15 | -9.50 ± 0.32 |
| **d: trust 0.75, no brake** | +3.53 ± 0.45 | +3.64 ± 0.43 | +4.26 ± 0.45 | **+3.81 ± 0.25** | **-6.17 ± 0.41** |

By the rule, each less way a: **b YES** (the enemy 16.37 ± 0.40 less, we +0.10 ± 0.13), **c YES** (10.24 ± 0.32 less, +0.13 ± 0.09), **d YES** (6.91 ± 0.40 less, **+2.14 ± 0.18**). d wins the most, so d goes on.

- **Demonstrated, on the last card in pots of two, with our best bot's real file:** the brake costs safety and wins nothing once the thinking leans. At half the trust and without it, whoever knows everything wins 7.7 bb/100 from us there, less than from the plain file (13.0) and a third of what he wins from today's thinking (23.3).
- **Why, as far as we can see:** the brake crosses moves out after the plan is made, and the rest no longer fits. Leaning already does what the brake was there for: it keeps the plan near what people who learned as we did really do. At `small`, whose play is furthest from our books, having no brake cost 0.86 ± 0.23 at half the trust: there it still protected a little.
- **What the manager had guessed:** E 10 to 15 less, W between -0.5 and +0.5. Right for b; nobody had expected d to be safer than today.
- **Not shown:** the turn and the flop, weak players while the council is shut, a strong player who thinks, whole evenings. All of that is in FREE.md and [ENDS.md](ENDS.md).

## Who plays what, and how it is read

The rows come in blocks of 5,000 hands, `TABLE-FIRSTHAND.jsonl`. The manager's machine plays hands 0 to 4,999 at each table, claude/next-tree-lines-4 hands 5,000 to 19,999. About 0.4 seconds a hand on four cores, so about 24 core hours in all.

[brake_read.py](brake_read.py) `DIR` reads all rows once, when every block is there. `brake_read.py DIR noise` prints only the errors and the seconds, never a mean; it may be run at any time. Tried on 100 practice hands (seven rivers, seed 1,322,958): the program runs, and its figures say nothing.

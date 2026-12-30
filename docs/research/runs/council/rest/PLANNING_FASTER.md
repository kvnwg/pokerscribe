# Planning ahead, twice as fast, and not one move changed

**Status, 30 December 2026, 21:39 UTC: DONE, and the exam that began at 20:26 UTC plays with it. A move of B that plans ahead takes about half the time, and every row is the same, byte for byte.** $0, the lab file, this machine. The manager's order of 17:16 UTC: "make planning faster without changing a move: 0.26 s a move on one core is the dearest part of the exam now". The engine is one commit that holds nothing else, `5031b7eac`; it goes onto the exam's branch and onto main as it is (`git cherry-pick 5031b7eac`, tried on 24e27782a, no clash).

**Like you're five:** our robot asked the same question again and again: "what would this clumsy player do with this hand?" Many hands look the same to that player, so now it asks once for all of them, writes the answer down, and looks it up the next time. It thinks the same thoughts, only without repeating itself.

## How much faster

B with `ahead=12:2`, milliseconds a move, one core, the old program and the new one side by side on the same cards:

| | Folk | `formula` | `amateur` | `learned` | `gut` |
| --- | ---: | ---: | ---: | ---: | ---: |
| My branch, before | 345 | 135 | 181 | 35 | 410 |
| after (sessions 820 and 821, mean of two runs) | 177 | 79 | 97 | 25 | 204 |
| The exam's engine (24e27782a), before | 359 | 160 | 213 | 161 | 530 |
| after (sessions 830 and 831) | 170 | 91 | 110 | 86 | 265 |
| **As fast as before, times** | **1.9 and 2.1** | **1.7 and 1.8** | **1.9 and 1.9** | **1.4 and 1.9** | **2.0 and 2.0** |

One decision on the exam's engine at the folk's table, in ms (the middle one, 95 of 100, 99 of 100, the slowest). No time limit was set, so there is nothing to miss:

| | Decisions | Before | After |
| --- | ---: | --- | --- |
| Before the flop | 127 | 1.8, 1,533, 1,954, 2,179 | 1.4, 748, 963, 1,103 |
| Flop | 52 | 122, 1,662, 3,371, 3,371 | 52, 710, 979, 979 |
| Turn | 22 | 25, 463, 931, 931 | 13, 201, 249, 249 |
| River | 18 | 5.6, 53, 53, 53 | 3.2, 31, 31, 31 |

- **What it saves in an exam:** less than the half, because the thinking on top and the ruler's own play-outs cost what they did. The same five whole evenings, seconds of one core before and after, on a machine with other work beside them (so only roughly): `next` at the folk 632 and 346, at five `formula` 1,648 and 1,136, `safe` there 1,043 and 840; **at the mixed tables nothing** (1,051 and 1,054, 769 and 745): there the bot seldom plans, by `trust=`.
- **Where it helps less:** a table where the council seldom opens (the first two evenings of `learned`). There the time goes into the notes, not into planning.
- These are short runs on a shared machine. The two columns of a pair ran at the same time, so the *ratio* can be trusted more than either number.

## How we know that no move changed

| Asked | Answer |
| --- | --- |
| Four forms (B, with the plan, with our file as a fifth plan, with both), five tables, 2 evenings of 60 hands each: my branch | The rows are the same bytes: chips, price, moves, bookings |
| The same on the exam's engine, two other evenings | The same bytes |
| A near form of the one that sits the exam (`door=0.02&fits=10:0.3&ahead=12:2&trust=10:0.3`, with `rise=0.04` and with `rise=0&shout=1`) and one with `draws=real`: the folk 2 evenings of 200 hands, the other four 2 of 80, on the exam's engine | The same bytes. A move of the exam's form took 481 ms and takes 236 at the folk, 671 and 344 at `formula`, 903 and 487 at `amateur`, 251 and 141 at `learned`, 609 and 314 at `gut` (two threads each, other work beside them) |
| 3,000 boards and their hands, the old tables beside the new ones | The same bits; a board takes 38 millionths of a second in place of 152 |
| The network, one hand beside four at once, on the widest and on the older vectors | The same bits |
| Five whole evenings of 300 hands of the exam's ruler (`forks`, the names of `next` and `safe` with their thinking, `apart:NEW than B`): `next` at the folk, at five `formula` and at a mixed table, `safe` at five `formula` and at a mixed table; 2,200 decisions, 589 forks | Every row the same, fork by fork, but for the seconds ([forks.sh](planning_faster/forks.sh), [forks_same.py](planning_faster/forks_same.py)) |
| The suites | My branch: the council's whole suite, 153 tests. The exam's engine with the change: the council, lbr6, play, folk, folknet, exam and abr6, 407 tests, none fails, 4 are ignored as ever |

The sums are added in the old order and with the old steps (no fused steps, no other rounding), and the dice are thrown as often as before. That is why "the same" can mean the same bytes and not "about the same". On a processor without AVX2 the plain code runs: the same answers, slower. It compiles for a Mac with Apple silicon too (checked, not timed).

## What was changed

| Part of a planned move, before | Now |
| --- | --- |
| Each kind was asked about 1,326 hands at every later spot | About 80 to 175: hands with the same value, kind and draw on a board are one question |
| The small network answered hand by hand | Four hands side by side; the parts of a spot that all hands share are added up once |
| A board was evaluated several times for each hand (value, draw, kind, what an amateur sees) | Once |
| What a model says about a move was worked out again in each deal | It is remembered while one decision is planned (found again before the flop 90 times of 100, flop 48, turn 40, river 17) |
| The ranges and the seen moves were copied for each later question | They are shared |

## What is left

The rest is flat: the network 15%, random hands to compare with 14%, the corrections 12%, the judge's own sums 10%, and nothing else above 9%. Without changing a move I see perhaps another tenth or two for much work. The next big step changes moves, so it needs a test of its own: fewer models (`ahead=12:1`), or the plan only for moves that survive the first look.

**Not done:** the real file `five`, which isn't on this machine. The council doesn't know which file it is given, and the change touches nothing that reads a file.

Programs: [same.sh](planning_faster/same.sh) plays two builds and compares them; the rows are in [rows.tar.xz](planning_faster/rows.tar.xz).

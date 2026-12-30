# The same floor for both sides in the notes ($0)

**Status, 30 December 2026, 13:35 UTC: NO by the bar, by half a point, and still the best cheap thing in the notes so far.** Counted once: with equal floors, a floor of 0.00001 for a whole hand and a steeper line, the notes are open against strong strangers 0.29 times as often as B's (0.22 to 0.35; 0.5 was asked), but against weak ones 2.46 points less often (1.5 to 3.4), and 2 were allowed. **Equal floors alone are a trade.** The word isn't in the engine; it lies here as `level.patch`. Own programs and files, offline. Seeds 1,321,541 to 1,321,580. Nothing here adopts anything.

**Like you're five.** Our robot keeps a notebook on every player: "is that a weak one, or my own brother?" When a player shows his cards, the robot asks how odd each of his moves was. An odd move may count against "he's one of the weak ones" only a little, but against "he's my brother" ten times as much. That isn't fair to somebody strong who just plays a bit differently: one odd move, and the notebook leans to "weak". We make the two rules the same and look whether the notebook is wrong less often.

## The question

The notes put a floor under every chance, so that one odd thing doesn't decide a whole evening:

| | Under a model of a weak player | Under our own file |
| --- | ---: | ---: |
| One move, once the cards were shown | 0.02 | **0.002** |
| One whole hand | 0.001 | 0.001 |

The audit's measurement (30 seats, 300 hands each) says that evening out the first line is rather a trade than a gain: the notes grow less sure of a strong stranger by 5.6 ± 0.4, but of `learned` by 5.8 ± 1.3 and of `formula` by 8.4 ± 1.5 too. A smaller floor for the whole hand makes them surer of everybody, of the weak ones most.

So the only question is (manager, 12:17 UTC): **does either floor, moved, tell weak from strong better than raising or lowering the line does?** This is a look on paper. Only if it says yes does the word go into the council.

## How it is looked at

One council sits at the table, plays our plain file's moves and keeps its notes (`moves=off`, as in step 1b of `../strong_stranger/README.md`), so every pair of floors sees the very same hands. Before every hand the program writes how sure the notes are of each player (`track.sh`). The measuring word is `level=on|off[:HAND]`: `on`, a shown move counts at least 0.02 under our file too; HAND, the floor of a whole hand on both sides.

| Six forms | Hand 0.001 | Hand 0.0001 | Hand 0.00001 |
| --- | --- | --- | --- |
| Shown move 0.002 under our file | today | 2 | 2 |
| Shown move 0.02 | 1 | 3 | 3 |

- **What the notes say doesn't hang on B's other words** (its price, its credit, which moves it may make, the corrected models): the gate asks only for the four kinds, our file and the line. So the forms stand for B with the word beside B without. B's line is 2.94 + 0.02 a hand.
- **Evenings:** five of `second`; five of `small` (the exam's small stranger); three weak of five beside two of `second`, for folk (open people), `formula`, `amateur`, `learned` and `gut`; five copies of us. The kind of model from the players' own workshop is left out, as ever. The outside bot isn't on this machine.
- **Practice** (cards 1,321,541): 24 sessions of 300 hands at each strong table (120 players each), 20 for each weak kind (60), 8 of copies (40). **Counted** (cards 1,321,542): twice as many, other people, only if something passes. Weak players of 1,316,671 from session 210,000 (counted 220,000), the folk's open people of 1,317,859 from 190,000 (200,000). Cards 1,321,580 tried the program out and never count.

## The rule, fixed now

"Open" is the share of hands 2 to 300 before which the notes stand at or above the line. Strangers: the mean of the two strong tables. Weak: the mean of the five kinds. Every form gets its own line, once a flat one (2.94 or more, the same all evening) and once a rising one (2.94, and so much more with every hand), and never one under 2.94.

- **A.** Its line is set so that it is open against strangers as often as B is today. **It passes with at least 3 points more against weak players.** (If it is open less often than that at 2.94 already, 2.94 is its line.)
- **B.** Or its line is set so that it is open against weak players 2 points less often than B is today. **It passes with at most half as many open hands against strangers**, at neither of the two more than today.
- Copies of us may not be open more often than with today's flat line.
- **If no form passes on the practice evenings, the answer is NO** and nothing is counted. If one does, the best one with its line goes to the counted evenings once, and those decide.
- Beside each: the middle 95% by session, the line set anew in every draw. It decides nothing, but says how sure a NO is. Ten lines are tried on the same evenings, so the best one flatters itself. That only makes a NO safer.

**Trade-offs of this look:** only two strangers, both from our own trainer; the gate before the hand, not what the moves of the hand itself add; hands, not chips.

`python3 floors.py ROWS practice` reads it. Tried on made-up rows before the evenings were there (12:39 UTC): it finds a planted gain, and none where a form only makes everything louder.

## The practice evenings (read 12:54 UTC, `results/practice.txt`)

120 players of each stranger, 60 of each weak kind, 40 copies. B today: open against `second` 5.7%, `small` 15.6%, mean 10.6%; against weak ones 83.0%. Each form with a rising line, which was better than a flat one everywhere:

| Floors: shown move under our file, whole hand | A: as often open against strangers, weak ones | B: weak ones 2 points less, strangers | Line for B, a hand |
| --- | ---: | ---: | ---: |
| Today's, only a steeper line | 0 | 0.76 times (0.67 to 0.83) | 0.034 |
| 0.02, 0.001 (**equal floors alone**) | -0.2 points | 0.69 times (0.59 to 0.79) | 0.010 |
| 0.002, 0.0001 | +1.5 | 0.52 times (0.38 to 0.66) | 0.075 |
| 0.002, 0.00001 | +2.5 | **0.40 times** (0.25 to 0.56) | 0.103 |
| 0.02, 0.0001 | +1.9 | **0.45 times** (0.31 to 0.60) | 0.035 |
| **0.02, 0.00001** | +2.4 | **0.35 times** (0.22 to 0.51) | **0.0466** |

- **Equal floors alone are a trade,** as the audit said: hardly better than a steeper line.
- **The floor of the whole hand is what counts.** Without it the weak ones' notes climb much faster than the strangers', so a steeper line keeps the weak ones and drops the strangers.
- **Bar A (3 points more) is passed by nobody, bar B (half as often) by three.** By the rule the best one goes on: **0.02 and 0.00001, line 2.94 + 0.0466 a hand.** No copy of us was ever called weak by any form.
- **It is tight on one side by its making:** its line was set to lose exactly 2 points here, and 2 are allowed, so on fresh cards it can fall on either side of that. The rule was fixed before, so the line stays.

(The reader got two additions before the counted evenings: what a steeper line does by itself with today's floors, and the sentence that reads the bar once.)

## The answer (counted once, 13:25 UTC, `results/counted.txt`)

240 players of each stranger, 120 of each weak kind, 80 copies, fresh cards and other people. The one form that went on, with its line from the practice evenings:

| Open hands of 100 | `second` | `small` | **Strangers** | **Weak ones** | folk | formula | amateur | learned | gut | Copies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's flat line | 9.1 | 23.7 | 16.4 | 86.5 | 93 | 93 | 95 | 56 | 95 | 0.008 |
| B, 2.94 + 0.02 a hand | 5.3 | 16.0 | **10.6** | **83.9** | 92 | 93 | 95 | 46 | 95 | 0.008 |
| **0.02 and 0.00001, 2.94 + 0.0466 a hand** | 1.5 | 4.6 | **3.1** | **81.4** | 91 | 91 | 94 | 37 | 95 | 0.008 |

- **Not passed.** Against strangers 0.29 times as often (0.22 to 0.35), far better than asked. Against weak ones -2.46 points (-3.4 to -1.5), where 2 were allowed. The line had been set to lose exactly 2 on the practice evenings, so this side was a coin toss from the start.
- **Nearly all that the weak side loses is `learned`,** 46 down to 37.
- **It is late in the evening that it helps most** (looked at afterwards, `results/by_part.txt`): in hands 101 to 300 `second` 4.4 down to 0.6, `small` 18.7 down to 4.5. In the first 30 hands the weak ones lose nothing (44.0 and 44.1).

**Every form with a line fitted to the counted evenings** (this decides nothing, for the line is set on the same cards that it is read on). Weak ones 2 points less often than B, a rising line:

| Floors: shown move, whole hand | Strangers, practice | Strangers, counted | Line, practice and counted |
| --- | ---: | ---: | ---: |
| Today's, only a steeper line | 0.76 | 0.67 (0.61 to 0.74) | 0.034, 0.034 |
| 0.02, 0.001 (equal floors alone) | 0.69 | 0.59 (0.45 to 0.71) | 0.010, 0.010 |
| 0.002, 0.0001 | 0.52 | 0.47 (0.38 to 0.56) | 0.075, 0.072 |
| 0.002, 0.00001 | 0.40 | 0.37 (0.27 to 0.46) | 0.103, 0.097 |
| 0.02, 0.0001 | 0.45 | 0.38 (0.28 to 0.48) | 0.035, 0.033 |
| 0.02, 0.00001 | 0.35 | 0.32 (0.23 to 0.42) | 0.047, 0.043 |

- **Both evenings say the same:** a smaller floor for the whole hand tells weak from strong better than any line does with today's floors, and evening out the shown moves adds a little to it. The order is the same on both, and the middle 95% of the last row and of the first don't touch.
- **Beside the files our bot might carry** (`../carried_files/README.md`): on their practice evenings those five were open against these two strangers 0.47 times as often as B, for 225 MB. This costs no file and no time. The two were not measured on the same cards, nor together.

## What this leaves open

- **A new question, not a repair of this one:** the same form with a line of about 0.04, fixed before, on fresh cards. By the figures above it should hold both sides, but that line would be chosen after these evenings were seen, so only new ones can say. About 45 minutes on one free machine (`track.sh` with other cards and people). Whether it is asked is the manager's word.
- **What a lower floor may cost, not looked at here:** one hand can then speak louder, up to 11.5 instead of 6.9. That is what somebody wants who fakes weakness to open the gate. It has to be tested against him before such a word goes near an exam.
- Not seen here: the outside bot, the carried files with it, and chips.

## The word

`level=on|off[:HAND]`, off unless named, and barred from exams. `git apply docs/research/runs/council/same_floor/level.patch` on main of 30 December (ab08b713b) puts it in, with its tests. Without the word the same table came out the same to the byte as with main's program (4 sessions of 100 hands with B's own words). Its three tests and those of the notes, the readings and the strangers pass. **The council's whole test suite was not run to its end with it, nor the exam's Python tests.** The rows aren't here (13 MB packed); `track.sh` deals them again.

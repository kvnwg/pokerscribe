# The same floor for both sides in the notes ($0)

**Second evening, 30 December 2026, 14:42 UTC: ANSWER, NO, by the fourth of its four rules.** Read once, with all three strangers. Beside the next form's line the new floors are open against strong strangers 0.71 times as often (0.64 to 0.79) and against weak ones 1.36 points more often (0.55 to 2.23): the first three rules hold. But against copies of us they were open in 5 of 23,920 hands, today's in none, and "no more often" was asked. All 5 are one player of 80. The word stays out of every bot; below, "The answer of the second evening".

**Status, 30 December 2026, 13:35 UTC: NO by the bar, by half a point, and still the best cheap thing in the notes so far.** Counted once: with equal floors, a floor of 0.00001 for a whole hand and a steeper line, the notes are open against strong strangers 0.29 times as often as B's (0.22 to 0.35; 0.5 was asked), but against weak ones 2.46 points less often (1.5 to 3.4), and 2 were allowed. **Equal floors alone are a trade.** The word isn't in main's engine; it stands in this branch's, beside `door=` and `draws=`, and lies here as `level.patch` for main of this morning. Own programs and files, offline. Seeds 1,321,541 to 1,321,580. Nothing here adopts anything. **Beside the next bot's line the new floors are better on both sides** (seen afterwards, below, "Beside the next form"); the plan for one counted evening stands there; its first half is played (13:52 UTC) and was read at 14:42 UTC (the answer above).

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

## Beside the next form (13:34 UTC, seen afterwards on the same evenings, no new hands; it decides nothing)

The next exam's bot is told that it sits alone and has a steeper line, 2.94 + 0.04 a hand (`rise=0.04`), and a second door that is open wherever B is (`door=0.02`, [`../../exam/told/FIVE_WEAK.md`](../../exam/told/FIVE_WEAK.md)). "New floors" are 0.02 for a shown move under our file and 0.00001 for a whole hand. The counted evenings, open hands of 100 (`results/beside_next.txt`):

| Floors and line | `second` | `small` | **Strangers** | **Weak ones** | folk | formula | amateur | learned | gut |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's, 0.02 (B) | 5.3 | 16.0 | 10.6 | 83.9 | 92 | 93 | 95 | 46 | 95 |
| **Today's, 0.04 (the next form's own line)** | 2.9 | 8.8 | **5.9** | **80.8** | 90 | 91 | 94 | 35 | 94 |
| **New, 0.04** | 1.8 | 5.6 | **3.7** | **82.3** | 91 | 91 | 94 | 40 | 95 |
| New, 0.0466 | 1.5 | 4.6 | 3.1 | 81.4 | 91 | 91 | 94 | 37 | 95 |
| New, 0.02 (at the door's line) | 3.8 | 10.6 | 7.2 | 84.8 | 93 | 93 | 95 | 49 | 95 |

- **At the same line of 0.04 the new floors are better on both sides:** against strangers 0.63 times as often open (0.52 to 0.76 by session), against weak ones 1.5 points more (0.9 to 2.1). The practice evenings say 0.65 times and +1.8 points.
- **At 0.0466** 0.52 times (0.42 to 0.62) and +0.6 points (-0.1 to +1.3); practice 0.52 and +0.9. So 0.04 is the line to ask for: nothing has to be chosen, only the floors change.
- **With the second door the gain on the weak side is smaller.** The door gives the next form B's open hands back wherever its accounts pay, and those are 83.9 already. What stays is the strangers' side.
- **The door's promise breaks with the new floors.** The notes are kept once, so the door would read the new ones too. It would be open a little more often than B's gate (84.8 against 83.9), but not in the very same hands: at `learned` 5.2 of 100 hands in which B is open would be shut, and 8.4 others open; at the other four kinds at most 0.7. "Open wherever today's bot is" would then be true on average, not hand by hand. Keeping it to the letter takes two sets of notes.
- **These are players, not tables:** a council opens only if everybody still in is over the line, and its price must be paid. Hands and chips of a whole table weren't looked at.

## The plan for one counted evening (written 13:34 UTC; the first half is GO since 13:37)

**The question:** do the new floors, with nothing else changed, tell weak from strong better at the next form's line, and does somebody who fakes weakness gain by them?

### First half: the notes

`track.sh` once more, new cards and people, three forms on the same hands: today's floors, the new ones (`level=on:1e-5`), and B's line read from the first. Lines 0.04 (own) and 0.02 (door).

| Table | Players | Sessions of 300 hands | Cards |
| --- | --- | ---: | --- |
| Five of `second`; of `small`; of the outside bot (on a machine that has it) | | 96 each | 1,321,543 |
| Three weak of five beside two of `second`, the five kinds | 1,316,671 from session 240,000, folk's open people of 1,317,859 from 220,000 | 40 each | 1,321,543 |
| Five copies of us | | 16 | 1,321,543 |

**It passes if all of these hold** (new floors against today's, both at 0.04):

1. Against strangers, the mean of the three, open at most 0.75 times as often, the upper end by session below 1, and at none of the three more often.
2. Against weak ones, the mean of the five, not less often, 0.5 points allowed, and at none of the five more than 2 points less.
3. At the door's line of 0.02 the new floors are open against weak ones no less often than B's, 0.5 points allowed, and at none of the five more than 2 points less.
4. Copies no more often than with today's flat line.

The reader is `floors.py ROWS second`, written at 13:48 UTC before a row of this evening was read, and tried on the rows of the evening before (without the outside bot; it gives the 0.63 times and +1.5 points above). One run, with all three strangers.

**The chance to pass** if the figures above are the truth: the first ratio has an error of about 0.06 with 48 sessions, so about 0.04 with 96, and 0.75 lies almost three of them above 0.63. The outside bot is unknown. About 45 minutes on one machine and 15 on the one with the outside bot.

**The evening here is whole since 13:52 UTC, unread:** `rows/second-unread.tar.xz` holds the eight tables. Nobody opens them before the outside bot's table is in; then all are read once.

**The outside bot's table, for a machine that has him** (96 sessions, 4 cores, about 15 minutes, $0). From this branch, whose engine has the word:

```
git fetch origin claude/search-road-lines-2 && git worktree add --detach ~/same-floor FETCH_HEAD && cd ~/same-floor/engine && cargo build --release -p council --example room
cd ~/same-floor && ROOM=~/same-floor/engine/target/release/examples/room bash docs/research/runs/council/same_floor/track.sh second strong-out
```

- It needs `~/bots/five/` (`strategy.bps`, `big.patch`), `~/thinker-exam/cards/k200`, his file `~/thinker-exam/B/B-small.plcp` and his cards `~/thinker-exam/B/buckets-200`. If they lie elsewhere: `OUTSIDE=<his file> OUTSIDE_CARDS=<his cards>` in front of `bash`, and `CARDS=` for the folder that holds `k200`.
- The rows are **`~/floor/rows/second-strong-out.csv`** (each hand of each session for both pairs of floors). `tar cJf second-strong-out.tar.xz -C ~/floor/rows second-strong-out.csv`, unread: don't open them, don't compute an average. The archive goes on that machine's own branch; I read all three strangers together, once.
- It is whole when `~/floor/rows/steps` ends with `second strong-out WHOLE`. If it fails, the last lines are in `~/floor/rows/second-strong-out.txt`.

### The answer of the second evening (read once, 14:42 UTC; `results/second.txt`)

| Rule | Figure | |
| --- | --- | --- |
| 1. Strangers, at most 0.75 times as often, upper end below 1, at none more | 0.71 times (0.64 to 0.79): `second` 3.59 to 2.52 of 100 hands, `small` 7.63 to 5.83, the outside bot 4.03 to 2.54 | holds |
| 2. Weak ones, at least -0.5 points, at none below -2 | +1.36 (+0.55 to +2.23); `learned` +4.91, the others +0.03 to +0.92 | holds |
| 3. The same at the door's line of 0.02 | +1.08 (+0.47 to +1.77); lowest `amateur` +0.11 | holds |
| 4. Copies, no more often than with today's flat line | 0.021 of 100 hands against 0.000 | **fails** |

**So the first half isn't passed, and the word doesn't go into the next exam's candidate.** The outside bot's rows: `rows/second-strong-out.tar.xz` on claude/gifted-hypatia-gvgjrh, 958062ec5; ours: `rows/second-unread.tar.xz`.

**How much the "no" weighs** (looked at afterwards, decides nothing):

- It is one copy of 80, open from its 6th to its 13th hand with interruptions, its sureness 3.62 at most (the line begins at 2.94). In the evening before, both floors were open against the same one copy of 80, in the same 2 hands; in the practice, against none of 40. Over all three evenings: one copy of 200 with today's floors, two with the new ones.
- **The fourth rule was badly made, by me:** it compares two counts that are nearly always 0, so one player decides it, and it had no room for chance. That is a reason to ask it better next time, not to call this evening a yes. The direction is also what one expects of a smaller floor for a whole hand: one hand may speak louder, for a copy too.
- A fair question would be a limit written before new cards, for example "copies open in at most 0.1 of 100 hands, upper end by session", on some hundreds of copies. The seeds 1,321,546 to 578 are free. Nobody has asked for it, and nothing of it runs.

### What has changed since the plan was written (14:39 UTC)

1. **The told form failed the cheat's test as it was** (a clever cheat takes 7.4 bb/100 an evening from it, upper figure 11.2), so it gets **a purse of its own that strikes can't fill** (`clean=CREDIT:PRICE`, [`told_cheat/clean/`](../alone/told_cheat/clean/README.md) on claude/mixed-pots-1; its answer is still open). For the new floors that is good news. My fear was that he gets in with fewer hands of mask. Without the purse the notes are all that holds him, and they hardly do: today's floors let him strike in 97% of the hands already. With it, the number of hands he can strike in is what the purse pays for: its credit and what he really loses to our file while the council is shut to him. A smaller floor adds no money to it, and a gate that opens sooner even leaves him fewer hands to fill it in. So it lets him spend the credit sooner, not more of it, if he would have spent it all anyway.
   One place is left where the notes could still count: our best bot's door has its own purse, whose credit every new name gets. Somebody who changes his name every few hands gains if that door opens sooner. Not measured.
2. **The form keeps our best bot's door** (`door=0.02`) beside its own line of 0.04. The plan had that in its third rule, and it holds: +1.08 points against weak ones. Against strangers the new floors are open 0.71 times as often at that line too (4.54, 10.38 and 4.33 of 100 hands, today's 6.75, 13.46 and 6.86).

### On paper: the cheat with a mask of one hand (point 1 below; no new hands)

The ceiling of a smaller floor: he strikes in 299 of 300 hands, not in 97%. Strikes' worth as in [`told_cheat/`](../alone/told_cheat/README.md) (its first and late figures, the first 60 hands and the rest). bb/100 an evening more than from B untold, the told form **without** the clean purse; the upper figures are that page's own errors carried over, so rough:

| Cheat | With today's notes | With a mask of one hand | At most 5 |
| --- | ---: | ---: | --- |
| The perfect one | 3.5 (6.5) | 3.6 (6.7) | can't tell, as before |
| The clever one | 6.6 (10.0) | 6.6 (10.1) | fails, as before |
| The wild one, his mask paid for | 0.9 (4.4) | 4.0 (7.6) | **held, now can't tell** |

So without the clean purse this half can't pass either. The two who need no mask gain next to nothing; the wild one gains the most, because his mask is what he pays with. That is a ceiling: nobody has shown that one hand is enough for him. With the clean purse the table has to be made again from that page's own answer.

**The count of the faker (point 2) isn't played:** the plan needs both halves, and the first one says no. The mask `odd:10` stays, with its test.

### Second half: somebody who fakes weakness

**What the smaller floor gives him.** One hand can say up to 11.5 for "weak" instead of 6.9. So he needs fewer hands of mask, and once he is far over the line he stays over it longer while he strikes. **What it can't give him:** a better strike. The moves and the price are the same, and the gate is only opened or shut. So his ceiling is a strike in every hand, and [`../alone/told_cheat/`](../alone/told_cheat/) measures the told council very near that ceiling: from hand 5 at the earliest, in all the others.

1. **On paper, no new hands:** the evening of each of the three cheats there, reckoned anew with a mask of one hand (299 strikes, not 295). If all three still hold that page's limit (at most 5 bb/100 more than from B untold, the upper figure too), **the new floors can't break it, whatever the count below says.** If that page's own answer is "the rows can't tell" or no, this half can't pass either, and waits for it.
2. **The count,** for how much of the ceiling he gets. `planner` keeps the notes that the next form would have on him, with both floors on the same hands: while he hides (limping, `limps:1`; wild, `storms:100`; and with one very odd shown hand in ten and our own file in between, the mask that the smaller floor invites), 40 sessions of 300 hands each; and while he strikes (`trap-all` at our plain file), 40 more. Among four of `second` and among four of `small`. Cards 1,321,544 (hiding) and 1,321,545 (striking), practice 1,321,579. Put together as told_cheat's "count for the steeper line" does it.
3. **It passes if** (1) holds, and his counted evening with the new floors is at most 1 bb/100 above the one with today's, the upper end by session at most 2. If (1) holds and only this fails, both figures go to the owner; it isn't a yes.

**The mask with one odd hand in ten is written** (`odd:10` in `players/mod.rs`, test `tests/odd_mask.rs`): where our file folds before the flop for at most three big blinds he calls instead, checks and calls to the end, and if his cards were shown he waits ten hands. The first one is due at once. About 60 minutes to play.

**What neither half sees:** chips at a whole table, and the bot with its thinking. If both halves pass, the word is only allowed to go into the next exam's candidate; the exam decides.

**Before any of it:** `level.patch` is put on the next exam's branch (654e73d30, beside `door=` and `draws=`) since 13:45 UTC, the three clashes solved so that both stay; the tests of the word, the notes, the readings, the strangers, the door, the draws and the mask pass there. The council's whole test suite passes there too (156 tests, 2 are slow ones that it leaves out; 19:36 UTC), and the exam's Python tests on the commit 50accd255. Only if the word is ever asked for again: check once more, on that branch, that without it nothing changes. Seeds 1,321,546 to 578 stay free.

## The word

`level=on|off[:HAND]`, off unless named, and barred from exams. `git apply docs/research/runs/council/same_floor/level.patch` on main of 30 December (ab08b713b) puts it in, with its tests. Without the word the same table came out the same to the byte as with main's program (4 sessions of 100 hands with B's own words). Its three tests and those of the notes, the readings and the strangers pass. On main the council's whole test suite was not run to its end with it, nor the exam's Python tests; on the next exam's branch both pass (above). The rows aren't here (13 MB packed); `track.sh` deals them again.

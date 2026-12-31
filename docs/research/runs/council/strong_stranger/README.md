# A strong stranger in the notes: a third answer beside "weak" and "one of us" ($0)

**Status, 31 December 2026, 06:08 UTC, all three steps are read: a third answer from other strong files cuts the wrong "he is weak" to a quarter, but in chips B told that it sits alone passes neither table yet.** At the strong tables it loses 0.53 ± 0.26 bb/100 (lower end -1.04, the line was -0.75). With two weak players of five it wins 3.1 ± 1.9 more than today's bot, and two errors were asked for. **Untold it is safe at the strong tables** (-0.05 ± 0.06) **and wins nothing more than today's bot with two weak ones** (-1.6 ± 1.4). The cheap form, our own file made flatter, did nothing (0.97 times). At the weak tables it can't be told from the rise (-2.2 ± 3.5). **A cheat gains nothing from it that shows in chips:** ours open to him in 2 more of 100 hands in one of three ways of acting, and in the two cheaper ways in none. Our best bot since 31 December (`../../exam/told/FROZEN_NEXT.md`) doesn't use the third answer. Our own bots and the outside bot, offline, $0. Seeds 1,320,921 to 1,320,960 (`strong-stranger` in `../../../seeds.json`). Nothing here adopts anything.

**Like you're five.** Our robot has a notebook. For every player it asks one question: "Is that a weak player, or is it my own brother?" If it is surely a weak one, the robot plays tricks to win more from him. But some players are neither: they are strong, only not our brothers. The notebook has no word for them, so it guesses, and now and then it writes "weak" beside somebody strong. Then the robot plays tricks on somebody who doesn't fall for them, and loses. We give the notebook a third word, "strong stranger", and look at how much less often it is wrong.

## The question

The notes weigh two answers against each other: one of our four kinds of weak model, or our own file (`engine/crates/council/src/notes.rs`). They stand still for a strong stranger, and chance alone takes some of them over the line (`../alone/STRONG_TABLES.md`). `rise=0.02` asks for more with every hand. That holds at strong tables, but at tables with weak players it costs part of what the council wins. Told that it sits alone, the council wins about 10 bb/100 more beside two weak players, and loses 0.8 to 1.6 more among five strong strangers (`../alone/SITS_ALONE.md`).

## The third answer

**"Our own file, less sure of itself"** (`engine/crates/council/src/flat.rs`): the chances that our file gives a fold, a check, a call and a raise, each to a power below 1, made to add up to one again, and a small part (the slip) for every move that the rules allow. It needs no second file. A player is unlike us only if he is unlike the better of the two, our file and the flat one, each at its full weight, as `second=` does it with a second file. So nobody whom our file explains can look stranger than today: copies of us are as safe as before.

## Step 1: measure it before anything is built into the council

**One council sits at the table, plays our plain file's moves and keeps notes** (`room --track --every 1 --flat ...`, `moves=off`). After every hand the program writes down, for every other player, how sure today's notes are, and how well our file and each guess explain all he did. Everything else is reckoned from these rows (`stranger.py`).

| Table | Who | Practice cards | Counted cards |
| --- | --- | --- | --- |
| Strong | Five of one stranger | lab 1,320,921, real 1,320,923 | lab 1,320,922, real 1,320,924 |
| Weak | Three weak of five beside two of that stranger; folk (open people), formula, amateur, learned, gut, a table each | the same | the same |
| Copies | Five that play our own file | the same | the same |

- **Lab:** ours is the tree of today's best file with 60 card groups, the stranger is the third one of `STRONG_TABLES.md` (10 card groups), whose notes look like the real ones'. Made by the commands of `../mixed/files.sh`. These trainings stop by the clock, so my files aren't the very ones of `claude/mixed-pots-1`.
- **Real:** `five` in its small form, with its mend for very big raises, beside the real `second`, 200 card groups each. **These go first,** because they lie on this machine and the lab's training takes an hour and a half.
- **People:** the weak ones of 1,316,671 from session 140,000 (practice) and 150,000 (counted), the folk's open people of 1,317,859 from 120,000 and 130,000. The kind of model from the players' own workshop is left out, as on the other pages. The sealed people play nowhere.
- **Sizes:** practice 24 sessions of 300 hands at the strong table (120 strangers), 8 with copies, 20 for each weak kind (60 weak players). Counted: twice as many.

**The guesses:** power 1, 0.8, 0.6 and 0.4, slip 0, 0.02, 0.05 and 0.1, each with each. (1 and 0 together is today's.)

## How it is read, fixed now

1. **Open hands** are counted for each player: the share of hands 2 to 300 before which the notes stand at or above the line. The five weak kinds count the same.
2. **Today's lines:** flat at 95% (2.94), and `rise=` 0.02, 0.03 and 0.04, all without a third answer.
3. **Each guess** gets a line that is open as often against the weak players as `rise=0.02` is: once a flat line at 2.94 or above, once 2.94 with a rise. Then: how often is it open against the strangers? The same at the weak shares of 0.03 and 0.04.
4. **A line under 2.94 isn't allowed.** If a guess at 2.94 is already open less often against weak players than `rise=0.02`, it can't be compared there, and it is told as a figure only.
5. **Picked on the practice evenings:** the guess and the kind of line with the fewest open hands against strangers, by point 3 at `rise=0.02`. Its line is fixed there as well.
6. **Counted once** on the other cards, that one guess with that line. **The bar to go on: open against strangers in at most half as many hands as `rise=0.02`, while it is open against weak players at least as often, less two points.** Lab and real files each by themselves; the errors go by session.
7. **Copies** may not be open more often than with today's flat line. By the way it is built they can't be.

**If the lab passes and the real files don't, the real ones decide.**

## Step 1, what came out on the real files (counted once, 05:28 UTC)

`five` with its mend beside the real `second`; 240 strangers (48 sessions), 120 weak players of each kind, 80 copies, 300 hands each. Share of the hands before which the notes call a player surely unlike us:

| | Strangers | Weak ones, mean | folk | formula | amateur | learned | gut | Copies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's flat line | 10.8% | 87.6% | 94 | 94 | 94 | 60 | 95 | 0 |
| `rise=0.02` | 5.4% | 84.5% | 93 | 92 | 94 | 48 | 95 | 0 |
| `rise=0.03` | 4.0% | 82.8% | 92 | 92 | 93 | 42 | 95 | 0 |
| `rise=0.04` | 2.9% | 81.0% | 92 | 91 | 93 | 35 | 94 | 0 |
| **Picked: our file with a slip of 0.02, rise 0.0082** | **5.2%** | **84.7%** | 93 | 93 | 94 | 49 | 95 | 0 |

- **Not passed:** 0.97 times as often open as `rise=0.02` (0.86 to 1.06 by session), and at most 0.5 was asked. On the practice evenings none of the 15 guesses did better than 1.12 times (`results/real_practice.txt`).
- **Why.** The guess was that a strong stranger plays like us, only less sharply. He doesn't: after every hand the flat guess explained him 0.000 to 0.005 better than our own file does, and the weak ones 0.02 to 0.14 better (practice evenings). **He is just as sure of himself, of other moves.** So a flat guess takes evidence away from the weak ones and hardly any from him.
- **On the real files a rise costs few hands:** three points of the weak players' hands at 0.02, and nearly all of it at `learned`, whose notes climb by only 0.05 a hand. A strong stranger's stand still (-0.04 a hand, with steps of 0.7). These two are what a better third answer would have to tell apart.
- **The lab files weren't made,** because by the plan the real files decide.

## Step 1b: other strong files as the third answer (written 30 December, 05:21 UTC, before any hand of it)

**Why.** On the practice evenings of the real files the flat guess explained the stranger no better than our own file does (0.000 to 0.005 a hand), but the weak players 0.02 to 0.14 a hand better. So a strong stranger is not somebody less sure of himself. He is just as sure, of other moves. Such a player is explained by another strong file, if by anything.

**The guess:** our other full-size strong files, each at its full weight beside our own, as it is or with a slip of 0.02: `big` (`big-tree`, our best file until 27 December), `second` (the full-size stranger of our own trainer), `out` (the outside bot). `room --also`.

**Three strangers in turn, and never his own file as the guess,** because the next stranger won't be one of ours either: five of `second` (guess: `big` and `out`), five of the outside bot (guess: `big` and `second`), five of `big-tree` (guess: `second` and `out`). Beside each: what his own file as the guess would do, which is the most there is to win this way. It is a ceiling and can't pass anything.

**The rest as in step 1:** the same weak kinds and copies, three weak of five beside two of `second`. Practice cards 1,320,925, counted cards 1,320,926, the same sizes and people; at each strong table 24 and 48 sessions.

**How it is read:** points 1 to 7 above, with these changes. There is one recipe for all three strangers, "every full-size file but his own", in four forms: as they are or with the slip, with a flat line or a rise. The form with the fewest open hands against strangers, the mean of the three, at the weak share of `rise=0.02`, is picked on the practice evenings. The line is fitted with **all three** files as guesses at the weak tables, because that is what would be fielded. **The bar, counted once: at most half as many open hands as `rise=0.02` in the mean of the three strangers, and at none of them more than with `rise=0.02`;** against weak players at least as often as `rise=0.02`, less two points.

**What it would cost if it passed:** a second and third file of 0.4 to 4 GB at the table, and more time for the notes after a hand. That goes on the page with figures.

**What the practice evenings said, and a change to the reading (05:39 UTC, before any counted hand of step 1b).** `results/others_practice.txt`. The rule above **picks nothing**: with two more files as guesses the plain line of 2.94 is already open a little less often against weak players than `rise=0.02` (83.8% as they are, 82.5% with the slip, against 84.9%), and I had asked for the same share. But the bar itself allows two points less, so the two sentences didn't fit together. **What is counted now:** the files as they are, at today's flat line of 2.94, with no number of its own (`plain flat 0`). It is the only form within the two points. On the practice evenings it was open against strangers 0.25 times as often as `rise=0.02`. **The bar stays word for word.** Told beside it, and deciding nothing: the form with the slip, and one file alone (`second`) against the outside bot and `big-tree`.

## Step 1b, what came out (counted once, 05:52 UTC)

240 players of each stranger, 120 weak ones of each kind, 80 copies, fresh cards. Share of the hands before which the notes call a player surely unlike us:

| | `second` | Outside bot | `big-tree` | **Strangers, mean** | **Weak ones, mean** | `learned` | Copies |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's flat line | 11.4% | 11.4% | 0.3% | 7.7% | 87.1% | 61 | 0.06% |
| `rise=0.02` | 6.3% | 6.8% | 0.2% | **4.4%** | **84.7%** | 51 | 0.03% |
| `rise=0.03` | 4.4% | 5.3% | 0.1% | 3.3% | 83.2% | 46 | 0.02% |
| `rise=0.04` | 3.1% | 4.0% | 0.1% | 2.4% | 81.9% | 42 | 0.02% |
| **The other two files as guesses, flat line** | **1.0%** | **2.1%** | **0.2%** | **1.1%** | **83.5%** | 49 | 0.06% |

At the weak tables all three files are guesses, as it would be fielded.

- **Passed:** 0.25 times as often open against strangers as `rise=0.02` (0.17 to 0.33 by session), at none of the three more often, and against weak players 1.1 points less often, where two were allowed. Even `rise=0.04` is open against strangers twice as often, and it takes more of the weak ones' hands.
- **Copies of us are as safe as with today's line,** as the way it is built says.
- **Told beside it, deciding nothing** (`results/others_counted.txt`): with a slip of 0.02 0.7% and 82.0%. **One file alone does much of it:** `second` against the outside bot 3.5% instead of 6.8%, the outside bot against `second` 2.0% instead of 6.3%. `big-tree`, a relative of ours, helps least (4.8% and 6.1%).
- **Why it works:** strong files trained apart make more of the same odd moves than our weak kinds do. So what is odd to our file, but not to another strong one, no longer counts as weak.

**The late hands** (looked at afterwards, 06:08 UTC; it decides nothing). `../alone/SITS_ALONE.md`, "Who opens the gate late there", found that what the word "alone" costs at strong tables is lost in hands 101 to 300, against one strong player whom the notes put far above the line, so that no steeper rise mends it. On the same counted rows:

| Hands | Strangers, `rise=0.02` | Strangers, third answer | Weak ones, `rise=0.02` | Weak ones, third answer |
| --- | ---: | ---: | ---: | ---: |
| 1 to 30 | 3.6% | 1.1% | 43.7% | 39.5% |
| 31 to 100 | 5.7% | 1.4% | 81.0% | 79.3% |
| **101 to 300** | **4.1%** | **1.0%** | **92.1%** | **91.7%** |

So it helps there as much as anywhere, and what it takes from the weak ones it takes at the start of an evening. **If it isn't enough in chips,** the manager's second, cheaper cure is measured beside it on the same cards: with one player left whom the third answer doesn't call surely weak, no push (no bet where nobody has bet, no raise that the file doesn't make), and everything else as today.

**A trap for whoever examines such a bot:** the strangers in our exams are `second`, `small` and the outside bot. A bot that carries two of these files knows its examiners. Its strong tables must seat somebody whose file it doesn't carry, as here.

## Step 2, only if step 1b passes: what it wins and loses at the table (written 30 December, 05:46 UTC, before the counted figures of step 1b and before any hand of this step)

**The word** (`Council::with_strangers` in `engine/crates/council/src/agent.rs`): `stranger=FILE@CARDS[@RULES]`, once for each file. Off unless asked for, and in `NOT_IN_AN_EXAM`. Tests in `engine/crates/council/tests/strangers.rs`: our own file once more as the stranger changes no move and no note; somebody whose file we have is never called weak; a player who calls everything still is.

**At other stacks than 100 blinds, and beside a shelf of files** (added from `../../stack_sizes/README.md`, "The third answer and a shelf", 30 December, 07:45 UTC). A guess whose file is lost at a table it wasn't made for is no guess there: our own file answers in its place, so that hand speaks neither for nor against him (`engine/crates/council/src/strange.rs`). The outside bot's file is asked at its own table alone; before, it stopped the program as soon as two players had different stacks. **At exactly 100 blinds with six players nothing is touched, so every figure on this page stands as it was counted.** Our own 100-file is hardly ever lost at 50 blinds (0 to 0.3% of the spots), and as a guess it still does its work there: strong strangers called weak before 0.1% of the hands instead of 0.4%, weak ones 1.7 points less often (lab files, notes alone).

**On the real files,** not on the lab's: `five` with its mend, `second` and the outside bot as strangers, and as guesses always the full-size files that don't sit there (`play.sh`). So the figures stand beside each other on this page, but not beside those of `SITS_ALONE.md`, which are the lab's. The old forms are therefore played anew on the same cards.

**The arms,** the same cards for all, 60 play-outs a changed move: today's bot; B with its rise, untold and told; **B3, the same with the third answer in place of `rise=0.02`, untold and told**; A and A3, told.

| | Table | Cards | Sessions |
| --- | --- | --- | --- |
| **s** | Five of `second`; five of the outside bot | 1,320,927 and 928 | 120 each, 300 hands |
| **2** | Two weak of five beside three of `second`, the five kinds | 1,320,929 to 933 | 40 a kind, 300 hands |
| **w** | Five weak ones of a kind | the same, other sessions | 24 a kind, the first 100 hands |

**How it is read** (`read_play.py`), once each, when all its sessions are there. bb/100, priced, by session.

1. **Strong tables,** the two strangers together, each counting the same. A form with the third answer **holds** if its lower 97.5% bound over the plain file stays above -0.75, the exam's line, and it isn't below the same form with its rise by more than two errors. **The question of the day:** does B3 told hold there?
2. **Two weak of five.** B3 told **holds** if it is ahead of today's bot by more than two errors and isn't below B told by more than two errors. What it wins or loses less B told stands beside it.
3. **Weak tables** decide nothing unless B3 told is below B told by more than two errors there. Then it doesn't hold.
4. A3 is told beside it and decides nothing.

**Order:** strong, two weak, weak; first today's bot and B in its four forms, then A and A3 on the same cards.

(06:16 UTC, before any row was looked at: A and A3, which decide nothing, are played after the next question, [`../carried_files/README.md`](../carried_files/README.md), because the next exam waits for that one.)

## Step 2, the strong tables (read once, 07:13 UTC)

240 sessions of 300 hands, 120 with five of `second` and 120 with five of the outside bot, the same cards for all. bb/100 more than our plain file in the same seat, priced by 60 play-outs a changed move (`results/strong_tables.txt`):

| | Over the plain file | Lower 97.5% bound (must stay above -0.75) | Hands open | `second` | Outside bot |
| --- | ---: | ---: | ---: | ---: | ---: |
| Today's bot, untold | -0.02 ± 0.27 | -0.55 | 1.2% | +0.08 ± 0.52 | -0.13 ± 0.15 |
| B with its rise, untold | -0.12 ± 0.15 | -0.42 | 0.1% | +0.11 ± 0.12 | -0.36 ± 0.27 |
| **B with the third answer, untold** | **-0.05 ± 0.06** | **-0.16: holds** | 0.04% | -0.12 ± 0.11 | +0.02 ± 0.03 |
| B with its rise, told | -0.82 ± 0.43 | -1.66 | 1.5% | -0.48 ± 0.62 | -1.16 ± 0.59 |
| **B with the third answer, told** | **-0.53 ± 0.26** | **-1.04: doesn't hold** | 0.5% | -0.27 ± 0.20 | -0.79 ± 0.48 |

- **The question of the day is answered with no.** Told, the third answer closes two of three open hands and takes a third off the loss (+0.29 ± 0.45 against B told, so even that isn't clear). By the rule that isn't enough.
- **The hands that are left are the dear ones:** an open hand costs about 1.1 blinds with the third answer and 0.5 without it.
- **Untold, both forms of B hold,** and the third answer costs nothing there.

**Looked at afterwards, deciding nothing:**

- **Nearly all of it is one evening and its like.** One session (outside bot, 82) gives 158 of the 380 blinds lost. 60 of 240 sessions have a changed move at all.
- **The manager's second cure can't help here.** It was: no push against the last player if the third answer doesn't call them surely weak. But then the gate is shut to them anyway. All 145 moves that are left are against somebody whom the notes call surely weak even beside two other strong files.
- **What changed is how sure the notes are.** B told moved at log odds of 8.6 in the middle, far above any line. With the third answer it is 5.5, and three quarters of the moves lie below 6.7. The rise asks for 5 at hand 100 and 9 at hand 300, so **the third answer and the rise together** would now shut 84 of the 145, and what stays lost 0.09 ± 0.10 on these same rows (chosen after seeing them, so it flatters). Of B told's 499 moves the rise shuts next to none. In step 1b that pair was open against strangers in 0.5% of the hands instead of 1.1%, and against weak ones in 80.4% instead of 83.5%. It is one more arm for the chips of [`../carried_files/README.md`](../carried_files/README.md), on fresh cards, and nothing is claimed for it here.

## Step 2, two weak of five (read once, 08:22 UTC)

40 sessions of 300 hands for each of the five kinds, beside three of `second`; the guesses are `big-tree` and the outside bot. bb/100 over the plain file, priced (`results/two_weak.txt`):

| | All five kinds | Hands open | folk | formula | amateur | learned | gut |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's bot, untold | +5.5 ± 1.2 | 8.7% | +1.7 | +4.7 | +0.3 | +4.1 | +16.8 |
| B with its rise, untold | +4.3 ± 1.6 | 2.0% | +2.6 | +0.7 | 0.0 | +0.9 | +17.5 |
| B with the third answer, untold | +3.9 ± 1.5 | 1.4% | +0.8 | +1.1 | 0.0 | +0.2 | +17.6 |
| B with its rise, told | +10.0 ± 2.3 | 12.3% | +4.5 | +4.6 | +1.0 | +5.0 | +34.8 |
| **B with the third answer, told** | **+8.7 ± 2.3** | 10.9% | +2.3 | +2.8 | +2.7 | +2.6 | +33.0 |

- **B told with the third answer doesn't hold by the rule.** It had to be ahead of today's bot by more than two errors: it is ahead by +3.1 ± 1.9, 1.7 errors. The other half it meets: it isn't clearly below B told with its rise (-1.3 ± 1.0). That one is ahead of today's by +4.4 ± 2.1.
- **What the word brings, it brings with the third answer too:** +4.7 ± 1.7 more told than untold (with the rise +5.7 ± 1.7).
- **Untold, neither form of B beats today's bot here** (-1.2 ± 1.5 and -1.6 ± 1.4). B asks a price for every council that may sit there, and untold every strong stranger may be one.

**Looked at afterwards, deciding nothing: the gain over today's bot is one kind of player.** Against `gut` B told with the third answer wins 16.1 ± 6.2 more than today's bot. The mean of the four other kinds is -0.1: +2.4, +0.5, -1.9 and -1.5, each with an error of 3 to 4. So nobody should read the +3 as "at a table with two weak ones". 

**The real file wins less with the word than the lab did.** In the lab ([`../alone/SITS_ALONE.md`](../alone/SITS_ALONE.md), part 1) B told was +9.9 ± 2.0 ahead of today's bot at two weak of five: +31.0 at `gut`, +4.6 in the mean of the four others. Here it is +4.4 ± 2.1: +17.9 at `gut`, +1.1 in the mean of the four others. The strangers and the cards differ, so the two aren't a clean pair. But whoever weighs what the word costs at strong tables against what it brings at mixed ones should take the real file's figures.

## Step 2, A told beside it (read once, 31 December, 07:14 UTC; it decides nothing)

A is B's sister. B never bluffs where the file doesn't, and bets another size only if the kinds of models agree. A may also bluff if they agree, and may always choose another size. The same cards, told that it sits alone, with its rise and with the third answer (A3). bb/100, priced (`results/a_beside.txt`):

| | Strong tables, over the plain file | Open there | Two weak of five, over today's bot |
| --- | --- | --- | --- |
| A told | -0.76 ± 0.45, lower end -1.64 | 1.52% | +6.16 ± 2.06 |
| **A3 told** | -0.63 ± 0.28, lower end -1.18 | 0.48% | **+7.54 ± 2.04** |
| A3 less A | +0.13 ± 0.48 | | +1.38 ± 0.82 |

- **The same picture as with B:** the third answer opens the gate against strong strangers a third as often, and the chips there don't come back above the line of -0.75.
- **With two weak ones of five it costs A nothing.** B3 stood 1.31 ± 0.99 below B there, A3 stands 1.38 ± 0.82 above A. Both are within two errors of nothing.
- A3 has the highest figure of all forms at that table. It isn't tested against B3 here, and nobody planned to choose by it. Our best bot since this morning goes another way (`door`, `fits`, `shout`), so nothing follows from this.

## Step 2, the weak tables (read once, 10:04 UTC)

Five weak ones of a kind, 24 sessions each, only the first 100 hands. bb/100 over the plain file, priced (`results/weak.txt`):

| | All five kinds | Hands open | folk | formula | amateur | learned | gut |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Today's bot, untold | +20.3 ± 4.1 | 44% | +37.3 | +17.1 | +15.2 | +2.1 | +30.0 |
| B with its rise, untold | +36.1 ± 6.9 | 49% | +44.4 | +60.6 | +6.1 | +5.1 | +64.2 |
| B with the third answer, untold | +31.5 ± 6.2 | 49% | +30.2 | +52.9 | +18.0 | +5.1 | +51.3 |
| B with its rise, told | +33.9 ± 6.9 | 52% | +34.6 | +59.4 | +9.4 | +7.9 | +58.2 |
| **B with the third answer, told** | **+31.7 ± 6.9** | 52% | +30.8 | +54.9 | +7.3 | +8.0 | +57.3 |

- **No reason to stop here:** told, the third answer is 2.2 ± 3.5 below the rise, not more than two errors.
- With 24 sessions a kind these errors are large. They say that the braver council wins at such tables, with either form (+11 to +16 ± 6.5 more than today's bot), and not which form is better.
- The word "alone" brings nothing here (-2.2 ± 3.0 with the rise, +0.2 ± 3.4 with the third answer): where everybody is weak the gate opens without it.

**So the answer of step 2: the third answer alone in place of the rise doesn't hold when told,** at the strong tables (-0.53 ± 0.26, lower end -1.04) and at two weak of five (+3.1 ± 1.9 over today's bot, two errors asked). Told **with** the rise it is on its way elsewhere: `trim-third-rise-0.02-told` was -0.17 ± 0.10 at the real strong tables (`../alone/SITS_ALONE.md`, part 6). That is the form for which [`../carried_files/README.md`](../carried_files/README.md) looks for files.

## Step 3: a cheat (written 30 December, 06:02 UTC, before any counted hand of it)

He looks weak on purpose, until ours trust that he is, and then he strikes. **What the third answer can change is only when ours are open to him.** How they play once they are open is the same with it and without it, so what an open hand brings him is known (`../alone/safer/README.md`).

**On paper** a third answer can't help him at the same line: a further guess only makes "he is weak" less sure. But here it replaces the rise, and the rise asks for more with every hand. So he could gain in a long evening, and that is measured.

**What is played** (`cheat.sh`, the program `warm`): one cheat at a table with five of ours on the real file, 40 evenings of 300 hands a way, cards 1,320,934. He acts in three ways: `small:1` (checks and calls at most one blind, the cheapest way found so far), `gives:6` (the limper who gives up), `limps:3` (limps in every third hand). Beside them `file`, who doesn't act. Ours are B with `rise=0.02`, and B with the third answer in its place and all three files as guesses. Without the file's mend for very big raises, which `warm` can't take.

**How it is read** (`cheat.py`), once: the share of the hands before which one of ours is open to him, by session; the hand at which it first is; and what acting costs him.

1. **The third answer helps the cheat** if with one of the three ways ours are open to him in more hands than with the rise, by more than two errors and by more than two points. Then what he takes is worked out anew with `../alone/told_cheat.py`.
2. **It harms him** if they are open in fewer, by the same measure, with each of the three ways.
3. Otherwise it does neither.

## Step 3, what came out (read once, 31 December, 06:05 UTC)

40 evenings of 300 hands for each row, five of ours each time (`results/cheat.txt`). Share of the hands before which one of ours calls him surely weak and is open to him:

| How he acts | B with its rise | B with the third answer | Difference | First open at hand (middle of all) |
| --- | ---: | ---: | ---: | ---: |
| `small:1`, checks and calls one blind | 98.7% | 98.7% | 0.0 ± 0.0 | 5 and 5 |
| `gives:6`, limps and gives up | 98.6% | 98.6% | 0.0 ± 0.0 | 5 and 5 |
| `limps:3`, limps every third hand | 85.8% | 88.1% | **+2.3 ± 0.6** | 20 and 17 |
| `file`, doesn't act | 0.0% | 0.0% | 0.0 ± 0.0 | never |

- **By the rule, point 1: the third answer helps the cheat,** in one of the three ways, and only just (2.3 points, where 2 were the line). It isn't the third answer that does it. It took the place of the rise, and the rise is what shuts these hands: with today's flat line and no third answer it is 88.2%.
- **So what he takes was worked out anew, as the rule asks** (`takes.py`, `results/takes.txt`, on paper as in `../alone/SITS_ALONE.md`, part 4). An evening brings him the same to the first decimal, with either form:

| bb/100 from all of ours together | B with its rise | B with the third answer |
| --- | ---: | ---: |
| Five of ours, untold, `limps:3` | +0.8 | +0.8 |
| One of ours, told, `limps:3` | +1.5 (+5.6) | +1.5 (+5.8) |
| Five of ours, untold, the two quick ways | +0.9 | +0.9 |
| One of ours, told, the two quick ways | +1.7 (+6.4) | +1.7 (+6.4) |

- **Whoever cheats well takes a quick way anyway,** and there the form makes no difference: five hands of acting open the gate, with the rise, with the flat line and with the third answer. None of the three is a lock against somebody who acts.
- **What acting costs him** doesn't show after 50 hands with any of the three ways (± 14 blinds). Over a whole evening (`results/cheat.txt`): 62 ± 30 blinds with `small:1`, 163 ± 30 with `gives:6`, nothing that shows with `limps:3`.

**What this doesn't say:**

- He acts all evening here. How fast the gate shuts again once he stops acting and plays well wasn't measured, and there the rise could be worth more than a flat line.
- The strikes on paper are those of B with its rise. Nobody has struck B with the third answer at a table.
- Without the file's mend for very big raises, which the program can't take.

**So the page's three answers are:** the third answer keeps strong strangers from being called weak (a quarter as often). In chips it doesn't carry the word "alone" by itself. And it neither stops a cheat nor helps him in a way that anybody would notice. It stays a word that is off unless asked for. What is still unplayed is A with the third answer (step 2), which decides nothing.

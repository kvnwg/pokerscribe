# A learned judge for the council ($0)

**Status, 29 December 2026, 20:36 UTC: closed. No judge beats the plain average of the four kinds, so there is no step 5.** Nothing here adopts anything. Our best bot plays on as it is.

**Like you're five.** Our robot asks four advisers what a move would win. Today it only moves if all four say yes. A braver robot takes their average. The average is right when the advisers know people like this one, and wrong when they don't. So we write down thousands of times what each adviser said and what was really true. From that we learn how far to believe them.

## The answer: no

At every open decision of 560 sessions each rule's choice was counted with its true worth. bb/100 over the plain file, each judge fitted without the table it is counted at (`fit.py cross`). `amateur` without our amateurs, and so on:

| | G | T | D | R | formula | amateur | learned | Together |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All agree | +40.4 | +18.3 | +8.8 | **+39.8** | +18.0 | +14.0 | +9.1 | +21.2 ± 1.0 |
| `agreed` (the average, extra bluffs only if all agree) | **+140.0** | +56.4 | +14.6 | **+43.3** | +57.7 | **+15.5** | +18.1 | +49.4 ± 1.8 |
| **The average** | +128.4 | +59.4 | **+20.7** | +32.7 | **+70.7** | **+15.4** | +19.0 | **+49.5 ± 1.8** |
| Judge `regression` | +83.1 | +34.7 | +12.3 | +16.4 | +30.3 | +12.9 | +15.1 | +29.3 ± 1.5 |
| Judge `knobs` | +105.9 | **+62.3** | +20.1 | +17.9 | +65.5 | +14.8 | **+22.0** | +44.1 ± 1.8 |
| `knobs` less all agree | +65.5 ± 6.5 | +44.1 ± 2.1 | +11.4 ± 1.4 | -21.9 ± 4.8 | +47.5 ± 3.3 | +0.7 ± 2.5 | +13.0 ± 1.3 | +22.9 ± 1.4 |
| `knobs` less the average | -22.5 ± 3.8 | +2.9 ± 0.8 | -0.5 ± 0.6 | -14.8 ± 1.7 | -5.3 ± 1.0 | -0.7 ± 0.6 | +3.0 ± 0.6 | **-5.4 ± 0.6** |

The errors are over sessions at these seven tables. They don't say how another kind of player would come out.

- **Both bars are missed.** The judge had to be above the average by 2.5 errors. `knobs` is 5.4 ± 0.6 behind it, `regression` 20.2 ± 0.9. And `knobs` is 21.9 ± 4.8 behind all agree at R, where 5 were allowed.
- **"All agree" is only right at one table of seven**, R: the average is 7.1 ± 4.5 behind it there, not even two errors. At `amateur` without our amateurs the two are level (+1.4 ± 2.6). Everywhere else the average wins 10 to 88 more. These are figures before any price of safety, and that price is what holds the average back.
- **`agreed` and the average are level** over the seven (0.1 ± 0.3 apart). They only differ in who they beat.

### Why

`why.py`, on the same data:

| | G | T | D | R | formula | amateur | learned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **What 1 big blind promised by the average is worth in truth** | 0.95 | 0.40 | 0.13 | 0.90 | 0.45 | 0.56 | 0.21 |
| The same where the kinds were least surprised by the player | 0.88 | 0.41 | 0.15 | 1.01 | 0.56 | 0.57 | 0.18 |
| The same where they were most surprised | 0.96 | 0.41 | 0.13 | 0.90 | 0.46 | 0.55 | 0.23 |
| Surprise a move over the whole table, bits | 0.21 | 0.09 | -0.03 | 0.11 | 0.04 | 0.04 | 0.10 |

1. **How far the opinions can be trusted differs seven times from table to table, and surprise doesn't tell us at which table we sit.** Within a table, the promise holds as well when the kinds are surprised as when they aren't. Between tables it even points the wrong way: at G the kinds are the most surprised, and their promise holds best. So the number that a judge would need most, it doesn't have.
2. **What is learned at some tables is wrong at others.** `knobs`, fitted on all seven and counted on the very same data, wins only 1.3 ± 0.4 more than the average, and 5.4 ± 0.6 less where its table was left out.
3. **A promise that is too big can still name the right move** (my reading, not a test of its own). The average's choices promise 3 to 6 big blinds and bring 0.5 to 4, but they bring something at every table. Believing them less changes what we expect, and seldom which move is best.
4. **`regression` partly fails by its own making:** it is 12.3 ± 0.8 behind the average even on its own data. It learns to foretell small gains well, and the chips are in the big pots.

### One look after the fact (planned after the two judges had failed)

Because `regression` failed partly by its own making, I tried once more: all 27 numbers and the margin, starting from the average's rule and set directly by what the moves win (`why.py DIR all`). It was never meant to go on to step 5.

| bb/100 less the average | G | T | D | R | formula | amateur | learned | Together |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Its table left out | +6.7 | +13.0 | -7.2 | -20.3 | -20.4 | -4.5 | +5.5 | **-3.9 ± 0.8** |
| On its own data (flattered) | +21.0 | +15.8 | +4.0 | +20.0 | +1.9 | +0.4 | +6.7 | +10.0 ± 0.8 |

**So the 27 numbers can learn these seven kinds of player, but that doesn't carry over to the next one:** at a table left out it wins at three and loses at four. That is three judges tried, and over the seven tables left out none is above the average.

### What this does not say

- **A larger judge, or one that hears something else, wasn't tried.** What was missing is a sign of which table we sit at. The kinds' surprise isn't one. A sign that could be tried next: what the council's own moves promised this player so far against what they brought. That is an idea, nothing measured.
- **`gut` and `folk` were not played and not looked at**, so they are as blind as before. The test's cards (1,320,316 to 320) and the second round's (309 to 315, 1,320,322) are unused.
- **The second block of data was stopped** at 20:36 UTC after one of its 14 parts, which nobody read. The planned judges miss their bar by 8 and 22 errors, and more sessions at the same seven tables can't show an eighth kind of player.
- **The packed logs (61 MB) aren't in the repository.** `run.sh data 0 80` plays them again from the seeds, after the lab file's 70 minutes of training. The printed results are in `results/`.

## The plan, written before the first counted hand

1. **The log** (`room --log`, the word `log=on`, `engine/crates/council/src/ledger.rs`). Every candidate move at every open decision, not only the chosen one:
   - what each kind of model says it gains over the file's move, with its error, after the first look (24 deals) and after both (96);
   - what it is worth against copies of our file, and how often our file makes it with this hand;
   - street, pot, players left, our hand's strength, whether we act last;
   - of every player still in: hands seen, how surely unlike us, what is in the account, how many bits better than our file each kind has foretold them;
   - **surprise** (`src/surprise.rs`): bits a kind lost above what it expected to lose itself. It is 0 on average for a model that is right. Moves and hands that were turned up are counted apart;
   - **the true worth** of the candidate against the very players: 240 deals of the hands they would hold there, and beside it the usual price (60 play-outs with the cards they really held).
2. **The data.** Lab file: today's tree (`six-mwi`), 60 card groups, 128 hands a deal, 35.6 million rounds, 70 minutes of the fast trainer on 4 cores (`../planner/weak.sh`'s recipe, seed 1,320,301).
   Seven kinds of table, each without the related kind of model:

   | Table | G | T | D | R | formula | amateur | learned |
   | --- | --- | --- | --- | --- | --- | --- | --- |
   | Asked | TDR | GDR | GTR | GTD | TDR | GTD | GR |

   Half of the sessions are played by the average, half by "all agree", both with notes and the gate and without a price, so that every spot either would reach is there.
   **`gut` and `folk` are the blind test.** Nothing is fitted or chosen on them, and they are not looked at before step 5.
3. **The judge.** A regression with a few dozen numbers at most: the true gain from the four opinions, their spread, their surprise and the kind of move. It plays the candidate it expects most of, if that is above a margin. **The hedge of 0.3 stays** (what a move costs against copies of our file), because it is part of what keeps the council safe. The first look's filter is the average's.
4. **The cross-check.** Each kind of table is left out once, the judge is fitted on the six others and plays the seventh on paper: at every logged decision each rule's choice counts with its true worth. Beside it "all agree" and the average on the same decisions.
   **The better simple rule** is taken for each table by itself, which no real council could know. **The judge goes on to step 5 if**, over the seven tables left out,
   - its mean is above that of all agree and above that of the average, each by 2.5 standard errors, and
   - at no table it is behind the better simple rule by more than 5 bb/100 with one standard error.

   If no judge does that, I say so and stop.
5. **One test on fresh cards and fresh players.** Its rule goes in here before its first counted hand.

**What can go wrong:** the figures on paper price each move alone, as `room` does. What a move leads to later is only seen when it is played. So step 5 plays.

## The log, checked

- **It changes no move:** all hands of three councils (all agree, the average, `bold=0.19:1:average`) are the same with and without it (`engine/crates/council/tests/ledger.rs`).
- **It holds what the council decides by:** from a page alone, the council's own rule makes the council's very move, at every page of those councils. `log.py rules` checks the same on every log it reads.
- **Less luck:** on 8 practice sessions (made-up file, never counted) the true worth on 240 deals had half to a third of the usual price's error.
- **A log costs time:** a move takes about twice as long. Nothing that sits an exam has it: the word is no part of an agent's name.

- **Our own practice players act three times faster** since 19:33 UTC (`OneHand` in `src/cards.rs`: one hand's place on a board without sorting out all the others). All 1,003 lines that both programs wrote on practice cards are the same, and a test compares the two ways on 90 boards. The data that had begun at 19:21 was thrown away unread and played again.
- **On the first counted part** (G, 40 sessions) the average's own moves come out of the log at every one of 16,021 decisions.

**The unit.** The lines that `room` prints are bb/100. Its `--out` file holds big blinds of a whole session of 300 hands, to be divided by 3: on the first part both give +110.07, and my own sum from the log +110.1. The figures in my brief were read the right way (the manager's answer, 19:40 UTC). This page uses the log and the printed lines, so nothing on it is divided.

## The engine's word: `judge=FILE` (taken out again)

**The answer was no, so the code is no longer in the engine** (29 December 2026). Commit 37a1214c has all of it: `src/judge.rs`, `tests/judge.rs`, `judge=FILE` and `bold=PAYS:FROM:judge`. What follows is how it was there.

Off unless asked for, and never in an exam (`NOT_IN_AN_EXAM`). FILE holds a `name: number` line for each number (`src/judge.rs`). With `judge=FILE` alone the judge decides in every open hand. With `bold=PAYS:FROM:judge` it decides in the braver hands only. `tests/judge.rs` shows that a judge whose numbers repeat the average plays every move as the average does, in both places, and `tests/paper.rs` that the council on paper is the one at the table.

**The engine and the fit read a judge alike:** a judge of random numbers sat at a practice table (100 hands, 4 sessions), and `fit.py same` made its choice from the log at all 332 decisions, 119 of them other moves than the file's.

## What the simple rules win with all four kinds seated (from the manager, 20:21 UTC)

The real file `five`, 40 sessions a kind, less today's council, bb/100. Played and read by another session, not checked here.

| Form | Amateur | Formula | Learned |
| --- | --- | --- | --- |
| V2 (`pays=0.19&credit=5&agree=off&bluffs=agree`) | -2.6 ± 4.6 | +10.6 ± 4.7 | +10.9 ± 4.6 |
| `bold=0.19:1:agreed` | -0.8 ± 4.4 | +12.9 ± 4.3 | +11.1 ± 4.3 |
| `bold=0.24:2:average` | 0.0 ± 4.0 | +14.1 ± 4.6 | +6.4 ± 3.9 |
| The average at the unsafe price of 0.06 | +3.1 ± 5.6 | +45.3 ± 5.0 | +28.4 ± 4.1 |

So where the related kind sits in the council, the average isn't behind at `amateur`. What a judge has to beat is the average, there too.

## The judges tried (written at 19:40 UTC, when one part of the fourteen was in: G, 40 sessions)

Both hear the same 27 numbers a candidate (`fit.py`, `features`): the kinds' mean, the least of them, their error, the worth among copies, how surprised the kinds are and which of them less so, and the mean and the pot by kind of move. Two forms, no third:

1. **`regression`**: the true worth on all 27 numbers, by ridge (300 candidates' worth of pull towards 0). Big pots and unsure truths count less, every table counts the same. Its margin is the one that wins most when each of the six fitting tables is left out once more.
2. **`knobs`**: the average's own rule (the mean less one error) with six numbers turned one after the other to what wins most on the fitting tables: how much error comes off, how far the least kind is heard instead of the mean, surprise, the less surprised kinds, a price for extra bluffs, the margin.

The form with the higher mean over the seven tables left out goes on, if it passes the two bars above. Both are shown. Two tries on the same data flatter the better one a little. Step 5 plays on fresh cards and is not flattered.

## Seeds (`council-judge` in `seeds.json`)

| Seeds | For |
| --- | --- |
| 1,320,301 | The lab file |
| 1,320,302 to 308 | Cards of the fitting data: G, T, D, R, formula, amateur, learned |
| 1,320,309 to 315 | The same for a second round, if one is wanted (hands played by the judge itself) |
| 1,320,316 to 320 | Cards of the test: folk, gut, formula, amateur, learned |
| 1,320,321, 322 | Our own practice players: first and second round |
| 1,320,351 to 360 | Practice that never counts |

Up to 1,320,340 the rest is held. 1,320,341 to 350 were given back unused at 20:22 UTC: another job uses two of them. Players of the exam's makers, all from the tuning range: 1,316,643 to fit on, 1,316,650 for a second round, 1,316,631 for the test. `gut` 1,316,671 and the open people of `folk` 1,317,849, as in `../bold/README.md`, from session 1,000 on, whom nobody has met. The folk's sealed seeds are played by nobody.

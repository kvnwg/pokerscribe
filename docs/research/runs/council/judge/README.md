# A learned judge for the council ($0)

**Status, 29 December 2026, 19:40 UTC: the log and the engine's word stand, the fitting data is being played since 19:33.** Nothing here adopts anything. Our best bot plays on as it is.

**Like you're five.** Our robot asks four advisers what a move would win. Today it only moves if all four say yes. A braver robot takes their average. The average is right when the advisers know people like this one, and wrong when they don't. So we write down thousands of times what each adviser said and what was really true. From that we learn how far to believe them.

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

## The engine's word: `judge=FILE`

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

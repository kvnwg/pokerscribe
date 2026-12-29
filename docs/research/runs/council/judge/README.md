# A learned judge for the council ($0)

**Status, 29 December 2026, 18:33 UTC: the log stands, the lab file is in training, no counted hand yet.** Nothing here adopts anything. Our best bot plays on as it is.

**Like you're five.** Our robot asks four advisers what a move would win. Today it only moves if all four say yes. A braver robot takes their average. The average is right when the advisers know people like this one, and wrong when they don't. So we write down thousands of times what each adviser said and what was really true. From that we learn how far to believe them.

## The plan, written before the first counted hand

1. **The log** (`room --log`, the word `log=on`, `engine/crates/council/src/ledger.rs`). Every candidate move at every open decision, not only the chosen one:
   - what each kind of model says it gains over the file's move, with its error, after the first look (24 deals) and after both (96);
   - what it is worth against copies of our file, and how often our file makes it with this hand;
   - street, pot, players left, our hand's strength, whether we act last;
   - of every player still in: hands seen, how surely unlike us, what is in the account, how many bits better than our file each kind has foretold them;
   - **surprise** (`src/surprise.rs`): bits a kind lost above what it expected to lose itself. It is 0 on average for a model that is right. Moves and hands that were turned up are counted apart;
   - **the true worth** of the candidate against the very players: 240 deals of the hands they would hold there, and beside it the usual price (60 play-outs with the cards they really held).
2. **The data.** Lab file: today's tree (`six-mwi`), 60 card groups, 128 hands a deal, 30.76 million rounds, about an hour of the fast trainer on 4 cores (`../planner/weak.sh`'s recipe, seed 1,320,301).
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

## Seeds (`council-judge` in `seeds.json`)

| Seeds | For |
| --- | --- |
| 1,320,301 | The lab file |
| 1,320,302 to 308 | Cards of the fitting data: G, T, D, R, formula, amateur, learned |
| 1,320,309 to 315 | The same for a second round, if one is wanted (hands played by the judge itself) |
| 1,320,316 to 320 | Cards of the test: folk, gut, formula, amateur, learned |
| 1,320,321, 322 | Our own practice players: first and second round |
| 1,320,351 to 360 | Practice that never counts |

The rest is held. Players of the exam's makers, all from the tuning range: 1,316,643 to fit on, 1,316,650 for a second round, 1,316,631 for the test. `gut` 1,316,671 and the open people of `folk` 1,317,849, as in `../bold/README.md`, from session 1,000 on, whom nobody has met. The folk's sealed seeds are played by nobody.

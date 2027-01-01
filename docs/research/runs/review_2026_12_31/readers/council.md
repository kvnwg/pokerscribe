> One of the five independent readers of the review of 31 December 2026 ([the report](../REPORT.md)). Left as the reader wrote it, but for notes about running programs on the reader's machine and for shorter paths. What the report takes from here was checked again; where the two differ, the report counts.

# Review of the council (opponent modelling), 31 December 2026

Reviewer `council`. Checkout `the repository`, read at HEAD 026c798b7 (others have committed since, up to 7cede2343, pages only, no engine code), read only: nothing changed there.
Units: bb/100, "±" is one standard error by evening. "The lab" is the small practice file `/root/coarse-work/other-small.bps`, "the real file" is `five` in its 750 MB form.
Every finding says what it is: **demonstrated** (checked, how is said), **hypothesis** (fits, not checked), **speculation**.

## 0. What I did, and with what

My own program (`e/c/look/src/main.rs`, built beside the checkout, nothing in it changed) seats the plain lab file in our chair with five players of one kind and learns their notes exactly as our best bot does (`pull=1:1:0.03`,
64 of each kind fitted, the best 12 asked, the four kinds a quarter each). Then it writes down, for every decision, what the council foretells and what the players' own books say.
Practice seeds only: cards 1,317,986, players 1,316,610 (the exam's three kinds and `gut`) and 1,317,845 (the folk's open people). No sealed or held-out seed was touched. One thread, lowest priority, never over 0.4 GB.

Three rulers:

- **Bits lost**, cards known, against the player's own chances (the project's F measure).
- **Calibration**: when it says 30 of 100, how often does it happen.
- **The one-bet game** (new). Every decision of ours after the flop against one opponent; every move the council itself would try (`rule.rs:39-74`) and the file's own. Each adviser foretells fold, call and raise for every hand
  of his, and what our hand is worth when he calls; it picks its best move; the player's own book then says exactly what that move is worth, as if it were the last bet of the hand. No dice, so two rules on the same decisions differ
  by what they are, not by luck. *Limits:* after the flop only, one opponent, no later betting (a raise of his ends the hand for us), the decisions are those the plain file comes to, lab file. The hedge (three tenths of a move's worth counted against copies of our file, `fixed.rs:979`) isn't in it.

## 1. The forecast measure doesn't tell who wins; the one-bet game does

**Demonstrated** (lab). One kind of model alone decides. The third column is mine, the last the project's own played evenings (`docs/research/runs/council/rest/README.md:116-121`).

| Table | Kind alone | Bits lost, cards known | One-bet game | Played evenings |
| --- | --- | ---: | ---: | ---: |
| formula | G | 0.434 ± 0.020 | +58 ± 10 | +135 ± 16 |
| formula | T | 0.615 ± 0.031 | +66 ± 11 | +146 ± 16 |
| formula | D | 0.589 ± 0.039 | +44 ± 9 | +22 ± 39 |
| formula | R | 0.697 ± 0.037 | +58 ± 8 | +135 ± 16 |
| amateur | G | 0.421 ± 0.014 | +27 ± 6 | -7 ± 13 |
| amateur | T | 0.477 ± 0.015 | +7 ± 7 | -32 ± 13 |
| amateur | D | 0.455 ± 0.022 | +8 ± 9 | -177 ± 26 |
| amateur | R | 0.515 ± 0.036 | +33 ± 10 | +42 ± 15 |
| learned | G | 0.383 ± 0.021 | +93 ± 11 | +37 ± 34 |
| learned | T | 0.134 ± 0.005 | +116 ± 12 | +117 ± 23 |
| learned | D | 0.164 ± 0.017 | +69 ± 11 | -145 ± 44 |
| learned | R | 0.662 ± 0.020 | +10 ± 10 | -84 ± 11 |
| folk | G | 0.388 ± 0.018 | +43 ± 7 | -7 ± 11 |
| folk | T | 0.247 ± 0.017 | +41 ± 7 | -1 ± 15 |
| folk | D | 0.163 ± 0.007 | +5 ± 10 | -155 ± 29 |
| folk | R | 0.669 ± 0.021 | -8 ± 8 | -157 ± 14 |

- Of the 24 pairs of kinds at one table the bits put 12 in the order of the played evenings, a coin's toss; of the 15 pairs where the evenings are clear (2.5 errors), 7. Correlation inside a table 0.19.
- The one-bet game puts 20 of 24 and **14 of 15** in the right order, correlation 0.74, in 2 to 5 minutes of one core a table (`ladder.py`, `bitsorder.py`).
- Credit: the project saw the paradox on 25 December and named the reason (`reading/DETAILS.md`: D has good bits and loses the most, in spots that hardly come up when the plain file plays). New is that a cheap ruler without
  dice shows it, and how little the bits say: at the amateurs the kind with the worst bits wins the most.
- Why it matters: every new model so far (W, P, `say`, the learned guesser, `shy`) was screened by bits first and then cost evenings. The learned guesser's "+0.011 bits and nothing won" (`answers/README.md`, -2.0 ± 1.4 at the exam's three) is what this table expects: **the rule, not an accident.** The bits count every action alike, the money hangs on his answers to the few bets that we would change.
  The page of the guesser ends with "whoever tries again should first measure the thing that pays, namely how much our choice of a bet loses for want of the right answer": that is this game.
- **Cheapest confirmation** (0 to 1 core hour): put the forms whose worth is known by played evenings through the one-bet game (`shy=`, `start=1`, `pull=1:2`, W, P, `by=mean`, `by=words`). *Accept* it as the first screen if at least 8 of
  10 pairs that evenings separate by 2.5 errors come out in the same order; *reject* if 6 or fewer.

## 2. What the notes learn, and why 300 hands teach so little

**Demonstrated** (lab, my evenings; `calib.py`, `hands.py`, `frontier.py`, `sets.py`).

Giving up when somebody has bet, after the flop, foretold (average of the four kinds) and true:

| | After 0 hands | 30 | 100 | 300 | True | Still wrong after 300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| formula (672 decisions) | .507 | .559 | .571 | .585 | .682 | +0.097 ± 0.019 |
| amateur (1,149) | .479 | .518 | .531 | .538 | .574 | +0.036 ± 0.017 |
| learned (658) | .466 | .504 | .514 | .518 | .538 | +0.020 ± 0.016 |
| folk (2,538) | .467 | .491 | .490 | .496 | .512 | +0.016 ± 0.009 |

- Before the flop the notes work: at the start the fold forecast is 0.05 (folk) to 0.13 (amateur) off, after 300 hands 0.013 or less at formula, learned and folk, 0.032 at the amateurs.
- After the flop they turn the wrong knob. A correction makes the worst hands fold first (`fitted.rs`, `moved`: `by + |by| z`). At `formula`, facing a flop bet, the forecast for the worse half of hands goes from right (.666, true .663) to
  wrong (.779), and for the hands from the 85th to the 95th of 100 it hardly moves (.128 to .154, true .679). The project knows the cause ("The missing word is how much a player looks at the cards at all", `rest/README.md:246`); new is that
  the learning makes it worse for the hands that were right.
- The raise in front of a bet is the same story: at `formula` foretold .084, after 300 hands .069, true .011.
- In the one-bet game all 300 hands of notes are worth: folk +6.6 ± 1.9, amateur +13.1 ± 5.1, formula +3.5 ± 3.8, learned +2.3 ± 2.1, out of 69 to 139 that a perfect reader wins. Nearly everything the council wins it knows before it
  has seen a hand: the library, not the notes, does the work. (The ladder says the same with a wide error: learning in one evening +2.8 ± 9.2, `rest/README.md`.)
- There isn't much to learn from: in 300 hands a player answers a bet after the flop about 34 times (formula), 57 (amateur), 33 (learned), 91 (folk), over three streets and all sizes, and when he folds nobody sees his cards.

(Before the flop, true less foretold folds after 0 and after 300 hands: formula +0.111 and -0.003, amateur +0.125 and +0.032, learned +0.088 and +0.013, folk -0.049 and -0.009.)

## 3. Two spots the notes never hear about: his answer to a raise, and how many are in

**Demonstrated** (lab, `where.py`, `crowd.py`, `crowdfix.py`; code read).

**a) When we raise his own bet.** True less foretold folds to the raises we could make, heads-up, no selection:

| | We bet, nobody has: after 0 hands, after 300 | We raise his bet: after 0 hands, after 300 |
| --- | --- | --- |
| formula | +0.179 ± 0.016, +0.112 ± 0.012 | +0.145 ± 0.038, **+0.142 ± 0.034** |
| amateur | +0.134 ± 0.011, +0.085 ± 0.006 | +0.053 ± 0.011, +0.049 ± 0.012 |
| learned | +0.067 ± 0.004, +0.022 ± 0.006 | +0.124 ± 0.004, **+0.142 ± 0.008** |
| folk | +0.018 ± 0.010, -0.013 ± 0.007 | +0.014 ± 0.009, +0.033 ± 0.009 |

`fitted.rs`, `questions`: one number a street for "stays in against a bet", whether he has bet himself or not. So 300 hands of notes don't bring his answer to a raise any nearer. R is worst (true .60 to .63 at formula and learned, R 0.29 to 0.30 too low).

**b) How many are in.** `Facts` (`spot.rs:36-46`), which is all that G and R get, holds no number of players; T (`learned.rs:148`) and D (`doubles.rs:661`) know it. Facing a bet after the flop with two or more others in, after 300 hands:
folk true .62, foretold +0.06 to +0.09 too low (G +0.10, R +0.16, T and D right); learned on the flop .81, +0.196 ± 0.045 too low (G +0.24, R +0.36). With one other in the average is right at both (-0.014 ± 0.012, -0.003 ± 0.017).
38 of 100 decisions after the flop come with two or more others in at the folk, 16 at learned. At formula and amateur, whose players don't look at the number either, there is no such gap. No page of the project mentions it (grep).
One shift each for G (+0.53 in log odds) and R (+0.94), learned on half the folk's and learned evenings, takes 0.084 ± 0.032 bits off there at learned and 0.014 ± 0.013 at the folk, and costs +0.007 ± 0.023 and +0.011 ± 0.012 at the other two.
What it is worth in chips is **not known**: my game only has pots with one opponent. *Cheapest test:* a 14th to 16th correction, "stays in against a bet with two or more others in", by street; about 1 core hour of the lab's bits and calibration, then 64 evenings each at learned and the folk (about 7 core hours at the pace of `fits/README.md:161`; by the 1.0 that
`rest/DARING.md` expects for three kinds at 48 evenings, the error of the two together would be near 1). *Accept* at +3 bb/100 with 2.5 errors at learned and folk together and no loss of 2 errors elsewhere; *reject* below +1.

## 4. What is missing: how often he answers, and with which hands he calls

**Demonstrated** (lab, after the flop, one opponent; `parts.py`). From today's average to somebody who knows the player by heart, bb/100:

| | Average wins | Gap to who knows him | of it: how often he folds, calls, raises | with which hands he calls | what he held before |
| --- | ---: | ---: | ---: | ---: | ---: |
| formula | +65.8 ± 11.2 | 72.9 ± 6.5 | 41.2 ± 4.3 | 30.3 ± 3.9 | 1.4 ± 1.7 |
| amateur | +38.5 ± 7.1 | 66.0 ± 7.1 | 39.6 ± 3.9 | 28.2 ± 5.4 | -1.8 ± 0.7 |
| learned | +104.4 ± 11.8 | 33.3 ± 2.6 | 24.7 ± 1.7 | 8.0 ± 1.1 | 0.6 ± 0.7 |
| folk | +46.5 ± 6.3 | 21.9 ± 2.1 | 10.0 ± 1.4 | 10.6 ± 1.9 | 1.3 ± 0.7 |

Reading his hand from what he did before is not the bottleneck; foretelling his answer to our bet is, and nearly half of that is which hands he keeps. That fits the project's own rows (`rest/WHO_GIVES_UP.md`: a call brings less than believed at all four).

**One more number a question doesn't help within an evening.** I gave the models the word the project built and paused (`tilt=`: how much a player looks at the cards), and two forms of my own (one strength slope or one price slope for the three streets after the flop).
12 evenings each, written down before: after 300 hands the engine's tilt brings -1.6 ± 3.1 at formula and +0.8 ± 1.8 at amateur, the strength slope +0.2 ± 3.2 and +0.9 ± 0.9, the price slope -2.1 ± 1.8 and +8.1 ± 2.5.
After **2,000** watched hands (4 evenings a table so far, so the errors are rough) today's corrections have learned nothing more than after 300 (+3.8 and -4.2), and the engine's tilt is +16.6 ± 4.0 and +7.9 ± 5.8 ahead of them. (Four evenings a table is all there is; more weren't played.)
(Learned players since then, 12 evenings: the engine's tilt +1.5 ± 1.6, strength +0.4 ± 0.6, price -3.7 ± 1.6. **The exam's three alike after one evening: tilt +0.2 ± 1.3, strength slope +0.5 ± 1.1, price slope +0.7 ± 1.2: by the line I wrote down before, dead within one evening.**
So the paused run `rest/tilt.sh` will show nothing in its one-evening arm; only its 2,000-hands arm is a question.)

## 5. The choice rule

**Demonstrated** (lab, one-bet game, `frontier.py`, `allowed.py`): the plain average of the four kinds is the right rule. At equal daring nothing that prices disagreement beats it: less half a spread between +2.3 ± 2.0 (amateur) and -5.1 ± 2.4 (learned), less a whole spread
or the least of the four down to -32 ± 5.5 (learned), the average divided by the spread -4 to -54. (The project's learned judges found the same with evenings: -5.4 ± 0.6, `judge/README.md`.)

What the bot's two bans cost there, with exact chances:

| | Everything allowed | No extra bluffs | Other sizes only if all four agree | Both, as the bot | Bluffs only if all agree, sizes too |
| --- | ---: | ---: | ---: | ---: | ---: |
| formula | +65.8 | -26.5 ± 3.5 | -4.1 ± 2.4 | **-30.7 ± 4.3** | -14.0 ± 3.4 |
| amateur | +38.5 | -9.7 ± 2.1 | -0.9 ± 3.3 | **-10.6 ± 4.6** | -2.7 ± 4.1 |
| learned | +104.4 | -7.1 ± 1.4 | -17.9 ± 2.9 | **-25.0 ± 3.0** | -21.7 ± 2.9 |
| folk | +46.5 | -2.5 ± 1.5 | -1.0 ± 1.3 | **-3.4 ± 1.9** | -0.2 ± 1.4 |

The project knows the price and pays it for safety against cheats (`worth_price/ALONE.md`: extra bluffs -1.5 ± 0.2 in its own form then). The two figures differ because an extra bluff brings little a time (believed +1.3 to +1.6 bb, true +0.5 to +3.7) and the bar of one
error of the dice stops most of them. So the bans will cost more, not less, the better the council counts: whoever takes away the dice (section 9) or the care should price the bans again. Whether a cheat can use agreed bluffs is the safety reviewer's question.

Daring: from 20 to 40 changed decisions of 100 the average still gains +16.5 at formula, +11.3 at learned, +7.1 at amateur, +2.5 at the folk. It is the order of the real file's result for `deals=2&margin=0.7` (+21.0, +11.3, +4.1, +2.9; `rest/MORE_DICE_REAL.md`), though two thirds of that came before
the flop, which my game doesn't see. *Hypothesis:* after the next exam's step little is left at the folk, some at formula.

## 6. When a player changes

**Demonstrated** (lab, `sets.py`), bits lost with the notes of 300 hands of somebody else of the same crowd who left unannounced, against a blank page:

| | 30 hands after the change | 100 hands after | The same with notes that fade by half in 100 hands | What fading costs when nobody changes |
| --- | ---: | ---: | --- | ---: |
| folk | **+0.095 ± 0.011** | **+0.032 ± 0.009** | +0.044 ± 0.010, -0.038 ± 0.008 | +0.003 ± 0.001 |
| formula | -0.065 ± 0.013 | -0.117 ± 0.011 | after 100: -0.167 ± 0.008 | +0.010 ± 0.002 |
| amateur | -0.049 ± 0.011 | -0.087 ± 0.010 | after 100: -0.131 ± 0.008 | +0.012 ± 0.001 |
| learned | -0.020 ± 0.010 | -0.032 ± 0.009 | after 100: -0.040 ± 0.009 | -0.000 ± 0.001 |

- **In bits** old notes are worse than none for more than 100 hands among copies of single real people, and better than none among the exam's three kinds, where the notes learn the crowd more than the person. **In money (section 10) neither carries over:** the folk lose little by them, and `formula`, where the bits like them best, is the one table where they hurt.
  My first reading of this table, "the exam can't show the harm", is taken back.
- Nothing in `notes.rs`, `fitted.rs`, `account.rs` forgets or looks for a change. The shelved model `engine/crates/oppmodel` had both (half-life, change detector; `docs/research/runs/phase10/f2/README.md`).
- Tested with played hands only on 23 and 24 December, with the timid council where all kinds had to agree (`council_full_size/RESULTS.md`; `experiments.md:11729`). No exam since has a player who changes; `lab.rs --table change:KIND` still stands.
- By the pages' own figures the gate stays open about 100 to 200 hands after a weak player turns strong (`alone/README.md`: log odds 14.5 to 56 after 200 to 300 hands, "a hand by the book brings them down by 0.2 to 0.4"). *Hypothesis:* my division, not played.
- *Cheapest test:* `lab.rs`, today's best bot's words, `change:folk` and `change:formula` turning into our own file after 150 hands, 64 evenings each, about 7 core hours by the cost in `fits/README.md`. *Accept* a fade or detector if the loss after the change is over 5 bb/100 with 2.5 errors;
  *leave it* if it is under 5 with an upper end of 10. After section 10 only the change to a strong player is worth these hours.

## 7. The lock against cheats shuts out the players no model is like, and nobody has priced it

**Demonstrated** from the project's pages: `alone/told_cheat/upper/README.md:36-43`. `fits=` closes the told door in 0 (formula), 3 (amateur), 2 (learned), **15 (folk) and 41 (gut)** of 100 hands in which the notes call the player unlike us at today's 10 + 0.2, and in 0, 11, 10, **27 and 50** at the 10 + 0.1 of the next
exam's candidate. `gut` is the one kind written blind, unlike our models on purpose. Line 88: "`gut` wasn't played here"; `fits/README.md` (256 evenings) doesn't name it, and neither the folk nor gut stands in `exam/pieces/PLAN.md`. At mixed tables the folk's gain falls from +14.8 to +8.5 at 0.2 and +4.8 at 0.1
(costs 10.0 ± 3.9), while the exam's three lose 0.1 ± 0.6. So the exam measures the lock only where it costs nothing, and the bot gives up most against the very players it was meant to generalize to.
**The same count also locks the plan for later moves** (`trust=10:0.2`; "the same count as in `fits=`", `exam/told/PLANNING.md:9`), and there the stake is large: without the lock the plan was worth **+62.5 ± 13.0 at five `gut`** and +26.2 ± 5.8 at five of the folk (`PLANNING.md:21`, real file, before the lock). With the lock no page prices it at `gut` (grep; `rest/PLANNING_FASTER.md:38`
played it there for two short evenings to compare bytes and time). *Hypothesis, my own sum:* if the hands it shuts are worth what the others are, 41 of 100 cost about 26 bb/100 of the 62.5, more if one unexplained player in the hand is enough to shut it (it is, `PLANNING.md:11`).
*Cheapest test:* 256 evenings of five `gut`, `fits=` and `trust=` together at no line, 10+0.2 and 10+0.1, about 14 core hours by the pace of `fits/README.md:161` (256 evenings, 3.5 hours, 4 cores). The error should be near 5 to 8 (13.0 for plan against no plan, where every hand can differ, in a run of 520 evenings over five kinds, so about 104 there); look at the errors alone after the first 64, as `fits/` did, and fix the number then. *The lock is too dear as it is* if it costs over 10 with
2.5 errors; *it may stay* if it costs under 5 with an upper end of 15. (My first proposal, 64 evenings with bars at 3 and 5, couldn't have decided anything.)
(Fairness: at tables of five weak ones the tighter lines of the told door cost the folk nothing, -0.08 ± 0.37 at 10 + 0.1, `fits/README.md`; there the old door is open anyway. The price of that door is paid where weak ones sit among strangers.)

## 8. How many models are there really?

**Demonstrated** (lab, `apart.py`, 28 evenings; two models count as one if they differ in fewer than 1, 2, 5 or 10 moves of 100):

| Facing a bet after the flop | 1 | 2 | 5 | 10 |
| --- | ---: | ---: | ---: | ---: |
| G (300) | 300 | 298 | 219 | 56 |
| T (16) | 7 | 6 | 3 | 2 |
| D (16) | 16 | 16 | 6 | 2 |
| R (200) | 13 | 6 | 2 | 2 |
| all 532 | 336 | 326 | 230 | 62 |

- R answers a bet after the flop in two ways, whatever its 200 numbers say: only `loves_pairs` enters (`amateur.rs:66-70`). T holds 7 players (the project knows, `drawn_types/README.md`).
- The four kinds stand 32 to 40 moves of 100 apart (T and D 16), the models inside T, D and R 7 to 10: the diversity is between the kinds, not inside them. So the votes are four, not 532.
- **More models of the same sort won't help, a kind that is right will.** At the folk any two or three kinds win +45 to +48, all four +46.5. At the amateurs the related kind R is worth 12 (+38.5 with it, +26.5 without).
- Unusual or weak: the project has looked at that well (`strong_stranger/README.md`, then `rise=`, then the lock), and I have nothing to add except section 7.
- Each crowd has another best kind by bits (folk and learned D, formula G, amateur G and R). The equal quarter loses 0.02 to 0.06 bits to the best fixed shares of each crowd and is never the worst: right for strangers.

## 9. What the dice cost (asked by the coordinator)

**Demonstrated** (lab, one-bet game, after the flop against one opponent; `dice.py`, `tables/dice.txt`; formula, amateur, learned 24 evenings each, folk 28; eight samples a decision). The sample draws a model and a hand from the notes' range, his answer from the
model's chances and the last cards, the same draws for all our moves. Exact and sampled pick are both priced by the player's own book. bb/100 that the exact sum wins more than the sample:

| Deals a kind, errors taken off | The exam's three, **as our bot** (no extra bluffs, another size only if all four kinds agree) | flop, turn, river | Folk, as our bot | The exam's three, everything allowed | Folk, everything allowed |
| --- | ---: | --- | ---: | ---: | ---: |
| 72, margin 1 | +9.0 ± 1.6 | +5.4, +2.7, +1.0 | +4.7 ± 1.9 | +3.9 ± 1.0 | -2.5 ± 1.1 |
| 72, margin 0.7 | +7.2 ± 1.3 | +4.5, +1.8, +0.8 | +4.2 ± 1.6 | +3.5 ± 0.9 | -1.4 ± 0.8 |
| 144, margin 1 | +6.3 ± 1.4 | +4.0, +1.5, +0.7 | +2.6 ± 1.6 | +2.6 ± 1.0 | -2.4 ± 0.9 |
| **the engine's two looks today: 24, then 72, margin 1** | **+8.4 ± 1.4** | +5.0, +2.3, +1.1 | +3.5 ± 1.7 | +3.2 ± 0.9 | -2.3 ± 1.0 |
| **the next exam's: twice that, margin 0.7** | **+4.9 ± 1.2** | +3.1, +1.4, +0.4 | +0.6 ± 1.1 | +1.7 ± 0.9 | -2.3 ± 0.8 |
| 24, then 72, margin 0 | +3.9 ± 0.9 | +2.1, +0.9, +0.9 | +2.5 ± 1.0 | +2.4 ± 0.8 | +1.4 ± 0.8 |
| 768, margin 0 (check: must be near 0) | +0.5 ± 0.5 | | -0.7 ± 0.6 | +0.4 ± 0.4 | -0.4 ± 0.6 |

By table, today's two looks as our bot: learned +17.6 ± 3.1, formula +6.5 ± 2.6, amateur +1.1 ± 1.5. `gut` has no open book, so its true value can't be had, and nobody opened it. What the council itself *believes* it gives away there
to the dice: 9.3 ± 1.6 today, 5.2 ± 0.9 in the next exam's form (as our bot). A believed figure can't be held beside the true ones. (My first reading printed "true" figures for `gut`: they came from a placeholder in that column, "he always folds". They mean nothing, were thrown away and stand nowhere here.)

What it says:

1. **Yes, the dice cost something, and mostly through one word:** `sizes=agree` asks each kind by its own 96 deals and takes each kind's own error off, so luck has four chances to stop a good move (moves otherwise in 32 of 100 decisions at learned, 43 with the exact sum). With everything allowed the dice cost less than half of that.
2. **Half of the cost is the margin, not the luck.** The same 96 deals without a margin are only 3.9 behind. At the folk the margin even helps when everything is allowed: it keeps wrong models from their boldest moves.
3. **The river, where the sum could be exact, is worth the least** (+1.1 of 8.4 today, +0.4 of 4.9 after the next step). Six tenths lie on the flop, where the sum is only right "as if this were the last bet".
4. **The scale is believable.** From today's sample to the next exam's the game gives 3.5; the real file gave 4.5 after the flop at the same three kinds (1.55 + 1.50 + 1.40, `rest/more_dice_real/reading.txt`), with several opponents and later betting in.
5. It is cheap: 5 to 8 ms a decision for all 48 models and all moves, where the bot takes about 200 ms.

Why the plain form can't work: the plan for later moves is worth far more than the dice cost (without it -31.6 ± 1.4 on the real file), and a one-bet sum has no plan. **What could work (*hypothesis*): keep the play-outs and subtract their luck.** For every deal the engine already has his hand, his answer and the last cards; take the
one-bet result of that same deal off the play-out's chips and put the exact one-bet sum back on (a control variate). The answer stays right on average whatever the later streets do, and the noise falls by whatever the two have in common. No page tried it (grep for exact, dice, draws, variance in `runs/council`; `MORE_DICE.md` only compares
more dice with less care).
*Cheapest test* (a change in one crate, then about 2 core hours): on 500 spots of the lab play 96 and 2,000 deals with and without the subtraction. *Go on* if the error of a gain falls by 30% or more (as much as twice the deals); then the ruler of `rest/`, 48 rounds. *Drop it* under 15%.
Two warnings: it makes the council bolder (less error is less margin), so the attackers have to be read, and with less noise the ban on bluffs costs more (section 5).

### 9b. One word gets half of it back, and a forecast for the running test (written 23:08 UTC, before anybody read `rest/daring`)

`fixed.rs:931`: where all four kinds must agree about a size, each kind's own error is taken off its own mean, and the worst of the four counts, also when the moves are compared afterwards (`least`, line 979). The same `margin=` serves there and in the average (line 944). **Demonstrated** (lab, the
same game and evenings, paired, as our bot, `agreed.py`, `tables/agreed.txt`): with nothing taken off **only there**,

| | Exam's three | flop, turn, river | formula | amateur | learned | folk |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| today (24 then 96 deals, margin 1) | **+4.5 ± 0.6** | +2.4, +1.4, +0.7 | +2.8 ± 1.1 | +0.9 ± 0.6 | +10.0 ± 1.2 | +2.7 ± 0.6 |
| the next exam's form (48 then 192, 0.7) | **+2.6 ± 0.5** | +1.3, +0.9, +0.4 | +1.3 ± 0.9 | +0.2 ± 0.3 | +6.3 ± 1.1 | +1.2 ± 0.4 |
| *beside it: the next exam's whole step over today* | +3.5 ± 0.5 | +1.9, +0.9, +0.7 | +2.3 ± 0.9 | +0.8 ± 0.7 | +7.3 ± 1.0 | +2.9 ± 0.7 |

It costs no time, unlike twice the deals. No page tried it: `margin=` was only ever moved for both places at once (`room/PLAN.md:17-20`, `bold/README.md:22`, `rest/DARING.md`). The idea came from these very evenings, so I repeated it on unused ones
(24 for each of the exam's three kinds and 28 of the folk, sessions 700,800 to 701,127; rule written at 23:06 UTC, before the first of them: on top of the next exam's form at least +1.5 with 2.5 errors at the exam's three and not behind at the folk).
**It holds** (`repeat.py`, `tables/repeat.txt`, read once at 23:20 UTC): **+2.0 ± 0.3** on top of the next exam's form (flop +1.0, turn +0.7, river +0.4; formula +1.4 ± 0.6, amateur +0.1 ± 0.2, learned +4.6 ± 0.7), folk +1.8 ± 0.5; on top of today's form +3.9 ± 0.6, folk +4.0 ± 0.6. All evenings together +2.3 ± 0.3 and +4.2 ± 0.4.
Most of it is won at `learned`, nothing at `amateur`. **Its price is safety:** another size is the cheat's favourite move (`worth_price/ALONE.md`: 7.2 ± 2.5 with agreement, 15.8 ± 3.8 without). An easier agreement lies between the two, so fcpa6 and the told cheat have to be read before it goes anywhere.

**Forecast for `rest/DARING.md`** (whose rows I haven't looked at), after the flop, against one opponent, less both together, the exam's three alike and the folk:

| Form | Exam's three | Folk |
| --- | ---: | ---: |
| `deals=2&margin=0.5` | +0.5 ± 0.2 | +0.1 ± 0.2 |
| `deals=2&margin=0.35` | +1.1 ± 0.3 | +0.1 ± 0.4 |
| `margin=0.5`, usual dice | -1.2 ± 0.4 | -1.9 ± 0.5 |
| `margin=0.35`, usual dice | -0.7 ± 0.3 | -2.0 ± 0.5 |

(On the unused evenings, beside the rule: +0.5 ± 0.2, +1.1 ± 0.3, -1.2 ± 0.5, -1.0 ± 0.5, folk +0.2, +0.3, -2.3, -2.1: the same picture.) So nothing after the flop will carry any of the four over its bar of 2, and the usual dice can't stand in for twice the dice there. (What they do before the flop my game doesn't see; two thirds of the last step's gain came from there.) It is also the cleanest check of the game itself: *it holds* if the order of the four forms after the
flop comes out as here and none differs by more than 2.5 joint errors.

## 10. A change of person, priced in the one-bet game

**Demonstrated** (lab, `change.py`, `tables/change.txt`; 23 changes at each of the exam's three tables, 27 at the folk's; all five seats change at once to other people of the same crowd, and nobody says so). bb/100 against the same council with a blank page:

| | Old notes go on: 30 hands after | 100 hands after | Old hands fade by half in 100: 30 hands after | 100 hands after |
| --- | ---: | ---: | ---: | ---: |
| formula | **-13.7 ± 4.4** | **-10.4 ± 3.6** | -7.2 ± 3.6 | -9.3 ± 3.5 |
| amateur | +1.0 ± 4.8 | -0.6 ± 4.3 | +3.6 ± 2.8 | +2.0 ± 3.0 |
| learned | +2.7 ± 1.9 | +0.3 ± 1.7 | +3.1 ± 2.1 | +2.9 ± 1.4 |
| folk | -3.2 ± 1.8 | -0.9 ± 1.7 | +0.3 ± 1.8 | +1.3 ± 1.6 |
| **the four alike** | **-3.3 ± 1.8** | **-2.9 ± 1.5** | 0.0 ± 1.3 | -0.8 ± 1.3 |

- A change to another player of the same sort costs about 3 of the 60 that the council wins there, and even that isn't sure (1.8 and 1.9 errors). `formula` stands out by three errors, but it is one table of four, picked after seeing it.
- Fading beats going on by +3.2 ± 1.3 and +2.1 ± 1.0. That is a hint, no more, and its price when nobody changes is known in bits only (section 6). **No reason to build it now.**
- Once more the bits had the order wrong: they like the old notes best at `formula` (-0.117 ± 0.011 bits after 100 hands), where they cost the most.
- **Still open and the bigger risk:** a weak player who turns strong, or is replaced by one. Then the council itself is wrong, not its notes, and the gate stays open for perhaps 100 to 200 hands (section 6, *hypothesis*). My game can't price it, because strong files have no open book in it. The test in section 6 would, for about 7 core hours.

## 10b. Questions I did not start, with their price

- **A ceiling for a better library.** An adviser who has the open books of 40 or 200 *other* people of the same crowd, alike or weighed by exactly what the player did in 30, 100 and 300 hands, on the same decisions. It would say how much of the 22 to 73 bb/100 between today and a perfect reader is (a) not knowing the crowd, (b) not knowing the
  person, (c) not to be had in one evening, and so whether learning a crowd between evenings (`met=`) is worth building. The program (`--mode crowd` in `look11.bin`), its reader (`crowd_worth.py`) and the reading rule (`SHAPES_PLAN.txt`, 23:10 UTC) are ready; it was tried on two evenings for its own correctness only (same decisions, same open
  books as my earlier rows to the last digit) and no figure was read. **Price: about 0.06 core hours for all four tables with 40 people, 0.3 with 200** (two seconds an evening in the try, with 40).
  **Read on 1 January 2027, 00:09 UTC, once, all four tables, forty people (the manager ran it; `tables/crowd_worth.txt`).** bb/100 in the one-bet game:

  | | The gap after 300 hands | (a) the crowd alone over today's | (b) the person in 300 hands on top | (c) never in 300 hands |
  | --- | ---: | ---: | ---: | ---: |
  | folk | 21.9 ± 2.1 | +13.1 ± 2.0 | +1.2 ± 1.4 | 7.7 ± 1.2 |
  | amateur | 66.0 ± 7.1 | +21.8 ± 5.8 | -20.1 ± 5.5 | 64.3 ± 5.6 |
  | formula | 72.9 ± 6.5 | +35.8 ± 7.7 | +2.4 ± 8.2 | 34.8 ± 9.0 |
  | learned | 33.3 ± 2.6 | +32.0 ± 2.6 | +0.7 ± 0.3 | 0.6 ± 0.2 |
  | **the four alike** | **48.5 ± 2.5** | **+25.7 ± 2.5** | **-4.0 ± 2.5** | **26.8 ± 2.7** |

  By the rule (a) is over half of the gap: the library is the bottleneck. (c) is over half too, because (b) is nothing or less: who can't tell people apart by their exact moves in 300 hands shouldn't try harder in one evening. At the amateurs weighing by the exact moves even does harm (too sure too early). The roof is made of open books; what can be had from watching earlier evenings is the next question.
- **A slope shared by the whole table** (`--mode table`): can five weak players together teach the "looks at the cards" number that one of them can't? 0.2 core hours. My guess is no at the folk (section 13: sharing costs there).
- **Weighing his answer by its chances instead of rolling it** (`--mode dice1`): how much of the dice's cost goes with that alone; 0.2 core hours in the game, then a change of the play-outs' first step in the engine.
- **The game's own check** on forms whose played evenings are known (section 1): up to 1 core hour.

## 11. What it throws away

- **Bet sizes.** `spot.rs:14-32`: a raise is a raise, "whatever the size"; others' sizes are never evidence. **Demonstrated** at the folk (40 evenings, 14,400 hands, `read_sizes.py`): after the flop the move tells 0.253 ± 0.012 bits about the hand, its size another 0.060 ± 0.004 (river 0.089). For somebody who knows the
  person by heart, hearing the size is worth **+0.90 ± 0.19 bb/100** in calls and folds against the last opponent. Small and real; the exam's three kinds choose sizes without looking at their cards (`simbots.rs:279-282`, `exam/src/amateur.rs:138`, `exam/src/people.rs:145-161`), so no exam can show it. Not now.
- **Showdowns** teach nearly nothing: if nobody ever showed a hand the folk's forecasts would lose +0.0004 ± 0.0014 bits after 100 hands and +0.0045 ± 0.0013 after 300. The 13 corrections have no number that a shown hand could move (section 2).
- **Hands thrown away at showdown** count like a fold (`fitted.rs:520-560`). In the exam all cards are turned up (`arena/src/player.rs:354-360`). With losers throwing theirs away the loss is +0.0000 ± 0.0012 and +0.0028 ± 0.0014 bits: harmless.

## 12. Code: no bug with a wrong result; four things to know

I read `agent.rs`, `notes.rs`, `account.rs`, `fixed.rs`, `surprise.rs`, `fitted.rs`, `models.rs`, `learned.rs`, `deals.rs`, `rule.rs`, `spot.rs` and what they call. No concrete input gives an outcome that the code doesn't intend. Limits that a page should name:

1. `learned.rs:86-92`: T's price bins after the flop end at 0.32 of the pot after the call, a bet of 0.89 pots. A 0.9 pot bet and an all-in are one spot: at a pot of 25 blinds T folds .679 to both a 25 and a 91 blind raise.
2. `agent.rs:779-803`, `hands_at`: the hands given to the river solve (`search/src/council_river.rs:107-116`) come from the library's models without their corrections, though the council's own plan uses them with. The whole word is worth +0.41 ± 0.06, so little hangs on it.
3. The evenings that taught kind T a crowd (`met=`, `examples/room.rs`, `remembered`) had our **plain file** in our chair, one type, and T's coarse prices: the types never saw an answer to the big raises the council makes. So `met`'s +4.1 ± 2.6 isn't the last word about learning a crowd (*hypothesis*).
4. The likelihood of raising is worked out with the hands that stay in by the model without its correction (`fitted.rs`, `watch`). Not measured; its neighbour, narrowing hidden hands by the corrected models, changes the forecasts by -0.000 ± 0.001 bits.

## 13. Killed by my own checks (don't spend machines on them)

Counting hidden hands with corrected models (0.000 ± 0.001 bits). Letting the four others at the table count for a player (a quarter: +0.012 ± 0.004 worse after 30 hands, +0.023 ± 0.004 after 100, folk). Telling the notes that a hand thrown away had lost (-0.0002 ± 0.0007). Pricing the kinds' disagreement (section 5).
A tilt or slope learned in one evening (section 4).

## 14. Sound

Dealing all hands together with cards removed and no peeking; the likelihood of shown and hidden hands; the weights of models and kinds; the surprise worked out before the hand is added; the expected-bits sum of the lock; the plain average as rule; the average's fold forecast at every bet size at the folk
(within 0.04 without selection); preflop learning; the pages' habit of writing the rule before the figure. The project had already found by itself that good bits can lose chips, that the corrections can't say how much somebody looks at the cards, and that T is 7 players.

## 15. Housekeeping

- Nothing in `the repository` was changed by me. My program built beside it with `CARGO_TARGET_DIR=/root/pkg26-target` (one small crate, several times).
- One process of mine at a time, except that short readers of my rows ran beside the queue.
- **At 21:50:24 UTC the kernel killed `strong_map` (pid 20249, 6.9 GB), not mine, for lack of memory.** My two programs held 0.7 GB together then. Whoever owns that run should check its rows.

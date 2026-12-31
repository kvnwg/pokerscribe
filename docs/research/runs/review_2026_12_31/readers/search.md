> One of the five independent readers of the review of 31 December 2026 ([the report](../REPORT.md)). Left as the reader wrote it, but for notes about running programs on the reader's machine and for shorter paths. What the report takes from here was checked again; where the two differ, the report counts.

# Review "search": decision quality of the file, the thinking, and how they fit together

31 December 2026, checkout the repository at 026c798b7 (since 22:28 UTC 7cede2343, which only adds GO.md and the files of BRAKE.md). Read only; $0. bb/100, "±" is one standard error. "Lab" = small practice file, "real" = the 750 MB file `five` (or `big-tree` before it).
D = demonstrated (how is said), H = hypothesis, S = speculation. Paths are relative to the repository; `runs/` = docs/research/runs/.

What I ran myself: `stack_look` (already built) on real files; two builds (`truth` from the checkout as it stands, 57 s, 21:47 UTC; `truth_inside` from a patched copy in `inside/engine`, 4.6 minutes of one core: more than the "one crate" of COMMON.md if one counts what hangs on it);
pieces of `truth attack` on practice seed 1,322,283; a made-up river in Python. All `nice -n 19`, one at a time, under 10 minutes. Everything lies in this folder: `lines*`, `clean*`, `all*`, `brake/` (plan with times, rows, readers), `toy/`, `inside/` (the copy and `inside.patch`). The checkout is unchanged. Outside this folder two files changed, both in /root/pkg26-target/release/examples: `truth` is now the build from 026c798b7 (that of 30 December, 8,231,792 bytes, was written over and is gone; whoever needs it builds it again from its commit), and `truth_inside` is new.

## 1. The brake: what it costs, and that every newer part was only ever measured under it

`known=0.01` ("the brake") cuts, after a solve, every move that our file makes less than 1 time in 100 with the hand (over.rs:939-968, anchor.rs:182-207).

**What the pages already say**

- It wins against strangers and weak players because our guess of their hands is wrong: river +0.88 ± 0.10 at the outside bot, +2.08 ± 0.21 at our own stranger, +0.42 to +2.72 at weak kinds, -0.33 ± 0.30 among copies (runs/anchored/README.md).
- It is what opens our river to somebody who knows our play: he wins 22.6 ± 1.7 more from it than from the same search without it (real, `big-tree`, 407 rivers), 13.5 ± 2.4 of that comes back with `only=raises` (runs/anchored/README.md:335-345). Lab: 28 to 32 with it, 12 to 16 without
  (runs/safe_river/README.md:24, "What makes our river play easy to attack is known=0.01 itself").
- With a perfect guess the brake itself loses 1.41 ± 0.59, "so C has to be measured again whenever the guess is changed" (runs/anchored/README.md:357-360).

**What nobody did**

- Three parts were added to the solve since, and none of them was held against itself without the brake: more bet sizes, leaning, and the council's guess on the river (its gain was +0.41 without the brake and +0.13 ± 0.04 with it at the three old kinds, runs/council_guess/README.md:34; which bot is better isn't said there). `lean-known=` (a brake of its own for leaning solves, 0 = none) is built (over.rs:1069-1074) and appears in no script and no result:
  a grep over docs/ and engine/ finds the word lists, one unit test and pieces.py. runs/lean_on_several/README.md:142 says "the same brake" for every counted form.
- So the exam's two candidates carry it too.

**My look (D at practice size, 1,250 hands, 80 rivers, real `five` without its mend, five copies around, exact over all hands, plan and line written before)**

| bb/100 more than today's river | the enemy who knows everything wins | we win from the five copies |
| --- | ---: | ---: |
| lean 0.5 on `five`, with the brake (line B's river) | +1.8 ± 0.8 | +3.6 ± 0.9 |
| **lean 0.5 on `five`, `lean-known=0`** | **-15.2 ± 3.9** | +6.4 ± 1.5 |
| no leaning, no brake | -19.5 ± 4.2 | +0.1 ± 0.3 |
| lean 0.75 on `five`, `lean-known=0` | +3.1 ± 4.2 | +13.1 ± 2.3 |
| the plain file | +8.1 ± 3.3 | -1.7 ± 0.9 |

Without the brake against with it, both leaning 0.5: the enemy wins 17.0 ± 4.0 less (4.2 errors). My line was "5 less, 3 errors". Among copies we even win 2.8 ± 0.7 more without it.

**At a stranger** (`other`, a file with another tree and other cards, `five` leans on itself alone; 750 hands, 55 rivers, so only a hint for what is won):

| lean 0.5, less the same with the whole brake | the enemy | from the stranger |
| --- | ---: | ---: |
| no brake (`lean-known=0`) | -12.9 ± 2.8 | -2.9 ± 2.3 |
| brake on bets and raises alone (`only=raises`) | -9.8 ± 2.0 | +0.1 ± 0.5 |

The manager took this up at 22:28 UTC: runs/lean_on_several/BRAKE.md plays both on the real strangers, 60,000 hands. If `only=raises` wins there: it can't be asked for the leaning solves alone. With the council open the whole brake is worth 1.17 ± 0.09 more (runs/council_river/README.md:68), so a word `lean-only=raises` is missing (over.rs:1069-1074 knows a share of its own, no rule of its own).

**Why it matters**

- The enemy's price of leaning (+2.21 at 0.5, +11.20 at 0.75, runs/lean_on_several/README.md:44-66) was measured on top of the brake's hole, which is about ten times as large. "The share is 0.5 and not 0.75, because at 0.75 somebody who knows everything wins 11.2 bb/100 more on the river, at 0.5 only 2.2" (runs/exam/pieces/PLAN.md:9) holds only under the brake: here 0.75 without the brake is about as open as today's bot.
- The brake is probably a ceiling on whatever improves the solve, because it only lets through what the file does anyway. H: this is why three more bet sizes, +0.36 ± 0.05 on paper, came to -0.01 ± 0.06 in the bot (runs/exam/thinker/more_sizes/README.md, which names this rule among its three suspects and says nobody has measured which).

**What it can't say:** 80 rivers; copies, whose hands our guess gets right. The brake earns its keep among strangers and weak players. Whether leaning at 0.5 does that job there is the open question.

**The test that decides** is BRAKE.md's. Its rule fits; I would only add the way of section 1b.

## 1b. New: the brake inside the solve instead of after it

**The idea.** Today the solve doesn't know of the brake. It finds a balance in which, say, some hopeless hands call or raise now and then so that the others can fold; then those moves are cut out, and what is left no longer fits together. That is what the enemy lives from. If a hand's rare moves don't exist in the solve from the start (our seat alone; the other one stays free),
the rest of our play is worked out for their absence. Without leaning the solve then finds, by definition, the least open play among all that keep to these moves, for the hands we guess, and today's cut one is among those: it can't be more open than today's by more than the solve's own error, against somebody who holds the guessed hands. With leaning, or with other hands than guessed, that is no theorem but a matter of measuring; both are below.
Never tried: grep over the pages of anchored, strong_guess, safe_river, council_river and the engine. `anchor=` is something else: a price on leaving the file for both players, so it also believes that he stays near our file, and that is what lost at weak tables.

**A made-up river** (toy/toy.py: 80 hands, 16 decisions, books with 24 and 10 groups, his hands guessed wrongly, 4 x 30 rivers): the enemy's extra win from the cut goes down by 93, 93, 92 and 96% (4.04 of 4.35, 3.86 of 4.13, 4.50 of 4.88, 6.31 of 6.55% of the pot); from the stranger the inside form wins -0.08 ± 0.02, +0.02 ± 0.05, -0.04 ± 0.04, -0.08 ± 0.07 against the cut one. That is -0.045 ± 0.024 in the mean, a hint of a small price: by our rivers (6.9 in 100 hands, 17.8 blinds) about 0.06 bb/100.
It shows the mechanism, not the size: its books are better than ours.

**The real file** (D at practice size; `inside=yes` in my copy, river only; rows brake/i1.jsonl; five copies around, 1,750 hands, 128 rivers; my line was "5 less, 3 errors"):

| bb/100 | the enemy who knows everything | what we win from the copies |
| --- | ---: | ---: |
| today's river, brake inside less brake after | **-12.7 ± 2.5** | -0.9 ± 0.3 |
| lean 0.5, brake inside less brake after | **-13.8 ± 2.8** | **-0.03 ± 0.19** |

On the 80 rivers that both runs share, no brake at all gives -19.5 (lean: -17.0), the brake inside -13.1 (lean: -12.7): two thirds to three quarters of the hole, not nine tenths as in the toy. For the ways that both runs have, the enemy's win agrees to the last digit, and what we win by 0.03 bb on a river at most (the count leaves very rare lines to the file, and which lines those are hangs on the ways played together: search/src/quality/rest.rs, `share < self.rest.rare`).

**At a stranger** (`other`, the same 750 hands and 55 rivers as in section 1; line written before: j not 2 errors behind a, the enemy at least 5 less; rows brake/oi1.jsonl, sums by brake/pairs.py):

| bb/100 | the enemy who knows everything | from the stranger |
| --- | ---: | ---: |
| today's river, brake inside less brake after | **-12.5 ± 2.1** | +0.8 ± 1.2 |
| lean 0.5, brake inside less brake after | **-12.8 ± 2.3** | +0.4 ± 1.0 |
| lean 0.5, brake inside less no brake | +0.1 ± 1.3 | +3.3 ± 2.9 |
| lean 0.5, brake inside less brake on bets and raises alone | -3.0 ± 1.1 | +0.3 ± 0.9 |

So here it closes as much of the hole as taking the brake off, and what is won stays. 55 rivers: it says that nothing speaks against it, not that it wins.

**Where it stands.** The manager built it anew with tests (`inside=river`) and wrote the counted test, runs/lean_on_several/INSIDE.md: the same 60,000 hands as BRAKE.md, about 24 core hours, the same lines. I read that code (anchor.rs, over.rs `barred`, solve.rs, subgame cfr.rs, exploit.rs, game.rs), brake.sh and brake_read.py:
it bars exactly what `known_as` would cut, leaves frozen decisions alone, keeps such solves out of the shared cache, measures the stop over the moves that are left, and also mends a hole of mine (a hand that never got to a decision played by regrets that knew nothing of the bar). The names of the ways and the reader's order agree. I found no fault.
**One sentence of mine there is too strong:** "Why it can't be more open than today's way" holds for way i alone (no leaning, the hands as guessed). A leaning solve (g, h) looks for what is best against somebody who follows the files half of the time, not for the least open play. For those two it is measured, not proven.
Next, if it passes: the three weak kinds with the council open. H: it holds there, because it keeps every ban of today's brake, which `lean-known=0` and `only=raises` don't. On the flop and the turn `flop.rs` needs the same mask.

## 2. The best form of leaning: one coin, not a coin at every decision

As built, he follows the files by a coin at every decision (data-biased form, 2009; the page says why: "The solver had it already", runs/lean_on_several/README.md:144). That form was made for models with little data at some spots. We know our files exactly. For that case the first form (2007) is the efficient one: one coin at the start, he is one of the files for the whole round or he is free.
Its answer maximises p x (win from the files) + (1-p) x (win from the worst opponent), so no other play wins more from the files at the same price to that worst opponent. The coin at every decision has no such property. A second gain: the "file" half could go on as a file behind the flop's and the turn's ends too, since the leaf tables already hold that version.
**In the made-up river the gain is small** (D there, H for us): lean 0.5 without the brake, at the same price to an enemy who comes with the hands we guess, four sets of 30 rivers, % of the pot: one coin wins +0.05, +0.03, +0.06, +0.01 more of 0.22, 0.19, 0.22, 0.31 from our own file (16% more) and +0.05, +0.02, +0.03, +0.01 more of 0.34, 0.20, 0.31, 0.26 from a stranger (10% more; each ± 0.01 to 0.03). So: right in theory, worth perhaps a tenth of what leaning wins. Not before the brake is settled, and not instead of weighing the files by likelihood (WHOM.md).

## 3. Leaning as built: right, with one fault

**Theory.** It is the data-biased form of the restricted Nash answer (Johanson and Bowling 2009): at every decision the other one follows the files with chance p, else he answers as is worst for us. That approximates "mostly one of our kind, but maybe not", and p is the dial. Right for what it wants.
**Build.** lean.rs `rows()` gives, by node and hand, the exact play of "one of the files, he doesn't say which"; the solve has 20% any-hand doubt inside the other half; its rows are checked against a by-hand version in tests/lean.rs. Our earlier leaning solves are the ones our own hands are read by (`Own`). Solve cache: leaning solves aren't shared and need not be.

**Fault (D): a file that has lost the hand counts as somebody who checks or calls with everything.** Only our own file is asked whether it can follow (`over.rs:542-544, 572-575`). In `lean.rs:106-115` another file stays in if its hands add up to more than nothing, and at `lean.rs:149` `rows_as_read` then gets
`passive_only` (blueprint/src/table_play.rs:1220, 1374, 1485): check or call 100%, on every later decision of the round, with weight 0.5/5 = 10%.
- Concrete input (100 blinds each; `lines.txt`, line A3, `100 | r2.5 c f f f c x r4 r12 f c x r16`): UTG opens to 2.5, HJ and BB call; flop Kc 8d 3s: BB checks, UTG bets 4, HJ raises to 12, BB folds, UTG calls; turn 5c: UTG checks, HJ bets 16, UTG to act. `other` reads the raise to 12 as all in,
  because in its tree (`third`) a raise over a bet in a pot of three can only be all in, and is lost from there on. `five`, `near`, `elder`, `coarse` follow.
  With 7h6h `five` folds 100%, `near` 71%, `elder` 96%, `other` "calls 100%" (moves_try.txt).
- How often (40,000 hands of `five`, one seat betting at random; the hands in which that seat folded at once or never moved): `other` is lost at 0.3% of the turns (0.9% of their pots) and 0.6% of the rivers (3.5% of their pots); the other three never. With the random bettor in: 2.5% and 4.0%.
- So it is small, and it touches line A, not line B. One line mends it: leave a file out at a decision where `decision_point` is `None`. A second, softer one of the same kind: `other` reads any limp but the small blind's as an open to 3 (its tree has no other), so in limped pots its hands are those of an opener (line B in `lines.txt`: it bets 99% where the others check 20 to 45%).

**Is the measured win likely to hold?** (H)
- For: on the river it is an exact figure over whole rivers, twice, on fresh hands; at the only stranger that isn't ours `five` alone wins about as much as all files (+0.97 ± 0.11 against +1.04); it wins at `small`, where every other form close to our book lost.
- Against: (a) the ± knows luck only. Three strangers, two of them ours, chose the idea, the share and the files (OWN_LEAN.md says so too). Counting tables instead of hands, +1.20, +1.12, +2.18 is 1.50 ± 0.34, not ± 0.09. (b) **All three play a plain file. Nobody has asked a stranger who thinks**, and the strong players we care about do.
  The panel's and the exam's fourth table thinks, but it is ours: its file is the one we lean on. Test: `truth attack` with `strong:over:streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2@blueprint:SECOND` in the place of `strong:blueprint:SECOND` (over.rs:1448 answers for a range, so the name should be taken as it is; not tried), same hands both ways, 20,000 hands, about 3 to 5 core hours.
  Accept: lean 0.5 still 2 errors ahead of today's thinking. If it is level or behind, the page has to say "against files that don't think".
- The enemy on the turn isn't measured, turn and river were never played together outside tonight's panel, and the flop's prices don't lean (lean.rs:23-24).

## 4. Where the remaining mistakes against strong players sit, by what is measured

| Part | What a page or row says it could give back at most | Source |
| --- | --- | --- |
| **1. What we believe they hold and do, pots of two after the flop** | told the outside bot's true chances the search wins 5.68 ± 0.89 more (flop 1.07, turn 2.53, river 2.08; real `big-tree`). Lab: somebody who knew the strangers by heart 68.5 ± 2.3 (flop 13.7, turn 21.7, river 33.0). Leaning takes 1.5 on the river, about 0.5 on the turn | runs/search_road/README.md:60-72; runs/strong_map/README.md; OWN_LEAN.md |
| **2. Before the flop** | knower +9.0 ± 0.4 (lab). The outside bot led `big-tree` by 1.23 ± 0.10, 73% of it before the flop, by sizes ours didn't know; `five` was trained with more and is +1.56 ± 0.13 over `big-tree`. Search there won nothing in the lab (-0.08 ± 0.06) and meets 7% of such spots | runs/strong_map/README.md; runs/preflop_search/README.md |
| **3. Three or more in** | knower +6.6 ± 0.5 to +6.8 ± 0.5 (lab); thinking won +0.31 ± 0.04 of it (real), whole bot not shown | runs/strong_map/README.md; runs/three_in/README.md |
| **4. The depth limit and its prices** | a perfect opponent takes 2.25% of a flop pot from today's setting, 1.74% from one 2.7 times as slow; the assumption about how both go on costs about 1.1 ± 0.2% (small solved game). Turn: 1.1 ± 0.2% with the shortcut, 0.6% solved to its end, 8.9 ± 1.5% the file. In bb/100 only one weak hint: 2.19 ± 1.29 less for the shortcut, 1,000 hands, never repeated | runs/search_road/README.md:72, 95-113; REVIEW_1.md:16 |
| **5. Bet sizes** | +0.36 ± 0.05 on paper, -0.01 ± 0.06 in the bot | runs/exam/thinker/more_sizes |
| **6. Card groups and practice** | with the thinking on nothing is left: a file four times as practised with finer cards is +1.25 ± 0.12 alone, -0.01 ± 0.19 with the thinking | CLAUDE.md, 29 Dec; runs/exam/thinker/RESULTS_FOUR.md |
| **7. Rounds of the solve** | my own sum: 899 rivers of two in 4,346 hands at a table of `five`, so 6.9 in 100 hands for one seat, mean pot 17.8 blinds; stopped at 0.5% of the pot a perfect opponent takes at most 6.9 x 17.8 x 0.005 = 0.6 bb/100, a real one less | `clean.txt` here |

The figures of the knower and of a perfect opponent are ceilings, not promises.

## 5. Is the search sound?

- **Ranges.** Others: every move so far read by our own file, then 20% any hand mixed in at each round's start (over.rs:754-833). Ourselves: by our own solves in the rounds we solved, by the file before. Folded players' cards are ignored (as Pluribus does; documented).
- **After the leaf.** Both go on as our file, the other one free to choose among it and three leanings (fold, call, raise), so he isn't fixed. Real chips are used after sizes the file doesn't know.
- **Safe?** No, and nobody says so: it is unsafe re-solving. The one safeguard that is built (`safe=`) was tested, wins no more than 5% doubt does, and is off (runs/safe_river/README.md:5-24).
- **One solve for our whole range,** our own cards only pick the row at the end. Only the adviser's step looks at our own hand, on purpose. I found nothing conditioned on our card by mistake; card removal between the two hands is exact.
- **Chips.** Uncalled chips go back, unequal stacks of two are paid right. In a searched round no side pot can arise: two are left, folded chips never exceed the matched level. Rake off.

## 6. Parts against each other

1. **Brake beside leaning, more sizes, the council's guess:** section 1.
2. **The council's own moves aren't in the thinking's picture of us (D by reading).** `both` plays the council's move where it differs, but `ranges()` reads our earlier moves by our solve or our file (over.rs:754-790). A hand that the file never plays so weighs nothing, isn't in the solve, and the file plays the rest of the round (`plan_probs` finds no row).
   A council bet of a size the solve lacks turns the thinking off for that street (over.rs, "short"; known, runs/search_speed). How often this happens under the braver council of today isn't counted. Count: one line of logging over 2,000 hands at five `formula` (about 3 core hours). Worth mending only if more than 1 in 20 of our rivers of two with the council open is played so.
3. **Rounds that begin with three and become two** are left to the file. H: small, not counted.
4. **Never together:** leaning with `lean-known`; leaning with `posterior@river` in one hand (they take turns by design: where the helper knows, nobody leans); leaning with other or unequal stacks; mixed stacks with the thinking (the shelf's +1.31 ± 0.32 is without it, runs/stack_sizes/README.md).

## 7. Stacks

- Where a stack isn't the file's, the file is read as if it were, real chips count in solves and leaves, and the brake rests where the file is lost. Tested at 50, 75, 150, 200 and mixed (lab).
- With the thinking on, among strangers: 50 blinds 3.58 ± 0.84 lost to a book of its own, 200 blinds 5.76 ± 2.27, 75 blinds 0.7 ± 0.5, 150 blinds 0.5 ± 0.7.
- The free 50 book was refused today: -3.06 ± 0.96 in two counts at five `formula` (runs/stack_sizes/exam_50/LOOK.md, WHY.md), though ahead among strangers (+1.53 ± 0.56). S: the pattern that leaning uses would fit: that book only while the council is shut (`when=shut`). WHY.md:73 comes near it ("the old book's play before the flop would be right at most where the council knows that the others are weak"). The shelf has no such word yet.
- Leaning was only ever counted at 100 blinds, and so will the exam of the pieces be.

## 8. Computing time

- The hot path is the play-out of the leaves, `live.rs` `Rest::table` with `piece_by_eight` (69% of all thinking time before the speed-up, runs/search_speed/README.md); trees, reading and rivers under 1%. The speed-up of 4.5 times with 0 of 1,760 decisions changed is real work well done.
- Left without changing an answer: when a round is solved again after a strange bet, all leaf tables are made anew (solve.rs:1413, live.rs:287-331), though the ends that were there before are the same states. They can't simply be kept: the draw of partners hangs on the end's number (`i as u64`, live.rs:324), so a kept table would be another draw. Drawing by the end's betting instead of its number
  would make them the same once and for ever. It only pays when somebody raises us with a strange size in a round that we have solved, which is rare. Not worth a session now.
- In the tests, not the bot: each `over:` name of one program loads the mend again and solves again what differs only in the cut after the solve. Forms with and without the brake could share one solve.

## 9. What I looked at and found right

Reading of strange bets and all-ins in the searched rounds; freezing of our own earlier moves when a round is solved again; the restricted solve (value of the restricted player is that of what he really does); the mend read by a reader that knows it; leaf prices with real chips; the solve cache's key; `unless=lost`; the enemy's program (his answer is exact on the solve's tree, and it includes what is cut after the solve).

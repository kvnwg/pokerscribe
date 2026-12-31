# The false draws: G, R and our own play-outs see a strong draw where there is none

**Status, 30 December 2026, 13:50 UTC: answered. The mistake was real, and mending it isn't worth taking by the rules: B with the word wins +0.80 ± 0.69 bb/100 more than B at the exam's three weak kinds, where +3 was asked. Nothing is lost anywhere. The word makes the picture truer (R folds 53 of 100 to a flop bet instead of 38, people 57 to 66), but the false draws are not the cause of the biggest gap at weak tables. `draws=real` stays off; step 3, the cheat, wasn't played.**

**Like you're five.** You have one heart in your hand and two hearts lie on the table. You would need the next two cards to be hearts too, so you nearly never get your five hearts. Our helper thinks "wow, nearly five hearts!" and believes that everybody with such a hand stays in. So it believes that nobody runs away when we bet, and it doesn't dare to chase people away. Real people do run away. We tell the helper what a real "nearly" is, and look whether it wins more.

## The mistake

`draw` in `engine/crates/council/src/cards.rs` (found by the audit of our code, 30 December) calls a hand a strong draw if there are four of a suit with a card of ours among them, **or three on the flop**. Its comment said "three with two of them ours", but its check asks for something that is always true, so a single card of ours is enough. Of 100 random hands on random flops 36 are called a strong draw, and 7 are one (`cards.rs`, `a_real_draw_is_four_to_a_flush_and_the_old_label_stays`).

Three parts of the council use the label for something that a hand with one heart doesn't have:

| Who | What it does with a "strong draw" |
| --- | --- |
| R, the amateurs | calls bets up to a price of its own (0.36 for some) |
| G, the invented players | worth 0.45 to 0.9 of the best hand |
| our own play-outs | our hand counts as at least 0.45, so we play on with it |

Two more kinds, T and D, use it as a mere name for a group of hands: their numbers were learned with it, so to them it is right as it is.

## The word

**`draws=real`** (`Trial::real_draws`): for G, R and the play-outs a strong draw is four to a flush with a card of theirs in it, or two ways to a straight. Three to a flush is nothing, or a gutshot if there is one way to a straight. T and D don't change by a bit. Off unless a name asks for it; without it every move is the old one, bit for bit: `engine/crates/council/tests/draws.rs`, and at `amateur` and at the folk the rows and the changed moves of the program before and after are the same files (B, A and today's council, 4 sessions of 100 hands a table and form, 295 changed moves; 12:28 UTC). It may sit in an exam (`tools/exam/make_config.py`).

## What is asked

1. **Is the picture truer?** In minutes, on this container (`folds.sh`): how often G and R fold to a bet on the flop and the turn, with the word and without, on the same spots and hands, beside what the exam's kinds and the folk's practice people really do and the recorded figures (`engine/crates/gut/README.md`: 56 of 100 on the flop, 46 on the turn). And how many bits a decision G, R and all four kinds together lose against the players themselves. 400 tables of 300 hands a crowd for the folds, 40 sessions a crowd for the bits (the notes after 30, 100 and 300 hands of an evening, then 60 hands foretold; the lab's file in our chair). Tried on 4 tables (12:40 UTC), counted on others.
2. **Does it win more?** `room`: our best bot's council B (`trim-rise-0.02`, `../alone/forms.txt`) with the word less B without it, on the same cards.
3. **What does a cheat get from it?** Prepared now, played when 2 says that the word is worth taking, or when the manager says so.

## 1: is the picture truer? (read once, 13:12 UTC; `picture/reading.txt`)

**Folds of 100 to a bet,** all prices, on the same spots and hands (400 tables of 300 hands a crowd). Recorded people fold 56 on the flop and 46 on the turn, loose ones 49 and 39.

| | Really | G | **G with the word** | R | **R with the word** | T | D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Flop: `formula` | 66 | 33 | **35** | 40 | **54** | 55 | 63 |
| `amateur` | 64 | 34 | **37** | 36 | **52** | 56 | 61 |
| `learned` | 60 | 37 | **41** | 38 | **53** | 57 | 63 |
| folk (practice people) | 57 | 38 | **42** | 37 | **53** | 60 | 68 |
| Turn: `formula` | 52 | 33 | 33 | 29 | 29 | 48 | 57 |
| `amateur` | 33 | 29 | 29 | 22 | 22 | 43 | 51 |
| `learned` | 50 | 32 | 32 | 25 | 25 | 45 | 54 |
| folk | 47 | 35 | 35 | 26 | 26 | 48 | 58 |

**Bits a decision lost against the player itself,** and what the word changes (below 0 is better), 40 evenings a crowd, notes after 30, 100 and 300 hands:

| All four kinds together | A move | With the cards, against a bet | By the pot |
| --- | ---: | ---: | ---: |
| `formula` | 0.090: +0.0012 ± 0.0005 | 0.483: **+0.0133 ± 0.0015** | 0.511: **+0.0210 ± 0.0054** |
| `amateur` | 0.070: **-0.0046 ± 0.0004** | 0.487: **-0.0169 ± 0.0014** | 0.411: **-0.0203 ± 0.0023** |
| `learned` | 0.032: -0.0006 ± 0.0004 | 0.148: **-0.0038 ± 0.0009** | 0.143: **-0.0084 ± 0.0025** |
| folk | 0.077: +0.0009 ± 0.0005 | 0.248: **-0.0071 ± 0.0012** | 0.195: **-0.0089 ± 0.0020** |

1. **The audit was right, and also about `formula`.** The picture gets truer at `amateur`, `learned` and the folk, and falser at `formula`, whose players make the same mistake.
2. **R was the one it hurt most.** On the flop the word closes about 15 of the 20 to 28 folds that R was short of. Against a bet with the cards known R alone loses 0.02 to 0.09 bits less at the three, and 0.03 more at `formula`.
3. **G hardly changes: 2 to 4 of the 19 to 33 folds that it is short of.** So the false draws aren't why the invented players never fold on the flop. That has another cause, which nobody has named.
4. **On the turn both kinds still fold far too little, and there are no false draws there** (four cards of a suit are needed on the turn anyway): R 25 where people fold 47 to 52, G about 33. T and D are much closer to the truth.
5. **It is small.** All four kinds together lose 3 to 6 of 100 parts less in what counts most, against a bet and by the pot. One figure goes the other way: over all moves, cards unknown, R by itself is worse at the folk (+0.0127 ± 0.0026 of 0.22).

**What is left of G's error, a guess from its code and not measured:** a G calls with every hand that beats a bar of its own, drawn from 0.2 to 0.85 of *all* hands (`Invented::call`), and about 0.75 times the price above a quarter comes on top. So a middling one calls a half-pot bet with the better half of all hands. But whoever sees a flop has thrown the worst hands away before, so far more than half of what he still holds is above that bar. A bar among the hands that people really bring to the flop would fold more on every street. The same holds for R on the turn: it calls with any pair up to a price of 0.22 or 0.34, and with top pair up to 0.40. Neither is mended by `draws=real`, and both would need a word and a plan of their own.

What this foretells for step 2, said before it is read: a gain at `amateur`, less at `learned` and the folk, and a loss at `formula`. Bits have been wrong about chips before.

## 2: the rules, written before its first hand

- **The figure:** bb/100, priced (every move that isn't the file's, played out 60 times against the very players at the table), B with the word less B, by session of 300 hands. Chips stand beside it. A table's error comes from its sessions; "the three" is the plain mean of `formula`, `amateur` and `learned`.
- **Worth taking,** if all of these hold:
  1. the three with five weak ones: at least **+3.0 and at least 2.5 errors above 0**;
  2. the folk (practice seeds): not behind by more than one error;
  3. five strong strangers, `small` and `second` together: not behind by more than one error;
  4. nowhere else (`gut`, two and three weak ones among strangers) behind by 2.5 errors.
- **Read once,** when all machines have said that they are done, whole blocks only, and only if each of the three has at least 96 sessions. `read.py` prints no figure before that (`--count` says how many there are). If the error of the three is above 1.2 and the figure can't pass or fail by it (between 0 and 2.5 errors, or below +3 with +3 inside one error), it is said as it is: not shown. More hands then need the manager's word, and the bar for the second and last reading is 2.8 errors.
- A win here is a win against weak players of ours. It adopts nothing: the exam does.

### `formula` stands apart (12:40 UTC, from the audit by way of the manager, before anything was read)

**The exam's `formula` players make the very same mistake.** Their rule (`draw` in `engine/crates/arena/src/simbots.rs`) gives a hand with a backdoor flush draw 0.45 too, on purpose, as the old simulator read its label. So at that table the wrong picture is right by accident, and the word may cost something. The exam's `amateur` and `learned` players ask for four to a flush (`draw` in `engine/crates/exam/src/spot.rs`), the folk are made of real people's moves, and nobody here has looked into `gut`.

- The bar on "the three" and all other rules stay as they are above.
- `read.py` shows `formula` by itself, and beside it the mean of the four others (`amateur`, `learned`, `gut`, `folk`). That mean decides nothing.
- **If `formula` falls and the others rise,** it means: the word makes the picture of people truer, and it loses the one table whose players share our mistake. A loss there says nothing about people, but the exam does ask `formula` for a third of its second question, so it costs a third of its size there. By the rules the word is then worth taking or not by "the three" alone, and the owner sees both figures side by side.
- If `formula` rises as well, the word is no trade at all. If the others don't rise, the truer picture isn't worth anything to the council, whatever `formula` does.

### The tables

On seven machines (`play.sh`): the lanes 1 to 3 begin again with machines 4 and 7, on later sessions. The miniature with the lab's files (all three lanes, 12:28 to 12:39 UTC, seed 1,321,498) played every kind of table and `read.py` read it.

| | Table | Seeds of the cards | Players |
| --- | --- | --- | --- |
| five weak | `formula`, `amateur`, `learned`, `gut`, `folk` | 1,321,465 to 1,321,469 | tuning seeds 1,316,671; folk 1,317,859 |
| two and three weak of five | the same five kinds, among `small` or `second` | 1,321,470 to 1,321,474 | the same |
| five strong | `small`, `second` | 1,321,475 and 1,321,476 | |

The other seeds: 1,321,461 and 1,321,462 the tests; 1,321,463 the old program beside the new one; 1,321,464 the bits; 1,321,480 the count of open hands (`count.sh`); 1,321,481 and 1,321,482 the cheat beside weak players, 1,321,483 and 1,321,484 among strangers (the hands in which he acts weak, then the strikes); 1,321,485 to 1,321,496 the same tables with the lab's files; 1,321,498 tries that nobody counts. The sealed people of the folk (1,317,861 to 1,317,880) are never played.

### The answer (read once, 13:49 UTC, all seven machines whole; `reading.txt`, rows in `rows/`)

208 blocks, 3,328 sessions of 300 hands on the real file `five`, no crash. bb/100, B with the word less B, on the same cards:

| | Sessions | The word, priced | In chips |
| --- | ---: | ---: | ---: |
| **The three, five weak ones** | 1,888 | **+0.80 ± 0.69** | +2.00 ± 0.98 |
| `formula` | 656 | -0.37 ± 1.30 | -0.05 ± 1.71 |
| `amateur` | 640 | +2.82 ± 1.27 | +5.13 ± 1.81 |
| `learned` | 592 | -0.04 ± 0.96 | +0.93 ± 1.54 |
| **The folk** (practice people) | 416 | **+2.78 ± 1.74** | +2.00 ± 2.63 |
| `gut` | 160 | +0.72 ± 4.44 | -12.89 ± 6.19 |
| Two and three weak ones among strangers | 480 | +0.83 ± 0.58 | +1.20 ± 0.93 |
| **Five strong strangers** | 384 | **-0.05 ± 0.08** | +0.01 ± 0.11 |
| Without `formula`: the four other kinds (decides nothing) | 1,808 | +1.57 ± 1.26 | -1.21 ± 1.78 |

| Rule | Holds |
| --- | --- |
| 1. The three: +3.0 and 2.5 errors above 0 | **No.** 1.2 errors above 0, and 3.2 errors below +3 |
| 2. The folk: not one error behind | Yes |
| 3. Five strong ones: not one error behind | Yes |
| 4. Nowhere else 2.5 errors behind | Yes |

1. **Not worth taking, and not for want of hands.** The error of the three is 0.69, so a gain of +3 would have shown.
2. **`formula` didn't fall.** What the audit feared, and the bits foretold, doesn't show at the table: -0.37 ± 1.30 (a loss of 2 or 3 can't be ruled out). So there is no trade to weigh between `formula` and the others.
3. **What looks like a gain stands where R's picture got better the most:** `amateur` (2.2 errors) and the folk (1.6 errors). Neither is shown by itself, and I looked at five kinds, so one at two errors is no surprise.
4. **`gut` in chips** is 2.1 errors behind, priced it is level. The rule reads the priced figure, and with 160 sessions either says little.
5. **What it means for the big gap.** The council with these players' *true* answers to a bet would win about 52 more by that page's test (`../rest/README.md`). Mending the draws brings about 1 of that. The gap is elsewhere: G folds hardly more than before, and both kinds fold far too little on the turn, where there never was a false draw (step 1, points 3 and 4).

**What this can't say:** whether the word would be worth more beside a mended G, or with another price. And the figures are those of the council on its file, without the thinking.

## 3: the cheat (`cheat.sh`, written 30 December, 12:45 UTC, before its first hand and before anything of step 2 was read)

**Not played: step 2 said no.** The kit is ready, should anybody want the word for another reason.

The question is the owner's: does a cheat get more once the council has the word? It is asked for **B**, our best bot's council, and for **`trim-rise-0.04-told`**, the form of the next exam (told that it sits alone, a line that rises twice as fast). The kit follows `../alone/told_cheat/` (on `claude/mixed-pots-1`): the same cheats, tables, accounts and way to put an evening together.

- **Two ways are struck on the same deals: B, and B with the word.** They serve the told form too: being told changes how often ours is open, and the steeper line changes neither a move nor, against this cheat, how long the gate is open (that page counted it).
- **The cheats:** *perfect* (has our file, limps until the gate opens, then takes the best answer to a council whose notes he reads), *wild* (the same, but he bluffs wildly first), *clever* (his file is `second`, he takes ours for one on it). The perfect and the clever one strike after about 10 hands and once more after 60. The attacker is `trap-all`.
- **The tables:** four of `small`, four of `second`, and in every fifth block four weak ones of `formula`, `amateur` or `learned`. 300 deals a session from each of six seats.
- **What decides, for each cheat:** the evening (300 hands) from the told form with the word less the evening from B untold, as it is today, is at most **5 bb/100**, by the middle and by upper figure against upper figure (1.96 errors). All three have to hold. That is the owner's limit for the told form itself, so the word has to fit into it, and not beside it. If only the upper figure misses, the rows can't tell.
- **Shown first:** what the word adds to a strike, on the same deals, among strangers and beside weak ones. For B untold among strangers it hardly counts, because he may strike in 10.5% of the hands; for a told form it counts nearly whole (97%).
- **Read once,** when all its machines are done, by `cheat_read.py`.
- **How many hands:** the clever cheat costs three times as much time as the others and strikes in every other round only. By the lab's times a machine plays about 14 to 18 sessions in its two hours. A strike's error is about 0.22 blinds a hand for one session, and an evening from a told form counts it 97 times: 60 sessions among strangers give ± 2.8 bb/100, 120 give ± 2.0. B untold gives next to nothing, so a form that truly gives 2 to 3 needs about 120 sessions to pass more often than not. What the word adds is known better, because both ways play the same deals.
- **The share of open hands with the word** is counted here, on the lab's files (`count.sh`, 13:18 UTC, before its first evening): the same 40 evenings beside each of two strangers, `trap-all` at our plain file, B's notes on him with the word and without. If the two shares are within one point of each other at both lines (`rise` 0.02 and 0.04), the 97% above stands for both; else each form gets its own. **Read once, 13:39 UTC: the word doesn't open the gate any sooner or oftener** (`count.txt`). Open in 96.8 and 95.7% of the hands without it, and with it more by 0.08 points at most; the first time after 8 to 10 hands both ways. So the 97% stands for both.
- **What this can't say:** B untold keeps its 10.5% with the word, because its account doesn't ask the models. The strikes of `storms.rs` (a bluffer who goes on bluffing) aren't here.

### What may hide something

| Choice | What it could hide | How it would show |
| --- | --- | --- |
| The word changes three parts at once | One part may win and another lose | Not here. Only if it wins less than the truer picture promises, the parts are played one by one |
| B's price, purse and gate were set with the mistake in place | The word may want other ones, and a price belongs to one set of words | Step 3: no form with the word sits anywhere before the cheat has played it |
| The file plays without its mend for very big raises, and without thinking on the flop, turn and river | The whole bot's gain may be smaller: files alone were no forecast of it before (29 December) | The exam. The mend changes hands before the flop only, and the same in both forms |
| 60 play-outs a move | Noise, no lean: the same for both forms | It is in the error |
| Practice people of the folk | They are other people than the sealed ones | The exam |

**Coverage.** Bets are of any size (the exam's kinds and the folk choose their own), one evening is 300 hands, everybody has 100 big blinds, and five, three, two and none of the five are weak. Not tested: other stacks, tournaments, players who learn during the evening.

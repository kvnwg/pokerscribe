# The false draws: G, R and our own play-outs see a strong draw where there is none

**Status, 30 December 2026: the plan. No hand of it has been counted yet.**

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

**`draws=real`** (`Trial::real_draws`): for G, R and the play-outs a strong draw is four to a flush with a card of theirs in it, or two ways to a straight. Three to a flush is nothing, or a gutshot if there is one way to a straight. T and D don't change by a bit. Off unless a name asks for it; without it every move is the old one, bit for bit (`engine/crates/council/tests/draws.rs`, and rows of the old program and the new one side by side, below). It may sit in an exam (`tools/exam/make_config.py`).

## What is asked

1. **Is the picture truer?** In minutes, on this container (`folds.sh`): how often G and R fold to a bet on the flop and the turn, with the word and without, on the same spots and hands, beside what the exam's kinds and the folk's practice people really do and the recorded figures (`engine/crates/gut/README.md`: 56 of 100 on the flop, 46 on the turn). And how many bits a decision G, R and all four kinds together lose against the players themselves.
2. **Does it win more?** `room`: our best bot's council B (`trim-rise-0.02`, `../alone/forms.txt`) with the word less B without it, on the same cards.
3. **What does a cheat get from it?** Prepared after 2, played only if 2 says that the word is worth taking.

## 2: the rules, written before its first hand

- **The figure:** bb/100, priced (every move that isn't the file's, played out 60 times against the very players at the table), B with the word less B, by session of 300 hands. Chips stand beside it. A table's error comes from its sessions; "the three" is the plain mean of `formula`, `amateur` and `learned`.
- **Worth taking,** if all of these hold:
  1. the three with five weak ones: at least **+3.0 and at least 2.5 errors above 0**;
  2. the folk (practice seeds): not behind by more than one error;
  3. five strong strangers, `small` and `second` together: not behind by more than one error;
  4. nowhere else (`gut`, two and three weak ones among strangers) behind by 2.5 errors.
- **Read once,** when all machines have said that they are done, whole blocks only, and only if each of the three has at least 96 sessions. `read.py` prints no figure before that (`--count` says how many there are). If the error of the three is above 1.2 and the figure can't pass or fail by it (between 0 and 2.5 errors, or below +3 with +3 inside one error), it is said as it is: not shown. More hands then need the manager's word, and the bar for the second and last reading is 2.8 errors.
- A win here is a win against weak players of ours. It adopts nothing: the exam does.

### The tables

| | Table | Seeds of the cards | Players |
| --- | --- | --- | --- |
| five weak | `formula`, `amateur`, `learned`, `gut`, `folk` | 1,321,465 to 1,321,469 | tuning seeds 1,316,671; folk 1,317,859 |
| two and three weak of five | the same five kinds, among `small` or `second` | 1,321,470 to 1,321,474 | the same |
| five strong | `small`, `second` | 1,321,475 and 1,321,476 | |

The other seeds: 1,321,461 and 1,321,462 the tests; 1,321,463 the old program beside the new one; 1,321,464 the bits; 1,321,481 to 1,321,484 the cheat; 1,321,485 to 1,321,496 the same tables with the lab's files; 1,321,498 tries that nobody counts. The sealed people of the folk (1,317,861 to 1,317,880) are never played.

### What may hide something

| Choice | What it could hide | How it would show |
| --- | --- | --- |
| The word changes three parts at once | One part may win and another lose | Not here. Only if it wins less than the truer picture promises, the parts are played one by one |
| B's price, purse and gate were set with the mistake in place | The word may want other ones, and a price belongs to one set of words | Step 3: no form with the word sits anywhere before the cheat has played it |
| The file plays without its mend for very big raises, and without thinking on the flop, turn and river | The whole bot's gain may be smaller: files alone were no forecast of it before (29 December) | The exam. The mend changes hands before the flop only, and the same in both forms |
| 60 play-outs a move | Noise, no lean: the same for both forms | It is in the error |
| Practice people of the folk | They are other people than the sealed ones | The exam |

**Coverage.** Bets are of any size (the exam's kinds and the folk choose their own), one evening is 300 hands, everybody has 100 big blinds, and five, three, two and none of the five are weak. Not tested: other stacks, tournaments, players who learn during the evening.

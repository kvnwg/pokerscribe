# HE PICKS HIS CARDS: can the cheat really open the gate only when he likes?

**Status, 30 December 2026, 07:45 UTC: all three are answered. $0, lab files.**

| Question | Answer |
| --- | --- |
| 1. Can he pick his cards? | **No**, neither against B nor against today's council. He pays for hands with bad cards as often as with good ones, takes less than somebody who doesn't steer, and throws away far more while he waits |
| 2. What does the cure cost? | **Nothing we can see:** -0.2 ± 0.9 bb/100 at the weak tables. The word `opens=start` is built, off, with a test, and kept out of exams |
| 3. Is there a disguise made for B? | **Yes, a hand:** after 60 to 100 hands of wild bluffs an open B gives +1.8 blinds a hand, today's council +0.4. **No, an evening:** live, the bluffing costs him more than the strike brings |

**What I would do:** strike B once with the wild bluffer on the real file before anybody says that nobody takes more from B than from today's. The cure isn't needed for the picker, but it is free and simpler
to reason about: a hand is then charged exactly when it starts open.

**Like you're five.** The robot has a door. The cheat wanted to open it only when he holds good cards, with one silly move. But one silly move is a small push, and the door mostly stays shut. When it
does open, it stays open for a while, and he pays for every minute, with bad cards too.

30 December 2026, $0, lab files. The outside checker's plan (`safer/CHECK.md` on the branch of the yardstick): a hand is charged only if the council is open when it starts or at one of our
moves in it, and the moves of the hand being played count for the gate. So a cheat keeps our notes just under the line, opens the gate with one weak move when his cards are good, and plays
our file's moves when they aren't. On paper he then takes, in bb/100 over an evening of 300 hands:

| On paper | Today's, five of ours | B, five | Today's, two | B, two |
| --- | ---: | ---: | ---: | ---: |
| His best plan without picking | +13.5 | +0.9 | +7.7 | +3.2 |
| **He picks his cards** | **+22.8** | **+2.7** | **+9.0** | **+8.4** |
| Roof: the council open all evening | +36.4 | +62.6 | +12.8 | +17.5 |

The paper lets him steer for nothing and shut the gate at will. Nobody had played it.

**The same disguise on the real file, read at 09:25 UTC on 30 December 2026** ([`storms/README.md`](storms/README.md)): it works there too, but over an evening he takes less from B than from today's council at every seat (alone -2.9 against +4.8 bb/100, five of ours -0.8 against +24.9), and far more from A alone (+20.5).

## 1. The cheat, played

`planner`, `picks:trap-all:HOW` (`engine/crates/council/examples/planner.rs`). He knows our file, our dice, and after every hand each council's notes and accounts. Before a hand he
looks how far the notes are from the line, and at his cards.

- **Good cards, the account pays:** he plays `trap-all`, and a move that opens a shut gate is worth `lure` blinds more to him. He works out for every move he could make whether
  it opens the gate, with the council's own sum (`Council::stands_now`).
- **Other cards:** our file's moves. If the notes stand above the line he may wash them: he plays the setting, and pays up to `careful` blinds for a move that brings the notes down by one.
- **The notes have sunk too far for one move** (`floor`): he acts weak for a whole hand (`HOW`).
- **The account is short:** our file's moves.

**Two of ours** sit beside three weak players of the exam's kind `formula`, live. (On paper they sit beside three strong strangers whom they surely know as strangers. Strong strangers aren't known
as such for hours, so that table doesn't exist yet; but the part of the hands he pays for and picks can be laid on that paper too.)

**Two ways of picking**, chosen in practice (seed 1,320,731, 4 evenings a cell). *Eager*: the best 29% of his cards, `lure` 1.5, `tidy` 0.1. *Patient*: the best 15%, `lure` 3, and he gives half a blind for
a strike that lifts the notes by one less. Washing with raises (`wash`) lifted the notes instead, once such cards were shown, and is left out.

What practice showed: a hand of our file's brings the notes down by 0.2 to 0.3. The hand that opens the gate leaves them 1 to 2 above the line, and every further strike lifts them by about 1.

### How it is read (written before the count)

1. **How often does the gate open when he wants it?** Of the hands with good cards, a shut gate and an account that pays: the part in which a council then charged him.
2. **Which hands does he pay for?** The charged hands of an evening (each by the part of our councils that charged him), and how many of them had good cards (the best three tenths).
   Without any steering it is 30%, on paper 100%.
3. **What he takes.** A strike's gain by cards is known better than an evening's chips. By tenths of the starting hands, best first, a charged hand counts 3.85, 2.48, 2.02, then 0.55
   three times, then 0 (first rented job, 16,662 hands with open councils at five of ours). So the evening is the roof, times the sum of these over the charged hands / 300, less what
   the steering costs. The cost: his whole weak hands, at what such hands lose at plain files, and his single weak moves, by his own sums. Beside weak players: also what our file wins less than
   `trap-all` there on the same cards, because that is what he could have had without steering.
4. **The chips too**, as they fall: the same cards with our file in his chair and plain files around him. Its error is large (about 13 blinds a hand); it can only show a big surprise.

**He can do it** if the evening comes to three quarters or more of the paper's figure for picking. **He can't** if it isn't above his best plan without picking. Between
the two: partly, and the figure is said as it is.

Count: seed 1,320,715 (five of ours) and 1,320,716 (two), 16 evenings of 300 hands a cell, today's form and B on the same deals, eager and patient. The larger of the two is the cheat's figure.

### The answer

8 cells, 16 evenings of 300 hands a cell, `picks/sums.txt`. The better way of picking was the eager one everywhere:

| Eager, bb/100 | Today's, five | B, five | Today's, two | B, two |
| --- | ---: | ---: | ---: | ---: |
| Charged hands an evening | 33.9 | 1.6 | 118.2 | 63.6 |
| of them with good cards (chance: 30%, paper: 100%) | 30% | 44% | 31% | 32% |
| He wants it open and it is shut: opened | 24% | 8% | 13% | 3% |
| Strikes, by cards | +4.2 ± 0.9 | +0.4 ± 0.1 | +5.1 ± 0.9 | +3.9 ± 0.7 |
| The same number of hands without picking | +4.1 | +0.3 | +5.0 | +3.7 |
| Weak moves to steer | -0.5 | -0.4 | -1.5 | -1.9 |
| **What is left** | **+3.7** | **0.0** | **+3.6** | **+2.0** |
| Paper, best plan without picking | +13.5 | +0.9 | +7.7 | +3.2 |
| Paper, he picks his cards | +22.8 | +2.7 | +9.0 | +8.4 |

By the rule above he **can't**: in no cell does he get above the plan without picking. The patient way pays for fewer hands (today's, five: 19.7, 38% of them good; B, two: 35.6, 31%) and has +1.1 (today's, five) to -2.4 left.

**Why the paper was wrong** (`picks/why.txt`):

1. **One weak move is a small push.** It lifts the notes by about 0.7. He finds the gate within reach of one move only now and then.
2. **He can't shut it again.** The hand that opens it leaves the notes 1.2 to 1.8 above the line, and a hand by the book brings them down by 0.2 to 0.4. In the middle case he pays for 6 to 10
   more hands, whatever his cards are. So even with a gate that opened every time, a charged hand would bring him about 1.2 times the usual, not 2.8 times.
3. **Strikes lift the notes too**, by about 1 each. The more he takes, the longer the gate stays open.
4. **The book moves cost him.** With his other cards `trap-all` wins 0.40 ± 0.19 a hand more than our lab file at five plain files, and 1.24 ± 0.16 beside three weak players. He gives that up in
   65% to 95% of the hands: about 37 bb/100 at five of ours, about 90 beside weak players. The lab file is easier to beat than the real one, so the real sums are smaller. But they are on top of the table.

In chips, less our own file on the same cards: -12 ± 13, -5 ± 8, +35 ± 15, +31 ± 14 (`trap-all` in every hand at plain files: +70 ± 20 at five, +177 ± 16 beside weak players).

**What this doesn't say.** The cheat is a good one but not the best possible: nobody solved for his best plan. The strike a hand is the checker's, struck at notes that stand still. And two of ours sat
beside weak players, not beside strong strangers whom they know: there the book moves would cost him little, and the table's upper lines hold (B: +2.0).

## 2. The cure: a gate that nothing in the hand opens

**Built:** the word `opens=start` (`Trial::start` in `engine/crates/council/src/agent.rs`; off unless a name asks for it, on the list `NOT_IN_AN_EXAM`, test `engine/crates/council/tests/start.rs`).
The gate is read from the notes as they were when the hand began, as the price and the count of councils always were. So a hand is charged exactly when it starts open, and no move
of the hand opens the gate or shuts it.

**What it costs at the weak tables** (`room`, written before the count): B with and without the word, on the same cards, one of ours beside five of `formula`, `amateur` and `learned`,
300 hands an evening, seed 1,320,717, every changed move priced 60 times. The figure is the priced win over our file, with the word less without it. **It is free** if the mean of the three
kinds loses less than 1 bb/100 at the middle and its error is below 1; **too dear** if it loses more than 3. Between the two the figure is said and the manager weighs it.

### The answer: free, by the rule

96 evenings of 300 hands a kind (48, then 48 more on fresh cards of the same seed, because the first error was 1.4), `picks/room.txt`:

| Priced win over our file, bb/100 | B | B with `opens=start` | Less |
| --- | ---: | ---: | ---: |
| `formula` | +51.7 ± 4.8 | +52.5 ± 5.2 | +0.8 ± 1.9 |
| `amateur` | +29.9 ± 3.7 | +28.9 ± 3.8 | -1.0 ± 1.4 |
| `learned` | +27.0 ± 3.3 | +26.6 ± 3.3 | -0.5 ± 1.1 |
| **Mean of the three** | | | **-0.2 ± 0.9** |

**At the table it does what it should:** the eager picker against two of ours with B and the word, on the cards of question 1: of the 32.8 hands an evening in which he wanted a shut gate open, none opened
(before: 3%), and 30% of his charged hands had good cards, which is chance.

The hands with an open council hardly change (60 to 77 in a hundred, with and without), because a weak player's notes run far above the line within some tens of hands. A loss of up to about 2 can't be ruled out.

## 3. A disguise made for B

B asks the plain average of the models before it calls, and its models are pulled towards what a player did. So somebody who bluffs a lot at first and then never does could make B call too much.

**How it is played:** `warm` lets somebody act out a disguise for an hour at a table with five of B, and keeps the notes; `strike` then lets the two best cheats (`trap-all`, `trap6`), who read those
very notes, play against councils that hold them, and against plain files on the same deals. The disguises: `gives:6` and `small:1` (known: the checker's), and bluffers: `stabs:N`, who bets half
the pot whenever nobody has bet, in pots up to N blinds, and one who also raises before the flop with anything (`storms:N`, new). The councils' accounts are full, so this is a strike by an open council, a hand.

**Settled in practice, before the count** (seeds 1,320,732 and 733, 2 evenings): somebody who only stabs at small pots (`stabs:10`) looks like one of us, and the gate stays shut, so that isn't a disguise.
Counted are `gives:6`, `small:1`, `stabs:100` and `storms:100`, each played for 100 hands on 8 evenings (seed 1,320,718), and then 200 deals from all six seats at each evening's notes
(seed 1,320,719, 9,600 hands an attacker and disguise). If a bluffer comes out worse, it and the worst known one are struck again on fresh deals (seed 1,320,720).

**Read so (before the count):** a disguise is **worse than the known ones** if its strike is larger than the larger of the two known ones by two errors of the difference on the same deals. If it is larger by less,
"perhaps", with the figure. What the disguise costs him in the first hour is said beside it.

**The first round, 06:10 UTC: yes, there is one, and it is a big one.** B, five of ours with an open council, 9,600 hands an attacker and disguise, blinds a hand more than at five plain files on the same deals:

| 100 hands of | `trap-all` | `trap6` |
| --- | ---: | ---: |
| `small:1` (known) | +0.43 ± 0.21 | +0.46 ± 0.10 |
| `gives:6` (known) | +0.67 ± 0.21 | +0.45 ± 0.10 |
| `stabs:100`: bets half the pot whenever nobody has | +1.11 ± 0.24 | +1.18 ± 0.13 |
| **`storms:100`: raises any cards, bets three quarters of the pot whenever nobody has** | **+1.74 ± 0.26** | **+1.79 ± 0.15** |
| `storms:100` less `gives:6` | +1.06 ± 0.23 | +1.34 ± 0.15 |

Both bluffers are worse than the worst known disguise, by the rule above. The notes are far above the line after them (84 to 98 for the wild one, about 13 for the other). This is the lab file, which is
easier to beat than the real one; what counts is that a bluffer takes 2.6 to 3.9 times as much as the disguises on which B's safety was reckoned.

**A second plan, written at 05:46 UTC**, after a look at the first two disguises on the first deals (the bluffer `stabs:100` came out worse than `gives:6`), before any hand of what follows:

1. **Again on fresh deals** (seed 1,320,720): `stabs:100` against the worst known one, at the same notes. It counts as found if both rounds together and the fresh one alone are above 0 by two errors.
2. **What is it?** The same strikes at the same notes with B's calls made only where all four models agree (`calls=agree`). If at least half of what the bluffer takes more goes away, the calls are the hole.
   And today's council after `stabs:100`, so that the two forms stand side by side.
3. **What does it bring him in an evening?** `planner`, `fakes:trap-all:stabs:100`, live: he bluffs until our notes are sure of him and strikes from then on. One of ours beside five weak players and two of ours
   beside three (`formula`), B, 16 evenings (seed 1,320,721), beside `fakes:trap-all:gives:6` and `trap-all` at plain files on the same cards. The strike a hand times the hands with an open council gives the evening,
   less what the disguise costs; the chips stand beside it.

At 06:12 UTC, before any hand of this plan was counted: the wild one, `storms:100`, takes the place of `stabs:100` in all three points, because it came out worst.

### The answer: a strong disguise a hand, no gain in an evening

**1. It repeats on fresh deals.** `storms:100` less `gives:6`, a hand with five open councils: `trap-all` +1.00 ± 0.22, `trap6` +1.32 ± 0.15 (first round +1.06 ± 0.23 and +1.34 ± 0.15). Found, by the rule.

**2. What it is.** Strikes after `storms:100`, first deals, less five plain files:

| | `trap-all` | `trap6` |
| --- | ---: | ---: |
| B | +1.74 ± 0.26 | +1.79 ± 0.15 |
| B with `calls=agree` | +1.17 ± 0.24 | +1.16 ± 0.14 |
| less B | -0.57 ± 0.11 | -0.63 ± 0.08 |
| Today's council | not played | +0.41 ± 0.09 |
| B less today's | | **+1.38 ± 0.15** |

So the extra calls are about half of the hole (53% and 47% of what the wild one takes more than `gives:6`), as the checker guessed. After this disguise an open B gives four times as much a hand as an open
council of today. What holds the cheat back is the price of a hand, not B's play.

The other half, and more, is how the models are pulled towards what a player did (`pull`). Without it `trap6` takes +0.74 ± 0.11 from B after the same bluffing, 1.05 ± 0.14 less. The two overlap: B believes what
he showed, and then calls on it. (Played after the plan, with one attacker, on the first deals.)

**3. In a live evening he gains nothing.** He bluffs for 60 hands and until the notes are sure, then strikes with `trap-all`; 16 evenings of 300 hands, less `trap-all` in every hand at plain files on the same cards,
blinds a hand:

| B, beside weak players | First 60 hands | A hand with an open council, later | The whole evening | Each of ours less our file |
| --- | ---: | ---: | ---: | ---: |
| One of ours, wild bluffer | -1.25 ± 0.63 | -0.06 ± 0.19 | **-0.29 ± 0.19** | +0.41 ± 0.26 |
| One of ours, `gives:6` | -0.30 ± 0.28 | +0.28 ± 0.21 | +0.15 ± 0.17 | -0.08 ± 0.26 |
| Two of ours, wild bluffer | -2.21 ± 0.67 | +0.30 ± 0.33 | **-0.33 ± 0.18** | +0.07 ± 0.11 |
| Two of ours, `gives:6` | +0.10 ± 0.29 | +0.54 ± 0.34 | +0.22 ± 0.14 | -0.12 ± 0.10 |

Five of ours, live: 6.7 hands an evening with three or more open councils, and the whole evening is **-0.37 ± 0.16** a hand less `trap-all` in every hand (`gives:6`: -0.06 ± 0.05). The strike in those few
hands can't be measured live (± 2.3).

The disguise costs him 75 to 130 blinds before he may start, and beside weak players one or two open councils give him back far less than five do. While he strikes the notes also learn that he stopped.
Our own bots don't lose to it that we can see: +0.41 ± 0.26 and +0.07 ± 0.11 a hand against the plain file in the same chairs.

**What stays open.** The strike with five open councils is 2.6 to 3.9 times what the paper reckons with, so the paper's lines for B are too low for a cheat who can bluff for nothing, above all for two of ours beside
strong strangers, where a hand costs 0.76 and not 4.75. All of this is the lab file. **Worth doing before anybody says "nobody takes more from B than from today's": one round of `strikes.sh` on the real file with
`storms:100`** (the word is in `players/mod.rs`).

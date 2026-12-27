# Question 2 in chips: should our search doubt its guess more?

**Answer, 26 December 2026, 21:32 UTC: NO, for both candidates. 20% stays.** Every row was whole and read once, by the rule below. The weak kinds' line came in at 22:07 UTC from claude/cheaper-safety-1: held, and it changes nothing. A yes needs all three lines, and the first two say no.

## In plain words

Our search looks at what the others did and guesses which cards they hold. It doesn't trust that guess all the way: a part of it says "or any cards at all". Today that part is 20%. When we looked at real strong players' hands ([README](README.md), question 2), 35% came nearer to their
real cards on the river. But a better guess isn't always more chips. An earlier try came nearer to the cards and lost money. So now we counted chips. **It is the same again: nearer to the cards, and fewer chips.**

## The answer

**Doubting more gets nearer to the cards and loses chips.** bb/100 against today's 20%:

| Line of the rule | Candidate 1, `C`: 35% on the river | Candidate 2, `D`: 20 / 25 / 35 |
| --- | ---: | ---: |
| 1. The two strangers, wanted: 2.5 errors above zero | **-0.17 ± 0.03: no** | **-0.13 ± 0.06: no** |
| 2. The strangers and the copies, wanted: 2 errors above zero | **-0.28 ± 0.03: no** | **-0.26 ± 0.04: no** |
| 3. Weak kinds, wanted: not 2 errors behind | +0.01 ± 0.01: held | Not played for `D` by itself; the river's row stands for it |
| The manager's stricter line: not 2 errors behind among copies | -0.49 ± 0.05: not held | -0.52 ± 0.06: not held |

Table by table, 36,000 hands each for `C` and 6,000 for `D`:

| Five others | `C`: 35% | `C`: 50% | `C`: 5% | `D`: 20 / 25 / 35 | `D`: 20 / 20 / 35 | Bits nearer with 35%, river (`C`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The outside bot | -0.21 ± 0.04 | -0.40 ± 0.06 | +0.21 ± 0.05 | -0.09 ± 0.09 | -0.10 ± 0.08 | +0.044 ± 0.003 |
| Our small older stranger | -0.13 ± 0.03 | -0.32 ± 0.05 | +0.06 ± 0.04 | -0.17 ± 0.07 | -0.14 ± 0.07 | +0.098 ± 0.003 |
| Copies | -0.49 ± 0.05 | -1.02 ± 0.10 | +0.47 ± 0.04 | -0.52 ± 0.06 | -0.48 ± 0.05 | -0.225 ± 0.001 |
| **The outside bot, straying** (beside) | **-0.06 ± 0.03** | -0.10 ± 0.04 | +0.07 ± 0.04 | **+0.02 ± 0.05** | -0.02 ± 0.04 | +0.103 ± 0.003 |

- **The straying table, as hard for us to guess as the professionals: doubt doesn't win there either.** 35% is 2 errors behind for `C` and level for `D`. With the strangers' loss that is the last line of the table under "Why the straying one": the better guess doesn't pay. **Case closed for more doubt.**
- **The harder somebody is to guess, the less doubt costs:** half a big blind among copies, a sixth at the strangers, about nothing at the straying one. But it never turned into a gain.
- **At weak tables more doubt is worth something, but only with people nobody modelled.** Under the council, river alone, 35% less 20%: `formula` -0.04 ± 0.02, `amateur` -0.02 ± 0.03, `learned` +0.08 ± 0.02, and beside the rule `gut` +0.40 ± 0.05 and `folk` +0.18 ± 0.03. So the right doubt does depend on who sits there. The
  council's own guess of their cards wins twice as much there (+0.24 ± 0.03 at the mean of the five), and that is the better way to follow the player (`../council_guess/README.md` on claude/cheaper-safety-1).
- **The turn's 25%** is worth hardly anything: -0.03 (outside bot), -0.01 (small stranger), -0.05 (copies) and +0.01 (straying), each ± 0.02 or less.
- **5% goes the other way:** clearly ahead at the outside bot and among copies, a little (under 2 errors) at the other two tables. That line decided nothing here. It agrees with `../strong_guess/`, where a lab file showed the same twice. It isn't a new candidate: under the council 5% lost 0.23 ± 0.04 at `learned` (`../council_river/`), and it opens us more to an
  attacker. That is why the bot has 20%.
- **What our search wins at all,** so that one sees the scale: over the plain file, river `C` +1.79 ± 0.21 (outside bot), +2.01 ± 0.20 (small stranger), +3.30 ± 0.22 (copies), +1.07 ± 0.16 (straying). The question of the share is worth a tenth of that.
- **Checks:** 600 numbers of `C-small` and 65 of `D-strays` were played on two machines and are the same figure for figure. All tests of `search`, `exam` and `council` pass (594).
- **Not needed now:** the repeat on fresh cards. Seeds 1,319,943 to 1,319,946 were never used and are free again.

## What is tried

| | Today | Tried | Beside it, deciding nothing |
| --- | --- | --- | --- |
| **Candidate 1: `C`** (search on the river alone, moves the file hardly makes left out) | 20% | **35%** on the river | 50% and 5% |
| **Candidate 2: `D`** (search on flop, turn and river, the same rule) | 20 / 20 / 20 | **20 / 25 / 35** | 20 / 20 / 35 |

The new words are `blind-turn=` and `blind-river=` in an `over:` name (`engine/crates/search/src/over.rs`), off unless named: `blind=0.2&blind-turn=0.25&blind-river=0.35`.

| Five others | Why |
| --- | --- |
| The outside bot | Somebody else's strong bot, with other card groups and other bet sizes |
| Our small older stranger | Our own older file, 10 card groups that sort the cards in another way |
| Copies of our own file | Here the guess is right, so doubt can only cost. It says how much |
| **The outside bot, straying** (beside, deciding nothing) | At one decision in ten it plays as if it held two other cards. See "Why the straying one" |

The weak kinds aren't played here: claude/cheaper-safety-1 has them as one more row in its run of the council's guess (the manager, 16:46 UTC).

## How it is counted

Nothing is won by luck here. Our seat and the others play until a turn or a river of two comes up. Then that turn or river is worked out over **all** hands of both, with the others' true chances, for every share on the same cards
(`engine/crates/exam/src/doubt.rs`, program `examples/doubt.rs`):

- **The river:** the instrument of `../strong_guess/` and `../council_river/`. On a toy game it gives the older program's figures, river for river (`tests/doubt.rs`).
- **The turn, new:** every line of the turn, with the plain file playing the river after it, on 8 river cards that are the same for all shares. A test counts five hands at a turn card by card, all 44 rivers, for either seat, and gets the same to a millionth of a chip.
- **From each turn of `D` six rivers are drawn**, with new hands for both. A share that plays the turn otherwise comes to the river with other hands and another chance, and both are counted.
- Before the turn the shares play the same, so there is nothing to count.

What is left of luck is which turns and rivers come up. Practice on the seed 1,319,519 says how much (speed, spread and bits; no figure in chips was reckoned for a candidate, though the raw lines of the first trial, 21 rivers among copies, were on my screen):

| Row | Hands | Error, bb/100 | Core seconds a hand | Hours on 4 cores |
| --- | --- | --- | --- | --- |
| `C` at the outside bot, straying or not | 36,000 | 0.03 to 0.06 | 0.23 | 0.6 each |
| `C` at the small stranger, among copies | 36,000 | 0.02 to 0.03 | 0.10 | 0.25 each |
| `D` at the outside bot, straying or not | 6,000 | 0.10 | 3.5 to 5.5 | 1.5 to 2.3 each |
| `D` at the small stranger, among copies | 6,000 | 0.05 | 2.0 | 0.8 each |

About 7 hours on one machine, 3 hours for the rows that decide on two. (Seconds measured while other work ran.)

## The rule, written before any row

x is the candidate less today's 20%, in bb/100, e its error by table numbers of 30 hands. Each row is read once, when it is whole. A candidate gets a **yes** if all three hold:

1. **Strangers:** the mean over the outside bot and the small stranger is above zero by 2.5 errors.
2. **All strong tables:** the mean over those two **and the copies** is above zero by 2 errors.
3. **Weak kinds:** the mean over the three kinds isn't below zero by 2 errors (claude/cheaper-safety-1's rows).

**How the error of a mean over tables is counted** (mended on 26 December, 20:48 UTC, before anybody read a row): a table number has the same cards at every table. So each number is averaged over the tables first, and the error is that of these averages. The reader had added the tables' errors as
if each had its own cards.

**Where this differs from what the manager suggested:** there the second line was "not behind among copies by 2 errors". Among copies the moves tell the truth, so more doubt has to cost something there, and this way of counting sees even a tenth of a big blind. That line would say no before a card is
dealt. Mine asks that doubt wins more at the strangers than it costs among copies. Whether the stricter line holds is written beside it. The manager has agreed (17:46 UTC).

- A **yes** changes nothing about `C`'s and `D`'s exam. It is a candidate for the version after them, and it plays fresh cards once more first (rule of the house: the result repeats).
- A **no** leaves 20% everywhere.

## What I expect

**No, for both candidates.** On a small lab file less doubt was better in chips: 5% beat 20% by 0.26 ± 0.06 at the outside bot's table and by 0.53 ± 0.05 among copies (`../strong_guess/README.md`). If that goes on in a straight line, 35% loses about 0.3 at the outside bot and 0.5 among copies. The turn's part
of candidate 2 should be a few hundredths. I give a yes one chance in ten.

(What came: no for both; 0.21 and 0.49 lost; the turn's part 0.05 at most.)

## Why the straying one

The first page has shown who our strangers are. **The outside bot is as hard for us to guess as Pluribus.** The five others at the real table, the professionals, are harder. And we can't play chips against real ones: nobody knows what they would have done with other cards.

So one row has a stand-in for them. It is the outside bot, but at one decision in ten it plays as if it held any two other cards, so its moves tell a little less. How often was set by bits alone, before any chip was counted, with the very look that the real hands had (4,400 hands of practice, seed 1,319,518).
**One number was set, and all twelve figures fell into place:**

| Bits ahead of 20% "any hand", river / turn / flop | 5% | 10% | 35% | 50% |
| --- | ---: | ---: | ---: | ---: |
| The five professionals | -0.49 / -0.35 / -0.19 | -0.23 / -0.16 / -0.07 | +0.13 / +0.06 / -0.01 | +0.14 / +0.04 / -0.09 |
| **The outside bot, straying at one decision in ten** | -0.49 / -0.36 / -0.19 | -0.23 / -0.16 / -0.08 | +0.12 / +0.07 / -0.01 | +0.13 / +0.04 / -0.08 |
| The outside bot as it is | -0.38 / -0.24 / -0.08 | -0.17 / -0.10 / -0.02 | +0.07 / +0.01 / -0.06 | +0.04 / -0.05 / -0.17 |

(The errors are 0.02 and less.) It is still a stand-in, and a crude one: real players don't stray by dice. What it says is whether doubt pays **if** a strong player's moves tell as little as theirs do.

| At the straying table | At the two strangers | What I would make of it |
| --- | --- | --- |
| Doubt wins | wins | More doubt is right among strong players |
| Doubt wins | loses | It depends on who sits there: so the share should follow the player, as the council does it, and not be one number |
| Doubt loses | loses | The better guess doesn't pay. 20% is enough, or too much. Case closed |

## What it can't say

- What real players lose or win: no row has one.
- Anything about our council. It hardly ever speaks at strong tables (4 to 7% of the players there), and it isn't in these rows.
- Pots of three and more: there the file plays.
- The flop's share. It stays 20% in every row.
- The rivers after a turn are weighed with the file playing them, and then on their own with the search. Together that is the whole (`../exam/thinker/README.md`), but only if the others don't remember, and here nobody does.

## Trade-offs (rule 1 of the safeguards)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| 8 of 48 river cards stand for all on a turn | Nothing on average, a little spread | It is in the error |
| Lines under 2 in 1,000 are played by the file in every share | Hardly anything: 0.1 to 0.5% of play | The rows say how much |
| 6,000 hands for a row of `D` | Differences under 0.15 or so aren't seen at one table | The error |

$0. Seeds 1,319,941 to 1,319,946 (the manager, 17:46 UTC, "doubt-in-chips"): 941 for `C`'s rows, 942 for `D`'s, the same cards at every table, 943 and 944 for a repeat on fresh cards, two held.

## How to play a row

```
ROWS="C-small D-small" STRANGER=.../strategy.bps K10=.../k10 bash docs/research/runs/real_strong/programs/doubt.sh
```

From a checkout of this branch, 4 cores, about 4 GB. `C-same` and `D-same` need big-tree and its card groups alone. `PRACTICE=1` first: it says speed and spread and nothing else. The same command goes on after a stop. It ends with `DOUBT DONE` and the rows, unread, in `doubt/`. `PART=1/2` and `PART=2/2` share a row between two machines.
`programs/doubt.py doubt rule` reads them.

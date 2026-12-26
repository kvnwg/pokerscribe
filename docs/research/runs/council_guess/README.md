# Does our thinker get better if the council tells it what the others hold?

**Status, 26 December 2026: being built. Nothing is played, no row exists. The rule below was written first.** $0, offline, our own programs only. It adopts nothing.

## Like you're five

Our bot has two helpers. The **thinker** stops on a card and works the hand through anew. To do that it must guess which cards the other player has, and it guesses "you play like me, or
maybe you have anything". The **council** has watched that player all evening and has a good idea what sort of player this is. So: **what if the council whispers its guess to the thinker?**

We tried that before with an older thinker, and it helped a little (`../council_river/README.md`). Since then the thinker has learnt manners: it never makes a move that our own file almost never
makes (`known=0.01`). That made it much better. **The two were never tried together.** The council may whisper only about players it is sure of. About everybody else the thinker guesses as today.

First on the last card only, because there we can work out the answer without the luck of the cards. If that says no, we stop.

## The question

| | On rivers of two, under today's council |
| --- | --- |
| **Today's** (`council+guess`) | The council's own move where it has one. Elsewhere river search with `known=0.01`, which reads the other player by our file and thinks "it may be anything" a fifth of the time |
| **New** (`council+posterior`) | The same. But where the council is open, the search starts from the hands that the council's models give this player |

`posterior`: a kind of model counts by how well it has foretold this player. It was chosen on practice in the old test, so nothing is chosen here.

**What was known before** (bb/100; the first line from 600 sessions of the river instrument, the second from `../council_river/README.md`, "Search under the council"):

| | `formula` | `amateur` | `learned` | Mean |
| --- | ---: | ---: | ---: | ---: |
| The council's guess, in the thinker without manners | +0.41 ± 0.11 | +0.86 ± 0.15 | -0.02 ± 0.05 | +0.41 ± 0.06 |
| The manners, with today's guess, more than the council alone | +0.67 ± 0.14 | +0.47 ± 0.14 | +1.11 ± 0.14 | +0.75 ± 0.08 |

## Who sits there

| Five of | What they are | The council's kinds that sit out |
| --- | --- | --- |
| `formula`, `amateur`, `learned` | The exam's three weak kinds, tuning people (1,316,671) | G; R; T and D: those that were made from the same thing |
| `gut` | People who go by feeling, written blind (`engine/crates/gut`). Nobody opens their strategies: they are only asked, from outside. Table seed 1,317,350, never used before | none |
| `folk` | Single real people learnt by a network (`engine/crates/folk`), open seeds only (1,317,849) | none |

At the first three the council's models are nearly at home. **`gut` and `folk` are the honest half: no model was made from them.**

## The rule, written before any row

200 sessions of 300 hands at each of the five tables (3,000 to 3,199; no earlier study used them), fresh cards. The figure is new less today's, by session, in bb/100. It is read once, when all of it is there
(`read.py rule` refuses before).

- **Yes:** the mean of the five kinds is at least 2.5 errors above zero, and no kind is 2 errors behind. Then it goes on to every street, below.
- **No:** anything else. Then it stops here, and the page says what the council's models lack.
- **No answer:** more than 1 river in 100 at a table couldn't be worked out.

**Beside it, deciding nothing:** the same guess with a fifth that may be anything (`posterior+0.2`); the search that is told the player's true chances (`council+truth`: is there anything to win at all?); how open the
council was; the gain by thirds of the session.

**How much it can see:** the old rows spread by 1.6, 2.1 and 0.7 a session. If these do too and the two new kinds are like `amateur`, the mean's error is about 0.06, so a gain from about 0.15 shows.

## How it is measured

The instrument is `../council_river`'s (`engine/crates/exam/examples/council_river.rs`): the plain file (`big-tree`, read as our best bot reads it today, `never-all-in+near-all-in+tiny-first`) plays in the seat, the council sits behind the
chair with its notes and accounts, and every river of two is worked out over all hands of both, once for each way. New in it are the two tables with moods:

- **Moods last from hand to hand, as at any table.** Within a hand every decision is made by a copy as it was when the hand began. So the one who is asked "what would you do with these cards?" is the very one who
  plays. A real `gut` player also keeps one picture of the others from street to street. The rows count how often one who does would have done the same.
- **Their bets tell their cards.** The exam's three kinds bet the same sizes with every hand, so the instrument put all sizes together. These two don't, so for them each hand has its own shares of up to three groups of sizes.
- `gut` is asked 64 times with every hand, as the three old kinds are. The folk say their chances themselves (`Person::says`), so nothing is drawn.

For the three old kinds nothing changed, to the last digit.

## What each choice may cost, and how that shows

| Choice | What it may hide or cost |
| --- | --- |
| Rivers of two only, reached by the plain file | A gain or loss on earlier streets, and at tables of three. The second step looks there |
| Copies without the hand's memory at `gut` | They are a little simpler than the real ones. The rows count it |
| The council's models of the hands, not of the habits | The search still thinks that the others play on as our file does |
| The weak kinds are programs | Nothing here is about people at real tables |

## If it says yes

1. **Every street.** `both:hands=posterior:COUNCIL|SEARCHER` is a word of its own, off unless named: wherever the council is open, the searcher takes the other player's hands at the round's start from the council, on every street it searches. (Being built and
   tested now; how it works, what it costs in time and the test that nothing else changes come here.)
2. **Safety, before anybody calls it good.** Whoever fakes a weak player knows that we now think with a wrong guess about him. `../one_bot/FOOLED.md` measures what that brings him; the same instrument, with this word in the seat.

## Start

```text
FILE=~/bots/big-tree/strategy.bps TABLES=(200 card groups) BIN=engine/target/release bash docs/research/runs/council_guess/run.sh OUT 3000 200 CARDS formula amateur learned gut folk
PART=gut FROM=3000 TO=3100 bash docs/research/runs/council_guess/helper.sh      # on another machine: builds, checks itself against this one, packs unread
python3 docs/research/runs/council_guess/read.py rule docs/research/runs/council_guess/rows
```

## Seeds

Asked for: a block of 30, "council-guess". Cards of the five tables 5; practice and speed 2; the five tables again with every street 5; the strikes at fooled notes 2, their practice 1; the rest held.
No held-out table, no sealed people, no judging seed.

# folk: weak players made of single real people

Five invented people for the exam's kind of table. Each has a style of their own. How far the styles
differ is measured from real people, one by one. Pooled types smooth that away: the one who only calls too
much on the river, or who never folds a pair.

They are a judge. Whoever builds an agent that adapts to weaker players may use the **tuning** people. The
**sealed** people wait. They were made without knowing how such an agent works. What was decided before the first
figure, and what changed after it: [DECISIONS.md](DECISIONS.md). Where the hands come from: [data/README.md](data/README.md).

## Use

```bash
cargo run --release -p folk -- play --agent tag,lbr-call --seed 1317841 --sessions 200   # each but the first beside the first, too
cargo run --release -p folk -- habits --seed 1317841              # how they play
python3 -m tools.exam.b0_folk --seed 1317844 --sessions 200       # B0 in the seat (needs engine/crates/py)
```

In code, `folk::table(seed, number)` gives five players for `arena::play_sessions`, as the exam's kinds do.
From Python, `pokerscribe_engine.folk_play(seed, agents, sessions)`.

| Seeds | People | |
| --- | --- | --- |
| 1,317,841 to 1,317,860 | tuning | For anyone who builds. What each was used for: DECISIONS.md, "Seeds" |
| 1,317,861 to 1,317,880 | sealed | Refuse to play without `--open-sealed WHY` (`folk::open_sealed("why")`). Nobody has played them |

- The same seed gives the same people and the same moves on every machine. No sum depends on the system: the crate has its
  own logarithm and exponential. A test holds one number for the moves, so another machine would show if not. Two containers have run it, with the same number.
- A copy of a player taken in the middle of a hand goes on exactly like the original with the same dice.
- They remember only their own chips and cards. Nobody adapts to anybody.
- Speed: five of them play 300 hands in 20 to 24 ms on one core (the limit was 500). The files: 1.1 MB for both ranges.

## How they are made

1. **The hands.** Real tables with six players, July 2009, $1 to $10 a big blind. No file the exam's ranges used, and nobody
   they learned from. 1,664 people for tuning, 1,778 others for the sealed range, 866 in no fit at all.
2. **One small network** for everybody. In: the spot, the player's own cards, their mood, and a style of
   32 numbers. Out: fold, call or raise, and the size. Most hands were never seen, so it learns on "what did
   this player do, over all the hands they may have held".
3. **A style for each person**, with its uncertainty. Few hands leave a wide curve, so noise isn't taken for
   character.
4. **New people** are drawn from two or three smooth bell curves over the styles, each with at least 100 people
   behind it. No person's own numbers are kept.

**Who sits there.** Every real person counts once, however many hands they played. So weak people are most of
the table: at the real site regulars fill the seats, here three in four are weak. A style is **solid** if people
like that are foretold to break even or win before the house takes its part. That rule is learned from what
all people of the range won, because one person's own result is mostly luck.

| | Tuning | Sealed |
| --- | --- | --- |
| Solid, of the real people | 24.4% | 10.9% |
| Solid, of the seats | 25.0% | 15.2% |
| People left out of the rule and foretold solid won, bb/100 | +5.2 ± 2.2 | -2.8 ± 2.5 |
| The others | -14.0 ± 2.5 | -7.1 ± 1.9 |

One in four was set as the most, before any figure. In the sealed range the results say less about the style, so
fewer are called solid. That is only the label: the people are drawn the same way.

The rule was tried on the 866 people in no fit, too: style from one half of their hands, results from the other.

| Chance that the style is solid | People | Hands | Won, bb/100 |
| --- | --- | --- | --- |
| under 0.2 | 515 | 49,436 | -26.6 ± 5.8 |
| 0.2 to 0.5 | 176 | 21,317 | -12.2 ± 7.6 |
| 0.5 to 0.8 | 119 | 22,259 | -5.2 ± 6.7 |
| over 0.8 | 56 | 24,751 | -6.5 ± 4.2 |

So the order is right, but those solid people didn't win. Solid here means "loses little or wins", not "wins".

## Do they foretell real people?

Bits needed to foretell a hand of 866 people who were in no fit, from the first half of their hands
(117,763 hands, fold, call or raise in every spot, fewer is better, errors by person):

| Model | Bits a hand | Before the flop | After it, in a hand with moves there | More than this model |
| --- | --- | --- | --- | --- |
| **This model** | **1.418 ± 0.024** | 0.973 ± 0.012 | 2.123 ± 0.014 | |
| 12 types by the exam's learner, on the same people as this model | 1.503 ± 0.026 | 1.023 ± 0.013 | 2.287 ± 0.016 | 0.084 ± 0.003 |
| The exam's own 12 types (its tuning file) | 1.542 ± 0.028 | 1.055 ± 0.015 | 2.324 ± 0.017 | 0.124 ± 0.006 |
| This model with one style for everybody | 1.550 ± 0.025 | 1.092 ± 0.012 | 2.183 ± 0.015 | 0.132 ± 0.004 |

The errors of the first columns are mostly the same for all, since it is the same people. The last column is
hand by hand, and there every difference is more than 20 standard errors. The bar was 2.5. The exam's own types learned
from other sites and only from players with 50 to 250 big blinds, so the second row is the fair comparison.

## How they play, beside real people

In percent. The spread is how far people really differ: only what repeats from one half of a person's
hands to the other counts. Real: the tuning people, weighted as they sit here. Invented: seed 1,317,843.

| | Real people | Invented | Spread, real | Spread, invented |
| --- | --- | --- | --- | --- |
| plays a hand | 35.8 ± 0.4 | 36.7 ± 0.2 | 13.8 ± 0.3 | 13.7 ± 0.1 |
| raises before the flop | 13.7 ± 0.2 | 13.1 ± 0.1 | 6.7 ± 0.2 | 6.5 ± 0.1 |
| limps, when nobody has raised | 21.2 ± 0.5 | 23.8 ± 0.2 | 17.1 ± 0.4 | 16.1 ± 0.1 |
| raises a raise | 4.5 ± 0.1 | 4.5 ± 0.0 | 3.2 ± 0.2 | 2.7 ± 0.0 |
| folds to a raise of their raise | 41.6 ± 0.9 | 31.6 ± 0.3 | 14.7 ± 1.0 | 14.8 ± 0.4 |
| bets the flop, if nobody has | 35.2 ± 0.4 | 34.7 ± 0.2 | 12.3 ± 0.3 | 11.6 ± 0.1 |
| bets the flop after raising before it | 65.3 ± 0.7 | 62.6 ± 0.2 | 13.3 ± 0.7 | 11.6 ± 0.2 |
| bets the turn, if nobody has | 39.1 ± 0.4 | 39.0 ± 0.2 | 10.7 ± 0.5 | 10.0 ± 0.1 |
| bets the river, if nobody has | 42.2 ± 0.5 | 41.0 ± 0.2 | 11.8 ± 0.6 | 10.5 ± 0.1 |
| folds to a bet on the flop | 51.7 ± 0.4 | 53.9 ± 0.2 | 9.4 ± 0.6 | 10.3 ± 0.1 |
| folds to a bet on the turn | 45.6 ± 0.5 | 45.4 ± 0.2 | 10.3 ± 0.8 | 10.0 ± 0.2 |
| folds to a bet on the river | 53.8 ± 0.7 | 54.3 ± 0.1 | 7.9 ± 1.5 | 6.8 ± 0.2 |
| raises a bet after the flop | 10.2 ± 0.2 | 9.1 ± 0.1 | 4.2 ± 0.3 | 4.1 ± 0.1 |
| sees the showdown, once on the flop | 29.9 ± 0.2 | 27.8 ± 0.1 | 4.6 ± 0.4 | 4.8 ± 0.1 |
| wins at the showdown | 47.9 ± 0.4 | 49.0 ± 0.1 | 6.8 ± 0.8 | 5.8 ± 0.2 |

The tightest and the loosest tenth, real and invented:

| | A tenth stay under | Half | Nine tenths |
| --- | --- | --- | --- |
| plays a hand | 19, 20 | 34, 35 | 56, 56 |
| raises before the flop | 4, 5 | 13, 13 | 23, 22 |
| limps, when nobody has raised | 1, 3 | 18, 22 | 46, 46 |

Folding to a re-raise looks wrong and isn't. In the same kind of spot they do what people do. The spots differ:
at real tables regulars fill most seats, here every seat has a random person, so there are far more limped
pots and callers, and a better price. By kind of spot before the flop (fold, call, raise in percent; seed 1,317,841):

| Spot | A hundred hands have, real | invented | Real people do | Invented |
| --- | --- | --- | --- | --- |
| First in | 53 | 41 | 61, 20, 20 | 62, 20, 19 |
| Behind limpers | 7 | 19 | 53, 33, 15 | 53, 34, 14 |
| Facing a raise, nobody called | 30 | 23 | 69, 26, 5 | 70, 26, 5 |
| Facing a raise, somebody called | 5 | 9 | 65, 31, 5 | 62, 34, 5 |
| Limped, then a raise, nobody called | 4 | 3 | 35, 62, 3 | 32, 65, 4 |
| Raised, then re-raised | 1.9 | 1.6 | 42, 50, 9 | 32, 56, 13 |

And who wins, in big blinds a hundred hands (real people before the house takes its part, tuning people, against everybody at the site;
invented ones among themselves):

| | Real | Invented |
| --- | --- | --- |
| Solid | +5.2 ± 2.2 | +13.4 ± 1.3 |
| Weak | -14.0 ± 2.5 | -4.6 ± 0.5 |
| Play under 25% of their hands | +3.4 ± 2.2 | +15.9 ± 1.4 |
| 25 to 40% | +5.6 ± 3.2 | +8.7 ± 1.1 |
| 40 to 60% | -32.3 ± 6.5 | -8.6 ± 1.6 |
| 60% or more | -82.3 ± 22.0 | -66.8 ± 5.3 |

Among themselves the sum is zero, so only the differences compare: solid people are 19 ahead of weak ones in the
hands and 18 at these tables. The network never saw a result, only moves.

## What simple players win

Seed 1,317,844, sessions of 300 hands at 100 big blinds, no rake, big blinds a hundred hands:

| Seat six | Here | At the exam's learned players |
| --- | --- | --- |
| `b0`, the frozen rule engine | +45.7 ± 2.2 | +34.8 ± 2.9 |
| `tag`, a simple tight player | +27.2 ± 1.8 | +17.6 ± 1.4 |
| A very small strategy file, 8 million rounds of training | +7.2 ± 2.2 | +29.1 ± 1.9 |
| The same file after 2 million | -2.1 ± 2.2 | +28.5 ± 1.9 |
| `lbr-call`, calls everything | -1,109 ± 9 | -576 ± 6 |

1,000 sessions each (B0 at the learned players 400; exam seed 1,316,612, tuning). No illegal move by anybody.

The small file has 10 groups of cards on each street and the `six-lean` menu, and it was trained in this container in about 15 minutes. It is
no measure of our real files: I haven't seated any of those here. It does show one thing: **a file that knows little
about limped pots does worse here.** It plays a pot with somebody else's limp in about 8.5% of its hands, at the
learned players in about 3%. It is the first to put in money, with a raise, in 7.8% of hands instead of 10.2%. And in the
big blind behind two or more limpers it loses its whole blind on average (-1.1 ± 0.5 big blinds a hand). (Counted over 300
sessions of the 2 million file.) Such pots come up seldom in its training, which is probably why four times the training
helps here and not there.

A strategy file has to be seated with the reading rules the gates use, `?read=never-all-in+near-all-in`. Without them the
file of 2 million got -13.9 ± 2.3 here, and +16.4 ± 2.0 there.

## Moods

The hands show one: **people play looser when they are losing**. It is in, and it reads only the player's own chips.
Winning and long rows of folds change next to nothing. Each person compared with themselves in the same
seat, how much more often they enter a pot, in points:

| After | Real people | Invented |
| --- | --- | --- |
| Lost 50 big blinds or more in one of the last ten hands | +2.6 ± 0.35 | +3.2 ± 0.10 |
| 50 or more down since they sat down | +1.3 ± 0.21 | +1.5 ± 0.09 |
| Won 50 or more in one of the last ten hands | 0.0 ± 0.30 | -0.5 ± 0.09 |
| 50 or more up since they sat down | -0.2 ± 0.18 | -0.5 ± 0.09 |
| Ten or more folds in a row | -0.1 ± 0.23 | -0.7 ± 0.14 |
| 150 or more hands at the table | +0.8 ± 0.31 | +0.1 ± 0.06 |

With moods, hands held back are foretold with 0.0012 ± 0.0002 bits fewer. That is small but sure (5 standard errors). It
isn't more, because most hands have no mood in them. A win of the same size doesn't loosen anybody, so it isn't just
that loose people have big pots.

## What still differs from real people

- **No stacks.** This site didn't record them. The players act as if 100 big blinds were normal, and nobody plays a
  short or a deep stack in a way of their own. People who bought in short again and again (29% of those with enough
  hands) were recognised by their all-ins and left out.
- **Stakes.** $1 to $10 a big blind, 2009. The weakest players of the smallest tables aren't in it. People with
  fewer than 60 hands aren't either, and they probably lose the most.
- **A little too much alike** in a few things: raising a raise (spread 2.7, real 3.2), betting the flop after raising
  (11.6, real 13.3), winning at the showdown (5.8, real 6.8). The rest is within a tenth or so.
- **They limp a little too often** (23.8%, real 21.2%), and the tightest limp more than the tightest real people. They raise
  a bet a little too rarely (9.1%, real 10.2%).
- **Kinds of hand, not cards.** They know 29 kinds of made hand and 7 kinds of draw, and how the board looks. They
  don't know which better hands are possible in detail, so fine folds and thin bets are missing.
- **What nobody saw is a guess.** Cards show only at a showdown. How a hand that was folded or never called was
  played is learned through everybody's average, so bluffs are the least sure part.
- **Every person is stretched** by 1.2 from the middle, one number for all, so that the spread is real. The fit alone made them 10
  to 25% too much alike.
- **Nobody adapts.** Real people do notice somebody who raises every hand. These don't, by design.
- **Moods are the same for all.** How much somebody tilts isn't a trait of their own.

## Checks

`cargo test --release -p folk` takes a few seconds. It checks that the same seed plays the same (a number is written
down, so a machine that adds up differently would show), that copies go on alike, that sealed seeds refuse, that they play
about as often as people, and that hands are sorted into kinds rightly. `app/tests/test_folk_tables.py` checks the way from Python.

`train/bits.py` makes the bits table, `train/solid.py` the table of people in no fit, `folk habits` and `folk moods` the rest.

## Making the files again

The hands stay outside the repo ([data/README.md](data/README.md)), and so does everything `folk read` and the
trainer write, since it has a row for each person. `train/` needs Python with PyTorch and NumPy. A fit takes about 7 minutes on one core.

```bash
S=a new folder outside the repo    # with poker-hand-histories.zip, md5 checked
python3 -I train/pull.py $S/poker-hand-histories.zip $S/lines                       # 2 minutes
cargo run --release -p folk -- read --lines $S/lines --people $S/lines/people.txt --out $S/data
python3 train/train.py $S/data $S/lines/people.txt 0 $S/tuning.pt --hold 0          # 1 for the sealed people
python3 train/people.py $S/tuning.pt $S/data $S/lines/people.txt data/folk-tuning.bin
```

| File | What |
| --- | --- |
| `src/spot.rs`, `src/held.rs`, `src/past.rs` | What a player sees: the spot, the kind of hand, the mood |
| `src/net.rs`, `src/num.rs` | The network, the styles, and sums that come out alike everywhere |
| `src/person.rs`, `src/tables.rs` | A player, and tables of them |
| `src/habits.rs`, `src/read.rs` | How somebody plays, and recorded hands for the trainer |
| `train/` | Reading the archive, the fit, the smooth distribution, the bits, who is solid |
| `examples/exam_eyes.rs` | The same recorded hands as the exam's types see them |
| `examples/stranger.rs` | One seat at any table, several bots in it on the same cards, with the rake counted and the difference split by first different move (`docs/research/runs/week_bot/README.md`) |

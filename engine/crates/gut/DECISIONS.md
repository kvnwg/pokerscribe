# What was decided before any figure was seen

Written on 24 December 2026, before the players had a line of code. Later changes are at the end,
each with its reason. Nothing above them is rewritten.

## What I had read

- The rules of the project, the arena, the exam and its three kinds of weak players, `nlhe`, `eval`.
- The table of real people's shares in the exam's README, and public pages about weak players
  (README.md, "Sources").
- None of the excluded files. The exam's `data/README.md`, which I was allowed to read, has a few
  lines on which public hands some models of ours were learned from and how stacks were sorted. They
  say nothing about how any agent plays. I use none of it.
- `agents.json` was read with the excluded name filtered out.

## The idea

The three kinds in the exam share one way of thinking. They look at the cards and the price, and a
rule or a table answers. The formula compares a strength number with a limit. The amateur has a habit
for each class of hand. The learned player looks the spot up. None of them has an idea of what the
others hold, and none remembers the last hand, or even the last street.

The new kind is called **gut**. It has no list of what to do with which hand. It does three things
that people do:

1. **It pictures a few hands.** "I put him on ace-king." At the flop a player pictures a handful of
   hands the other could have (3 to 8), and mostly sticks with them. They imagine how the cards could
   come and count how often they win. A bet makes some players picture better hands. Others stay deaf
   to it, and a few smell a bluff. Wishful players imagine a lost run-out once more, so they love draws.
2. **It feels money.** For every choice the player imagines how it could end, and how that would feel.
   Losses hurt more than wins please. The first chip lost hurts more than the hundredth. What counts
   is the total of the hand and part of the evening, not the price. So a player with much in the pot
   finds it hard to fold, and a player who is stuck wants to get even. Neither is a rule: both follow
   from the feeling.
3. **It has an evening.** Its own results, a bad beat of a few hands ago, and boredom after many folds
   change how it plays. It never looks at who sits where and never studies anybody. So nobody adapts to
   us. The mood comes only from the player's own chips and cards. This is what the studies found that
   real people do.

The move is the choice that feels best, with some wobble.

## Each trait and why

| Trait | What it does | Why |
| --- | --- | --- |
| pictures | How many hands are imagined | People judge from a few examples |
| wish | A losing run-out is imagined again | Chasing, hope |
| hears | A bet makes the pictured hands better | Weak players think of their own cards first |
| clings | Hope that was high falls slowly | "I had aces" |
| hurt | How much more a loss weighs than a win | Loss aversion makes people check and call |
| bend | How fast feelings fade with size | Risk is sought when behind |
| carry | How much of the evening's result is felt | Wanting to get even |
| sting | Looser for about 12 hands after a big loss | Smith, Levere and Kurtzman |
| bored | Looser after many folds | Playing is the fun |
| itch | The fun of being in a hand | Too many hands are played |
| small change | Small sums hurt less than they should | Limps, small calls |
| shy | A dislike of raising | Passive play |
| scares | How much the player thinks a bet frightens others | Bluffs, and hiding a big hand |
| fires on | Keeps betting because it has bet | A story once begun |
| tastes | Aces, pictures, suits, neighbours, pairs, and pet hands | Everybody likes other hands |
| sizes | Bets in big blinds or in shares of the pot, round numbers | Habit |

A number from 0 to 1 says how weak a player is. It pushes every trait from its mild end to its bad end,
each with luck of its own. So a table has mildly weak and very weak players.

## How it will be judged

- **Real figures.** Totals of the smallest stakes in a public set of hands (blinds $0.10/$0.25, July
  2009, two sites, six players dealt in), from files chosen by their place in the list. Two groups:
  everybody, and the loose players (at least 60 hands seen and more than 35% of them played). Only sums are
  kept.
- **They pass as weak people if**, over many tables, every share of README's list lies between the two
  groups or at most 10 points outside. The shares: before the flop raise, call, fold; on each later street
  bet when nobody has, and fold, call, raise against a bet; hands played, hands raised; how often a hand
  that saw a flop gets to a showdown; what is shown there.
- **Never** an illegal move, and never a fold when checking is free.
- **They are a new kind if** they differ in answers, not only in totals. In the same spots with
  the same kind of hand, the distance between their moves and an old kind's must be clearly larger than the
  distance between two halves of themselves. They must also do two things the old kinds can't: play
  differently after a big loss, and fold less with the same cards at the same price when more of their own
  money is in. If they turn out to be a copy, start again.
- **Tuning** uses the first three seeds, against the real figures only. What `tag` wins from the players is
  read once, on its own seed, after the players are frozen. It is reported, not aimed at.
- No strong file or agent is played against, and none is guessed about.

## Added while building (before the final seeds were read)

- **Real hands.** 240 files instead of 80, chosen by their place in the list, because the first 80 held
  only 19 loose players. Seats with 50 to 250 big blinds count, because our players have 100. Now 99 loose
  players. The numbers are in `data/real.json`.
- **First try.** The players were far too loose and sticky: 73% of hands played, 64% of flops taken to a
  showdown. 13 judged figures were outside. The idea stayed as it was. These numbers changed, about ten
  times, on seeds 1,317,341 to 1,317,343, against the real figures only:
  - A bet is heard louder (more pictured hands get better), and a river bet a little more so.
  - The pleasure of the cards before the flop falls off faster. Pairs are liked more.
  - "Whoever calls has something" counts for more in a player's idea of betting, most of all on the river.
  - The ranges of shy, itch, clings, bend, sting and the bet sizes.
- **A mistake in the counting, found and mended.** The first seat was the same person at every table, which
  shifted figures from seed to seed. Now all six are new at every table.
- **One fifth of the weakest** (fewer among the milder) take every bet for a bluff. The first tuning had lost
  them.
- **A dead end avoided.** The three thirds by weakness were looked at on a building seed only to see that
  weak ones lose more than mild ones among themselves. No other agent has been played against so far.

The players are frozen from here. The seeds 1,317,346 to 1,317,348 are read once.

## After the final reading

The seeds 1,317,346 to 1,317,348 were read once, after the players were frozen. Nothing about how they play was
changed since. All 26 judged figures passed, and both checks for a new kind. README.md has everything, with
what fits less well.

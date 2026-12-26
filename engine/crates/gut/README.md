# gut: weak players who go by feeling

A fourth kind of weak player for six-player no-limit hold'em with 100 big blinds, beside the exam's
three (`engine/crates/exam`). It was written blind, for a test of an agent that its author never saw.
What was decided before any figure is in [DECISIONS.md](DECISIONS.md).

## Five of them and any agent

```bash
cd engine && cargo run --release -p gut -- play --agent tag --seed 1317349 --sessions 1000
```

`--agent` takes any name of the project's list, or several with commas between them. Each then meets the same
players with the same cards. A session is 300 hands, then five new players come. The answer is what the
agent wins in bb/100, with its error. In code: `gut::table(seed, number)` gives the five players for
`arena::play_sessions`. Seed 1,317,349 is used by
`docs/research/runs/council/two_files/SECOND_LAB.md`, 1,317,350 to 1,317,360 are still unused.

## How they think

The exam's three kinds look at the cards and the price, and a rule or a table answers. A gut player does
three other things.

1. **Pictures a few hands.** At the flop they picture 3 to 8 hands the other could hold, and mostly stick with
   them. They imagine the cards to come and count how often they win. A bet makes the pictured hands
   better, for those who listen. A few take every bet for a bluff. Wishful players imagine a lost run-out
   once more, so they love draws.
2. **Feels the money.** For each choice they imagine winning and losing and how that would feel. Losses
   hurt more than wins please, and the first chips more than the later ones. It is felt from where they
   stand: chips already in the pot and part of the evening's result count.
3. **Has an evening.** A loss of 20 big blinds or more stings for 12 hands. Many folds bore them. Being far behind
   makes risk feel cheaper.

They take what feels best, with some wobble. There is no rule anywhere for a kind of hand.

**Nobody adapts to anybody.** They never look at who sits where. Only their own chips and cards change
their mood. In a match of single hands there is no evening, so matches repeat on any number of threads.

**Many different players.** One number, from 0 (mildly weak) to 1 (very weak), pushes 17 traits from their mild
end to their bad end. Each trait has luck of its own. Others differ without being better or worse:
shyness, favourite sizes, and which hands they love (`src/traits.rs`).

## Are they people?

1,000 tables a kind of 300 hands, seed 1,317,346, read once after the players were frozen. Percent.
Real people: 78,035 hands with six players at blinds of $0.10/$0.25 in July 2009, counted by the same program.
"Loose" are the 99 players of 1,439 (60 hands or more seen) who played over 35% of their hands: 7,022 hands dealt
to them.

| | Real: everybody | Real: loose players | **gut** | formula | amateur | learned |
|---|---|---|---|---|---|---|
| hands played | 25 | 45 | **39** | 25 | 28 | 23 |
| hands raised | 12 | 13 | **11** | 12 | 10 | 15 |
| before the flop: raise | 12 | 12 | **10** | 12 | 10 | 15 |
| before the flop: call | 15 | 35 | **32** | 15 | 18 | 10 |
| before the flop: fold | 69 | 50 | **51** | 70 | 66 | 74 |
| flop: bet when nobody has | 37 | 40 | **38** | 24 | 37 | 37 |
| turn: bet when nobody has | 36 | 39 | **43** | 23 | 40 | 30 |
| river: bet when nobody has | 36 | 40 | **42** | 23 | 43 | 34 |
| flop, facing a bet: fold | 56 | 49 | **50** | 63 | 68 | 58 |
| flop, facing a bet: call | 33 | 42 | **33** | 37 | 28 | 31 |
| flop, facing a bet: raise | 10 | 9 | **17** | 0 | 3 | 10 |
| turn, facing a bet: fold | 46 | 39 | **43** | 63 | 45 | 52 |
| turn, facing a bet: call | 44 | 52 | **42** | 36 | 47 | 39 |
| turn, facing a bet: raise | 9 | 9 | **15** | 1 | 8 | 9 |
| river, facing a bet: fold | 54 | 56 | **45** | 62 | 34 | 57 |
| river, facing a bet: call | 37 | 34 | **43** | 36 | 55 | 36 |
| river, facing a bet: raise | 10 | 10 | **12** | 3 | 11 | 6 |
| of flops seen: went to a showdown | 28 | 29 | **30** | 38 | 27 | 28 |
| of showdowns: won | 51 | 48 | **46** | 49 | 50 | 50 |
| winner showed: high card | 4 | 5 | **3** | 5 | 3 | 3 |
| winner showed: a pair | 33 | 30 | **28** | 31 | 31 | 34 |
| winner showed: two pair | 32 | 31 | **32** | 32 | 32 | 33 |
| winner showed: three of a kind | 8 | 9 | **11** | 10 | 9 | 9 |
| winner showed: a straight | 8 | 13 | **10** | 9 | 9 | 8 |
| winner showed: a flush | 7 | 6 | **8** | 7 | 8 | 6 |
| winner showed: better | 7 | 5 | **9** | 7 | 7 | 7 |

**The rule passed.** Written down before: every one of these figures lies between the two groups of real
people, or at most 10 points outside. All 26 do. There were no illegal moves. Folding when checking is free
counts as one, and a test looks for it on 20,000 strange tables too.

Not judged, for the record:

| | Real: everybody | Real: loose players | **gut** | formula | amateur | learned |
|---|---|---|---|---|---|---|
| raises a raise when possible | 4 | 4 | **5** | 2 | 3 | 6 |
| first in: only calls | 38 | 64 | **76** | 44 | 62 | 20 |
| bets under 0.4 of the pot | 19 | 26 | **18** | 5 | 15 | 11 |
| bets of 0.4 to 0.7 | 42 | 32 | **38** | 54 | 45 | 48 |
| bets of 0.7 to 1.1 | 34 | 35 | **31** | 40 | 39 | 39 |
| bets above 1.1 | 5 | 6 | **13** | 1 | 1 | 3 |
| bets and raises for each call, times 100 | 211 | 181 | **181** | 213 | 190 | 246 |
| winner started with: a pair | 22 | 17 | **17** | 19 | 20 | 22 |
| winner started with: an ace | 29 | 27 | **31** | 41 | 33 | 29 |
| winner started with: two high cards | 15 | 15 | **16** | 18 | 18 | 15 |
| winner started with: suited, lower | 16 | 23 | **14** | 8 | 15 | 14 |
| winner started with: anything else | 18 | 18 | **22** | 14 | 14 | 20 |
| of hands: saw a flop | 22 | 39 | **40** | 20 | 24 | 15 |
| of hands: saw a showdown | 6 | 11 | **12** | 8 | 7 | 4 |

- **They match the usual picture of a weak player.** A poker site's guide puts passive weak players at 35 to
  55% of hands played and 4 to 12% raised. The gut players play 39% and raise 11%.
- **They differ a lot.** Hands played: 19% for the tightest twentieth, 64% for the loosest. Hands raised: 1% to 28%.
  The `learned` players run from 17 to 31%, and 11 to 18%.
- **The weak ones are weak.** Among themselves the mildest third wins 28 ± 2 bb/100, the middle wins 23 ± 3 and
  the weakest loses 51 ± 5.

**What they do with which hand** (fold, call, raise; 2,000 tables of 100 hands, the same seed). They let the
nothing go and keep the good hands, with a human share of silly folds and calls.

| Spot | Hand | gut | formula | amateur | learned |
|---|---|---|---|---|---|
| nobody has raised | aces to tens | 3 22 75 | 0 0 100 | 2 23 75 | 16 6 77 |
| nobody has raised | nines to twos | 30 47 22 | 25 16 59 | 17 44 39 | 41 9 50 |
| nobody has raised | ace-king, ace-queen | 5 37 59 | 0 5 94 | 3 26 71 | 22 6 72 |
| nobody has raised | other aces | 25 55 20 | 19 34 47 | 27 45 28 | 55 9 36 |
| nobody has raised | two high cards | 15 61 24 | 17 36 47 | 9 48 44 | 44 10 46 |
| nobody has raised | the rest | 76 21 3 | 91 7 2 | 87 11 2 | 84 5 10 |
| one raise | aces to tens | 1 74 25 | 0 33 67 | 0 18 82 | 28 25 47 |
| one raise | nines to twos | 33 59 8 | 44 45 12 | 52 45 3 | 46 37 17 |
| one raise | ace-king, ace-queen | 3 80 17 | 0 85 15 | 3 63 34 | 32 27 40 |
| one raise | other aces | 30 62 8 | 53 46 1 | 66 31 2 | 67 23 10 |
| one raise | two high cards | 21 70 9 | 49 50 0 | 45 52 3 | 54 34 12 |
| one raise | the rest | 76 22 2 | 99 1 0 | 97 3 0 | 89 10 2 |
| flop, a bet | nothing | 71 21 8 | 71 29 0 | 100 0 0 | 86 10 4 |
| flop, a bet | nothing, a gutshot | 55 33 12 | 55 45 0 | 93 7 0 | 65 32 3 |
| flop, a bet | nothing, a strong draw | 33 48 19 | 13 87 0 | 31 56 13 | 36 43 21 |
| flop, a bet | a pair below the top | 47 37 17 | 70 30 0 | 56 44 0 | 47 45 8 |
| flop, a bet | top pair or better | 18 52 30 | 68 32 0 | 3 97 0 | 13 63 24 |
| flop, a bet | two pair, three of a kind | 3 47 50 | 18 82 0 | 0 47 53 | 10 54 36 |
| flop, a bet | a straight or better | 2 43 55 | 0 82 18 | 0 43 57 | 15 54 32 |
| turn, a bet | nothing | 70 23 7 | 94 6 0 | 100 0 0 | 85 12 3 |
| turn, a bet | nothing, a gutshot | 62 30 8 | 73 27 0 | 91 9 0 | 78 20 2 |
| turn, a bet | nothing, a strong draw | 47 42 11 | 8 92 0 | 25 63 12 | 53 42 5 |
| turn, a bet | a pair below the top | 46 41 13 | 73 27 0 | 43 57 0 | 54 43 3 |
| turn, a bet | top pair or better | 22 60 18 | 70 30 0 | 2 98 0 | 20 66 14 |
| turn, a bet | two pair, three of a kind | 6 65 30 | 20 80 0 | 0 51 49 | 10 55 35 |
| turn, a bet | a straight or better | 5 59 35 | 0 81 19 | 0 51 49 | 8 58 34 |
| river, a bet | nothing | 68 26 6 | 85 14 1 | 95 5 0 | 89 9 2 |
| river, a bet | a pair below the top | 54 37 9 | 77 23 0 | 32 68 0 | 65 33 2 |
| river, a bet | top pair or better | 35 55 10 | 69 31 0 | 1 99 0 | 27 70 4 |
| river, a bet | two pair, three of a kind | 18 66 16 | 18 82 0 | 0 55 45 | 20 65 16 |
| river, a bet | a straight or better | 10 65 25 | 0 83 17 | 0 56 44 | 26 48 26 |

## Are they a new kind?

**Yes, by every check set beforehand.**

*In the same spot with the same kind of hand, how often is the move a different one?* 0 is always the same,
1 is never. The spots are the ones the `learned` players look up. A kind against itself gives the noise.

After the flop:

| | gut | formula | amateur | learned |
|---|---|---|---|---|
| gut | 0.02 (noise 0.02) | 0.26 (noise 0.02) | 0.22 (noise 0.02) | 0.20 (noise 0.02) |
| formula | 0.26 (noise 0.02) | 0.02 (noise 0.02) | 0.23 (noise 0.02) | 0.20 (noise 0.02) |
| amateur | 0.22 (noise 0.02) | 0.23 (noise 0.02) | 0.02 (noise 0.02) | 0.19 (noise 0.02) |
| learned | 0.19 (noise 0.02) | 0.20 (noise 0.02) | 0.19 (noise 0.02) | 0.02 (noise 0.02) |

Before it:

| | gut | formula | amateur | learned |
|---|---|---|---|---|
| gut | 0.04 (noise 0.04) | 0.21 (noise 0.03) | 0.16 (noise 0.03) | 0.23 (noise 0.04) |
| formula | 0.21 (noise 0.03) | 0.02 (noise 0.02) | 0.11 (noise 0.02) | 0.20 (noise 0.03) |
| amateur | 0.16 (noise 0.03) | 0.11 (noise 0.02) | 0.02 (noise 0.02) | 0.21 (noise 0.03) |
| learned | 0.23 (noise 0.04) | 0.20 (noise 0.03) | 0.21 (noise 0.03) | 0.03 (noise 0.03) |

So they are as far from each old kind as the old kinds are from each other.

*After a big loss* they play more hands. The old kinds don't change:

| Kind | Hands played, usually | In the 12 hands after losing 20 bb or more in one | More | Error |
|---|---|---|---|---|
| gut | 36.8 | 43.3 | +6.5 | 0.1 |
| formula | 26.1 | 26.0 | -0.1 | 0.1 |
| amateur | 27.9 | 27.7 | -0.2 | 0.1 |
| learned | 22.9 | 22.8 | -0.2 | 0.1 |

*With their own money in the pot* they call more, though the cards, the pot and the price are the same. The
effect is real but small:

| Kind | Calls the river with 7.5 bb in the pot | the same with 19.75 in it | More | Error |
|---|---|---|---|---|
| gut | 19.6 | 21.3 | +1.7 | 0.2 |
| formula | 22.5 | 22.5 | +0.0 | 0.0 |
| amateur | 42.4 | 42.2 | -0.1 | 0.2 |
| learned | 27.9 | 28.1 | +0.1 | 0.3 |

*Being behind* does the same, and most to the weakest. Percent who call that river bet:

| Gut players | The evening even | 100 bb behind | 100 bb ahead |
|---|---|---|---|
| mildest third | 13.5 | 15.0 | 13.7 |
| middle | 18.9 | 23.0 | 19.9 |
| weakest third | 25.8 | 34.7 | 29.2 |

## How weak are they?

What `tag`, the arena's simple sensible player, wins from five of each. 4,000 sessions of 300 hands, seed
1,317,347, read once. It was never used for tuning.

| Kind | tag wins, bb/100 | So each of the five loses to it |
|---|---|---|
| gut | +53.4 ± 1.2 | 10.7 |
| formula | +17.2 ± 0.6 | 3.4 |
| amateur | +12.9 ± 0.8 | 2.6 |
| learned | +19.0 ± 0.7 | 3.8 |

The gut players lose about three times as much as the old kinds.

## Speed

233,000 hands a second for a whole table of six on 4 cores (seed 1,317,348). The goal was 20,000.

## What to know before using them

- They are checked against people of 2009 at small online stakes. The loose group is small, so its figures
  move by a few points.
- **They raise a bet too often**: 17% on the flop and 15% on the turn, real people 9 to 10%. They come in with
  only a call more often than real loose players do (76% against 64%), and call river bets more (43% against 34 to
  37%). All of this is inside the rule.
- Real players far ahead tend to get careful, one study says. Ours get a touch looser instead.
- Which trait has which size is my own choice, set so that the totals fit. Many other choices would fit as
  well. The figures show that they play like weak people in total, not that people think this way.
- They know nothing of positions and don't try to.

## The commands

```bash
cargo run --release -p gut -- figures --seed 1317346 --tables 1000
```

`spread`, `moods` (1,000 tables), `hands`, `apart` (2,000 tables), `loses` (seed 1317347, 4,000 sessions) and
`speed` (seed 1317348) make the other tables. For the exam's kinds they use its tuning seed 1,316,603.

The real figures are in `data/real.json`: sums only, no hands and no names. To make them again, put the
files of the dataset in a folder and run `tools/real_hands.py`, then `gut real`. We took the 25NLH files of
two sites (PS and PTY), each list sorted by name: with s the length of the list divided by 40 and
rounded down, the files at places i·s, i·s + s/3 and i·s + 2s/3 (rounded down) for i from 0 to 39.

## Sources

In my own words, and as hints for the rules only.

- Smith, Levere, Kurtzman, [Poker Player Behavior After Big Wins and Big
  Losses](https://pubsonline.informs.org/doi/pdf/10.1287/mnsc.1090.1044) (2009): after a big loss most of the
  players studied got looser over the next 12 hands. They were experienced and played high stakes.
- Eil, Lien, [Staying ahead and getting even](https://econpapers.repec.org/RePEc:eee:gamebe:v:87:y:2014:i:c:p:50-69)
  (2014): players who are behind take more risk to get even. Those ahead often get careful.
- Siler, [Social and Psychological Challenges of
  Poker](https://link.springer.com/doi/10.1007/s10899-009-9168-2) (2010): at small stakes, winning many pots
  goes with losing money.
- [A guide to weak players](https://www.vip-grinders.com/poker-strategy/fish/): types with their usual numbers,
  open limps, odd bet sizes, no sense for the price. A site's opinion, not a study.
- [Common mistakes of amateurs](https://www.blackrain79.com/2023/02/amateur-poker-mistakes.html): too many hands,
  chasing, top pair held too dear, money already paid. Also an opinion.
- The real hands: "A Dataset of Poker Hand Histories", Juho Kim, 2024,
  [doi.org/10.5281/zenodo.13997158](https://doi.org/10.5281/zenodo.13997158), [CC BY
  4.0](https://creativecommons.org/licenses/by/4.0/). We counted some of its hands and kept only the sums. Its
  author had no part in this.

I read the studies' abstracts and summaries, not the full papers.

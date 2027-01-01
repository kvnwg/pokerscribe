# How many are in

**Result, 1 January 2027, 01:20 UTC: no.** On the first screen neither word wins what it needed (+0.5): `several=` -0.2 ± 0.3, `reraised=` +0.2 ± 0.3 bb/100 at `learned` and the folk together. By the rule below both are dropped, no
evening was played with them, and nothing changes in our bot.

## For a five-year-old

Our bot has little pictures in its head of the people it plays with. When three people are still playing and somebody puts chips in, real people give up more often, because one of the others surely has something good. Two of the four
pictures don't know that. And when you bet and somebody says "more!", you give up at another rate than when somebody just bets; our bot writes both in the same box.

So we gave it two new boxes to write in, and looked with a quick test whether that changes anything good. It doesn't. In one evening not many things happen that belong in the new boxes, so our bot has little to write there, and it makes the
same move as before 99 times out of 100. So we leave the boxes out.

## The screen, read once (192 evenings of 300 hands of notes, then 150 that count)

What our picks win in the one-bet game, bb/100, one standard error by evening:

| Table | Evenings | Today over the plain file | `several=` more than today | `reraised=` more than today | Both (only shown) | Who knows them by heart, over the file |
|---|---|---|---|---|---|---|
| `learned` | 72 | +119.0 ± 8.0 | -0.2 ± 0.2 | -0.1 ± 0.1 | -0.3 ± 0.2 | +189.8 ± 8.7 |
| real people | 72 | +114.9 ± 10.5 | -0.2 ± 0.6 | +0.5 ± 0.6 | +0.4 ± 0.9 | +177.1 ± 10.9 |
| **the two, half and half** | | | **-0.20 ± 0.31: dropped** | **+0.19 ± 0.30: dropped** | +0.06 ± 0.44 | |
| `formula` (only shown) | 24 | +104.8 ± 21.1 | +0.0 ± 0.6 | +0.4 ± 0.2 | +2.4 ± 1.9 | +292.1 ± 23.5 |
| `amateur` (only shown) | 24 | +40.1 ± 13.8 | -0.4 ± 0.6 | -0.6 ± 0.5 | -1.3 ± 0.8 | +179.0 ± 13.6 |

With everything allowed (extra bluffs, every size) it is no more: at `learned` +0.1 ± 0.1 and +0.3 ± 0.2, at real people +0.8 ± 0.5 and +0.4 ± 0.5. Another pick than today's comes in 0.4 to 1.6 of 100 decisions. All figures are in `screen.txt`.

**The gap the reader found is there.** How often a player folds, and how far the forecast after 300 hands is from that, in points of 100 (G the invented kind, R the amateurs):

| Spot | Table | Such answers a player in 300 hands | Folds | Today: the four together (G, R) | With its word (G, R) |
|---|---|---|---|---|---|
| a bet, two or more others in | real people | 37 | 59 | 5 too few (9, 15) | 3 too few (5, 12) |
| | `learned` | 7 | 71 | 10 too few (12, 26) | 9 too few (11, 25) |
| a raise of his own bet | real people | 9 | 35 | 6 too few (10, 13) | 5 too few (8, 13) |
| | `learned` | 4 | 46 | 12 too few (12, 28) | 12 too few (12, 27) |

**Why the words don't help.** Where such answers are rare (`learned`, and raises of his own bet everywhere), a number that starts at nothing and learns in one evening has hardly moved when the evening is over. Where they aren't (real
people with several in), it mends about 2 of the 5 points, and the best move stays the same one nearly always.

Worked out after the reading, so only to know what is there: in pots with several opponents somebody who knows them by heart wins 28 ± 2 bb/100 more than today's picks at real people, and 8 ± 1 at `learned`. So there is something to win there, but these two
numbers aren't the way to it. Corrections that start where real people are (`start=1`) would not wait for the evening; that word was asked already, without a split by how many are in, and lost (-1.6 ± 0.8, `../climb/README.md`).

## What was built

A reader of the review of 31 December found both gaps (`docs/research/runs/review_2026_12_31/readers/council.md` on `claude/gifted-hypatia-gvgjrh` at 93cd9eabc, point 3; I7 in its REPORT.md). The change is
`many_in.patch`, against `main` at 8bbd7b145, with its tests. Without the words the council plays to the letter as before.

| Word | New numbers in the corrections (`fitted.rs`) | By street |
|---|---|---|
| `several=on` | stays in against a bet with two or more others in | one each for flop, turn and river |
| `reraised=on` | stays in against a raise of his own bet | one for the three together: such spots are rare |

- The usual 13 numbers learn from every answer exactly as today. A new number says how far he is from the usual one in its own spots, and starts at 0 apart, so with nothing seen the model says the same as today.
- A model that foretells these spots better with the new number counts for more, as with every other number.
- A spot that is both counts as a raise of his own bet.
- Both words need `pull=`, don't go with `tilt=`, and no bot's name can hold them: for measuring only.
- **Checked:** all tests of `council` but the two that are switched off everywhere, and the council's tests of `search`, pass (the first patch here, 35f8af8f1, had one test too short to see the second word change a move; it plays 30 evenings now). Without the words the changed engine and
  `main`'s win the same to the last chip on four practice evenings with the real file (today's words without the plans for later moves), two at `learned` and two at real people.
- Since both words are dropped the patch needn't go into `main`.

## The rule (written before the first counted hand, pushed 00:03 UTC on 1 January in 35f8af8f1)

**1. The screen** (`screen.rs`, `screen.py`): forecasts, and the one-bet game, at today's corrections (`pull=1:1:0.03`, 64 models a kind corrected, the best 12 asked), 300 hands of notes, then 150 hands that count.

- The reader's game only had pots with one opponent, where the first word can't be seen. This one has as many as are in: whoever still has to answer our bet folds, calls or raises in his turn, a raise ends the hand for us,
  whoever is left shows down. Each kind of model prices every move by what it believes of them, the best move by the average of the four is made, and the players' own open books say what it is worth. No dice.
- Picks are made as the bot makes them: no bet or raise with a hand that beats less than 60 of 100 where the file doesn't raise, another size only by the kind that likes it least. The same with everything allowed is shown beside it.
- In our chair sits the plain real file `five`, without council, mend or thinking (the reader had a small practice file, which isn't on this machine).
- Cards 1,323,001; people 1,316,671 (`formula`, `amateur`, `learned`) and 1,317,859 (the folk's open people), evenings from 400,000 on: 72 each at `learned` and the folk, 24 each at `formula` and `amateur`, which are only shown.
- **A word goes on if it wins +0.5 bb/100 or more over today there, `learned` and the folk half and half. Under that it is dropped.** Each word is asked alone; both together are only shown. The screen is read once, when every evening is there.

**2. The ruler**, only for what goes on: `next` as it is today, with and without the word, on the same cards of evenings of 300 hands, 64 a kind, each following its own way through the hand, the folk priced in their mood of the evening.
If both words go on, both are played, each alone. Cards 1,323,002, other evenings of the same people.

- **YES** at +3 or more by 2.5 errors at `learned` and the folk together, and no loss of 2 errors at `formula` or `amateur`.
- **NO** under +1.
- **Between:** once more as many fresh evenings (cards 1,323,003), then read together, and what isn't a YES then is a NO.

**What it can't say.** The errors say that neither word is worth +1 in this game; a gain under that could be there. The game only has decisions after the flop, as if each bet were the last one. The learned people of the exam and the folk's open people are crowds we know; the exam's judging people, the held-out tables and the folk's sealed people are never touched.
Nothing here adopts a bot.

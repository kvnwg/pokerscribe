# How many are in

**Status, 1 January 2027, 00:10 UTC:** the two words are built, the rule below is written, nothing has been counted yet.

## For a five-year-old

Our bot has little pictures in its head of the people it plays with. When three people are still playing and somebody puts chips in, real people give up more often, because one of the others surely has something good. Two of the four
pictures don't know that. And when you bet and somebody says "more!", you give up at another rate than when somebody just bets; our bot writes both in the same box.

So we give it two new boxes to write in. First we look with a quick test whether the boxes change anything good. Only if they do, we let it play whole evenings.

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

## The rule (written before the first counted hand)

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

**What it can't say.** The game only has decisions after the flop, as if each bet were the last one. The learned people of the exam and the folk's open people are crowds we know; the exam's judging people, the held-out tables and the folk's sealed people are never touched.
Nothing here adopts a bot.

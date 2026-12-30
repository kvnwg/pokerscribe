# The loaded coin: where our file itself mixes two moves, the helper picks the one that weak players answer worst

**Status, 30 December 2026, 13:50 UTC: built, tried, the plan and the rule are fixed, and no counted hand has been played yet. The kit waits for six free machines** (["How to start it"](#how-to-start-it)). The
manager's order of 11:52 UTC, from the owner's brainstorm (two helpers proposed it, each by itself). $0, free machines. Cards and practice from 1,321,301 to 1,321,340. Nothing here adopts a bot.

**Like you're five.** Sometimes our book says: here it doesn't matter, throw a coin. Heads you bet, tails you wait. Against strong players both are worth the same. Against weak ones they aren't:
one of them hates bets, the other never lets go. So we let our helper look at who sits there and turn the coin to the side that hurts them most. It may only pick a side that the book itself would
have thrown often. So it can hardly do anything silly, and that is why it needn't be sure of anybody first, and needn't save up for it.

## The word

`coin=0.2`, off by default, a word of the council ([`Trial::coin`](../../../../../../engine/crates/council/src/agent.rs)). At each of our decisions, before anything else:

1. **What may be picked:** only moves that our file makes at least one time in five with this very hand at this very spot (with `coin=0.1` one time in ten).
2. **Who picks:** the same models as in today's council, with the same notes, fitted to each player as ever (`pull=`), from the first hand on. Every move is played out against each kind of
   model on the same 96 deals, and the average of the kinds decides, as in B.
3. **When it picks:** only if a move is better than the one that the die has thrown by more than one standard error, and stays better once three tenths of its worth against copies of our own file are
   weighed in (`hedge=0.3`, B's). **Else the die has decided, as before.** So the file's mix stays where the models see no clear difference.
4. **What isn't asked:** no gate, no price, no account, and nothing is written down for one. The council counts as shut, unless it is open for its own reasons.
5. **Everything after it is B** (`trim-rise-0.02`, our best bot's council since 10:54 UTC). If the council is open, it goes on from the coin's side as it always goes on from the file's move.

It stays quiet with a hand for which the file has no stored answer, and in a hand that doesn't count (`Council::hand_counts`), like the council itself. Whoever reads the bot as a strategy
sees the coin's side too: with the word a council is no longer "the file among strangers" (`Council::is_shut_to_strangers`). Tests: `engine/crates/council/tests/coin.rs`. Off, not one answer changes.

## What is given up for it

| Trade-off | What it may cost | How it is seen |
| --- | --- | --- |
| Somebody who has our file, and knows who sits at the table, can work out the coin's side. Then our mix is no secret there any more | not known, so over the line of 2 bb/100 until it is measured | The second step: the two attackers and the perfect cheat |
| Among strong players a move that the file likes one time in five may be a little worse after all | asked for: at most 0.2 | Five strong strangers, this step |
| **Our whole bot thinks on the flop, the turn and the river, and the bots of this page don't.** With `both:` the council's word stands wherever it isn't the file's own mix. So where the coin turns the file's move, the thinking isn't heard | not known | **Not by this step.** The answer shows how much is won on each street. What is won before the flop stays in the whole bot, what comes later has to be asked there |
| Time | before the flop 0.03 ms more a decision in the middle, after it 0.2 to 0.7 ms; at the slow end (99%) 3 to 8 ms more, at most 20 ms in all | Reported, no gate |

## What is played

`room` (`engine/crates/council/examples/room.rs`): 300 hands a session, every arm and the plain file on the same cards, no thinking. Three arms: **B**, **B with `coin=0.2`**, which is judged, and B with
`coin=0.1`, which is only shown. The real file `five` with its mend.

| Set | At the table | Cards | Evenings | Sessions |
| --- | --- | --- | --- | ---: |
| `two` | two weak ones of five, of each of the five kinds, beside three of a stranger | 1,321,301 to 305 | from 210,000 (folk) and 230,000 | 24 for each kind and stranger, 360 |
| `three` | three weak ones, two of a stranger | 1,321,306 to 310 | from 212,000 and 232,000 | 360 |
| `five` | five weak ones of one kind | 1,321,311 to 315 | from 214,000 and 234,000 | 8 for each, 120 |
| `strong` | five of one stranger: `small`, `second`, the outside bot | 1,321,316 to 318 | | 200 each, 600 |
| practice, never counted | | 1,321,331 to 340 | | |

The weak ones are people of the tuning range (1,316,671; the folk's open 1,317,859) on evenings that nobody has played. No judging seed, no held-out table, none of the folk's sealed people.

### The ruler, sharper in two ways

A coin turns 6 moves in a hundred, ten times as many as B changes, and one river can be worth 90 big blinds. By the old way 1,440 sessions would have shown too little. So `room` can do two new things, and
neither changes a hand that is played:

- **`--homes all`.** At every decision the council is asked what it would do for *each* move that the file may throw there, not only for the one that the dice threw. Each counts as much as the file
  throws it. The same figure without the luck of our own dice.
- **`--redeal 200`**, at the tables of five strong ones. A strong stranger is a file that remembers nothing, so we can work out exactly which cards he may hold after what he did (those who folded
  too). Each move is priced on 200 deals of such cards, not on the cards that happened to lie there. The weak ones can't all be read like that, so at their tables the real cards count, as ever.

In the practice both together made a session's figure at a strong table half as uneven, on the same hands: 25 and 13 bb/100 before, 13 and 7 now.

**What I had seen when the rule was written down:** practice only, on cards that never count: 72 sessions at five strong ones, where the coin won 5.2 ± 0.9, and about 40 at weak and mixed tables. The two
lines of the rule, +1.5 and 0.2, are the manager's and older than that. The sizes were chosen by the error and the time alone.

**Is the sharper ruler straight?** 72 practice sessions at five strong ones (`small` and the outside bot, cards 1,321,339): the cards that lay there say 1.2 ± 1.3 more than the 200 deals. So no
sign that it is bent, and if it were, then against the coin.

**And a coin that knows nothing** (the manager's question of 13:50 UTC, answered at 14:56 UTC, before any counted row was opened). `coin=0.2:blind` asks nobody. It draws the side anew, by the file's own
chances, among the same moves. So it can't win anything, and whatever the ruler shows for it is the ruler's own.

| Five strong ones, practice, cards 1,321,339 | The coin | The blind coin |
| --- | ---: | ---: |
| Sessions (half `small`, half the outside bot) | 72 | 84 |
| Decisions turned a session of 300 hands, of about 455 | 25 | 38 |
| **On 200 deals of cards they may hold, bb/100** | **+5.2 ± 0.9** | **+0.3 ± 0.6** |
| On the cards that lay there | +6.4 ± 1.6 | -0.1 ± 1.2 |
| Blinds for each turned decision | +0.60 | +0.01 |

The ruler isn't bent. What the coin wins in the practice comes from what the models know. (Neither says that it is strength against anybody: these three strangers are weaker files than ours, and none of them
answers to what the coin does.)

## The rule, fixed before the first counted hand

Read once, by `coin.py read`, when every session is there. bb/100, priced, **B with `coin=0.2` less B**, one standard error by session. The five kinds count the same, two weak and three weak the same, the
three strangers the same. "Clearly" is 2.5 standard errors.

1. **NO** if at the mixed tables (`two` and `three` together) it wins less than **+1.5**, or if what it wins there isn't clearly above zero.
2. **NO** if among five strong ones it clearly loses more than **0.2**.
3. **NO** if it clearly loses at the tables of five weak ones. (Mine: the order names those tables without a line.)
4. **YES** if none of these holds and a loss of more than 0.2 among five strong ones is ruled out: its mean less 2.5 errors is above -0.2. Then the second step comes.
5. **NOT YET** if only that last part is missing: then the strong tables get more sessions, their number by the error alone, on cards 1,321,319 to 321, and are read once more, all together.

**Noticed at 15:05 UTC, before any row was opened:** in this kit the council has all four kinds of models at every table. At `formula`, `amateur` and `learned` one or two of them come from the same maker as
the players who sit there, so the models know those people from home, and the exams leave such kinds out (`../../../small_parts/small.py`, `KINDS`). So the figures of these three flatter the coin, by how much isn't
known. `gut` and `folk` were written blind, and no kind of model comes from them. The rule stays as it was written. The answer shows `gut` and `folk` by themselves beside it.

Everything else that `read` prints decides nothing: `coin=0.1`, the streets, the hours of the evening, who was still in, chips.

**A YES adopts nothing.** It is a lead over B among bots that don't think, at tables of our own making.

## If it holds: the second step

Somebody who has our file sees the coin's side. So with the word B may give no more than this, over what it gives without:

| Who | At most |
| --- | ---: |
| The attacker LBR6-fcpa6 | 5 bb/100 more |
| The attacker LBR6-wide-T | 20 bb/100 more |
| The perfect cheat, who knows our file, our notes and our words | 2 bb/100 more |

And the question of the third trade-off: the whole bot with the word against the whole bot without it, both thinking.

### The cheat's early look (rule written at 14:30 UTC on 30 December, before its first hand)

While the machines are awaited this one is free, and in a practice of 900 deals (cards 1,321,335 to 338) the attacker `trap-all` won 0.80 ± 0.27 blinds **a hand** more from five coins than from five plain
files (`fcpa6` 0.09 ± 0.12, `trap6` 0.06 ± 0.13). That is the best of three and practice, so it proves nothing. But if it is true, the coin can't pass its second step, whatever it wins from weak players.
So the cheat is asked now, on fresh cards.

- **The council:** B with `coin=0.2`, but without credit (`credit=0`), so that its gate stays shut and only the coin plays. What an open B gives him is known (+0.4 bb/100 an evening among strangers).
- **The cheat** has our file, our words and our notes. He knows the coin's side for every hand we may hold, not our cards. The notes stand still, as in every strike of ours before. Three ways to
  strike: `trap-all`, `trap6`, `fcpa6`.
- **Table 1:** five of ours, whose notes know him from 20 hands in which he played like our file, which costs him nothing. `strike`, 20 sets of notes, 150 deals of six hands with each (cards 1,321,322; the notes
  1,321,323).
- **Table 2:** one of ours among four of the stranger `small`. `lone --strangers`, 20 sessions, 150 deals each (the cards of the notes 1,321,324, of the strikes 1,321,325).
- **What a strike is worth:** what he wins more from the coin than the same attacker from our plain file on the same deals, less how far he is behind the best of the three at the plain file.
- **The rule:** the limit is the manager's, 2 bb/100, so 0.02 blinds a hand, because the coin falls in every hand and no account shuts it. **If one of the six (three attackers, two tables) is above 0.02 by three errors, the
  coin has failed its second step.** (Three, because the worst of six is read.) If none is, nothing has been shown yet, and the full second step comes in its turn.

## How to start it

One line for each machine, in a clone of this repository, on a machine that has our best bot's file with its mend and the stranger's file of its group (as for the exams before):

```
COMMIT=<the whole commit> MACHINE=bot:1/2 BRANCH=<the machine's own branch> bash docs/research/runs/council/alone/loaded_coin/coin.sh
```

**The six machines, commit `c865442613cc689dc6f015c2736e8eb9a56ede9a`:**

| Machine | `MACHINE=` | Needs, beside `five` with its mend and its cards |
| --- | --- | --- |
| 1, 2 | `bot:1/2`, `bot:2/2` | the outside bot's small file and its cards |
| 3, 4 | `second:1/2`, `second:2/2` | the stranger `second` and its cards |
| 5, 6 | `small:1/2`, `small:2/2` | the stranger `small` and its cards |

`MACHINE`: `small`, `second` or `bot`, then which of how many machines of that group. Every group needs all of its machines. The same line goes on after a stop; `coin.sh look` says what it does. The rows are
pushed unread every 15 minutes. `coin.py whole FOLDER` says what is missing and shows no figure. A session takes about 15 seconds on a whole machine: six machines (two of each group) need about an hour
each and the build before it, nine about 42 minutes.

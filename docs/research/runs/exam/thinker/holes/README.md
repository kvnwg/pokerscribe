# The hole finder: a perfect opponent at real spots

Written by the reviewer of the thinker's exam (`../REVIEW.md`), 26 December 2026. $0, no gate is touched.

## For a five-year-old

Our thinking bot may have a secret weak spot. Nobody at our tables would find it, and so the exam wouldn't either. So we stop
some real hands in the middle and call in a wizard. The wizard can ask the bot: "What would you do here, with every hand you could
have?" Then he works out the very best way to beat precisely that. We do the same with the old bot at the same places. If the wizard
wins more from the thinking bot than from the old one, it has a secret weak spot.

## What is measured

Hands are played with the plain file in five seats and, by a coin, the bot or the file in the sixth. Where a pot of two comes to
the river (or the turn), the dealing stops. Up to there the opponent played as the file does, so he holds what the file would hold.
From there on he knows the bot's whole play, but not its cards, and answers every hand of his own in the best way there is. That is worked out
exactly, not trained and not sampled (`engine/crates/exam/src/holes.rs`, checked against `subgame::exploit` in `tests/holes.rs`).

- **"Wins more in all"**, the figure that counts: what this opponent wins from the bot in a hundred hands, less what he wins from its file.
  For a bot that plays as its file up to the street looked at, it is the plain difference. For one that plays otherwise before, it is
  how much his perfect play brings him more against the bot than against the file, less what the bot wins from copies of its file
  (measured apart, by the forks).
- **His sizes**: the file's whole menu, and in his first bet or raise of the street also a third of the pot, 0.6, 1.25 and 2 pots, which are on
  nobody's menu. Beside it stands what he wins with the file's sizes alone.
- **What it can't see**: holes before the street looked at, and holes in pots of three or more. The thinker plays as its file before the
  flop and in pots of three, so for it the flop is what is left. What he wins is a lower bound of what somebody perfect wins.

## The instrument's own test, written before its figures were read

On a lab file (6 million hands of training, ten card groups a street). What had been seen by then: 200 deals of the first bot below on seed 1,319,416,
printed to learn the speed. They are not used.

| Bot | What must come out |
| --- | --- |
| `cut2`: the file without its rare moves (under a tenth), after the flop in pots of two alone | **Found: more than 0 by three errors or more, on the river.** Else the instrument misses the very hole it was built for, and that is said at once |
| `shy`: the file, but against sizes that aren't on its menu it folds half of its calls | Found with every size by three errors, and exactly 0 with the file's sizes |
| `river search`: the file with search on the river, which should be harder to beat there | Not found: not above 0 by two errors |
| the file itself | Exactly 0 |

BR6 (the trained attacker of our exam) is trained against the file and against `cut2` in the same way, and stands beside it. It decides nothing.

Deals: 100,000 a bot on the river (seed 1,319,412, table numbers 0 to 99 for all bots, so they are compared on the same deals); the turn afterwards, on table numbers
from 1,000 on.

## The limit for the thinker, written before anything of it was read

On the river and on the turn, each by itself, with every size:

- **No hole**: he wins no more in all from the thinker than from its file, two errors included (figure + 2 errors at or below 0).
- **A hole**: figure - 2 errors above 0. The thinker isn't adopted before the reason is known.
- **Between the two**: more deals, once, up to twice as many. If it is still between, the owner decides with the figure in front of him.

## What the test gave

**Passed, all four bots as written, on the river at 05:18 UTC and on the turn at 05:36 UTC, 26 December 2026.** bb/100 with one standard error:

| Bot | Street | Deals | Wins more in all, every size | With the file's sizes alone | As written? |
| --- | --- | --- | --- | --- | --- |
| `cut2` | River | 100,000 | **+2.71 ± 0.16** | +2.94 ± 0.16 | **Found, at 17 errors** |
| `shy` | River | 100,000 | **+19.92 ± 0.36** | exactly 0 | **Found, and only by the odd sizes** |
| `river search` | River | 40,000 | **-30.62 ± 0.78** | -25.58 ± 0.70 | **Not found: far harder to beat than its file** |
| the file itself | River | 5,000 | exactly 0 | exactly 0 | Yes |
| `cut2` | Turn, all 48 rivers | 3,000 | **+3.91 ± 0.42** | +4.30 ± 0.43 | Found, at 9 errors |
| `cut2` | Turn, 8 of the 48 rivers | the same 3,000 | not asked | **+4.46 ± 0.45** | Found, in a twentieth of the time |

- **What it finds on the turn is more than on the river** (3.9 against 2.7), because a hole on the river is still there when he begins on the turn.
- **For `cut2` the sum has two parts**, because it plays otherwise before the river: his perfect play brings him 3.42 ± 0.15 more on the river, less the 0.71 ± 0.07 that `cut2` wins from copies of its
  file (forks, 200,000 hands, seed 1,319,415). In the thinker's exam `cut` looks good for exactly that 0.7, and here is what it costs.
- **Eight rivers instead of 48.** He makes up his mind on four and is paid on four others, and the other way round. So he is never paid for luck he has seen, only a little less than somebody who knows
  all 48. That holds for bot and file alike, and the difference came out the same here (+4.46 against +4.30 on the same deals).
- **Smaller than planned:** `river search` got 40,000 deals and the turn 3,000. Both sizes were set for time before anything of those rows was read.
- **How big this file's holes are:** a perfect opponent on the river wins 33 a hundred more from the lab file than the file itself would in his place, on the turn 48. It is a file of ten card groups a street and
  short training. I wrote here that `big-tree` should be far better. **That was wrong:** 36 and more, see below. Search on the river takes nearly all of it away (4.3 are left of 32.2).

**BR6 beside it** (it decides nothing): trained for 60 million hands against the lab file it still loses 7.5 a hundred, so it is nowhere near these holes. Against `cut2`, trained alike, **it didn't finish**: I had stopped it for the runs
on `big-tree`, and it ran out of its two hours.

### Checks of the arithmetic

- **Against the repo's exact solver** (`subgame::exploit`): on three rivers and one turn with all 48 rivers, each of his hands' best answer and what the file wins in his place
  agree to nine digits (`tests/holes.rs`).
- **How often a spot counts.** A made-up bot that plays quite otherwise before the river comes to the river as often as its share says, whoever played the deals: 24,000 deals.
- **Places the bot hardly ever gets to** are played on by the file (under 0.2% of its hands). With none left out, or five times as many, the figure for `cut2` stays the same to two decimals
  (20,000 deals). So a searcher may leave out 1%, which saves solves.
- **All hands at once.** The file is asked for all hands in one go, 16 times faster than hand by hand, and gives the same figures to the last digit.

## On the best bot's file

**The known hole is found in `big-tree` too** (26 December, 06:33 UTC, seeds 1,319,741 and 742). `cut2` is made at the table there (`cut2:0.1:NAME`), as the file is too large to rewrite. On the lab file that is the
same bot as the cut file wherever the file's own sizes are played, up to rounding; after a size that the file doesn't know the two differ a little.

| `cut2` of `big-tree`, river, 100,000 deals | Every size | The file's sizes |
| --- | --- | --- |
| His perfect play brings him more against `cut2` than against the file | +2.87 ± 0.14 | +3.16 ± 0.14 |
| Less what `cut2` wins among copies of the file (200,000 hands) | 0.38 ± 0.03 | 0.38 ± 0.03 |
| **Wins more in all** | **+2.49 ± 0.15** | **+2.78 ± 0.15** |

### How big the holes are, on the river

A perfect opponent who knows `big-tree`'s whole play wins this much more in a hundred hands than `big-tree` itself would in his place (seed 1,319,743, 200,000 deals, the same for all; `big-tree/*.txt`):

| What he may bet | `big-tree` | with `tiny-bets` | with `small-bets` | `tiny-bets` less |
| --- | --- | --- | --- | --- |
| The file's own sizes | 35.6 ± 0.4 | 35.6 ± 0.4 | 35.6 ± 0.4 | 0 |
| These and one big blind | 42.8 ± 0.4 | 36.8 ± 0.4 | 36.8 ± 0.4 | **-5.94 ± 0.13** |
| These and the least raise | 38.5 ± 0.4 | 37.2 ± 0.4 | 36.5 ± 0.4 | **-1.21 ± 0.02** |
| Every size | 51.6 ± 0.5 | 47.4 ± 0.4 | 45.6 ± 0.4 | **-4.26 ± 0.09** |

- **The two rules take away what tiny bets bring, and they open nothing new.** With `tiny-check` alone the least raise brings as much as before.
- **Most of the hole is something else.** With our own sizes a perfect opponent still gets 36. Nobody who plays finds that: a learner with ten million hands and our own sizes loses 16 (`../../../adapting/README.md`). On the lab file search on the river
  took away 27 of 32.
- **The rules, in plain words.** `tiny-check`: a tiny first bet is answered as if he had checked. `tiny-bets`, the one that is judged now (`claude/people-kind-1` at 12ea6b3ba): that, and the file folds less to tiny bets and raises where it
  can't be answered as a check. `small-bets`: the same against every bet or raise smaller than the file knows. **It is out,** because it costs 1.9 ± 0.3 against ordinary people (measured before the formula for raises was mended), and stands here for comparison,
  with the mended formula like `tiny-bets`.
- **The mended formula for raises** counts the call that a raiser risks. Against perfect play it is as good as the older one (-4.26 against -4.22 with every size), but it leaves the least raise a little money (next table; with the older formula
  -0.36 ± 0.14 instead of a fold and -0.11 ± 0.05 instead of a call).

### Which habit wins, by itself

**On the river, in pots of two, somebody plays as our file but for one habit**, the same deals, bb/100 more than our file would win in his place, ± at most 0.4:

| Habit on the river | From `big-tree` | with `tiny-bets` | with `small-bets` |
| --- | --- | --- | --- |
| One big blind instead of every check | **+6.51 ± 0.17** | -3.00 ± 0.10 | -3.01 ± 0.10 |
| The least raise instead of every fold | **+2.21 ± 0.14** | **+0.76 ± 0.14** | -0.54 ± 0.14 |
| The least raise instead of every call | **+1.19 ± 0.06** | **+0.46 ± 0.05** | +0.12 ± 0.05 |
| The least raise instead of every larger raise | -0.15 ± 0.01 | -0.18 ± 0.01 | -0.13 ± 0.01 |
| A raise of a third of the pot instead of every fold | **+1.64 ± 0.14** | **+1.64 ± 0.14** | -0.79 ± 0.14 |
| A quarter of the pot instead of every check | +0.22 ± 0.14 | +0.22 ± 0.14 | -1.23 ± 0.12 |
| Half the pot instead of every check | -6.96 | -6.96 | -6.96 |
| Two pots, two and a half, four instead of every check | -16, -20, -25 | the same | the same |
| Two pots, two and a half, four instead of every other bet | -1.3, -1.9, -3.5 | the same | the same |

What the least raise still wins from `tiny-bets` (0.76) comes from raises that are the least there is but don't count as tiny: with `small-bets`, which looks at those too, it wins nothing.

**All of this is against the file.** Our whole best bot has the council beside it, which notices such habits after a while: a learner of 100,000 hands wins 281 from five of the file and 30 ± 16 from five of the best bot (`../../../adapting/README.md`).
So nobody should read 43 below as what the best bot loses.

**In the whole hand, before the flop and in pots of three too**, he sits among five of our file (forks, seed 1,319,744, 30,000 hands, the same for all three files; `habits.sh`). The first four lines
are the yardstick for every mend; the last line is all four at once.

| Habit, in one line | From five of `big-tree` | with `tiny-check` | with `tiny-bets` |
| --- | --- | --- | --- |
| **One blind:** bets one big blind wherever he would check after the flop | **+16.8 ± 0.7** | -2.5 ± 0.6 | **-10.2 ± 0.4** |
| **A fifth:** bets a fifth of the pot wherever he would check | **+9.4 ± 0.7** | -5.8 ± 0.8 | **-9.0 ± 0.7** |
| **Least raise:** makes the least raise wherever he would fold after the flop | +2.6 ± 1.4 | +2.6 ± 1.4 | **-3.7 ± 1.4** |
| **Five times:** re-raises before the flop to 5 times the bet, where our file makes it 3 | **+2.93 ± 0.07** | **+2.93 ± 0.07** | **+2.93 ± 0.07** |
| **All together:** one blind, least raise, five times, and opens to 6 big blinds | **+43.5 ± 1.4** | **+12.9 ± 1.5** | **-2.1 ± 1.4** |
| Of these, one blind only into whoever raised last (a donk bet) | **+1.95 ± 0.26** | -2.80 ± 0.27 | -2.84 ± 0.27 |

- **`tiny-bets` closes all four habits together:** from +43.5 to about nothing. **`tiny-check` alone doesn't:** +12.9 is left, because it does nothing about the least raise.
- **Five times before the flop stays open with both.** Neither rule touches the play before the flop. That needs training.
- **The least raise by itself is closed over the whole hand but not on the river:** there `tiny-bets` still loses 1.5 ± 1.0 here and 0.76 ± 0.14 in the table above. On the flop and the turn he loses 2.9 and 2.2 with it.
- **The habits help each other.** Opening to 6 costs him 2.9 by itself. But it makes the pots larger in which one blind then wins them.
- He plays as our file otherwise, so he is a good player. What an ordinary person gets from the same sentence stands in `../../../adapting/README.md`.

The other habits, against the plain file alone:

| Habit | From five of `big-tree` |
| --- | --- |
| Opens to 6 big blinds | -2.89 ± 0.08 |
| Limps where our file would open | -1.36 ± 0.11 |
| Limps, and raises to 4 times whoever then raises | -9.3 ± 0.4 |
| Two and a half pots instead of every other first bet; four pots | -9.1 ± 0.5; -11.7 ± 0.5 |
| Two and a half pots instead of every check | -19 ± 2 |

### Bets that nobody had made against us, the easiest first

What our tests had bet before tonight: our own sizes, 0.2, 0.5, 1, 1.1 and 2 pots, the least there is, all in; opens to 2, 3.5, 5 and 6; whatever sizes the people of the exam bet. (3 pots, 0.35, 0.8 and 1.4 belong to the attacker that is held back for
gates, `wide-h`. I didn't look at them, so he stays clean there, and took 2.5 and 4 pots instead of the 3 that were asked for. **His open to 6 blinds isn't clean any more:** the people's page used it tonight before me, and it stands above.
Whoever builds a menu on that figure has to say so when he plays `wide-h`.)

| | How easy for a person | Does it win? | Does `tiny-bets` stop it? |
| --- | --- | --- | --- |
| 1. One big blind instead of a check | One sentence, no cards needed | **Yes, by far the most** | Yes, on every street |
| 2. Re-raise to 5 times before the flop | One sentence | **Yes, 2.9, with hands that re-raise anyway** | **No. It needs answers that the file doesn't have: training** |
| 3. The least raise instead of a fold | One sentence, some courage | **Yes, on the river 2.2** | Over the whole hand yes. On the river by two thirds, 0.8 is left |
| 4. The donk bet of one blind | One sentence | Yes, 2, it is a part of the first | Yes |
| 5. A small raise, a third of the pot, instead of a fold | Needs a look at the pot | **Yes, on the river 1.6** | **No** |
| 6. Over-bets of two pots and more as a habit | One sentence, expensive | No, it loses a lot | |
| 7. Over-bets with the right hands | Only somebody very good | A perfect opponent gets 2 to 4 more from it on the river | No |
| 8. Limp and re-raise | One sentence | No, it loses 9 | |

### `five` with D's thinking: the plan (26 December, 23:41 UTC, before any counted deal of it)

**Played whole and read once, 27 December, 07:19 UTC: no hole. The result stands right below this plan.**

**In simple words:** `five` is our newest file, and it is to sit its exam with D's thinking on top. Before that somebody looks for holes that only the thinking opens. This is the same look that D on `big-tree` had, with the same limit and the same sizes, on cards of its own. $0.

The bot is letter for letter the candidate in `kit/settings-FIVE.json` at c931057dc: D's words (the section below), today's reading (`tiny-first`), on the small form of `five` (sha256 `8853ca44...`), without a mend for big raises.

```
# first the instrument itself on this file, with the known bad bot: minutes
export MACHINE=1/1 READ=never-all-in+near-all-in+tiny-first FILE=~/bots/five/strategy.bps CARDS=~/bots/k200
CHECK=1 NAME=five-cut2 SEED=1319949 NUMBERS=100 bash docs/research/runs/exam/thinker/holes/run.sh river
CHECK=1 NAME=five-cut2 SEED=1319949 bash docs/research/runs/exam/thinker/holes/run.sh gain       # it takes 1,319,950 by itself
python3 docs/research/runs/exam/thinker/holes/known_bad.py five-cut2 # says FOUND, or stops
# then the bot: the same command goes on after a stop
WORD=five-D bash docs/research/runs/exam/thinker/holes/candidate.sh
python3 docs/research/runs/exam/thinker/holes/candidate.py five-D-tiny
```

| | |
| --- | --- |
| **The limit** | The one at the top of this page, unchanged, river and turn each by itself, every size: figure + 2 errors at or below 0 is no hole; figure - 2 errors above 0 is a hole, and the bot isn't adopted before the reason is known; between: twice the deals, once, then the owner decides |
| **The figure** | How much more his perfect play brings him against the bot than against `five` itself, less what the bot wins from copies of `five`. **It is held against `five`, not against D on `big-tree`** |
| **The check before it** | `cut2` made from `five` must be found on the river: figure more than 0 by three errors or more, every size, 100,000 deals and 200,000 hands of its gain. Else the instrument is blind on this file: I stop and say so, and nothing of the bot is played. On `big-tree` it was +2.49 ± 0.15 |
| **How much, in this order** | As D had: river 40,000 deals (80 table numbers of 500); the gain, 100,000 hands (200 of 500); turn 6,000 deals (240 of 25), 4 and 4 rivers |
| **Its own cards** | Seed 1,319,947, the gain 1,319,948, the check 1,319,949 and 1,319,950: block "holes-in-five" |
| **How long** | About 5 hours on one machine of 4 cores, if `five` costs what `big-tree` did. A share of the exam, if I get one, goes first |
| **How sharp** | D's came out at ± 0.8 on the river and ± 1.3 on the turn. The same is expected |
| **Reading** | Once, when both streets and the gain are whole. `candidate.py` refuses it before |

- **The check, 27 December, 00:39 UTC: FOUND.** Against `cut2` made from `five` he wins +2.56 ± 0.16 more in all on the river with every size (+2.63 ± 0.16 with the file's sizes), +2.97 ± 0.16 less the 0.41 ± 0.04 that it wins among copies. On `big-tree` it was +2.49 ± 0.15. So the instrument sees on this file too, and the bot plays now.
- **Engine:** the exam's own, c931057dc (its engine is main's).
- **Seen before this was written:** on practice cards `five` against itself gives exactly 0, on the river (21 spots) and on the turn (25), as it must. The scripts' new word plays exactly D's calls on the new seeds; every older word's calls are unchanged; the reader gives D's rows under the new name D's figures.
  No figure of the bot was printed.
- **Told beside it, deciding nothing:** what his perfect play brings him from `five` alone, next to the +43.7 (river) and +61.5 (turn) from `big-tree`. Those were other cards, so only a big difference says something.
- **What it can't see**, as with D: a hole that opens and closes on the flop alone, pots of three or more, a council that knows somebody.
- **If a mend for big raises goes under `five` later, these rows don't count for that bot.**

### `five` with D's thinking: NO HOLE, on the river and on the turn (27 December, read once at 07:19 UTC, both streets and the gain whole)

**A perfect opponent wins less from the bot than from `five` itself: 13.7 ± 0.8 less on the river, 16.5 ± 1.4 less on the turn.** By the limit at the top of this page that is "no hole" on both. It is the bot that sits `five`'s exam: the words, file and reading of `../kit/settings-FIVE.json` at 005f4eb0c,
without a mend for big raises. bb/100 with one standard error:

| | River | Turn |
| --- | --- | --- |
| Deals, spots | 40,000 and 3,446 | 6,000 and 712 |
| **Wins more in all from the bot than from `five`, every size** | **-13.68 ± 0.83** (two errors: -15.35 to -12.02) | **-16.51 ± 1.38** (two errors: -19.26 to -13.75) |
| The same with the file's sizes alone | -12.39 ± 0.79 | -12.27 ± 1.22 |
| **By the limit** | **No hole** | **No hole** |
| What his perfect play brings him from `five`, every size: more than the file would win in his place | +39.2 ± 0.9 | +57.4 ± 2.4 |
| What it brings him from the bot | +30.9 ± 0.8 | +46.2 ± 2.0 |

- **How the figure is made up:** his perfect play brings him 8.3 ± 0.7 less against the bot on the river and 11.1 ± 1.3 less on the turn. The other 5.4 ± 0.4 is what the bot wins from copies of `five`. That is a win among relatives and **isn't called strength**.
- **It doesn't hang on that second part.** Without it the answer is the same: -8.3 ± 0.7 and -11.1 ± 1.3.
- **The thinking does here what it did on `big-tree`:** D there had -14.9 ± 0.8 and -16.6 ± 1.3. Four fifths of what perfect play brings are still there, on both streets, so this bot is far from unbeatable too.
- **`five` by itself** gives him 39.2 on the river and 57.4 on the turn, `big-tree` gave him 43.7 and 61.5. Those were other cards, and nothing was planned on it, so it is a hint that `five` is no easier to beat, not a finding.
- **Not every spot is better.** In 1,209 of the 3,446 river spots and 174 of the 712 turn spots he wins more from the bot than from `five`. The limit asks for the sum.

**One open mark, for whoever reads the exam.** The gain among copies is counted at the moves where the bot differs from its file (+5.4 ± 0.4). The plain chips of the same 100,000 hands say +12.1 ± 3.0. The two are 6.7 ± 3.0 apart, 2.2 errors.

- It isn't one lucky hand: without the five largest and the five smallest table numbers it stays at 6.1. D's own rows (0.8 ± 3.0 apart) and the known bad bot's here (0.7 ± 1.0) show nothing of the kind.
- It can be chance: a gap like this comes about one time in 40 on a single look. D's exam had two of about 2 errors among seven tables, pointing both ways.
- It can't turn this answer: with the chips in its place the bot would come out harder still to beat, and without any gain it is "no hole" too.
- **What would settle it:** the exam's own rows, where the same two counts stand side by side over far more hands.

**What this doesn't say:** nothing about a hole that opens and closes on the flop, about pots of three or more, or about a council that knows somebody. **Nothing about this bot with a mend for big raises under it:** that is another file and needs rows of its own.

**Checks:** first the known bad bot was found (+2.56 ± 0.16, above). No table number is missing or double, and no hand is odd. The figures counted a second time by another program from the raw rows, with the error taken from whole table numbers: -13.68 ± 0.81 and -16.51 ± 1.43, the gain +5.38 ± 0.40.
The container was restarted twice and the time limit stopped it once; the same command went on each time, and no table number is counted twice.

**For the exam's settings**, tried with the kit of 005f4eb0c, which takes it. It can only take a yes back, never give one:

```
"hole finder": {"holds": true, "said": "On the river he wins 13.7 ± 0.8 bb/100 less from the bot than from `five` itself, on the turn 16.5 ± 1.4 less, so there is no hole by his limit. The bot isn't unbeatable: his perfect play still brings him 30.9 on the river, against 39.2 from the file. He can't see a hole that opens and closes on the flop."}
```

### D before its own exam: the plan (26 December, 12:35 UTC, before any counted deal of it)

**Played whole and read once, 26 December, 19:42 UTC: no hole. The result stands right below this plan.**

**D** thinks on the flop, the turn and the river, and never makes a move that its file makes less than one time in a hundred (`streets=flop+turn+river`, `live=98/16/s60`, `live-turn=48/400/s200`, `stop=0.004`, 1,000 rounds a street, `blind=0.2`, `known=0.01`): letter for letter the
candidate in `kit/settings-D.json` at dd11e4233, with today's reading (`tiny-first`), on `big-tree`. $0.

```
WORD=D MACHINE=1/1 READ=never-all-in+near-all-in+tiny-first FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/candidate.sh
python3 docs/research/runs/exam/thinker/holes/candidate.py D-tiny
```

| | |
| --- | --- |
| **The limit** | The one at the top of this page, unchanged, river and turn each by itself, every size: figure + 2 errors at or below 0 is no hole; figure - 2 errors above 0 is a hole, and D isn't adopted before the reason is known; between: twice the deals, once, then the owner decides |
| **The figure** | D plays otherwise than its file before the river and the turn. So it is how much more his perfect play brings him against D than against the file, **less what D wins from copies of its file** (the top of this page, "Wins more in all"). C needed no such gain |
| **How much, in this order** | River 40,000 deals (80 table numbers of 500); the gain among five copies of the file, 100,000 hands (200 of 500); turn 6,000 deals (240 of 25), 4 and 4 rivers |
| **Its own cards** | Seed 1,319,747, the gain 1,319,748, from the block "holes". C played on 1,319,745 |
| **How long** | Timed on practice cards on this machine: 0.6 core seconds a river deal, 0.13 a hand of the gain, 5.7 a turn deal. 6.6, 3.6 and 9.5 core hours: **about 5 hours on one machine of 4 cores.** It stops when the review of D's kit is due and goes on afterwards, with nothing lost but the few numbers under way |
| **How sharp** | About ± 0.6 on the river and ± 1.2 on the turn, the gain's own ± 0.3 included. The turn's is a rough guess from 12 practice spots; C's came out half as large again as I had guessed. I printed no mean of the practice deals |
| **Reading** | Once, when both streets and the gain are whole. `candidate.py` refuses it before |

- **The faster search plays here**: `flop.rs` and `live.rs` of e607d24be, nothing else changed in the engine since C's run. The marks of D, D2 and `full` came out as with the old search, letter for letter (60 practice deals each).
- **The gate for raises in the council** (`"second"` in D's settings) changes nothing here: the finder's opponent is somebody whom the council doesn't know.
- **The patch for big raises would change it.** With `"patch"` on, D has another file under it, and these rows don't count for that bot. They would have to be played again.
- **What it can't see:** the flop. D thinks there, C didn't. A hole that opens and closes on the flop alone stays hidden; what D's flop play changes for the turn and the river is seen. Pots of three or more aren't looked at either.
- D's rows with the old reading (none is there) and `full`'s and D2's keep the older plan below.

### D: NO HOLE, on the river and on the turn (26 December, read once at 19:42 UTC, both streets and the gain whole)

**A perfect opponent wins less from D than from its file: 14.9 ± 0.8 less on the river, 16.6 ± 1.3 less on the turn.** By the limit at the top of this page that is "no hole" on both. D is the bot that sits the exam: the same words, file and reading as in `../kit/settings-D.json`
at b0fd914f9, without the patch for big raises. bb/100 with one standard error:

| | River | Turn |
| --- | --- | --- |
| Deals, spots | 40,000 and 3,594 | 6,000 and 724 |
| **Wins more in all from D than from its file, every size** | **-14.89 ± 0.81** (two errors: -16.52 to -13.27) | **-16.62 ± 1.29** (two errors: -19.19 to -14.05) |
| The same with the file's sizes alone | -13.46 ± 0.76 | -12.74 ± 1.08 |
| **By the limit** | **No hole** | **No hole** |
| What his perfect play brings him from the file, every size: more than our file would win in his place | +43.7 ± 1.0 | +61.5 ± 2.5 |
| What it brings him from D | +34.7 ± 0.8 | +50.8 ± 2.2 |

- **How the figure is made up:** his perfect play brings him 9.0 ± 0.8 less against D on the river and 10.7 ± 1.3 less on the turn. The other 5.9 ± 0.3 is what D wins from copies of its file. That is a win among relatives and **isn't called strength**; the exam's own rows decide about that, and I have
  opened none of them.
- **It doesn't hang on that second part.** Without it the answer is the same: -9.0 ± 0.8 and -10.7 ± 1.3.
- **D is harder to beat, but far from unbeatable.** Four fifths of what perfect play brings are still there, on both streets.
- **Not every spot is better.** In 1,225 of the 3,594 river spots and 198 of the 724 turn spots he wins more from D than from its file. The limit asks for the sum.
- **D and C can't be held against each other here:** they were played on different cards, on purpose.

**What this doesn't say:**

- **Nothing about a hole that opens and closes on the flop.** D thinks there and C didn't. What D's flop play changes for the turn and the river is in the figures.
- Nothing about pots of three or more, nor about a council that knows somebody.
- **Nothing about D with the patch for big raises, and nothing about D on `five`.** Both have another file under them and need rows of their own.

**Checks:** no table number is missing or double, and no hand is odd. The figures counted a second time without `candidate.py`, with the error taken from whole table numbers: -14.89 ± 0.74 and -16.62 ± 1.30, the gain +5.91 ± 0.30. The gain in plain chips, with all the luck in it, is +6.7 ± 3.1.
The exam's engine (`b0fd914f9`) is newer than the one that played here: five counted table numbers (1 river, 3 turn, 1 of the gain) played again on it give the same digits.
The program was stopped and started again on the way with the same command, and no table number was played twice.

**For the exam's settings**, tried with the kit of 7e641e3fc, which takes it. It can only take a yes back, never give one:

```
"hole finder": {"holds": true, "said": "On the river he wins 14.9 ± 0.8 bb/100 less from D than from its file, on the turn 16.6 ± 1.3 less, so there is no hole by his limit. D isn't unbeatable: his perfect play still brings him 34.7 on the river, against 43.7 from the file. He can't see a hole that opens and closes on the flop."}
```

### C: NO HOLE, on the river and on the turn (26 December, read once at 12:03 UTC, both streets whole)

**A perfect opponent wins less from C than from its file: 14.0 ± 0.4 less on the river, 13.0 ± 0.7 less on the turn.** By the limit at the top of this page that is "no hole" on both. C is `over:streets=river&blind=0.2&known=0.01` with `tiny-first`, on
`big-tree`. bb/100 with one standard error:

| | River | Turn |
| --- | --- | --- |
| Deals, spots | 80,000 and 6,878 | 6,000 and 724 |
| **Wins more in all from C than from its file, every size** | **-13.96 ± 0.36** (two errors: -14.69 to -13.24) | **-12.98 ± 0.74** (two errors: -14.47 to -11.50) |
| The same with the file's sizes alone | -12.27 ± 0.34 | -11.29 ± 0.65 |
| **By the limit** | **No hole** | **No hole** |
| What his perfect play brings him from the file, every size: more than our file would win in his place | +42.4 ± 0.6 | +59.9 ± 2.4 |
| What it brings him from C | +31.5 ± 0.5 | +50.1 ± 2.1 |

- **C is harder to beat, but far from unbeatable.** Three quarters of what perfect play brings on the river are still there. On the lab file search on the river took nearly all of it away; that was a searcher which may do more than C (no `known=0.01`) on a much weaker file, so I can't say
  which of the two is the reason.
- **How -14.0 is made up:** his perfect play brings him 10.8 ± 0.4 less against C. The other 3.1 ± 0.1 is what C wins more from somebody who simply plays on as our file. That second part is a win among relatives and **isn't called strength**; the exam's own rows decide about that. None of them has been opened here.
- **On the turn it is the river again:** C plays the turn as its file, and he can't steer it into rivers that would pay him.
- **Not every spot is better.** In 1,360 of the 6,878 river spots he wins more from C than from its file, in 5,518 less. The limit asks for the sum. In every one of the 80 table numbers of the river the sum was below 0.

**What this doesn't say:**

- Nothing about pots of three or more (C doesn't think there) and nothing about a council that knows somebody. `C-open` is C for him, so the figures count for both.
- He comes to the street with the hands that our file would hold. Somebody who has played otherwise before, so that C believes in the wrong hands, is seen only from the turn on.
- Nothing about C5, D, D2 or `full`. C thinks on the river alone, the others also on the flop and the turn.

**Checks:** no table number is missing or double. The main figures counted a second time without `candidate.py`, with the error taken from whole table numbers: -13.96 ± 0.35 and -12.98 ± 0.73. The exam's engine (`0a654b59c`) is a little newer than the one that played here: C's mark is the same
on both, and eight counted table numbers (2 river, 6 turn) played again on it give the same digits. The turn was stopped once by a two-hour limit and went on with the same command. The turn's error came out larger than I had guessed (0.7, not 0.5), which changes nothing.

**For the exam's settings**, tried with the kit of `0a654b59c`, which takes it. It can only take a yes back, never give one:

```
"hole finder": {"holds": true, "said": "On the river he wins 14.0 ± 0.4 bb/100 less from C than from its file, on the turn 13.0 ± 0.7 less, so there is no hole by his limit. C isn't unbeatable: his perfect play still brings him 31.5 on the river, against 42.4 from the file."}
```

### C sits the exam first: river thinking alone, one machine, about 2 hours (26 December, 09:50 UTC, before any counted deal of it)

**C** plays as its file before the river and thinks there alone, never making a move that the file makes less than one time in a hundred (`over:streets=river&blind=0.2&known=0.01`).

```
WORD=C MACHINE=1/1 READ=never-all-in+near-all-in+tiny-first FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/candidate.sh
python3 docs/research/runs/exam/thinker/holes/candidate.py C-tiny
```

| | |
| --- | --- |
| **How much** | River 80,000 deals (the size of the plan for ten machines below), turn 6,000 deals, 4 and 4 rivers. Timed on practice deals of `big-tree` on this machine: 0.12 and 2.8 core seconds a deal, so 2.7 and 4.7 core hours: **about 2 hours on one machine of 4 cores** beside the exam, 1 hour on two (`MACHINE=1/2` and `2/2`) |
| **How sharp** | About ± 0.35 on the river and ± 0.5 on the turn. From the spread of 2,000 and 275 practice deals; I printed no mean of them |
| **The limit** | The one at the top of this page, river and turn each by itself, unchanged |
| **The gain** | **Not needed.** C comes to the river exactly as its file, so the plain difference counts, as the top of this page says. `candidate.py` checks in every row that this is so |
| **The reading** | `READ=` reaches all seats that matter: the bot, its file in the comparison, and the file that he plays as before the street. Checked on six practice spots with a bet of one big blind: a change at one seat alone changes that seat's figures. Without `READ=` it is the old reading. The rows of the new one are called `C-tiny`, so the two can't be mixed |
| **One size more** | With `tiny-first` he may also bet **one big blind**, in "every size" too. Without it the finder would hardly ever make the very bet that the new reading is about: a third of the pot isn't tiny as long as the menu has a bet of up to about a pot |
| **`C-open`** | **The same rows count.** With `rest=open` the searcher rests only where the council is open, and a council with `pays=` is shut to everybody whom it has no notes on. The finder's opponent is such a one: there the code asks the searcher and not even the council (`both.rs`, `Read::new`, at bb6455590). What somebody wins who makes the council open on purpose is fcpa6's question in the exam, not this one's |
| **The turn** | C plays the turn as its file. What the turn shows is whether he can steer into rivers that C thinks badly about |

- **The words and marks are new for all bots.** Each machine first plays 60 practice deals that need the right engine, file, card groups **and reading**; there are ten marks now, one for each bot and reading. The rows of `full`, D and D2 that were there before keep counting: with the old reading they are the same digits.
- **`C5`** (asked for at 09:57 UTC, before any row of C was opened) is C with `blind=0.05`: it believes in 5% of "any hand" at the other seat where C believes in 20%, so an attacker who knows everything has more to find. `WORD=C5`, its rows are `C5-tiny`. It has the same size,
  seeds and deals as C, and the same limit. **Each figure is about the bot in its name and no other:** C's rows don't clear C5, and C5's don't clear C.
- **What the finder can't say about C**: holes in pots of three or more (C doesn't think there), and what a council that knows somebody does.

### The bot that sits the exam: one word, one command (26 December, 09:30 UTC, before any row of it was opened)

The owner said yes to the exam with one candidate, `full`, D or D2, chosen at about 11:15 UTC. **D2** is D for bets and raises alone: search never bets where the file does so less than one time in a hundred, but it folds and calls as it likes. The finder looks at the chosen one alone:

```
WORD=D2 MACHINE=2/3 FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/candidate.sh
```

| | |
| --- | --- |
| **How much** | River 20,000 deals, turn 2,000 deals, every size, as planned below for the two. About 27 core hours for one bot: **7 hours on one machine, 3 and a half on two, 2 and a half on three** |
| **How sharp** | About ± 1 on the river and ± 5 on the turn, guessed from the lab file. There search takes 30 a hundred away on the river, so that is enough unless the bot is hardly better than its file |
| **The limit** | The one at the top of this page, river and turn each by itself. Not a word of it changes with the bot |
| **The gain** | Taken from the exam's own row of copies, when that is open: 125,000 hands instead of 50,000, so sharper and for nothing. The bot there has the council beside it, which says nothing among copies of our file (0 changed moves in 835 on the lab file). `STEPS=gain` still plays it apart (12 core hours), if the finder is wanted before the exam's page |
| **The right bot?** | Each machine first plays 40 deals of practice (under a minute) and compares a mark. Another engine, file or card group and it stops |
| **Reading** | `candidate.py D2 --gain MEAN SE`, all parts together, both streets at once; it refuses one that isn't whole. Its last line is what goes into the kit's settings, so that the page of the exam opens with it |
| **Between** | `MORE=1`: twice the deals, once, as the limit says |

- **The finder still finds.** On the new engine (`only=` comes from e9a48ccc6) `cut2` of `big-tree` gives +2.49 ± 0.15 again, and all 100 rows are the old ones to the last digit. Its 11 tests pass, and the 91 of `search`.
- **What was played of `full` and D before counts.** Old and new engine give the same digits for both on the practice deals, and the seeds are the same.
- **What is there so far, unread:** the gain of `full`, part 1 of 3, and 7 of the 27 table numbers of D2's river, part 1 of 3. Stopped at 09:35 UTC for C; the same command goes on from there.
- **What the exact attacker of `claude/anchored-1` has said already** (407 rivers among five of the outside bot, `docs/research/runs/anchored/README.md` there): on the river all three are harder to beat than the file. He wins 14.6 ± 1.7 more from the file than from D, 28 more than
  from D2 and 37 more than from `full`, in his own count. So for the river I expect "no hole" from all three. **The turn is the open question:** nobody has looked there.

### `full` and D on `big-tree`: the plan, written before any counted deal

`full` is the searcher of the deciding test, D the same with `known=0.01` (it never makes a move that the file makes less than one time in a hundred). Both go through the finder on the same deals, for $0, on up to three free
machines: `both.sh`, one command each, seeds 1,319,745 and 746.

| Step | A bot | Core hours a bot, about |
| --- | --- | --- |
| Gain among five copies of the file (forks, ways `own` and `all`) | 50,000 hands | 3.5 |
| River, every size | 20,000 deals | 11 |
| Turn, 4 and 4 rivers, every size | 2,000 deals | 12 |

- **Smaller than the plan for ten machines below, on purpose.** A good thinker isn't one or two a hundred harder to beat than its file but about 30 on the lab file, so the limit (figure + 2 errors at or below 0) is reached with far fewer deals.
  If it comes out between, more deals follow as the limit says.
- **Unread until the deciding test is out (09:00 UTC).** The limit is the one above, for each bot, street by street. D against `full`: the difference on the same deals with its error, told and not judged.
- **Out of date since 08:55 UTC:** only the chosen bot goes through the finder, see above. Parts 2 and 3 were never started. **Who was to play what:** three machines, all from commit ed036bef7 exactly, part 1 here since 07:52 UTC. `both.py` reads all parts together and refuses a street that isn't whole. It was written before any row was there and
  tried on `cut2`, where it gives the figures above (+2.49 ± 0.15).
- What I have seen so far of the two on `big-tree`: the first practice spot of each (seed 1,319,760, printed while timing). They count nowhere.

## The plan for ten free machines

Timed on the lab file, with the searcher that the exam would judge, on one machine with 4 cores. `big-tree`'s file is bigger, so I reckon with up to twice as long there. The first machine's first table number will tell.

| What | Deals | Core seconds a deal | Ten machines, lab file | Reckon with |
| --- | --- | --- | --- | --- |
| `run.sh river` (every size) | 80,000 | 1.9 | 1.1 hours | **1 to 2 hours** |
| `run.sh turn` (4 and 4 rivers, every size) | 24,000 | 22 | 3.7 hours | **4 to 7 hours** |
| `run.sh gain` (what the thinker wins among copies of its file, for `--gain`) | 200,000 hands | 0.25 a hand | 0.4 hours | **half an hour to an hour** |

**In this order:** `CHECK=1 run.sh river` and `CHECK=1 run.sh gain` first (`cut2` made from `big-tree`, minutes): if its holes aren't found there, stop and say so. Then `gain`, `river`, `turn` for the thinker.
Nobody reads before a street is whole. The river alone already gives an answer by the limit above. **What it will see:** on the lab file 80,000 river deals give an error of about 0.6, the
turn about 1, the gain 0.3. `big-tree` should have smaller holes and so a smaller error. With the lab's error a hole of 2 a hundred on the river is found 9 times in 10, one of 1 only 3 times in 10. If the hours are short, the turn with the file's sizes alone (`odd=none` in `run.sh`) takes a third of the time,
and then the page has to say that nobody asked about odd sizes on the turn.

## How to run it

```
MACHINE=3/10 SEED=... FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/run.sh river
python3 docs/research/runs/exam/thinker/read.py thinker docs/research/runs/exam/thinker/holes/rows/thinker-gain-*.jsonl      # MEAN and SE: the line "all hands averaged"
python3 docs/research/runs/exam/thinker/holes/read.py thinker docs/research/runs/exam/thinker/holes/rows/thinker-river-*.jsonl --gain MEAN SE
```

`SEED` and the next number are both used (the second for `gain`): two fresh ones from a registered block.

The searcher under judgement needs the program of `claude/exam-thinker-1` (its options `live` and `streets=flop`). The hole finder builds and runs there unchanged; tried at `adea43cc1` and `8cd4a1116`.

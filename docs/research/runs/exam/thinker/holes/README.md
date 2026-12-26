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
  short training. `big-tree` should be far better. Search on the river takes nearly all of it away (4.3 are left of 32.2).

**BR6 beside it** (it decides nothing): trained for 60 million hands against the lab file it still loses 7.5 a hundred, so it is nowhere near these holes. Against `cut2`, trained alike, it is still training here.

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

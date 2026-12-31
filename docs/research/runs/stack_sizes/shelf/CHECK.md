# The check of the shelf's first two free books (30 December 2026, rule written at 12:51 UTC, $0)

**Like you're five:** two new books are being printed. Before one goes on the shelf, it has to show that it helps. The new book and the one we would otherwise take sit in the same chair with the same cards, against people who read neither. If the new one clearly wins, also when our bot thinks first, and doesn't lose badly to weak players or to somebody who looks for holes, it gets its place.

**Status: both books are whole (`BOOKS.md`). The strangers are trained. Of the check only the two menus' face to face is played and read; our two books' halves are played too (whole at 00:36 UTC on 31 December, every row there) and unread. The rest waits for the two old books, and the rule doesn't change any more.** The program is `check.py` here. All its steps ran through on tiny practice files (cards 1,321,256 and 257).

## The rule: a place on the shelf

**A book gets its place only if all four hold.** Everybody at the table has the book's blinds. "The old one" is the book the shelf would ask without it: for `two-50` the first two-player book (100 blinds), for `six-25` `free50`.

| | What is asked | `two-50` | `six-25` |
| --- | --- | --- | --- |
| **1. Among strangers** | The new one is ahead of the old one by at least 1.0 bb/100 and 2.5 errors | `odd2`, `third2` | `mwi25`, `odd25` |
| **2. The same with the thinking on** | The same two numbers again | The same, **with the river thinker** (see below) | The same, with our best bot's full thinking |
| **3. At the weak tables** | At none of the three clearly more than 2 behind (the lead plus 2 is under -2.5 errors), without the thinking and with it | `formula`, `amateur`, `learned` | The same |
| **4. The attackers** | fcpa6 wins at most 5 more from it than from the old one, wide-T at most 20 | At two chairs | At six |

This is `free50`'s rule (`../training/free_check/README.md`). Two things differ: the old book, and in `two-50`'s row 2 the thinker. **Anything else is no place**: the shelf stays as it is, and the book lies beside it. Each figure is read once, when all its rows are there; `check.py` refuses earlier. No count is made longer because of what it says.

**Changed at 20:40 UTC, before any hand was played: `two-50` is asked with the river thinker, not the full one.** Timed over the real books on practice cards, in seconds of one core for a hand:

| | Over `two-50` | Over the first two-player book, from its own page (at 100 blinds) | Over `six-25` |
| --- | ---: | ---: | ---: |
| The full thinking (flop, turn, river) | 6.8, with `five`'s sizes 1.7 | More than 73, with `five`'s sizes 67 | **0.07** |
| **The river alone, with `five`'s sizes** | **0.017** | 0.066 | |

With the full one my plan would have taken days, not the 6 hours I first wrote; I had timed it on small files. The river thinker is word for word the one that the first two-player book is asked with (its question g). **So whether the full thinking changes the picture with two players stays open.** `six-25` keeps the full one.

**What a yes doesn't say:** nothing about the council, the mend or a table with mixed stacks, and it isn't an exam. The whole bot changes only after its own exam.

**If the old book isn't what I think,** decided now:

| Case | Then |
| --- | --- |
| `free50` gets a NO today | The old one for `six-25` is `five` (`BASE=five`). **It got its GO at 15:09 UTC, so `free50` it is** |
| The first two-player page says the river thinking doesn't go over a book for two (its question g, about 22:50 UTC) | Row 2 and the thinking half of row 3 are shown for `two-50` but don't decide, because the bot wouldn't think there |
| The first two-player book fails its own judging, or its file can't travel | The old one for `two-50` is `small-100`: `five`'s own menu for two players at 100 blinds, trained here (`BASE=small-100`). The page then says so |

## What tonight's answer about the wide menu changes for `two-50`

The first two-player book plays its wide menu against the small one, `five`'s own (`../../two_players/README.md`, question c, at 100 blinds, twice).

| Its answer | What happens here |
| --- | --- |
| The wide one wins clearly, both times | `two-50` as it is trained is the candidate |
| Open | The same. The wide one costs nothing more once it is trained |
| The small one wins clearly, both times | **`small-50` is the candidate** and takes `two-50`'s place in all four rows (`JUDGE=small-50`; the small menu at 50 blinds, about 20 minutes of training, made in any case). The old one is then the small book at 100 blinds, because that's the one on the shelf |

**The answer came at 18:02 UTC: the wide one wins clearly, +2.36 ± 0.33 and +1.83 ± 0.33. So `two-50` is the candidate**, and `small-50` is only shown.

**The training needn't have stopped, whatever the answer was.** The candidate is fixed by that answer before a hand is played here, not by who wins here. The other one is shown beside it in rows 1 and 3, and the two meet face to face twice at 50 blinds (`menu`). If the one that isn't the candidate is clearly ahead both in row 1 and face to face both times, I say so and propose a check of its own on fresh cards. It isn't swapped in.

**Face to face at 50 blinds (played 30 December, 22:20 to 22:24 UTC): the wide menu pays here too.** `two-50` against `small-50`, 40,000 sessions of 300 hands each time:

| Cards | `two-50` wins, bb/100 |
| --- | ---: |
| 1,321,243 | **+2.95 ± 0.21** |
| 1,321,244 | **+2.89 ± 0.21** |

Both are our own books with the same card groups, so this says which menu is better among relatives, not how strong `two-50` is. It decides nothing in the rule.

## Who sits there

| File | What it is | Practice |
| --- | --- | --- |
| `odd2`, `third2` | Two strangers for two players at 50 blinds. Bet sizes that our books don't have (0.41, 0.62, 1.22 pots; 0.3, 0.66, 1.15), other openings, 60 card groups of their own | 10 million rounds each |
| `mwi25`, `odd25` | The two trees of `free50`'s strangers, trained at 25 blinds, on the same card groups as above | 30 million rounds each |
| `small-50`, `small-100` | `five`'s menu for two players at 50 and at 100 blinds | 20 million rounds each |
| `half` | The new book after half of its practice, shown only | |
| `five` | Shown at `six-25`'s tables, if its file is here | |

**The weak kinds at two chairs:** they can sit there, but they were made for six chairs and about 100 blinds. They play the button and the big blind as they would at a full table where everybody else has folded. Real people with two play far more hands. **So row 3 finds a big fault in `two-50` and says little about real weak players.** At 25 blinds the kinds are off as well, by less.

## How much is counted

| Step | `two-50` | Cards | `six-25` | Cards |
| --- | --- | ---: | --- | ---: |
| `strangers` | 40,000 sessions of 300 hands each | 1,321,238 | 20,000 each | 1,321,245 |
| `weak` | 40,000 a kind | 239 | 8,000 a kind | 246 |
| `think` | 2,000 numbers of 100 hands a table and book | 240 | 240 | 247 |
| `think-weak` | 1,000 a kind and book | 241 | 120 | 248 |
| `fcpa6`, `wide-t` | 400,000 and 40,000 deals | 242 | 100,000 and 8,000 | 249 |
| `menu` | 40,000 sessions, twice | 243, 244 | | |

Seeds of the trainings: 1,321,232 the strangers' card groups, 233 `small-50`, 250 `small-100`, 234 and 235 `odd2` and `third2`, 236 and 237 `mwi25` and `odd25`. With that all of this block's seeds but 1,321,223 to 230 are given away. The players of the weak kinds are the tuning ones, 1,316,672 to 674.

**Errors I expect** (guessed from tiny trials and from `free50`'s plan): among strangers 0.15 for `two-50`, 0.2 for `six-25`; with the thinking about 0.2 and 0.4 (from the spread of 800 and of 8 practice numbers, the second one rough). The lab's small files for two players were 9.3 ± 0.5 apart without the thinking. For `six-25` I expect a lead of 2 to 3.

**Time on 4 free cores:** about 6 hours for `two-50` (the thinking takes 4) and about 3 for `six-25`, and before that 2 hours for training the strangers. They can run on two machines.

**The order for each:** `strangers`, `weak`, `think`, `fcpa6`, `think-weak`, `wide-t`, and `menu` last. As soon as a row fails, the rest isn't played.

**While the two old books are on their way (fixed at 20:42 UTC, before any hand):** `menu` is played and read, because it decides nothing. Then our own two books play their half of `think`, `fcpa6`, `think-weak` and `wide-t` (`ONLY=`). **Those halves stay unread** until the old book's half and rows 1 and 3 are there, and the cards are the same as they would be otherwise. `strangers` and `weak` need both books at one table and wait. The rows lie packed beside the books (`/root/shelf/halves.tgz`, 4.3 MB, sha256 `c4a706fe1ffe8d41464be9bbe43d4ad87cf24440ea519857bde6b8f1b8eaddea`).

**What is left once the old books are here:** `strangers` and `weak`, then the old books' halves with `ONLY=two-100` and `ONLY=free50`. I guess 3 hours for `two-50` (mostly the river thinker over the first two-player book) and 1.5 for `six-25`.

## What is needed from other machines

| File | For | Small form |
| --- | --- | ---: |
| The first two-player book | `two-50`'s old book | About 0.6 GB |
| `free50` and its 90 card groups | `six-25`'s old book | 0.12 GB, and 0.12 GB of groups (or 10 minutes to build them) |
| `five` | Shown only | 0.75 GB |

The other way round is lighter: `six-25`'s small form is about 0.08 GB, and the machine that checks `free50` has all the rest.

**A trap, found while trying:** `--stacks 50` always deals six stacks, also with `--chairs 2`. `exam play` then stops. **`forks` goes on, at a wrong table where the book is lost, and says nothing.** `check.py` writes `seats:50,50`. I haven't touched the engine. The only other script with `--chairs` and `forks` (`../../empty_chair/programs/think.sh`) leaves the stacks alone, so it's safe.

```text
S=docs/research/runs/stack_sizes/shelf; export L=$HOME/shelf BIN=$PWD/engine/target/release
python3 $S/check.py train two-50
TWO100=file python3 $S/check.py play two-50 strangers weak think fcpa6 think-weak wide-t menu
TWO100=file python3 $S/check.py read two-50 strangers
python3 $S/check.py train six-25
FREE50=file K90=card-groups python3 $S/check.py play six-25 strangers weak think fcpa6 think-weak wide-t
```

# The shelf's plan: which books are worth printing for nothing (30 December 2026, 12:12 UTC, $0)

**Like you're five:** our bot has one book, for six players with 100 chips each. For other tables it needs other books. A small printer that costs nothing can print the thin ones. The book for two players with 50 chips and the one for six with 25 are thin and useful, so they come first. The thick ones (150 or 200 chips) don't fit into the small printer.

**In short:** every book up to 50 blinds and every book for two players can be made for $0. **First `two-50`, then `six-25`:** both are ready to start. A book for 75 isn't needed. A good one for 150 or 200 with six players can't be made for free, and at weak tables such a book lost.

**M = measured, G = guessed or reckoned.** ± is one error. "Behind" is among strangers.

## 1. Which tables, in the order of what an hour brings

"Brings" is bb/100 averaged over **all** recorded hands (its gain where it is asked, times how often that is), after the books above it. Shares: M, 5.8 million hands of 2009, 1 to 10 dollars a blind (`shelf/players.json`). Today's tables may be deeper: many let nobody sit down with less than 40.

| Book | Behind today | Hands it would play | Brings (G) | Hours, 4 cores | Small form | Still unknown |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Six, 50 (`free50`, in training) | M: 3.6 ± 0.8 with the thinking, probably too high; G: 2 to 3 | 25%, 10% beside `six-25` | 1.5 to 2.1 | 3.5 to 5.5 | 0.12 GB | Tonight's free check |
| Two, 100 (in training) | M: it calls everything, about -57 at `formula`, few hands | 8% | Not reckoned, large | 12 at its present speed | 0.6 GB | Its own page, `../two_players/` |
| **1. Two, 50** | **M: 9.3 ± 0.5** without the thinking, small files (below) | 5%, 3% beside a `two-25` | **0.4 to 0.6** | **3 to 4** | 0.17 GB | What the thinking takes off; whether the wide menu pays |
| **2. Six, 25** | Not measured. G: with `free50` there 2.5 to 3.6 at 25 | 15% | **0.5 to 0.7. At tables from 20 blinds up 0.25, from 35 up 0** | **4 to 6** | 0.08 GB | The price itself; who sits down so short today |
| 3. Two, 200 | M: 11.9 ± 0.9, as above | 3% | 0.2 to 0.3 | 4 to 5 | 0.3 GB | The same as at 50 |
| 4. Two, 25 | M: 27.7 ± 0.3 from the 100-file; from a 50-book G: about 9 | 2% | 0.1 | under 1 | 0.04 GB | The same |
| Six, 150 or 200 | M: 1.8 ± 0.7 at 150 without the thinking, 5.8 ± 2.3 at 200 with it. **At weak tables ours is ahead: 4.0 ± 0.7 and 2.8 ± 1.7** | 14% or 9% | 0.25 to 0.4 among strangers, a loss at weak tables | Doesn't fit (2) | 1.3 or 1.9 GB, paid | Whether the loss stays with the council |
| Six, 75 | M: 0.7 ± 0.5 without the thinking | 5% | Under 0.05 | 6 | 0.14 GB | Nothing worth asking |
| Three to five players | M: three: 0.6 ± 0.2, small enough. Five is being counted | 46%, by the six-player books | Nothing needed | 0 | | Five players |
| **The house's cut** | *Open: `claude/shared-tree-lines-4` counts it* | Nearly all | | | | |
| Seven to ten players | Nobody has asked. No file of ours knows such a table | 12% | | | | Everything |

- **The model:** the price grows with the square of the distance between book and table (in doublings), which roughly fits the lab's four counts at 75 and 150. With the training plan's power of 1.5 `six-25` still brings 0.5 (`shelf/worth.py`). For two players I took a quarter off for the thinking, as at 50 blinds with six.
- **Two players, measured here today** (`shelf/two_look.py`, `two_look.txt`): `five`'s own menu trained with two players at each depth, equal practice a place, a million deals with chairs swapped, luck-adjusted, against one stranger. The wrong depth costs about twice what it costs six players, because with two one plays nearly every hand. One training each, practice files, no gate.
- **The surest support:** a table with a drawn stack at every seat. There the lab's three books won 1.3 ± 0.3 more than one among strangers and 0.8 ± 0.3 at weak tables (M, without the thinking, `claude/stack-sizes-1`).

## 2. What fits into 15 GB and 4 cores

**The memory is the limit, not the hours.** A number takes 12 bytes while it trains, so about 1.05 billion fit. `five` had 5.5 billion. A full machine reaches `five`'s practice a place in about 6 hours; 12 hours give twice that, 24 four times.

| Book | Tree | Card groups that fit | Places, billion | Hours to `five`'s practice | Practice after 6 / 12 / 24 h | Loss against a full-size book, with the thinking (G) |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| Six, 25 | `five`'s | **200** (up to 367) | 0.60 | 3.7 | 1.6 / 3.2 / 6.5 | 0 |
| Six, 50 | `five`'s | 90 to 110 | 0.87 to 1.04 | 5.3 to 6.4 | 1.1 / 2.3 / 4.5 at 90 | 0 to 0.3 |
| Six, 75 | `five`'s | 48 | 1.0 | 6.2 | 1.0 / 1.9 / 3.9 | 0.2 to 0.6 |
| Six, 150 and 200 | `five`'s | 9 and 4 | | | | Not worth trying |
| Six, 150 | A thinner one (`shelf/trees.txt`) | 60 | 0.91 | 5.9 | 1.0 / 2.0 / 4.1 | 0.6 to 1.5 |
| Two, 50 | Wide | 200 | 0.21 | 2 to 3 | 2 / 4 / 8 or more | 0 |

Places: M. Hours: from trial minutes here (`shelf/speeds.txt`) at 8 million visits a second; other free machines do up to 12 million and need two thirds. **A trial minute flatters:** the two-player training elsewhere has fallen to half its first speed.

- **Save on cards, never on bet sizes.** `four-flopturn` had finer cards: its lead of 1.25 was gone with the thinking on (-0.01 ± 0.19). `five` had new sizes: of its 1.56 there stayed 1.22 (M, one pair each). That is why 90 groups may do, and why a thinner tree at 150 may cost as much as the book brings.
- **Without the thinking** 90 groups cost about 0.5 against 200, 60 about 1, 48 more (G, from 0.6 to 1.1 between 36 and 60, and 0.7 from 200 to 1,000/550/200). **Tonight's `think100` measures it at 60.** If `five` is clearly ahead there, the last column is too kind.
- **More hours buy little:** `five`'s last doubling brought 0.10 ± 0.02. So one night prints two books, not one better one.

## 3. The first two books

| | **1. `two-50`** | **2. `six-25`** |
| --- | --- | --- |
| Settings | `shelf/two-50.json` | `shelf/six-25.json` |
| Tree | The wide menu of the first two-player book | `five`'s, shared as it was |
| Card groups | `five`'s own 200 | The same |
| Rounds, practice against `five` | 40 million, about 1.3 times the rounds a place | 160 million, about equal |
| Seed | 1,321,222 | 1,321,221 |
| Time here, memory, disk | 3 to 4 hours, 3.1 GB, 7 GB | 4 to 6 hours, 8.9 GB, 20 GB |

**Why this order:** they bring about the same per hour, but `two-50` is worth it in every crowd, and its price is measured. On one machine both fit into one night.

```text
git fetch origin claude/bold-rented-1 && git checkout --detach FETCH_HEAD
L=$HOME/shelf bash docs/research/runs/stack_sizes/shelf/book.sh two-50 six-25      # in the background, with a wait open
```

It builds the engine, makes the card groups (12 minutes here) and compares them with `five`'s, trains, checks the places and the small form, and writes the sums down. After a stop the same line goes on.

**Tried here:** four minutes of each book at its true size (the speeds above), and the whole script with 400,000 rounds and a practice seed: both books came out whole, with exactly the counted places (600,364,383 and 207,221,645), and every small form has the same numbers. Not tried: a stop in the middle of this script (it saves every 30 minutes, so that much can be lost).

**What has to be known before they stand on the shelf:**

- **`two-50` waits for one answer:** whether the wide menu beats the small one with two players (`../two_players/README.md`, c, tonight). If not, `five`'s own menu does it in a few minutes.
- **Neither has a check yet.** For each: strangers trained at its depth, the weak kinds, the thinking on, fcpa6 and wide-T, by `free50`'s rule (`training/free_check/`). That is about as long again as the training. At two players no weak kinds exist. Seeds 1,321,232 to 250 are held for it.
- **The council and the mend:** nobody has checked the council's weak models with two players or at 25 blinds. The mend for big raises is silent there.

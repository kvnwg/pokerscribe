# The rematch: our new whole bot is clearly ahead of the yardstick, in all three questions

**Read once, on 29 December 2026 at 19:49 UTC, by the rule in [`PLAN.md`](PLAN.md).** $4.01 for the rented part, the rest on a free machine. It adopts nothing.

**Like you're five.** We built a copy of Pluribus from its published recipe. On 26 December it still beat us a little when both sat at one table. Now our bot has a better book and plays against it again. This time ours wins everywhere: face to face, among strangers, and most of all against weak players.

| Our new bot minus the yardstick, bb/100 | **Now** | 26 December, our thinker `D` on `big-tree`, without the council | The word now |
| --- | ---: | ---: | --- |
| 1. Face to face (half of the two rows) | **+2.26 ± 0.24** | -1.40 ± 0.57 | **Ahead** (9 errors) |
| 2. Among five of the outside bot, a stranger to both | **+5.07 ± 0.46** | +3.34 ± 0.82 | **Ahead** (11 errors) |
| 3. Weak tables, the mean of three kinds | **+18.70 ± 1.70** | +5.50 ± 2.09 (+16.3 ± 1.1 with the council added on paper) | **Ahead** (11 errors) |
| ... `formula`, `amateur`, `learned` | +20.04 ± 2.49, +23.87 ± 3.70, +12.19 ± 2.46 | | |

## Which bot this was

**It isn't today's best bot, but the whole new bot on `four-flopturn`,** which tied with it this morning (`../../exam/thinker/RESULTS_FOUR.md`: -0.01 ± 0.19 among strong files, -0.02 ± 0.35 at the weak tables). So about the same should hold for our best bot. That is an inference. Nobody has seated it here.

## Where the lead comes from

- **The book.** The yardstick thinks on `big-tree`, a file two versions old. Without any thinking the new file wins 3.32 ± 0.09 alone among five of that file, and that file loses 3.69 ± 0.09 among five of the new one: +3.51 ± 0.06 face to face. With both thinking 2.26 is left. The yardstick's thinking mends a part of its older book, as our own did in this morning's exam.
- **Our thinking, among strangers.** There the file alone brings 2.55 ± 0.09. The other half of the 5.07 is our way of thinking against the recipe's.
- **The council, at the weak tables.** The new file alone wins only 0.6 to 0.9 more there. Nearly everything is the memory part, which the recipe doesn't have.

## And the real Pluribus?

**Still an estimate, no result.** The real one is put 2.40 ± 1.27 ahead of our copy, a sum of guesses made on 26 December (`../programs/estimate.py`), and it isn't changed.

| Our new bot minus the real one | bb/100 | Two errors to either side | The word |
| --- | ---: | --- | --- |
| Face to face | -0.14 ± 1.29 | -2.7 to +2.4 | About level |
| Among strong strangers | +2.67 ± 1.35 | 0.0 to +5.4 | About level by the rule, more likely ahead |
| Weak tables | +16.30 ± 2.12 | +12.1 to +20.5 | Ours ahead |

Most of the error is the guess about the real one, not our measuring. More hands would hardly make it smaller. Our weak players are programs, so against people the lead at weak tables is likely smaller.

## What to know

- **The instrument held:** `odd` is 0 everywhere, the plain chips lie within 1.5 errors of the forks.
- **The rows:** `ours-among-yards` whole (240,000 hands), `yard-among-ours` 401 of 800 sessions without a gap (120,300 hands; half was asked), `outside` 433 of 750 (129,900 hands), the weak kinds whole, all six twins whole.
- **Why it was read later than planned** stands in `PLAN.md` ("What came otherwise"). Both times were written down before anybody had opened a row.
- **Where it lies:** the page as printed in [`reading.txt`](reading.txt), the rented rows in `rows-rented.tar.xz`, the ones played at home in `rows-home.tar.xz`. Unpack both into one folder `rows/` and run `python3 read.py FOLDER`.

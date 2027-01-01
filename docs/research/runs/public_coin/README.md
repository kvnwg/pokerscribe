# The public coin and the fifth raise

1 January 2027, $0. **Status, 02:17 UTC: the plan stands, and the kit is closed for the queue of the free machines. Nothing is played yet that counts.**

**Like you're five.** Our bot has learned a few sizes of raise by heart. When somebody raises by a size in between, it tosses a coin: "I'll treat it as the smaller one" or "as the bigger one". But the coin is in our public code, so anybody can work out beforehand how it falls. He then raises just so much that our bot thinks it was a big raise, and it gives up too often. That is the first hole. The second: when a hand has been raised four times, our bot knows only one fifth raise, "everything". So it is scared of a tiny fifth raise as if it were everything. We know that both work against our plain file. Here we ask what they win from our whole bot, which thinks after the flop.

## Who plays

Somebody sits alone among five of our best bot ([`next`](../exam/told/FROZEN_NEXT.md), to the letter). No second bot of ours sits outside these five, so the told form is the right one. He plays our plain file, and on top of it one or two habits that anybody can have (`engine/crates/exam/src/tricks.rs`):

- **`chart`:** one player has raised, nobody else is in, and the file would fold. Then he raises again, to the smallest amount that our bot reads as a bigger raise. The chart isn't typed in: the program works it out from the same code that our bot reads with. For the six pairs of seats where the reader of the review found it better, he makes the least raise allowed. If he is raised again he gives up; if he is called he plays on as our file.
- **`chart+fifth`:** the same, and when he is raised again he makes the least fifth raise. After that he never puts in another chip.

Both are the habits of the review's reader ([`attack.md`](../review_2026_12_31/readers/attack.md) and [3.10 of the report](../review_2026_12_31/REPORT.md)), who played them against five copies of our file: +6.7 ± 0.6 and +14.0 ± 1.0 bb/100.

**Two tables, on the same cards:**

| Table | The five |
| --- | --- |
| `public` | our best bot as it is |
| `private` | the same with a coin of its own: `coin-NUMBER` behind the words of every `read=` in its name, the same number everywhere in one bot, a new one for each block |

The one with the habits always looks things up with the public coin. He has no other.

## What is counted

**What he wins more than our plain file in the same chair, on the same cards.** The plain file needs no row of its own, because it is taken off exactly: as long as he has made no move that the file never makes, he is the file, and both win the same. So only what follows such a move is counted (`forks`, `--from-new yes`). That is more than ten times cheaper than playing all three and comparing them. **Held against the long way** (the whole bot, council and thinking, lab file, three evenings of 40 hands): the same figure to a hundredth of a chip, in every one and by both ways of counting. Among five of its council alone (four whole evenings): the same to the last digit, and the council never moved otherwise than the file.

Two ways of counting come out of every evening: over every hand that the one who decides could hold (**this is the figure of the rule**, it is calmer), and with his own hand alone (the check).

## The rule, written before any hand of the test is played

(00:39 UTC.) One set: **120 evenings of 300 hands a table**, 36,000 hands at each. Nobody looks at a figure before the set is whole. Until then [`read.py`](read.py) shows only how many evenings are there and the errors.

For each of the two habits, at each table:

- **A HOLE** if he wins over 5 bb/100 more than the plain file, by 2.5 errors (the figure less 5 is at least 2.5 errors).
- **CLOSED** if the figure with 2 errors on top is under 5.
- Otherwise **NOT DECIDED**.

**The coin's mend HOLDS** if at the `private` table the figure of `chart` with 2 errors on top is under +2.

If the two ways of counting lie more than 3 errors of their difference apart, something is wrong with the ruler, and no verdict is read before that is explained.

**What it can't say.** He sits among five of ours; where only one of ours is at the table it is about a fifth (by symmetry, not played). He uses a chart that was made for our file. Somebody who also learns how our bot thinks after the flop, or who plays on after the fifth raise when his cards are good, may win more.

## Can it be seen, and how long does it take?

Practice in the lab with the whole bot on the lab's small file, 16 evenings at the public table, never counted:

| | `chart` | `chart+fifth` |
| --- | ---: | ---: |
| Noise of one evening, bb/100 | 3.2 | 10 |
| Error after 120 evenings | 0.3 | 0.9 |
| The figure (practice, it says nothing) | +2.4 ± 0.8 | -1.5 ± 2.9 |

- So after 120 evenings `chart` is CLOSED at anything up to about +4.4, and `chart+fifth` at anything up to about +3.2.
- An evening takes 221 seconds of one core with the lab's small file, and I reckon with twice that on the real one. **That is 60 blocks of 4 evenings, about 8 minutes each on a machine with 4 cores: 8 hours of machines, about half an hour on seventeen.** In core hours about 30, as the reader had reckoned, for 72,000 hands in place of 20,000.

## The mend for the fifth raise (built, off unless named)

The word is **`small-fifth`** among the words of `read=`. Before the flop, where our tree has only all-in left to raise to, a raise that leaves chips behind isn't taken for all in any more:

1. **While it stands,** the file folds less to it, in the proportion in which the two raises should be folded to by their price. What is cut from the folds is called.
2. **Once it is called,** the hand goes on as if he had called in the place of raising, so both still have chips to play with after the flop. Without the word, our file believes that all chips are in and checks or calls to the end.

Only with two players left in the hand, and only for raises nearer to a call than to all-in (up to about two thirds of the pot). Everything else is read as before, to the last digit.

**Its own test, five copies of our file** (the lab's small file, 30,000 to 60,000 hands each, practice cards):

| The five | `chart` | `chart+fifth` | The fifth raise brings |
| --- | ---: | ---: | ---: |
| our file as it is | +5.9 ± 0.3 | +12.7 ± 0.5 | **+6.7 ± 0.3** |
| with a private coin | **-1.1 ± 0.4** | +13.4 ± 0.7 | +14.6 ± 0.6 |
| with `small-fifth` | +5.9 ± 0.5 | -5.9 ± 1.0 | **-11.8 ± 1.0** |

- **The first line is the reader's result once more,** with a file of ours that he didn't have: +6.7 and +14.0 there.
- **A private coin closes the first hole and not the second.** Against the plain file the fifth raise then wins even more.
- **The mend closes the second:** whoever tries the least fifth raise now loses by it.
- It is measured against somebody who gives up after his fifth raise. Against one who plays on it isn't measured.

**The kit can play it against the whole bot too,** if the manager wants that: `TABLES=mended`, five of our bot with a coin of its own and `small-fifth`, 30 more blocks on the same cards. It isn't part of the rule above.

## The start

Each machine (4 cores, 15 GB of memory, $0) needs `five` in its small form and its mend (`~/bots/five/`), nothing else. The card groups are built if they aren't there (20 minutes). **The queue starts it** ([`../queue/README.md`](../queue/README.md)), on all seventeen: three or four blocks each, about half an hour and the time to build the engine.

```
public-coin | 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 | d7020e37d8e56726b80f3f86462e313b80113194 | MACHINE={N}/17 COMMIT={COMMIT} kit docs/research/runs/public_coin/play.sh
```

By hand, from a tree of its own at that commit: `COMMIT=<COMMIT> MACHINE=K/N BRANCH=<its own> bash docs/research/runs/public_coin/play.sh`, and the same with `look` or `stop` at the end. After any stop the same line goes on. Every file is checked by its sha256. Before anything counts, a machine plays 40 hands of practice at each table; they go along with the rows, and the reader stops if two machines played them differently. The rows go to the machine's own branch every 15 minutes, unread.

**To read it, once, when every share's last headline is there:** `python3 -B docs/research/runs/public_coin/read.py docs/research/runs/public_coin/rows/test/*.tar.xz`

**Seeds** (block 1,322,961 to 1,323,000): the test 961, the same cards at every table; the kit's practice 971 and 980; the lab's practice 996.

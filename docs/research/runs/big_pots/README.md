# Thinking in big pots: is it worth it on our best file, and is it safe?

**The plan, 26 December 2026, 02:13 UTC, written before the first counted hand. $0, one free machine with 4 cores.** It adopts nothing and changes no gate and no guard. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

## Like you're five

Our bot has a very big book that says what to do. When only one other player is left at the last card, it can also stop and think. When two or three others are left, it only looks in the book. Should it think there too?

An older bot that thought in big pots thought so badly that it lost a lot. So there is a lock on the door. This page checks four things before anybody opens it: does it think long enough, does it think better than the book, does it lose nothing against itself, and can't a clever cheater use it? Then it counts how much more it wins.

## The answer: no, it isn't worth it

**26 December, 09:57 UTC. The ban's four points hold for thinking on the river in pots of three and more, if it thinks long enough. But it wins nothing at weak tables:** with our best bot's council in the seat -0.08 ± 0.16 over the three weak kinds together, so at most +0.24 with 2 errors. The plan asked for at least +1, and calls everything that stays under 1 a no. **The guard stays as it is, nothing changes in the bot, and step 3 (turn and flop in big pots) isn't due.**

Like you're five: we let our bot stop and think when many players are left at the last card. It did think better than its book. But that happens so rarely, and the others are so bad at punishing the book's small mistakes, that it won no more money. So we leave the lock on that door and spend the time elsewhere.

| `all` minus `two`, bb/100 | The file alone in the seat (60,000 hands each) | **With the council** (120,000 each) |
| --- | --- | --- |
| `formula` | -0.01 ± 0.32 | +0.60 ± 0.31 |
| `amateur` | +0.06 ± 0.55 | -0.61 ± 0.34 |
| `learned` | +0.27 ± 0.13 | -0.24 ± 0.16 |
| **The three together** | +0.11 ± 0.22, at most +0.54 | **-0.08 ± 0.16, at most +0.24** |
| `strangers` | +0.13 ± 0.05 | not read (below) |

- **Why so little?** Measured: with the council in the seat the two bots differ in about one hand in 110 to 190. Likely, but not measured: point 2 counts what a perfect opponent could take from the file's mistakes, and weak players don't take it.
- **What is real is small:** among strangers +0.13 ± 0.05 and +0.10 to +0.18 among copies. For that a solve takes 3 to 5 seconds on one thread.
- **The older +2.3 ± 1.0** (the figure in `waiting.json`) came from one seat among five of R+, an older file, with an older searcher (`../s1b/searcher_check/RESULTS_RPLUS.md`). Among five of `big-tree` the same question now reads +0.10 ± 0.06.
- **The council among strangers (`c-strangers`) was not read.** The manager closed the question when half of its 30,000 hands were played. By the rule that row could only have blocked a yes, so it can't change a no. Nobody opened the half.
- **What this doesn't say:** nothing about the turn and the flop in big pots, and nothing about river thinking in pots of two, which both bots here have.
- The checks of the council's rows: `odd` 0; the forks lie within 2.0 errors of the plain chips (bar 3). Each row was read once, at its full length.

**What would have to change to ask again** (one of these; more hands or a quicker solve don't do it, because the gain itself is at most +0.24):

- **Another base file that plays big rivers worse than `big-tree` does.** Point 2 tells that for nothing: `big-tree` gives up 1.8 to 7.1% of the pot there.
- **Tables where big pots are common:** players who call far more than the exam's three weak kinds do. The two bots differ in one hand in 110 to 190 today.
- **Thinking on the turn and the flop in big pots.** The river is only the end of such a hand. It needs values on the spot for three players, which nobody has built, and its worth is unknown.

Then the rounds (524,288), the four points and the programs here can be used as they are.

**The code** stays on the branch `claude/big-pots-1`, commit 9c9e57b91: rivers of four in `search quality` (`--kinds river4`), the thin rows by the number of players, `--passes`, and the faster judge of big rivers. `programs/points.sh` needs it. The rows of points 3 and 4 and of step 2 were played from the same commit.

Merged with main (242b9a527) as 8a147bb09 on the same branch, the engine passes the tests of `search quality` (24), the unit tests of `search` (93) and all of `exam` (69, two slow ones left to the nightly run). The other tests of `search` weren't run on the merge.

## The results in detail

**Points 1 to 4 hold, when it thinks 524,288 rounds** (read at 04:02 and 06:25 UTC). With the ban page's 32,768 rounds point 2 fails at all four places. Files: `results/points/`, `results/rows/`.

Like you're five: if it thinks a little, it plays the last card in big pots worse than the book. If it thinks 16 times longer, it plays it better than the book, wherever we looked. It loses nothing against itself, and the two cheaters we have win no more from it. But one of the cheaters hardly ever got into a big pot, so he told us little.

| Point 1: rows learned fewer than 50 times (seed 1,319,323) | 32,768 | **524,288** | Bar |
| --- | --- | --- | --- |
| All big pots | 2.8% of 400 | **0.7% of 401** | under 10% |
| Three players | 1.7% of 230 | **0.0% of 231** | under 10% |
| Four and more | 4.1% of 170 | **1.8% of 170** | under 10% |

| Point 2: given up, % of the pot (seeds 1,319,324 and 326) | The file | 32,768 | **524,288** | Less than the file by | Bar |
| --- | --- | --- | --- | --- | --- |
| 120 rivers of three, stations | 2.4 ± 0.2 | 3.6 ± 0.3, worse than the file | **1.0 ± 0.1** | 1.4 ± 0.2 | 2 errors, and at most 5% |
| 120 rivers of three, copies | 1.8 ± 0.2 | 2.2 ± 0.1, worse | **0.7 ± 0.1** | 1.1 ± 0.2 | the same |
| 120 rivers of four, stations | 7.1 ± 1.7 | 3.7 ± 0.4, better, but only by 1.98 errors | **1.3 ± 0.4** | 5.8 ± 1.7 | the same |
| 107 rivers of four, copies | 1.9 ± 0.3 | 2.5 ± 0.2, worse | **0.7 ± 0.1** | 1.2 ± 0.2 | the same |

A solve takes 3 to 5 seconds on one thread of this machine (32,768 rounds: 0.2 to 0.3).

| Points 3 and 4 (seeds 1,319,327 to 330) | Hands | `all` minus `two`, bb/100 | With 2 errors | Bar | |
| --- | --- | --- | --- | --- | --- |
| 3: five copies, lab file O | 60,000 | +0.18 ± 0.10 | at least -0.02 | not under -2 | holds |
| 3: five copies, `big-tree` | 60,000 | +0.10 ± 0.06 | at least -0.02 | not under -2 | holds |
| 4: `fcpa6`, what he wins more | 40,000 | -0.64 ± 0.37 | at most +0.10 | under 3.5 | holds |
| 4: `wide-t`, what he wins more | 20,000 | +0.07 ± 0.08 | at most +0.23 | under 3.5 | holds, but see below |

- **The old fault is gone.** It was 24 behind among copies.
- **`wide-t` says little.** The two bots differed against him at only 3 of 2,000 table numbers: he is hardly ever in a river of three. `fcpa6` met one at 270 of 2,000, so point 4 rests on him. Both play the lab file, not `big-tree`.
- The checks: `odd` 0 everywhere; the forks lie within 1.9 errors of the plain chips (bar 3).

| Step 2, the file alone in the seat (seeds 1,319,331 to 334) | Hands | `two` minus the file | `all` minus the file | **`all` minus `two`** |
| --- | --- | --- | --- | --- |
| `formula` | 60,000 | +0.68 ± 0.42 | +0.66 ± 0.53 | **-0.01 ± 0.32** |
| `amateur` | 60,000 | -0.52 ± 0.40 | -0.46 ± 0.68 | **+0.06 ± 0.55** |
| `learned` | 60,000 | +0.98 ± 0.37 | +1.25 ± 0.39 | **+0.27 ± 0.13** |
| The three weak kinds together | 180,000 | | | **+0.11 ± 0.22**, with 2 errors at most +0.54 |
| `strangers` | 60,000 | +0.20 ± 0.32 | +0.33 ± 0.32 | **+0.13 ± 0.05** |

- **Among strangers it is not behind,** so that part of a yes holds.
- The checks: `odd` 0 everywhere; the forks lie within 1.1 errors of the plain chips.

| Step 2, the council in the seat (seeds 1,319,335 to 337) | Hands | `council + two` minus the file | `council + all` minus the file | **`all` minus `two`** | The same in chips |
| --- | --- | --- | --- | --- | --- |
| `c-formula` | 120,000 | +14.19 ± 0.67 | +14.79 ± 0.75 | **+0.60 ± 0.31** | -0.23 ± 0.46 |
| `c-amateur` | 120,000 | +12.70 ± 0.83 | +12.09 ± 0.89 | **-0.61 ± 0.34** | -0.52 ± 0.67 |
| `c-learned` | 120,000 | +11.58 ± 0.52 | +11.34 ± 0.53 | **-0.24 ± 0.16** | +0.50 ± 0.54 |
| The three weak kinds together | 360,000 | | | **-0.08 ± 0.16**, with 2 errors at most +0.24 | |

## Who plays

| | |
| --- | --- |
| **`big-tree`** | Our best file, in its small form (sha256 05a2ae68...): tree `six-mwi`, 200 card groups |
| **`two`** | `big-tree`, and it thinks on the river when two players are left. Today's river search, with 20% blind guess |
| **`all`** | The same, and it also thinks on the river when three or more came to it: `streets=river&blind=0.2&multi=average&miters=6976/33984/N&mmin=4096&mkeys=bucket`. N, the rounds of a solve, is 524,288 (below) |
| **`council`** | Our best bot: `big-tree` with the safer council, the options of `../exam/outside/council-pays-first.json` |
| **`council + two`, `council + all`** | The council plays. Where it would only play its file's move, `two` or `all` plays (`both:` in `forks.rs`) |
| **O** | A stranger of our own making: `big-tree`'s tree, its own 60 card groups, 40 minutes of training. It is also the lab file of points 3 and 4 |

**`all` minus `two`, on the same hands, is the answer to every question here.** The two differ in nothing but rivers of three and more.

## Step 1: the ban's four points

| Point | How | Bar |
| --- | --- | --- |
| **1. It thinks long enough** | `search quality --checks c` on `big-tree`, 400 decisions in big pots, at the eight tables of that check | Under 10% of the rows it plays from were learned fewer than 50 times: over all of them, for rivers of three alone, and for rivers of four and more together |
| **2. It plays better than the file** | `--checks a` on `big-tree`: 120 rivers of three at stations, 120 among copies, 120 rivers of four at stations, and among copies as many rivers of four as 400,000 hands have, at most 120 | At each of the four: it gives up less than the file by 2 errors, and at most 5% of the pot. A place with fewer than 10 spots isn't judged |
| **3. The old fault is gone** | `all` minus `two` among five copies: on the lab file O, and on `big-tree` itself, where the danger is | Both: not behind by more than 2, 2 errors counted. The old fault was 24 |
| **4. Attackers win no more** | `fcpa6` and `wide-t`, each alone against five of the bot on the lab file O | Each: what he wins more from `all` than from `two`, plus 2 errors, is under 3.5 |

**N is 524,288 rounds. Chosen on practice hands, before anything was counted.** If it fails the counted point 1, 2,097,152 is tried on a fresh seed (1,319,325), once. If that fails too, the answer is "not safe on this file" and the page ends there. A failed point 2 gets no second try. 32,768, the old proposal, stands beside N in points 1 and 2.

### What practice changed (26 December, 03:13 UTC, before the first counted hand)

**The first plan said: the first N that passes point 1 is it.** That would have been 32,768. But practice rivers showed that it then plays worse than `big-tree` does by itself. Our best file is much better at these rivers than the lab file of the ban page was, so the thinking has to be better too. Practice hands only (seeds 1,319,352 to 1,319,355), in % of the pot given up:

| Practice rivers | The file | 32,768 | 131,072 | **524,288** | 2,097,152 |
| --- | --- | --- | --- | --- | --- |
| Three players, stations (52) | 6.5 ± 2.4 | 3.6 ± 0.7 (12 of them; the file there 1.8) | 1.7 ± 0.2 | **1.0 ± 0.2** | 0.7 ± 0.2 (40) |
| Three players, copies (52) | 1.9 ± 0.2 | 2.8 ± 0.6 (12; the file 1.6) | 1.1 ± 0.1 | **0.7 ± 0.1** | 0.5 ± 0.1 (40) |
| Four players, stations (36) | 3.0 ± 0.8 | 3.1 ± 0.6 (6; the file 1.5) | 1.4 ± 0.2 | **0.9 ± 0.2** | 0.7 ± 0.2 (30) |
| Four players, copies (6) | 0.5 ± 0.1 | 2.4 ± 1.4 | 0.7 ± 0.3 | **0.3 ± 0.1** | |
| A solve, one thread | | 0.2 to 0.4 s | 1 s | **3 to 5 s** | 12 to 18 s |

- **Why not 131,072:** over all practice rivers it beats the file, but on the first 36 of them it was only as good as the file. It lives from a few big mistakes of the file.
- **Why not 2,097,152:** it takes four times as long and gives up only 0.1 to 0.3% less.
- **Point 2 plays 120 rivers a place instead of 60.** The file's mistakes are rare and big, so 60 say too little. Among copies the rivers of four stay as many as 400,000 hands have, at most 120.
- **The judge learns for 512 rounds, not 128.** With 128 it leaves 6 to 9% of the pot unsolved over the three seats together, more than what is measured here. With 512 the judged seat of the judge gives up 0.1 to 0.5% itself. The judge also lets two of the others hold the same card; that costs about 1% of the pot, all seats together (`river_floor`).

**Sizes of points 3 and 4** (from practice with seed 1,319,357, 04:50 UTC, before their first counted hand; time and spread only):

| Row | Hands | Spread of a hand in practice, big blinds | Error to expect, bb/100 | Room to the bar |
| --- | --- | --- | --- | --- |
| Point 3, `copies-lab` and `copies-big` | 60,000 each | 0.04 (3,000 hands), 0.01 (2,000) | under 0.1 | 2 |
| Point 4, `fcpa6` | 40,000 | 1.27 (2,000 hands) | 0.6 | 3.5 |
| Point 4, `wide-t` | 20,000 | 0 (600 hands, no big river among them) | unknown; 0.9 if it spreads as `fcpa6` | 3.5 |

In the attackers' rows the figure is what *he* wins, so there a plus is bad for us.

**Rivers of four are new in the check.** `search quality` had none. They are off unless named (`--kinds river4`). Their judge deals with everybody's cards as the one for three does, and a test holds it against the exact measure.

## Step 2: what it is worth

Counted by the forks (`../exam/thinker/README.md`): wherever a bot's mix of moves differs from its file's, both are played out 1,000 times with the file in the seat. On average the sum is exactly what it wins more than the file. The figure is "all hands averaged", and the plain chips on the same cards stand beside it.

| Row | In the seat | The five others | Seed | Hands |
| --- | --- | --- | --- | --- |
| `formula`, `amateur`, `learned` | `two`, `all` | the exam's weak kinds, tuning seed 1,316,700 | 1,319,331 to 333 | 60,000 each |
| `strangers` | `two`, `all` | O | 1,319,334 | 60,000 |
| **`c-formula`, `c-amateur`, `c-learned`** | `council + two`, `council + all` | the same three kinds, 300 hands a table, as in the exam | 1,319,335 to 337 | **120,000 each** |
| `c-strangers` | `council + two`, `council + all` | O | 1,319,338 | 30,000 |

**The sizes come from practice** (seed 1,319,356; 03:37 UTC, before the first counted hand of this step and without looking at a win). The first plan had 30,000 and 60,000. A hand of `all` minus `two` spreads like this, in big blinds:

| Practice row | Hands | Spread of a hand | Hands where the two differ | Seconds a hand, one thread |
| --- | --- | --- | --- | --- |
| `formula` | 3,000 | 1.65 | at 45 of 150 table numbers | 0.07 |
| `amateur` | 3,000 | 0.44 | 30 of 150 | 0.06 |
| `learned` | 3,000 | 0.08 | 20 of 150 | 0.04 |
| `c-formula`, `c-amateur`, `c-learned` | 1,800 each | 0.14, 0.16, 0.35 | 5, 4 and 5 of 6 | 0.04, 0.03, 0.03 |
| `copies-big` | 2,000 | 0.01 | 9 of 100 | 0.02 |

What the two differ in is rare and now and then very big, so a short practice can miss the big ones. The sizes therefore take the largest spread seen, 1.65, for every row: 120,000 hands a kind then give an error of 0.27 for the three kinds together, near the aim of 0.25. The practice reader prints no wins. `odd` was 0 everywhere, and the chips lay within 1.5 errors of the forks.

## What would be a yes (written before any counted hand)

1. **Yes:** all four points hold, **and** with the council in the seat `all` wins at least 1 more than `two` over the three weak kinds together (each counts the same), by at least 2.5 errors, **and** it isn't behind by more than 0.3 among strangers, 2 errors counted.
2. **No:** a point fails for good, or the win with the council plus 2 errors is under 1, or among strangers it is 2.5 errors below 0.
3. **Neither:** the row that left it open is played once more, as many hands on fresh table numbers. Both halves together are read at 2.8 errors. After that it is a no. There is no third time.

- **Why the council decides:** it is in our best bot, and at weak tables it may already win most of this. The file alone explains.
- **The strangers are judged with the file alone in the seat.** There the council is silent in nearly every hand, and without it every hand of ours can be averaged, which makes the figure much sharper. `c-strangers` is the check: if it is 2.5 errors below 0, there is no yes.
- **Before any row is read:** `odd` must be 0 for `two` and `all` (asked about all its hands at once, the bot says the same for the one it holds). `all` minus `two` in chips must lie within 3 errors of the forks. If not, the instrument is looked at first.
- **A yes adopts nothing.** It puts big pots into the next version's plan, and the change of the guard is then ready with its tests on this branch.

Every row is opened once, when it has its full length.

## Step 3, only after a yes

What the turn and the flop in big pots would need (values on the spot for three players), and what that is worth at most.

## What this can't say

- **O is a stranger in the cards, a relative in the sizes.** The outside bot isn't here. River search in pots of two found its hardest table there.
- **The attackers play the lab file, not `big-tree`,** and without the council.
- The table of stations, where the lab file won its +19.7, is none of the exam's three kinds. So that figure is no promise for this answer.
- Nobody here knows how the weak kinds would do against a bot that adapts.

## Seeds

Block 1,319,321 to 1,319,360, "big-pots", in `../../seeds.json`, registered before use. Weak players come from the exam's tuning range (1,316,700).

| Seeds | Use |
| --- | --- |
| 1,319,321 and 1,319,322 | O's training and its card groups |
| 1,319,323 and 1,319,325 | point 1: the counted run, and one more if N has to go up |
| 1,319,324 and 1,319,326 | point 2: at stations, among copies |
| 1,319,327 and 1,319,328 | point 3: on O, on `big-tree` |
| 1,319,329 and 1,319,330 | point 4: `fcpa6`, `wide-t` |
| 1,319,331 to 1,319,338 | step 2, a seed a row |
| 1,319,351 to 1,319,360 | practice, never counted |
| the rest | held |

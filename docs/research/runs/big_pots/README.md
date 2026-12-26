# Thinking in big pots: is it worth it on our best file, and is it safe?

**The plan, 26 December 2026, 02:13 UTC, written before the first counted hand. $0, one free machine with 4 cores.** It adopts nothing and changes no gate and no guard. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

## Like you're five

Our bot has a very big book that says what to do. When only one other player is left at the last card, it can also stop and think. When two or three others are left, it only looks in the book. Should it think there too?

An older bot that thought in big pots thought so badly that it lost a lot. So there is a lock on the door. This page checks four things before anybody opens it: does it think long enough, does it think better than the book, does it lose nothing against itself, and can't a clever cheater use it? Then it counts how much more it wins.

## Who plays

| | |
| --- | --- |
| **`big-tree`** | Our best file, in its small form (sha256 05a2ae68...): tree `six-mwi`, 200 card groups |
| **`two`** | `big-tree`, and it thinks on the river when two players are left. Today's river search, with 20% blind guess |
| **`all`** | The same, and it also thinks on the river when three or more came to it: `streets=river&blind=0.2&multi=average&miters=6976/33984/N&mmin=4096&mkeys=bucket`. N, the rounds of a solve, starts at 32,768 |
| **`council`** | Our best bot: `big-tree` with the safer council, the options of `../exam/outside/council-pays-first.json` |
| **`council + two`, `council + all`** | The council plays. Where it would only play its file's move, `two` or `all` plays (`both:` in `forks.rs`) |
| **O** | A stranger of our own making: `big-tree`'s tree, its own 60 card groups, 40 minutes of training. It is also the lab file of points 3 and 4 |

**`all` minus `two`, on the same hands, is the answer to every question here.** The two differ in nothing but rivers of three and more.

## Step 1: the ban's four points

| Point | How | Bar |
| --- | --- | --- |
| **1. It thinks long enough** | `search quality --checks c` on `big-tree`, 400 decisions in big pots, at the eight tables of that check | Under 10% of the rows it plays from were learned fewer than 50 times: over all of them, for rivers of three alone, and for rivers of four and more together |
| **2. It plays better than the file** | `--checks a` on `big-tree`: 60 rivers of three at stations, 60 among copies, 60 rivers of four at stations, and among copies as many rivers of four as 400,000 hands have, at most 60 | At each of the four: it gives up less than the file by 2 errors, and at most 5% of the pot. A place with fewer than 10 spots isn't judged |
| **3. The old fault is gone** | `all` minus `two` among five copies: on the lab file O, and on `big-tree` itself, where the danger is | Both: not behind by more than 2, 2 errors counted. The old fault was 24 |
| **4. Attackers win no more** | `fcpa6` and `wide-t`, each alone against five of the bot on the lab file O | Each: what he wins more from `all` than from `two`, plus 2 errors, is under 3.5 |

**How N is chosen, before anything is counted:** on practice hands (seed 1,319,351) the ladder is 32,768, then 131,072, then 524,288. The first that passes point 1 there is N, and every row below plays with it. If it then fails the counted point 1, the next one is tried on a fresh seed (1,319,325), once. If the last one fails too, the answer is "not safe on this file" and
the page ends there. 32,768 stands beside N in points 1 and 2 as the old proposal.

**Rivers of four are new in the check.** `search quality` had none. They are off unless named (`--kinds river4`). Their judge deals with everybody's cards as the one for three does, and a test holds it against the exact measure.

## Step 2: what it is worth

Counted by the forks (`../exam/thinker/README.md`): wherever a bot's mix of moves differs from its file's, both are played out 1,000 times with the file in the seat. On average the sum is exactly what it wins more than the file. The figure is "all hands averaged", and the plain chips on the same cards stand beside it.

| Row | In the seat | The five others | Seed | Hands |
| --- | --- | --- | --- | --- |
| `formula`, `amateur`, `learned` | `two`, `all` | the exam's weak kinds, tuning seed 1,316,700 | 1,319,331 to 333 | 30,000 each |
| `strangers` | `two`, `all` | O | 1,319,334 | 60,000 |
| **`c-formula`, `c-amateur`, `c-learned`** | `council + two`, `council + all` | the same three kinds, 300 hands a table, as in the exam | 1,319,335 to 337 | **60,000 each** |
| `c-strangers` | `council + two`, `council + all` | O | 1,319,338 | 30,000 |

**The sizes are a guess from the lab file, where big pots were worth 1.0, 1.5 and 0.1 at the three kinds.** Practice hands (1,319,352 to 1,319,360) show the time and the spread of a hand. If they ask for other sizes, those are written here before the first counted hand. The aim: an error of 0.25 for the three kinds together with the council in the seat, and 0.12 among strangers.
The practice reader prints no wins.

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

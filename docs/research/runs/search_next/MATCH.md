# The lab match: should search play the big pots? (step 6.3)

Written on 24 December 2026, before the match. $0, free machines, lab files only. Nothing here adopts a version.

**Not run (24 December).** By the table below, ten machines would most likely say "not clear", and then big pots stay with the plain file. The
manager takes that safe answer now and gives the machines to a question that decides more (`streets/PLAN.md`). **So the default holds: big pots
are left to the plain file.** The script is ready if somebody wants the answer later.

## The question

Search passed its paid test in pots of two. In pots of three or more it had two faults, and step 6.2 repaired what it could
(`README.md`). Do the repairs win real hands? If they don't clearly win, big pots are left to the plain file.

## The players

One seat of six. The same cards, the same five others, three players who take the seat in turn. They differ only in **hands whose flop
three or more players see**:

| Name | While three or more are in | Once two are left |
| --- | --- | --- |
| `file` | the plain file | the plain file |
| `two` | the plain file | search, with 20% blind guess |
| `all` | **the repaired search**: 32,768 iterations on the river, 20% blind guess | the same search |

- Repairs 3 and 4 and the growing share aren't in (`README.md`, step 6.2).
- **Hands whose flop only two see are played by the file, for all three** (`flops=big`). There `two` and `all` would play the same moves anyway,
  so `all` minus `two` is the same number to the last digit, and the match costs a fraction (checked on 50 pilot sessions
  at three tables: the same sums, an eighth to a third of the time). It also means that this match says nothing about those hands.
  Search passed its paid test there.

## The tables

| Table | Who sits there |
| --- | --- |
| `stations` | Weaker: five players who call far too much. Most big pots are here |
| `formula` | Weaker: the exam's formula players, a new table every session |
| `amateur` | Weaker: the exam's hand-written amateurs, a new table every session |
| `learned` | The average table: players learned from recorded hands, in the shares they were seen in |
| `strangers` | Five copies of a file like ours that sorts its cards differently |

## The rule

- The unit is a session: 300 hands, then new players. All-in equity counts, not the luck of the last cards.
- Every table counts the same. The figure is the mean over the five tables.
- **Search plays all pots** if `all` is at least 2 standard errors ahead of `file` **and** at least 2 ahead of `two`.
- **Anything else: big pots are left to the plain file.** That is the safe answer, also when the match can't see a small gain.
- It is read once, when every machine is done. Looking earlier decides nothing. A machine that stops early still counts, with
  the rounds it finished.
- An illegal move stops the reading until it is explained.
- Each table is shown on its own, and decides nothing on its own.

## Size, price, and what it can see

From a pilot of 20 short sessions a table (seed 1,316,660, read for spread and time only). All per session of 300 hands:

| Table | Seconds on one core | Spread of `all` minus `two`, bb/100 |
| --- | --- | --- |
| `stations` | 566 | 88 |
| `formula` | 216 | 20 |
| `amateur` | 365 | 20 |
| `learned` | 171 | 25 |
| `strangers` | 117 | 24 |

- The stations have by far the widest spread, so they get twice the sessions. They still count as one table of five.
- **One machine's night: 16 rounds, 64 sessions a table and 128 at the stations.** About 9 hours of play on 4 cores, after 2 hours of making files.

| Machines, one night each | Core hours of play | Error of the average | Passes if the true gain is 1 | If it is 2 |
| --- | --- | --- | --- | --- |
| 1 | 36 | 1.9 | 7% | 17% |
| 4 | 142 | 0.95 | 17% | 54% |
| **10** | **356** | **0.60** | **37%** | **91%** |
| 20 (or two nights) | 710 | 0.43 | 64% | near 100% |

- **Said plainly:** the audit guessed that this repair is worth about +3 at stations, +1 on average over weak tables and next to nothing among
  copies. If that is right, ten machines will more likely say "not clear" than "yes". They would show a gain or a loss of 2 or more.
- One machine alone can only show something very big. It is a first share, not an answer.

## How to run it

On each of ten free machines, with M from 0 to 9 (a second night: the same command with `ROUNDS=32`):

```bash
M=0 W=/some/folder RES=docs/research/runs/search_next/match/lines BRANCH=your-branch bash docs/research/runs/search_next/match/run.sh
```

- It builds the programs and makes its own files first: about two hours. Even machines train base file 1 and stranger 1, odd
  machines base file 2 and stranger 2. So no big file has to be sent, and the answer doesn't hang on one training.
- Machine M plays sessions M x 100,000 and up, so no two machines play the same hands. The reader refuses a session counted twice.
- Then: `python3 docs/research/runs/search_next/match/read.py docs/research/runs/search_next/match/lines/lines-*.jsonl`
- Seeds: the exam's tuning seed 1,316,661 names the players and the cards. The pilot used 1,316,660. Lab files: 1,317,281 to 288.

## What it can't show

- The base has 10 card groups. It leaves more to repair than a full-size file, so a gain here is an upper hint for the real one.
- The strangers have 10 card groups too.
- The attackers don't play here. The exam has them.

# The lab match: should search play the big pots? (step 6.3)

Written on 24 December 2026, before the match. $0, free machines, lab files only. Nothing here adopts a version.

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
  so `all` minus `two` is the same number to the last digit, and the match costs a fraction (CHECKED). It also means that
  this match says nothing about those hands. Search passed its paid test there.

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

SIZES
## How to run it

On each free machine, with M from 0 to MACHINES:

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

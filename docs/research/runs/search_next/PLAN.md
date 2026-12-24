# Search, made ready for the next base file (steps 6.1 to 6.3)

Written on 24 December 2026, before any of it ran. $0, one free machine with 4 cores, lab files only. Nothing here adopts a
version. Seeds: `audit-search-next`, 1,317,281 to 1,317,340, in `docs/research/seeds.json`.

## Why

Search in pots of two passed its paid test. The next base file is a bigger tree (`six-mwi`). Search gets one paid exam on it,
so what can be found and repaired for free comes first.

## Step 6.1: three checks, one page

One command takes a searcher's name and prints one page, in about 20 minutes on 4 cores. No matches, so no luck of the cards.

**A. What the played move gives up.** 20 real spots of each kind. The searcher's play for one round is scored against a best
reply to a converged solve of the same spot, with the ranges the searcher itself starts the round with. In % of the pot and in
big blinds a round. Kinds and their reference:

| Kind | Reference |
| --- | --- |
| River, two players | The same solver run on until it is within 0.1% of the pot |
| River, three players | A solver that updates every hand at once, 128 passes |
| Turn, two players | The same solver run on until it is within 0.25% of the pot, all rivers |
| Flop, two players | The same solver run on, with the same leaf tables. It says nothing about the leaf tables |
| River, four or more; turn and flop, three or more | **None that is cheap.** The page says so |

**Bar A, for each kind** (loss of the searcher, one standard error over the spots):
1. it gives up less than the plain file does on the same spots, by at least 2 standard errors of the paired difference; and
2. it gives up at most 5% of the pot a round, on average.

A kind that the searcher leaves to the file is reported and not judged.

**B. How well it guesses the others' cards.** The weight it gives the real hand against a blind guess, in bits (the mean log2),
at the start of the flop, the turn and the river. At the seven tuning tables, and among five copies of the file.

**Bar B:** at each table and street the score isn't clearly worse than blind (score plus 2 standard errors is at least 0), and
among copies it keeps at least 80% of the plain reading's score on each street.

**C. Thin rows and all-ins.** Over the searcher's own decisions in played hands: the share of rows from a multiway solve with
under 50 updates, and how often it goes all in, against the file at the same decisions, for pots of two and bigger pots apart.

**Bar C:** under 10% thin rows; and all-ins at most 2 times the file's rate plus 1 point, in each kind.

**The checks must fail today's known faults:** the searcher judged on 13 December in big pots (exact hands, no focus), and the
repaired one with 4,096 iterations on the river. If they pass either, the check is wrong and is changed before it is used, and
that is written here.

## Step 6.2: four repairs, one at a time

Judged on a lab file of `six-mwi` (10 card groups, about 40 minutes with the every-hand trainer), then once more on a second
training. Every repair is a setting that is off by default, and old results stay the same to the bit. A repair is kept if it
improves its check by at least 2 standard errors on the first file **and** on the second, on fresh spots, and makes no other
check fail that passed. Its cost in seconds a decision is reported and decides nothing.

| Repair | Its check |
| --- | --- |
| 1. More iterations on rivers with three or more: 32,768, 65,536, 131,072, 200,000 | A, river, three players. Doubling stops paying when it gains under 0.1 big blinds a round |
| 2. A share of blind guess in the reading of opponents: 5, 10, 20, 30, 50% | B. The smallest share after which no bigger one is better by 2 errors on the average over the seven tables, among those that keep 80% among copies |
| 3. Limps read as limps | First: how many limps does the plain reading still take for raises, now that the tree knows limps? Then B at stations, limped pots only |
| 4. Turns with three or more cut off at the river card | A slower reference made for this one question (below), as part of no standing check |

**Repair 2's second idea: a share that grows.** Only if no fixed share passes bar B. Written on 24 December, 02:12 UTC, before any
share was read. Every player is seen as one who, hand by hand, either plays like our file or plays blindly.

- In a hand, P is the chance that our file does everything this player has done so far, averaged over the cards they can hold. If they
  showed their cards at the end, it is the chance with those cards. Q is the same for a blind player, who picks each kind of
  move (fold, check or call, bet or raise) equally often.
- The share for a player in this hand: `s = b Q / (b Q + (1 - b) P)`. It goes into the range as the fixed share does.
- `b` is the player's base share. After D hands together, `b = (W s0 + sum of the s at the end of each hand) / (W + D)`. A new
  player starts at `s0`.
- Two settings: `s0` (0.1 or 0.3) and `W`, how many hands the start counts for (10 or 30). So four candidates, and
  nothing else to choose. A single move's chance under one in a thousand counts as one in a thousand.
- **How it is read.** Bar B as written, at the same tables. The hands of a table are played in order, and a new session starts every
  300 hands, as in the exam, so the time it needs to learn a player is part of the score: 600 hands a table, every one looked at. Chosen on file 1: among the candidates
  that pass bar B, the best average over the seven tables. If none passes, the best among those that keep 80% among copies is
  reported and nothing is kept. The choice is read once more on file 2, on fresh hands.
- **What it costs elsewhere.** A searcher with a memory can't be read by the attackers as a plain file can. The exam's rules for
  agents with memory apply.

**Repair 4's judge.** On three-player turns, a solve that updates every hand at once, over all rivers, with a small menu and a
sample of hands. Scored: the turn's play only, with the best play on the river after it, since both versions solve the river
again anyway. It counts as settled when its own play gives up at most 1% of the pot. If that reference doesn't settle in the time there is, repair 4 stays undecided and off, and this page says so.
Its size was set on 24 December, 04:59 UTC, on a held seed (1,317,331) and before the real turns were looked at: 20 turns, 150 hands a
seat, 500 passes, 6 hands scored a turn. On one small, deep pot the reference stood still at 12% with 40 hands a seat, and came down to
2.2% with 150 hands and 400 passes; ordinary pots were at 0.1 to 0.4%.

## Step 6.3

The lab match has its own plan, `MATCH.md`, written before it runs.

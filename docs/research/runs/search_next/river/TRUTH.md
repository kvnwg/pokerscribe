# Is a wrong guess of the others' hands what makes river search lose?

**Read on 24 December, 19:17 UTC (`truth/RESULTS.md`).** The guess costs 0.6 to 5.2 bb/100, everywhere. But on the outside bot's file even the truth wins little: nothing shown at `learned` (that half stops here), +1.3 ± 0.3
among five of our lab file (step 2 may be proposed). On our lab file there is much more to win.

The plan, written on 24 December 2026, 17:36 UTC, before a line of its code and before any figure. $0, lab only. It adopts nothing. This is step 1 of `READING.md`. If its answer is no, it stops here.

## The idea

Take rivers of two players from real tables. On each one, play the rest of the hand in three ways, against what the other player **really** holds and **really** does:

| Play | What it does on the river |
| --- | --- |
| `file` | The plain file |
| `guess` | Today's search: it guesses the other's hands from its own file, and adds 20% blind guess |
| `truth` | The same search, but it is given the other's real chances of every hand. No guess, nothing added |

Everything is worked out over all hands of both players, so the luck of the cards is out. Three figures a table, in bb/100:

- **`truth` minus `guess`: what the wrong guess costs.** No reading of the others can give back more than this.
- **`truth` minus `file`: the most any reading could win there over the plain file** (the manager's first wish). If it isn't above zero, search has no business at that table, however well it reads.
- **`guess` minus `file`: today's gain or loss.** The matches have measured it. So it is the check of the instrument.

## The tables

| The seat's file | The five others |
| --- | --- |
| **B, the outside bot's file** | `learned`, `formula`, `amateur`, five of our lab file, five of B |
| **Our lab file** (base 1 at 51.2 million) | `learned`, `formula`, `amateur`, five of a stranger lab file, five of B |

- Seed 1,316,685, a tuning seed of the exam that nobody used before. It gives the players, the cards and every draw.
- **Two tables decide:** B at `learned` (search lost 1.64 ± 0.41 there) and B among five of our lab file (it lost 1.26 ± 0.58, and it is the same lab file here). They get 45,000 hands each. The
  other eight get 22,500 and only explain.
- A weak table changes its five players every 30 hands. The error is taken over these changes, so two rivers against the same player count as one.

## What the other player really holds and does

- **A file** (B, ours) can say its chances for every hand. That is exact.
- **A weak player** can't. So it is asked 64 times with each hand, at every move it made, and again on the river. How big it bets doesn't depend on its hand in any of the three kinds (read
  in their code), so only "fold, check, call or raise" tells something. The hands that `truth` is given and the hands it is scored on come from **two separate sets of draws**, or it would
  profit from its own noise.
- A weak player's river bets come in many sizes. At every point they are put together to at most three, each played as its middle one.

## The bar, read once

The question has two halves, and each has its own remedy in `READING.md`. **Weak players: B at `learned`. Strong strangers: B among five of our lab file.** For each half, both must hold:

1. **`truth` minus `guess` is at least 1 bb/100, and at least 2 errors above zero.** Then the guess is the trouble there.
2. **`truth` minus `file` is at least 2 errors above zero.** Then a better guess can win something there.

If both hold, step 2 may be proposed for that half. If one fails, that half stops here. If both halves fail, nothing more is built.

**First the instrument:** if `guess` minus `file` is more than 2.5 joint errors away from its match at one of the two tables, nothing is concluded there until that is explained.

## The second suspect, kept apart

The other possible trouble is bets of a size the file doesn't know (the manager's second wish). Every difference above is split by decision: each decision of the seat has its own part of it, and the parts add up exactly. A
decision counts under the oddest bet that anybody else made before it, separately for bets before the river and on it:

- **known**: within 10% of a size the file could bet there itself;
- **near**: within 50%;
- **far**: more than that.

So the page says what share of the loss sits after unknown sizes, and what share of the rivers has them. **If the first bar holds, but more than half of what the guess costs sits after near and far bets while less than half of the
rivers have them, then the reading of sizes comes first**, before any weights. At the weak tables most bets are odd, so there the split can't say much. Among our lab file's players it can.

## What it leaves out

- Pots of three or more, and what search on the river does to earlier streets (nothing: it isn't on there).
- The cards the folded players took with them. Search leaves them out as well.
- `truth` knows the hands, not the habits. It still expects a good player's answers. What knowing the habits is worth is the council's subject.

## Size and time

- **Changed at 18:16 UTC, before anything was read:** the seed was 1,316,672 and had been used (`../../outside_bot/GAPS.md`). The sizes were 8,100 and 5,400 hands. In the pilots a river took only 1 to 3 core seconds, and
  8,100 hands would have left an error of up to 1 bb/100 on what the truth is worth. The bars are unchanged.
- **The pilots** (seed 1,316,660, 3,600 hands, 244 rivers: nine of the ten tables, and five copies of our lab file): every river could be worked out, no move without an explanation. Only times and errors were looked at, no average.
- **The errors to expect at the deciding tables:** about 0.1 to 0.3 on what the guess costs, 0.3 to 0.7 on what the truth is worth. The pilots were small, so these are rough.
- **Who plays what:** B's five tables on two free machines that have its file (`truth/split.sh`, one command each), our lab file's five on this one. An hour or two each (estimated).
  Nobody looks at the lines before every table is complete.

**Ready to start on the two machines** (from a checkout of `claude/river-truth-1`; it builds, plays, pushes its lines to `claude/truth-lines-1` and `-2`, and says finished; the same command goes on after a stop):

```bash
# The machine with B and the 452.8 million lab file: B among five of our file, then among five of itself
M=1 B="FILE.plcp?tables=DIR" LAB="FILE.bps?tables=DIR&read=never-all-in+near-all-in&map=1" bash docs/research/runs/search_next/river/truth/split.sh
# The machine with B alone: B at learned, formula and amateur
M=2 B="FILE.plcp?tables=DIR" bash docs/research/runs/search_next/river/truth/split.sh
```

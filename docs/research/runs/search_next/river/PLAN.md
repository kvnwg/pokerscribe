# Search on the river alone: is it better than the plain file?

**Played and read: it passes, big pots too (`RESULTS.md`).** Played on six machines instead of one, with six bases (`SPLIT.md`).

Written on 24 December 2026, before a hand of the match was played. $0, one free machine, lab files only. Nothing here adopts a version: the exam does.

## The question

Search on the river is the cheapest part of search. It needs no leaf tables, so nothing has to be bought, and it can sit on R4 as it is, and on the
outside file B. On paper it brings +3.6 ± 0.4 bb/100 among strong opponents (`../streets/PAPER.md`). R4 loses most of its gap to B in hands that
end on the river (`../../outside_bot/full_size/RESULTS.md`). So: does it bring real chips, and does it lose nothing at weaker tables?

## The players

One seat of six, the same cards, the same five others.

| Name | What it does |
| --- | --- |
| `file` | The plain file |
| `river` | Searches the river in pots of two. Everything else is the file's |
| `river, big pots too` | Searches the river in pots of three or more as well, with 32,768 iterations |

- Both searchers have 20% blind guess, the kept repair (`../README.md`).
- **Why the third one:** on paper big pots on the river are worth nothing among strong opponents (+0.04 ± 0.02: they come up once in 230 hands), but
  +5.8 ± 2.4 at stations, where they come up as often as pots of two.
- **It leaves out one half of the earlier repair, the focus on its own hand.** With the focus every hand has a solve of its own, so an attacker who asks what
  it does with each of its 1,000 hands sets off 1,000 solves a decision. Nobody could test such a version for holes, and so it can't sit the exam. Without the
  focus one solve answers for all hands. On the same 60 rivers of three at stations it gives up 0.27 big blinds a spot instead of 0.24, and the file 1.10. In % of the pot:
  4.4 ± 0.4 instead of 3.8 ± 0.4. (Seen before the match, `results/`.)

## The files

- **Two bases of R4's tree with R4's trainer**, 10 card groups. Base 1 has 204.8 million iterations: that visits each spot as often as R4's 4,096 million do
  with 200 groups. Base 2 has 51.2 million, as R+. So they also show whether longer training leaves search less to repair.
- **One stranger for both**: the same tree and trainer on other card groups, 51.2 million.

## The rule

The unit is a session of 300 hands. All-in equity counts. It is read once, when all rounds are done. A searcher **passes** if

1. it is ahead of the file among strangers by 2.5 standard errors, **and**
2. at each of the four weaker tables its result minus 2 standard errors is above -1 bb/100.

- An estimate below -1 at a weaker table fails it. If only the error is too big for point 2, the page says so.
- **`river, big pots too` goes to the exam instead of `river`** if it passes itself and is ahead of `river` by 2 standard errors over all five tables
  together, each counting the same. Otherwise `river` goes, if it passes.
- An illegal move stops the reading until it is explained.

## Size, price, and what it can see

From a pilot of 48 sessions among strangers and 16 at each other table (seed 1,316,660, read for spread and time only):

| Table | Core seconds a session, all three | Spread of `river` minus `file` | Sessions | Error to expect |
| --- | --- | --- | --- | --- |
| `strangers` | 6 | 23 | 6,000 | **0.30** |
| `stations` | 25 | 22 | 1,000 | 0.7 (big pots 1.9) |
| `formula` | 13 | 17 | 1,000 | 0.5 |
| `amateur` | 11 | 22 | 1,000 | 0.7 |
| `learned` | 9 | 20 | 1,000 | 0.6 |

- 20 rounds, one base a round, about 6.5 hours on 4 cores, after 3.5 hours of training. Three quarters of a bb/100 among strangers is enough to pass point 1.
- At a weaker table point 2 holds in 9 of 10 matches if the searcher is truly 0.8 to 1.3 ahead there. If it is only level, it holds in 3 or 4 of 10. On
  paper it is 3 ahead or more.
- Seeds: the match on the exam's tuning seed 1,316,664. Trainings 1,317,333 (base 1), 1,317,338 (base 2), 1,317,340 (stranger).

## Afterwards: the attackers

`fcpa6` and `wide-t` play the same deals against base 1's plain file and against each searcher (seed 1,316,665): 24,000 deals and 4,000. That tells to about 1.4 and
3.5 bb/100 whether they win more from the searcher. It decides nothing here. The exam does that with 100,000 and 22,000 deals.

## What it can't show

- **R4 has 200 card groups, not 10.** Its river has less to repair. The free way to see how much less: `search quality --table copies --kinds river2` on R4 itself.
  It counts what R4's own river play gives up, in about ten minutes on 4 cores (`FOR_THE_EXAM.md`).
- The strangers are ours. The outside bot isn't among them.

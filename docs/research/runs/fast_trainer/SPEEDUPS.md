# Three small speed-ups that change nothing

Part 2 of the faster trainer (decision 2 of the engineering audit, approved by the owner on
23 December 2026; the audit's appendix, section 7). They speed up today's trainer and the trained
attacker (BR6, `blueprint respond`), which both play through one traversal. Every file they write
is the same as before, bit for bit.

## What they are

1. **Look cards up only when they are needed.** Before, every deal looked up the card group of
   all six players on all four streets, and ranked all six hands. Most of that was never used,
   because most hands end early. Now a group is looked up when its player first acts on that
   street, and the hands are ranked at the first showdown of the deal. (`Game::look`)
2. **Take moves back instead of copying.** Before, each move was played on a copy of the whole
   position, cards and groups included. Now it's played in place and taken back afterwards.
   (`Game::visit`)
3. **Pay only the trained player.** Before, each ending worked out what all six players win, side
   pots and all, and used one of the six numbers. Now it works out that one. Endings with side
   pots still go through the full rules. (`winnings_of`)

## What they save

The full tree (six-lean, 200 card groups, the dense layout), 4 threads on a 4-core container.
The speeds are taken in turn, in both orders, so that a busy neighbour hits all of them. "Without
it" is the program with the other two and not this one.

| Speed-up | Speed without it, against all three | Time it saves |
| --- | ---: | ---: |
| 1. Look up when needed | 0.75 ± 0.04, 0.71 ± 0.02 | about 27% |
| 2. Take moves back | 0.78 ± 0.05, 0.82 ± 0.03 | about 20% |
| 3. Pay one player | 0.89 ± 0.04, 0.93 ± 0.02, 0.96 ± 0.02, 0.96 ± 0.05; together 0.94 ± 0.01 | about 6% |

The line was 5%. The first two are far over it. **The third is close to it**: its readings run from
4% to 11%, so I read it four times. It stays, because it's over the line on all of them together
and a test checks it against the full rules.

**All three together:** 9.4M to 16.2M positions a second on 4 threads (1.71 ± 0.02 times, 3 rounds,
12 seconds of warm-up). With 10 card groups and one thread, 1.72 times. The attacker with one thread
1.71 times.

These are 4-core numbers. On 64 cores more of the time goes to waiting for memory, so the gain can
be smaller there. Nobody has measured it yet.

## Same bytes

| Check | Result |
| --- | --- |
| The program from `main` and this one, 10 card groups, 400,000 iterations, one thread | the same checkpoint (1.9 GB, compared byte by byte), the same strategy file |
| The same with all 200 card groups, 40,000 iterations | the same checkpoint (35.3 GB, by its sha256), the same strategy file |
| The attacker from `main` and this one, 300,000 iterations, one thread, then 2M hands | the same response, the same result to the last digit |
| `engine/crates/blueprint/tests/speedups.rs`: small games of 2, 3 and 6 players, with and without 1 and 2; plain, whole-number regrets with linear weighting, pruning, outcome sampling; the trainer and the attacker | the same checkpoints |
| The same file: every line of random deals | taking a move back leaves the position as it was; looking up changes no key and no payoff |
| `winnings_split_like_nlhe`: 5,000 random hands of 2 to 6 players with side pots, ties and rakes | one player's pay is the full payoff's, for each seat |

With several threads two runs were never the same bytes, before or now.

## What to watch

- **An attacker trained for a set time is now stronger**, because it gets through 1.7 times the
  iterations. A BR6 number from before can't be compared with one from now if both were trained by
  `--seconds`. Train both sides with the same program, or by `--iterations`.
- **Today's trainer gets faster too.** The mark for the new trainer is "at least 4 times less
  computing than R+ took", from R+'s own log, and that stays as it is. But the choice it stands
  for is between the new trainer and today's trainer with these speed-ups, so the full-size run
  should report that figure as well.
- A solver that walks a table game without calling `look` (the full-width ones, for tests) now
  works a group out each time it asks for it. The answers are the same.

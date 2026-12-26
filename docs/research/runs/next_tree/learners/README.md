# Does the bigger tree close the hole that learners find? ($0)

**ANSWER, 06:13 UTC, 26 December 2026: a part, not the hole. Somebody who learns only by playing still wins 369 bb/100 from five of the bigger tree, against 526 from five of today's (-157 ± 5, 30% less).** Betting one big blind instead of checking works against it exactly as before. The free reading rule `tiny-check` mends that trick for both trees. The plan below was written at 05:53, before anything ran. A lab test: it adopts nothing, launches nothing and changes no rule.

**Like you're five.** Tonight somebody who starts with nothing learned to beat our best bot badly, by betting sizes that it doesn't know. The bigger tree knows more sizes. Does the same trick still work against it?

## What came out

**A. Learners with one million hands, many bet sizes, five of the same file against them** (bb/100, 300,000 hands, the same cards):

| | Today's tree | The bigger tree | Difference |
| --- | --- | --- | --- |
| Training 1 | +530 ± 6 | +370 ± 5 | -160 ± 5 |
| Training 2 | +521 ± 6 | +368 ± 6 | -153 ± 6 |
| **Both** | **+526 ± 6** | **+369 ± 5** | **-157 ± 5** |
| Of it: hands that are over before the flop | +183 ± 2 | +230 ± 17 | +47 ± 15 |
| The others, if everybody checked from the flop on | -307 ± 7 | -262 ± 9 | +45 ± 16 |
| Betting on the flop, turn and river | +649 | +400 | **-249** |

- **By the plan's words this is "a part".** "Closes" would be under half.
- **All of the gain is after the flop.** There the bigger tree knows more bets and raises. Before the flop it gives away as much as today's tree or more: it doesn't know a first raise above 2.5 big blinds.
- **More than I expected** (I had written 5 to 20% less).
- The full-size `big-tree` lost 488 ± 9 to the same kind of learner. So a small file of today's tree is a fair stand-in for it here.

**B. Ordinary people who are told the trick** (1,000 sessions of 1,000 hands, the same people and cards; what the file wins, bb/100):

| File | People as they are | Told: one big blind instead of checking | What the trick costs | Told that and to raise big | What both cost |
| --- | --- | --- | --- | --- | --- |
| Today's tree | +20.2 ± 1.2 | -7.6 ± 1.1 | **-27.8 ± 1.0** | -15.3 ± 1.2 | -35.5 ± 1.1 |
| The bigger tree | +21.2 ± 1.1 | -7.7 ± 1.1 | **-28.9 ± 0.9** | -13.6 ± 1.1 | -34.8 ± 1.0 |
| Today's, `tiny-check` | +20.8 ± 1.2 | +15.3 ± 1.2 | -5.5 ± 0.9 | +12.0 ± 1.3 | -8.8 ± 1.1 |
| The bigger, `tiny-check` | +21.8 ± 1.1 | +15.2 ± 1.2 | -6.6 ± 0.9 | +12.0 ± 1.3 | -9.7 ± 1.0 |

- **The bigger tree changes nothing about the trick,** as expected: its smallest bet after the flop is a third of the pot, as today's.
- **The rule wins back four fifths of it, with either file,** and costs nothing against people as they are (+0.6 ± 0.3).

**C. The learners against both files with `tiny-check`:** running, done by about 06:25 UTC.

## What is played

Both files are machine 1's of the night's look: `wide` and `mwi`, 36 card groups, 160 minutes (`../longer/PLAN.md`). The programs are those of `../../adapting/` on `claude/people-kind-1` at `e1747ef5d`; only the seeds that the people's program accepts are widened by this look's own (`learners.sh`).

| Part | What | Against | How much |
| --- | --- | --- | --- |
| A | Fresh learners, one million hands, many bet sizes, two seeds each | five of `wide`, five of `mwi` | judged over the same 300,000 hands |
| B | The five everyday people: as they are; told the trick (bet one big blind after the flop instead of checking); told the trick and to raise big before the flop | `wide`, `mwi`, and both with the reading rule `tiny-check` | 1,000 sessions of 1,000 hands, the same cards |
| C, if B says that `tiny-check` works here | Part A again, against both files with `tiny-check` | the same | the same |

## How it is read

- **Part A:** what the learner wins from `wide` less what it wins from `mwi`, by session on the same cards, both seeds together. The error is the larger of the cards' and the seeds'. **"Closes" would mean less than half of what it wins from `mwi`.** Anything between is "a part", with its figure.
- **Part B:** what the trick costs each file: told people less the same people as they are.
- One training stands behind each file. So this is about this pair, not about every such file.

## What I expect, before any figure

- **Tiny bets: no difference.** The smallest bet after the flop is a third of the pot in both trees, so both read one big blind as that. `tiny-check` should help both alike.
- **The learner: a small part, 5 to 20% less from `wide`.** The attacker with the same sizes, who holds the file and looks one step ahead, wins 29 ± 4 less of 336 from it. `wide` knows a second re-raise (4.3 times) and more sizes on the flop, but no first raise above 2.5 big blinds, and that is where half of the learner's winnings begin.

## Seeds

1,319,711 to 1,319,730, `next-tree-learners` in `docs/research/seeds.json`: trainings 1,319,711 and 1,319,712, the hands to judge on 1,319,713, the people's cards 1,319,714, practice 1,319,729 and 1,319,730, the rest held. The people are the folk's open ones of 1,317,857, as in `../../adapting/`.

# Does the bigger tree close the hole that learners find? ($0)

**PLAN, 05:53 UTC, 26 December 2026, written before anything of it ran.** The manager's order of 05:46 UTC. A lab test: it adopts nothing, launches nothing and changes no rule.

**Like you're five.** Tonight somebody who starts with nothing learned to beat our best bot badly, by betting sizes that it doesn't know. The bigger tree knows more sizes. Does the same trick still work against it?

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

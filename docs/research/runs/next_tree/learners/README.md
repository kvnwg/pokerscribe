# Does the bigger tree close the hole that learners find? ($0)

**ANSWER, 06:23 UTC, 26 December 2026. What somebody wins who starts with nothing and learns for a million hands, from five of the same file, in bb/100:**

| | Today's tree | The bigger tree |
| --- | --- | --- |
| The file as it is | **+526 ± 6** | **+369 ± 5** |
| With the free reading rule `tiny-check` | +402 ± 8 | **+207 ± 5** |

- **The bigger tree alone closes a part: 30% less.** With the reading rule it is 61% less than today's tree as it stands. **Together they close more than half, and neither does it alone.**
- **The hole is still there: +207 is 41 bb/100 from each of our five seats.** What is left is before the flop: neither tree knows a first raise above 2.5 big blinds.
- **The trick of betting one big blind instead of checking works against the bigger tree exactly as before.** The reading rule mends four fifths of it for both, for free.

**To ask the same about another file, `five` above all: one command, [`FILES.md`](FILES.md).**

A lab test: it adopts nothing, launches nothing and changes no rule. The plan below was written at 05:53, before anything ran.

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

**C. New learners against both files with `tiny-check`** (they never met the files without it):

| | Today's tree | The bigger tree | Difference |
| --- | --- | --- | --- |
| Training 1 | +410 ± 8 | +203 ± 6 | -207 ± 7 |
| Training 2 | +394 ± 8 | +212 ± 5 | -182 ± 7 |
| **Both** | **+402 ± 8** | **+207 ± 5** | **-195 ± 13** |
| Of it: hands that are over before the flop | +180 ± 2 | +215 ± 10 | +35 ± 10 |
| The others, if everybody checked from the flop on | -309 ± 3 | -223 ± 15 | +86 ± 14 |
| Betting on the flop, turn and river | +531 | +215 | **-316** |

- **Which rule this is (noted 06:40 UTC):** `tiny-check` as it stands in commit `474efef0a` of `claude/people-kind-1`. It may have a fault in pots of three and more: if somebody checked before the tiny bet, he has to answer it after our game thinks the street is over, and from then on the file only checks and calls. Its author is looking at it. A mended rule could only do better than part C and B's last two rows, as I read it; the figures here are the unmended one's.
- **There is a second free rule since** (`47b18a209`, same branch): the file folds less to bets smaller than any it knows, by their price. Against `big-tree` it closes the learner's hole after the flop completely (+257 before, -19 after). It isn't in the figures of this page.
- **The rule helps the bigger tree more** (-162 against -124): the learner who loses the tiny bet has fewer other foreign bets to fall back on there.
- **After the flop little is left to take from the bigger tree:** +215 for the bets, less the 223 that the learner pays to see flops with weak hands. As I read it, he keeps about what he wins before the flop. So the next size to learn is the big raise there.
- **What it means for the full-size training:** `wide`'s sizes after the flop and the reading rule belong together. The tree itself needs no bet of one big blind for this, but that isn't tested against a tree that has one (`../one_tree/README.md`).

**Limits:** one training stands behind each file, 36 card groups, 160 minutes. A million hands: with ten million the learner won 568 instead of 488 from `big-tree`. The council isn't at these tables.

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

1,319,711 to 1,319,730, `next-tree-learners` in `docs/research/seeds.json`: trainings 1,319,711 and 1,319,712, the hands to judge on 1,319,713, the people's cards 1,319,714, practice 1,319,729 and 1,319,730, the rest held. The people are the folk's open ones of 1,317,857, as in `../../adapting/`. (Their row in `engine/crates/folk/DECISIONS.md` comes to main with that branch; this look belongs in it too.)

Raw rows: `rows/`. `python3 read.py rows` reads them again after `tar xJf rows/people.tar.xz -C rows`.

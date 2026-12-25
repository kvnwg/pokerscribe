# The limp review: the answer (24 December 2026, $0)

**The question.** Should our next file let seats other than the small blind limp (only call the big blind, instead of raising)? The review of 22 December asked for ten checks before anything is paid. All ten are done.

**The answer: yes, everyone may limp, if the file also learns the two raises it was missing.** That tree is called MWI here and `six-mwi` in `../../big_tree/`. This page launches and changes nothing.

## Like you're five

Our team was clumsy in crowded games, and limping makes more crowded games. A bully won by using a move that our team had never been taught. We tried three things:

- **Limp less.** The team is just as clumsy, it only meets fewer crowded games. And it wins less.
- **Practise longer.** The team wins more from weak players, but the bully still wins as much.
- **Teach the move**, and a second one. That works. The bully's extra win almost disappears, and the team still beats the one that doesn't limp.

It isn't free: with the two moves the team wins about 0.9 less from weak players than the team that only limps.

## The ten checks

M: everyone may limp. L2: three seats, two limpers at most. S: only the small blind (today's tree). bb/100, ± one error.

| | Asked | Answer | Where |
| --- | --- | --- | --- |
| 1 | Was limping judged on too short a training? | For M yes: its lead over S grows from +0.47 ± 0.36 to **+2.59 ± 0.31** with eight times the training. For L2 no: it stays near +1.1. **The hole doesn't shrink** in either | `../blueprint2/limp_remedies/length/` |
| 2 | Does limping from fewer seats repair the hole, or avoid it? | **It avoids it.** Hand for hand L2 loses as much as M in limped pots of three or more; it is in them less than half as often | `mechanism/` |
| 3 | What happens in the limps a tree leaves out? | Mostly cheap. L2 has one rare gap that costs about 30 big blinds each time. No translation bug found | `mechanism/` |
| 4 | Is the attacker's extra win real? | **Real, but local.** fcpa6 can't punish S before the flop; attackers that can (wide-T, ABR6) find M as hard to beat as S, or harder | `lbr6_power/` |
| 5 | Which repair works? | A pot-size raise in pots of three or more, and raises over limpers that grow with their number. **Both together: MWI** | `remedies_screen/` |
| 6 | Are the tests large enough? | They weren't. The owner adopted the larger ones on 22 December | `lbr6_power/` |
| 7 | What do we play until then? | Mark 3's 4,096M file, adopted by the first exam on 24 December (R4) | `design/FALLBACK.md`, `../../exam/first/` |
| 8 | How would a full-size training look? | One tree, one training. Its price of $17 to $24 is out of date: with the faster trainer such a training is planned at about $5 (not approved) | `design/`, `../../trainer_hands/full_size/` |
| 9 | Is there a better use of the money? | The two-file router and one more reading of Route L's file were both weaker than the repair | `design/ALTERNATIVES.md` |
| 10 | What follows from all of it? | This page, by the rule below | `design/SYNTHESIS.md` |

## The rule, written on 23 December before the results, and what it picks

`design/SYNTHESIS.md`, section 9.1. The figures are #302's (`remedies_screen/README.md`, sections 4 and 6).

| Condition | MWI | |
| --- | --- | --- |
| The repair holds when the attacker raises half a pot or two pots instead of one | 0.42 of M's loss repaired there, 0.57 at the size it was taught | holds (MW: not settled. L2W: doesn't hold) |
| Closes the first hole; the second is smaller; no other attacker wins clearly more | +0.67 ± 0.56 left of +6.87; 31 of 56 left; none | yes |
| 1. Doesn't lose M's strength at 256M | +0.04 ± 0.76 | yes, as written. **See below** |
| 2. The hole is still closed at 256M | +0.26 ± 0.73, M +6.87 ± 0.74 | yes |
| 3. Ahead of S at 256M | +2.30 ± 0.71 | yes |
| 4. The no-limp tree with the same raise isn't clearly better | MWI is 2.68 ± 0.77 ahead of it | yes |

**So the rule picks MWI.**

**Condition 1 passed because the test was coarse.** A test six times finer, on the same files, does see a loss: MWI is **0.91 ± 0.12** behind M over ten weaker tables, and 1.80 ± 0.21 at the exam's three weak kinds. It is still ahead of S there, by +1.35 ± 0.12 and
+0.98 ± 0.20. The rule isn't changed afterwards; whoever decides about money should know both figures.

## What it doesn't show

- **All of this is a small lab**: 10 card groups, and at 256M one training of each tree. At full size only M was read (Route L): +3.33 ± 0.15 at weak tables, -0.25 ± 0.12 among strong files, and refused, because fcpa6 won 8.04 ± 1.51 more from it than from R+ (`../../exam/first/`).
- **Limps win against weaker players only.** Nothing here shows a gain among strong files.
- **The repair works best at the size it was taught.** It takes away 0.57 of M's loss there and 0.42 at the two other sizes. In limped pots of three or more, an attacker who picks the size still wins at least 5.3 from MWI (M: 9.2).

## Not done, on purpose

The split of Route L's lead by kind of hand (`design/x4_split.py`): it needs both full-size files and changes nothing in the choice. Route L's two 88 GB checkpoints stay until 16 January 2027, when the owner decides about them.

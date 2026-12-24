# Where the outside bot's file B has nothing stored

24 December 2026, $0, tuning seeds. **B's own simple rule there is hard to beat. The best other answer brings back +0.14 ± 0.03 bb/100, not the 1 that was hoped for.
So this doesn't close B's gap to R4 (-0.68 ± 0.32).** Its second use may matter more: the attacker wide-T won 12.7 ± 5.2 less from B with it.

## Where it happens

18,000 sessions, 5.4 million hands (seed 1,316,672). 8,723 of them, 0.16%, had such a decision.

| What was odd | Share of these hands |
| --- | --- |
| **A fourth raise before the flop that isn't all in** (mostly one pot in size). B's game has only all in there. It is lost for the rest of the hand | **38%** |
| A first raise before the flop in an odd size. B follows it, but later its file has nothing for that hand | 17% |
| A raise over a bet after the flop that B's game has no move for: lost | 17% |
| No odd bet at all, the file just has nothing | 7% |
| The rest | 21% |

- **Two players in most of them** (73%), 100 big blinds, no stack is odd: all stacks are equal.
- **Limps aren't the reason.** B's game has the call, so a limp is never an odd move to it.
- **The -3.0 bb/100 at the amateurs is mostly gone before.** On average B has 26 big blinds in the pot when its file first has nothing. From there on it *wins*
  11 back a hand (formula 25, learned 37). So the hands are expensive, the rule isn't bad.

## What else could it do there?

Trial seed 1,316,673, 6,000 sessions a kind, on the same cards. bb/100 against B as it is.

| Answer | Formula | Amateur | Learned | Together |
| --- | --- | --- | --- | --- |
| Always check or fold | -3.24 | -1.63 | -4.15 | **-3.01 ± 0.13** |
| `careful`: the rule, but against hands the others would raise with | -1.23 | +0.43 | -1.05 | -0.62 ± 0.09 |
| `group`: the stored answer of the hand that wins most nearly as often | -0.03 | -0.69 | -0.15 | -0.29 ± 0.05 |
| **`shove`**: a raise its game doesn't have is read as all in, and its call is all in | -0.14 | +0.66 | -0.17 | +0.12 ± 0.08 |

`careful` and `shove` help against the amateurs and cost against the other two. Probably the amateurs hold something when they raise so often, and the others often
don't. To know which one sits there is the
council's work, not a fixed rule's.

12,000 more sessions a kind on the same seed: `shove` +0.10 ± 0.06, `late-shove` (the same, but not before the flop) +0.06 ± 0.03.

## The choice and the fresh seeds

`shove` was written down and pushed before the fresh seeds. It had to be above 0 by 2.5 errors on both together. 36,000 sessions a kind, seeds 1,316,674 and 1,316,675:

| | Formula | Amateur | Learned | **Together** |
| --- | --- | --- | --- | --- |
| **`shove`** | -0.23 ± 0.06 | +0.78 ± 0.05 | -0.14 ± 0.05 | **+0.14 ± 0.03**, 4.3 errors: passed |
| `late-shove`, only reported | +0.04 ± 0.01 | +0.12 ± 0.03 | +0.09 ± 0.04 | +0.09 ± 0.02 |

By seed, `shove` read +0.10 and +0.17. It is a real gain, and a small one. It costs a little at two of the three kinds, `late-shove` at none.

## The attackers

Trial seed 1,316,673, B with `shove` against B as it is, on the same deals:

| | From B | From B with `shove` | Difference |
| --- | --- | --- | --- |
| fcpa6, 10,000 deals | 36.8 ± 4.1 | 36.8 ± 4.1 | 0: it never makes such a raise |
| **wide-T, 4,200 deals** | 196.9 ± 10.8 | 184.2 ± 12.0 | **-12.7 ± 5.2** (2.4 errors) |

wide-T may raise by the smallest amount, and nearly a quarter of its deals changed. So these spots are rare among weak players and frequent for an attacker who
looks for them. The figure is just short of the usual 2.5 errors and wasn't repeated.

**If we build on B, I'd keep `shove`**, more for the attackers than for the weak tables. That needs a repeat of wide-T on fresh deals first. Nothing is adopted here.

## How it was done

`engine/crates/exam/examples/nothing_stored.rs` plays the sessions and lists every such hand. The answers are part of the name: `plcp:FILE?tables=DIR&gaps=shove`
(or `late-shove`, `group`, `fold`, `careful`). Without `gaps=` the reader is B, unchanged. Attackers can read only the two shoves, the others are refused.
Raw results: `gaps/`.

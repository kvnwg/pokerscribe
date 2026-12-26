# Do finer cards make our file easier to attack? The plan ($0)

**Written on 26 December 2026 at 14:40 UTC, before anything here was trained.** It adopts nothing and stops nothing. The rule that chooses the cards stays the one of [`../../shared_tree/FINER_FIVE.md`](../../shared_tree/FINER_FIVE.md). This page puts one more figure beside its answer.

**ANSWER (16:58 UTC, 26 December): NO. The attacker with ordinary bets (fcpa6) wins 2 to 3 less from finer cards than from 200 groups, also after little training.** It changes nothing any more: `five` keeps 200 groups for another reason (`FINER_FIVE.md`, 16:49 UTC), and the test ended after its first set. bb/100 for one seat, 200,000 deals, the same for every file:

| | fcpa6 wins outright | More than from `k200` |
| --- | --- | --- |
| **After 20 million rounds** | | |
| `k200`, 200 groups on every street | 90.96 ± 0.89 | |
| `flop`, 1,000 on the flop | 89.87 ± 0.89 | **-1.10 ± 0.86**, one training each |
| **`flopturn`**, 1,000 on the flop, 550 on the turn | 88.87 ± 0.88 | **-2.09 ± 0.88**, one training each |
| `flopturn`, a second machine's pair, 100,000 other deals | on its page | **-3.5 ± 1.2** (16:39 UTC, `../../shared_tree/FINER_FIVE.md`) |
| **`flopturn`, both pairs together** | | **-2.6 ± 0.7** |
| `turn`, a second machine's pair, 100,000 other deals | on its page | **-0.5 ± 1.2** (16:36 UTC, `../../shared_tree/FINER_FIVE.md`) |
| **After 7 million rounds, the same trainings** | | |
| `k200` | 90.24 ± 0.89 | |
| **`flopturn`** | 87.32 ± 0.88 | **-2.92 ± 0.90**, one training each |

- **So little practice doesn't open a hole for this attacker.** After 7 million rounds `flopturn` has lost its lead among strangers and is behind at the weak tables (`FINER_FIVE.md`), but he wins no more from it than after 20 million.
- **Why less?** Not shown.
- **The lab's 3 to 4 more with 60 groups than with 36 don't come back here.** There a training had a fixed time, here a fixed number of rounds.
- **The errors are the deals' alone.** One training stands behind each file. Only `flopturn` after 20 million rounds has a second pair, and it says the same.
- **Both files after 7 million rounds come from the trainings of the lines above,** so that row is no second witness.
- **He wins far more from this small tree than from `big-tree` (39.7 ± 2.7):** it knows fewer bets. So only the differences say anything here.
- **Not played:** `flopriver`, the second set, the rest of `flop`. My training of `turn` was stopped half way. The rows are in [`lines/`](lines/).

**Like you're five.** The bot sorts hands into drawers. With more drawers it tells hands apart better, but each drawer gets less practice. Somebody who knows our book looks for drawers with too little practice. Does he win more when there are more drawers? No, a little less.

**Why:** in the lab the attacker with ordinary bets (fcpa6) won **3 to 4 more** from the same tree with 60 card groups than with 36, on both machines and from both trees (`../longer/results/finer.txt`). `FINER_FIVE.md` says itself that no attacker plays there. The tree is bought once, and its cards may be chosen at 15:35 or 17:05 UTC.

**What is at stake is less than it sounds.** `big-tree` stood 1.2 under the fixed file (R+) in its exam. By the exam's own program (`../one_tree/chances.py`, a quarter of the lead lost) the file is stopped by fcpa6 in 0 of 100 cases if he wins 3 more than from R+, in 10 if he wins 5 more, and in 53 if he wins 7 more. **So finer cards may cost up to about 5 before the exam's answer is in danger.** Below that it is only a price that should be known.

## How much practice does a flop group get at full size?

**In rounds a group far more than in the small tree, so this doesn't speak against finer cards by itself. But in rare spots about a third.** (Asked by the manager at 14:46 UTC.)

| | Rounds | Groups on the flop | Rounds a flop group |
| --- | --- | --- | --- |
| `big-tree`, today's best file | 1,438 million | 200 | 7.2 million |
| `five` at full size | **818 million** (not 2 billion) | 200 | 4.1 million |
| **`five` at full size, `flop`** | 818 million | **1,000** | **0.82 million** |
| The small tree of `FINER_FIVE.md` | 20 million | 1,000 | 0.02 million |

**With `flopturn` the turn is thinner too:** 550 groups instead of 200 leave a turn group 1.5 million rounds at full size (`five` with 200: 4.1, `big-tree`: 7.2).

- **Rounds a group can't be compared between trees of different size.** The small tree has 0.40 million decisions, `five` 12.9 million, 32 times as many. Per decision and group the full run gives about 1.3 times the small tree's rounds on average.
- **It isn't spread evenly.** Spots that come up all the time get 10 to 20 times more practice at full size. By the share of all spots ever visited, the full run stands where the small tree stands after 7 million rounds, not 20 (both from `FINER_FIVE.md`). **There the small tree flatters finer cards.**
- **So the files after 7 million rounds are the fair look at rare spots.** `FINER_FIVE.md` plays them last and lets no rule read them. I would look at them before finer cards are bought: if a row that is ahead after 20 million rounds is behind after 7, that speaks against it.

**A correction to how my own line can be read: finer cards do bring something at equal training per group, about 0.9.** The -0.04 in `../longer/results/finer.txt` is the change of the bigger tree's **lead**, because both trees gain nearly the same. Among strangers, 60 groups against 36 with as many rounds a group: today's tree +1.06 and +0.80 on the two machines, the bigger one +1.11 and +0.61 (one error about 0.2 each, read off the curves).

## The test

- **The small tree and the real card tables of `FINER_FIVE.md`:** 200 groups on every street (`k200`), and `flop`, `flopturn`, `flopriver`, each trained for the same 20 million rounds. **Since 14:45 UTC, before anything was trained, the files after 7 million rounds are attacked too** (above). The tables have to have the same sums as there.
- **fcpa6 plays 200,000 deals against each file, the same deals for all.** Two sets of trainings (seeds 1,319,715 and 716, deals 1,319,717).
- **The order since 16:39 UTC, when `flopturn` had stayed ahead of `turn`:** `flopturn` and `k200` after 7 million rounds, then set 2 of both. My training of `turn` was stopped half way, no figure of it exists here. `flopriver` and the rest of `flop` are left out (the manager, 15:52). The order before: set 1 first, `k200` and `flop` before the other two, and their files after 7 million rounds right behind. Then `flopturn` and `flopriver`, then set 2, then the rest. About 3 hours (estimated), one machine.

## How it is read

- **The figure:** what fcpa6 wins more from a row than from `k200`, bb/100 for one seat. Its error is the larger of the deals' and how far the two sets lie apart. **Set 1 alone doesn't show the luck of the trainings.**
- **It is an estimate, not a gate, so it may be looked at more than once:** when `flop` is there (about 15:55, estimated), when set 1 is through, and at the end.
- **A second machine plays a pair of its own since 15:50 UTC** (`../../shared_tree/finer_fcpa6.sh`: other trainings, 100,000 other deals, first figure at about 16:50, estimated). **How the pairs are put together, written before any of them is seen:** the mean over the pairs, each weighted by its deals. The error is the larger of the deals' and the trainings' (how far the pairs lie apart, divided by the root of their number). The rule below is the same for one pair and for all together.
- **What I say then:** 5 or more, by 2 errors: I advise against that row. Under 5: no objection, and the figure stands beside the row. The manager holds the launch if my figures speak against the row that look 1 names, and takes the best row left (14:46 UTC).

## What it can't see

- The tree is small and well practised for its size, `five` isn't. The lab's 3 to 4 came from trainings by the clock, where more groups meant fewer rounds for each. At full size a row's finer groups get a part of what `five` gives them with 200: a fifth on the flop, and with `flopturn` a bit over a third on the turn.
- One attacker, one kind. wide-T has much more room in the exam (20) and isn't played.

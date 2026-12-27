# What could come after `five`? More bet sizes, counted first ($0)

**ANSWER (both pairs read once, 09:39 UTC, 27 December 2026, $0): yes by the rule, `late` goes on the waiting list. But it isn't worth a full-size training as it stands.** `late` is `five` with five bet sizes instead of three on the turn and river in pots of two.

| bb/100, `late` less `five`, two pairs of trainings, 160 minutes each, 60 card groups | Both | First pair | Second pair |
| --- | --- | --- | --- |
| **Weak tables, mean** | **+0.52 ± 0.17** | +0.53 | +0.50 |
| **Among strong strangers** | **-0.28 ± 0.15** | -0.31 | -0.24 |
| Folk, formula, amateur, learned (cards' error 0.16 to 0.22) | +0.83, +0.67, -0.19, +0.77 | +0.43, +0.89, -0.05, +0.87 | +1.22, +0.46, -0.34, +0.67 |
| The outside bot, `third`, `lean` (cards' error 0.09) | -0.38, -0.14, -0.32 | -0.27, -0.23, -0.44 | -0.49, -0.05, -0.19 |
| fcpa6 wins more | -0.1 ± 0.8 | +0.9 | -1.0 |
| wide-T wins more | **-25 ± 5** | -17 | -33 |
| *No rule: at equal rounds, weak tables* | *+0.72 ± 0.20* | *+0.68* | *+0.76* |
| *No rule: at equal rounds, strangers* | *+0.04 ± 0.17* | *-0.08* | *+0.16* |

- **The yes is as narrow as the first one.** 0.50 was asked for at the weak tables, 0.52 came. Among strangers "not behind by 2 errors" holds by 0.03. I had expected a no, three times in four.
- **The two pairs agree almost to the digit.** So the lead at the weak tables is real, and so is the lag among strangers when both train for the same time. The rule reckons with more luck of the trainings (0.2 a pair) than these two show, and that is what lets the lag pass.
- **The lag may be missing practice.** In the same time `late` got 54.9 and 62.9 million rounds, `five` 68.1 and 91.6. At equal rounds the two would be about level among strangers. That is worked out from `late`'s own gain in the first pair, not played.
- **What it would do in an exam** (`../one_tree/chances.py`, the program that had to say 0.50 before `five` was launched, in the row where a quarter of the lead is lost): **0.03 with these figures, 0.20 with the ones at equal rounds.** A lead of half a big blind at the weak tables alone is too small for the exam to see clearly twice.
- **And two doubts it doesn't touch:** the check for holes, which `five` passed at 4.37 of 5, and our best bot's own thinking, which sits exactly where `late` has its new sizes.

**What comes next:** by the rule a test with the thinking switched on. It is on the waiting list (`late-tree`) and waits for `five`'s own exam with the thinking. **My advice: only if machines stand idle then.** With these chances it could at best lead to a training that the project's own rule wouldn't allow. For the next file something with a larger lead is needed: about +0.9 at every weak kind of the exam with nothing lost among strangers, or about +0.65 among strangers (the same program, chance one half).

Rows: `lines/pair-1/`, `lines/pair-2/`. The reading: [`results/both.txt`](results/both.txt), the first pair alone: [`results/late60.txt`](results/late60.txt).

**ANSWER of the count (22:27 UTC, 26 December 2026): not in pots of three or more players, but on the turn and the river in pots of two.** There five sizes instead of three cost 19% more places, and the tree then knows 5 to 11 points more of the weak players' bets. `five` had gained 3 to 6 points over today's tree. **Whether that wins anything is tested next, at $0, with the rule below.** Nothing is proposed, nothing is launched, and `five`'s exam doesn't depend on it.

**The first pair (read once, 01:57 UTC, 27 December): mixed. At the weak tables `late` is +0.53 ± 0.24 ahead, among strong strangers -0.31 ± 0.22 behind.** By the rule below that is a yes by a hair, and all it buys is a second pair of trainings. It isn't shown that `late` is better, and it proposes nothing. [`results/late60.txt`](results/late60.txt)

## The first pair: `late` less `five`

160 minutes each with 60 card groups, the same machine and the same cards, bb/100. The errors in the table are the cards' alone. One training stands behind each file, which adds about 0.2.

| | `late` less `five` |
| --- | --- |
| **Among strangers** | **-0.31 ± 0.08** |
| The outside bot, `third`, `lean` (± 0.12) | -0.27, -0.23, -0.44 |
| **Weak tables, mean** | **+0.53 ± 0.13** |
| Folk, formula, amateur, learned (± 0.23 to 0.32) | +0.43, +0.89, -0.05, +0.87 |
| fcpa6 wins more | +0.9 ± 1.2 |
| wide-T wins more | **-17 ± 6** |
| `lean` with resized bets (no rule) | +0.06 ± 0.30 |

- **The yes hangs on two thin threads.** 0.50 was asked for at the weak tables, and 0.53 came. Among strangers "not behind by 2 errors" holds only because the luck of the trainings counts: `late` is 1.4 errors behind with it, and by the cards alone 3.9.
- **It had a fifth fewer rounds in the same time:** 54.9 million against 68.1. It also has 19% more places to fill. Among strangers it was catching up: -0.60, -0.45, -0.18 (± 0.18) after 40, 80 and 160 minutes on the smaller number of deals. So a part of the gap may be missing practice. That is a guess from three points.
- **The count doesn't foretell where it wins.** The tree knows 11 points more of the formula players' bets, 10 of the amateurs', 6 of the folk's and 5 of the learned players'. Formula and learned players lose more to it, but at the amateurs nothing shows.

## The second pair *(plan and rule, 01:58 UTC, 27 December, before it started)*

**What:** `five` and `late` are both trained again on this machine with new seeds, and play cards and invented people that neither has met. The strangers' files are the same. $0, about 6 and a half hours, done at about 09:00 UTC. It gives way to any job of the manager's.

**The rule, read once, both pairs together, each counting half.** The errors are the cards' with the luck of two pairs of trainings (0.14), about 0.15 among strangers and 0.17 at the weak tables:

| What comes out | What I say |
| --- | --- |
| A lead of at least 0.50 and 2.5 errors at the weak tables and among strangers not behind by 2 errors, **or** at least 0.30 and 2.5 errors among strangers and at the weak tables not behind by 2 errors; and neither attacker wins more by 2 errors of the cards | **Yes.** `late` goes on the waiting list for the time after `five`'s exam, and the next test is with the thinking switched on. Still no proposal to pay for anything |
| Anything else | **No, closed.** `five`'s sizes stay |

- **What I expect: a no, about three times in four.** If the first pair showed the exact truth, the second would still end in a yes only 28 times in 100. If the two trees are level, 2 times in 100 (counted on made-up results, 200,000 each).
- **Why do it all the same:** the rule promised it before a figure was known, the machine is free, and sixteen other machines play `five`'s exam and this one has no part in it.
- **Started again at 03:15 UTC, 27 December, done at about 09:45 UTC.** The machine was restarted at 03:14, 64 minutes into `five`'s training, and a training can't be taken up in the middle. Same seed, same rule; nothing of it had been played or read. (It had 35.6 million rounds by then, about 30% more than the first pair's `five` at that point: the machine's speed changes from run to run, so the rounds of all four trainings will stand beside the result.)
- **Written down at 07:04 UTC, before any figure of this pair was read: the clock isn't quite fair to `late`.** `five` got 91.6 million rounds this time (68.1 in the first pair). After 34 minutes `late` has only 70% of `five`'s rounds, in the first pair it was about 85% there and 81% at the end. How much of that is the larger tree and how much the machine's mood, nobody can tell from here. **The rule stays as it is, by the clock.** Beside it, without a rule, I'll show what both pairs would say at equal rounds: `late`'s gap plus what `late` itself gained from 80 to 160 minutes in the first pair (+0.67 ± 0.14 among strangers, +0.43 ± 0.22 at the weak tables, for 0.92 doublings) for every doubling that it is short. A full-size training is planned in rounds, so there the time costs money and not practice.
- **A slip of mine:** from about 03:24 to 03:26 UTC I ran a set of tests beside `five`'s training. It cost it about 0.15 million of some 80 million rounds (0.2%), which can't move the result. Nothing runs beside it any more.
- **First start: 02:09 UTC.** The trial went through before it: both trainings of two minutes, every table, both attackers, and the reading took its rows (with the first pair's rows in both places it says no, as it should: among strangers -0.31 ± 0.15).
- **A no would say:** not at this size of training. It wouldn't say that the sizes are worthless after four times the practice.

`LAB=/home/user/lab bash docs/research/runs/next_tree/after_five/pair2.sh`, then `python3 late60.py OUT OUT2`. Trainings 1,319,719 (`five`) and 1,319,720 (`late`), the trial's 1,319,729 and 1,319,730, deals and cards 1,318,811 to 1,318,814 (machine 2's of the longer trainings, which neither tree has played), invented people from table 100,000 on.

## The count

`five` knows one bet size in pots of three or more (half the pot on the flop, 0.66 on the turn and river) and three on the turn and river in pots of two (0.5, 1, 1.5). "Known" is the share of all bets and raises of these players, by the chips in the pot, that lie within a tenth of a size of the tree. 200 card groups.

| Tree | Billion places | Against `five` | Known: folk, formula, amateur, learned |
| --- | --- | --- | --- |
| Today's tree | 8.25 | +50% | 42, 33, 37, 38% |
| **`five`** | **5.50** | | **47, 36, 41, 44%** |
| Three or more: two sizes on the flop (0.33, 0.75) | 10.14 | +84% | 46, 37, 42, 44% |
| Three or more: three on the flop (0.33, 0.66, 1) | 12.33 | +124% | 48, 38, 43, 45% |
| Three or more: two on the turn and river (0.4, 0.9) | 13.08 | +138% | 47, 35, 41, 44% |
| Three or more: two on every street | 23.84 | +334% | 46, 36, 42, 44% |
| Three or more: raises of half the pot instead of the pot | 8.08 | +47% | 47, 36, 41, 44% |
| Pots of two: raises of 0.4 and 1 instead of 0.75 | 5.84 | +6% | 47, 36, 41, 44% |
| Pots of two: five sizes on the turn (0.33, 0.5, 0.75, 1, 1.5) | 5.89 | +7% | 50, 41, 45, 47% |
| Pots of two: five sizes on the river | 5.97 | +9% | 50, 42, 46, 46% |
| **Pots of two: five sizes on both (`late`)** | **6.53** | **+19%** | **53, 47, 51, 49%** |

- **Why pots of three or more are so dear:** every size there is followed by the answers of two, three or four others, and the tree of the later streets hangs on each of them. Weak players do bet there often (the folk 22 times in 100 hands on the flop), but the pots are small at that point: 1.9 big blinds a hand, against 4.4 and 5.4 on the turn and river in pots of two.
- **Why the turn and river are cheap:** few places hang on them, and `five` shares its places between pots of like depth.
- **What this can't say:** that knowing more bets wins more. The first look at the next tree found that knowing a size pays mostly against the one who bets it. So it has to be played.
- **The re-raises before the flop are counted alike for all trees here,** so what `five` gained over today's tree there is missing from its row.

Trees: [`trees.txt`](trees.txt), counts: [`results/counts.txt`](results/counts.txt), the share known, place by place: [`results/known.txt`](results/known.txt) (`../sizes.py` with [`menus.txt`](menus.txt)).

## The plan of the first pair *(written before anything was trained)*

**What:** `late` is trained for 160 minutes with 60 card groups on the machine that trained `five` so, with the same card tables, and plays the same cards against the same opponents. $0, one training, about 3 and a half hours.

**The rule, read once when `late60.sh` says "finished".** The errors here are the cards' together with 0.2 for the luck of a pair's trainings, about 0.22 among strangers and 0.25 at the weak tables:

| What comes out | What I say |
| --- | --- |
| Among strangers at least +0.30 and at the weak tables not behind by 2 errors, **or** at the weak tables at least +0.50 and among strangers not behind by 2 errors; and neither fcpa6 nor wide-T wins more by 2 errors of the cards | **Yes: a second pair of trainings is worth it,** with new seeds. Only both pairs together could become a proposal |
| Anything else | **No, closed.** `five`'s sizes stay |

- **One pair can't show a lead of 0.3.** A tree that is no better passes this line by luck about one time in ten. That is why a yes only buys a second pair, which costs nothing but time.
- **What I expect:** +0.2 to +0.5 at the weak tables and about +0.2 among strangers. So a no is at least as likely as a yes.
- **What could go wrong:** `late` gets fewer rounds in the same time, and 60 card groups aren't 200. `five`'s lead over today's tree was still growing after 160 minutes, so a new tree may look a little worse here than it is.
- **The bigger doubt: our best bot thinks** (since 22:05 UTC, 26 December, on the flop, turn and river in pots of two, just where `late` has its new sizes; added at 22:45 UTC, before any figure). There it already puts the others' real bets into its own sum, so what the file gains by knowing them mostly falls away. On the other hand it bets only sizes of its file, and never a move that the file makes less than one time in a hundred. So `late` would give it two more bets of its own. Which of the two weighs more can't be read off this test. **So even two good pairs would first have to show their lead with the thinking switched on.**
- **A second doubt, new since 03:52 UTC, 27 December (no figure of the second pair is known): the check for holes.** BR6 wins 4.37 ± 0.71 more from `five` than from R+, and 5 are allowed. `late` has 19% more places to practise and more bets for BR6 to use, so with `five`'s training it could well fail there. Neither pair here measures that.
  - **More practice would help there.** On an older tree BR6 won 115.7 from the file after 16 million rounds, 13.9 after 256 million and 5.8 after 1,024 million (Phase 8, `experiments.md`). So four times the rounds cut it to less than half. That is another tree and a shorter BR6, so it gives the direction, not `late`'s figure.
  - **For strength alone more practice of a finished file is hardly worth its price:** for `big-tree` 2.9 billion rounds more were worked out at about +0.15 (`../../trainer_hands/full_size/LONGER.md`, advice: don't buy). In this lab doubling the time from 80 to 160 minutes still brought `five` +0.40 ± 0.14 among strangers and `late` +0.67 ± 0.14, but the lab stands at a quarter of the full practice per place.
- **What it would cost at full size:** 19% more places are about 78 GB in training instead of 66, and about a fifth more time for the same practice. The owner decides that, and only after `five`'s exam.
- **Trade-offs:** none is new. The training goes by the clock, and `late` gives up no size that `five` has.
- **It gives way:** if the manager needs this machine, it is stopped.
- **It runs since 22:38 UTC, 26 December,** done at about 02:15 UTC. The trial went through before it: 13 tables of `five` again, the same hands digit for digit, then two minutes of training and every table.

`LAB=/home/user/lab bash docs/research/runs/next_tree/after_five/late60.sh`, then `python3 late60.py OUT`. The training's seed is 1,319,718 (the trial's 1,319,730), and the deals are 1,318,803 to 1,318,806, as for `five`. The reading was tried with `wide`'s rows in `late`'s place and gave the figures known since 20:33 UTC with the sign turned.

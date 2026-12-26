# The third exam: our own bigger bot passes, alone and with the council (25 December 2026, $2.09)

**Answer, by the rule in `PLAN.md`:** **both are adopted.** `big-tree` clearly beats R4 among strong files and at the weak tables, twice on fresh cards, and breaks no limit. With the safer council on top it does so too, and wins **15.21 ± 0.54** more than R4 at the weak tables, the most of any version so far.

**Switched on the owner's word: "Make ours the best bot" (25 December 2026, 10:00 UTC).** `big-tree` with the safer council is our best bot, and `big-tree` is the file that our new ones are compared with (`BEST` in `tools/exam/make_config.py`). R4 was it before. He decided knowing that one attacker is missing: BR6 in the new tree stopped at its first step on a bug of ours ("What is missing", below).

Measured, bb/100 more than R4 in the same seat on the same cards, both tests together, one standard error after the ±. The last column is the other candidate, from its own exam a day earlier (`../outside/RESULTS.md`), on other cards:

| | `big-tree` alone | `big-tree` with the council | The outside bot's file with the council |
| --- | --- | --- | --- |
| **Strong files, all that sat there** | **+0.51 ± 0.10** (tests: +0.46, +0.56) | **+0.56 ± 0.12** (+0.63, +0.49) | +0.85 ± 0.15 |
| R4 itself | +0.87 ± 0.20 | +0.87 ± 0.20 | +1.55 ± 0.25 |
| The small stranger | +0.28 ± 0.20 | +0.27 ± 0.26 | -0.03 ± 0.28 |
| Our own second stranger | +0.61 ± 0.20 | +0.71 ± 0.22 | +1.02 ± 0.24 |
| The outside bot | +0.28 ± 0.21 | +0.38 ± 0.24 | Can't sit: it is the version itself |
| The strangers alone | **+0.39 ± 0.12** | **+0.46 ± 0.14** | +0.85 ± 0.15 |
| **Weak tables, all three** | **+2.44 ± 0.13** (+2.18, +2.69) | **+15.21 ± 0.54** (+14.83, +15.58) | +9.57 ± 0.32 |
| `formula` | +3.36 ± 0.20 | +17.07 ± 0.87 | +11.37 ± 0.51 |
| `amateur` | +3.55 ± 0.25 | +17.50 ± 1.01 | +10.67 ± 0.64 |
| `learned` (from recorded hands) | +0.39 ± 0.22 | +11.06 ± 0.90 | +6.66 ± 0.51 |
| One strong file among five of it (less is better) | -0.35 ± 0.10 | -0.36 ± 0.14 | -1.52 ± 0.24 |
| fcpa6 wins more than from R+ (limit 10, error included) | -1.21 ± 2.88 | The same | +0.03 ± 2.72 |
| wide-T wins more than from R+ (limit 20, error included) | +1.20 ± 4.19 | The same | -125.9 ± 33.2 |

Every limit is read against R+ too, and holds there as well (strong files +1.38 ± 0.11, weak tables +3.18 ± 0.14 over R+).

## What each wins outright

Chips, bb/100, one seat, both tests together. The luck of the cards is in these, so the errors are larger.

| At the table of five | `big-tree` | R4 | R+ |
| --- | --- | --- | --- |
| R4 | +0.81 ± 0.32 | -0.06 ± 0.32 | -1.24 ± 0.32 |
| The small stranger | +7.45 ± 0.33 | +7.17 ± 0.33 | +6.31 ± 0.33 |
| Our second stranger | +1.48 ± 0.32 | +0.87 ± 0.32 | +0.12 ± 0.32 |
| **The outside bot** | **-1.29 ± 0.32** | -1.58 ± 0.32 | -2.25 ± 0.32 |
| `formula` | +29.69 ± 0.26 | +26.33 ± 0.25 | +25.99 ± 0.25 |
| `amateur` | +16.07 ± 0.31 | +12.51 ± 0.30 | +10.18 ± 0.30 |
| `learned` | +34.71 ± 0.31 | +34.32 ± 0.31 | +34.77 ± 0.31 |

One outside bot among five of `big-tree` wins +1.27 ± 0.31 (from five of R4 +1.46 ± 0.31).

## What it means

- **The bigger tree and the new trainer did what they were bought for.** `big-tree` cost about $4.2 to train. It beats R4 among strong files and at weak tables, and nobody finds a new hole in it.
- **Among strangers the gain is about half of the gain among R4's own kind** (+0.39 ± 0.12 against +0.87 ± 0.20). The training's own match, against R4 only, had read +0.64 ± 0.14.
- **Head to head the outside bot stays ahead, by about 1.3 in both seatings.** Our longer training and the bigger tree brought us only 0.24 ± 0.15 closer to it than R4 was. So what it does better isn't what more training on our menu repairs. Where its lead comes from is being looked at, $0.
- **The council brings most of the gain at weak tables: +12.77 ± 0.53 on the same cards.** On the outside bot's file it was +10.11 ± 0.31. Among strong files it changes nothing (+0.05 ± 0.06).
- **Among strong files both candidates are level.** At the three strong files that sat in both exams, ours is 0.23 ± 0.20 behind. At the weak tables it is 5.64 ± 0.63 ahead, at each of the three kinds by more than four errors.

## The choice between the two bots

| | `big-tree` with the council | The outside bot's file with the council |
| --- | --- | --- |
| The three strong files that sat in both exams | +0.62 ± 0.13 | +0.85 ± 0.15 |
| The weak tables | **+15.21 ± 0.54** | +9.57 ± 0.32 |
| Head to head, both without the council | 1.3 behind | 1.3 ahead |
| Who has the file | We alone | Anybody can download it and practise against it |
| Can it be trained further, and BR6 look for holes in it? | Yes | No |
| Size | 16.5 GB | 28.3 GB, 4.2 in our small form |
| The faker who knows the council's rule (5 allowed) | +0.8 ± 0.5, on a lab file | +2.1 ± 0.2, on the file itself |

**No verdict comes from this table.** The manager recommended our own, and the owner chose it.

## What this exam can't see

- **Somebody who has our file, knows the council and fakes weakness didn't sit here.** The lab says what that is worth: the line above, and `../../council/room_safety/README.md` for an attacker who waits for bluffs. An open council loses about as much to him as a faker pays for it (+0.298 ± 0.066 a hand on the lab file, 0.30 is paid).
- **"Passed the attackers" is a sentence about the file, not about the council:** the attackers are strangers to it in every hand, so it nearly always plays the file underneath. The owner launched the exam knowing this.
- **No bot of somebody else but one** sat here. The other strong files are ours, from our own trainers.
- **No real people.** Copies of single real people are the next test (`../../council/folk/`).

## What is missing: BR6 in the new tree

It stopped after a second: `blueprint respond` took the file's training settings, switched the training on every hand off, but kept its "128 hands a deal". The trainer refuses that pair. `big-tree` is the first full-size file with 128 hands a deal, and **the lab file of the dry run in the same tree was trained the old way, so the dry run couldn't see it.** That is our mistake: a stand-in has to be made like the real thing.

- **Repaired the same morning,** with a test that answers files of every kind of training (`Training::of_a_response`, `engine/crates/blueprint/src/spec.rs`). On a lab file with 128 hands a deal the old program stops with the same words, and the repaired one trains and values its answer.
- **It will play in the next rented job,** if the owner approves that one (about $1.25 for this step). If it finds a hole, he hears it first, and the switch is up for decision again. The bar is written: BR6 wins at most 5 more from `big-tree` in its tree than from R+ in R+'s, +1.18 ± 0.46.
- **What speaks for the file until then:** fcpa6 and wide-T find no more in it than in R+. On six pairs of lab files fcpa6 won 2.84 ± 0.50 less from this tree than from today's (`../../trainer_hands/pairs/README.md`).
- **`off6`** (fcpa6 with half-pot and two-pot raises, which neither tree has; reported only) wins 54.88 ± 1.18 from `big-tree` and 55.87 ± 1.17 from R4 on the same deals. So sizes that a file doesn't know cost both the same, and a lot.

## B0 beside it: the first version of ours that is ahead of the old rule engine everywhere

B0 in the same seat on the same cards, both tests together: 300,000 hands a kind beside the council, 600,000 beside the file alone. $0, on a free container, no illegal move. It decides nothing.

| | `big-tree` with the council | B0 | Minus B0 | `big-tree` alone minus B0 |
| --- | --- | --- | --- | --- |
| `formula` | +42.5 ± 1.6 | +29.9 ± 1.6 | **+12.6 ± 1.7** | -0.9 ± 1.2 |
| `amateur` | +29.8 ± 1.9 | +23.8 ± 2.0 | **+6.0 ± 2.1** | -6.5 ± 1.5 |
| `learned` | +44.8 ± 1.9 | +38.9 ± 1.7 | **+5.9 ± 2.0** | -2.8 ± 1.4 |

By the exam's own rule the words "it beats weak players" need a clear lead over B0 at all three kinds. **This version has it, and none before it did:** R4 was 6.3 ± 0.8 behind (first exam), the outside bot's file with the council was level at `amateur` (second exam).

**Where it isn't shown yet:** at tables of single real people, a kind that the council was never built on, B0 still won more than our council on a lab file (45.3 ± 3.0 against 32.1 ± 2.8, `../../council/folk/README.md`). `big-tree` hasn't sat there. That is the first step of the next rented job.

## Can the exam be trusted?

Yes. It checked itself on the same run:

| What had to happen | What happened |
| --- | --- |
| A reading from the exam's own trial comes out the same to the last digit | +0.00 ± 1.27, as written down |
| `likeliest`, a file that always plays its likeliest move, is refused | Refused: `fcpa6` wins +37.85 ± 4.53 more from it (10 allowed), BR6 +250.49 ± 1.01 (5 allowed) |
| `cut`, a file whose rare moves are cut off, is refused | Refused: BR6 wins +7.82 ± 0.70 more from it (5 allowed) |
| `thinker`, a searcher who believes everybody plays like it, is refused | Refused: -8.84 ± 0.68 among strangers, -6.52 ± 0.68 at the amateurs |
| `big-pot`, a file that plays big pots badly, is refused | Refused: -7.36 ± 0.86 among strong files |
| `twin`, the same file under a second name, comes out the same | The same |

## The run

One rented c4a-highcpu-64 on Spot, never stopped. 08:22 to 09:44 UTC, **$2.09** of the $4.00 allowed. The plan expected $3.45 and 136 minutes; 49 of them were BR6 in the new tree. Launched from main `f53015b2` with the owner's word of 25 December, 03:29 UTC. Judging seeds 1,316,713 to 1,316,715 are used up. The machine and its disk are gone.

The ledger lines are in `docs/research/exam_ledger.csv`. `results/raw.tar.xz` holds all 137 small result files, every session of every table (sha256 `5e9e0886...`), `results/b0.tar.xz` B0's, `results/reading.txt` the page that the exam's own program prints from both. It was printed from the uploaded files with the settings of that morning (main `f53015b2`): both versions adopted, the same figures.

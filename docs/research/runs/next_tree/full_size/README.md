# The next tree at full size: the kit

**Status: ready to be read, not to be launched.** The lab hasn't chosen a form yet (`claude/next-tree-1`, its reading is expected about 17:50 UTC on 25 December; a first look at one pair of four had `wide` not ahead, -0.16 ± 0.22 among strong files). `form.json` is empty until then, and no step of `LAUNCH.md` runs without it. **The dry run has passed with both forms** (`dry_run/`), and a fresh reader's findings are fixed (`REVIEW.md`). $0 spent.

**Like you're five.** Our best bot, `big-tree`, knows only a few bet sizes. When somebody bets a size it doesn't know, it pretends it was one that it knows, and that costs it money. This training gives it more sizes to know. Everything else is the same as in `big-tree`'s own training. Then we let both play and see which one is better.

**What is asked for:** one training on a rented machine. An idea test, it adopts nothing. After it comes an exam.

| Length | Rounds | Hours, sums on the careful side | Price | Cap |
| --- | --- | --- | --- | --- |
| **`short`, the one to take** | 817.75 million, where `big-tree` had stopped getting better | 3.1 | **about $6**, likely $5 | **$7.50** |
| `long` | 1,438.5 million, as `big-tree` | 4.3 | about $8.30, likely $7 | $9.50 |

**Why `short`:** `big-tree`'s own last 620 million rounds brought -0.02 ± 0.02 among strangers and +0.08 ± 0.04 at weak tables (`../../exam/after2/RESULTS.md`, part 3).

The lab's plan says $6 and $4. It left out the matches, the attackers and the uploads of a state that is 40% bigger.

## What each answer of the lab starts

| The lab says | `form` | What is trained |
| --- | --- | --- |
| **`wide` passes** (it wins a tie) | `wide` | `big-tree`'s tree with half the pot and the pot on the flop, raises of 0.4 and 1 after the flop, and a re-raise of 4.3 times before the flop. One file, played as every file |
| **`two` passes** | `two` | `between`, a second file whose sizes lie between `big-tree`'s. `big-tree` itself is there already |
| Neither | none | **No launch.** The kit is parked |

**`two` needs one thing more:** the agent that plays two files (`nearer:`) is on the lab's branch. This job reads `between` alone beside `big-tree`, so **only the exam can read the pair.**

## 1. Does it fit?

| | `big-tree` | This tree at 200 card groups | How known |
| --- | --- | --- | --- |
| Places for a number, billions | 8.25 | 11.38 (`between`: 11.42) | Counted |
| Memory of the numbers | 99 GB | 137 GB | Counted |
| Memory in all | 110.8 GB | about 152 GB | Estimated |
| **The machine** | c4a-highcpu-64, 128 GB | **c4a-standard-64, 256 GB** | |
| Price of the machine, Spot | $1.45 an hour | $1.71 an hour, **$1.94 with its disk** | Google's page, 25 December |
| A strategy file | 16.5 GB | 22.8 GB | One was written here |
| Rounds a second | 198,613 | **about 0.77 of that** | Measured here for `wide`, on 4 threads with 10 card groups (`speed/`). The lab measured 0.78, with 42 groups against 60 |

- **It can't run out of memory in the middle.** All 137 GB are taken and written before the first round.
- **Numbers past the old end are found again.** This is the first tree with over 2^33 places, 3 billion more than `big-tree`. The real one with 200 groups was trained for 60 rounds here, its file written, and every one of the 72,536 situations that had been touched read back: none differs (`dry_run/README.md`).
- **The disk was the problem, and it is solved.** The project may use 500 GB. The old rule wanted four saved states on it, which is 552 GB alone. Two are enough now: **the trainer looks for room before it saves, and puts a save off while there is none.** Only the last save waits.
- **A save has to be fast.** Google gives two minutes before it takes a Spot machine away. A state of 137 GB took 96 seconds here just to be put together and written into memory. Now a second thread writes while the first one puts together: 64 seconds, the same bytes. The disk is ordered fast enough for that (2,400 MB a second, about $0.10 an hour more).
- **145 card groups on the smaller machine** would save about a dollar. It needs new card tables, and nobody has read what fewer groups cost at full size. Not prepared.

## 2. The run: `next-tree-1`

The config is `big-tree`'s but for the tree, the seed, the length, and a save every 50 minutes instead of 30, because one needs half an hour to go up and the program saves at every file anyway. A test compares the two. `next-tree-full.json` is the committed plan.

**Three files, and a look after each.** The run ends early if one of these is clearly over its limit (2.5 errors):

| After | Rounds a second under | Behind the finished `big-tree`, in either seating | fcpa6 wins more from it than from `big-tree` |
| --- | --- | --- | --- |
| 12 minutes | 108,000 (`short`: 91,000) | | |
| 204 million rounds (only `short`) | 80,000 | 3.0 | 8 |
| 409 million | 95,000 (`short`: 80,000) | 1.5 | 8 |
| 818 million (only `long`: here `short` is done) | 95,000 | 0.75 | 5 |

- **The speed limits:** below them the last file would have under about 60% of its rounds. `big-tree` made 227,144 in the first minutes and 198,613 later, saves included.
- **The other limits are the weak seats' kit's** (`../../trainer_hands/weak_seats_full/README.md`, part 2, says why 8 and 5). The first one of `short` is new: a file with a seventh of `big-tree`'s rounds may be further behind. It only catches a broken training.
- **With `two` every limit is 3 higher.** `between` alone must misread the sizes of `big-tree`, and that costs up to 2.94 (`../../outside_bot/WHERE.md`). It isn't made to sit there alone.
- **After the last file nothing stops any more, but a second attacker plays:** off6, who also raises half the pot and two pots, against the last file and `big-tree`. About 6 cents. If it fails, the run still counts, and `result` says so. Foreign sizes are what this training is about, so this is the first look at it.
- **If the time runs out,** the last file is written where the training stands.

`result` then names the file for the exam. It says `NO EXAM before the manager has seen this` if the file has under 60% of its rounds, got clearly worse among five `big-tree` with training, loses more than 0.75 in one seating, or gives fcpa6 over 5 or off6 clearly more than `big-tree` does.

**Nothing beside it is proof of strength.** All these files sort cards the same way and nobody weak plays. A bigger tree has one advantage here that isn't strength: it knows every bet of `big-tree` but one, and `big-tree` doesn't know the new ones.

## Time and price

| Minutes, `wide`, estimated | `long` | `short` |
| --- | --- | --- |
| Building, two files to fetch | 19 | 19 |
| Training at 0.77 of `big-tree`'s speed | 157 | 89 |
| Four starts of the trainer, three files | 29 | 27 |
| Three times four matches | 13 | 13 |
| fcpa6 against four files, off6 against two | 13 | 13 |
| The last uploads | 26 | 26 |
| **Together** | **257, $8.30** | **187, $6.05** |

These sums are careful: `big-tree`'s run came to 190 minutes by them and took 162. All training ends 229 minutes after the machine's start (`short`: 168). A Spot stop costs up to an hour of training. About 10 minutes of that fit in (`short`: 18), and then the last file gets fewer rounds.

## 3. The trade-offs, and what they may cost

| Choice | Possible cost, bb/100 | What would show it |
| --- | --- | --- |
| The same training is spread over 38% more places | About 0.1 (estimated: `big-tree` gained about 0.2 for each doubling) | The lab reads both at equal memory and time. At full size the exam |
| 23% fewer rounds a second | None, it costs money: the rounds are fixed | The first 12 minutes |
| `short` instead of `long` | About 0.1 (estimated). For each place in this bigger tree, 818 million rounds are what 590 million were for `big-tree`. That lies between two of its files, of which the later one was 0.09 ± 0.02 better among strangers and 0.15 ± 0.05 at weak tables | The exam |
| It learned new sizes and may play worse against the people who bet the old ones | **Unknown, up to the lab's answer** | The lab's rule, points 3 and 4. Then both seatings here |
| Weak tables: the outside bot's sizes won among strong files and lost 2.14 ± 0.16 at the weak ones | **Unknown, so over the line of 2 until the lab has read it** | The lab's floor at every weak kind, then the exam. **Nothing in this job sees it** |
| One training, one seed | In the lab about 0.05 among strangers | The exam reads the file, not the idea |

## 4. The four safeguards

1. **Trade-offs:** part 3.
2. **The free check:** the lab's reading, four pairs of trainings, strangers with other sizes, four weak kinds and two attackers.
3. **Coverage:** this job meets only `big-tree`, R4, fcpa6 and off6. Strangers, weak players and other bets are the lab's and the exam's.
4. **The independent review:** this job stays under $10. A fresh reader looked at what is new here (`REVIEW.md`).

## The exam afterwards

A job of its own, with its own yes and cap, and the manager's judging seeds. The new file is compared with `BEST`, which is `big-tree`. Three things to know before:

- **The play table needs room:** 23 GB for `wide`, 39 for `two`.
- **The council's own files** (its models and the folk) are made for any tree, but nobody has seated it on this one.
- **BR6 has to learn in the new tree**, and that tree is 38% bigger.

## Files

| | |
| --- | --- |
| `tools/full_size/next_tree.py`, `tests/test_next_tree.py` | This kit's config: the menus, the lengths, the limits |
| `tools/full_size/job.py`, `kit.py`, `rehearsal.py` | The job, and what all its kits share. The next kit needs a config maker of about 100 lines, this folder's small files, and tests for what is new |
| `form.json`, `next-tree-full.json` | The form and the length (empty until step 0), and the plan |
| `prepare.py`, `cloud-next-tree-1.env.example`, `LAUNCH.md` | The launch steps |
| `REVIEW.md` | What a fresh reader found, and what came of it |
| `dry_run/`, `speed/` | The dry run and its report, the check with 200 groups, and the speed test |

Seeds: the block "hands-file-3" (`docs/research/seeds.json`), whose numbers no paid run has used: the training 1,318,276, its matches 1,318,277 to 1,318,280, fcpa6 1,318,282, off6 1,318,295; the dry run 1,318,293 and 1,318,294; the speed test 1,318,292. No judging or held-out seed is used.

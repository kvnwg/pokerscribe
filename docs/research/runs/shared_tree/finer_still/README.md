# Would the next full-size file win with even finer card groups? A lab test on a small rented machine

**STATE, 29 December 2026, 18:21 UTC: read once, by the rule below, with all six sets whole. ANSWER: NO, for both.** The rented machine was done at 09:09 UTC, for $2.62 of $4.00. It is read only now because the owner's Mac slept until 18:18 UTC.

| Less `flopturn`, after 100 million rounds, bb/100 | `turn15` | `all15` | What the rule asks |
| --- | ---: | ---: | --- |
| Among strangers | **+0.24 ± 0.10** | **+0.37 ± 0.11** | About +0.46 |
| The exam's three weak kinds | 0.00 ± 0.12 | +0.19 ± 0.12 | Not 2 errors behind |
| Folk | -0.20 ± 0.21 | -0.44 ± 0.22 | Not 2 errors behind |
| fcpa6 wins more | -0.5 ± 0.6 | -1.5 ± 0.7 | At most 5 |
| The exam's chance | **0.24** | **0.39** | 0.50 |

- **Finer groups still help among strangers, but each step brings less.** From 200 groups a street to 1,000 / 550 / 200 it was 0.69 ± 0.09, this one brings 0.37 ± 0.11.
- **At copies of real people the finest file is behind,** two errors, right on the line. After 50 million rounds it was 0.87 ± 0.26 behind, and the second half of its practice brought it +0.84 ± 0.17. So many groups want more practice than this.
- **What follows: no larger training, and no further test of finer groups,** as long as nothing shows that the whole bot, thinking included, wins with them (`../../exam/thinker/RESULTS_FOUR.md`: a file's lead shrinks once the bot thinks).
- **Where it lies:** the page as printed is [`results/reading.txt`](results/reading.txt). The raw rows (12 MB, sha256 2b44b8a4c3fd8c39...) are in the owner's folder, not here yet.

**Like you're five.** Our bot puts hands that are alike into one drawer. This morning's new playbook got more drawers, and it plays better for it. Would still more drawers help again? Before we buy a big training for $20 to $35, we try it on a small copy of the bot, on a small rented computer.

- **The question:** would the next full-size file win enough with even finer card groups to pass an exam?
- **The arms:** three small files, trained alike but for their drawers.
- **The rule:** a finer file must win about **+0.46 bb/100 among strangers**, and lose nothing clear elsewhere.
- **The price:** about **$2.34 for six sets in 9 and a half hours**, cap $4.00. After 8 hours four sets are whole, and a fifth 10 minutes later (estimated).
- **What I expect:** `turn15` no, `all15` close to a toss. The curve through the lab's older points promises about +0.2 for the finer turn and +0.5 for all three streets, and +0.46 is asked. That curve is the manager's guess and no result.

## The arms

All in the lab's small tree (`small` in [`../finer_five.txt`](../finer_five.txt)), 100 million rounds with the discounts of 100 million, files kept after 50 and 100 million, the same training seed within a set.

| Arm | Groups on the flop / turn / river | What it stands for |
| --- | --- | --- |
| `flopturn` | 1,000 / 550 / 200 | `four-flopturn`, the file that passed its exam this morning. It stands at about 100 million rounds here: its last doubling brought 0.16 |
| `turn15` | 1,000 / 1,500 / 200 | A finer turn only |
| `all15` | 2,000 / 1,500 / 500 | Finer on every street |

**The numbers stay as asked.** The card builder and its files take them, and so does the trainer: up to 65,534 groups a street with 128 hands a deal. `many_groups.patch` and `memory.patch` aren't needed any more: today's trainer made the same file as the lab's old one with both patches, to the byte but for the noted training time and the checksum (200 groups, one thread, 60,000 rounds, 28 December, 12:27 UTC).

**Everything else is [`LONG.md`](../LONG.md)'s:** the six tables of strangers (the outside bot, `third`, `lean`, each as one among five and as five against one, 1,000,000 deals each), 10,000 sessions at each of the four weak kinds, fcpa6 with 200,000 deals against the three files after 100 million rounds in sets 1 and 2. All six files of a set play the same cards. The two strangers are trained anew by the script, with `long_practice.sh`'s rounds.

## The rule

**Written on 28 December 2026 before any counted training. Read once,** when the machine is done or the cap has come. Whatever sets are whole count. With fewer than 4 the word is provisional, and the manager says whether more are played.

Each candidate (`turn15`, `all15`) after 100 million rounds, less `flopturn` after 100 million. The errors are the cards' with 0.2 for the luck of each pair of trainings, as before. **YES if all three hold:**

1. **The exam's chance is at least 0.50,** by [`chances.py`](../../next_tree/one_tree/chances.py) in the row where a quarter of the lead is lost on the way to full size, **with an exam of twice today's hands** (30,000 sessions at each strong table and 36,000 at each weak one instead of 15,000 and 18,000).
2. **It isn't behind by 2 errors** at the folk, nor at the mean of the exam's three weak kinds.
3. **fcpa6 wins at most 5 bb/100 more from it.**

**If both get a yes,** `all15` is taken only if its chance is higher by at least 0.05. Otherwise `turn15`.

**The lead that takes** (error 0.10, level at the weak kinds; `finer_still.py lead`):

| Lead among strangers | Chance with today's hands | **With twice the hands** |
| --- | --- | --- |
| +0.20 | 0.09 | 0.20 |
| +0.30 | 0.15 | 0.30 |
| +0.40 | 0.23 | 0.42 |
| **+0.45** | 0.28 | **0.49** |
| +0.50 | 0.33 | 0.55 |
| +0.60 | 0.44 | 0.68 |
| +0.70 | 0.55 | 0.78 |

So about **+0.46** is needed, and about +0.65 without the larger exam. **What to know about it:** `chances.py` reckons with `big-tree` as today's best, as it did for the last files. It knows nothing of the folk and gives a chance, not a promise.

**Shown without a rule:** the files after 50 million rounds, what each street brings (the finer turn, then the finer flop and river on top of it), and what the second 50 million bring in each arm.

## The machine

**c4a-highcpu-8, Spot: 8 cores, 16 GB, 60 GB of disk, $0.24 an hour with everything.** 16 GB are enough. With the real card tables a whole set took 3.3 GB here beside the files that are read from the disk (4 GB for the six, 4 for the outside bot). At 100 million rounds `flopturn` had needed 2.7 GB (`LONG.md`), `all15` should need about 5. Only the outside bot's file asks for more, 11 GB while it is made, and nothing else runs then.

| Step | Expected minutes | If it fails |
| --- | --- | --- |
| The machine, the programs | 9 | The job is over |
| The card tables, all built there and held against `sums.txt` | 22 | The job is over |
| The outside bot: 57 GB of download, 4 GB kept | 40 | The sets play the other two strangers |
| The two strangers' trainings | 6 | The job is over |
| Sets 1 and 2, with fcpa6 | 87 each | The next set starts |
| Sets 3 to 6 | 80 each | The next set starts |
| The end | 4 | |
| **All six sets** | **575 minutes, $2.34** | |

- **Where the minutes come from:** this container's speeds divided by 3.2 (8 rented cores, each about 1.6 of ours). Here, with 4 cores and nothing beside it, 1.2 million rounds ran at 25,000 a second with 200 groups, 22,900 for `flopturn`, 21,600 for `turn15` and 20,500 for `all15` (after the start). The games took 25 minutes and fcpa6 8 minutes a file in `LONG.md`'s first set. Each limit is twice as long or more.
- **Open question to the manager (13:37 UTC): six sets in 9 and a half hours, or stop after 8 hours with four?** Without an answer the plan plays six.
- **Six sets don't fit into 8 hours.** Four are whole after about 6 hours 50 minutes, five after about 8 hours 10. The plan holds six, because the cap pays for them. Stopping after four is allowed by the rule and saves about $0.65.
- **What each set is worth:** the error among strangers should be about 0.13 with four sets and 0.10 with six (from `LONG.md`'s 0.09 to 0.10 with eight).
- **A Spot stop** costs the set that is under way and about 70 minutes to make the tables, the bot and the strangers again, together at most about $0.65. Whole sets are in the bucket. The cap leaves room for two such stops.
- **The script plays the bot's small form, not the kit's `b`.** That one is a file of 28 GB, too large for this machine.

```bash
L=docs/research/runs/lab_machine/lab.py; J=docs/research/runs/shared_tree/finer_still
python3 $L --job $J price        # minutes and money
python3 $L --job $J commands     # the launch, step by step
python3 $J/finer_still.py read ~/finer-still-1/rows/rows      # the reading, once, after the launch page's step 8
```

**The machine's own page shows no figure,** only which sets are whole and how fast it went. So looking at it isn't a reading.

## Tried here ($0, 28 December, practice seeds and small sizes)

| | What happened |
| --- | --- |
| The job from the first step to the last by `lab.py try`, small card tables, 300,000 rounds a training | All eleven steps done, six sets whole, no illegal move |
| Stopped in the middle of set 1's second training, started again | The first training was kept, the second began anew, nothing else twice |
| The machine and its disk gone after set 5 | Programs, tables and strangers were made again, sets 1 to 5 stayed, only set 6 was played |
| The real card tables, a set with 20,000 deals a table | Whole, 3.3 GB of memory. The tables of `k200`, `flopturn` and the strangers have the sums of the earlier tests |
| `settings` and `ready` with an invented owner's folder | Ready: c4a-highcpu-8, Spot, $4.00 |
| The outside bot's step, with the real download | The right file by its sha256, in 53 minutes (13:33 to 14:26 UTC). The download site refused 13 times ("too many requests"), and the program went on by itself. Then a practice set with the bot and the real card tables: all ten tables, no illegal move, 3.3 GB of memory |
| The reader | On made-up rows it finds the known gains and gives the rule's answers (`tools/exam/tests/test_finer_still.py`) |

**Not tried:** the real machine. Its cores are Arm and ours aren't. If a card table came out different there, the job would stop at once, about 30 minutes and 15 cents in.

## What it would cost at full size (on paper, nothing is proposed)

In `five`'s tree with 3.27 billion rounds, by the method of [`../../next_tree/long_training/PLAN.md`](../../next_tree/long_training/PLAN.md). The first column was paid; everything else is estimated.

| | `four-flopturn`, as it ran | `turn15` | `all15` |
| --- | --- | --- | --- |
| Numbers to train | 7,978,545,695 | 13,298,197,045 | 19,877,302,545 |
| The trainer's memory, 13.8 bytes a number | 110 GB | 184 GB | 274 GB |
| A saved state, 12 bytes a number | 96 GB | 160 GB | 239 GB |
| The file, 2 bytes a number | 16 GB | 27 GB | 40 GB |
| Disk to ask for: two states, three files, the known files, the system | 350 GB | about 550 GB | about 750 GB |
| **Machine (Spot, 64 cores)** | c4a-highcpu-64, 134.8 GB | **c4a-standard-64,** 270 GB | **c4a-highmem-64,** about 540 GB |
| An hour with its disk | $1.61 | about $1.91 | about $2.50 |
| Time a round, against `four-flopturn` | 1 (116,000 to 123,000 a second) | 1.1 to 1.3 times, a guess | 1.25 to 1.6 times, a guess |
| The whole run | 9.05 hours | about 10 to 11.7 hours | about 11 to 14 hours |
| **Training, expected** | **$14.56, paid** | **about $19 to $22** | **about $28 to $35** |
| Cap to ask for, in the proportion of last time | $17.00 | about $26 | about $41 |

- **`turn15` doesn't fit into the 128 GB machine and doesn't need the 512 GB one.** The middle one holds it.
- **The time a round is the open point.** In the lab `turn15` costs 6% more than `flopturn` and `all15` 11% more. From 200 groups to `four-flopturn` the lab said 9% more, and at full size it was 28 to 35%. So I take about three times the lab's figure, with room. Nobody has measured it. The first minutes of such a run would say it.

**The check for holes, BR6 in the file's own tree** (the method of [`holes/PLAN.md`](../../next_tree/long_training/holes/PLAN.md): one seat at a time, 0.612 rounds for each number, a copy for every line):

| | `four-flopturn` | `turn15` | `all15` |
| --- | --- | --- | --- |
| Numbers that BR6 learns | 23.31 billion | 39.18 billion | 56.59 billion |
| Rounds | 14.3 billion | 24.0 billion | 34.6 billion |
| The file twice, and the card tables | 32 GB | 53 GB | 80 GB |
| The answer, 2 bytes a number | 47 GB | 78 GB | 113 GB |
| A weight for each place, 8 bytes | 88 GB | 148 GB | 213 GB |
| What BR6 keeps of the places that it met | under 18 GB | about 30 GB | about 44 GB |
| **At the most** | **185 GB** | **about 310 GB** | **about 450 GB** |
| Does it fit into 512 GB? | It runs in 270 | **Yes** | **Yes, with about 90 GB to spare** |
| Time and price, on c4a-highmem-64 at about $2.45 an hour | about 4 hours, $7.25 expected (on the 256 GB machine) | about 6.5 to 7.6 hours, $16 to $19 | about 10 to 13 hours, $25 to $32 |

**So a yes would cost, training and check for holes together, about $35 to $41 for `turn15` and about $53 to $67 for `all15`,** without the exam. An exam of twice the hands costs nothing on free machines.

## Seeds

1,320,221 to 1,320,260, registered as `finer-still`. Trainings: 1,320,221 for set 1 to 228 for set 8. The cards of the games: 1,320,231 to 238. The attacker's deals: 1,320,241 in both of its sets. The strangers: 1,320,243 and 244. Practice that never counts: 1,320,257 to 260. The weak players' invented people are those of `LONG.md` (from the 70,001st on). The held-out tables and the sealed folk aren't touched.

## What it can't say

- **The small tree isn't `five`'s.** It has a thirtieth of the decisions, fewer bets and no shared lines. The lab was right about the finer cards before: it said yes at +1.12 for finer cards with more practice, and at full size `four-flopturn` won +1.25 over `five`.
- **More groups need more practice.** A full-size file has far less practice in its rare spots than the lab's. The files after 50 million rounds are a warning light: if the lead is much smaller there, it may be smaller at full size.
- **It says nothing about holes.** In the lab BR6 won less from the finer file last time (`LONG.md`, "Holes and finer cards"). For these arms nobody has asked.

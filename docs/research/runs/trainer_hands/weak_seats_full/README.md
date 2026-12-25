# big-tree once more, with weak players at the practice table: the kit

**RESULT (25 December, 13:35 UTC): not launched, $0 spent.** The free check chose no form, so this training isn't bought (`../weak_seats/README.md`, branch `claude/weak-seats-1`). With a chance of 0.1 the file wins 9.4 more from weak players it never met, where 9.6 was asked for, and **fcpa6 wins 7.5 ± 1.4 more from it**, where 4 was allowed. With 0.05 it wins 4.9 more, where 6.2 was asked for.
**The kit is parked, complete and tested.** `form.json` stays empty, so no step of `LAUNCH.md` runs, and the trainer's setting is off unless a spec asks for it. The job itself goes on in the next tree's kit (`tools/full_size/job.py`). From here on this is the page as it stood before that answer, but for the next table.

**What the review of the weak seats' code found** (`../weak_seats/REVIEW.md`, branch `claude/trainer-average-1`), **and where it stands here:**

| Finding | Here |
| --- | --- |
| 1. It isn't the restricted Nash response, and attackers win much more from it than from the real one | Taken over: it is called practice with weak seats, also in the code. The attacker's stop after each file stays in the job |
| 2. A stopped run must not go on without them | **Done, and it was before the review:** the spec, the first line and every session in `log.jsonl` name the chance, the kinds and the people's seed. A restart with others or with none is refused. Stopped and gone on ends on the same bits as one go (`engine/crates/trainer/tests/weak_seats.rs`) |
| 4. The discounts end too late | **Not changed, and nothing goes wrong in secret:** they end after 450 million rounds, as in `big-tree`, not after a guessed speed. With 1,190 million rounds that is 38% of the training, not 31%. Whoever takes this up should set 370 |
| 5. The check of the played line, and a chance of 0 | **Done:** it is a real check now, also in a rented run. A chance of 0 is refused, so then no weak seats are set at all |

**Like you're five.** Our best bot, `big-tree`, learned by playing against copies of itself. They all play well, so it never learned what to do with somebody who plays badly. In this training a few bad players sit down at the table now and then: they limp, call too much and can't fold a pair. Nobody tells the bot who they are. Everything else is the same as in `big-tree`'s own training. Then we let both bots play and see which one is better.

**What was asked for:** one training of about two hours on a rented machine, **about $4.60 to $5.30, never more than $6.00**. It is an idea test and adopts nothing. After it comes an exam, as for every new bot.

| Part | Where it stands |
| --- | --- |
| The trainer can do it at full size | **Yes**, about 17% slower (part 1) |
| The job, its stops and its tests | **Ready** (part 2, `tools/full_size/`) |
| The dry run from start to end | **Passed** at 13:34 UTC: two machines, one Spot stop, three files with the right checksums (`dry_run/README.md`) |
| The launch steps | **Complete, not used**: `LAUNCH.md` |
| A fresh reader's look at the differences | **Done**: launch after its fixes, and they are in (`REVIEW.md`) |
| The free check's answer | **No** (13:35 UTC, the top of this page) |

## 1. Does the trainer do it at full size?

`"weak_seats": {"chance": 0.1, "kinds": "GTDR", "people": 1318281}` in the training's settings: at the start of each deal every other seat is, with that chance and for the whole deal, one of the council's models of weak players. The idea, the models and the bridge between a real hand and the tree are the lab's (`../weak_seats/README.md`), taken over as they are.

| Question | Answer |
| --- | --- |
| Is a run without it bit for bit today's, also with the threads' own copies? | **Yes.** The cloud trainer built from main before any of this (`a4288bdb`) and this one wrote the same checkpoint and the same strategy file (fingerprints `2f951cc8e2bbbdc7` with copies merged every 64 rounds, `9310c0121a8d71f1` without copies): 62 threads that take turns, 200,000 rounds, 128 hands a deal. A chance of 0 isn't a setting: a spec either names weak seats or has none. That the lab's chance of 0 changes no bit is a test in `council` |
| Does an update get lost? | **No.** 64 threads with their own copies, merged every 7 rounds, with weak seats: every whole number that any thread added is in the shared rows afterwards (`engine/crates/trainer/tests/weak_seats.rs`) |
| What does a weak seat add? | Nothing. It learns nothing and isn't in the average. It is one more way to choose a move |
| A stop and a restart | **It keeps its weak seats.** A run that was stopped and went on ends on the same bits as one that wasn't. Its first line and every session in `log.jsonl` name the chance, the kinds and the people's seed. Going on with others, or with none, is refused |
| A program that doesn't know the word | `blueprint` itself refuses such a training, because it has no weak players. The rented machine gets the new program `trainer`: `blueprint`, the council's weak players with their files inside, and the attacker as `trainer lbr6`. The job still reads the first line as it comes and kills a trainer that doesn't name the weak seats |
| What does it cost in speed? | **About 17% of the rounds** with a chance of 0.1. The lab found the same. The table below has the figures |

**The speed,** 4 threads, the same tree with 10 card groups, 128 hands, the threads' own copies (`speed/`):

| | Rounds a second | Against nobody weak |
| --- | --- | --- |
| Two trainings from nothing, 9 minutes each: nobody weak | 11,860 | |
| ... and a chance of 0.1 | 9,713 | **18% fewer** (22% fewer in the last six minutes) |
| On the same warmed-up numbers, 0.1 | 12,866 against 15,571 | 17% fewer |
| ... 0.05 and 0.2 | 13,041 and 10,540 | 16% and 32% fewer, one leg each, and legs differ by up to 30% |
| 0.1 with the rented processor's way of thinking | 10,697 against 12,275 | 13% fewer. With this processor's: 11% fewer |

- **Why it is slower:** a round has 8% to 10% fewer decisions, but each of them takes longer. More of them lie in places that no thread has copied (84.1% of the visits instead of 83.0%) and that are spread wider (41% more different places in the last three minutes). The models themselves take the rest.
- **What only the big machine can show** is the speed of 62 threads. More reading from slow memory could cost more there. So the job reads the speed in the first 12 minutes and stops under 60% of `big-tree`'s.

**Memory: the machine can't run out of it, however many situations are met.** The trainer takes and writes all of its 99 GB before the first round (`written_first`), also the rows that nobody ever meets. So meeting 36% more situations touches no new memory. Measured here on the same tree with 10 card groups:

| | 6.10 GB written first, then in memory | After 9 minutes |
| --- | --- | --- |
| Nobody weak | 7.61 GB | 7.85 GB |
| A chance of 0.1 | 7.74 GB | 8.01 GB |

The weak players themselves take 0.13 GB, once for all threads. After that both grow alike, by the threads' own tables, and stand still after three minutes. `big-tree` stood at 110.8 GB at the most, of the machine's 134.8. So there is no number of rounds at which the machine runs out, and no stop is needed for it. The job refuses a config that doesn't write its memory first.

## 2. The run: `hands-file-3`

**The config is `big-tree`'s, line for line**, but for the weak seats, the seed (1,318,276) and the last file's rounds. A test compares the two, and `weak-seats-full.json` is the committed plan.

**The same time, not the same rounds.** The first two files come after 408.75 and 817.75 million rounds, where `big-tree` wrote its own first and second. The last comes after **1,190 million** with a chance of 0.1: 17% fewer than `big-tree`'s 1,438.5, because the training is that much slower (part 1). With 0.02 it is 1,380, with 0.05 it is 1,290 and with 0.2 it is 1,000. Three reasons:

- It is what the free check read: both files at equal price.
- All 1,438.5 million would take 25 minutes more. That doesn't fit under the cap with one Spot stop, and tonight's exam would come too late.
- The 17% are worth little: `big-tree` itself gained nothing that could be seen in its last 40% (the table below).

**If the time runs out first,** the last file is written where the training stands. All training ends 170 minutes after the machine's start.

| After | It stops if | Costs about |
| --- | --- | --- |
| 12 minutes of training | Under 137,000 rounds a second (`big-tree`: 227,144, expected 188,000). Then the last file would have about 60% of `big-tree`'s rounds | $1.40 |
| The first file | Under 120,000 with the saves counted in, which is the same (`big-tree`: 198,613, expected 163,000) | $2.50 |
| | **or** in one of the two seatings against the finished `big-tree` it is clearly more than 1.5 bb/100 worse | |
| | **or fcpa6 wins clearly over 8 more from it** than from the finished `big-tree` | |
| The second file | The same with 0.75 instead of 1.5, **and with 5 instead of 8** | $4.00 |
| Spot stops | Under 10 minutes of training are left before the next file | The files so far stay |

"Clearly" is 2.5 errors. An error is about 0.2 among strong players and about 0.8 for fcpa6. So it takes a reading of about -2.0 and -1.25 in a seating, and of about 10 and 7 for fcpa6.

**Why 8 and 5 for the attacker.** This is what the trembling hand taught: the attackers are the price of learning a game whose players err.

- **At about 8 the exam is a coin toss at best.** It refuses a file from which fcpa6 wins 10 more than from R+, error included, and in the one exam that read fcpa6 to the end that error was 3.1. From `big-tree` fcpa6 wins 1.21 ± 2.88 less than from R+. So the line lies at 10 - 3.1 + 1.2 = 8.1 above `big-tree`, give or take 3.
- **5 is the free check's own limit.** A file that is clearly over it at full size shows that the price has grown with training, which is this kit's biggest unknown (part 4).
- The first file gets more room, because it has 28% of `big-tree`'s rounds and nobody knows what a young file gives away. In the labs so far, more training made no difference to fcpa6.
- `big-tree`'s own first file doesn't fit on the disk, and neither does R+. So all three files are measured against the finished `big-tree`, on the same 600,000 deals. The attacker takes R4's play before the flop against each of them.

After the last file nothing stops any more, but `result` says `NO EXAM before the manager has seen this` if fcpa6 wins over 5 more.

**Each seating is read by itself:** the new file alone among five `big-tree`, and one `big-tree` alone among five of it. Their average is a trap: a trembling file that had learned another game lost 19 bb/100 alone and still looked 46 ahead on average.

**Beside each file:** 2 million deals in each seating against the finished `big-tree`, and the same against R4, on the same cards for all three files. `big-tree` itself beside R4 at the same places, on other deals:

| Rounds, millions | `big-tree` beside R4 | It alone among five R4 | R4 alone among five of it |
| --- | --- | --- | --- |
| 408.75 | +0.40 ± 0.14 | +0.43 ± 0.20 | -0.38 ± 0.20 |
| 817.75 | +0.76 ± 0.14 | +0.82 ± 0.20 | -0.70 ± 0.20 |
| 1,438.5 | +0.64 ± 0.14 | +0.56 ± 0.20 | -0.71 ± 0.20 |

**Nothing beside it is proof of strength.** All these files sort cards the same way, and nobody weak plays there. At the end `result` names the file for the exam. It says `NO EXAM before the manager has seen this` in four cases: one seating against `big-tree` reads more than 0.75 worse, the last file has under 60% of `big-tree`'s rounds, the file got clearly worse among five `big-tree` from the first file to the last, or fcpa6 wins over 5 more.

| Time and price | Minutes |
| --- | --- |
| Building, two files to fetch | 19 |
| Training, 1,190 million rounds at 82% of `big-tree`'s speed | 122 |
| Four starts of the trainer, three files | 21 |
| Three times four matches, on 64 cores | 12 |
| The attacker, against four files: 14 thousandths of a core second a deal (measured) | 10 |
| The last uploads | 20 |
| **Together** | **204, $5.30.** These sums are cautious: `big-tree`'s run came to 190 minutes by them and took 162 |

The cap of $6.00 stops the training 30 minutes before it is reached. **Launched at 14:45 UTC, it is over between 17:50 and 18:20**, if Google doesn't take the machine away: 11 minutes are the upload before the machine starts. By the cautious sums the training just fits before minute 170. A machine that is slower than that writes its last file a few percent earlier and loses nothing else.

## 3. What in the free check stops the launch

Its rule was written before its first figure (`../weak_seats/README.md`, "The reading: the rule"). **If one of its five lines fails, as they are written there, there is no launch.** In short: the gain at tables whose makers it never met is above 2.4, alone among strangers it loses less than 0.4, a stranger among five of it wins less than 0.4 more, and fcpa6 and off6 each win less than 5 more, errors included.

**One more line from here, which that rule only reports: ask first if the council takes the gain away.** Our best bot is `big-tree` *with* the safer council, and the council also earns its keep from weak players. If what is left of the unrelated gain with the council on both files isn't clearly above 0, a new file would make our bot no better, whatever it does alone.

## 4. The trade-offs, and what they may cost

| Choice | Possible cost, bb/100 | What would show it |
| --- | --- | --- |
| **It learns another game**, one with weak players in it | In the lab about 0.26 ± 0.04 alone among strong strangers with a chance of 0.1 (measured, pilot, one training) | The reading. Then both seatings on this machine, and the exam's strangers |
| **That price may grow with training** | **Unknown, so over the line of 2.** The lab trains each situation 20 times less than the full size. A lack of practice fades with more training, a wrong game doesn't. A lab asks this for the trembling hand, at three players (`../tremble_full/grows/README.md`). For weak seats nobody can ask it there: the models are made for tables of six | The three files alone among `big-tree`: they should get better from one to the next |
| **Somebody who plays well may take more from it** | **Unknown, so over the line of 2.** fcpa6 won 2.83 ± 1.09 more from the trembling hand's file. For weak seats the reading says it | The attacker's stop here, then the exam's fcpa6, wide-T and BR6 |
| 17% fewer rounds for the same price | About 0.05 (estimated: `big-tree` gained about 0.2 for each doubling of its training) | The free check pays it too: it compares at equal price |
| The weak players are our own models of people | Unknown. Real people may err differently. The reading counts only what a file wins at tables whose makers it never met | The exam's weak tables, and the folk |
| One training, one seed | In the lab about 0.05 among strangers, 0.3 at the weak kinds, 1.3 for fcpa6. At full size nobody knows | Nothing here. The exam says whether this file is better, not whether the weak seats are the reason |
| 200 groups, one tree, lagging copies | As in `big-tree`. Both files have them, so the comparison doesn't see them | `../full_size/PLAN.md` |

**My proposal for the exam's page: no adoption before BR6 has been read in this tree for both files, and it wins at most 5 more from the new one.** BR6 trains for one purpose, to beat exactly this file. fcpa6 has few bet sizes and looks one street ahead. Five is the bar that is in force between a new file and R+. That is the manager's and the owner's decision.

## 5. The four safeguards

1. **Trade-offs:** part 4. Two are over the line of 2, because nobody knows them. So the owner hears this before the launch: *"This bot learned at a table with weak players. Somebody who plays well and knows it might take more from it than from the one we have. We look at that during the training, but only the exam's last attacker can tell."*
2. **The free check:** the lab's reading, four pairs of trainings at $0, against strangers, four kinds of weak players and two attackers, one of them with bets that aren't on the menu.
3. **Coverage:** this job meets only `big-tree`, R4 and fcpa6. All of them know the same bet sizes. Strangers, weak players and bets off the menu are in the reading and in the exam, not here. No real people play anywhere.
4. **The independent review:** the kit that this one was made from had one (`../tremble_full/REVIEW.md`), and a fresh reader looked at what is different here (`REVIEW.md`).

## The exam afterwards

A job of its own, with its own yes and cap, in a folder of its own like `../../exam/next/`. The judging seeds are the manager's to give; none is used here. The new file is compared with `BEST`, which is `big-tree`, in the seat of one file. The third exam took 82 minutes and $2.09 without BR6 in the new tree, with it about 130 minutes and $3.30. Its config needs this run's file name, size and sha256, so everything else has to be ready before.

**A trap:** the new file *with the council* would pass against the plain `big-tree` whatever the training did, because the council alone brings +12.8 at the weak tables. So read the plain file against the plain file first.

## Files

| | |
| --- | --- |
| `tools/full_size/job.py` | The job: one new file beside a finished one, with the early stops. **Any training that changes one thing can use it**, the next tree's too: `training.change` names the word that is new |
| `tools/full_size/weak_seats.py`, `tests/` | This kit's config, and the tests on a stand-in program |
| `form.json`, `weak-seats-full.json` | The chance and the kinds (empty until step 0), and the plan |
| `prepare.py`, `cloud-hands-file-3.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |
| `speed/` | The speed test's plans and lines |
| `engine/crates/trainer` | The rented machine's program |

Seeds 1,318,276 to 1,318,295 (`docs/research/seeds.json`, "hands-file-3"): the training 1,318,276, its matches 1,318,277 to 1,318,280, the invented weak players 1,318,281, the attacker's deals 1,318,282, the dry run 1,318,283 and 1,318,284, the engine's tests and the speed 1,318,291. No judging or held-out seed is used.

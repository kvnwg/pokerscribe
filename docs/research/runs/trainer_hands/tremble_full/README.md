# big-tree once more, with a trembling hand: the kit

**RESULT (25 December, 12:18 UTC): not launched, $0 spent.** The free check failed its own rule (`../tremble/README.md`, "The reading"), so this training isn't bought. A file with a small trembling hand (plain, 0.005) wins 2.4 more from weak players and nothing among strong ones, and **both attackers win more from it**, by about 3. Three lines of the rule fail, each narrowly.
**The kit is parked, ready and tested.** `hand.json` stays empty, and without it no step of `LAUNCH.md` gets as far as a machine. What follows is the page as it stood before that answer.

**Like you're five.** Our best bot, `big-tree`, learned by playing against copies of itself. They never do anything silly, so it never learned what to do when somebody does. In this training the others at the table make a random move now and then: once in 200 decisions. Everything else is the same as in `big-tree`'s own training. Then we let both bots play and see which one is better.

**What was asked for:** one training of about two hours on a rented machine, **about $4.20 to $5.00, never more than $6.00**. Then an exam, as for every new bot. **It is only bought if the free check says yes** (`../tremble/README.md`, "The reading"). If that says no, nothing is launched and it cost nothing.

| Part | Where it stands |
| --- | --- |
| The trainer can do it at full size | **Ready** (part 1) |
| The job, its config, its stops and its tests | **Ready** (part 2, `tools/trembling/`) |
| The dry run from start to end | **Passed** at 11:52 UTC, with the review's fixes: two machines, one Spot stop, three files whose checksums are right (`dry_run/README.md`) |
| The launch steps | **Ready**: `LAUNCH.md`. Step 0 fills in the form and the chance, nothing else is open |
| The independent review | **Done**: launch after its fixes, and they are in (`REVIEW.md`) |
| The free check's answer | **No** (12:18 UTC, part 3) |
| The owner's yes to the open risk (part 5) | Not needed any more |
| This branch on main | Open. The trainer's option is off unless a spec asks for it |

## 1. Does the trainer do it at full size?

**Yes, as far as 4 cores can show.** `"tremble": {"chance": 0.01}` in the training's settings is the plain form; `"corrected": 0.1` beside it is the corrected one.

| Question | Answer |
| --- | --- |
| Is a run without it bit for bit today's, also with the threads' own copies? | **Yes.** The cloud trainer built from main (`a4288bdb`, the engine before the option) and this one wrote the same checkpoint and the same strategy files, byte for byte but for the clock: 62 threads that take turns, 200,000 rounds of a small game with 128 hands, once with copies merged every 64 rounds and once without copies. A test in `cfr` holds the same |
| Does an update get lost? | **No.** 64 threads, each with its own copies, for merging every 1, 7 and 64 rounds and without copies, for no hand, the plain and the corrected one: every whole number that any thread added is in the shared rows afterwards |
| Every hand, 128 hands a deal, lean storage | Yes: tested together, and the dry run uses them all |
| A stop and a restart | Yes. The checkpoint doesn't know the hand, so the trainer sets it again at every start. Its first line and every session in `log.jsonl` say what it trembles with. **A run keeps its hand:** going on with another one, or with none, is refused |
| An old program that doesn't know the word | Would train without it and say nothing. So the job reads the trainer's first line as it comes and kills it there if the hand isn't in it, before any training |
| Does a trembled branch touch rows that aren't among the copies? | **Yes, and that is safe.** A thread copies only the rows that it passes in at least one of 8 rounds. All others are read and added to in the shared memory, the adding under the row's lock, as in every run. Measured on 4 threads, the bigger tree with 10 card groups: **82.7% of all visits are outside the copies, with the hand and without it** (0.005, 0.01, 0.02 and both corrected ones: 82.6% to 82.8%). The busiest row outside is passed once in 10 rounds, as before, and the chance that another given thread is in the same row at the same moment is 0.00002, as before. The visits spread over 2% more different rows with 0.005 and over 9% more with 0.02 |
| What does it cost in speed? | **Nothing that can be seen here.** On 4 threads and the same warmed-up numbers, three legs of 12 seconds each: 15,300 rounds a second without it, 14,800 with 0.005, 14,500 with 0.01 and 15,500 with 0.02. The same way differs by up to 30% from leg to leg on this shared machine, so a cost under about 10% would be hidden. A round has 1% to 4% *fewer* visits with the hand. The pilot's files with a small hand made 10% to 16% more rounds in the same time, but that was the machine: it was busy while the file without the hand trained (`../tremble/README.md`) |

The lab in `grows/` says the same on one thread at three players: 1.25 million rounds took 218 seconds with 0.005, 215 with 0.02 and 219 without, side by side. After 6.25 million rounds a round visits 517, 506 and 520 situations. So the learned game doesn't make the rounds longer either.

**What only the big machine can show:** the real speed with 62 threads. More moves outside the copies mean more reading from slow memory, and 4 threads don't compete for that as 62 do. The lock queue of the first start can't come back this way: it was in the rows that everybody passes, and those are still copied. The job reads the speed in the first 12 minutes and stops under 160,000 rounds a second. The memory of the training, the 99 GB checkpoint and the files are `big-tree`'s to the byte, and that run has shown them.

## 2. The run: `hands-file-3`

**The config is `big-tree`'s, line for line**, but for the trembling hand and the seed (1,318,276). A test compares the two (`tools/trembling/tests/`), and `tremble-full.json` is the committed plan.

**The same rounds, not the same time.** The files come after 408.75, 817.75 and 1,438.5 million rounds, exactly where `big-tree` wrote its first, second and last one. Three reasons:

- Then the exam compares two files that differ in one thing (and in the luck of a seed).
- The discounts of the first 450 million rounds are counted in rounds. With the same time instead, they would be another share of the training.
- If the hand makes a round slower, that is a price in dollars and is reported as one. It is small (part 1).

**If the time runs out first,** the last file is written where the training stands. All training ends 170 minutes after the machine's start. By the plan's cautious sums every round still fits at 5% slower than `big-tree`, and at 10% slower the file has 95% of them, which costs about 0.02 bb/100 (estimated from `big-tree`'s own files).
`result` says it, and with less than 90% of the rounds it asks for the manager's word before an exam.

| After | It stops if | Costs about |
| --- | --- | --- |
| 12 minutes of training | Under 160,000 rounds a second (`big-tree`: 227,144). Then only three quarters of the rounds would fit | $1.40 |
| The first file | Under 140,000 with the saves counted in, which is the same (`big-tree`: 198,613), **or** in one of the two seatings against the finished `big-tree` it is clearly more than 1.5 bb/100 worse | $2.30 |
| The second file | The same, **or** clearly more than 0.75 worse | $3.50 |
| Spot stops | Under 10 minutes of training are left before the next file | The files so far stay |

"Clearly" is 2.5 errors, and an error is about 0.2 here. So it takes a reading of about -2.0 after the first file and -1.25 after the second. These stops are for a broken file, not for a slightly weaker one. The first file has had only 28% of `big-tree`'s training, so it may be behind a little.

**Each seating is read by itself:** the new file alone among five `big-tree`, and one `big-tree` alone among five of it. Their average is the pilot's trap: a file that had learned another game lost 19 bb/100 alone and still looked 46 ahead on average. A test plays exactly that case.

**Beside each file:** 2 million deals in each seating against the finished `big-tree`, and the same against R4, on the same cards for all three files. `big-tree`'s own files at the same stages don't fit on the disk (500 GB is all that Google allows us). But `big-tree` played R4 after each of them, so the two curves can be laid side by side. They were played on other deals, so a difference between them has an error of 0.28 for one seating and 0.20 for both:

| Rounds, millions | `big-tree` beside R4 | It alone among five R4 | R4 alone among five of it |
| --- | --- | --- | --- |
| 408.75 | +0.40 ± 0.14 | +0.43 ± 0.20 | -0.38 ± 0.20 |
| 817.75 | +0.76 ± 0.14 | +0.82 ± 0.20 | -0.70 ± 0.20 |
| 1,438.5 | +0.64 ± 0.14 | +0.56 ± 0.20 | -0.71 ± 0.20 |

**Nothing beside it is proof of strength.** All these files sort cards the same way, and nobody weak plays there. At the end `result` names the file for the exam. It says `NO EXAM before the manager has seen this` in three cases: one seating against `big-tree` reads more than 0.75 worse, the last file has under 90% of the rounds, or the
file got clearly worse among five `big-tree` from the first file to the last (part 4 says why that would be a sign).

| Time and price | Minutes |
| --- | --- |
| Building, two files to fetch | 19 |
| Training, 1,438.5 million rounds at `big-tree`'s speed | 118 |
| Four starts of the trainer, three files | 21 |
| Three times four matches, on 64 cores | 12 |
| The last uploads | 20 |
| **Together** | **190, $4.95.** These sums are cautious: `big-tree`'s run came to the same by them, and took 162 minutes and $4.20 |

The cap of $6.00 stops the training 30 minutes before it is reached. **Launched at 14:30 UTC, it is over between 17:25 and 17:50**, if Google doesn't take the machine away: 11 minutes are the upload before the machine starts.

## 3. What in the free check stops the launch

The reading's own rule was written before its first figure (`../tremble/README.md`). **If one line of it fails, there is no launch:**

| Figure, four pairs together | No launch if | Why |
| --- | --- | --- |
| The three weak kinds | Under +0.7, or not above 0 by 2.5 errors, or behind in one of the four pairs, or one kind behind by 2 | Then the exam would most likely not see the gain |
| The file alone among five strangers | -0.4 is inside its error, or it is worse | The exam allows -0.75, and a big training needs room for its luck |
| **One stranger alone among five of it** | He wins +0.4 more, error included | The same. This is the seating that shows a file others can live on |
| fcpa6 | +5 more, error included | Half of the exam's limit |

**The answer, four pairs, equal time:**

| Figure | Read | |
| --- | --- | --- |
| The three weak kinds | +2.36 ± 0.15, ahead in every pair | Passes |
| Alone among five strangers | -0.16 ± 0.16, so -0.56 with its error | **Fails** |
| One stranger among five of it | He wins +0.04 ± 0.17, so +0.47 with its error | **Fails** |
| fcpa6 | Wins +2.83 ± 1.09 more, so 5.08 with its error | **Fails** |

The two lines among strangers are about speed: after equal rounds both hold. fcpa6 is the real price, and off6, which bets sizes that the tree doesn't have, says the same: +3.31 ± 0.88. That is what part 4 feared.

**Two more lines from this page, which the reading doesn't have:**

- **Ask first if the council takes the gain away.** Our best bot is `big-tree` *with* the safer council, and the council also earns its keep from people who err. The reading reports how much of the gain is left with the council on both files. If that is no longer clearly above 0, a new file would make our bot no better, whatever it does alone.
- **The hand must be one that the reading has read.** The kit refuses a chance over 0.02: with 0.05 the plain form falls off a cliff.

## 4. The trade-offs, and what they may cost

| Choice | Possible cost, bb/100 | What would show it |
| --- | --- | --- |
| **The plain form learns another game**, one whose players err | None seen at 0.005: +0.08 ± 0.02 alone among strangers after equal rounds. But 0.02 lost 1.34 and 0.05 lost 20.8 (measured, pilot, one training each) | The reading. Then both seatings on this machine, and the exam's strangers |
| **That price may grow with training** | **Unknown.** The lab trains each situation 20 times less than the full size does. A lack of practice fades with more training. A wrong game doesn't: more training brings the file closer to that game's answer, so the cliff between 0.02 and 0.05 could come sooner. 0.005 is four times below the first loss seen | The three files alone among `big-tree`: they should get better from one to the next |
| **Somebody who doesn't err may take more from it** | **Unknown, so over the line of 2.** fcpa6 won +3.47 ± 1.20 more at 0.005, +7.09 at 0.01 and +8.19 at 0.02 (measured, pilot). All are compared with one and the same training, which may have been lucky | The next table |
| One training, one seed | The luck of a training: in the lab about 0.05 among strangers, 0.3 at the weak kinds, 1.3 for fcpa6. At full size nobody knows | Nothing here. The exam says whether this file is better, not whether trembling is the reason |
| The time limit | About 0.02 if it is 10% slower (estimated) | The rounds in the file's name |
| 200 groups, one tree, lagging copies | As in `big-tree`. Both files have them, so the comparison doesn't see them | `../full_size/PLAN.md` |

**Which reading shows whether somebody who doesn't err can exploit it?** From the cheapest to the hardest:

| Reading | When | What it can see |
| --- | --- | --- |
| **One `big-tree` among five of the new file** | On this machine, after each file, no extra price | A strong player who doesn't know the file and doesn't adapt. If the new file gives money away by limping too much, this is where it shows first. ± 0.20 |
| **fcpa6 and wide-T** | In the exam, against R+: at most 10 and 20 more, error included | An attacker who knows the file but has few bet sizes and looks one street ahead |
| **BR6 in the file's own tree, beside `big-tree`'s** | In the exam, about $1.25 more | **The real answer.** It trains for one purpose: to beat exactly this file. Two files of the same tree can be compared directly, and `big-tree`'s own figure is read in today's rented job |

**My proposal for the exam's page: no adoption before BR6 has been read in this tree for both files, and it wins at most 5 more from the new one.** Five is the bar that is in force between a new file and R+. If the new file passes everything else and fails there, it can still sit in the council's folder as a model of what wins against weak players. That is the manager's and the owner's decision.

## 5. The four safeguards

1. **Trade-offs:** part 4. One is over the line of 2, because nobody knows it. So the owner has to hear it before the launch: *"This bot learned among players who err. Somebody who doesn't might take more from it than from the one we have. We will only know after the exam's last attacker."*
2. **The free check (it said no):** the reading, four pairs of trainings at $0, against strangers, the three weak kinds and two attackers, one of them with raises that aren't on the menu. The share of decisions off the known situations is in the pilot.
3. **Coverage:** this job meets only `big-tree` and R4, both with the same card groups. Strangers, weak players, bets off the menu and attackers are in the reading and in the exam, not here. No strong player anywhere here limps, and no real people play.
4. **The independent review:** done, because the caps of this run and its exam come to $10 or more together. `REVIEW.md` has its twelve findings and what came of each. Its word: launch after the fixes, if the free check says yes.

## The exam afterwards

A job of its own, with its own yes and cap, in a folder of its own like `../../exam/next/`. The judging seeds are the manager's to give; none is used here. The new file is compared with `BEST`, which is `big-tree`, in the seat of one file. The third exam took 82 minutes and $2.09 without BR6 in the new tree. With it about 130 minutes and $3.30. **To be done by 20:20 UTC, it has to start by about 18:10.** That is tight: its config needs this run's file name, size and sha256, so everything else has to be ready before.

**A trap:** the new file *with the council* would pass against the plain `big-tree` whatever the training did, because the council alone brings +12.8 at the weak tables. So read the plain file against the plain file first.

## Files

| | |
| --- | --- |
| `tools/trembling/job.py`, `make_config.py`, `tests/` | The job (`tools/going_on`'s, starting from nothing), the config, and its tests on a stand-in program. GitHub doesn't run them (`pytest.ini` leaves the launch kits out), so `LAUNCH.md`, step 1, does |
| `hand.json`, `tremble-full.json` | The form and the chance (empty until step 0), and the plan |
| `prepare.py`, `cloud-hands-file-3.env.example`, `LAUNCH.md` | The launch steps |
| `dry_run/` | The dry run and its report |
| `programs/` | The speed test's plans (`blueprint speeds`) and lines, and the patch that counts the passes (for the lab only) |
| `REVIEW.md` | The review's findings and what came of them |
| `grows/` | A free lab: does the hand's price grow with more training? |

Seeds 1,318,276 to 1,318,295 (`docs/research/seeds.json`, "hands-file-3"): the training 1,318,276, its matches 1,318,277 to 1,318,280, the dry run and the speed tests from 1,318,285. No judging or held-out seed is used.

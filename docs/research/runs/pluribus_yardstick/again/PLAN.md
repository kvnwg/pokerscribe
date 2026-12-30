# The yardstick again: how far is our new whole bot ahead of a bot by Pluribus's recipe?

**READ on 29 December 2026, 19:49 UTC: our new bot is ahead of the yardstick in all three questions. [`RESULTS.md`](RESULTS.md).**

**Written 28 December 2026, before the first counted hand.** One rented job, about 2.4 hours and $3.60, never more than $4.50. It adopts nothing, changes no gate and switches nothing. ± is one standard error, bb/100.

**Status, 29 December, 08:00 UTC: played on the rented machine (04:59 to 07:39 UTC, $4.01), and not read.** The clock cut the step `faces` after its 90 minutes. The table with five of ours, the slowest, had 248 of 800 sessions without a gap then, and rule 4 wants 400 before anything is read. So the machine's own reading said "nothing is read: yard-among-ours: 248 of 800 numbers", and no figure. The rest is played for free, see "What came otherwise".

**Before the launch, 28 December, 19:49 UTC: ready, with `G`.** The exam closed its candidate's word at 19:46 UTC: `G`, without the resting rule. No counted hand has been played. It waited for the owner's yes (22:12 UTC) and for that night's exam to be over.

## Launch, on the owner's Mac

**Only after the owner's yes to this very job (cap $4.50), after tonight's exam, and when this branch is in `main`.** In this order. Stop at anything unexpected, and never raise the cap. No project, bucket or account name goes into a reply or the repo. What to do when something isn't as it must be stands in `../../lab_machine/LAUNCH.md`.

**1. The code.** After the pull nothing may be listed. The second command must say `our bot is the exam's candidate, G` and list three files.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/pluribus_yardstick/again/bots.py same && ls ~/abstraction/k200-flopturn/*.abs
```

**2. The price, the settings and the files in the bucket.** It must say about 143 minutes and $3.61, cap $4.50, and end with `all ... files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again price && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again settings && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again files
```

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and the cap of $4.50.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env launch --dry-run
```

**4. Launch. This spends the money.** In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again ready && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env launch
```

**5. Watch over Spot stops,** in its own window, until it says that the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/yardstick-again-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env recover 2>&1 | tee -a ~/yardstick-again-1/recover.log
```

**6. The answers, when the run has finished.** The one reading was made on the machine and stands on the page. Nobody opens a file of `rows/` before it.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env artifacts --download ~/yardstick-again-1/results --only 'after-*' && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again result ~/yardstick-again-1/results
```

**7. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-yardstick-again-1.env leftovers
```

**8. Afterwards:** the page, the real cost and the packed rows go into one pull request.

```bash
cd ~/pokerscribe && python3 docs/research/runs/lab_machine/lab.py --job docs/research/runs/pluribus_yardstick/again rows ~/yardstick-again-1/results ~/yardstick-again-1/rows && tar czf ~/yardstick-again-1/rows.tar.gz -C ~/yardstick-again-1/rows .
```

## The question

**Like you're five.** Pluribus is a famous poker robot that nobody can buy. So we built a robot after its published recipe and never change it: that is the yardstick. Our old thinking bot was a little worse than it when they met, and better against strangers. Now our bot has a new book and a helper that watches weak players. This job lets the two meet again, and says how much further we have come.

## Who plays

| | |
| --- | --- |
| **Our new bot** | Tonight's exam candidate: the file `four-flopturn`, today's council, thinking on every street after the flop. Its full name is made by the exam's own program from the exam's own settings and stands in `ours.json` (with `G`). Before a launch the two are held against each other, so they can't differ |
| **The yardstick** | Frozen, word for word `YARD` of `../programs/match.sh`, on the small form of `big-tree`. It has no council and never learns about anybody |

**Known so far, all on the file `big-tree`** (`../results/`): our thinking bot of 26 December without the council was 1.4 ± 0.6 behind the yardstick when they met, and 3.34 ± 0.82 ahead of it among five of the outside bot.

**Today's best bot isn't here.** It would cost a third more at the outside bot's table and the weak ones. Tonight's exam measures our new bot against it on far more hands, so "today's best against the yardstick" is this job's figure less the exam's.

## The rows

| Row | Who sits where | Hands | Seed |
| --- | --- | ---: | ---: |
| `ours-among-yards` | One of ours among five yardsticks | 240,000 | 1,320,201 |
| `yard-among-ours` | One yardstick among five of ours | 240,000 | 1,320,202 |
| `outside` | Ours, then the yardstick, among five of the outside bot, on the same hands | 225,000 | 1,320,203 |
| `formula`, `amateur`, `learned` | Ours, then the yardstick, among five weak players of each kind, on the same hands | 36,000 each | 1,320,204 to 206 |

- **Every row plays sessions of 300 hands,** as in the exam: a new table each time, and the council's notes begin anew. A session is the unit of the error.
- **The weak players** are invented people from the tuning range (seed 1,316,638, sessions from 500,000 on). Nobody has met them. Never the held-out tables, never the exam's judging people.
- **How a hand is counted** is the exam's way (`engine/crates/exam/src/forks.rs`): wherever a bot's mix of moves differs from the plain file's, both moves are played out 300 times and the difference is counted, not the luck of the cards. Pots that are small on the flop are looked at only now and then, and count for more then (under 10 big blinds; under 20 at the weak tables).
- **Every row has a cheap twin** (`...-files`): the plain files alone in the same chairs, on the same cards and then on four times as many. Nobody thinks there, so a hand costs about a thirtieth. The twin shows how lucky the files alone were on the row's cards, and that luck is taken off the row's figure, as much of it as the two have in common (the slope of the row on its twin). The mean stays the same, the luck gets less.

## The rule, written before the first counted hand

1. **It is read once,** by `read.py`, when the job is over. Nobody opens a counted row before that. `play.py` and the machine's page say only how many hands are there.
2. **Three questions, each our new bot minus the yardstick:**
   1. Face to face: half of (what ours wins among five yardsticks, less what one yardstick wins among five of ours).
   2. Among five of the outside bot.
   3. The weak tables: the mean of the three kinds, each counting the same.
3. **"Ahead" or "behind" from 2.8 errors on.** Otherwise "not told apart", with two errors to either side.
4. **A row cut by the clock** is read up to its first missing session. If `ours-among-yards`, `yard-among-ours` or `outside` has less than half of its hands, nothing is read. A weak kind with less than half is left out, and the page says so. A twin that isn't longer than its row isn't used.
5. **The instrument:** `odd` must be 0, and the plain chips must lie within 3 errors of the count. If not, the page says so before any figure.
6. **Then the real Pluribus,** as on 26 December: the sum of guesses in `../programs/estimate.py` stays as it is, the real one 2.40 ± 1.27 ahead of the yardstick. The new figures less that, for each question. It is an estimate and no result.

**What it can't say:** anything about the real Pluribus beyond that sum of guesses, or about people. Face to face is half a meeting of relatives: both files come from our own trainer.

## What came otherwise (written on 29 December, 08:00 UTC, before anybody read a row)

| Row | Sessions played | Without a gap |
| --- | ---: | ---: |
| `ours-among-yards` | 785 of 800 | 760 |
| `yard-among-ours` | 255 of 800 | 248 |
| `outside` | 458 of 750 | 433 |
| `formula`, `amateur`, `learned` | 120 of 120 each | 120 |
| All six twins | whole | whole |

- **Why:** the plan took a rented core for 1.6 of ours. For these programs it is about 1.2, with all 64 busy (the night's exam says the same, `../../lab_machine/README.md`). And the second row of a step only gets the cores that the first one leaves, so the slowest table came out shortest.
- **How it goes on:** the manager's free machine plays the missing sessions of the two face-to-face rows, first the 15 of `ours-among-yards`, then `yard-among-ours` from its first gap on. The same commit (c3a168b45), the same bots by the same names, the same deals. Before that it plays some of the rented machine's practice sessions, to see whether they come out to the same digits. `outside` stays as it is: it has more than half.
- **When it is read, fixed now:** once, on 29 December at 18:00 UTC, or as soon as both rows are whole if that comes first. Rule 4 holds: up to the first missing session, and nothing at all under 400.
- **Later than that** (written on 29 December at 17:48 UTC, before anybody read a row): at 17:46 UTC `yard-among-ours` had 307 sessions without a gap, because the machine also played the council's first look at weak players. By 18:00 it can't have the 400 that rule 4 asks for, so nothing is read then. It is read once, as soon as the row has 400 without a gap. The time depends only on that count, and nothing else changes.
- **The rented rows** lie here unread, `rows-rented.tar.xz`.

## Before the first counted hand, on the machine

The job stops by itself if one of these fails:

- Every file and every card table is held against its sha256, by the kit.
- **The yardstick plays its digits of 26 December** (`../programs/d_practice.txt`), at least 6 of 8 to the last digit. Two may differ, because the rented processor is of another kind than ours.
- Practice hands of every row but `outside` (seeds 1,320,216 to 1,320,220, never counted): `odd` 0, and the chips near the count.

## Size, time and price

| Part | Minutes | Ended after |
| --- | ---: | ---: |
| Start and end of the machine | 13 | |
| Build and checks | 9 | 27 |
| Face to face | 75 | 90 |
| The outside bot | 27 | 35 |
| Weak tables | 18 | 25 |
| Reading | 1 | 5 |
| **Together** | **143, $3.61** | **cap $4.50** |

**Seconds a hand, measured here on small files** (a core of ours; a rented one does about 1.6 times as much): 0.8 to 0.9 where the two meet, 0.7 at the outside bot's table, 0.7 to 1.0 at the weak ones, 0.03 in a twin.

**The errors to expect:**

| Question | Wished | Expected |
| --- | ---: | ---: |
| Face to face | 0.25 | 0.25 to 0.5 |
| The outside bot | 0.35 | 0.3 to 0.4 |
| Weak tables together | 1.0 | 0.8 to 1.1 |

The lower figures come from the real rows of 26 December and a guess for the two files' difference, the upper ones from small files, whose mixes are far wilder than a real file's. A few very large hands make most of the error, so a few hundred practice hands can't say it better. The 90 minutes that were wished for would give errors about a quarter larger. This plan takes the 2.5 hours instead.

## What is saved, and what it may cost

| Saved | Possible cost | How it shows |
| --- | --- | --- |
| No mend against very big raises before the flop, on either side, as in tonight's exam | Our bot with its mend may play up to about 0.7 less at weak tables (measured for `five`'s mend, 0.71 ± 0.16). It isn't in these figures | Each file's mend has its own test |
| Small pots only now and then. The council then takes part of its notes from hands played without thinking | The exam allows a tilt of up to 0.75 at `learned` for this (its rule 14c) | Not here. It is the exam's own way, so the two fit |
| The errors above are partly guessed from small files | They may come out larger | The reading prints them |
| `outside` isn't practised on the machine before it counts | A fault shows only in the reading | `odd` and the chips; its practice passed here with a small stand-in |

## What was checked here, at $0

All on small files of our own (3 million rounds, 5 and 10 card groups) and on practice seeds:

| Check | What it showed |
| --- | --- |
| The yardstick's code came over from its own branch, which was never merged | Its own tests: 6 of 6 |
| Today's engine against the engine of 26 December, the same yardstick and the same old thinking bot | Every number that both finished is the same to the last digit: 2 each where one sits among five of the other, 1 among five files, 1 at `formula`. **On the full `big-tree` file it isn't checked yet**, the file isn't here. The job does that first and stops if it fails |
| One bot among five of another, now also on two different files and with a council that keeps notes | The count and the plain chips agree on small games, and among five of itself a bot wins nothing: 38 of 38 tests of `forks` pass |
| The twin | Where ours sits among yardsticks it takes about 30% off the error, at the outside bot's table about 10%. Where the yardstick sits among five of ours it takes nothing off on small files, and does no harm |
| The programs | 13 of 13 tests: the names, the seeds, a stop in the middle, nothing played twice, made-up rows with a known answer are read right |
| `lab.py price` | 143 minutes, $3.61, inside the cap |
| The word `G` | The try below still played `GO`. Afterwards 40 practice hands a row with `G`'s name, at four of the six rows: `odd` 0, the chips near the count |
| `lab.py try`, the whole job in small | Every step ran and passed (13:31 to 13:36 UTC). The check and the step `outside` played. `faces` and `weak` found their practice hands already there from the check and played nothing again, as they should. The last step read the practice, not a verdict: that part is tried on made-up rows only. All 12 rows, `odd` 0 everywhere, the chips near the count. An earlier try ran out of memory here with ten rows at once; the check now plays them one after the other |

## Not needed for the launch: the same checks at home, with the real files ($0)

The manager leaves this out, because the job's step `check` plays the old digits before anything counts.

`bash docs/research/runs/pluribus_yardstick/again/measure.sh BIG.bps BIG_CARDS FOUR.bps FOUR_CARDS ["plcp:FILE?tables=DIR"]`, perhaps 20 to 30 minutes on 4 cores (a guess). Practice seeds only. Its page, `~/yardstick-measure/page.txt`, says:

- **The old digits.** On a machine like ours all 8 must be the same. The rented job allows 2 of 8 to differ, only because its processor is of another kind. If fewer than 8 agree here, don't launch.
- **The seconds a hand and the minutes of each step.** If face to face needs more than 90 minutes, the outside bot more than 35 or the weak tables more than 25, the numbers in `table.py` go down before the first counted hand, the weak tables first.

## The files

`table.py` the rows, `bots.py` and `ours.json` the names, `play.py` the queue, `read.py` the one reading, `again.sh` the steps, `plan.json` the job for `../../lab_machine/`. Tests: `tools/exam/tests/test_yardstick_again.py`.

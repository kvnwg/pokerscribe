# One longer full-size training of `five`'s tree: the plan

**STATE: DONE on 28 December 2026 at 07:46 UTC, all 3,271,000,000 rounds, no crash and no stop of the machine, about $14.56 of $17.00.** The file: `long-tree-3271000000.bps`, 15,957,093,193 bytes, sha256 `49c50ef7...`. It was launched on 27 December 2026 at 22:43 UTC, on commit 01838d62f (the owner's yes of 21:05 UTC). It was planned until about 05:50 UTC on 28 December; finer cards cost 1.28 to 1.35 times the time a round at full size, so it took two hours longer. Before the launch: the lab's word on holes was **HELPS** (22:40 UTC, provisional, -2.99 ± 0.35; its last reading at 00:40 UTC on 28 December says the same: BR6 wins 3.26 ± 0.31 bb/100 less from the finer file with four times the practice than from the stand-in for `five`; a STOP would have been +0.63 more; [`LONG.md`](../../shared_tree/LONG.md), "Holes and finer cards"). The independent review found nothing that stops the launch and is answered (part 4). The dry run passed at 21:34 UTC with the tighter early stops, and once more on the owner's Mac. **The direct test says yes** ([`DIRECT.md`](DIRECT.md), 21:37 UTC): +0.58 ± 0.08 over `five` among strangers is what it leads us to expect, chance 0.66 in the exam. After the run: the fifth exam, and after its yes the check for holes ([`holes/PLAN.md`](holes/PLAN.md)).

**THE CANDIDATE (the manager's choice of 20:48 UTC): four times as long with finer cards, `four-flopturn`, cap $17.00.** It is the row in `form.json`. Twice as long, eight times and 200 groups are out.

**The direct test was played first** (21:12 to 21:29 UTC, $0.42): `five`'s last doubling was worth +0.10 ± 0.02 among strangers, as `big-tree`'s. The manager had allowed it to be skipped if the time ran out; that wasn't needed.

- **What it is:** the tree of our best bot's file, `five`, trained four times as long (3.27 billion rounds) and with finer card groups: 1,000 on the flop, 550 on the turn, 200 on the river.
- **What it costs:** about $11 to $12, at the most **$17**. With its exam and its check for holes at the most $32. All of the audit's plan stands at about $33.70 of $170.
- **What we'd get:** at a last doubling of 0.00 to +0.09 (`big-tree`'s) +0.52 to +0.57 bb/100 over `five` among strangers. **The exam's chance is 0.54 to 0.66.** It reaches 0.90 only if `five`'s last doubling was three times `big-tree`'s.
- **The exam and the check for holes together: 0.39 to 0.48.** A file that is truly like `five` there (4.37 ± 0.71, 5 allowed) passes that check about 73 times in 100.
- **The pessimistic end:** if the finer cards win at full size only what they won in the lab after 25 million rounds (+0.54 instead of +0.69), the exam's chance is 0.38 to 0.49, both together 0.28 to 0.36.
- **What could go wrong:** **at full size more practice brought `big-tree` nothing after 818 million rounds** (part 1). Then we have paid about $15 with its exam for a file that isn't adopted.
- **When:** about 7 hours on one rented machine that switches itself off.

**What the last doubling at full size would mean** (the rule's program with the lab's real rows and made-up answers of the direct test, `direct/what_if.py`; errors as in `big-tree`'s test; it decides nothing):

| 818 over 409 million at full size, among strangers (made up) | Twice, finer cards | Four times, finer cards | Four times, 200 groups |
| --- | --- | --- | --- |
| -0.10 | +0.45 ± 0.07, chance 0.44 | +0.48 ± 0.08, chance 0.49 | -0.03 ± 0.03, chance 0.01 |
| 0.00 | +0.48 ± 0.07, chance 0.48 | +0.52 ± 0.07, chance 0.54 | +0.00 ± 0.02, chance 0.02 |
| +0.09, as big-tree, also at the weak kinds | +0.51 ± 0.07, chance 0.54 | +0.57 ± 0.08, chance 0.66 | +0.06 ± 0.03, chance 0.04 |
| +0.20 | +0.59 ± 0.08, chance 0.65 | +0.69 ± 0.08, chance 0.79 | +0.17 ± 0.04, chance 0.10 |
| +0.30 | +0.65 ± 0.08, chance 0.74 | +0.79 ± 0.09, chance 0.89 | +0.28 ± 0.05, chance 0.20 |

- **From the lab, 8 sets:** finer cards win +0.69 ± 0.09 over 200 groups after the same 100 million rounds among strangers, and +0.27, +0.47, +0.03 at formula, amateur and learned. A quarter comes off. The three doublings with 200 groups brought +0.29 ± 0.09, +0.15 ± 0.08 and -0.02 ± 0.08: each about 0.37 ± 0.20 of the one before.
- **Its other two conditions hold:** level at the folk (+0.24 ± 0.19), and fcpa6 wins +0.2 ± 0.7 more, 5 allowed.
- **Nearly all of the yes comes from the cards.** Nobody has seen them at full size with a shared tree.
- **Why not twice as long?** **Per dollar twice is a little better:** both steps together about 0.39 for about $14 all in, against about 0.48 for about $20. The higher chance per night decides it (the manager, 20:48 and 21:03 UTC). The owner hears both.

## 1. WATCH: two things that the paper costs didn't know

**Longer training at full size was measured once, and after 818 million rounds it brought nothing more.** That is just what `five` has had. `big-tree` kept four files, and all four sat in the same seat on the same cards among the exam's strangers and at its weak kinds (`../../exam/after2/RESULTS.md`, part 3):

| Over `big-tree` after 818 million rounds, bb/100 | after 409 | after 1,128 | after 1,438 |
| --- | --- | --- | --- |
| Among the three strangers | -0.09 ± 0.02 | -0.01 ± 0.02 | -0.02 ± 0.02 |
| At the three weak kinds | -0.15 ± 0.05 | +0.00 ± 0.04 | +0.08 ± 0.04 |

So its doubling from 409 to 818 million was worth +0.09 among strangers, and the next 620 million nothing. Beside R4 it was the same picture (`../../trainer_hands/full_size/RESULTS.md`). Its page then said "don't buy" to four more hours. **Corrected at 16:20 UTC: this page first said that strangers had never been asked. They had.** It weighs more than the lab's small tree on practice alone. `five` is another tree, whose lines share their numbers, so it isn't proof for it.

**That is why there is a direct test** (the manager's word of 16:16 UTC): `five` after 204, 409 and 818 million rounds, the same nine tables. [`DIRECT.md`](DIRECT.md) has the rule, the price and the commands. **What I expect:** a small gain. Four times as long with 200 groups then gets a no. The finer cards still get a yes, because the lab shows +0.69 for them at the same rounds.

**The trainer's numbers need another floor at this length.** No regret may fall under 3.1 million big blinds below zero. After `big-tree`'s 1.44 billion rounds that was 1.9 times as far down as the largest regret, and harmless. After 3.27 billion the two would be about level, after 6.54 the floor at about 0.6 of it. In a test with three players a floor at half of it cost 0.33 ± 0.03. **So both plans use the unit and the floor that `LONGER.md` worked out for this case:** 25 units a big blind instead of 100 (measured cost: none, +0.01 ± 0.02) and a floor at 80 million. The engine has both already, nothing in it changes. The lab's small tree can't show this: its busiest numbers get a sixteenth of the rounds.

## 2. The candidates side by side

| | `five`, as trained | **Four times, 200 groups** | **Four times, finer cards** | Eight times, 200 groups | Eight times, finer cards |
| --- | --- | --- | --- | --- | --- |
| Card groups, flop / turn / river | 200 / 200 / 200 | the same | 1,000 / 550 / 200 | 200 / 200 / 200 | 1,000 / 550 / 200 |
| Rounds, millions: its three files | 204, 409, 818 | 818, 1,636, 3,271 | the same | 1,636, 3,271, 6,542 | the same |
| Discounts, millions of rounds: a step, the end | 6.5, 260 | 26, 1,040 | the same | the same | the same |
| Numbers to train, billions | 5.50 | 5.50 | 7.98 | 5.50 | 7.98 |
| A saved state, GB | 66 | 66 | 96 | 66 | 96 |
| Memory at the most, of 134.8 GB | 80 | 80 | 110 (estimated) | 80 | 110 |
| Disk asked for, needed, GB | 350, 218 | 350, 212 | 350, 287 | the same | the same |
| Training, at 148,500 rounds a second with the saves | 1.53 h, measured | 6.1 h | 6.1 h; 6.7 if a round costs a tenth more | 12.2 h | 12.2 to 13.5 h |
| The whole run | 2.1 h | 6.7 h | 6.8 to 7.5 h | 12.9 h | 13.0 to 14.2 h |
| **Expected price** | **$3.46, paid** | **about $10.80** | **about $11 to $12** | about $20.60 | about $21 to $23 |
| **Cap to ask for (`BUDGET_USD`)** | $6.50 | **$15.00** | **$17.00** | $28.00 | $31.00 |
| Ends by itself under so many rounds a second (at the start, later) | 85,000, 75,000 | 113,000, 106,000 | 99,000, 93,000 | 111,000, 104,000 | 99,500, 93,500 |
| All training over by the machine's minute | 182 | 500 | 565 | 985 | 1,090 |

- **From the run of 26 December:** 157,291 rounds a second in the first minutes, 148,500 over all with the saves; 19 minutes before the training and 18 after it; $1.607 an hour with the disk (c4a-highcpu-64, Spot).
- **At the slowest speed that goes on** a run still gets nine tenths of its rounds inside its time. A test holds that.
- **Never measured:** the speed with finer cards on 64 cores. If it is under 99,000 at minute 31, the run ends there for about $1.20.

**Twice as long is out** (20:48 UTC, the manager). Its row was in the kit for a few minutes, never on main, and is taken out again.

**Eight times is out** since 20:37 UTC: from 100 to 200 million rounds the lab gained nothing (-0.02 and +0.03 ± 0.08). Its plans stay as paper. Before that it said: **eight times is for one case only:** the lab's file still climbs clearly from 100 to 200 million rounds. It needs the owner's own word for its cap; without it `prepare.py settings` refuses.

**From four to eight:**

- **Best decided before the launch.** The run of eight writes the four-times file on its way (its second file), with the same discounts. That is also exactly what the lab tests: told 100 million, run on to 200.
- **Afterwards it can go on from the last saved state in the bucket.** The newest one may be up to 50 minutes older than the end, because the machine deletes its own last one. It costs about $1.10 for another start and those minutes. `tools/going_on` does it for 200 groups with a config of its own; **for finer cards that job doesn't exist yet.** The bucket must keep that state (about $2 a month).
- **The discounts don't start again.** They end at 1,040 million, 32% of four times and 16% of eight. Going on like that lost nothing when it was measured with three players (-0.03 ± 0.02).

## 3. The programs and the settings

`tools/full_size/longer.py` takes the plan of `one_tree.py` or `finer.py` and changes only the rounds, the discounts, the unit and the floor, the speeds and times, the cap, the seeds and the file beside it. A test compares the two plans word for word. **No engine code changes, and nothing in the programs of 26 December.**

| | |
| --- | --- |
| The four plans as the machine will read them. **The one that runs is `four-flopturn.json`** | `plans/four-k200.json`, `four-flopturn.json`, `eight-k200.json`, `eight-flopturn.json` |
| The settings example | `cloud-long-tree-1.env.example`, filled in on the Mac by `prepare.py settings` |
| The small steps | `prepare.py`: `tables`, `form`, `settings`, `sources`, `bucket`, `result` |

- **The new file meets `five` itself,** no longer `big-tree`. Its files are called `long-tree-*.bps`: the first has exactly `five`'s 817,750,000 rounds, and under the old name it would lie on top of `five`.
- **Limits against `five`, tightened at 21:04 UTC after the review:** the first file may be 1.5 behind in either seat, the second 0.75, and fcpa6 may win 5 more, each with 2.5 errors on top. They catch a broken run and say nothing about strength. Until then they were 3.0, 1.5 and 8, which belong to files after 204 and 409 million rounds. **A healthy file stays clear of them:**
  - `five`'s own files, alone among five of the finished `big-tree`: +0.85 after a quarter, +1.25 after half, +1.31 ± 0.21 at the end (the other seat only at the end, 1.75 ± 0.22 ahead; its younger figures lie on the owner's Mac). So its quarter was 0.46 behind its end, and the run would stop only at about 2.0 behind (first file) or 1.3 (second).
  - The lab's finer cards against 200 groups after the same 25 million rounds, as our first file will sit beside `five`: **0.60 ± 0.19 ahead alone, 0.62 ± 0.19 ahead in the other seat** (2 million deals each, 21:15 UTC, $0). After 100 against 25 million: 2.10 and 2.68 ± 0.18 ahead.
  - fcpa6 won 0.43 ± 0.63 more from `five` than from `big-tree`, and in the lab -0.8 ± 0.7 (25 million) and +0.2 ± 0.7 (100 million) more from the finer cards. It would have to win about 6.6 more to stop the run.
- **Saves:** every 30 minutes, 40 to 53 seconds each, two on the disk, one in the bucket. All memory is taken at the start, so more rounds can't use it up.
- **If Google takes the machine:** the disk stays, `recover` starts it again, 6 to 60 minutes are lost. In 7 hours that is likelier than in 2, and in 13 likelier still.
- **The job's own guard:** it asks the cloud program when the cap comes and ends its training 22 to 24 minutes before that margin of 30 minutes. The last file is then written where the training stands. `BUDGET_USD` is the cap itself and is never raised. Everything else that can happen: `../one_tree/LAUNCH.md`, part C.

## 4. The four safeguards

### Trade-offs

| What we save on | It may cost, bb/100 | Who would see it |
| --- | --- | --- |
| Four times and not eight | About 0: from 100 to 200 million rounds the lab gained +0.03 ± 0.08 with finer cards | The lab |
| Finer cards that nobody has seen at full size | A quarter of the lab's +0.69 ± 0.09 is taken off for it. At the learned players they won nothing (+0.03) | The exam |
| The river stays at 200 groups | About 0: 300 there won nothing clear (`FINER_FIVE.md`) | The lab |
| The coarser unit | 0.00 ± 0.02, three players | Measured. At six players nobody has |
| Discounts over 32% of the rounds, the lab's over 27% | Under 0.05 (a guess) | Nobody by itself. The file's three points beside `five` show a large fault |
| A slow run ends with nine tenths of the rounds | Under 0.15 of a doubling, so under 0.1 | `result` asks under 90% |
| One training and no repeat | The luck of one training: about 0.14 in the lab, unknown at full size | The exam judges this one file, so luck can't pass for strength there |
| wide-T sits in the exam | In the lab it wins +0.9 ± 1.8 more from the finer file, no warning (28 December, 01:05 UTC, four sets; 20 allowed). `five` stood 131 under R+ there | The lab, then the exam |
| BR6 comes after the exam, and at full size it never met finer cards | `five` passed at 4.37 of 5, so there is little room. **In the lab BR6 wins 3.26 ± 0.31 less from the finer file, and less in all six seats** (28 December, 00:40 UTC, final). LBR6-wide-T, the attacker with bets of any size, wins +0.9 ± 1.8 more there, no warning (20 allowed). The small tree has no shared lines, so it can't say everything | The lab, then the check for holes |
| No test of an attacker who plans a session | Unknown, as for `five` | Nobody. The owner knows it |

**None of those with a figure reaches 2 bb/100. The last three have none, and by the rule that counts as over the line: the owner hears them with the question** (BR6's and wide-T's figures from the lab are here since 28 December).

### The free check

The lab's test (`LONG.md`: strangers, four weak kinds, fcpa6; tuning seeds only) and the dry run of part 7. **Its result (17:28 UTC, 8 sets), over `k200` after 25 million:** finer cards four times as long +1.12 ± 0.10 among strangers, 200 groups +0.44 ± 0.09. Behind at one kind, the learned players (-0.60 ± 0.17 and -0.63 ± 0.14): in the lab more practice cost something there, for `big-tree` at full size it didn't.

### Coverage

| Condition | Who sits there | Bets that aren't on the file's menu |
| --- | --- | --- |
| The lab | The outside bot, two strangers, folk, formula, amateur, learned, fcpa6 | Yes: all of them bet other sizes |
| The run's own matches | R4, `five`, fcpa6, an attacker with other bets | Only the last |
| The exam | Three strangers and `big-tree`, three weak kinds, fcpa6, wide-T | Yes |
| The check for holes | BR6 in the file's own tree | No |

**Not covered before the money is spent:** finer cards at full size; practice after 818 million rounds with `five`'s tree (up to there `DIRECT.md` measured it); and the bot as it plays, with the thinking on, where a better file keeps most of its lead (`../../exam/thinker/RESULTS_FIVE.md`).

### The independent review

**Done, 21:03 UTC, by a fresh session: "NOTHING THAT STOPS THE LAUNCH", with five findings.** It read this page as of 18:50 UTC and the code of ae8e10dad. Shortened:

| # | Finding | Answer |
| --- | --- | --- |
| 1 | Four times is sold on an older reading. From 100 to 200 million the lab gained +0.03 ± 0.08; about $5 buys 0.06 to 0.14 of chance over twice as long | **Four times stays,** the manager's decision. The page has the newest reading since 20:51 UTC, and now says plainly that per dollar twice is a little better |
| 2 | The early stops belong to shorter files: 3.0 and 1.5 now guard files after 818 and 1,636 million rounds | **True, mended:** 1.5 and 0.75, fcpa6 5 and 5, in `longer.py`, all four plans and the tests. Part 3 shows that a healthy file stays clear. The dry run passed again with it (21:34 UTC) |
| 3 | The chance at the top reads too high | **True, mended:** 0.54 to 0.66 for the exam alone, 0.39 to 0.48 with the check for holes, and the pessimistic end beside it. The reader had 0.38 to 0.48 for that end, our program says 0.38 to 0.49 |
| 4 | wide-T sits in the exam and BR6 comes after it, and neither met finer cards in the lab. That is over the line and wasn't in the trade-offs | **True, mended:** a row for each. The lab plays both now |
| 5 | Section 6 doesn't say that nothing else over 8 vCPUs may run meanwhile. The last upload takes 25 of its 30 minutes. If the cap ends the run, the disk keeps the file | **Added** before step 7 and after step 8. No setting changes |

**Looked at and found right:** every other difference reaches the job, the settings and the saves; rounds and places are counted in 64 bits, the floor fits in 32; the coarser unit is harmless with finer cards; about 117 of 134.8 GB at the peak; a save takes about 56 of Google's 120 seconds; time, margin and cap fit (619 of 634 minutes); no command writes over an earlier file. **Not looked at:** the speed on 64 cores, the real peak, the Mac, the bucket, today's price.

## 5. What comes after it, each with its own word

| Step | Machine | Expected | Cap |
| --- | --- | --- | --- |
| 1. The rented exam: the new file alone and with the council, against `five` | c4a-highcpu-64 | about $4 | **$4.50** |
| 2. After its yes, the check for holes: 200 groups | c4a-standard-64 | $2.43 for `five` | **$5.00** |
| The same with finer cards, seat by seat ([`holes/PLAN.md`](holes/PLAN.md)) | c4a-standard-64 | about $6.80 | **$10.50,** so it gets a review too |
| 3. Its own mend for very big raises | a free machine, 4 cores | 1 to 2.5 hours | $0 |
| 4. The exam of the whole bot with the thinking, mends in on both sides | free machines, about 590 core hours | about 13 hours on 16 | $0 |

- **`five` passed the check for holes at 4.37 of 5 allowed.** That is the likeliest place for a good new file to fail. In the lab finer cards with four times the practice helped there (-3.26 ± 0.31), and practice alone changed next to nothing (-0.32 ± 0.22, in a first look with a weak BR6). At full size nobody has measured either.
- **The exam's kit isn't ready for this, and it has to be before step 1:** `BEST` in `tools/exam/make_config.py` is still `big-tree`. It has to become `five`, `five`'s page (`../../exam/fourth/new_file.json`) has to join the files that the exam knows, as `big-tree`'s did from `../../exam/next/`, and the exam needs a folder and judging seeds of its own from the manager. That is a change under `tools/exam` with its tests and its own dry run, $0. It can be made while the training runs.

## 6. The commands on the Mac

**The lab's word on holes is there: HELPS** (22:40 UTC, `../../shared_tree/LONG.md`, "Holes and finer cards"; the last reading on 28 December at 00:40 UTC says the same). The review is answered, and the owner's yes with the cap of $17.00 is recorded in `../../../MANAGER.md`. The chosen row is committed (`form.json`: `five`, `flopturn`, `four`) and has to be on main with green checks. Stop at anything that isn't as described. The project, the bucket and the account are (as in the settings file).

**Rehearsed at 20:54 UTC on 27 December** on the free machine with made-up names and the real card tables: step 3, `sources` of step 4, the comparison and the launch's dry run of step 5 say what stands here. Step 2, `bucket` and the steps from 7 on need the owner's Mac.

**1. The code.** No changed file may show. After this nobody pulls or commits in this folder until the launch.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The card tables** (9 to 20 minutes). It must end with `card tables match`.

```bash
cd ~/pokerscribe && caffeinate -i cargo build --release --locked --manifest-path engine/Cargo.toml -p abstraction --bin abstraction-build && caffeinate -i python3 docs/research/runs/next_tree/long_training/prepare.py tables
```

**3. The settings,** with today's Spot price of c4a-highcpu-64 in us-central1. It must say `ready:` with 1,000 / 550 / 200 groups, 3,271,000,000 rounds and the cap of $17.00.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/long_training/prepare.py settings 1.446
```

**4. The code and the files.** `sources match`, then `the bucket has R4 and five`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/long_training/prepare.py sources && python3 docs/research/runs/next_tree/long_training/prepare.py bucket
```

**5. The checks.** First the comparison at the end of part 7: it must print `compared` and nothing else. Then `all checks passed`; no machine and no disk; `would have created` with `(c4a-highcpu-64, SPOT)` and the cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env launch --dry-run | grep -v "^would upload"
```

**6. The Mac stays awake,** 14 hours, on its charger, in its own window.

```bash
caffeinate -i -t 50400
```

**Before step 7: nothing else of more than 8 vCPUs may run in the project, from here until the run is over.**

**7. Launch. This spends the money.** In the background, never under a 10-minute limit. It must end with `created ps-long-tree-1`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env launch
```

**8. At once after `created`,** in its own window, until it says that the run finished:

```bash
cd ~/pokerscribe && mkdir -p ~/long-tree-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env recover 2>&1 | tee -a ~/long-tree-1/recover.log
```

Two things to know:

- **The last upload is 112 GB** (the last state and the last file) and takes about 25 of the 30 minutes that it has. A quiet half hour at the end is no fault.
- **If the cap ends the run,** the machine stops and the disk keeps the file. Then nothing is deleted before it is in the bucket (`../one_tree/LAUNCH.md`, part C).

**9. To look at it:**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env watch
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env logs -n 40
```

Minute 19: `written_first` with 94.8 to 95.7 billion bytes. Minute 31: the speed, about 157,000 a second. The three files after about 2, 3.6 and 6.6 hours. What to do when something else shows: `../one_tree/LAUNCH.md`, part C, with this run's name.

**10. The result.** `DONE. For the exam:` with name, bytes and sha256. In its lines the limits are against `five`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env artifacts --download ~/long-tree-1/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/long_training/prepare.py result ~/long-tree-1/results
```

**11. The same day: nothing may stand there any more.** `cleanup` only as `../one_tree/LAUNCH.md`, D3 says.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env leftovers
```

**12. The small form to the Mac,** about 1.1 GB (estimated).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-long-tree-1.env artifacts --download ~/long-tree-1/small --only 'small-long-tree-*'
```

## 7. The dry run

`dry_run/run.sh`, $0, on this branch's machine beside set 2 of the long practice, nice 19 and one training thread. The job, the cloud supervisor and the real trainer from start to end, with the lengths and discounts at a thousandth, the new unit and floor, **the real finer card tables** on the lab's small tree, a Spot stop, a new machine with an empty disk that goes on from the bucket's state, a last file that doesn't get through at first, and the small form.

**RESULT: PASSED twice on 27 December.** At 21:34 UTC in 30 minutes, on commit 7e0e3a36a, which has the tighter early stops ([`dry_run/report.json`](dry_run/report.json)), and before that at 16:13 UTC on commit 904dc9769. Both times the same:

- **Lengths and discounts:** files after 818,000, 1,636,000 and 3,271,000 rounds, discounts 26,000 and 1,040,000, as planned at a thousandth.
- **Finer cards:** every file has 1,000 / 550 / 200 groups and 208,292,337 numbers, as many as the lab's own file of that tree. The card tables had the lab's sums.
- **A stop and a new machine:** the first machine was stopped at round 825,760, the second went on from exactly there with an empty disk.
- **The last file didn't get through at first:** the machine kept it, sent it at its next start and trained nothing more.
- **The small form:** not one of the 208,292,337 numbers is different.
- **The new unit and floor:** no number at the floor, none cut off at the top.

**The very first try stopped after 13 seconds, and that was the small tree:** the trainer leaves about 50 MB out of the memory that it takes first, 1.8% of this tree's and a thousandth of the real one's. The job allows 1%. The dry run now has an allowance of its own (`dry_run/small_job.py`), the real job keeps its check.

**Before a launch, this must show no file** (tests, the home bot and the Python door aren't built there). If it prints something, one more dry run first.

```bash
cd ~/pokerscribe && C=7e0e3a36abf550bba68e5b97eca4607f9cdbbd8a && git -c gc.auto=0 -c maintenance.auto=false fetch -q origin $C && git diff --stat $C -- engine tools/big_tree tools/cloud tools/fast_trainer tools/full_size tools/going_on tools/hands_file tools/multiway_guard.py tools/s1b_b tools/s1b_bp2 tools/s1b_r0s ':!engine/crates/play/*' ':!engine/crates/py/*' ':!tools/*/tests/*' ':!*.md' && echo compared
```

**Only the word `compared` may show.** 7e0e3a36a is the dry run's own commit. A branch comes to main as one new commit, so the Mac doesn't have this one yet, and the first half of the command fetches it by its number. If that fails, `compared` is missing: stop. Tried here at 21:35 UTC, with main merged: `compared` and nothing else. The dry run doesn't play the early stops themselves (its small matches are far too rough for them); `tools/full_size/tests/test_longer.py` does.

**It doesn't show** the speed on 64 cores, the memory with 8 billion numbers, or finer cards together with shared lines. That last pair passed its own dry run on 26 December (`../one_tree/dry_run/README.md`), and the shared tree at full size was the paid run.

**Seeds:** 1,320,101 to 1,320,120, registered as `long-training`: 101 the training, 102 to 105 its matches, 106 and 107 the attackers, 108 and 109 a dry run. The last dry run was played on 108 and 109, the one before on 1,320,088 and 089.

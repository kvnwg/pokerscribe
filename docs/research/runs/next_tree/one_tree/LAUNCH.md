# Launch: the one tree at full size (818 million rounds)

**Part A can be done now, before the winner is known. It costs nothing and launches nothing. After it one command is left (part B).**

What the run is for, what it costs and what it risks is in `README.md`. The manager launches from the owner's Mac, in this order. Every block is one command, and under it stands what must be seen before the next one. Stop at anything else. **Never raise `BUDGET_USD`.**

**The owner's yes:** "i approve all the runs, including the big one" (10:49 UTC, 26 December 2026, as the manager reported it), with the exam and the check for holes. It holds only if one tree has clearly won by the rules as written. No rule has changed because of it.

**Names on the screen.** The project, the bucket and the account are (as in the settings file). They never go into a reply, a file or the repo.

| | `five` | `wide` |
| --- | --- | --- |
| Machine, Spot | c4a-highcpu-64 | c4a-standard-64 |
| Disk | 350 GB, 1,800 MB a second | 500 GB, 2,400 MB a second |
| **Cap: `BUDGET_USD`, never above it** | **6.50** | **7.50** |
| Expected price and time | about $4.80, three hours | about $6.35, three and a quarter |
| **No launch if the machine costs more an hour than** | $1.50 | $1.74 |
| Numbers to train | 5,496,955,745 | 11,379,723,991 |

`six` is out since 09:10 UTC. `choose` refuses the word.

## Part A. Ahead, on the Mac (about 20 minutes, $0)

**It needs:** `ONE TREE KIT: CLOSED` on `README.md`, this kit on main with green checks, the card tables in `~/abstraction/k200`, `~/.config/pokerscribe/cloud-fast64.env`, 1 GB of free disk. Nothing has to be built on the Mac: the rented machine builds the program itself, from the code that the launch uploads.

**A1. The code.** It must show no changed file. **After this nobody pulls or commits in this folder until the launch.** If somebody did, `choose` in part B refuses, and nothing is launched: A2 again, one minute, and then part B.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**A2. The settings of both trees.** The two numbers are **today's** Spot prices in us-central1, dollars an hour, first c4a-highcpu-64, then c4a-standard-64, from Google's page "Spot VMs pricing". If the page only has prices by vCPU and by GB: 64 vCPUs with 128 GB, and 64 with 256. The numbers below were right on 25 December.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py ahead 1.446 1.714
```

It must end with `BOTH READY. Nothing is chosen and nothing is launched`. Above it stands a line for each tree with its machine, `cap $6.50` or `cap $7.50`, `sources match`, `the bucket has R4 and big-tree` and the price it reckons with. If a line says `NO LAUNCH`, that machine is too dear today for its cap: ask first.

It writes `~/.config/pokerscribe/one-tree-1-five/` and `one-tree-1-wide/`, each with its settings file `cloud-one-tree-1.env`. The lines that count there: `MACHINE_TYPE`, `DISK_SIZE_GB`, `SPOT_PRICE_PER_HOUR`, `BUDGET_USD`. Nothing has to be typed in.

**A3. The checks, for both.** Login, machine and disk quota, the files, the bucket. It must end with `all checks passed`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/one-tree-1-five/cloud-one-tree-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/one-tree-1-wide/cloud-one-tree-1.env check
```

The quota has room for 72 vCPUs of this kind and 500 GB of this disk **in all**, and `check` can't see what is in use. A5 does.

**A4. The dry launch, for both.** It uploads nothing and makes nothing. Its last lines must say `cap $6.50 buys about 4.0 h` and `(dry run) would have created` ... `(c4a-highcpu-64, SPOT)`, for `wide` `cap $7.50 buys about 3.9 h` and `(c4a-standard-64, SPOT)`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/one-tree-1-five/cloud-one-tree-1.env launch --dry-run | grep -v "^would upload"
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/one-tree-1-wide/cloud-one-tree-1.env launch --dry-run | grep -v "^would upload"
```

**A5. Nothing else runs.** No machine and no disk may stand there. Buckets may. This run takes 64 of the 72 vCPUs, so no exam and no other rented job beside it, and nobody starts one before 14:40.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/one-tree-1-five/cloud-one-tree-1.env leftovers
```

**A6. The Mac stays awake,** ten hours, on its charger, in its own window:

```bash
caffeinate -i -t 36000
```

**At about 14:30 once more A3 for the tree that leads, and A5.** Then a login that has run out is seen before it matters.

**What nobody can know without the Mac:** what stands in its old settings file, whether its login still holds, and today's prices. And what nobody can know before the launch: whether Google has a free Spot machine at that minute.

## Part B. The one command (about 14:40 UTC)

**Only if all six conditions of `README.md` hold,** each on its page with its figure:

1. **The long test,** `five` against `wide` (`../../shared_tree/DECIDE.md`, "The second main test", points 1 to 4), about 14:20 UTC. If one point fails, the word is `wide`.
2. **The easy habits** (the same page, point 5): re-raising to 5 times, and that together with opening to 6, each win less from `five` than from today's tree by 2.5 errors. If not, the word is `wide`.
3. **The raise to 6** has been read: out.
4. **The finer cards** (`../longer/PLAN.md`), about 14:40 UTC: with 60 card groups `wide` is at least 0.5 ahead of today's tree among strangers, the mean over both machines, its error beside it. **Under 0.5 no launch,** whichever tree it is.
5. **The exam's chance** is one half or more: `chances.py`, the row "25%", ends with `HOLDS`.
6. **The kit:** `ONE TREE KIT: CLOSED`, and `five`'s whole dry run if the word is `five`. If the engine or the job's code has changed since the dry run's commit, first one more dry run (`dry_run/README.md`, "The last look"). This command shows it, and must print nothing. **Now it still names the first dry run and prints what came after it; the new run's commit comes in as soon as that has passed** (asked for at 11:42 UTC):

```bash
cd ~/pokerscribe && git fetch -q origin && git diff --stat 3766daaef42a57dc97c97ec8dbf9d365e6841ff1 HEAD -- engine tools/{big_tree,cloud,fast_trainer,full_size,going_on,hands_file,multiway_guard.py,s1b_b,s1b_bp2,s1b_r0s} ':!engine/crates/play/*' ':!engine/crates/py/*' ':!tools/*/tests/*' ':!*.md'
```

`bad object` means that git doesn't have the dry run's commit: `git fetch origin claude/next-tree-1`, then again. What the command leaves out (the home bot, the Python door, the kit's tests, texts) isn't built or run on the rented machine.

**B1. Launch. This spends the money.** For `five`:

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py choose five "docs/research/runs/shared_tree/DECIDE.md" && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env launch
```

For `wide`:

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py choose wide "docs/research/runs/shared_tree/DECIDE.md" && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env launch
```

**In the background, never under a 10-minute limit:** the upload can take 11 minutes. It must print `CHOSEN: the tree` with the right word and cap, and at the end `created ps-one-tree-1` with the machine of the table. `created` is when the clock starts.

| It says instead | Then |
| --- | --- |
| `NOTHING CHOSEN` and why | Nothing was launched. If the code has changed: A2 again, then B1 |
| `CHOSEN`, and then it broke off before `created` | There is no machine. Only the second half again (below) |
| `no zone had capacity` | Google has no free machine in any of the four zones. Nothing runs. The second half again, every 10 minutes |
| `quota:` | Something else runs, or a disk still stands there: A5 |

The second half of B1 alone:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env launch
```

**B2. At once after `created`, in its own window.** Leave it until it says that the run finished. After a Spot stop only this command starts the machine again, and until then its disk costs about $4 a day.

```bash
cd ~/pokerscribe && mkdir -p ~/one-tree-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env recover 2>&1 | tee -a ~/one-tree-1/recover.log
```

## Part C. What to watch

These two commands show it all, as often as you like:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env watch
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env logs -n 40
```

**In the first 15 minutes there is no memory, no speed and no checkpoint to see yet:** the machine starts, builds the program and fetches two files (22 GB), about 19 minutes in all. The three come after that:

| Minutes after `created`, estimated | Where | What must be seen |
| --- | --- | --- |
| 3 | `watch` | `machine` ... `RUNNING`. After a few minutes more the line `report` is there, and it stays under 5 minutes old |
| **19: the memory** | `logs` | A line with `"event":"started"` and `written_first`. Its `bytes`: `five` **65.3 to 66.0 billion,** `wide` **135.2 to 136.6 billion**. The job checks the same |
| 21 | `watch` | `progress` with rounds per second, `memory` with the trainer at about 80 GB (`wide` 152). The machine has 134.8 (`wide` about 270) |
| **31: the speed** | `watch`, `logs` | About 163,000 a second is expected (`wide` 159,000). Then `calibration: 720 s of training, asking the trainer to save and stop` |
| **33: the first checkpoint** | `watch` | `checkpoint   written` ... ago, 66 GB (`wide` 137). In `logs` a line with `save_seconds`: under 100 is fine. Above that a Spot stop may lose the rounds since the last save, up to 30 minutes (`wide` 50). Nothing has to be stopped for it |
| 35 | `logs` | `"event":"resumed"`, and the rounds go on |
| About 50, 80 and the end | `watch` | The three files, each followed by its matches |
| **Last of all: the small form** | `logs` | `the last step:` with `--small-form` behind it, then `"event": "small form"` with its bytes and sha256. One to three minutes (estimated: `big-tree`'s took one), 15 at the most. By then everything else is in the bucket. After it the machine deletes itself |

**It stops by itself, and nobody has to do anything, if**

- the trainer's tree isn't the one that was asked for (minute 19, about $0.50 spent),
- it makes under 85,000 rounds a second at the first reading (`wide` 91,000; about $1.20 spent, `wide` $1.50), or later under 75,000 (`wide` 80,000) up to a file,
- a file after 204 or 409 million rounds is clearly over a limit against `big-tree` (`README.md`, part 3),
- the machine's minute 182 comes (`wide` 168), or 22 minutes before the cap's margin: then the last file is written where the training stands,
- the cap comes near: 30 minutes before it the run ends (`wide` 40).

A trainer that says nothing for 15 minutes is started again from its last saved state, three times at most.

| What can go wrong | Then |
| --- | --- |
| Google refuses the disk's speed when the machine is made | Put `DISK_IOPS=4000` and `DISK_THROUGHPUT_MBPS=1000` in the settings file and launch again. Then a save of `five` takes 1.1 minutes, which fits into Google's two. `wide` takes 2.3: a Spot stop may then cost the rounds since the last save. Every load and save is slower too, up to 10 minutes together |
| It ends "failed" within minutes, and the log says something about a menu, or `isn't the one that was asked for` | The trainer doesn't know the tree, or has another one. Nothing was trained. Tell the kit's session: the config pins the engine's code, so this shouldn't happen |
| It ends "stopped early" with a speed | Rounds a second under the table's numbers. At the start that has cost about $1.20 (`wide`: $1.50), with the last uploads |
| It ends "stopped early" with a seat, or with what fcpa6 wins | A file is clearly over a limit of `README.md`, part 3. The files stay, and there is no exam |
| The trainer's log says `a save is put off` | Nothing is wrong: the state before is still going up to the bucket, and there is no room for a third. It is tried again every two minutes |
| Google takes the machine away | The disk stays. `recover` starts the same machine again and it goes on from its last checkpoint: 6 to 60 minutes lost. **After 30 failed starts it takes a new machine with an empty disk. That costs more:** the state in the bucket can be 50 minutes old, and up to 180 GB have to come down first. The last file may then get fewer rounds than planned. Under 90% `result` asks |
| **`recover` says `finished, but its last uploads failed`** | Leave it running. The machine went off instead of deleting itself, because only its disk has a file. `recover` starts it again, it first loads the last saved state again, sends the file, trains nothing and deletes itself. About 25 minutes and $0.65, `wide` 40 minutes and $1.30 (estimated, at 75 MB a second). It never puts a new machine in this one's place. **It may not fit under the cap:** no start is made when less than 30 minutes of it are left (`wide`: 40), so above about $5.70 (`wide`: $6.20) `recover` says `the budget is spent` and the disk stays: the next line |
| **`recover` ends with `NOT deleted`** | The machine is off, and its disk may have the only copy of a file. **No `cleanup`: that deletes it.** `recover` never starts it again after this. **`resume` does,** the line under this table, and then `recover` as in B2 |
| **`result` says `TRAINED, BUT NOT DONE`** | Only the machine's disk has the file it names. **No `cleanup`.** Start `recover` again. If it answers `NOT deleted`, the line above. (The message itself says "LAUNCH.md, step 7". It means that line) |
| `recover` says `the budget is spent`, and a file is still on the disk | Leave the disk (about $4 to $5.40 a day) and ask the same day. Starting the machine once more costs money past the cap, so it needs its own yes |
| The trainer says nothing for 15 minutes | It hangs. The job tells it to save, kills it three minutes later if it doesn't, and starts again from the last saved state, three times at most. The log says `the trainer has said nothing for`. Nothing to do. If it happens twice, tell the kit's session |
| Hours pass before the machine is back, or the machine is dearer than planned | The job asks the cloud program when the cap comes, and ends its training 22 minutes before. The last file gets fewer rounds, and nothing else is lost |
| **There is no small form** (`the last step: nothing`, `no last step`, or `NO SMALL FORM` in `result`) | Nothing to do, and nothing else is missing: the run is as good without it. The manager has it made in a job of its own. It is given up if it fails, takes over 15 minutes, comes within 10 minutes of the cap, if one number is different, or if it doesn't get through to the bucket |
| `result` says that the attacker with other bets didn't get through | The run is whole, only this one report is missing. The manager decides whether the exam needs it first |
| It ends "stopped early" with minutes left | Spot stops took so much time that the next file didn't fit under the cap. The files so far stay |
| It ends "failed" later | The machine and its disk delete themselves, the files and the last checkpoint stay in the bucket. Read the logs before anything is launched again |
| The cap is near | The run stops 30 minutes before it (`wide`: 40), and the files so far and the last checkpoint go to the bucket. Then the machine deletes itself with its disk. If Google's own time limit comes first, **the disk stays and goes on billing**: part D, the same day. **No `cleanup` before the last results are in the bucket** (part D) |

`resume`, only after `NOT deleted`:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env resume
```

## Part D. The result

**D1. Only small files come down,** about 10 MB. Never leave out `--only`: without it three strategy files of 12 to 23 GB come too. They stay in the bucket, where the exam takes them from.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env artifacts --download ~/one-tree-1/results --only 's1b-bp2-*'
```

**D2. What it says.** It must say `DONE. For the exam:` with the file's name, its bytes and its sha256. Under it stands `SMALL FORM:` with the same three, or `NO SMALL FORM:` and why. Both are fine.

```bash
cd ~/pokerscribe && python3 docs/research/runs/next_tree/one_tree/prepare.py result ~/one-tree-1/results
```

It can say that nothing is broken, never that the file is better.

| It says instead | Then |
| --- | --- |
| `NOT FINISHED` | The last results may still be only on the machine's disk: **don't clean up.** Start `recover` again, and after `NOT deleted` first `resume`. If it says `the budget is spent`, leave the disk and ask: starting the machine once more only to fetch files costs money past the cap, so it needs its own yes |
| `NO EXAM before the manager has seen this` | The line says why |
| `STOPPED EARLY` | There is no file for the exam. The line says why |

**D3. The same day: nothing may stand there any more.** A run that ended any other way than by itself can leave a stopped machine with its disk, $4 to $5.40 a day.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env leftovers
```

If it names this run's machine or disk, **and only once D2 has said `DONE` or `STOPPED EARLY`**, this deletes both and keeps the bucket:

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env cleanup
```

**D4. The small form, if there is one,** to the Mac: about 0.7 GB for `five`, 1.4 for `wide` (estimated from `big-tree`'s). It is the same file stored in another way, every number the same, and everything that plays a file plays it.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-1.env artifacts --download ~/one-tree-1/small --only 'small-one-tree-*'
```

Its sha256 (`shasum -a 256`) must be the one that D2 has shown.

**D5. For the record,** not on the Mac's main: this kit's session writes `form.json` and `one-tree-full.json` for the tree that ran, by `prepare.py form FORM "PAGE"`, and the manager writes the result and the real cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".

## Part E. The exam and the check for holes

**In this order: the exam, then the check for holes, and that one only if the exam says yes.** Both take 64 vCPUs, so neither fits beside the training or beside the other. D2 must have said `DONE` and D3 nothing.

| | Kit | Machine | Expected | Cap |
| --- | --- | --- | --- | --- |
| **The exam:** the new file alone against `big-tree` alone, and with today's council on it against our best bot | `../../exam/fourth/`, built and tried on 25 December | c4a-highcpu-64 | about $3.90, two and a half hours | **$4.50** |
| **The check for holes** (BR6) in the new file's own tree | `holes/PLAN.md` here | c4a-standard-64 | about $2.60, an hour and a half | **$5.00** |

The exam's own text on this case is `../../exam/fourth/PLAN.md`, "A new file of ours in the same exam". It uses the judging seeds 1,316,722 to 1,316,724 once and for good. **If another exam has taken them by then, the manager gives new ones,** and until then nothing is launched.

**E1. The two pages.** Name, bytes and sha256 come from the training's record. Nothing is typed.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git switch -c one-tree-pages && python3 docs/research/runs/next_tree/one_tree/prepare.py pages ~/one-tree-1/results
```

It must say `wrote docs/research/runs/exam/fourth/new_file.json and` ... `holes/steps.json`. If the result had said `NO EXAM before the manager has seen this`, it refuses: with the manager's yes the same command again, their words in quotes behind it.

**E2. Both pages to main,** by a pull request with green checks. No other change to `engine` or `tools` between this and E9.

```bash
cd ~/pokerscribe && git add docs/research/runs/exam/fourth/new_file.json docs/research/runs/next_tree/one_tree/holes/steps.json && git commit -m "The one tree's file sits the exam: its page, and the page of the check for holes" && git push -u origin one-tree-pages
```

After the merge:

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

### The exam

**E3. Its settings.** It must print `ready`, then `sources match` with the commit and `The new file five` (or `wide`) `sits too, alone and with today's council`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py settings && python3 docs/research/runs/exam/fourth/prepare.py sources
```

**E4. The files in the bucket.** It must end with `all 7 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py files
```

**E5. The checks.** `leftovers`: no machine, no disk. `check`: `all checks passed`. The dry launch: `cap $4.50` and `(c4a-highcpu-64, SPOT)`. If today's price is above `SPOT_PRICE_PER_HOUR`, today's goes into that settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env launch --dry-run | grep -v "^would upload"
```

**E6. Launch. This spends the money.** In the background, never under a 10-minute limit. It must end with `created`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env launch
```

At once, in its own window, until it says that the run finished:

```bash
cd ~/pokerscribe && mkdir -p ~/exam-fourth && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env recover 2>&1 | tee -a ~/exam-fourth/recover.log
```

**E7. The answer.** During the run it says what is missing. There is no answer before the last table.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env artifacts --download ~/exam-fourth/results --only 'exam-*.json'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py result ~/exam-fourth/results
```

Only the row of the file **alone** can say that it is the better file. **If it isn't adopted, it ends here: no check for holes, and today's bot stays.** What to do if something isn't as it must be stands in `../../exam/fourth/LAUNCH.md`, at its end.

**E8. Nothing may stand there any more.** Then the ledger, B0's rows and the spend, as in that page's steps 9 and 10.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env leftovers
```

### The check for holes, if the exam said yes

**E9. Its price, then its settings.** First `cap $5.00` and about 93 minutes. Then `ready: br6`, and `sources match` with the commit.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/one_tree/holes price
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/one_tree/holes settings && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/one_tree/holes sources
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/one_tree/holes files
```

The last one must say `all 1 files are there`.

**E10. The checks,** as in E5: nothing stands there, `all checks passed`, `cap $5.00` and `(c4a-standard-64, SPOT)`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env launch --dry-run | grep -v "^would upload"
```

**E11. Launch. This spends the money.** Then `recover` in its own window, as in E6.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env launch
```

```bash
cd ~/pokerscribe && mkdir -p ~/one-tree-holes && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env recover 2>&1 | tee -a ~/one-tree-holes/recover.log
```

**E12. The answer:** `No hole` or `A HOLE`. **If it says `A HOLE`, the owner hears that first and at once.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env artifacts --download ~/one-tree-holes/results --only 'after-*.[jt]*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/after/prepare.py --job docs/research/runs/next_tree/one_tree/holes result ~/one-tree-holes/results
```

**E13. Nothing may stand there any more,** and both results and prices go into `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-one-tree-holes.env leftovers
```

**The file becomes ours only by the owner's word,** after the exam's yes and `No hole`. Then `BEST` in `tools/exam/make_config.py` changes, by a pull request.

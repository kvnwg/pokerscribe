# Launch: the fifth exam, the longer-trained file against `five` (cap $5.00)

`PLAN.md` says what the exam is. The manager launches it from the owner's Mac, in this order. **His yes of 27 December names $4.50 for this exam. The settings ask for $5.00 (`PLAN.md`, "Price"). He said yes to that too, on 28 December at 00:30 UTC ("ye", to "Is $5.00 OK as the limit for tonight's exam on the rented Google computer, instead of $4.50?"). The four caps come to $32.92 of his $34.** Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project at the same time.

| | |
| --- | --- |
| The new file | The last file of the run `long-tree-1`, `long-tree-*.bps`, with card tables of its own (`k200-flopturn`) |
| What is asked | The new file alone against `five` alone. The new file with today's council against `five` with today's council, in three steps |
| What isn't in it | A next council, mends, thinking |
| Judging seeds | **1,316,733** (test 1), **1,316,734** (test 2), **1,316,735** (attackers and BR6). Used up afterwards, whatever comes out |
| Machine | `c4a-highcpu-64`, Spot, run name `exam-fifth-1` |
| Expected | About 169 minutes, **$4.30**. **Cap $5.00** |

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**The laptop has little free disk.** So Git's automatic clean-up is off in every command that could start it, and only small result files come down (about 10 MB). No strategy file is needed on the Mac.

**On the Mac before it starts:** `~/abstraction/k200`, `~/abstraction/k200-second`, **`~/abstraction/k200-flopturn`** (the training's step 2 made it), `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`, and what the training left in `~/.config/pokerscribe`.

**Before step A:** this folder is on main, the training has said `DONE`, its small results lie in `~/long-tree-1/results`, and its machine is gone (steps 10 and 11 of `../../next_tree/long_training/PLAN.md`).

## A. The new file's page, one small pull request

**A1. The page.** Nothing is typed: name, bytes, sha256 and card tables come from the training's record. It must end with `wrote docs/research/runs/exam/fifth/new_file.json: four-flopturn, long-tree-....bps, ... bytes, card tables k200-flopturn`. On anything else it writes nothing and says why.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short && git switch -c exam-fifth-file && python3 docs/research/runs/exam/fifth/prepare.py page ~/long-tree-1/results
```

**If it says that the manager looks first** (the training's reader found something odd): read what it printed. With the manager's yes the same command with their words behind it, in quotes.

**A2. The tests, about two minutes, and the push.** They stay green with the page filled in.

```bash
cd ~/pokerscribe && .venv/bin/python -m pytest tools/exam/tests/test_fifth.py tools/exam/tests/test_fourth.py tools/exam/tests/test_three_steps.py && git add docs/research/runs/exam/fifth/new_file.json && git -c gc.auto=0 -c maintenance.auto=false commit -m "The fifth exam's new file, from the training's own record" && git -c gc.auto=0 -c maintenance.auto=false push -u origin exam-fifth-file
```

**A3.** The pull request, its checks, the merge.

## B. The launch

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, which goes into the result, and then `The new file four-flopturn (long-tree-....bps) sits too, alone and with today's council`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fifth/prepare.py settings && python3 docs/research/runs/exam/fifth/prepare.py sources
```

**3. The files in the bucket.** Seven names with their sizes, `five`'s and the new one's among them, and at the end `all 7 files are there`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fifth/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, a $5.00 budget and the folder `k200-flopturn` among the uploads. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.
**Above $1.54 an hour the run doesn't fit under the cap: ask first.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-fifth && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env recover 2>&1 | tee -a ~/exam-fifth/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule in words. During the run it says what is missing. There is no answer before the last table, because the councils' tables come last.
**If it says "adopted", our best bot is still today's** (`PLAN.md`, "What the answer means").

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env artifacts --download ~/exam-fifth/results --only 'exam-*.json' && python3 docs/research/runs/exam/fifth/prepare.py result ~/exam-fifth/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fifth.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container with the results and the config, or on the Mac. It decides nothing. Then step 7's second half prints the page with B0 on it.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-fifth.json ~/exam-fifth/results
```

**10. The ledger's line**, then the result and the real cost in `experiments.md` and `MANAGER.md`, "Spend". Please write down the machine's minutes this time: the next price rests on them.

```bash
cd ~/pokerscribe && python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-fifth.json --ledger docs/research/exam_ledger.csv ~/exam-fifth/results
```

**Afterwards, one pull request.** If the new file is adopted and the owner has said yes, in `tools/exam/make_config.py`: `BEST` names it, this folder's `new_file.json` joins `SAT`, `WIDE_T` gets a sentence about it, and `THEN` gets a line for this exam, so that its kit and its tests keep their day. The next exam gets a folder of its own, as this one did.

## If something isn't as it must be

- **"NOTHING WRITTEN"** (A1): the reason stands in front of it. The training isn't done, another training ran, or somebody has to look first. Never fill in the page by hand.
- **"already holds a file"** (A1): the page was made before. Look at it with `git diff` and `git log`, don't remove it blindly.
- **"SOURCES DIFFER"** (step 2): somebody has pulled or changed a file since the settings were made. Remove `cloud-exam-fifth.env` and `exam-fifth.json` from `~/.config/pokerscribe` and make both again.
- **A file is missing** (step 3): the training's last upload didn't get through. Its own page says what to do.
- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner hears it first.
- **The time runs out.** The finished tables stay in the bucket, and `prepare.py result` says what is missing. Without the last tables there is no answer, and `five` stays. Never raise the cap.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.

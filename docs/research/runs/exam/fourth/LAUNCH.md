# Launch: the fourth exam, the next council against today's (cap $4.50, or $5.00 with the sealed people first)

## The next launch: `five`, alone and with today's council (26 December 2026)

**This is what really runs.** No next council sits, so parts A to C below ("The last small pull request") don't apply, and nobody fills in `settings.json`.

| | |
| --- | --- |
| The new file | `one-tree-....bps` from the run `one-tree-1`, the tree `five`, **200 / 200 / 200 card groups** (`k200`, the same tables as `big-tree`) |
| Its page | `new_file.json`. One command writes it from the training's own record, nothing is typed: `../../next_tree/one_tree/LAUNCH.md`, E1. The page has no line `cards` |
| How it reads bets it doesn't know | **`tiny-first`, as `big-tree`**, both alone and under the council. R+, R4 and the strangers as in every exam before |
| What is asked | `five` alone against `big-tree` alone. `five` with today's council against `big-tree` with today's council, **in three steps** (`PLAN.md`). The owner said yes to them on 26 December 2026, 19:30 UTC |
| What isn't in it | The mend for big raises, on either side (`PLAN.md`) |
| Judging seeds | **1,316,722** (test 1), **1,316,723** (test 2), **1,316,724** (attackers and BR6). Used up afterwards, whatever comes out |
| Machine | `c4a-highcpu-64`, Spot, run name `exam-fourth-1`. The training's machine has to be gone first |
| Expected | 154 to 157 minutes, **$3.92 to $4.00**. **Cap $4.50** |

**The order:** E1 and E2 there (the page, its small pull request, the merge), then steps 1 to 10 here. E3 to E9 there are the same commands. Step 2 must say `ready` and then `The new file five (one-tree-....bps) sits too, alone and with today's council`, step 3 `all 7 files are there`, step 4 `$4.50`.
**The pull request of the page stays green:** tried on 26 December with a made-up page for `five`. Before that repair 11 of the kit's tests would have failed on it.

`PLAN.md` says what the exam is. The manager launches it from the owner's Mac after the owner's yes, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the project
at the same time.

**Names on the screen.** Never write a project, bucket, service account or billing account name in a reply, a file you write or the repo. Write `<project>`, `<bucket>`, `<account>`.

**The laptop has little free disk (2.6 GB on 25 December).** So Git's own clean-up is off in step 1, and only small result files come down (about 10 MB). No strategy file is needed on the Mac.

**Before step 1, all of this is on main** (for a next council. For `five` alone: this folder, `new_file.json` as E1 writes it, and `settings.json` on "no", as it stands)**:**

- this folder, and the code of the new council's words in the engine;
- `settings.json` in this folder, filled in as below. `PLAN.md`, "V1's name and words", says what goes in each field;
- the new council has passed its own tests on the real file (`../../council/next_version/PLAN.md`, steps 1 to 4), and those give this exam a chance of one half or more to adopt it, **kind by kind, with their errors** (`PLAN.md`, "The launch's rule"; one command, `chances.py by-kind`). If not, there is no exam;
- the owner has said yes, and his words on the attackers stand in `owner on memory`.

### The last small pull request: the settings page

Once the reader of the council's own rented job (council-1, or council-2 with V2) says GO ON, on main with nothing else changed. If it says STOP, there is no exam, and the kit stays here for the version after.

**A. The council.** It writes whichever form that job chose. On STOP or a missing part it writes nothing. Give it the folder with that job's results: it sees by itself whether they are council-1's or council-2's, and asks that job's reader. **Fill the page once only:** if council-2 is going to run, not from council-1.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git switch -c fourth-exam-settings && python3 docs/research/runs/exam/fourth/prepare.py fill ~/council-2/results
```

| Field | Who fills it |
| --- | --- |
| `council`, `options`, `frozen in`, `label`, `strikes`, `fakes weakness`, `how`, `own tests` | Command A, all as that job's own reader says them. `frozen in` is the commit of main on which command A ran: its engine has the mark in the next row |
| `council's code` | It stands there already: the mark of the code that was seen to play the councils' very hands (below) |
| `owner on memory` | It stands there already, in the manager's words of 25 December, 13:30 UTC. Whoever knows newer words of the owner's changes it |
| `sealed people first`, `word on them` | Command B, by the manager alone |

**B. The sealed people,** only with the manager's yes. He types who, when, and the commit that command A printed. Without that commit nothing is written.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py people "the manager, 25 December 2026, HH:MM UTC, for the version frozen in COMMIT"
```

**C. The check and the pull request.** The tests take about a minute. They stay green with the page filled, with and without the sealed people.

```bash
cd ~/pokerscribe && .venv/bin/python -m pytest tools/exam/tests/test_fourth.py tools/exam/tests/test_people_first.py && git add docs/research/runs/exam/fourth/settings.json && git -c gc.auto=0 -c maintenance.auto=false commit -m "The fourth exam's settings: the council that its own job chose" && git push -u origin fourth-exam-settings
```

On the Mac: `~/abstraction/k200`, `~/abstraction/k200-second`, `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**If the sealed people come first** (command B; `PLAN.md`, "The sealed people first"):

- step 2 ends with `THE SEALED PEOPLE ARE OPENED FIRST` and that word, and the budget in step 4 is $5.00;
- step 7 first prints their page. **If the new council didn't win there, the exam never started and the run is over.** That is the answer, not a fault. The three judging seeds are still unused;
- the sealed seed (1,317,861) is used up then, whatever it said.

**The mark `council's code`** says which code of the engine was seen to play both councils' very hands. `same_councils.py` checks that on lab files, on a free container, and `prepare.py code` prints it. If the engine changes afterwards,
step 2 refuses the launch. **It has changed (25 December 2026, #408 and the council's bundle), so the mark in `settings.json` has to be proved again before a next council sits:** `PLAN.md`, "It isn't the last one". Without one nobody asks for the mark.

**1. The code.** After the pull nothing may be listed. Until step 5 don't pull anything else.

```bash
cd ~/pokerscribe && df -h ~ | tail -1 && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**2. The settings and the config**, both outside the repo. It must print `ready`, then `sources match` with the commit, which goes into the result, and the new council's whole name. Read that line: it must be the one that passed.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py settings && python3 docs/research/runs/exam/fourth/prepare.py sources
```

**3. The files in the bucket.** It prints six names with their sizes and ends with `all 6 files are there`. With `five` seven.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/fourth/prepare.py files
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a $4.50 budget ($5.00 with the sealed people first). If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in
the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env launch --dry-run
```

**5. Launch.** This step spends the money. In the background, never under a 10-minute limit.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/exam-fourth && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env recover 2>&1 | tee -a ~/exam-fourth/recover.log
```

**7. The answer.** The scorecards, then the plan's own rule in words, then what each council adds to the plain file. During the run it says what is missing. There is no answer before the last table, because the two councils' tables come last.
**If it says "adopted", our best bot is still today's until the owner has said yes.**

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env artifacts --download ~/exam-fourth/results --only 'exam-*.json' && python3 docs/research/runs/exam/fourth/prepare.py result ~/exam-fourth/results
```

**8. The clean-up check.** It must find no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-exam-fourth.env leftovers
```

**9. B0 beside it**, $0, about 20 minutes on a free container with the results and the config, or on the Mac. It decides nothing. Then step 7's second half prints the page with B0 on it.

```bash
cd ~/pokerscribe && .venv/bin/python -m pip install treys ./engine/crates/py && .venv/bin/python -m tools.exam.b0 --config ~/.config/pokerscribe/exam-fourth.json ~/exam-fourth/results
```

**10. The ledger's line**, then the result and the real cost in `experiments.md` and `MANAGER.md`, "Spend".

```bash
cd ~/pokerscribe && python3 -m tools.exam.read --config ~/.config/pokerscribe/exam-fourth.json --ledger docs/research/exam_ledger.csv ~/exam-fourth/results
```

**Afterwards, one pull request.** If the new council is adopted and the owner has said yes: `TODAYS_COUNCIL` in `tools/exam/make_config.py` names its page. `BEST` stays "big-tree". `council` in `settings.json` goes back to "no".
The judging seeds 1,316,722 to 1,316,724 are used up then, whatever came out.

**If a new file of ours sits** (`five` in the next launch, above; `PLAN.md`, "A new file of ours"): `new_file.json` is filled in before step 1 and is on main: `sits` on "yes", its name, its file with bytes and sha256 as its run wrote them down, that run's name, and the
owner's words on the attackers. The training's kit writes all of it. Nothing else changes: step 2 names the file, step 3 finds seven files, step 7 answers for it too. Without a next council `settings.json` stays on "no".
**The new file with today's council is read against our best bot in three steps** (`PLAN.md`, "Three steps"): the config has them, with one more seat for plain `big-tree` in the council's sessions, and nobody types anything for it. The new file alone is
the first answer on step 7's page, and only the pair can change our best bot. About 154 to 157 minutes and $3.92 to $4.00 without a next council.
**`five` has the usual cards, `k200`,** so `new_file.json` has no line `cards`. If a later file has card tables of its own, the training's kit writes that line, and the settings then name the folder by themselves (`PLAN.md`, "Card tables of its own, if it has any").

**If something isn't as it must be**

- **"council isn't yes"**, or a field "still empty": the new council isn't ready. Nothing to launch.
- **"starts another program than this config asks for"** (step 2): the settings file and the config don't belong together. Remove both and make them again.
- **"The known reading didn't repeat"**, or a known bad version wasn't refused: no answer about anybody. Don't launch again. The owner hears it first.
- **"THE COUNCIL'S CODE IS ANOTHER ONE"** (step 2): somebody has changed the engine since. Don't write the new mark in by hand. `same_councils.py` has to say first that the hands are still the same.
- **The time runs out.** The finished tables stay in the bucket, and `prepare.py result` says what is missing. Without the last tables there is no answer, and today's council stays. Never raise the cap.
- **Anything else**: look at the failed step first. The job goes on from where it stopped if it is started again.

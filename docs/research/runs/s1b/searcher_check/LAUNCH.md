# Launch brief: the searcher check on Mark 3 (proposed cap $28, not approved)

Run from Kevin's Mac, in order, by him or by a session with his Mac attached, **after** the
independent review is answered, this folder is in main and Kevin has set the cap. The run is
`PLAN.md`; each command is one Terminal line. Stop at anything unexpected. Never raise `BUDGET_USD`,
and never `resume` after a cap stops the run. Nothing else of more than 8 vCPUs may run in the
project at the same time. Never write a project, bucket or account name in a reply or in the repo.
**Never download `r0s-kept-*`** (119 GB). It must launch before 12 Jan 2027, when the kept leaf tables
are deleted.

**1. The code.** It must end with `sources match`.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/s1b/searcher_check/prepare.py sources
```

If it says `SOURCES DIFFER`, main has moved since the config was made. A session remakes the config
(`python3 -m tools.s1b_sc.make_config launch --out docs/research/runs/s1b/searcher_check/searcher-check.json`)
in a pull request, and only if `git diff` shows no change to how S, `compare.py` or LBR6 play.

**2. The settings.** Copies the account lines of the judged run's settings into this run's file,
outside the repo. It must print `ready`; the second line must print the cap Kevin set.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings
```

```bash
grep '^BUDGET_USD' ~/.config/pokerscribe/cloud-s1b-sc.env
```

**3. The checks.** `leftovers` must find nothing running. `check` must pass. The dry run must show
`c4a-highmem-64`, `SPOT`, a 320 GB disk and the cap. If today's Spot price is above
`SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env launch --dry-run
```

**4. Launch.** This step spends the money.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env launch
```

**5. Watch over Spot stops**, in its own window, until it says the run finished (about 7.6 hours).

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env recover 2>&1 | tee -a ~/s1b-sc/recover.log
```

After about 40 minutes, look once: the leaf step must say `linked` (the job refuses to build the
tables), and shards must be finishing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env logs | grep -v running | tail -20
```

| If | Then |
| --- | --- |
| the job stops at `leaf` or `mark3` | the reused files are missing or not the pinned ones: `cleanup`, report, nothing to retry |
| a `failed` record appears for a shard | the job tries each shard twice, leaves it out and goes on; report which |
| the cap stops the run | go to step 6: the reader takes the prefix every table has |

**6. The result, then the clean-up check.** `result` prints every figure with its SE and the rule's
outcome, and writes `read.json` beside the results.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env artifacts --download ~/s1b-sc/results --only 's1b-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py result ~/s1b-sc/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env leftovers
```

If `leftovers` still shows the machine or its disk, `cleanup` with the same settings deletes both (the
bucket stays).

**7. The report**, in a pull request: `read.json`, the shards' results as one `.tar.xz` with its
sha256 (as `../r0_search/judged_results/`), the outcome by `PLAN.md`'s table, the actual cost, and the
entries in `docs/research/experiments.md` and `MANAGER.md`, "Spend". If the outcome says
"goes forward", now or once an exploiter is read on more deals, ask Kevin before 12 Jan 2027 to keep
the leaf tables. It never rewrites the judged run's report.

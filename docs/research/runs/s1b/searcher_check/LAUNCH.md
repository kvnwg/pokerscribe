# Launch brief: the searcher check on Mark 3's 4,096M file, two runs (proposed caps $10 and $28, not approved)

Run from Kevin's Mac, in order, by him or by a session with his Mac attached, **after** the second
review is answered, this folder is in main and Kevin has set both caps. The plan is `PLAN.md`; each command
is one Terminal line. Stop at anything unexpected. Never raise a `BUDGET_USD`, and never `resume` after a cap
stops a run. Nothing else of more than 8 vCPUs may run in the project at the same time, so the two runs
follow one another. Never write a project, bucket or account name in a reply or in the repo. **Never
download `r0s-kept-*`** (118 GB).

## Before both runs

**1. The code.** It must end with `sources match`. **Don't pull again until run 2 is launched**: both configs
are pinned to this checkout.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/s1b/searcher_check/prepare.py sources
```

If it says `SOURCES DIFFER`, main has moved since the configs were made. A session remakes both
(`python3 -m tools.s1b_sc.make_config leaf-build --out docs/research/runs/s1b/searcher_check/leaf-build.json`,
then the same with `launch` and `searcher-check.json`) in a pull request, and only if `git diff` shows no
change to how the leaf builder, the searchers, `compare.py` or LBR6 work.

**2. The settings.** Copies the account lines of the judged run's settings into the two runs' files, outside
the repo. It must print `ready`; the second line must print the two caps Kevin set.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings
```

```bash
grep '^BUDGET_USD' ~/.config/pokerscribe/cloud-s1b-sc-leaf.env ~/.config/pokerscribe/cloud-s1b-sc.env
```

## Run 1: the leaf tables (about 5.0 hours)

**3. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-highcpu-64`, `SPOT`, a 320 GB disk and the cap. If today's Spot price is above
`SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env launch --dry-run
```

**4. Launch.** This step spends money.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env launch
```

**5. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env recover 2>&1 | tee -a ~/s1b-sc/recover-leaf.log
```

## The stop between the runs

**6. Check the table.** Downloads the small records only. It must end with `table ready`.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env artifacts --download ~/s1b-sc/leaf --only 's1b-r0s-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py table ~/s1b-sc/leaf
```

Then the bucket's copy: one file, **117757.8 MB**, uploaded once.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env artifacts --only 'r0s-kept-*'
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env leftovers
```

| If | Then |
| --- | --- |
| `STOP: no play run` | report the lines marked `BAD`. Run 2 is not launched |
| the cap stopped run 1 | report. The parts are on its disk, which bills until `cleanup` deletes it: Kevin decides the same day |
| the kept file is missing or shorter | the upload was cut off: report before anything else, and don't clean up the disk |
| `leftovers` shows the machine or its disk, and the kept file is whole | `cleanup` with the same settings deletes both (the bucket stays) |

Report the check and run 1's cost before going on.

## Run 2: the play (about 7.8 hours)

**7. The checks**, as in step 3, after `sources match` once more: the dry run must show `c4a-highmem-64`,
`SPOT`, a 320 GB disk and this run's cap.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py sources
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env launch --dry-run
```

**8. Launch.** This step spends money.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env launch
```

**9. Watch over Spot stops**, in its own window.

```bash
cd ~/pokerscribe && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env recover 2>&1 | tee -a ~/s1b-sc/recover.log
```

After about 40 minutes, look once: the leaf step must say `linked` (the job refuses to build the
tables) and shards must be finishing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env logs | grep -v running | tail -20
```

| If | Then |
| --- | --- |
| the job stops at `leaf`, `mark3` or a strategy file | the reused files are missing or not the pinned ones: `cleanup`, report, nothing to retry |
| a `failed` record appears for a shard | the job tries each shard twice, leaves it out and goes on; report which. |
| the cap stops the run | go to step 10: the reader takes the prefix every table has |

**10. The result, then the clean-up check.** `result` prints every figure with its SE and the rule's
outcome, and writes `read.json` beside the results.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env artifacts --download ~/s1b-sc/results --only 's1b-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py result ~/s1b-sc/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc.env leftovers
```

If `leftovers` still shows the machine or its disk, `cleanup` with the same settings deletes both (the
bucket stays).

**11. The report**, in a pull request: `read.json`, both runs' records and the shards' results as one
`.tar.xz` with its sha256 (as `../r0_search/judged_results/`), the outcome by `PLAN.md`'s table, the maniacs
table on its own line, the actual cost of each run, and the entries in `docs/research/experiments.md` and
`MANAGER.md`, "Spend". Ask Kevin for a date for the new leaf tables: deleted then, or kept until S1b (about
$2.40 a month). It never rewrites the judged run's report.

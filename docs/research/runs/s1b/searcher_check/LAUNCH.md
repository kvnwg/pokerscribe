# Launch brief: the searcher check on Mark 3, ways (A) and (B) (proposed caps, none approved)

Run from Kevin's Mac, in order, by him or by a session with his Mac attached, **after** this folder is in main, #302
has been read, and Kevin has chosen the way and set the cap of its next run. The plan is `PLAN.md`; each command is one
Terminal line. Stop at anything unexpected. Never raise a `BUDGET_USD`, and never `resume` after a cap stops a run: that
needs a new cap from Kevin. Nothing else of more than 8 vCPUs may run in the project at the same time, so the runs
follow one another. Never write a project, bucket or account name in a reply or in the repo. **Never download
`r0s-kept-*`** (118 GB).

| Way | Runs, in order | Proposed cap |
| --- | --- | --- |
| **(B)** | strength on R+ (`rplus`), before 12 Jan 2027. After a gain, with R4 still the base: `leaf`, then `exploiters` | $15; then $10, $17 |
| **(A)** | `leaf`, `strength`; after a gain, `exploiters` | $10, $15; then $17 |

If the base is another file by then, neither `leaf` nor `exploiters` is launched as it stands: a session makes their
configs again for that file, in a pull request.

## First, in both ways: the code

It must end with `sources match`: the four configs are pinned to this checkout, and the three k200 tables on this Mac are
the ones R+'s leaf tables were built on. **Don't pull again** between a leaf build and the runs that play on it.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short && python3 docs/research/runs/s1b/searcher_check/prepare.py sources
```

| If it says | Then |
| --- | --- |
| `SOURCES DIFFER` | main has moved since the configs were made. A session makes the named ones again (`python3 -m tools.s1b_sc.make_config PHASE --out docs/research/runs/s1b/searcher_check/PHASE.json`) in a pull request, and only if `git diff` shows no change to how the leaf builder, the searchers, `compare.py` or LBR6 work |
| `OTHER k200 TABLES`, or none | the Mac's folder isn't the one the plan needs: stop and report |

Each `settings` command below copies the account lines of the judged run's settings into the run's own file, outside the
repo. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in that file.

## Way (B): strength on R+ (about 3.5 hours)

**R+'s tables must still be there**: one file ending in `1024000000.bps.leaf`, **117757.8 MB**. If not, (B) can't run.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-r0s-judged-build.env artifacts --only 'r0s-kept-strategy-*'
```

**Settings.** It must print `ready` and the cap Kevin set (`BUDGET_USD=`, proposed $15).

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings strength-rplus
```

**Checks.** `sources match`, no machine or disk left, `check` passed; the dry run must show `c4a-highmem-64`, `SPOT`, a
320 GB disk and this run's cap.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py sources && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env launch --dry-run
```

**Launch.** This step spends money (about 3.5 hours).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env launch
```

**Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env recover 2>&1 | tee -a ~/s1b-sc/recover-rplus.log
```

**After about 40 minutes, look once**: the leaf step must say `linked`, and shards must be finishing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env logs | grep -v running | tail -20
```

**Result, then the clean-up check.** `result` prints every figure with its SE, the rule's outcome and `next:`, and
writes `read.json` beside the results. This machine deletes itself; if `leftovers` still shows it or its disk, `cleanup`
with the same settings deletes both (the bucket stays).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env artifacts --download ~/s1b-sc/rplus --only 's1b-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py result strength-rplus ~/s1b-sc/rplus
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-rplus.env leftovers
```

`replays of the judged S` must say `'passes': True`. If it doesn't, the figures beside the judged S and B0 are left out by
design: report it, the rest stands. If `next:` says no exploiters' run, go to "The report". If it asks for the
exploiters' run and R4 is still the base, Kevin sets the caps of `leaf` and `exploiters`, which come next.

## `leaf`: R4's leaf tables (about 5.0 hours)

**Settings.** It must print `ready` and the cap Kevin set (`BUDGET_USD=`, proposed $10).

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings leaf-build
```

**Checks.** As above; the dry run must show `c4a-highcpu-64`, `SPOT`, a 320 GB disk and the cap.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py sources && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env launch --dry-run
```

**Launch.** This step spends money.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env launch
```

**Watch over Spot stops**, in its own window, until it says the run finished. The machine then stops and **keeps its
disk**, about $2.14 a day: the next two steps are for the same day.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env recover 2>&1 | tee -a ~/s1b-sc/recover-leaf.log
```

**Check the table.** Downloads the small records only. It must end with `table ready`. Starts at or below 0 are
listed; a few are normal (sound lab tables had none to 3 in 1,000).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env artifacts --download ~/s1b-sc/leaf --only 's1b-r0s-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py table ~/s1b-sc/leaf
```

Then the bucket's copy: one file, **117757.8 MB**.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env artifacts --only 'r0s-kept-*'
```

**Clean up, the same day, only after both.** It asks (`y`), then deletes the machine and its disk; the bucket stays. The
list it prints at the end must show no machine and no disk.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-leaf.env cleanup
```

| If | Then |
| --- | --- |
| `STOP: no play run` | report the lines marked `BAD`, and don't clean up yet: Kevin decides the same day. No play run is launched on these tables, and `settings` won't write one's file |
| the cap stopped the build | report. The finished parts are on the stopped disk. They are useful only if Kevin sets a new cap the same day; otherwise `cleanup` |
| the kept file is missing or shorter than 117757.8 MB | the upload failed and the disk has the only copy: **don't clean up**, report before anything else |

Report the check and the build's cost before going on.

## `strength`: strength on R4, way (A) only (about 3.6 hours)

**Settings.** It must print `ready` and the cap Kevin set (`BUDGET_USD=`, proposed $15).

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings strength-r4 ~/s1b-sc/leaf
```

**Checks.** `sources match`, no machine or disk left, `check` passed; the dry run must show `c4a-highmem-64`, `SPOT`, a
320 GB disk and this run's cap.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py sources && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env launch --dry-run
```

**Launch.** This step spends money (about 3.6 hours).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env launch
```

**Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env recover 2>&1 | tee -a ~/s1b-sc/recover-strength.log
```

**After about 40 minutes, look once**: the leaf step must say `linked`, and shards must be finishing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env logs | grep -v running | tail -20
```

**Result, then the clean-up check.** `result` prints every figure with its SE, the rule's outcome and `next:`, and
writes `read.json` beside the results. This machine deletes itself; if `leftovers` still shows it or its disk, `cleanup`
with the same settings deletes both (the bucket stays).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env artifacts --download ~/s1b-sc/strength --only 's1b-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py result strength-r4 ~/s1b-sc/strength
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-strength.env leftovers
```

If `next:` says no exploiters' run, go to "The report".

## `exploiters`: after a gain only (about 3.8 hours)

`settings` reads the leaf build's records and the strength run's results again, and writes nothing unless the tables
are ready and a searcher gained. After (B), write `~/s1b-sc/rplus` for `~/s1b-sc/strength` in the first and the last
command but one.

**Settings.** It must print `ready` and the cap Kevin set (`BUDGET_USD=`, proposed $17).

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py settings exploiters-r4 ~/s1b-sc/leaf ~/s1b-sc/strength
```

**Checks.** `sources match`, no machine or disk left, `check` passed; the dry run must show `c4a-highmem-64`, `SPOT`, a
320 GB disk and this run's cap.

```bash
cd ~/pokerscribe && python3 docs/research/runs/s1b/searcher_check/prepare.py sources && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env leftovers && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env check && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env launch --dry-run
```

**Launch.** This step spends money (about 3.8 hours).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env launch
```

**Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/s1b-sc && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env recover 2>&1 | tee -a ~/s1b-sc/recover-exploiters.log
```

**After about 40 minutes, look once**: the leaf step must say `linked`, and shards must be finishing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env logs | grep -v running | tail -20
```

**Result, then the clean-up check.** `result` prints every figure with its SE, the rule's outcome and `next:`, and
writes `read.json` beside the results. This machine deletes itself; if `leftovers` still shows it or its disk, `cleanup`
with the same settings deletes both (the bucket stays).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env artifacts --download ~/s1b-sc/exploiters --only 's1b-*' && python3 docs/research/runs/s1b/searcher_check/prepare.py result exploiters-r4 ~/s1b-sc/exploiters ~/s1b-sc/strength
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-s1b-sc-exploiters.env leftovers
```

## If a play run goes wrong

| If | Then |
| --- | --- |
| the job stops at `leaf`, `mark3` or a strategy file | the reused files are missing or not the pinned ones: `cleanup`, report, nothing to retry |
| a `failed` record appears for a shard | the job tries each shard twice, leaves it out and goes on; report which |
| the cap stops the run | go to the result: the reader takes the prefix every table has |

## The report

In a pull request: every `read.json`, the runs' records and the shards' results as one `.tar.xz` with its sha256 (as
`../r0_search/judged_results/`), the outcome by `PLAN.md`'s table, the maniacs table on its own line, the actual cost of
each run, and the entries in `docs/research/experiments.md` and `MANAGER.md`, "Spend". After a leaf build, ask Kevin for a
date for the new tables: deleted then, or kept until S1b (about $2.40 a month). It never rewrites the judged run's
report.

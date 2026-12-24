# Launch brief: our own stranger for the exam (cap $3)

`PLAN.md` says what it is for and how it is read. The manager launches it from the Mac, in this order.
Stop at anything unexpected. Never raise `BUDGET_USD`. Nothing else of more than 8 vCPUs may run in the
project at the same time.

**Before step 1**, all of these must be true:

- **The faster trainer's own full-size run has passed** (`docs/research/runs/fast_trainer/full_size/`). Its
  `result` step ends with `PASSES`, and its results are in `~/fast64/results`. Step 3 checks this and refuses if not.
- This folder's pull request is on main.
- R+'s card tables are in `~/abstraction/k200`, and an earlier run's settings are in
  `~/.config/pokerscribe/cloud-s1b-bp2-a0.env`.

**1. The code.** The last line must be empty of changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The new card tables.** Builds them on the Mac, free, in a few minutes (4 on a cloud container with 4 cores),
140 MB. It must end with `card tables match`. They are too large for the repo. If it says `stop`, the Mac's build
differs from the container's: nothing is launched, and the files in `PLAN.md` can't be used from there.

```bash
cd ~/pokerscribe && caffeinate -i cargo build --release --locked --manifest-path engine/Cargo.toml -p abstraction --bin abstraction-build && caffeinate -i engine/target/release/abstraction-build build --out ~/abstraction/k200-equity --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity && python3 docs/research/runs/exam/strangers/second/prepare.py cards
```

**3. The settings.** Copies the account lines of the earlier run into this run's file. Takes the length from the
faster trainer's results. Writes the config with this checkout's commit beside it, both outside the repo. It must
print `ready` with the length, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py settings ~/fast64/results
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py sources
```

**4. The checks.** Write the two blanks into `PLAN.md` first ("What the faster trainer's run decides").
`leftovers` must find nothing running, `check` must pass, and the dry run must show `c4a-highcpu-64`, Spot, and a
$3.00 budget. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env launch --dry-run
```

**5. Launch.** This step spends the money. The upload may take 10 minutes or more, so a session runs it in the
background. A launch cut off before `created` made no machine and can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env launch
```

**6. Watch over Spot stops**, in its own window, until it says the run finished.

```bash
cd ~/pokerscribe && mkdir -p ~/stranger2 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env recover 2>&1 | tee -a ~/stranger2/recover.log
```

**7. The result, then the clean-up check.** `result` prints the length, the memory, both seatings, the thinking step
and the outcome.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env artifacts --download ~/stranger2/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py result ~/stranger2/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env leftovers
```

The strategy file (5.9 GB) stays in the bucket under this run. The manager writes the result and the actual cost
into `docs/research/experiments.md` and `MANAGER.md`, "Spend".

**8. Into the exam**, only if the outcome is `IT IS A STRANGER`. This prints what the exam's config needs:

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py exam ~/stranger2/results
```

| Where | What goes in |
| --- | --- |
| `files` | `own-stranger`: the file's name, bytes and sha256, `cards` `k200-equity`, `read` as for R+ |
| `cards` | `k200-equity`: its folder on the machine and the three sha256s |
| `agents` | `own-stranger`: `blueprint:{own-stranger}&map=1` |
| `pool` and `strangers` | `own-stranger`, in both lists, beside the outside bot |
| The exam's cloud settings, `REUSE_ARTIFACTS` | add `stranger2:` and the file's name |
| The exam's cloud settings, `TRAINER_FILES` | add `~/abstraction/k200-equity` |

The config is written by `tools/exam/make_config.py`, so the lines go in there (`files` beside `STRONG`, and `pool`,
`strangers` and `cards` in `strong`), and no config is edited by hand. The small stranger with 10 card groups can then
leave `strangers`. That is decided with the outside bot's own entry.

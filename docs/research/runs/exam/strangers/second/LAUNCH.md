**Launched and finished on 24 December 2026 (`RESULTS.md`). Don't launch it again.** Step 8's notes for the exam's machine still count.

# Launch brief: our own stranger for the exam (cap $4)

`PLAN.md` says what it is for and how it is read. The manager launches it from the Mac, in this order.
Stop at anything unexpected. Never raise `BUDGET_USD`. The machine takes 64 of the project's 72 vCPUs, so nothing
else of more than 8 vCPUs may run at the same time.

**Before step 1**, all of these must be true:

- The owner has said yes to this run.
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
cd ~/pokerscribe && caffeinate -i cargo build --release --locked --manifest-path engine/Cargo.toml -p abstraction --bin abstraction-build && caffeinate -i engine/target/release/abstraction-build build --out ~/abstraction/k200-second --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity && python3 docs/research/runs/exam/strangers/second/prepare.py cards
```

**3. The settings.** Copies the account lines of the earlier run into this run's file. Writes the config with this
checkout's commit beside it, both outside the repo. It must print `ready: 2,048,000,000 iterations, with a file at
1,024,000,000 too`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py sources
```

**4. The checks.** `leftovers` must find nothing running, `check` must pass, and the dry run must show
`c4a-highcpu-64`, Spot, and a $4.00 cap. If Google's Spot price page (`cloud.google.com/spot-vms/pricing`, C4A, Iowa)
shows more than `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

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

**7. The result, then the clean-up check.** `result` prints the minutes, the memory, both seatings and the thinking step
for the last file, the outcome, and the half-way file's two matches, which decide nothing.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env artifacts --download ~/stranger2/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py result ~/stranger2/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stranger2.env leftovers
```

The two strategy files (5.9 GB each) stay in the bucket under this run. The manager writes the result and the actual cost
into `docs/research/experiments.md` and `MANAGER.md`, "Spend".

**8. Into the exam**, only if the outcome is `IT IS A STRANGER`. It refuses if the reading didn't pass.

```bash
cd ~/pokerscribe && python3 docs/research/runs/exam/strangers/second/prepare.py exam ~/stranger2/results
```

- **What it writes and where:** `docs/research/runs/exam/strangers/second/file.json`, in the repo. It holds the last file's name, bytes
  and sha256, and the card tables' sha256s. Commit it by a pull request, and never before this step.
- **The first real exam's kit takes the stranger from there with one command**, the one that writes the exam's config:
  `python3 -m tools.exam.make_config version NAME FILE BYTES SHA256 SEED OUT`. Nothing about the stranger is typed in. Every version's
  exam seats it from then on (`with_strangers`).
- That exam's machine needs two things more in its cloud settings: `stranger2:` with the file's name in `REUSE_ARTIFACTS`, and
  `~/abstraction/k200-second` in `TRAINER_FILES`.

**If the outcome is `NOT A STRANGER`**, whichever mark was missed, `file.json` isn't written and nothing is tried a second time. The
figures go to the owner, who decides (`PLAN.md`, "Will the second mark hold?").

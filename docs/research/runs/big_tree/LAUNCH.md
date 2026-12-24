# Launch brief: the bigger tree's full-size training (cap $12)

**Don't launch. The free check said stop on 24 December 2026** (`PLAN.md`, the first lines). The steps below are kept ready in case a new check, with its own rules, says otherwise.

`PLAN.md` says what it is for. The manager launches from the Mac, in this order. Stop at anything unexpected. Never raise `BUDGET_USD`.

**First of all: what does the outside bot's file say?** (`../outside_bot/AS_BASE.md`; its rule gives one word.) Head to head it is 1.41 ± 0.15 ahead of R4. The exam allows
0.75 behind today's best among strong files. So if it is today's best, a file that is level with R4 would most likely be refused, however much it wins from weak players. (How far the
outside bot is ahead at the exam's other strong tables hasn't been measured.)

| Its word | This run |
| --- | --- |
| "No" (weak tables or attackers) | May start, by its own rules below |
| "Yes, as it is", or "only with the council on top" with the attackers passed | **Isn't started** |
| "Open", because no attacker has played it yet | **Doesn't start by itself.** The manager asks the owner, with both figures side by side |

**Before step 1:**

- `PLAN.md` has no blanks left and its answer is to train. This folder is on main.
- #302's reading of this tree at 256 million iterations is in, by its own registered rules. **Don't launch** if the tree "loses M's strength" there (2 errors behind
  Route L's tree at the seven tuning tables), or if the hole isn't "still closed" (fcpa6's extra win is over half of what it gets from Route L's tree, or not 2.5 errors less).
- `free_check/read.py`'s last lines say `nothing to stop for`. "Not complete" is no pass.
- The owner has said yes to the cap and to the trade-offs that the plan names for them.
- Nothing else over 8 vCPUs runs in the project: this run takes 64 of its 72.
- On the Mac: the card tables in `~/abstraction/k200`, fast64's settings in `~/.config/pokerscribe/cloud-fast64.env`, and 1 GB of free disk
  (the launch packs about 0.2 GB, the result is about 2 MB).

**1. The code.** The last line must show no changes.

```bash
cd ~/pokerscribe && git switch main && git pull --ff-only && git status --short
```

**2. The settings and the config**, both written outside the repo. They must print `ready`, then `sources match`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py settings
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py sources
```

**3. The checks.** R4 is in the bucket with 5881958700 bytes. `leftovers` finds nothing running. `check` passes. The dry run shows `c4a-highcpu-64`,
Spot, a 520 GB disk and $12.00. If today's Spot price is above `SPOT_PRICE_PER_HOUR`, put today's in the settings file.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-big-tree.env) && gcloud storage ls -l "gs://$B/runs/six-lean-1/artifacts/strategy-4096000000.bps" | awk '{print $1}'
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env leftovers
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env launch --dry-run
```

**4. Launch. This step spends the money.** The upload can take 11 minutes, so run it in the background. If it is cut off before it prints
`created`, there is no machine, and it can be run again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env launch
```

**5. Watch over Spot stops**, in its own window, until it says that the run finished: about 6.2 hours, longer after a stop.

```bash
cd ~/pokerscribe && mkdir -p ~/big-tree && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env recover 2>&1 | tee -a ~/big-tree/recover.log
```

| What can go wrong | Then |
| --- | --- |
| The machine is too small | Training fails at its second start, after about 45 minutes: about $1.20. Go back to `DETAILS.md`, "The machine" |
| The speed is under 245,000 iterations a second (452,000 is planned), or over 1.1 million | The job stops after about 45 minutes: about $1.20. The plan's sums have to be looked at again |
| Google takes the machine away | `recover` makes a new one. It goes on from the last checkpoint in the bucket and loses 25 to 55 minutes of training |
| The cap is near | The machine deletes itself 30 minutes before it. The files written so far and the last checkpoint are in the bucket |
| Only the third file exists (after two stops) | It doesn't sit the exam. The training is finished first, by "Going on after the cap" below |
| The run ends as "failed" | Look which strategy files are in the bucket. If the longest one is there in full (16.5 GB), it still goes to the exam |

**After an hour, look once** whether the four lengths are in the bucket. It must print one line. If it prints nothing, the small files aren't getting out, and a machine
lost later would train to other lengths. Then tell the owner, and don't stop the run for it.

```bash
cd ~/pokerscribe && B=$(sed -n 's/^BUCKET=//p' ~/.config/pokerscribe/cloud-big-tree.env) && gcloud storage ls "gs://$B/runs/big-tree-1/artifacts/s1b-bp2-points.json" | wc -l
```

**Going on after the cap** (only with the owner's yes to more money). `BUDGET_USD` counts what is spent already. Finishing from the third file takes at most about 3.4 hours, $5.30, so
the owner's new total would be $17.30: write that number, and no other, into `BUDGET_USD` in the settings file. Then this command makes a new machine, which goes on from the
last checkpoint to the same four lengths. Then step 5 again.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env resume
```

**6. The result: only small files, about 330 of them, 2 MB in all.** Never leave out `--only`: without it four strategy files of 16.5 GB come too. `result` prints the
speed, the memory, how full the numbers got, each file beside R4, and the name, size and sha256 for the exam's config.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env artifacts --download ~/big-tree/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/big_tree/prepare.py result ~/big-tree/results
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-big-tree.env leftovers
```

The strategy files (66 GB) and the last checkpoint (99 GB, about $2 a month) stay in the bucket. The checkpoint is deleted once the exam is read. The
manager writes the result and the actual cost into `docs/research/experiments.md` and `MANAGER.md`, "Spend".

**7. One more attacker, reported only. Not a step on the Mac.** `off6` is fcpa6 with half-pot and two-pot raises instead of the pot. It adopts and refuses nothing. It needs the new file,
R4 and R+ on one machine, 28 GB together, so its place is **the exam's machine while it is up**: a few minutes, about $0.10 (estimated). Copying the files to the Mac
would cost more than that. The exam's kit has to start it as a last step. For the new file, and the same line again with R4's file and `off6-r4`:

```text
search lbr6 --against "blueprint:NEW.bps?read=never-all-in+near-all-in" --settings off6 --play "blueprint:RPLUS.bps?read=never-all-in+near-all-in" --load map --deals 100000 --seed 1317254 --players 6 --a6 off --by-line on --out off6-new.json --deal-rows off6-new.csv
```

Read: what it wins from the new file minus what it wins from R4, on the same deals, and the same for limped pots of three or more (`by_line` in the report).

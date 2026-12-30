# Launch: `five`'s tree with 50 big blinds (409 million rounds)

What it is for, what it costs and what it risks: `PLAN.md`, and `REVIEW.md` for what a fresh reader found. The manager launches from the owner's Mac, in this order. Every block is one command, and under it stands what must be seen before the next one. Stop at anything else. **Never raise `BUDGET_USD`.**

**Not before all three are there:** the free check's GO (`free_check/README.md`), a passed dry run (`REVIEW.md`), the owner's yes to $4.00.

| | |
| --- | --- |
| Machine, disk | c4a-highcpu-64, Spot; 160 GB, 1,000 MB a second |
| **Cap** | **$4.00**, 158 minutes at $1.52 an hour |
| Expected | about $1.70, 68 minutes |
| **No launch if the machine costs more an hour than** | **$1.50** |
| Numbers to train | 1,784,165,459 |

**Names on the screen** (project, bucket, account) never go into a reply, a file or the repo.

## A. Ahead, $0, about 10 minutes

**A1. The code,** with this kit on main and green checks. It must show no changed file. After this nobody pulls or commits in this folder until the launch.

```bash
cd ~/pokerscribe && git switch main && git -c gc.auto=0 -c maintenance.auto=false pull --ff-only && git status --short
```

**A2. The settings.** The number is **today's** Spot price of c4a-highcpu-64 in us-central1, dollars an hour, from Google's page "Spot VMs pricing". The words say where the free check's GO and the owner's yes stand. It must say `ready`, `cap $4.00`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/stack_sizes/training/prepare.py settings 1.446 "WHERE THE GO AND THE YES STAND"
```

**A3. The sources and the two files that the machine fetches.** `sources match`, then `the bucket has R4 and five`.

```bash
cd ~/pokerscribe && python3 docs/research/runs/stack_sizes/training/prepare.py sources && python3 docs/research/runs/stack_sizes/training/prepare.py bucket
```

**A4. The checks, the dry launch, and that nothing else runs.** `all checks passed`; then `cap $4.00 buys about 2.6 h` and `(dry run) would have created` ... `(c4a-highcpu-64, SPOT)`; then no machine and no disk (buckets may stand there).

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env check
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env launch --dry-run | grep -v "^would upload"
```

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env leftovers
```

If something changed after A2 (`SOURCES DIFFER`): delete `cloud-stack-50-1.env` and `stack-50-1-launch.json` in `~/.config/pokerscribe`, and A2 again.

## B. Launch. This spends the money

In the background, never under a 10-minute limit. It must end with `created ps-stack-50-1`. `no zone had capacity`: nothing runs, the same command again every 10 minutes.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env launch
```

At once, in its own window, until it says that the run finished. **Without it nobody starts the machine again after a Spot stop, nobody ends a setup that hangs, and a disk that stays costs about $1.70 a day.**

```bash
cd ~/pokerscribe && mkdir -p ~/stack-50-1 && caffeinate -i python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env recover 2>&1 | tee -a ~/stack-50-1/recover.log
```

## C. What to watch

`watch` instead of `recover` in the line above shows the state, `logs -n 40` the trainer's words.

| Minutes after `created`, estimated | What must be seen |
| --- | --- |
| 19 | `"event":"started"` with `written_first`: 21.2 to 21.4 billion bytes. The job checks the same |
| 25 | The speed. About 195,000 rounds a second are expected; under 100,000 it ends by itself, about $0.85 spent |
| 28 | The first saved state, 21 GB, `save_seconds` about 21 |
| about 32, 43 and 64 | The three files. After each the chair: `five` and the new file with 50 blinds each. An early file that isn't clearly ahead ends the run |
| 68 | The small form, then the machine deletes itself |

What can go wrong and what to do is the table in `../../next_tree/one_tree/LAUNCH.md`, part C, with this run's settings file in the commands. Here a stop by a seat means: `five`, which never practised at 50, holds its own against the new file, so the file is broken.

## D. The result

**D1. Only the small files,** never without `--only`. **D2. In words:** `DONE. The file:` with name, bytes and sha256, and `SMALL FORM:` with the same.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env artifacts --download ~/stack-50-1/results --only 's1b-bp2-*'
```

```bash
cd ~/pokerscribe && python3 docs/research/runs/stack_sizes/training/prepare.py result ~/stack-50-1/results
```

**D3. The same day `leftovers`** (A4's last command). If it names this run's machine or disk, and only once D2 has said `DONE` or `STOPPED EARLY`: `cleanup` in its place.

**D4. The small form to the Mac,** about 0.24 GB. The free machines get this one, not the 3.6 GB file: what leaves Google's network is billed by the GB, outside the cap.

```bash
cd ~/pokerscribe && python3 -m tools.cloud --settings ~/.config/pokerscribe/cloud-stack-50-1.env artifacts --download ~/stack-50-1/small --only 'small-stack-50-*'
```

**D5. The paid file against the free one,** on a free machine, before any exam: `REVIEW.md`, finding 1. **D6. The record:** the result and the real cost in `docs/research/experiments.md` and in `MANAGER.md`, "Spend".

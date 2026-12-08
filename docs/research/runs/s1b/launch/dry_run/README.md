# The launch pipeline's dry runs, at $0 (8 Dec 2026)

`PLAN.md`, "The pipeline". What ran in this container (4 vCPUs, x86_64, 15 GB) and what it
showed. Nothing here measures C: the sizes are a few hands and deals a shard.

## 1. Every phase on the real engine

`tools/s1b_launch` on the real `search` binary, compare.py, b0_arena.py and the bindings, with a
lab file and k10 in Mark 3's and k200's place, at `--tiny` sizes, the searcher S_pf (every
component: N, M and P). The script is `run.sh` here, the log `run.log`.

- **The lab file.** The registered lab_n (`f9d4ea25...`) isn't in this container, so it was
  trained again from `p_lab/spec.json` (64M, stages 16M, 32M, 64M, 4 threads, 45 minutes). The
  copy is `33513e35...`: the blueprint README says a run on more than one thread isn't
  repeatable to the bit. So the leaf tables can't be checked against the lab's (`3948899e...`).
  Section 3 checks the leaf job against the other route to the same file instead.

RESULTS

## 2. `tools/cloud launch --dry-run` with the settings example

The example (`../cloud-s1b-launch.env.example`) copied with placeholder project, bucket and
account names, `BUDGET_USD=4`, a full-scale bench config (`make_config --phase bench --searcher
S --kept ...` on stand-in records), and stand-in k200 files at their real sizes:
- "bundle ... (build mode, 148 MB): config/bench.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, 213 trainer file(s) under files/", with
  `files/k200/` at 1449675, 14289343 and 123332276 bytes;
- "price $2.3423/h (machine $2.2508, IP $0.0025, disk $0.0890); cap $4.00 buys about 1.7 h";
- the gcloud line: `c4a-highmem-64`, `SPOT`, `--instance-termination-action=STOP`,
  `--max-run-duration=1h42m27s`, `debian-12-arm64`, `boot-disk-size=320GB`,
  `hyperdisk-balanced`, `provisioned-iops=4000`, `provisioned-throughput=1000`.

Nothing was created. The only call that went out was a read of the placeholder bucket's state,
which failed (401) and was shown as an empty bucket.

## 3. The leaf job against `search leaf --work`

LEAFCHECK

## What these don't cover

The rented machine's image (aarch64, tools/cloud's bootstrap, the real memory and disk, Mark 3
at k200, the kept tables' 119 GB): `PLAN.md`, "Still needing the rented machine's image", and D0.

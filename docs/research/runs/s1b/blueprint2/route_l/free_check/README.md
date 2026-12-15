# Route L's free check, at $0 (PLAN.md, section 8)

The free check before Route L's paid run: a lab six-lean blueprint with merged limps (Vlm) and
its control with the limps kept apart (C), both trained afresh to 1,024M iterations on the lab
abstraction (k10, four threads, dense layout, full average, no pruning), then compared as
section 8 writes it, items (i) to (vi). Run in one cloud session's container at $0 under the lab
procedure (crossover `RUNNER.md`): one training after the other, a background keepalive while
they run, checkpoints every 15 minutes so a container restart resumes.

## Training

- `specs/Vlm.json`, `specs/C.json`: the crossover's `Vlm_a` and `C_a` specs
  (`../../crossover/specs/`, PR #240) with fresh seeds, 1,302,939 (Vlm) and 1,302,940 (C)
  (`docs/research/seeds.json`, `s1b-blueprint2-route-l`). Nothing else differs.
- `train.sh RUN 1024000000`: trains through the stages 16M, 32M, ..., 1,024M, keeps each stage's
  strategy file, and writes `results/RUN/train.jsonl` (one line a stage: seconds, sha256 of the
  strategy and checkpoint) and `results/RUN/mem.jsonl` (resident memory every 30 s).
- `train_both.sh`: Vlm, then C. Idempotent: after a restart, rebuild the binaries and tables
  below and run it again; each training resumes from its checkpoint.

Binaries, built from main at c4d6f3c40d656078033db94e1980185df9027bea
(`cargo build --release --locked -p blueprint -p lbr6 -p abstraction --bins`; the bindings with
`PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python`):

| File | sha256 |
|---|---|
| `blueprint` | `7d1665643172e9a1485633e27702df4b3880e99f990bceb899223d8942c72608` |
| `lbr6` | `26d758c7fdef528768993d3b12a5d2978cae1de40dd84db102dd5a316e05dcd8` |
| `abstraction-build` | `1162c71691e1003f95365d76d2591c8c4221a434e0ae9588ace06d2250c643bd` |
| `pokerscribe_engine.abi3.so` | `5da487438ea5c14fcac0375970494e54b3ac59b235b14728bd4c465c6f3babf5` |

The k10 tables, built with that `abstraction-build` as the crossover built them, match the
crossover's `plan.json` sha256s: flop `222620ba...2c2565`, turn `3e4caf69...3b56e0`, river
`db7e6243...ce36`. `blueprint size` of both specs matches the crossover's `size_k10.jsonl`
(only the seconds differ).

## Readings

Pre-registered in `plan.json` here before any reading runs, read once, logged in
`docs/research/experiments.md`.

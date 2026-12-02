# A1: the release build profile, scripts and results

Item A1 of `docs/research/IDEAS.md` (1 Dec 2026). The write-up is in
`docs/research/experiments.md`, "A1: the release build profile". Everything here ran in a
cloud container (4 vCPU, x86) at $0.

Three builds of the same commit are compared:

| Build | How |
| --- | --- |
| `base` | the default release profile (`CARGO_PROFILE_RELEASE_LTO=false`, `CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16`, what `engine/Cargo.toml` gave before) |
| `lto` | the new profile in `engine/Cargo.toml`: `lto = "fat"`, `codegen-units = 1` |
| `ltonat` | the new profile and `RUSTFLAGS="-C target-cpu=native"` |

## Scripts

Paths are set in `common.sh` (`TGT`, `WORK`, `OUT`, `SPOTS`, `ABS10`, `ABS200`); override them
from the shell. In order:

1. `build.sh`: the three builds into `$TGT/base`, `$TGT/lto`, `$TGT/ltonat`.
2. `spots.sh`: the timing spots of `runs/phase9/measure` (search-like 200bb turn and river
   spots with random ranges) into `$SPOTS`.
3. The bucket tables, once, with the base build:
   `$TGT/base/release/abstraction-build build --out $ABS10 --buckets 10` and the same with
   `--buckets 200` into `$ABS200` (17 minutes here).
4. Same play, for each build (`base` first: the later steps use its blueprint):
   - `outputs.sh V`: the subgame fingerprints (`examples/fingerprint.rs`), the 40 RESULT
     files of `subgame-solve` (their sha256), four arena matches;
   - `outputs2.sh V`: 10-bucket tables, a 3M-iteration blueprint on 1 thread, LBR against it;
   - `search.sh V`: leaf tables of that blueprint and a 40-deal search match.

   Then `diff -r results/base results/lto` and `diff -r results/base results/ltonat` print
   nothing: every output is the same.
5. Speed: `speed.sh V ROUND`, in ABBA order (`base 1`, `lto 1`, `ltonat 1`, `ltonat 2`,
   `lto 2`, `base 2`) on an idle machine. Lines go to `results/speed.jsonl`;
   `summary.py` prints the table.

## Results

- `results/<build>/`: the outputs compared (fingerprints, sha256 lists, stripped reports).
- `results/speed.jsonl`: every speed measurement.
- `results/build_times.md`: build and test times.

## The cloud check of `target-cpu=neoverse-v2` (proposed, not run)

No ARM machine was available at $0. Under qemu, both ARM builds (generic, and
`-C target-cpu=neoverse-v2`) give the x86 fingerprints bit for bit, so the flag is safe for
play; its speed on a real C4A is unknown. A few minutes inside the next cloud job, on the
machine already paid for (nothing extra to launch):

```bash
cd engine
CARGO_TARGET_DIR=/tmp/t-gen cargo build --release --locked -p blueprint -p search -p subgame --bins --examples
RUSTFLAGS="-C target-cpu=neoverse-v2" CARGO_TARGET_DIR=/tmp/t-v2 \
  cargo build --release --locked -p blueprint -p search -p subgame --bins --examples
# same play: both print the same "all" line
for b in gen v2; do /tmp/t-$b/release/examples/fingerprint ../data/answer_keys/spots/*.json | tail -1; done
# speed, ABBA, on the job's own spec and thread count
for b in gen v2 v2 gen; do
  /tmp/t-$b/release/blueprint bench --spec SPEC.json --seconds 60 --warmup 20 --threads 64 2>/dev/null
done
```

Use the flag on the cloud only if `v2` is faster in both of its rounds.

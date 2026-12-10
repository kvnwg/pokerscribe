#!/usr/bin/env bash
# Option B of S_pf (PLAN.md): everything a container needs to play its shards, from a checkout
# of this branch at the repository's root. $0. Idempotent: a step that is done is skipped.
#
#   S1B_KEY=<the key from Manager Fred> bash docs/research/runs/s1b/b_lab/pf_b/setup_b.sh
#
# The key decrypts lab_n.bps, its leaf tables and the k10 tables from the encrypted branch
# s1b-b-lab-n-files. It is read from the environment only: never write it to a file, a log, a
# commit or the repository. Each step checks its sha256s against plan.json and stops on any
# difference.
#
# Steps: the search binary and the bindings (built from engine/, option A's sha256s), treys,
# the encrypted parts (fetched, joined, decrypted), lab_n.bps.pfleaf (3(a)'s command on seed
# 1,301,558, option A's sha256), then run_b.py verify.
set -euo pipefail
REPO="$(pwd)"
HERE="$REPO/docs/research/runs/s1b/b_lab/pf_b"
PSB=/root/psb
K10=/root/abstraction/k10
want() { python3 -c "import json,sys; p=json.load(open('$HERE/plan.json')); print(eval(sys.argv[1]))" "$1"; }
check() { local got; got="$(sha256sum "$1" | cut -c1-64)"; [ "$got" = "$2" ] || { echo "STOP: $1 is $got, not $2"; exit 2; }; }
mkdir -p "$PSB/pe" "$PSB/play" "$PSB/enc" "$K10"

# 1. The binary and the bindings, from this checkout's engine (identical to 41eec61's).
if [ ! -x "$REPO/engine/target/release/search" ] || [ ! -f "$PSB/pe/pokerscribe_engine.abi3.so" ]; then
  (cd "$REPO/engine" && cargo build --release --locked -p search --bin search \
     && PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python)
  cp "$REPO/engine/target/release/libpokerscribe_engine.so" "$PSB/pe/pokerscribe_engine.abi3.so"
fi
check "$REPO/engine/target/release/search" "$(want "p['search_sha256']")"
check "$PSB/pe/pokerscribe_engine.abi3.so" "$(want "p['bindings_sha256']")"
python3 -c "import treys" 2>/dev/null || pip install -q treys

# 2. The files: fetched from the encrypted branch, checked, decrypted, checked.
if [ ! -f "$PSB/play/lab_n.bps" ] || [ ! -f "$PSB/play/lab_n.bps.leaf" ] || [ ! -f "$K10/river.abs" ]; then
  [ -n "${S1B_KEY:-}" ] || { echo "STOP: S1B_KEY is not set (ask Manager Fred)"; exit 2; }
  git fetch -q origin s1b-b-lab-n-files
  git ls-tree -r --name-only origin/s1b-b-lab-n-files | grep '^files/' | while read -r f; do
    git cat-file blob "origin/s1b-b-lab-n-files:$f" > "$PSB/enc/$(basename "$f")"
  done
  (cd "$PSB/enc" && git -C "$REPO" show origin/s1b-b-lab-n-files:chunks.sha256 | sha256sum -c --quiet)
  for n in lab_n.bps lab_n.bps.leaf flop.abs turn.abs river.abs; do
    case $n in lab_n*) d="$PSB/play" ;; *) d="$K10" ;; esac
    cat "$PSB/enc/$n.enc."* | openssl enc -d -aes-256-cbc -md sha256 -pass env:S1B_KEY -out "$d/$n" \
      2>/dev/null || { echo "STOP: decrypting $n failed"; exit 2; }
  done
fi
for n in lab_n.bps lab_n.bps.leaf; do check "$PSB/play/$n" "$(want "p['files']['$n']")"; done
for n in flop.abs turn.abs river.abs; do check "$K10/$n" "$(want "p['files']['$n']")"; done

# 3. The preflop leaf tables, by 3(a)'s command (PREREG_PF.md, "Recorded before the pilot").
if [ ! -f "$PSB/play/lab_n.bps.pfleaf" ]; then
  (cd "$PSB/play" && "$REPO/engine/target/release/search" leaf --strategy lab_n.bps --tables "$K10" \
     --start flop --deals 20000 --threads 4 --seed 1301558)
fi
# Checked on its content: the file stores its build's wall time (plan.json, "pfleaf_content").
python3 -c "import sys; sys.path.insert(0, '$HERE'); import run_b; print(run_b.check_pfleaf('$PSB/play/lab_n.bps.pfleaf'))"

# 4. The driver's own check (files, bindings, the comparison's Python sources).
python3 "$HERE/run_b.py" verify --repo "$REPO" --pe "$PSB/pe" --play "$PSB/play" --out "$PSB/out" >/dev/null
echo "setup ok: $PSB/play, $PSB/pe, $K10"

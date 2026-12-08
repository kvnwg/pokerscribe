#!/usr/bin/env bash
# The S_pf trade-off runs on lab_t (PREREG.md, Amendments 1 and 3): everything a runner container
# needs to play its part, from a checkout of claude/s1b-pf-tradeoffs at the repository's root.
# $0. Idempotent: a step that is done is skipped.
#
#   S1B_KEY=<the key from the manager> bash docs/research/runs/s1b/b_lab/pf/tradeoffs/setup_tr.sh
#
# The key decrypts lab_t.bps and the k10 tables from claude/s1b-pf-tradeoffs-files. It is read
# from the environment only: never write it to a file, a log, a commit or the repository. Every
# step checks its sha256s and stops on any difference.
#
# Steps: the search binary and the bindings (built from engine/, the sha256s of the container
# that ran the build check), treys, the encrypted parts (fetched, checked, joined, decrypted),
# then run_tr.py's files step: lab_t.bps and the k10 tables against FILES, and the four leaf
# tables rebuilt on their seeds and checked on their content (LEAF_CONTENT).
set -euo pipefail
REPO="$(pwd)"
HERE="$REPO/docs/research/runs/s1b/b_lab/pf/tradeoffs"
PFT=/root/pft
K10=/root/abstraction/k10
FB=claude/s1b-pf-tradeoffs-files
SEARCH_SHA=0ddf2a6dc64b1a2dd337a4256ad1184f31e096c73d33b45a90b5b6925e94ba5f
PE_SHA=cdcc00e41c5e14087782811bf9a99890fcffde14aa78a55a0c52ad8055c6e50a
export PFT_FILE=lab_t.bps
check() { local got; got="$(sha256sum "$1" | cut -c1-64)"; [ "$got" = "$2" ] || { echo "STOP: $1 is $got, not $2"; exit 2; }; }
[ -f "$HERE/run_tr.py" ] || { echo "STOP: run this from the root of a checkout of claude/s1b-pf-tradeoffs"; exit 2; }
mkdir -p "$PFT/play" "$PFT/pe" "$PFT/enc" "$K10"

# 1. The binary and the bindings.
if [ ! -x "$REPO/engine/target/release/search" ] || [ ! -f "$PFT/pe/pokerscribe_engine.abi3.so" ]; then
  (cd "$REPO/engine" && cargo build --release --locked -p search --bin search \
     && PYO3_BUILD_EXTENSION_MODULE=1 cargo build --release --locked -p py --features python)
  cp "$REPO/engine/target/release/libpokerscribe_engine.so" "$PFT/pe/pokerscribe_engine.abi3.so"
fi
check "$REPO/engine/target/release/search" "$SEARCH_SHA"
check "$PFT/pe/pokerscribe_engine.abi3.so" "$PE_SHA"
python3 -c "import treys" 2>/dev/null || pip install -q treys

# 2. The files: fetched from the encrypted branch, checked, decrypted (checked in step 3).
if [ ! -f "$PFT/play/lab_t.bps" ] || [ ! -f "$K10/flop.abs" ] || [ ! -f "$K10/turn.abs" ] \
   || [ ! -f "$K10/river.abs" ]; then
  [ -n "${S1B_KEY:-}" ] || { echo "STOP: S1B_KEY is not set (ask the manager)"; exit 2; }
  git fetch -q origin "$FB"
  git ls-tree -r --name-only "origin/$FB" | grep '^files/' | while read -r f; do
    git cat-file blob "origin/$FB:$f" > "$PFT/enc/$(basename "$f")"
  done
  (cd "$PFT/enc" && git -C "$REPO" show "origin/$FB:chunks.sha256" | sha256sum -c --quiet)
  for n in lab_t.bps flop.abs turn.abs river.abs; do
    case $n in lab_t*) d="$PFT/play" ;; *) d="$K10" ;; esac
    cat "$PFT/enc/$n.enc."* | openssl enc -d -aes-256-cbc -md sha256 -pass env:S1B_KEY -out "$d/$n" \
      2>/dev/null || { echo "STOP: decrypting $n failed"; exit 2; }
  done
  rm -rf "$PFT/enc"
fi

# 3. run_tr.py's files step: lab_t.bps and the k10 tables against FILES, the leaf tables built
#    (about 12 minutes) and checked on their content.
python3 "$HERE/run_tr.py" files --repo "$REPO" --engine "$REPO/engine/target/release/search" \
  --pe "$PFT/pe" --out "$PFT/out" > "$PFT/files.log"
echo "setup ok: $PFT/play, $PFT/pe, $K10"

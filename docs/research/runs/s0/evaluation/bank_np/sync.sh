#!/bin/bash
# E1b: ../bank/sync.sh for this bank. Copies the bank's results from $BANK_OUT (where run.sh
# writes them while it runs) into results/. Files over 100 kB (LBR6's per-deal rows,
# compare.py's saved tables) are stored compressed with gzip -n, so a file copied twice gives the
# same bytes; analyze.py reads either form. The step still running (the last one in steps.jsonl)
# is left out until it has finished.
set -euo pipefail
W=$(dirname "$(realpath "$0")")
SRC=${BANK_OUT:?set BANK_OUT to the directory run.sh writes to}
DST=$W/results
last=$(tail -n 1 "$SRC/steps.jsonl" | sed 's/.*"step":"\([^"]*\)".*/\1/')
case "$last" in
  e1b-done) running="" ;;
  train-*) running="${last%-*}.jsonl" ;;  # train-N2-16000000 writes train-N2.jsonl
  *) running="$last" ;;
esac
for f in "$SRC"/*; do
  b=$(basename "$f")
  case "$b" in *.tmp) continue ;; esac
  if [ -n "$running" ] && { [ "$b" = "$running" ] || [[ "$b" == "$running".* ]]; }; then continue; fi
  if [ "$(stat -c%s "$f")" -gt 100000 ]; then
    gzip -9nc "$f" > "$DST/$b.gz.tmp" && mv "$DST/$b.gz.tmp" "$DST/$b.gz"
  else
    cp "$f" "$DST/$b"
  fi
done
echo "synced from $SRC (left out: ${running:-nothing})"

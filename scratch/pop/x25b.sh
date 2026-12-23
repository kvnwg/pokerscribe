#!/bin/bash
# AUDIT scratch, $0, never merged. On the 200-group base: the council against its controls (no reading, no memory, no gate), the
# bait jobs, then the attackers. Finished steps are skipped.   bash scratch/pop/x25b.sh      from the repository's root
set -uo pipefail
REPO=$(pwd); X=${X24:-/root/x24bwt}; K=${K200:-/root/abstraction/k200}; OUT=${OUT:-/root/x25out}; D=$X/audit_scratch/x24; P=$X/audit_scratch/x20/pops; RES=$REPO/scratch/pop/results/X25
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
push() { mkdir -p "$RES"; cp "$OUT"/{steps.txt,memory.txt,train-K.jsonl} "$RES/"; for f in controls.jsonl hard.jsonl; do [ -f "$OUT/$f" ] && cp "$OUT/$f" "$RES/"; done
  for f in "$OUT"/{fcpa6,wide-t}-K-*.json "$OUT"/{fcpa6,wide-t}-K-*.txt; do [ -f "$f" ] && cp "$f" "$RES/"; done
  (cd "$REPO" && git add scratch/pop/results/X25 && git commit -q -m "Audit scratch: X25, $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01UoYu8s6uTC4AYMoRpFxQHh" && git push -q -u origin claude/audit-pop-scratch-c) >> "$OUT/push.log" 2>&1 || log "push failed: $1"; }
if [ -f "$OUT/train.done" ]; then B=K-3600; elif [ -f "$OUT/K-900.bps" ]; then B=K-900; else log "NO FILE"; exit 2; fi
log "controls on $B"
(cd "$D" && RUSTFLAGS="-C target-cpu=native" cargo build --release) > "$OUT/build-x24b.log" 2>&1 || { log "BUILD FAILED"; exit 2; }
push "training at 200 groups"
one() { # name table arms secs seed [args]
  local n=$1 t=$2 a=$3 s=$4 d=$5; shift 5; [ -f "$OUT/c-$n.jsonl" ] && return; log "controls $n"
  "$D/target/release/x24" --council yes --bp "$OUT/$B.bps" --tables "$K" --library "$P/small-even.bin,$P/big-even.bin" --netlib "$P/doubles-big-even2.bin" --threads 4 --secs "$s" --session 300 --table "$t" "$@" --arms "$a" --seed "$d" 2>> "$OUT/err.txt" | sed "s|^{|{\"job\": \"$n\", |" > "$OUT/c.tmp" && [ -s "$OUT/c.tmp" ] && mv "$OUT/c.tmp" "$OUT/c-$n.jsonl" || { log "CONTROLS FAILED $n"; return; }
  cat "$OUT/c-$n.jsonl" >> "$OUT/controls.jsonl"; push "controls at $n"
}
one file file GTDRpo 300 9820
one doubles-small doubles GTR,GTRp,GTRu 300 9821 --doubles-file "$P/doubles-small-odd2.bin"
one real-average real-average GTD,GTDp,GTDu 300 9822
one sensible-tag sensible-tag GTDR,GTDRp,GTDRu 240 9823
one stations stations TDR,TDRp,TDRu 240 9824
log "controls done"
if [ ! -f "$OUT/bait.done" ]; then log "bait"; rm -f "$OUT/hard.jsonl" # seeds 9807 and 9808, as in the first list
  bash "$D/hard.sh" "$X" "$OUT/$B.bps" "$K" "$OUT/K-900.bps" "$OUT" 9806 240 "doubles-big:bait=150 real-average:bait=150" && touch "$OUT/bait.done"
  log "bait done"; push "the bait jobs"
fi
bash "$REPO/scratch/pop/x25.sh" attack
push "attackers"
log "x25 done"

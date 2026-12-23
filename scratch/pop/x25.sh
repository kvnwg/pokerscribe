#!/bin/bash
# AUDIT scratch, $0, never merged. Today's tree at 200 card groups by the fast trainer, then the council on it, then two attackers.
#   bash scratch/pop/x25.sh council|attack      (X24: a checkout with audit_scratch/x24; REM: built with vec_lab and lbr6)
set -uo pipefail
STEP=$1; X=${X24:-/root/x24wt}; REM=${REM:-/root/remwt}; BIN=$REM/engine/target/release; K=${K200:-/root/abstraction/k200}; OUT=${OUT:-/root/x25out}
mkdir -p "$OUT" "$K"; R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
base() { if [ -f "$OUT/train.done" ]; then echo K-3600; elif [ -f "$OUT/K-900.bps" ]; then echo K-900; fi; }
if [ "$STEP" = council ]; then
  if [ ! -f "$K/flop.abs" ]; then log "k200 tables"
    [ -x "$BIN/abstraction-build" ] || (cd "$REM/engine" && cargo build --release -p abstraction --bins) > "$OUT/build-abs.log" 2>&1 || { log "BUILD FAILED"; exit 2; }
    "$BIN/abstraction-build" build --out "$K" --buckets 200 > "$OUT/k200.log" 2>&1 || { log "K200 FAILED"; exit 2; }
  fi
  for c in e7ff8e349b9587b6 e8f2df9a3d04e8b8 7e143f5b92504f9b; do grep -q "$c" "$K/build_log.jsonl" || { log "K200 CHECKSUM $c MISSING"; exit 2; }; done
  log "k200 checksums match"
  if [ -z "$(base)" ]; then log "train S at 200 groups"
    sed "s#/root/pop/k10#$K#" /root/x21out/S.json > "$OUT/S200.json"
    "$BIN/examples/vec_lab" train --spec "$OUT/S200.json" --rows "$OUT/rows200.bin" --out "$OUT" --wall 900,3600 --threads 4 --linear 20000,800000 --seed 1 --name K > "$OUT/train-K.jsonl" 2> "$OUT/train-K.err" & p=$!
    n=0; while kill -0 $p 2>/dev/null; do
      rss=$(awk '/VmRSS/ {print $2}' /proc/$p/status 2>/dev/null); rss=${rss:-0}
      [ $((n % 12)) = 0 ] && echo "$(date -u +%FT%TZ) trainer $((rss / 1024)) MB, available $(free -m | awk '/Mem/ {print $7}') MB" >> "$OUT/memory.txt"
      [ "$rss" -gt 13000000 ] && { kill $p; log "MEMORY over 13 GB: trainer stopped"; break; }
      n=$((n + 1)); sleep 10
    done
    wait $p && touch "$OUT/train.done" || log "TRAINER ENDED EARLY"
  fi
  B=$(base); [ -n "$B" ] || { log "NO FILE"; exit 2; }
  if [ ! -f "$OUT/council.done" ]; then log "council on $B"; rm -f "$OUT/hard.jsonl"
    bash "$X/audit_scratch/x24/hard.sh" "$X" "$OUT/$B.bps" "$K" "$OUT/K-900.bps" "$OUT" 9800 240 "doubles-small doubles-big real-average sensible-tag stations file doubles-big:bait=150 real-average:bait=150" && touch "$OUT/council.done"
    log "council done"
  fi
else
  B=$(base); [ -n "$B" ] || { log "NO FILE"; exit 2; }
  one() { [ -f "$OUT/$1-$B.json" ] && return; log "$1 against $B"
    "$BIN/lbr6" --against "blueprint:$OUT/$B.bps?$R" --settings "$1" "${@:4}" --deals "$2" --seed "$3" --players 6 --threads 4 --tables "$K" --by-line on --out "$OUT/$1.tmp" --deal-rows "$OUT/$1-$B.deals.csv" --line-rows "$OUT/$1-$B.lines.csv" > "$OUT/$1-$B.txt" 2>&1 && mv "$OUT/$1.tmp" "$OUT/$1-$B.json" || log "$1 FAILED"; }
  one fcpa6 100000 1316268 --play "blueprint:$OUT/$B.bps?$R"
  one wide-t 3000 1316269
  log "attackers done"
fi

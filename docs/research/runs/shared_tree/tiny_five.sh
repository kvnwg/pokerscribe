#!/bin/bash
# CHOICE.md, the last section: `five` of the quick test, plain and with the free rule `tiny-first`, on the quick test's cards. $0, 4 cores.
#   W=~/shared-lab BIN=/path/release bash tiny_five.sh        BIN: `search` and the example `arms`, built from this branch's engine with claude/people-kind-1's at 2bbcfe5c3
#   python3 -I tiny_five.py $W/tiny-five $W/out-1             the reading
set -uo pipefail
W=${W:?}; BIN=${BIN:?}; T=4; F="$W/files-1"; O="$W/tiny-five"; K="$W/tables/k60"; S=1319041; mkdir -p "$O"
name() { echo "blueprint:$1?tables=$2&read=never-all-in+near-all-in${3:-}&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; LEAN=$(name "$F/lean-1.bps" "$W/tables/k60s"); THIRD=$(name "$F/third-1.bps" "$W/tables/k60s"); FIVE=$(name "$F/five-1.bps" "$K"); TINY=$(name "$F/five-1.bps" "$K" +tiny-first)
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
j="$O/jobs"; : > "$j"
for w in b third lean; do case $w in b) who=$B;; third) who=$THIRD;; lean) who=$LEAN;; esac
  for at in five in; do echo "$O/$at-$w.jsonl --at $at --who $who --deals 1000000 --seed $((S + 6)) --threads $T" >> "$j"; done; done
echo "$O/five-odd.jsonl --at five --who odd:$LEAN --deals 500000 --seed $((S + 6)) --threads $T" >> "$j"
echo "$O/folk.jsonl --at folk --players 1317844 --first 1000 --sessions 10000 --seed $((S + 7)) --threads $T" >> "$j"
for w in formula amateur learned; do echo "$O/$w.jsonl --at $w --players 1316659 --sessions 10000 --seed $((S + 7)) --threads $T" >> "$j"; done
[ -s "$O/learned.jsonl" ] || { "$BIN/examples/arms" --arms "five=$FIVE;tiny-first=$TINY" --jobs "$j" 2> "$O/arms.err" | while read -r w; do log "${w##*/}"; done; [ "${PIPESTATUS[0]}" = 0 ] || { log "FAILED: $(tail -c 300 "$O/arms.err")"; exit 1; }; }
for s in fcpa6 wide-t; do [ -s "$O/$s-tiny-first.csv" ] && continue
  "$BIN/search" lbr6 --against "$TINY" --play "$LEAN" --settings $s --deals "$([ $s = fcpa6 ] && echo 50000 || echo 3000)" --seed $((S + ($([ $s = fcpa6 ] && echo 8 || echo 9)))) --players 6 --threads $T --out "$O/report.json" --deal-rows "$O/rows.csv" > "$O/one.txt" 2>&1 \
    && mv "$O/rows.csv" "$O/$s-tiny-first.csv" && log "$s done" || { log "$s FAILED: $(tail -c 300 "$O/one.txt")"; exit 1; }
done
log "finished"

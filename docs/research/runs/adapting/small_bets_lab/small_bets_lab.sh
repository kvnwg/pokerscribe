#!/bin/bash
# What do the two free rules for small bets (reading word small-bets) cost elsewhere: among strangers, at weak tables, against attackers? $0, 4 cores, about 35 minutes.
# RULE, written on 26 December 2026 before any hand (small-bets minus the plain reading, same file, same cards, both machines with today's tree together): it costs nothing if
#   1. the mean of the six tables with strangers isn't 2.5 errors below zero, and less 2 errors it is above -0.25 bb/100;
#   2. the mean of the four weak kinds isn't 2.5 errors below zero, and less 2 errors it is above -0.5; and no single table is 2.5 errors below zero;
#   3. neither attacker wins more by 2 errors.
# The machine with the bigger tree is told beside it. Needs: FILE CARDS (the bot), STRANGERS (folder with lean-1.bps and third-1.bps), SCARDS (their card tables), BDIR (outside bot), SEED.
set -uo pipefail
ROOT=$(git rev-parse --show-toplevel); X=$HOME/small-bets; O=$X/rows; mkdir -p "$O" "$X/src"; export CARGO_TARGET_DIR=$X/target; BIN=$X/target/release; AT=c57637a0b; T=4
if [ ! -s "$X/built" ]; then
  { git -C "$ROOT" fetch -q origin claude/people-kind-1 && git -C "$ROOT" archive $AT engine data docs/research/runs/exam/outside docs/research/runs/council | tar x -C "$X/src" \
    && cd "$X/src/engine" && cargo build --release -p search --bin search && cargo build --release -p folk --example arms; } > "$X/build.txt" 2>&1 || { tail -5 "$X/build.txt"; exit 1; }
  cd "$ROOT" && date -u > "$X/built"
fi
P="read=never-all-in+near-all-in"
name() { echo "blueprint:$1?tables=$2&$3&map=1"; }   # file, card tables, reading
LEAN=$(name "$STRANGERS/lean-1.bps" "$SCARDS" "$P"); THIRD=$(name "$STRANGERS/third-1.bps" "$SCARDS" "$P"); B="plcp:$BDIR/B-small.plcp?tables=$BDIR/buckets-200"
j="$X/jobs"; : > "$j"
for w in b third lean; do
  case $w in b) who=$B ;; third) who=$THIRD ;; lean) who=$LEAN ;; esac
  for at in five in; do echo "$O/$at-$w.jsonl --at $at --who $who --deals 1000000 --seed $SEED --threads $T" >> "$j"; done
done
echo "$O/five-odd.jsonl --at five --who odd:$LEAN --deals 500000 --seed $SEED --threads $T" >> "$j"
echo "$O/folk.jsonl --at folk --players 1317844 --first 1000 --sessions 10000 --seed $((SEED + 1)) --threads $T" >> "$j"
for w in formula amateur learned; do echo "$O/$w.jsonl --at $w --players 1316659 --sessions 10000 --seed $((SEED + 1)) --threads $T" >> "$j"; done
date -u +"%T tables"
"$BIN/examples/arms" --arms "plain=$(name "$FILE" "$CARDS" "$P");small=$(name "$FILE" "$CARDS" "$P+small-bets")" --jobs "$j" > "$X/arms.txt" 2>&1 || { tail -5 "$X/arms.txt"; exit 1; }
for a in plain small; do
  r=$P; [ $a = plain ] || r="$P+small-bets"
  for s in fcpa6 wide-t; do
    f="$O/$s-$a.csv"; [ -s "$f" ] && continue; n=50000; c=$((SEED + 2)); [ $s = fcpa6 ] || { n=3000; c=$((SEED + 3)); }
    date -u +"%T $s $a"
    "$BIN/search" lbr6 --against "$(name "$FILE" "$CARDS" "$r")" --play "$LEAN" --settings $s --deals $n --seed $c --players 6 --threads $T --out "$X/report.json" --deal-rows "$X/one.csv" > "$X/one.txt" 2>&1 \
      && mv "$X/one.csv" "$f" || { tail -5 "$X/one.txt"; exit 1; }
  done
done
date -u +"%T done, the rows are in $O"

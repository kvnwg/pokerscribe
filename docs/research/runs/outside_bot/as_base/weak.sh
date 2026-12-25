#!/bin/bash
# The outside bot in the version's seat at the exam's three kinds of weak tables (../AS_BASE.md, part 1).
#   weak.sh DIR PORTS OUT [SESSIONS] [SEEDS] [PART]
# DIR and PORTS: its folder and servers (../README.md, "Steps"), PORTS as 8391 or 8391-8394. SESSIONS: a kind and
# seed (6000). SEEDS: "1316710 1316711", the exam's; only a tuning seed for trying. The streams 4, 5 and 6 are the
# exam's own, so players and cards are too. It plays in parts of PART sessions, every kind and seed in turn, so a
# stop at any time leaves them equally long. A finished part is skipped: the same command goes on.
set -eu; dir=$1; ports=$2; out=$3; sessions=${4:-6000}; seeds=${5:-1316710 1316711}; part=${6:-250}
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); mkdir -p "$out"
for ((first = 0; first < sessions; first += part)); do
  for seed in $seeds; do
    for table in formula:4 amateur:5 learned:6; do
      kind=${table%:*}; name=$out/weak-$seed-$kind-$first
      [ -s "$name.json" ] && continue
      "$here/../offline.sh" "$dir" "${EXAM:-$root/engine/target/release/exam}" play --seed "$seed" --stream "${table#*:}" \
        --table "$kind" --arms "outside:127.0.0.1:$ports" --sessions "$part" --first "$first" --keep "$part" \
        --threads "${THREADS:-8}" > "$name.tmp"
      mv "$name.tmp" "$name.json"; echo "$(date -u +%H:%M) $seed $kind $first"
    done
  done
done

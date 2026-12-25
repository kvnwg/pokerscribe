#!/bin/bash
# Trains the players with a wrong goal (goals.py), one after another. $0, four cores, about a minute each. What is there already isn't done again.
#   bash train.sh TABLES PROGRAMS OUT [ROUNDS [NAME-START]]     TABLES: the folder of the ten card groups (abstraction-build build --buckets 10 --seed 1)
set -uo pipefail
T=$(cd "${1:?}" && pwd); B=${2:?}; O=${3:?}; R=${4:-}; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$O"; ln -sfn "$T" "$O/tables"
for n in $(python3 "$H/goals.py" list | cut -d' ' -f1 | grep "^${5:-}"); do
  [ -s "$O/$n.bps" ] && continue
  rm -rf "$O/work"; mkdir "$O/work"; python3 "$H/goals.py" spec "$n" "$T" "${THREADS:-4}" $R > "$O/$n.json"
  "$B/blueprint" train --spec "$O/$n.json" --dir "$O/work/run" --until "$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['training']['linear'][0] * 125)" "$O/$n.json")" > "$O/work/log.txt" 2>&1 \
    && mv "$O"/work/run/strategy-*.bps "$O/$n.bps" && tail -1 "$O/work/log.txt" > "$O/$n.log" || { echo "$(date -u +%T) $n FAILED: $(tail -1 "$O/work/log.txt")"; exit 1; }
  echo "$(date -u +%T) $n"
done
rm -rf "$O/work"

#!/bin/bash
# outputs.sh VARIANT: fixed-seed outputs of one build (binaries in $TGT/VARIANT/release)
# into $OUT/VARIANT, with the fields that are times left out.
set -euo pipefail
V=$1
. "$(dirname "$0")/common.sh"
B=$TGT/$V/release
O=$OUT/$V; W=$WORK/$V
rm -rf "$O" "$W/results"; mkdir -p "$O" "$W/results"
strip_json() {  # drop keys that are times, dates, speeds or memory
  python3 - "$@" <<'EOF'
import json, re, sys
TIMING = re.compile(r"(elapsed|seconds|_ms|_s$|per_s|per_second|hands_per|speed|created|time|memory|_mb$|_gb$|rss|peak|load|date|threads$)")
def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if not TIMING.search(k)}
    if isinstance(x, list):
        return [strip(v) for v in x]
    return x
for path in sys.argv[1:]:
    text = open(path).read()
    try:  # one JSON document (the arena's report), or one a line (a RESULT file)
        docs = [json.loads(text)]
    except json.JSONDecodeError:
        docs = [json.loads(line) for line in text.splitlines() if line.strip()]
    with open(path + ".stripped", "w") as f:
        for d in docs:
            f.write(json.dumps(strip(d), sort_keys=True) + "\n")
EOF
}

# 1. subgame: bit-level fingerprints of the 40 answer-key spots and the timing spots
# (the time column, ms_median, is left out of what is kept)
"$B/examples/fingerprint" --threads 4 "$REPO"/data/answer_keys/spots/*.json > "$W/subgame_fingerprint.tsv"
"$B/examples/fingerprint" --threads 4 --target 2 "$SPOTS"/turn_s5.json "$SPOTS"/turn_s6.json "$SPOTS"/river_s1*.json > "$W/timing_fingerprint.tsv"
cut -f1,2,3,5 "$W/subgame_fingerprint.tsv" > "$O/subgame_fingerprint.tsv"
cut -f1,2,3,5 "$W/timing_fingerprint.tsv" > "$O/timing_fingerprint.tsv"
# 2. subgame-solve RESULT files, timing stripped (large: kept in $W, their sha256 in $O)
for f in "$REPO"/data/answer_keys/spots/*.json; do
  id=$(basename "$f" .json)
  "$B/subgame-solve" "$f" --threads 4 --out "$W/results/$id.jsonl" 2>/dev/null
  strip_json "$W/results/$id.jsonl"
  rm "$W/results/$id.jsonl"
done
(cd "$W/results" && sha256sum *.stripped) > "$O/results.sha256"
# 3. arena: built-in bots, fixed seed, JSON report
for m in "tag,tag-loose" "tag,random" "tag,raise" ; do
  n=${m/,/-}
  "$B/arena" --agents "$m" --deals 20000 --seed 11 --threads 4 --out "$O/arena-$n.json" > /dev/null
  strip_json "$O/arena-$n.json"; rm "$O/arena-$n.json"
done
"$B/arena" --agents tag-loose,tag --players 6 --deals 5000 --seed 12 --threads 4 --out "$O/arena-6max.json" > /dev/null
strip_json "$O/arena-6max.json"; rm "$O/arena-6max.json"
echo "outputs of $V in $O"

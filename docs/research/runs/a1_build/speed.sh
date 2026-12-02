#!/bin/bash
# speed.sh VARIANT ROUND: one round of the speed benches for one build.
# Appends JSON lines to $OUT/speed.jsonl.
set -euo pipefail
V=$1; R=$2
. "$(dirname "$0")/common.sh"
B=$TGT/$V/release
W=$WORK/$V/speed; mkdir -p "$W" "$OUT"
SPEED=$OUT/speed.jsonl
emit() { python3 -c "import json,sys; print(json.dumps(dict(variant='$V', round=$R, bench=sys.argv[1], **json.loads(sys.argv[2]))))" "$1" "$2" >> "$SPEED"; }
cat > "$W/bench_spec.json" <<EOF
{"stack_bb": 200, "menu": "rich", "abstraction": "$ABS200",
 "training": {"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0,
              "linear": [200000, 20000000], "pruning": null}}
EOF

# 1. subgame: the 40 answer-key spots at 0.2% on 4 threads, median of 3 solves each
"$B/examples/fingerprint" --threads 4 --repeats 3 "$REPO"/data/answer_keys/spots/*.json > "$W/fp-$V-$R.tsv"
emit subgame_keys "$(python3 - "$W/fp-$V-$R.tsv" <<'EOF'
import csv, json, sys
rows = [r for r in csv.DictReader(open(sys.argv[1]), delimiter='\t') if r['spot'] != 'all']
river = sum(float(r['ms_median']) for r in rows if r['spot'].startswith('r'))
turn = sum(float(r['ms_median']) for r in rows if r['spot'].startswith('t'))
print(json.dumps({"river_ms_total": river, "turn_ms_total": turn}))
EOF
)"
# 2. subgame: the timing spots (search-like 200bb turn and river), the search's targets.
# The spots all have the same id, so each line is named after its file.
TURNS=("$SPOTS"/turn_s1.json "$SPOTS"/turn_s2p.json "$SPOTS"/turn_s4.json "$SPOTS"/turn_s5.json)
RIVERS=("$SPOTS"/river_s11.json "$SPOTS"/river_s12.json "$SPOTS"/river_s13.json)
"$B/examples/fingerprint" --threads 4 --repeats 1 --target 2 "${TURNS[@]}" > "$W/tt-$V-$R.tsv"
"$B/examples/fingerprint" --threads 4 --repeats 3 --target 0.5 "${RIVERS[@]}" > "$W/tr-$V-$R.tsv"
emit subgame_timing "$(python3 - "$W/tt-$V-$R.tsv" "${TURNS[@]}" -- "$W/tr-$V-$R.tsv" "${RIVERS[@]}" <<'EOF'
import csv, json, os, sys
out = {}
args = " ".join(sys.argv[1:]).split(" -- ")
for group in args:
    tsv, *files = group.split()
    rows = [r for r in csv.DictReader(open(tsv), delimiter='\t') if r['spot'] != 'all']
    assert len(rows) == len(files), (tsv, len(rows), files)
    for r, f in zip(rows, files):
        out[os.path.basename(f)[:-5] + '_ms'] = float(r['ms_median'])
print(json.dumps(out))
EOF
)"
# 3. blueprint training speed (bench), 1 and 4 threads
"$B/blueprint" bench --spec "$W/bench_spec.json" --seconds 20 --warmup 10 --threads 1,4 2>/dev/null > "$W/bp-$V-$R.json"
emit blueprint "$(python3 - "$W/bp-$V-$R.json" <<'EOF'
import json, sys
out = {}
for line in open(sys.argv[1]):
    line = line.strip()
    if not line: continue
    d = json.loads(line)
    for r in d.get('results', [d]):
        if 'iterations_per_second' in r:
            out['it_per_s_%dt' % r['threads']] = r['iterations_per_second']
print(json.dumps(out))
EOF
)"
# 4. arena: bots, 4 threads, with AIVAT and without
# (20 times the deals without AIVAT, which is that much faster: each run takes 2 to 3 s)
for extra in "" "--no-aivat"; do
  deals=200000; [ -n "$extra" ] && deals=4000000
  "$B/arena" --agents tag,tag-loose --deals $deals --seed 3 --threads 4 $extra --out "$W/ar.json" > /dev/null
  emit "arena${extra}" "$(python3 -c "import json; d=json.load(open('$W/ar.json')); print(json.dumps({'hands_per_second': d['timing']['hands_per_second']}))")"
done
# 5. search bench on the 20bb blueprint (base build's leaf tables)
"$B/search" bench --strategy "$WORK/base/search/s.bps" --hands 60 --seed 7104 --threads 4 --leaf-choice both --out "$W/sb.json" > /dev/null 2>&1
emit search_bench "$(python3 - "$W/sb.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
out = {"seconds": d["seconds"]}
for st in ("flop", "turn", "river"):
    out[st + "_solve_ms_p50"] = d[st]["solve_ms_p50"]
    out[st + "_solve_ms_p95"] = d[st]["solve_ms_p95"]
print(json.dumps(out))
EOF
)"
echo "round $R of $V done"

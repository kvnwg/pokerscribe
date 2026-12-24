#!/bin/bash
# The files of the free check, option A (README.md has the table). $0, 4 cores, 16 GB, about 6 hours; a file that is there is skipped.
#   bash train.sh LAB K10      LAB: a folder for everything. K10: the card tables with 10 groups.
set -uo pipefail
L=$1; K=$2; B=${BIN:-$(cd "$(dirname "$0")/../../../../.." && pwd)/engine/target/release}; SECS=${SECS:-4800}
mkdir -p "$L" && cd "$L" || exit 1
spec() { # name, tree, seed, threads, iterations, share of them with discounts, iterations of an early file
  python3 -I - "$@" "$K" <<'P'
import json, sys
name, menu, seed, threads, n, share, early, k = sys.argv[1:]; limps = {"limp": "merged"} if name in ("M", "tryM") or menu == "six-mwi" else {}
n, early = int(n), int(early); every = max(1, round(n * float(share) / 40))
json.dump({"spec": {"players": 6, "stack_bb": 100, "menu": menu, "abstraction": k, **limps,
                    "training": {"seed": int(seed), "threads": int(threads), "compact_scale": 100.0, "regret_floor": -3100000.0,
                                 "linear": [every, 40 * every], "dense": {}}},
           "every_minutes": 100000.0, "report_minutes": 5.0, "until": n, "stage_prefix": name, "streamed_export": True,
           "strategies": {"at": [early]}}, open(name + ".json", "w"), indent=1)
P
}
train() { # name: the file at the end becomes NAME.bps, an early one NAME-early.bps
  [ -s "$1.bps" ] && return 0
  mkdir -p "run-$1"; "$B/blueprint" --config "$1.json" --checkpoint-dir "run-$1" > "$1.out" 2> "$1.err" || { echo "$1 FAILED" >> failed.txt; return 1; }
  python3 -I - "$1" <<'P'
import json, os, sys
n = sys.argv[1]; c = json.load(open(n + ".json"))
for at, to in [(x, n + "-early.bps") for x in c["strategies"]["at"]] + [(c["until"], n + ".bps")]: os.replace(f"run-{n}/{n}-{at}.bps", to)
P
  cp "run-$1/log.jsonl" "$1.log.jsonl"; rm -rf "run-$1"; }
speed() { python3 -I -c 'import json, sys
r = [json.loads(x) for x in open(sys.argv[1] + ".out") if x.startswith("{")]; print(round([x["iterations_per_second"] for x in r if x.get("iterations_per_second")][-1]))' "$1"; }

if [ ! -s lengths ]; then # three minutes of each at the same time, thrown away, to know how many hands 80 minutes are
  for x in "tryS six-lean" "tryMWI six-mwi" "tryM six-lean" "tryX six-mwi"; do spec $x 1317220 2 100000000000 0.001 50000000000; done
  for n in tryS tryMWI tryM tryX; do [ $n = tryM ] && wait; sed -i 's/"report_minutes": 5.0/"report_minutes": 1.0/' $n.json; mkdir -p run-$n; timeout -s KILL 185 "$B/blueprint" --config $n.json --checkpoint-dir run-$n > $n.out 2> $n.err & done; wait
  echo "$(( $(speed tryS) * SECS )) $(( $(speed tryMWI) * SECS )) $(( $(speed tryM) * SECS ))" > lengths; rm -rf run-try*
fi
read -r NS NM NL < lengths
spec S six-lean 1317226 2 "$NS" 0.08 $((NS / 4)); spec MWI six-mwi 1317227 2 "$NM" 0.08 $((NM / 2))
train S & train MWI & wait
echo "S and MWI are there" >> done.txt
[ "${ONLY:-}" = pair ] && exit 0
spec M six-lean 1317252 2 "$NL" 0.08 $((NL / 2)); spec MWI2 six-mwi 1317229 2 "$NM" 0.08 $((NM / 2))
spec LONG six-mwi 1317228 2 "$NM" 0.27 $((NM / 2)); spec LONG2 six-mwi 1317246 2 "$NM" 0.27 $((NM / 2))
train M & train MWI2 & wait
train LONG; train LONG2 # in turn: two of the bigger tree need 15 GB, more than a 16 GB machine has free
echo "all there" >> done.txt

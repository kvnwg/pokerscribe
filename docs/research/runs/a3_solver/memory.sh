#!/bin/bash
# memory.sh: the peak memory (the whole process's maximum resident set) of one solve, f64
# against f32 storage, DCFR. Writes results/memory.tsv. Same inputs as measure.sh.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=${REPO:-$(cd "$HERE/../../../.." && pwd)}
A3=${A3:?the A3 build release directory}
SPOTS=${SPOTS:?the timing spots}
O=${OUT:-$HERE/results}; mkdir -p "$O"
M=$A3/examples/methods
peak() {  # peak MB of the command
  python3 -c '
import resource, subprocess, sys
subprocess.run(sys.argv[1:], stdout=subprocess.DEVNULL, check=True)
print(round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024))' "$@"
}
printf 'round\tspot\tprecision\tpeak_mb\n' > "$O/memory.tsv"
for round in 1 2; do
  for p in f64 f32; do
    for spot in turn_s1 turn_s2p; do
      printf '%s\t%s\t%s\t%s\n' $round $spot $p "$(peak "$M" --methods dcfr --precision $p --threads 4 --repeats 1 --target 2 --max-iterations 300 "$SPOTS/$spot.json")" >> "$O/memory.tsv"
    done
    printf '%s\t%s\t%s\t%s\n' $round t10 $p "$(peak "$M" --methods dcfr --precision $p --threads 4 --repeats 1 "$REPO/data/answer_keys/spots/t10.json")" >> "$O/memory.tsv"
  done
done
cat "$O/memory.tsv"

# Settings shared by the A1 scripts (sourced, not run). Override any of them from the shell.
#   TGT    the cargo target directories, one per build: $TGT/base, $TGT/lto, $TGT/ltonat
#   WORK   large outputs (RESULT files, blueprint runs, leaf tables): not kept
#   OUT    the small outputs that are compared and kept (default: results/ next to this file)
#   SPOTS  the timing spots made by spots.sh
#   ABS10  10-bucket tables (abstraction-build build --buckets 10), made by the base build
#   ABS200 200-bucket tables, for the blueprint speed bench
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$HERE/../../../.." && pwd)
TGT=${TGT:-$HOME/a1/target}
WORK=${WORK:-$HOME/a1/work}
OUT=${OUT:-$HERE/results}
SPOTS=${SPOTS:-$HOME/a1/spots}
ABS10=${ABS10:-$HOME/a1/abs-k10}
ABS200=${ABS200:-$HOME/a1/abs-k200}

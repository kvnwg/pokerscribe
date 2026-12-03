#!/usr/bin/env bash
# Stage S3's sessions (PREREG.md): one capture_diag run per seed, the deal seed and the camera rig
# seed the same, every arm of every profile on the very same pictures. Resumable: a session with
# a report is skipped. $0 on a cloud container.
#
#   run_sessions.sh FIRST COUNT HANDS PER_SESSION OUT [PARALLEL]
#
# Seeds FIRST to FIRST + COUNT - 1 (check them first: python tools/seeds.py check FIRST LAST
# --use capture-s3-pilot or capture-s3-measure). Layouts rotate: the session with seed FIRST + i
# gets PER_SESSION of demo_table's 12 layouts, numbers (i + 12 / PER_SESSION * j) mod 12, so
# every 12 / PER_SESSION consecutive sessions cover all 12 once. HANDS hands per layout.
set -euo pipefail
FIRST=$1; COUNT=$2; HANDS=$3; PER=$4; OUT=$5; PAR=${6:-2}
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd)
CHANNELS="camera:phone-nominal:raw,camera:phone-nominal:geom,camera:phone-nominal:tone,camera:phone-nominal"
CHANNELS="$CHANNELS,camera:phone-hard:raw,camera:phone-hard:geom,camera:phone-hard:tone,camera:phone-hard"
CHANNELS="$CHANNELS,camera:bad:tone,camera:bad"
LAYOUTS=$(cd "$ROOT" && python -c "from app.tests.demo_table import layouts; print(' '.join(layouts()))")
read -r -a ALL <<< "$LAYOUTS"
[ "${#ALL[@]}" -eq 12 ] || { echo "expected 12 layouts, got ${#ALL[@]}" >&2; exit 1; }
STEP=$((12 / PER))
mkdir -p "$OUT"
for i in $(seq 0 $((COUNT - 1))); do
  pick=()
  for j in $(seq 0 $((PER - 1))); do pick+=("${ALL[$(((i + STEP * j) % 12))]}"); done
  echo "$((FIRST + i)) $(IFS=,; echo "${pick[*]}")"
done > "$OUT/sessions.txt"
xargs -P "$PAR" -L 1 bash -c '
  s=$0; lays=$1; d="'"$OUT"'/session_$s"
  [ -f "$d/report.md" ] && exit 0
  rm -rf "$d"
  cd "'"$ROOT"'" && python tools/capture_diag.py --channels "'"$CHANNELS"'" --layouts "$lays" \
    --hands "'"$HANDS"'" --seed "$s" --camera-seed "$s" --stability 0 --ocr rapidocr --out "$d" \
    > "'"$OUT"'/session_$s.log" 2>&1 || echo "session $s failed" >&2
  rm -rf "$d/examples"  # the report'"'"'s example pictures: not used here, 260 MB a session' < "$OUT/sessions.txt"

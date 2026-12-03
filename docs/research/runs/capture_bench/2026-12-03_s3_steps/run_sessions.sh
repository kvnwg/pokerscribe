#!/usr/bin/env bash
# Stage S3's sessions (PREREG.md): one capture_diag run per seed, the deal seed and the camera rig
# seed the same, every arm of every profile on the very same pictures. Resumable: a session with
# a report is skipped. $0 on a cloud container.
#
#   run_sessions.sh FIRST COUNT HANDS LAYOUTS OUT [PARALLEL]
#
# FIRST, COUNT: the seeds FIRST to FIRST + COUNT - 1 (check them against the allocation first:
# python tools/seeds.py check FIRST LAST --use capture-s3-pilot or capture-s3-measure).
set -euo pipefail
FIRST=$1; COUNT=$2; HANDS=$3; LAYOUTS=$4; OUT=$5; PAR=${6:-2}
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd)
CHANNELS="camera:phone-nominal:raw,camera:phone-nominal:geom,camera:phone-nominal:tone,camera:phone-nominal"
CHANNELS="$CHANNELS,camera:phone-hard:raw,camera:phone-hard:geom,camera:phone-hard:tone,camera:phone-hard"
CHANNELS="$CHANNELS,camera:bad:tone,camera:bad"
mkdir -p "$OUT"
seq "$FIRST" $((FIRST + COUNT - 1)) | xargs -P "$PAR" -I{} bash -c '
  s={}; d="'"$OUT"'/session_$s"
  [ -f "$d/report.md" ] && exit 0
  rm -rf "$d"
  cd "'"$ROOT"'" && python tools/capture_diag.py --channels "'"$CHANNELS"'" --layouts "'"$LAYOUTS"'" \
    --hands "'"$HANDS"'" --seed "$s" --camera-seed "$s" --stability 0 --ocr rapidocr --out "$d" \
    > "'"$OUT"'/session_$s.log" 2>&1 || echo "session $s failed" >&2'

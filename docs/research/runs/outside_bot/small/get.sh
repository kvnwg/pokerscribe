#!/bin/bash
# Makes the small file of the outside bot's B (../SMALL.md) straight from the download. The 28.3 GB never lie on the disk.
#   bash get.sh FOLDER [THREADS]        writes B-small.plcp, the card groups and the licence into FOLDER
# Needs 11 GB of free memory, 5 GB of disk and two downloads of 28.3 GB. A cut connection only repeats its last 256 MB.
# bash get.sh stream    prints the bot's file, for the converter
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../../.." && pwd)
PAGE=${PAGE:-https://huggingface.co/markokraemer/sharingan-1/resolve/7cc90baa6c4350692668dd70e29601d5590a0d71}
CODE=https://raw.githubusercontent.com/markokraemer/poker-sharingan/6a11d9b4e44e4819ed5eacb53552118ed1374f1b
PARTS=${PARTS:-B-local-2e10.plcp.part-00:26843545600 B-local-2e10.plcp.part-01:1451514478}
SMALL=5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03
GROUPS_SUM=72c46597e63c6a245037d65989e72e8d03e76078aa758f149a9b2c61694227bc
sum() { if command -v sha256sum > /dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
get() { curl -sSfL --retry 20 --retry-all-errors --speed-limit 10000 --speed-time 60 "$@"; }

if [ "$1" = stream ]; then
  piece=$(mktemp); trap 'rm -f "$piece"' EXIT; step=268435456
  for part in $PARTS; do
    name=${part%:*}; size=${part#*:}
    for ((at = 0; at < size; at += step)); do
      end=$((at + step < size ? at + step : size)); have=0
      for try in 1 2 3 4 5 6 7 8 9 10; do
        get -r "$at-$((end - 1))" -o "$piece" "$PAGE/$name" || { sleep 60; continue; }
        have=$(wc -c < "$piece"); [ "$have" -eq $((end - at)) ] && break
      done
      [ "$have" -eq $((end - at)) ] || { echo "the download of $name stopped at $at" >&2; exit 1; }
      cat "$piece"
    done
  done
  exit
fi

to=$(mkdir -p "$1" && cd "$1" && pwd); threads=${2:-$(getconf _NPROCESSORS_ONLN)}
if ! [ -f "$to/buckets-200/meta.txt" ]; then
  get -o "$to/buckets-200.tar" "${GROUPS_PAGE:-$PAGE}/buckets-200.tar"
  [ "$(sum "$to/buckets-200.tar")" = $GROUPS_SUM ] || { echo "the card groups came out wrong" >&2; exit 1; }
  tar xf "$to/buckets-200.tar" -C "$to"; rm "$to/buckets-200.tar"
fi
get -o "$to/LICENSE" "$CODE/LICENSE"; get -o "$to/NOTICE" "$CODE/NOTICE"; cp "$HERE/CHANGED.txt" "$to/"
BIN=${BIN:-$ROOT/engine/target/release}
[ -x "$BIN/outside-small" ] || (cd "$ROOT/engine" && cargo build --release -p outside)
export PAGE PARTS
[ -s "$to/B-small.plcp" ] || "$BIN/outside-small" make "|bash '$HERE/get.sh' stream" "$to/B-small.plcp" "$to/buckets-200" "$threads"
[ "$(sum "$to/B-small.plcp")" = $SMALL ] || { echo "B-small.plcp isn't the file it should be: delete it and start again" >&2; exit 1; }
echo "B-small.plcp is right. Its name in our programs: plcp:$to/B-small.plcp?tables=$to/buckets-200"

#!/bin/bash
# With the real files, before anything is paid for: the yardstick's old digits, and the seconds a hand of every row. $0, practice seeds only, never who won.
#   bash measure.sh BIG.bps BIG_CARDS FOUR.bps FOUR_CARDS [OUTSIDE_BOT]
# BIG: big-tree's small form (sha256 05a2ae68...) and k200. FOUR: four-flopturn's small form (8fe20b00...) and k200-flopturn. OUTSIDE_BOT: its full name (plcp:FILE?tables=DIR);
# without it the row `outside` isn't measured. OUT= the folder (~/yardstick-measure), T= cores, COUNT= numbers a row (16), HANDS= hands in each (20).
# The page to push is OUT/page.txt. The same command goes on after a stop.
set -uo pipefail
[ $# -ge 4 ] || { sed -n 2,6p "$0"; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd); export OUT=${OUT:-$HOME/yardstick-measure} T=${T:-$(nproc)} COUNT=${COUNT:-16} HANDS=${HANDS:-20} NAMES
NAMES=$OUT/names; mkdir -p "$NAMES" "$OUT/practice"
for x in "$1" "$2" "$3" "$4"; do [ -e "$x" ] || { echo "$x isn't there"; exit 2; }; done
ln -sfn "$(readlink -f "$1")" "$NAMES/big-tree-small.bps"; ln -sfn "$(readlink -f "$2")" "$NAMES/big-tree-small.cards"
ln -sfn "$(readlink -f "$3")" "$NAMES/four-flopturn.bps"; ln -sfn "$(readlink -f "$4")" "$NAMES/four-flopturn.cards"
bash "$HERE/again.sh" build || exit 1
bash "$HERE/again.sh" check; good=$?
[ -z "${5:-}" ] || BOT=$5 PRACTICE=1 bash "$HERE/again.sh" play outside-files outside || good=1
{ echo "# With the real files, $(date -u +%FT%H:%MZ), $T cores"; sha256sum "$(readlink -f "$1")" "$(readlink -f "$3")" | cut -c1-16
  cat "$OUT/practice/old.txt" 2>/dev/null; python3 "$HERE/read.py" --practice "$OUT"; python3 "$HERE/read.py" --minutes "$OUT"; } > "$OUT/page.txt"
cat "$OUT/page.txt"; exit $good

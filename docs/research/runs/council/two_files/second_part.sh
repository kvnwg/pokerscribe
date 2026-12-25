#!/bin/bash
# The second part of the second lab (SECOND_LAB.md here): the switch between two files, on this machine's own pair, with that session's script and rule. $0, 4 cores.
#   M=2 bash docs/research/runs/council/two_files/second_part.sh prepare         what needs no candidate: attackers at the switch, and its files' prices. 2 to 2 hours and a half, for a second file about an hour more
#   M=2 bash docs/research/runs/council/two_files/second_part.sh play T V        the tables, once the page names who goes on (T, V or both). Never before that: `gut` opens here
# It needs second_lab.sh finished here ($LAB/two, with its attackers), and nothing else running. The same command goes on after a stop.
# The switch, its script (two_files.sh) and its reader come from one commit of claude/better-reading-1, SWITCH below. The only change is second_part/strangers.patch.
# The rows go to the branch claude/next-tree-lines-$M, folder lines/$M. NOPUSH=1 keeps them here. PRACTICE=1: practice cards, short, never counted.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; LAB=${LAB:-$HOME/next-tree-lab}; W=${W:-$LAB/two}
case $M in 1) MINE=gr20;; 2) MINE=td20;; 3) MINE=gr40;; 4) MINE=gr10;; 5) MINE=gr10;; *) echo "M is 1 to 5"; exit 1;; esac
FILES=${FILES:-$MINE}     # or a machine's second file, or both: FILES="td10 td20"
SWITCH=${SWITCH:-7fd788bde}; MWI=${MWI:-$LAB/files/mwi-2.bps}; K60=${K60:-$LAB/tables/k60}
export OUT="${OUT:-$W/switch${PRACTICE:+-practice}}"; mkdir -p "$OUT/attacks"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}${PRACTICE:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$OUT/steps.txt" "$D/lines/$M/switch-steps.txt" && cp "$OUT"/code/docs/research/runs/council/two_files/rows-2*-M"$M".tar.gz "$D/lines/$M/"
  (cd "$ROOT" && git add "$D/lines/$M" && { git diff --cached --quiet || git commit -qm "Two files, the second part, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$OUT/push.log" || log "push failed, the rows are kept"
}
no() { log "$*"; exit 1; }
if pgrep -f 'second_lab\.sh|longer\.sh|next_tree/run\.sh|two_files\.sh|examples/(practise|arms) |release/search lbr6' > /dev/null; then no "another part of the lab still runs here"; fi
for f in "$MWI" "$K60/done"; do [ -s "$f" ] || no "missing: $f"; done
for x in $FILES; do for f in "$W/files/$x-time.bps" "$W/out/trap6-$x.csv"; do [ -s "$f" ] || no "missing: $f"; done; done
S="$OUT/code/docs/research/runs/council/two_files"
if [ ! -s "$OUT/code-$SWITCH" ]; then
  git -C "$ROOT" cat-file -e "$SWITCH^{commit}" 2> /dev/null || git -C "$ROOT" fetch -q origin claude/better-reading-1 || no "the switch's commit can't be fetched"
  mkdir -p "$OUT/code" && git -C "$ROOT" archive "$SWITCH" engine data docs/research/runs/council docs/research/runs/exam/outside | tar x -C "$OUT/code" && (cd "$OUT/code" && patch -p1 < "$D/second_part/strangers.patch") > "$OUT/patch.txt" 2>&1 || no "the switch's code: $(tail -2 "$OUT/patch.txt")"
  date -u > "$OUT/code-$SWITCH"
fi
# What the first part has played already goes to the places where that script looks for it.
for w in fcpa6 off6 trap6; do for x in mwi $FILES; do ln -sf "$W/out/$w-$x.csv" "$OUT/attacks/$w-$x-time.csv"; done; done
R="$OUT/rows/2${GATE:-}"; mkdir -p "$R"
[ "$M" = 5 ] || python3 -I "$D/second_part/alone.py" "$W/out" $FILES > "$R/alone.txt" || no "what $FILES lose alone among strangers can't be read"
export READING=2 LAB BASE="$MWI" BASE_NAME=mwi TABLES="$K60" PRACTISED="$W/files/%-time.bps" ATTACKS="$OUT/attacks" ME="M$M" FILES STRANGERS=
READ="read=never-all-in+near-all-in&map=1"
[ "$M" = 5 ] || STRANGERS="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200;$LAB/files/third-1.bps?tables=$LAB/tables/k60s&$READ;$LAB/files/lean-1.bps?tables=$LAB/tables/k60s&$READ"
[ -z "${PRACTICE:-}" ] || export BOOKS=${BOOKS:-200} PAYERS=${PAYERS:-8} WARM=${WARM:-4} SLOTS=${SLOTS:-2} DEALS=${DEALS:-20} LONE=${LONE:-80} TABLE=${TABLE:-2} STRONG=${STRONG:-0}
WHAT=${1:-}; shift
case $WHAT in
  prepare) log "machine $M, $FILES: prepare"; bash "$S/two_files.sh" build books payers notes strikes prices lone own share || { save "it stopped"; no "it stopped: the last line above says where"; };;
  play) [ $# -gt 0 ] || no "say which forms go on: T, V or both"; [ -s "$R/prices.txt" ] || no "prepare comes first"
    log "machine $M, $FILES: play $*"; CANDIDATES=$(for x in $FILES; do for f in "$@"; do echo "$f:$x"; done; done) bash "$S/two_files.sh" today tables without strangers exam share || { save "it stopped"; no "it stopped: the last line above says where"; };;
  *) no "prepare or play";;
esac
save "$WHAT"; log "machine $M: $WHAT finished"; save "$WHAT, the end"

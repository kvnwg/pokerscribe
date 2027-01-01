#!/bin/bash
# THE KIT OF ALL SMALL DIALS (README.md here): which small change of our bot's council wins at weak players, asked all at once. One of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=1/17 BRANCH=claude/my-own bash docs/research/runs/council/rest/dials/play.sh       plays its share. It starts detached and comes back at once
#   bash docs/research/runs/council/rest/dials/play.sh look       what it is doing (the share that was started last). "It runs." while it does, "ALL ITS ROWS ARE THERE" once they are pushed too
#   bash docs/research/runs/council/rest/dials/play.sh stop       stops it: at most the four evenings in play are lost
# The same start line goes on after any stop. It runs from a tree that holds COMMIT to the letter, and touches no other work of the machine: a push lays its rows on top of what BRANCH (at REMOTE, origin if it isn't named) holds, and nothing else.
# It checks the files against their sha256, builds what it needs, plays its share (dials.py), four evenings at a time, and ends, or when MINUTES (600) are over, counted anew after each start, or at UNTIL (2027-01-02T12:00Z). The rows go to BRANCH every 15 minutes, UNREAD.
# SECOND='FORM FORM' (in the queue's list with ~~ for the blank): the second look at the winners of the first, on evenings of its own, in a folder of its own.
# Another machine's share: its number in MACHINE, your own BRANCH, and ROWS_OF=claude/its-branch, whose rows are taken over. Each share has a folder of its own, ~/dials-kit/5-of-17.
# It fits the queue (docs/research/runs/queue/README.md, "For whoever makes a job").
# The lab's try: a HOME of its own, LAB=1 with FIVE, CARDS, MEND, BIN, and any of HANDS, DEALS, ROUNDS, EVERY.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
fail() { echo "NOT STARTED: $*"; exit 1; }
J=docs/research/runs/council/rest/dials; BASE=${HOME:?}/dials-kit; mkdir -p "$BASE"
if [[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]]; then M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} W=$BASE/$M-of-$N${SECOND:+-second}; else W=$(cat "$BASE/now" 2>/dev/null) || { echo "Nothing was started here yet."; [ "${1:-}" = look ]; exit; }; fi
export W OUT="${W:?}/out"; KEEP=refs/kit/dials-$(basename "$W"); mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$1/pid" ] && [ -r "/proc/$(cat "$1/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$1/pid")/cmdline" 2>/dev/null | grep -q "rest/dials/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "Share $(basename "$W"): $(ls "$OUT" | grep -c '\.csv$') of its $(cat "$W/due" 2>/dev/null || echo '?') evenings are there. Now $(date -u +%H:%M) UTC"; if runs "$W"; then echo "It runs."; elif [ -e "$W/pushed" ]; then echo "ALL ITS ROWS ARE THERE, and pushed."; else echo "IT DOESN'T RUN, and not all its rows are pushed: the start line again."; fi; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs "$W" || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs "$W" && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0      # an evening that was in play is played anew
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[ -n "${M:-}" ] && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/17"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2027-01-01T12:00Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH; PACK=$J/rows/${SECOND:+second-}machine-$M-of-$N.tar.xz

branch() { # what a branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$1") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$1:$KEEP"; else git update-ref "$KEEP" "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.part.*' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch "$BRANCH" 2>> "$W/push.txt" && git read-tree "$KEEP" && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p "$KEEP" -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
is() { [ -f "$1" ] && [ "$(sha256sum "$1" | cut -d ' ' -f 1)" = "$2" ]; }
place() { # WHAT SHA256 PLACE...: the first place that holds the very file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do is "$x" "$sha" && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # the 200 card groups of our file, built if they aren't here (about 20 minutes)
  local sha=2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 d
  for d in "$HOME/abstraction" "$HOME"/{pieces,told,braver,thinker}-exam/cards "$HOME"/{told-alone,real-cheat,two-files,two-files-2}/cards "$HOME"/panel-*/cards "$BASE/cards"; do is "$d/k200/river.abs" $sha && { echo "$d/k200"; return 0; }; done
  d=$BASE/cards/new-$(date +%s); mkdir -p "$BASE/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build --buckets 200 --threads 4 --out "$d") > "$W/cards.txt" 2>&1 &&
    is "$d/river.abs" $sha && mv "$d" "$BASE/cards/k200" && echo "$BASE/cards/k200" || { echo "the card groups came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs "$W" || { echo "It runs already."; exit 0; }
  for old in "$BASE"/*-of-*/; do [ "${old%/}" = "$W" ] || ! runs "${old%/}" || fail "another share of this kit still runs here, in $old"; done
  [ -n "${LAB:-}" ] || ! pgrep -f "exam/pieces/(free.sh (run|wait)|pieces.py)|strong_map/.*/play.sh run|night/play.sh run" > /dev/null || fail "another kit still plays on this machine. This one starts when that is through"
  rm -f "${W:?}/over" "${W:?}/pushed"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/dials-tree $COMMIT; and the start line from there"
  for from in ${ROWS_OF:-} "$BRANCH"; do      # what is there already, here or on a branch, isn't played again
    branch "$from" || fail "the branch $from can't be asked for"
    ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  done
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  echo "$W" > "$BASE/now"; for _ in $(seq 50); do runs "$W" && break; sleep 0.2; done      # whoever looks right after this line sees it run
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; end=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="DIALS${SECOND:+, SECOND LOOK}, ${LAB:+LAB, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${LAB:-}" ]; then
  unset HANDS DEALS ROUNDS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  MEND=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  CARDS=$(cards) || stop "the cards of five are missing"
  (cd engine && cargo build -q --release -p exam --example dials) || stop "the engine didn't build"
  BIN=$PWD/engine/target/release/examples/dials
fi
export FIVE MEND CARDS BIN PYTHONDONTWRITEBYTECODE=1 END=$end P=$PWD/$J/dials.py
# Before anything else, practice at each of the five tables: the base bot asked by itself has to play the base bot's moves, and the check numbers of all machines have to be the same. A file, a card group or a word that isn't right shows here.
[ -e "$W/works" ] || { mkdir -p "$W/try" && python3 "$P" try "$W/try" > "$OUT/practice.txt.part" 2> "$W/first-said.txt" && mv "$OUT/practice.txt.part" "$OUT/practice.txt" && touch "$W/works"; } || stop "the first hands didn't play: $(tail -c 200 "$W/first-said.txt" | tr '\n' ' ')"
python3 "$P" share "$M" "$N" > "$W/blocks" && [ -s "$W/blocks" ] || stop "no evenings"
wc -l < "$W/blocks" > "$W/due"
one() { # TABLE NUMBER: an evening
  local f=$OUT/$1-$2 at took; [ ! -s "$f.csv" ] || exit 0
  took=$(cat "$W/longest"); at=$(date +%s); [ $((at + took)) -lt "$END" ] || exit 0
  for again in 1 2; do python3 "$P" play "$1" "$2" "$f.part" 2> "$f.part.txt" < /dev/null && mv "$f.part" "$f.csv" && rm -f "$f.part.txt" && break; done
  if [ -s "$f.csv" ]; then took=$(($(date +%s) - at)); [ $took -le "$(cat "$W/longest")" ] || echo $took > "$W/longest"; echo "$(date -u +%FT%TZ) $1-$2 $took s" >> "$W/steps.txt"
  else echo "$1-$2: $(tail -c 150 "$f.part.txt" | tr '\n' ' ')" >> "$W/wrong"; echo "$(date -u +%FT%TZ) CRASHED TWICE: $1-$2" >> "$W/steps.txt"; fi; }
export -f one; : > "$W/wrong"; echo 0 > "$W/longest"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
say "it plays until $(date -u -d "@$end" +%FT%H:%MZ) at the latest"
xargs -P 4 -L 1 bash -c 'one "$0" "$1"' < "$W/blocks"
due=$(cat "$W/due") have=$(while read -r t n; do [ ! -s "$OUT/$t-$n.csv" ] || echo 1; done < "$W/blocks" | wc -l)
all="ALL ITS ROWS ARE THERE, $have evenings"; [ "$have" = "$due" ] || all="NOT ALL, $have OF ITS $due EVENINGS ARE THERE. The start line goes on"
say "over: ${all,,}"; touch "$W/over"      # in small letters: nobody takes it for the end before it is pushed
for _ in $(seq 60); do push "$NAME: $all$([ ! -s "$W/wrong" ] || echo ", $(wc -l < "$W/wrong") CRASHED: $(head -n 1 "$W/wrong" | cut -c 1-120)")" && { [ "$have" != "$due" ] || touch "$W/pushed"; say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1

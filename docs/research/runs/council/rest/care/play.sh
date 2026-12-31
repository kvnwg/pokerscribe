#!/bin/bash
# Two kinds of care for our next bot on its real file (../CARE.md), on one of N free machines (4 cores, 15 GB of memory), $0.
#   COMMIT=... MACHINE=3/12 BRANCH=claude/my-own UNTIL=2026-12-31T14:30Z bash docs/research/runs/council/rest/care/play.sh      starts it detached and comes back at once.
#                                                                                                        The same line goes on after any stop (with a new UNTIL)
#   bash docs/research/runs/council/rest/care/play.sh look      what it is doing
#   bash docs/research/runs/council/rest/care/play.sh stop      stops it: at most the evenings in play are lost
# It runs from a tree of its own that holds COMMIT to the letter (../CARE.md, "For the free machines") and touches no other work of the machine: a push lays the rows on top of what
# BRANCH holds, and nothing else. It builds the ruler, checks the file, its mend and the card groups against their sha256, plays its share of the evenings, four at a time, until they are
# over, or UNTIL, or MINUTES (600) without it, and pushes the rows UNREAD every 15 minutes. MACHINE=K/N: every machine keeps its K and its N as long as this lasts; N is a multiple of 6, so that each gets all the tables.
# The try: PRACTICE=1 with FIVE, FIVE_CARDS and PATCH (any file of ours and a mend of it, or none), REMOTE, ROUNDS, HANDS, DEALS, EVERY.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/rest/care; OWN=two-cares; ROWS=$J/rows
export W="${W:-$HOME/$OWN}"; export OUT="$W/out"; mkdir -p "$OUT"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "care/play.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt"; echo "evenings at each table: $(for t in formula amateur learned folk; do echo -n "$t $(ls "$OUT" | grep -c "^$t-[0-9]*.csv$"), "; done)now $(date -u +%H:%M) UTC"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2      # its whole group, and not in the middle of a push
  runs && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose. The start line goes on"; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${MACHINE:-}" =~ ^([0-9]+)/([0-9]+)$ ]] && M=${BASH_REMATCH[1]} N=${BASH_REMATCH[2]} && [ "$M" -ge 1 ] && [ "$M" -le "$N" ] || fail "MACHINE=3/12"
[ $((N % 6)) = 0 ] || [ "$N" = 1 ] || fail "MACHINE=K/N: N is 1 or a multiple of 6, or a machine would get only some of the tables"
[ -z "${UNTIL:-}" ] || date -d "$UNTIL" > /dev/null 2>&1 || fail "UNTIL=2026-12-31T14:30Z"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch, the one that you may push to"
export COMMIT MACHINE BRANCH

KEEP=refs/kit/$OWN; PACK=$ROWS/machine-$M-of-$N.tar.xz
branch() { # what the branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$BRANCH:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE [loop]. Good only if the branch holds the rows. One at a time
  flock 9; [ "${2:-}" != loop ] || [ ! -e "$W/over" ] || exit 0       # nothing after the last headline
  tar -C "$OUT" --exclude='*.part' --exclude='*.txt' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index                                       # not the tree's own
  for wait in 2 4 8 16 0; do
    branch 2>> "$W/push.txt" && git read-tree $KEEP && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p $KEEP -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds the exam's own file, to the byte
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME SHA256 BUILD...: the folder with the card groups, by the river table's sha256, built if it isn't there (k200: about 20 minutes)
  local name=$1 sha=$2 d; shift 2
  for d in "$HOME"/abstraction/$name "$HOME"/*/cards/$name "$W/cards/$name"; do [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$W/cards/$name; mkdir -p "$W/cards"; (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  rm -f "${W:?}/over"; [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT. Its own: git fetch origin $COMMIT; git worktree add --detach ~/care-tree $COMMIT; and the start line from there"
  branch || fail "the branch $BRANCH can't be asked for"
  ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$OUT" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/play.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; end=${UNTIL:+$(date -d "$UNTIL" +%s)}; export END=${end:-$(($(date +%s) + ${MINUTES:-600} * 60))}; NAME="TWO KINDS OF CARE, ${PRACTICE:+PRACTICE, }MACHINE $M OF $N"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
if [ -z "${PRACTICE:-}" ]; then
  unset ROUNDS HANDS DEALS
  FIVE=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/strategy.bps ~/bots/five/small.bps ~/bots/five/*.bps) || stop "five is missing"
  PATCH=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/big.patch ~/bots/five/*.patch) || stop "the mend is missing"
  FIVE_CARDS=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
fi
(cd engine && cargo build -q --release -p exam --example more_price) || stop "the engine didn't build"
export BIN=$PWD/engine/target/release/examples/more_price HANDS=${HANDS:-300} DEALS=${DEALS:-200}
# The council of our best bot to the letter (exam/told/FROZEN_NEXT.md; tools/council/tests/test_care.py holds the two together): the file and what stands in front of its plan, the plan, and the word behind it.
export FILE="$FIVE?tables=$FIVE_CARDS&read=never-all-in+near-all-in+tiny-first&map=1${PATCH:+&patch=$PATCH?from=1.6}&kinds=GTDR&notes=on&gate=on&hedge=0.3"
export WORDS="salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1"
export PLAN="ahead=12:2&trust=10:0.2" TOLD="shared=off" DARES="deals=2&margin=0.7"
# The blocks, in one list for all machines, an evening each: TABLE:PEOPLE:CARDS:NUMBER. A round is six evenings: two at `amateur`, two at the folk, and one at each of the other two.
blocks() { local r c=1322562 at=7200; [ -z "${PRACTICE:-}" ] || c=1322561 at=6200
  for ((r = 0; r < ${ROUNDS:-80}; r++)); do echo "formula:1316651:$c:$((at + r))"; echo "amateur:1316651:$((c + 1)):$((at + 2 * r))"; echo "folk:1317853:$((c + 3)):$((at + 2 * r))"
    echo "learned:1316651:$((c + 2)):$((at + r))"; echo "amateur:1316651:$((c + 1)):$((at + 2 * r + 1))"; echo "folk:1317853:$((c + 3)):$((at + 2 * r + 1))"; done; }
mine() { local i=0 x; while read -r x; do [ $(((i + i / N) % N + 1)) != "$M" ] || echo "$x"; i=$((i + 1)); done; }      # of every N blocks each machine gets one, and each time the next, so that no table hangs on one machine
one() { # an evening, every council on its own way (1+). Who sits, in the order of the columns: our best bot's council without its plan (it plays on in the prices), the one that dares more (it moves at the table), our best bot's, and the three with two kinds of care
  IFS=: read -r table people cards number <<< "$1"; local f=$OUT/$table-$number at took; took=$(cat "$W/longest" 2>/dev/null || echo 0); at=$(date +%s)
  [ ! -s "$f.csv" ] || exit 0; [ $((at + took)) -lt "$END" ] || exit 0
  for again in 1 2; do
    "$BIN" "$FILE" "$table" "$people" "$cards" "$number" 1 "$HANDS" "$DEALS" 1+ 0 "$f.part" 1 "=$WORDS&$TOLD" "=$WORDS&$DARES&$PLAN&$TOLD" "=$WORDS&$PLAN&$TOLD" "=$WORDS&$DARES&push=1&$PLAN&$TOLD" "=$WORDS&$DARES&push=1:people&$PLAN&$TOLD" "=$WORDS&$DARES&push=1:stays&$PLAN&$TOLD" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.csv" && break
  done
  if [ -e "$f.csv" ]; then took=$(($(date +%s) - at)); [ $took -le "$(cat "$W/longest" 2>/dev/null || echo 0)" ] || echo $took > "$W/longest"; echo "$(date -u +%FT%TZ) $table-$number $took s" >> "$W/steps.txt"
  else echo "$table-$number: $(tail -c 150 "$f.txt" | tr '\n' ' ')" >> "$W/wrong"; echo "$(date -u +%FT%TZ) CRASHED TWICE: $table-$number" >> "$W/steps.txt"; fi; }
export -f one; : > "$W/wrong"; echo 0 > "$W/longest"
(while sleep "${EVERY:-900}"; do push "$NAME: rows, unread" loop; done) & LOOP=$!; trap 'kill $LOOP 2>/dev/null' EXIT
say "it plays until $(date -u -d "@$END" +%FT%H:%MZ) at the latest"
blocks | mine > "$W/blocks"; xargs -P 4 -I{} bash -c 'one {}' < "$W/blocks"
due=$(wc -l < "$W/blocks"); have=$(while IFS=: read -r t _ _ n; do [ ! -e "$OUT/$t-$n.csv" ] || echo 1; done < "$W/blocks" | wc -l)
all="ALL ITS ROWS ARE THERE, $have evenings"; [ "$have" = "$due" ] || all="ITS TIME IS OVER, $have OF ITS $due EVENINGS ARE THERE. The start line goes on"
say "over: $all"; touch "$W/over"
for _ in $(seq 60); do push "$NAME: $all$([ ! -s "$W/wrong" ] || echo ", $(wc -l < "$W/wrong") CRASHED: $(head -n 1 "$W/wrong" | cut -c 1-120)")" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are here in $W: the start line again, before this container is gone"; exit 1

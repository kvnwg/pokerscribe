#!/bin/bash
# The blocks of README.md here that free machines play (4 cores, 15 GB of memory, $0). Rows are never read here: they go packed to the machine's own branch, and claude/search-road-1 reads them once.
#   COMMIT=<40 letters> MACHINE=1/6 BRANCH=claude/its-own bash docs/research/runs/lean_on_several/free.sh       starts it detached and comes back at once. The same line goes on after any stop
#   RUN=again ..., RUN=turn ... or RUN=flop ...      the river again on fresh hands, the turn, the flop: the same machines, only when the manager says so
#   RUN=alone ...                      the river with leaning on `five` alone; RUN=turn-alone and RUN=enemy-alone: that form beside the hands of RUN=turn and RUN=enemy. Machines 1, 3 and 5 have a whole table each
#   RUN=enemy ...                      what an enemy who knows everything wins on the river (`truth`, enemy.sh). It hangs on no other run
#   BLOCKS="0 1 2 3" ...               other blocks of its table than its own, for when fewer than six machines share a run
#   [RUN=...] bash .../free.sh look    what it is doing
#   [RUN=...] bash .../free.sh stop    stops it: at most the block in play is lost
# It runs from a tree that holds COMMIT to the letter: git fetch origin COMMIT; git worktree add --detach ~/lean-tree COMMIT; and the start line from there.
# It checks the files by their sha256, builds card groups that are missing (k200 and k200-second: about 20 minutes), builds the program, plays its blocks (the river: two of 40,000 hands, about 15 minutes each; the turn: three of 6,000, about 40 minutes each; the enemy: three of 20,000, about 25 minutes each) and pushes after each.
# The try: PRACTICE=1 with SIZE (hands a block) and REMOTE (another repository); its hands are those of the seeds 281 to 283 and never counted.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1

# What there is to play. RUN: the seeds of the tables `outside`, `second` and `small`, and the street.
# Who plays what, by MACHINE: its table and its blocks. Block k is the hands from k x SIZE on. On the river blocks 0 and 1 of every table are played by claude/search-road-1 itself, on the turn none.
RUN=${RUN:-river}
TABLE_OF=(- outside outside second second small small)
PLAY=play.sh PROGRAM=strong_map ALONE= WHOLE=(- "0 1 2 3 4 5" - "0 1 2 3 4 5" - "0 1 2 3 4 5" -)
[[ "$RUN" != enemy* ]] || PLAY=enemy.sh PROGRAM=truth
[[ "$RUN" != *alone ]] || ALONE=1
case $RUN in
  river) SEEDS=(1322291 1322292 1322293) STREET=3 BLOCKS_OF=(- "2 3" "4 5" "2 3" "4 5" "2 3" "4 5") SIZE=${SIZE:-40000};;
  again) SEEDS=(1322301 1322302 1322303) STREET=3 BLOCKS_OF=(- "2 3" "4 5" "2 3" "4 5" "2 3" "4 5") SIZE=${SIZE:-40000};;
  turn)  SEEDS=(1322311 1322312 1322313) STREET=2 BLOCKS_OF=(- "0 1 2" "3 4 5" "0 1 2" "3 4 5" "0 1 2" "3 4 5") SIZE=${SIZE:-6000};;
  flop)  SEEDS=(1322318 1322319 1322320) STREET=1 BLOCKS_OF=(- "0 1 2" "3 4 5" "0 1 2" "3 4 5" "0 1 2" "3 4 5") SIZE=${SIZE:-4000};;
  alone) SEEDS=(1322481 1322482 1322483) STREET=3 BLOCKS_OF=("${WHOLE[@]}") SIZE=${SIZE:-40000};;
  turn-alone) SEEDS=(1322311 1322312 1322313) STREET=2 BLOCKS_OF=("${WHOLE[@]}") SIZE=${SIZE:-6000};;
  enemy-alone) SEEDS=(1322315 1322316 1322317) STREET=3 BLOCKS_OF=(- "0 1 2" - "0 1 2" - "0 1 2" -) SIZE=${SIZE:-20000};;
  enemy) SEEDS=(1322315 1322316 1322317) STREET=3 BLOCKS_OF=(- "0 1 2" "3 4 5" "0 1 2" "3 4 5" "0 1 2" "3 4 5") SIZE=${SIZE:-20000};;
  *) echo "RUN=river, again, turn, flop, enemy, alone, turn-alone or enemy-alone"; exit 1;;
esac

J=docs/research/runs/lean_on_several
export W=$HOME/lean-free/$RUN${PRACTICE:+-try} STREET ALONE; export O=$W/out; mkdir -p "$O"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && { tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline"; } 2>/dev/null | grep -q "lean_on_several/free.sh run"; }
if [ "${1:-}" = look ]; then
  tail -n 4 "$W/steps.txt" 2>/dev/null; echo "blocks done: $(cd "$O" && ls | grep '\.jsonl$' | tr '\n' ' ')now $(date -u +%H:%M) UTC"; runs && echo "It runs." || echo "It doesn't run. If the last line above isn't its end: the start line again."; exit 0
fi
if [ "${1:-}" = stop ]; then
  runs || { echo "It doesn't run."; exit 0; }
  (flock 9; kill -- "-$(cat "$W/pid")") 9> "$W/lock"; sleep 2; runs && { echo "IT STILL RUNS"; exit 1; }      # its whole group, and not in the middle of a push
  say "stopped on purpose. The start line goes on"; exit 0
fi
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the headline"
[[ "${MACHINE:-}" =~ ^([1-6])/6$ ]] && N=${BASH_REMATCH[1]} || fail "MACHINE=1/6 to 6/6"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] && [ "$BRANCH" != claude/search-road-1 ] || fail "BRANCH=... this machine's own branch"
TABLE=${TABLE_OF[N]} BLOCKS=${BLOCKS:-${BLOCKS_OF[N]}}
[[ "$BLOCKS" =~ ^[0-9]+(\ [0-9]+)*$ ]] || fail 'BLOCKS="0 1 2": numbers with a space between them'
export COMMIT MACHINE BRANCH RUN SIZE BLOCKS; NAME="LEANING ON SEVERAL FILES${PRACTICE:+, PRACTICE}, $RUN, MACHINE $N OF 6"

KEEP=refs/kit/lean-$RUN; PACK=$J/rows/$RUN-machine-$N.tar.xz
branch() { # what the branch holds now, under KEEP; without a branch yet, our commit. Fails if nobody answers
  local heads; heads=$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH") || return 1
  if [ -n "$heads" ]; then git fetch -q "${REMOTE:-origin}" "+refs/heads/$BRANCH:$KEEP"; else git update-ref $KEEP "$COMMIT"; fi; }
push() ( # HEADLINE: the rows on top of what the branch holds, and nothing else. Good only if the branch has them
  flock 9; tar -C "$O" --exclude='*.part' -cJf "$W/rows.part" . && mv "$W/rows.part" "$W/rows.tar.xz" || { say "the rows couldn't be packed"; exit 1; }
  export GIT_INDEX_FILE=$W/index
  for wait in 2 4 8 16 0; do
    branch 2>> "$W/push.txt" && git read-tree $KEEP && blob=$(git hash-object -w "$W/rows.tar.xz") && git update-index --add --cacheinfo "100644,$blob,$PACK" &&
      new=$(git commit-tree "$(git write-tree)" -p $KEEP -m "$1") && git push -q "${REMOTE:-origin}" "$new:refs/heads/$BRANCH" 2>> "$W/push.txt" &&
      [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$new" ] && exit 0
    sleep $wait
  done
  say "the push didn't go through; the rows are in $O, and the next one takes them along"; exit 1
) 9> "$W/lock"
place() { # WHAT SHA256 PLACE...: the first place that holds this very file
  local what=$1 sha=$2 x; shift 2
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$x"; return 0; }; done
  echo "$what isn't here, or it is another form of it (sha256 $sha)" >&2; return 1; }
cards() { # NAME SHA256-OF-THE-RIVER BUILD...: the folder with the card groups, built if it isn't there
  local name=$1 sha=$2 d; shift 2
  for d in {abstraction,thinker-exam/cards,braver-exam/cards,told-alone/cards,real-cheat/cards,two-files/cards,two-files-2/cards,lean-free/cards}; do d=$HOME/$d/$name; [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = "$sha" ] && { echo "$d"; return 0; }; done
  d=$HOME/lean-free/cards/$name; mkdir -p "${d%/*}"; echo "$(date -u +%FT%TZ) builds the card groups $name" >> "$W/steps.txt"
  (cd engine && cargo build -q --release -p abstraction && target/release/abstraction-build build "$@" --threads 4 --out "$d") > "$W/cards-$name.txt" 2>&1
  [ "$(sha256sum "$d/river.abs" 2>/dev/null | cut -d ' ' -f 1)" = "$sha" ] && echo "$d" || { echo "cards $name came out wrong" >&2; return 1; }; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  [ "$(git rev-parse HEAD)" = "$COMMIT" ] || fail "this tree isn't $COMMIT: git fetch origin $COMMIT; git worktree add --detach ~/lean-tree $COMMIT; and the start line from there"
  branch || fail "the branch $BRANCH can't be asked for"
  ! git cat-file -e "$KEEP:$PACK" 2>/dev/null || git show "$KEEP:$PACK" | tar -xJ -C "$O" --skip-old-files || fail "the rows of before can't be unpacked"
  setsid nohup bash $J/free.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "machine $MACHINE: $RUN, table $TABLE, blocks $BLOCKS, started from $COMMIT"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
# The names: in a chair as in the exam, and as files that are asked, read as our own is.
A="read=never-all-in+near-all-in&map=1"; T="read=never-all-in+near-all-in+tiny-first&map=1"
x=$(place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d ~/bots/five/*.bps) || stop "five is missing"
p=$(place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b ~/bots/five/*.patch) || stop "the mend of five is missing"
c=$(cards k200 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 --buckets 200) || stop "the cards of five are missing"
export FIVE="patched:blueprint:$x?tables=$c&$T|$p?from=1.6"
x=$(place "second in its small form" 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 ~/bots/second/*.bps) || stop "second is missing"
c=$(cards k200-second c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8 --buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity) || stop "the cards of second are missing"
export F2="$x?tables=$c" SECOND="blueprint:$x?tables=$c&$A" HF2="blueprint:$x?tables=$c&$T"
x=$(place small ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd ~/bots/small/*.bps ~/bots/stranger/*.bps) || stop "small is missing"
c=$(cards k10 db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36 --buckets 10 --seed 1) || stop "the cards of small are missing"
export S2="$x?tables=$c" SMALL="blueprint:$x?tables=$c&$A" HS2="blueprint:$x?tables=$c&$T" OUT=none
if [ "$TABLE" = outside ]; then
  x=$(place "the outside bot" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 ~/thinker-exam/B/B-small.plcp ~/braver-exam/B/B-small.plcp ~/bots/outside/*.plcp) && [ -d "${x%/*}/buckets-200" ] || stop "the outside bot is missing"
  export OUT="plcp:$x?tables=${x%/*}/buckets-200"
fi
(cd engine && cargo build -q --release -p exam --example $PROGRAM) || stop "the engine didn't build"
export M=$PWD/engine/target/release/examples/$PROGRAM; export TRUTH=$M
case $TABLE in outside) seed=${SEEDS[0]} try=1322281;; second) seed=${SEEDS[1]} try=1322282;; small) seed=${SEEDS[2]} try=1322283;; esac
[ -z "${PRACTICE:-}" ] || seed=$try
wrong=
for k in $BLOCKS; do
  f=$RUN-$TABLE-$k; [ ! -s "$O/$f.jsonl" ] || continue
  for again in 1 2; do at=$(date +%s); bash $J/$PLAY "$f" "$TABLE" "$seed" "$SIZE" $((k * SIZE)) 2> "$W/$f.txt" < /dev/null && break; done
  if [ -s "$O/$f.jsonl" ]; then say "block $k at $TABLE: $(($(date +%s) - at)) s"; push "$NAME: block $k at \`$TABLE\`, rows unread"; else wrong="block $k: $(tail -c 150 "$W/$f.txt" | tr '\n' ' ')"; say "CRASHED TWICE: $wrong"; fi
done
all="ALL ITS ROWS ARE THERE, unread ($TABLE, blocks $BLOCKS)"; [ -z "$wrong" ] || all="A BLOCK IS MISSING, $wrong"
say "over: $all"; for _ in $(seq 60); do push "$NAME: $all" && { say "DONE AND PUSHED"; exit 0; }; sleep 60; done
say "NOT PUSHED for an hour. The rows are in $O: the start line again, before this container is gone"; exit 1

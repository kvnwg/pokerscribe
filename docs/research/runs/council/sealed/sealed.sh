#!/bin/bash
# The folk's sealed people, once (README.md here): one of a few free machines with 4 cores, $0, about a quarter of an hour a block of 100 tables.
#   WORD="..." CHOSEN=trim-rise-0.02 OTHER=lent-rise-0.02 COMMIT=... BLOCKS="0 100 200" BRANCH=claude/my-own bash docs/research/runs/council/sealed/sealed.sh
#   bash docs/research/runs/council/sealed/sealed.sh look
# WORD: the manager's word that the exam is read and what passed. Without it nothing is opened. It starts detached and comes back at once; the same line goes on after any stop.
# It builds `folk`, checks the files against their sha256, plays its blocks, and pushes each block UNREAD to BRANCH. OTHER=- if only one form passed.
# The try: PRACTICE=1 plays the open people of seed 1,317,841, a few tables of 50 hands.
set -uo pipefail
cd "$(dirname "$0")" && cd "$(git rev-parse --show-toplevel)" || exit 1
J=docs/research/runs/council/sealed; ROWS=$J/rows; AT=/tmp/sealed-one
export W="${W:-$HOME/sealed-one}"; mkdir -p "$W/out" $AT
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
fail() { echo "NOT STARTED: $*"; exit 1; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -q "sealed.sh run"; }
if [ "${1:-}" = look ]; then tail -n 4 "$W/steps.txt"; runs && echo "It runs." || echo "IT DOESN'T RUN. If the last line above isn't its end: the start line again."; exit 0; fi
[ -n "${WORD:-}" ] || fail "WORD=... the sealed people stay closed until the manager says that the exam is read and what passed"
[[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
[[ "${BLOCKS:-}" =~ ^[0-9]00( [0-9]00)*$|^0( [0-9]00)*$ ]] || fail 'BLOCKS="0 100 200"'
[ -n "${CHOSEN:-}" ] && [ -n "${OTHER:-}" ] || fail "CHOSEN=... OTHER=...|-"
[ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || fail "BRANCH=... your own branch"
export WORD COMMIT BLOCKS CHOSEN OTHER BRANCH

same() { git diff --quiet "$COMMIT" HEAD -- engine tools/council $J/sealed.sh $J/versions.py docs/research/runs/council/alone/forms.txt; }
join() { # our commit and the machine's own branch in one history, without force
  git merge-base --is-ancestor "$COMMIT" HEAD || git checkout -q --detach "$COMMIT" || fail "commit $COMMIT can't be checked out"
  git fetch -q "${REMOTE:-origin}" "refs/heads/$BRANCH" 2>/dev/null || return 0
  ! git merge-base --is-ancestor FETCH_HEAD HEAD || return 0
  if git merge-base --is-ancestor "$COMMIT" FETCH_HEAD; then git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 || { git merge --abort; fail "the rows on $BRANCH and the ones here don't go together"; }
  elif git merge -q --no-edit FETCH_HEAD > /dev/null 2>&1 && same; then :       # the exam's rows on the branch stay where they are
  else git merge --abort 2> /dev/null; git checkout -q --detach "$COMMIT" && git merge -q -s ours --allow-unrelated-histories --no-edit FETCH_HEAD || fail "branch $BRANCH can't be joined"; fi
}
push() { # HEADLINE. Good only if the branch holds the rows
  mkdir -p $ROWS; cp "$W"/out/sealed-*.jsonl $ROWS/ 2>/dev/null
  for wait in 2 4 8 16 0; do
    git add -f $ROWS; git commit -qm "$1" --allow-empty -- $ROWS 2>> "$W/push.txt"
    git push -q "${REMOTE:-origin}" "HEAD:refs/heads/$BRANCH" 2>> "$W/push.txt" && [ "$(git ls-remote "${REMOTE:-origin}" "refs/heads/$BRANCH" | cut -f 1)" = "$(git rev-parse HEAD)" ] && return 0
    (join) >> "$W/push.txt" 2>&1; sleep $wait
  done
  say "the push didn't go through; the rows are here, and the next one takes them along"; return 1
}
place() { # WHAT SHA256 TO PLACE...: the first place that holds the exam's own file, to the byte, linked to the one name that all machines use
  local what=$1 sha=$2 to=$3 x; shift 3
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { ln -sfn "$(readlink -f "$x")" "$to"; return 0; }; done
  say "$what isn't here, or it is another form of it (sha256 $sha)"; return 1; }

if [ "${1:-}" != run ]; then
  ! runs || { echo "It runs already."; exit 0; }
  [ -z "$(git status --porcelain -uno)" ] || fail "there are changes here that aren't committed"
  git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
  join; same || fail "the programs here aren't those of $COMMIT"
  setsid nohup bash $J/sealed.sh run >> "$W/said.txt" 2>&1 < /dev/null & echo $! > "$W/pid"
  say "started from $COMMIT, blocks $BLOCKS"; exit 0
fi

# --- the detached part ---
echo $$ > "$W/pid"; NAME="SEALED PEOPLE${PRACTICE:+, PRACTICE}, BLOCKS $BLOCKS"
stop() { say "STOPPED: $*"; push "$NAME: STOPPED, $*"; exit 1; }
place "five in its small form" 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d $AT/five.bps ~/bots/five/small.bps ~/bots/five/strategy.bps ~/bots/five/*.bps || stop "five is missing"
place "the mend of five" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b $AT/mend.patch ~/bots/five/big-raises.patch ~/bots/five/big.patch ~/bots/five/*.patch || stop "the mend is missing"
for d in ~/abstraction/k200 ~/braver-exam/cards/k200 ~/thinker-exam/cards/k200 ~/told-alone/cards/k200; do
  [ -f "$d/river.abs" ] && [ "$(sha256sum "$d/river.abs" | cut -d ' ' -f 1)" = 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 ] && { ln -sfn "$(readlink -f "$d")" $AT/k200; break; }; done
[ -f $AT/k200/river.abs ] || stop "the card groups of five are missing"
(cd engine && cargo build -q --release -p folk) || stop "the engine didn't build"
python3 $J/versions.py "$CHOSEN" "$OTHER" "$W/versions.json" || stop "the forms' names"
[ -n "${PRACTICE:-}" ] || for f in $ROWS/sealed-*.jsonl; do [ -s "$f" ] && [ ! -s "$W/out/$(basename "$f")" ] && cp "$f" "$W/out/"; done       # a new container finds what it had pushed
say "it plays: $CHOSEN, $OTHER"
for first in $BLOCKS; do
  f=$W/out/$(printf 'sealed-%04d.jsonl' "$first"); [ ! -s "$f" ] || { say "block $first is there"; continue; }
  line=$(python3 -m tools.council.sealed run "$W/versions.json" "$PWD/engine/target/release/folk" "$W/out" | grep -- "--first $first ") || stop "no command for block $first"
  [ -z "${PRACTICE:-}" ] || line=$(sed -e 's/--seed 1317861/--seed 1317841/' -e "s/--sessions 100/--sessions ${SESSIONS:-4}/" -e 's/--hands 300/--hands 50/' -e "s/--open-sealed '[^']*'//" <<< "$line")
  eval "${line% > *} > '$f.part' 2>> '$W/err.txt'" && mv "$f.part" "$f" || stop "block $first crashed: $(tail -c 200 "$W/err.txt" | tr '\n' ' ')"
  say "block $first is whole"; push "$NAME: up to $first, unread"
done
push "$NAME: ALL THERE, unread" && say "DONE AND PUSHED"

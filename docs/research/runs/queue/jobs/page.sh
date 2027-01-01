#!/bin/bash
# A page of book.sh (../../book/REAL.md) goes to the other machines as a locked copy in the private store, and only with the owner's yes, which has to stand in ../../book/STORED.md of the job's commit:
#   @page lock NAME              on the machine that made it: locks ~/queue/book/NAME.book part by part into the store
#   @page fetch NAME SHA256      on the others: unlocks it into the same place and checks it
# No key is sent or written down. Each machine makes it from the bytes of our own strategy file, which only our machines hold. The page's name comes first, so the file's public sha256 gives nothing away.
# What the store is called stands in the machine's own ~/unlock.sh and is never said here. For a try: STORE (a clone of its own) and OUR_SHA (of a file of the try).
set -uo pipefail
WHAT=${1:?lock or fetch} NAME=${2:?the name of the page} SHA=${3:-} B=$HOME/queue/book; F=$B/$NAME.book LOCKED=page-${NAME,,}
OUR_SHA=${OUR_SHA:-8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d}
no() { echo "$*"; exit 1; }
sha() { sha256sum "$1" | cut -c1-64; }
grep -qE "^THE OWNER'S YES, [0-9]+ [A-Z][a-z]+ 20[0-9]{2}: the page before the flop may lie in the private store as a locked copy\.$" docs/research/runs/book/STORED.md 2>/dev/null || no "THE OWNER HASN'T SAID YES: no page leaves its machine"
mkdir -p "$B"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ours=; for f in "$HOME"/queue/rivers/bots/five/small.bps "$HOME"/bots/five/strategy.bps "$HOME"/bots/five/small.bps; do [ -s "$f" ] && [ "$(sha "$f")" = "$OUR_SHA" ] && { ours=$f; break; }; done
[ -n "$ours" ] || no "our own file isn't here: no key can be made"
KEY=$({ printf 'the page before the flop, %s\n' "$LOCKED"; cat "$ours"; } | sha256sum | cut -c1-64); export KEY
case $WHAT in
  fetch)
    [[ "$SHA" =~ ^[0-9a-f]{64}$ ]] || no "fetch NAME SHA256"
    [ -s "$F" ] && [ "$(sha "$F")" = "$SHA" ] && { echo "$NAME is here already"; exit 0; }
    [ -s "$HOME/unlock.sh" ] || no "the store's own unlock.sh isn't here"
    bash "$HOME/unlock.sh" "$LOCKED" "$T/page" ${STORE:+"$STORE"} > "$T/said" 2>&1 || no "the locked copy of $NAME doesn't come or doesn't open"
    [ "$(sha "$T/page")" = "$SHA" ] || no "the page isn't the one that was locked"
    mv "$T/page" "$F"; echo "$NAME is here: $SHA" | tee "$OUT/fetched.txt";;
  lock)
    [ -s "$F" ] || no "there is no $NAME.book here"
    if [ -z "${STORE:-}" ]; then
      name=$(sed -n 's/.*FROM=${3:-\(.*\)}$/\1/p' "$HOME/unlock.sh" 2>/dev/null); [ -n "$name" ] || no "the store's own unlock.sh isn't here"
      STORE=$T/store; git -c gc.auto=0 clone -q --filter=blob:none --no-checkout -b main "https://github.com/$name.git" "$STORE" > "$T/said" 2>&1 || no "the store can't be reached from here"
    fi
    git -C "$STORE" cat-file blob refs/heads/main:lock.sh > "$T/lock.sh" 2> "$T/said" && bash "$T/lock.sh" "$F" "$LOCKED" "$STORE" > "$T/said" 2>&1 || no "the page couldn't be locked into the store"
    echo "$NAME lies in the store as a locked copy: $(sha "$F")" | tee "$OUT/locked.txt";;
  *) no "lock or fetch";;
esac

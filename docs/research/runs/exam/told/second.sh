#!/bin/bash
# A second exam with the same kit, right behind the first one on the same machines (PLAN.md, "A second exam behind it"). `EXAM=safe told.py start ..` prints the line:
#   git show COMMIT:docs/research/runs/exam/told/second.sh | EXAM=safe COMMIT=... MACHINE=3/18 BRANCHES="a b c .." bash
# It lays the second exam's commit into a checkout of its own, ~/told-exam-safe/tree, and starts free.sh there. The checkout in which it is said stays as it is, to the letter: the first exam may still be
# playing from it. free.sh waits until the first one has ended on this machine. The same line goes on after any stop.
set -uo pipefail
main() {
    local J=docs/research/runs/exam/told tree
    fail() { echo "NOT STARTED: $*"; exit 1; }
    [[ "${EXAM:-}" =~ ^[a-z0-9]+$ ]] && [ "$EXAM" != practice ] || fail "EXAM=safe, the second exam's name: small letters and numbers"
    [[ "${COMMIT:-}" =~ ^[0-9a-f]{40}$ ]] || fail "COMMIT=... the whole commit from the start text"
    cd "$(git rev-parse --show-toplevel)" || fail "say it in the repository"
    git cat-file -e "$COMMIT^{commit}" 2>/dev/null || git fetch -q --no-write-fetch-head origin "$COMMIT" || fail "commit $COMMIT can't be fetched"
    W=${W:-$HOME/told-exam-$EXAM} tree=$W/tree; mkdir -p "$W"
    if [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" 2>/dev/null | grep -qE "free.sh (run|wait)"; then echo "It runs already."; exit 0; fi
    git -C "$tree" rev-parse HEAD > /dev/null 2>&1 && [ "$(git -C "$tree" rev-parse --show-toplevel)" = "$(realpath "$tree")" ] || { rm -rf "$tree"; git worktree prune; }     # no row lies in there that isn't in $W too
    if [ ! -e "$tree" ]; then git worktree add -q -f --detach "$tree" "$COMMIT" || fail "no checkout at $tree"
    else [ -z "$(git -C "$tree" status --porcelain -uno)" ] && git -C "$tree" checkout -q --detach "$COMMIT" || fail "the checkout $tree isn't clean"; fi
    export EXAM COMMIT MACHINE BRANCHES W
    exec bash "$tree/$J/free.sh" < /dev/null
}
main

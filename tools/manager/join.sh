#!/bin/bash
# join.sh FROM TO [PATHS...]: joins what a helper's branch changed between two commits into the checkout, three ways and staged, and names the clashes.
# After a squash merge FROM is the last commit of that branch that was joined, not the branch's fork point. SIDE: another checkout than this one.
F=${1:?from which commit}; T=${2:?to which commit}; shift 2; cd "${SIDE:-$(dirname "$0")/../..}" || exit 1
P=$(mktemp); trap 'rm -f "$P"' EXIT
git diff --binary "$F" "$T" -- "$@" > "$P" || exit 1
[ -s "$P" ] || { echo "nothing to join"; exit 0; }
git diff --stat "$F" "$T" -- "$@" | tail -15
git apply --3way --index "$P" 2>&1 | grep -v "cleanly\|^Falling back" | head -20
echo "clashes: $(git diff --name-only --diff-filter=U | tr '\n' ' ')"

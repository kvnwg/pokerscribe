#!/bin/bash
# free.sh on make-believe machines: practice seeds, a stand-in for the game program (bin/examples/forks), small files with their own sums, a folder as the place to push to. Nothing leaves this machine.
#   KIT=~/braver bash docs/research/runs/exam/braver/check/machines.sh [forms numbers crash container moved refused older]      about 5 minutes for all. KIT: a checkout of the exam's branch; only read
#   SHALLOW=1: the machines have shallow clones, as cloud containers do
set -uo pipefail
H=$(cd "$(dirname "$0")" && pwd); S=$(mktemp -d); J=docs/research/runs/exam/braver
export GIT_AUTHOR_NAME=x GIT_AUTHOR_EMAIL=x@x GIT_COMMITTER_NAME=x GIT_COMMITTER_EMAIL=x@x GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=advice.detachedHead GIT_CONFIG_VALUE_0=false
export PRACTICE=1 SMALL=60 BIN=$H/bin REMOTE=$S/remote.git EVERY=3 NAP=0.1 AGAIN=${AGAIN:-3} TRIES=${TRIES:-8} SETTINGS=$S/lab/settings.json
git clone -q --shared "$KIT" "$S/repo"; mkdir -p "$S/lab" "$S/w"
for f in B.bps S.bps mend.patch S.small; do echo "made-up $f" > "$S/lab/$f"; done
(cd "$S/repo" && W=$S/w python3 $J/braver.py lab "$S/lab"
 python3 - "$S/lab/S.small" <<'P'
import hashlib, json, sys
p = "docs/research/runs/exam/thinker/kit/small_forms.json"; j = json.load(open(p)); j["second"] = hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest(); json.dump(j, open(p, "w"))
P
 git commit -qam "the small form of the made-up stranger")
C=$(git -C "$S/repo" rev-parse HEAD); git init -q --bare "$REMOTE"; git -C "$S/repo" remote set-url origin "$REMOTE"; git -C "$S/repo" push -q origin "$C:refs/heads/kit"
new() { rm -rf "$S/m$1"; mkdir -p "$S/m$1/w/files"; git clone -q ${SHALLOW:+--depth 10 --branch kit} $([ -n "${SHALLOW:-}" ] && echo "file://$REMOTE" || echo "--shared $S/repo") "$S/m$1/repo"; git -C "$S/m$1/repo" remote set-url origin "$REMOTE"; git -C "$REMOTE" update-ref -d "refs/heads/b$1" 2> /dev/null
        for f in five:B.bps big-tree:B.bps small:S.bps second:S.bps bot:S.bps patch:mend.patch; do cp "$S/lab/${f#*:}" "$S/m$1/w/files/${f%:*}"; done; }
start() { (cd "$S/m$1/repo" && HOME=$S/m$1 W=$S/m$1/w COMMIT=$C MACHINE=$1/$2 BRANCH=b$1 bash $J/free.sh 2>&1 | tail -n 1); }
ends() { for _ in $(seq 60); do sleep 1; grep -qE "BOTH SHARES|STOPPED|AS FAR AS IT GOES|NOT PUSHED|PUSHED UNTIL" "$S/m$1/w/steps.txt" && break; kill -0 "$(cat "$S/m$1/w/pid")" 2> /dev/null || break; done; }
heads() { echo "   branch $1: $(git -C "$REMOTE" log --format=%s "b$1" -n 40 | grep MACHINE | grep -v unread | tr '\n' ';')"; }
for what in ${*:-forms numbers crash container moved refused older}; do case $what in
forms) echo "== forms: machine 2 of 9 has the bigger stranger's small form, 1 and 3 the whole one"
    for m in 1 2 3; do new $m; done; cp "$S/lab/S.small" "$S/m2/w/files/second"; for m in 1 2 3; do start $m 9; done; for m in 1 2 3; do ends $m; heads $m; done
    (cd "$S/repo" && W=$S/w python3 $J/braver.py collect b1 b2 b3 2>&1 | tail -n 1 | sed 's/.*\///') ;;
numbers) echo "== numbers: MACHINE=0/3 and 4/3"
    for m in 0 4; do new $m; start $m 3; ends $m; heads $m; tail -n 2 "$S/m$m/w/said.txt" | cut -c1-140; done ;;
crash) echo "== crash: one call at the bigger stranger's table is killed, as by too little memory"
    for always in "" 1; do new 1; DIE=second ALWAYS=$always start 1 3; ends 1; heads 1; grep -h "FAILED\|CRASHED" "$S/m1/w/said.txt" | cut -c1-230 | head -n 3
        echo "   dies ${always:+every time}: parts that this machine should play: $(cd "$S/repo" && W=$S/w python3 -c "
import sys; sys.path.insert(0, '$J'); import braver as B; print(len(B.machines(B.K.settings(), 3)[0][1]))"), played: $(ls "$S/m1/w/practice" | grep "jsonl$" | cut -d. -f1 | sort -u | wc -l)"; tail -n 1 "$S/m1/w/steps.txt"; done ;;
container) echo "== container: gone in the middle, a new one with the same line"
    new 1; NAP=0.6 start 1 3; sleep 14; kill -9 -- "-$(cat "$S/m1/w/pid")"; echo "   pieces there when it died: $(ls "$S"/m1/w/practice/*.jsonl | wc -l)"; mv "$S/m1" "$S/dead"
    git -C "$REMOTE" branch -q keep b1; new 1; git -C "$REMOTE" branch -q -f b1 keep; start 1 3; echo "   pieces back in the new one: $(ls "$S"/m1/w/practice/*.jsonl | wc -l)"; ends 1; heads 1 ;;
moved) echo "== moved: somebody else pushes a commit to the machine's branch"
    new 3; NAP=0.5 start 3 3; sleep 7; T=$(git -C "$REMOTE" rev-parse b3); git -C "$REMOTE" update-ref refs/heads/b3 "$(git -C "$REMOTE" commit-tree "$T^{tree}" -p "$T" -m "a note")"; ends 3; sleep 32; heads 3; tail -n 2 "$S/m3/w/steps.txt"; start 3 3; ends 3; echo "   after the start line again:"; heads 3 ;;
refused) echo "== refused: the place to push to is gone when the last push comes, and comes back; then it stays away"
    new 1; NAP=0.3 start 1 3; sleep 5; mv "$REMOTE" "$REMOTE.away"; sleep 28; tail -n 1 "$S/m1/w/steps.txt"; mv "$REMOTE.away" "$REMOTE"; ends 1; heads 1; tail -n 1 "$S/m1/w/steps.txt"
    new 1; TRIES=2 start 1 3; sleep 3; mv "$REMOTE" "$REMOTE.away"; ends 1; sleep 12; grep -c "NOT PUSHED" "$S/m1/w/steps.txt"; grep "PUSHED" "$S/m1/w/steps.txt" | tail -n 4; mv "$REMOTE.away" "$REMOTE" ;;
older) echo "== older: the branch holds older work that clashes with the exam's files, and rows of another commit"
    new 3; git -C "$S/m3/repo" checkout -q --detach "$C~5"; echo "older work" >> "$S/m3/repo/$J/free.sh"; mkdir -p "$S/m3/repo/$J/rows-practice"; echo old > "$S/m3/repo/$J/rows-practice/tiny.from-0.tar.xz"
    (cd "$S/m3/repo" && git add -f . && git commit -qm older && git push -q origin HEAD:refs/heads/b3 && git checkout -q --detach "$C"); start 3 3; ends 3; heads 3; (cd "$S/m3/repo" && echo "   files of the kit that differ from the commit: $(git diff --name-only "$C" HEAD -- engine $J ":!$J/rows-practice" | wc -l)") ;;
esac; done
rm -rf "$S"

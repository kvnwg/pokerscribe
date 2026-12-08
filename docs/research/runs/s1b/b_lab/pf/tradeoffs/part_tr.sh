#!/usr/bin/env bash
# One runner's part of the judged runs on lab_t (PREREG.md, Amendment 3), after setup_tr.sh, from
# the root of the same checkout:
#
#   nohup bash docs/research/runs/s1b/b_lab/pf/tradeoffs/part_tr.sh P > /root/pft/part.log 2>&1 &
#
# P is 1, 2 or 3 (part 0 is the container that ran the build check and the pilot). E first: the
# step's shards without those in results/split_e.txt (played before the split), those at places
# P modulo 4; then T: the step's shards at places P modulo 4. Every 30 minutes and at the end,
# the finished shards (each with its .done.json, written last) are committed under shards/ on the
# branch claude/s1b-pf-tradeoffs-part<P>, which holds nothing else. A restart (same command)
# skips the shards that are done and plays a shard that was running from its start.
# The end: /root/pft/out/part<P>.finished, and "PART P FINISHED" or "PART P STOPPED" last in the log.
set -uo pipefail
P="${1:-}"
[[ "$P" =~ ^[123]$ ]] || { echo "usage: part_tr.sh 1|2|3"; exit 2; }
REPO="$(pwd)"
HERE="$REPO/docs/research/runs/s1b/b_lab/pf/tradeoffs"
PFT=/root/pft
OUT="$PFT/out"
BR="claude/s1b-pf-tradeoffs-part$P"
W="$PFT/push"
export PFT_FILE=lab_t.bps
A=(--repo "$REPO" --engine "$REPO/engine/target/release/search" --pe "$PFT/pe" --out "$OUT")
[ -f "$OUT/files.json" ] || { echo "STOP: run setup_tr.sh first"; exit 2; }

# The push worktree: an orphan branch with shards/ only (it continues the remote's if there is one).
if [ ! -d "$W" ]; then
  if git ls-remote --exit-code origin "$BR" >/dev/null 2>&1; then
    git fetch -q origin "$BR" && git worktree add -q -B "$BR" "$W" "origin/$BR"
  else
    git worktree add -q --detach "$W" HEAD && (cd "$W" && git checkout -q --orphan "$BR" && git rm -rfq .)
  fi
fi
# A container that was replaced starts with an empty OUT: the shards already pushed count as done.
if [ -d "$W/shards" ]; then cp -n "$W/shards/"* "$OUT/" 2>/dev/null || true; fi

push() {
  mkdir -p "$W/shards"
  for d in "$OUT"/e-*.done.json "$OUT"/t-*.done.json; do
    [ -f "$d" ] || continue
    n="$(basename "$d" .done.json)"
    [ -f "$W/shards/$n.done.json" ] && continue
    cp "$OUT/$n".* "$W/shards/"
  done
  (cd "$W" && git add -A shards && if ! git diff --cached --quiet; then
     git commit -q -m "S_pf trade-offs, part $P: $(ls shards/*.done.json | wc -l) shards"
     for i in 1 2 3 4; do git push -q -u origin "$BR" && break; sleep $((2 ** i)); done
   fi)
}

(python3 "$HERE/run_tr.py" e "${A[@]}" --skip "$HERE/results/split_e.txt" --part "$P/4" --slots 2 \
  && python3 "$HERE/run_tr.py" t "${A[@]}" --part "$P/4" --slots 1 \
  && touch "$OUT/part$P.finished") &
RUN=$!
last=$(date +%s)
while kill -0 "$RUN" 2>/dev/null; do
  sleep 30
  if [ $(( $(date +%s) - last )) -ge 1800 ]; then push; last=$(date +%s); fi
done
wait "$RUN"; rc=$?
push
if [ "$rc" -eq 0 ] && [ -f "$OUT/part$P.finished" ]; then echo "PART $P FINISHED"; else echo "PART $P STOPPED (exit $rc; see $OUT/*.failed.json and $OUT/steps.jsonl)"; fi

#!/bin/bash
# The match of README.md, part 3. L=folder of lab.sh, X=folder of the programs, OURS and TABLES: our file and its card tables, LEAF: its leaf
# tables, PATCH: its patch, or several with a space between, each an arm. READ, COPIES_SEED, WEAK_SEED: other reading rules of the file, other cards. A table that is there is kept. WHO: "search" (search, search near, and knows where strangers sit) or "patch"; both sit
# at the same tables with the same cards, so it doesn't matter that they are played apart. FOLDER: where the rows go (by itself WHO).
set -uo pipefail
L=${L:?}; X=${X:?}; T=${T:-4}; WHO=${WHO:?}; OUT=$L/match/${FOLDER:-$WHO}; mkdir -p "$OUT"
R="read=${READ:-never-all-in+near-all-in}&map=1"
O="blueprint:${OURS:?}?tables=${TABLES:?}&$R"
F="blueprint:$L/F.bps?tables=$L/k60f&$R"; G="blueprint:$L/G.bps?tables=$L/k60g&$R"
if [ "$WHO" = search ]; then
  S="pfsearch:$OURS?tables=$TABLES&$R&pf-leaf=${LEAF:?}"; ARMS="$S;$S&pf-trigger=0.25"; KF=";borrow:$O|$F&when=pre.foreign"; KG=";borrow:$O|$G&when=pre.foreign"
else
  ARMS=; for p in ${PATCH:?}; do ARMS+="${ARMS:+;}patched:$O|$p"; done; KF=; KG=
fi
at() { # file, arms, table, seed, numbers, hands a number
  [ -s "$OUT/$1.jsonl" ] && return
  "$X/preflop_forks" --plain "$O" --arms "$2" --table "$3" --seed "$4" --count "$5" --hands "$6" --threads "$T" > "$OUT/one" 2> "$OUT/$1.err" && mv "$OUT/one" "$OUT/$1.jsonl" && rm "$OUT/$1.err" && echo "$(date -u +%FT%TZ) $1" >> "$OUT/steps.txt" || echo "$(date -u +%FT%TZ) $1 FAILED" >> "$OUT/steps.txt"
}
for part in ${PARTS:-copies F weak F2 G G2}; do
  case $part in
    copies) at copies-five "$ARMS" strong:same "${COPIES_SEED:-1319023}" 40 1000;;
    F) for s in five lone; do at F-$s "$ARMS$KF" "$([ $s = five ] && echo strong || echo lone):$F" 1319021 "${N:-300}" 1000; done;;
    F2) for s in five lone; do at F2-$s "$ARMS$KF" "$([ $s = five ] && echo strong || echo lone):$F" 1319022 "${N:-300}" 1000; done;;
    weak) for k in formula amateur learned; do at $k "$ARMS" $k "${WEAK_SEED:-1319024}" "${W:-1000}" 300; done;;
    G) for s in five lone; do at G-$s "$ARMS$KG" "$([ $s = five ] && echo strong || echo lone):$G" 1319025 "${N:-300}" 1000; done;;
    G2) for s in five lone; do at G2-$s "$ARMS$KG" "$([ $s = five ] && echo strong || echo lone):$G" 1319026 "${N:-300}" 1000; done;;
  esac
done
echo "$(date -u +%FT%TZ) finished" >> "$OUT/steps.txt"

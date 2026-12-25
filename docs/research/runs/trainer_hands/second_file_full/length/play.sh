#!/bin/bash
# The length test's games: play.sh TRAINER CARDS FILES OUT. FILES holds e0/, a20/ and a40/ with their three files each. Every file sits the same
# sessions at each weak kind, and the attackers meet the first and the last file of each training on the same deals.
set -e
T=$1 CARDS=$2 F=$3 OUT=$4
agent() { echo "blueprint:$F/$1/$1-$2.bps?tables=$CARDS&read=never-all-in+near-all-in&map=1"; }
target() { echo "blueprint:$F/$1/$1-$2.bps?read=never-all-in+near-all-in"; }
arms=$(for n in e0 a20 a40; do for r in 1500000 3000000 6000000; do agent $n $r; done; done | paste -sd,)
s=3
for kind in formula amateur learned; do
  "$T" exam play --table $kind --arms "$arms" --sessions "${SESSIONS:-24000}" --seed 1316632 --stream $s > "$OUT/weak-$kind.json"
  s=$((s + 1))
done
for a in ${ATTACKERS-fcpa6}; do for n in e0 a20 a40; do for r in 1500000 6000000; do
  "$T" lbr6 --settings $a --against "$(target $n $r)" --play "$(target e0 6000000)" --players 6 --tables "$CARDS" --deals "${DEALS:-60000}" --seed 1318287 \
    --threads 4 --out "$OUT/$a-$n-$r.json" --deal-rows "$OUT/$a-$n-$r.csv" > /dev/null
done; done; done
echo ended

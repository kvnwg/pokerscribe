#!/bin/bash
# One block of 5,000 rivers of ../../lean_on_several/INSIDE.md on a machine that has played an exam: @rivers TABLE FIRST CHECK [SET], in a tree of INSIDE's kit commit (SET: inside; free, thinker or weak for ../../lean_on_several/FREE.md; whom for ../../strong_map/WHOM.md, attacker for ../../lean_on_several/ATTACKER.md, hands for ../../strong_map/BEFORE.md and turn for ../../lean_on_several/ENDS.md, hand for ../../lean_on_several/BY_HAND.md and mend for its second mend on the river, known for ../../lean_on_several/KNOWN.md (with the job's X=Y word SET=hand for BY_HAND.md's forms), each in a tree that holds it; before for ../../strong_map/BEFORE.md, a whole table, FIRST is 0, and hands for its whole hands, FORMS of them (raised, or "raised on") as the job's X=Y word, FIRST is the number of the first of ten sessions; or more for ../../lean_on_several/MORE_LEAN.md in a tree that knows it). TABLE: outside, second, small, or thinks (../../lean_on_several/THINKING_STRANGER.md, in a tree that knows it).
# Every file is taken by its sha256 from where the exams keep it, and linked into a home of its own (~/queue/rivers), as brake.sh wants it. Before the block 100 practice hands are played, and their row (without its seconds) must have the sha256 CHECK.
set -uo pipefail
TABLE=$1 FIRST=$2 CHECK=$3 WAYS=${4:-inside} H=$HOME/queue/rivers KIT=docs/research/runs/lean_on_several/brake.sh; mkdir -p "$H/bots" "$H/abstraction"
link() { # THERE SHA256 PLACE...: a link to the first place that holds the very file
  local there=$1 sha=$2 x; shift 2
  [ ! -e "$there.$sha" ] || [ ! -e "$there" ] || return 0
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { mkdir -p "$(dirname "$there")"; ln -sfn "$(readlink -f "$x")" "$there"; touch "$there.$sha"; return 0; }; done
  echo "MISSING: $there (sha256 $sha)"; return 1; }
old=("$HOME"/{pieces,told,braver,thinker}-exam)
bot() { link "$H/bots/$1/$2" "$3" "$HOME/bots/$1/strategy.bps" "$HOME/bots/$1/small.bps"; }
cards() { # GROUPS FLOP TURN RIVER
  local x; for x in "${old[@]/%//cards/$1}" "$HOME/abstraction/$1" "$HOME"/*/cards/"$1"; do
    [ -f "$x/river.abs" ] && [ "$(cat "$x"/{flop,turn,river}.abs | sha256sum | cut -d ' ' -f 1)" = "$2" ] && { ln -sfn "$(readlink -f "$x")" "$H/abstraction/$1"; return 0; }; done; echo "MISSING: the card groups $1"; return 1; }
bot five small.bps 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d || exit 1
link "$H/bots/five/big-raises.patch" 53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b "$HOME"/bots/five/*.patch || exit 1
bot second strategy.bps 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64 || exit 1
bot near small.bps 6553e8b360dfb674a0fe019c60f9fe3634ec10a98ce3d149fbf0e708b14c7cb3 || exit 1
bot elder small.bps 83112ee50b1b970311e49048d2976e182406d04ba4098a1490696bb9e4d39c3a || exit 1
bot other small.bps c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b || exit 1
bot coarse small.bps 2b9a8acfe312dd856d0a15c2550d8666623b7ccfb82a164a6f2558e04411344c || exit 1
cards k200 367b49396f256c4df460f376146e0889b4bac9d3f350401877b23f3e7d880871 || exit 1
cards k200-second 60e795798d87d72b9aa477613bafe677cd29979e68f3fcbb790884523ea67bff || exit 1
cards k60n ac776e00192234678cf36412d90bdfe20ba0509dfd648257f4ba0ceeeb8a9033 || exit 1
cards k60e 60bd0a9c6f465df9e82749aedff04ccff6448faeee358f6441b353c2e405ec1d || exit 1
cards k40o f1205efa537393c62595cc27df65e149945be8a55ae92eca6bf198f889d0fcf1 || exit 1
cards k12c 03edd1e889d3e102838b0f2d0393570a794cc2df4b0801133f34afccf1b19a93 || exit 1
if [ "$TABLE" = small ]; then bot stranger strategy.bps ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd && cards k10 385ff040a1befeef9a268887293ae3209e39e216045cf8448e9b66381bde9779 || exit 1; fi
if [ "$TABLE" = outside ]; then
  link "$H/bots/outside/B-small.plcp" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 "${old[@]/%//B/B-small.plcp}" "$HOME/bots/outside/B-small.plcp" "$HOME/exam-four-rows/B/B-small.plcp" || exit 1
  ln -sfn "$(dirname "$(readlink -f "$H/bots/outside/B-small.plcp")")/buckets-200" "$H/bots/outside/buckets-200"; [ -d "$H/bots/outside/buckets-200" ] || { echo "MISSING: the outside bot's card tables"; exit 1; }
fi
build() { # EXAMPLE. Where the disk is nearly full, what older builds left in this tree's own build folder goes first
  [ "$(df -k --output=avail "$PWD" | tail -n 1)" -gt 1200000 ] || (cd engine && cargo clean -q --release)
  (cd engine && cargo build -q --release -p exam --example "$1") || { echo "the engine didn't build"; exit 1; }; }
sum() { python3 -I -c 'import hashlib, json, sys; rows = [json.loads(x) for x in open(sys.argv[1])]; [r.pop(k, None) for r in rows for k in ["seconds", *sys.argv[2:]]]; print(hashlib.sha256("\n".join(sorted(json.dumps(r, sort_keys=True) for r in rows)).encode()).hexdigest())' "$@"; }  # a file's rows without their seconds, and without the other keys named
if [ "$WAYS" = files ]; then # the dear form of ../../lean_on_several/FLOP.md at the hands of the job flop-TABLE-FIRST, whose rows lie on this very machine, or unread on the branch of machine N if a word BRANCH:N follows
  ROWS=$HOME/queue/out/flop-$TABLE-$FIRST/$TABLE-$FIRST.jsonl T=$(mktemp -d) K=docs/research/runs/lean_on_several THEIRS=${5:-}
  if [ ! -s "$ROWS" ] && [ -n "$THEIRS" ]; then
    git fetch -q origin "+refs/heads/${THEIRS%:*}:refs/queue-rows/${THEIRS%:*}" && git show "refs/queue-rows/${THEIRS%:*}:docs/research/runs/queue/rows/flop-$TABLE-$FIRST-${THEIRS##*:}.tar.xz" > "$T/theirs.tar.xz" && tar -xJf "$T/theirs.tar.xz" -C "$T"
    ROWS=$(find "$T" -name "$TABLE-$FIRST.jsonl" | head -n 1)
  fi
  [ -s "$ROWS" ] || { echo "MISSING: the rows of flop-$TABLE-$FIRST"; exit 1; }
  build strong_map
  M=$PWD/engine/target/release/examples/strong_map
  HOME=$H TABLES=second bash $K/flop.sh "$M" "$T" 60 0 36 && HOME=$H bash $K/flop_files.sh "$M" "$T/second-0.jsonl" "$T/files.jsonl" 1323598; got=$(sum "$T/files.jsonl" t)
  [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
  case $TABLE in outside) SEED=1323561;; second) SEED=1323562;; small) SEED=1323563;; esac
  (head -n 40 "$ROWS"; tail -n 1 "$ROWS") > "$T/first.jsonl"; HOME=$H bash $K/flop_files.sh "$M" "$T/first.jsonl" "$OUT/first-$TABLE-$FIRST.jsonl" "$SEED" a || exit 1      # are they the same hands? The reader holds form a of the first 40 decisions against ROWS
  HOME=$H bash $K/flop_files.sh "$M" "$ROWS" "$OUT/files-$TABLE-$FIRST.jsonl" "$SEED" g; [ -s "$OUT/files-$TABLE-$FIRST.jsonl" ]; exit
fi
if [ "$WAYS" = whom ] || [ "$WAYS" = turn ] || [ "$WAYS" = flop ] || [ "$WAYS" = before ]; then # a block of ../../strong_map/WHOM.md (40,000 hands) or ../../lean_on_several/ENDS.md (9,000): FIRST is its number, 0 to 3; flop: 4,000 hands of ../../lean_on_several/FLOP.md, 0 to 5
  build strong_map
  M=$PWD/engine/target/release/examples/strong_map T=$(mktemp -d)
  if [ "$WAYS" = before ]; then
    HOME=$H TABLES=second bash docs/research/runs/strong_map/before.sh "$M" "$T" 20000 200 4000 36; got=$(sum "$T/before-second.jsonl" t)
    [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
    HOME=$H TABLES=$TABLE bash docs/research/runs/strong_map/before.sh "$M" "$OUT"; cat "$OUT/steps.txt"; [ -s "$OUT/before-$TABLE.jsonl" ]; exit
  fi
  if [ "$WAYS" = whom ]; then SIZE=40000; block() { HOME=$H LIKE=no TABLES=$1 bash docs/research/runs/strong_map/whom.sh "$M" - "${@:2}"; }
  elif [ "$WAYS" = flop ]; then SIZE=4000; block() { HOME=$H TABLES=$1 bash docs/research/runs/lean_on_several/flop.sh "$M" "${@:2}"; }
  else SIZE=9000; block() { HOME=$H TABLES=$1 bash docs/research/runs/lean_on_several/turn.sh "$M" "${@:2}"; }; fi
  TRIED=300; [ "$WAYS" != flop ] || TRIED=60
  block second "$T" $TRIED 0 36; got=$(sum "$T/second-0.jsonl" t won squares)      # the last row's two sums are added up in the order in which the threads end, so their last digits differ from run to run
  [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
  block "$TABLE" "$OUT" $SIZE "$FIRST"; cat "$OUT/steps.txt"; [ -s "$OUT/$TABLE-$FIRST.jsonl" ]; exit
fi
# the rows of `forks` without their seconds, which stand in every bot's own part too
sum_forks() { python3 -I -c 'import hashlib, json, sys; rows = [json.loads(x) for x in open(sys.argv[1])]; [x.pop(k, None) for r in rows for x in [r, *r["arms"]] for k in ("seconds", "pricing", "thinking")]; print(hashlib.sha256("\n".join(sorted(json.dumps(r, sort_keys=True) for r in rows)).encode()).hexdigest())' "$@"; }
if [ "$WAYS" = hands ] || [ "$WAYS" = attacker ]; then # FIRST is the first session's number. hands: ten sessions of 300 whole hands of ../../strong_map/BEFORE.md. attacker: 250 sessions of 20 hands of ../../lean_on_several/ATTACKER.md, or SESSIONS of them (TABLE fcpa6)
  build forks
  M=$PWD/engine/target/release/examples/forks T=$(mktemp -d)
  if [ "$WAYS" = hands ]; then
    many=10; block() { HOME=$H TABLES=$1 bash docs/research/runs/strong_map/before_hands.sh "$M" "${@:2}"; }; FORMS="raised on" HANDS=30 PAIRS=20 block second "$T" 0 1 20; tried=$T/hands-second-0.jsonl its=$OUT/hands-$TABLE-$FIRST.jsonl
  else many=${SESSIONS:-250}; block() { HOME=$H bash docs/research/runs/lean_on_several/attacker.sh "$M" "${@:2}"; }; FORMS=0.5 block fcpa6 "$T" 0 2 36; tried=$T/fcpa6-0.jsonl its=$OUT/fcpa6-$FIRST.jsonl; fi
  got=$(sum_forks "$tried"); [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
  FORMS="${FORMS:?FORMS=..., the forms that are asked}" block "$TABLE" "$OUT" "$FIRST" $many; cat "$OUT/steps.txt"; [ -s "$its" ] && [ "$(wc -l < "$its")" = $many ]; exit
fi
if [ "$WAYS" = known ]; then # the flop or the turn of ../../lean_on_several/KNOWN.md: @rivers TABLE FIRST CHECK known flop|turn MANY: so many table numbers of 400 hands from FIRST on
  build known
  STREET=$5 MANY=$6 M=$PWD/engine/target/release/examples/known T=$(mktemp -d) K=docs/research/runs/lean_on_several/known.sh
  HOME=$H ONE_IN=40 TABLES=second THREADS=4 bash $K "$M" "$T" "$STREET" 4 0 36; got=$(sum "$T/$STREET-second-0.jsonl")
  [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
  HOME=$H TABLES=$TABLE THREADS=4 bash $K "$M" "$OUT" "$STREET" "$MANY" "$FIRST"; cat "$OUT/steps.txt"; [ -s "$OUT/$STREET-$TABLE-$FIRST.jsonl" ]; exit
fi
if [ "$WAYS" = hand ]; then # a block of ../../lean_on_several/BY_HAND.md: @rivers TABLE BLOCK CHECK hand flop|turn
  build strong_map
  STREET=$5 M=$PWD/engine/target/release/examples/strong_map T=$(mktemp -d) K=docs/research/runs/lean_on_several/hand.sh; TRIED=60; [ "$STREET" = flop ] || TRIED=300
  HOME=$H TABLES=second bash $K "$M" "$T" "$STREET" $TRIED 0 30; got=$(sum "$T/$STREET-second-0.jsonl" t won squares)
  [ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
  HOME=$H TABLES=$TABLE bash $K "$M" "$OUT" "$STREET" "" "$FIRST"; cat "$OUT/steps.txt"; [ -s "$OUT/$STREET-$TABLE-$FIRST.jsonl" ]; exit
fi
build truth
M=$PWD/engine/target/release/examples/truth T=$(mktemp -d) EACH=1000; [ "$WAYS" != weak ] || EACH=250; [ "$WAYS" != mend ] || EACH=500      # the weak kinds of ../../lean_on_several/FREE.md: twenty tables of weak players a block; mend: ten tables of 500, so that four cores are busy to the end
HOME=$H SHIFT=36 EACH=100 BLOCK=100 THREADS=4 SET=$WAYS bash $KIT "$M" "$T" 100 0 second
got=$(sum "$T/second-0.jsonl")
[ "$got" = "$CHECK" ] || { echo "THE PRACTICE HANDS CAME OUT OTHERWISE: $got"; exit 1; }
HOME=$H THREADS=4 SET=$WAYS EACH=$EACH bash $KIT "$M" "$OUT" 5000 "$FIRST" "$TABLE"; cat "$OUT/steps.txt"
[ -s "$OUT/$TABLE-$FIRST.jsonl" ] && [ "$(wc -l < "$OUT/$TABLE-$FIRST.jsonl")" = $((5000 / EACH)) ]

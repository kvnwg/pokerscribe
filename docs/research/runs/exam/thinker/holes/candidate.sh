#!/bin/bash
# The hole finder on the one bot that sits the exam. One word: `C`, `C5`, either with `-open` behind it, `full`, `D` or `D2`; $0; one command a machine, from the repository's root. The same command goes on after a stop:
#
#   WORD=C MACHINE=1/1 READ=never-all-in+near-all-in+tiny-first FILE=~/bots/big-tree/strategy.bps CARDS=~/bots/k200 bash docs/research/runs/exam/thinker/holes/candidate.sh
#
# C thinks on the river alone: the river 80,000 deals, the turn 6,000, about 2 hours on ONE machine of 4 cores. It needs no `gain`, because it plays as its file before the river.
# C5 is C with blind=0.05 in the place of 0.2: the searcher believes in 5% of "any hand" and not in 20%. As long as C.
# C-open and C5-open are the same bots for somebody whom its council doesn't know, and the finder's opponent is one: the same rows count with and without `-open`.
# D with tiny-first (D-tiny, for D's own exam): the river 40,000 deals, its gain among copies 100,000 hands, the turn 6,000 deals, in this order, about 5 hours on one machine with the faster search (e607d24be). Its own cards:
# seeds 1,319,747 and, for the gain, 1,319,748. The gain is played in ten pieces, so that a stop costs a few minutes.
# five-D (only with tiny-first): D's thinking on the new file `five`, FILE=~/bots/five/strategy.bps, as much as D-tiny. Its own cards: seeds 1,319,947 and, for the gain, 1,319,948.
# full, D2, and D with the old reading: the river 20,000 deals (about 1,500 spots, 13 core hours), the turn 2,000 deals (about 14 core hours), timed before the faster search. Together 7 hours on one machine, 3 and a half on two, 2 and a half on three.
# Give every machine its own part: 1/3, 2/3, 3/3. 5 GB of memory.
# READ: how the bot and its file read sizes that they don't know (without the word: never-all-in+near-all-in, the reading until 26 December). The rows of the reading with tiny-first are called C-tiny, and he may bet one big blind there too.
# First it plays a small spot of practice and refuses to go on if its mark isn't the one below: then the engine, the file, the card groups or the reading are others.
# The rows stay unread until all parts of both streets are there: candidate.py. The seeds are both.sh's, so what was played there of `full` and `D` counts here and isn't played twice.
# STEPS="gain": what the bot wins among copies of its file too, for a reading before the exam's own row of copies is open. MORE=1: twice as many deals, once, if the limit says "between".
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1; export SEED=1319745
: "${WORD:?C, C5, C-open, C5-open, full, D, D2 or five-D}" "${MACHINE:?1/1}" "${FILE:?the strategy file}" "${CARDS:?its card tables}"
export READ=${READ:-never-all-in+near-all-in}; WORD=${WORD%-open}
case $READ in never-all-in+near-all-in) TAG="" ;; never-all-in+near-all-in+tiny-first) TAG="-tiny" ;; *) echo "READ: never-all-in+near-all-in, with or without +tiny-first"; exit 1 ;; esac
FULL="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
case $WORD in C) BOT="over:streets=river&blind=0.2&known=0.01" ;; C5) BOT="over:streets=river&blind=0.05&known=0.01" ;; full) BOT=$FULL ;; D | five-D) BOT="$FULL&known=0.01" ;; D2) BOT="$FULL&known=0.01&only=raises" ;; *) echo "WORD: C, C5, C-open, C5-open, full, D, D2 or five-D"; exit 1 ;; esac
[ "$WORD$TAG" != five-D ] || { echo "five-D: only with the reading +tiny-first"; exit 1; }
case $WORD$TAG in C) MARK=fd349ad37d63 ;; C-tiny) MARK=dec2fce30cb7 ;; C5) MARK=4628c0a5be77 ;; C5-tiny) MARK=014fe5f91aa8 ;; full) MARK=90a6008701bd ;; full-tiny) MARK=7038d6e7b209 ;; D) MARK=dece2dd20c0e ;; D-tiny) MARK=f2f542c966ba ;; D2) MARK=6de5b7c257f2 ;; D2-tiny) MARK=456571bf32e2 ;; five-D-tiny) MARK=59cd2229afe9 ;; esac
[ $WORD$TAG != D-tiny ] || SEED=1319747
[ $WORD$TAG != five-D-tiny ] || SEED=1319947
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p exam --example holes --example forks) || exit 1
export BIN=${BIN:-engine/target/release/examples}
AT="blueprint:$FILE?tables=$CARDS&read=$READ&map=1"
SEEN=$("$BIN/holes" look "$BOT@$AT" "$AT" river 1319760 2 1 60 1 rare=0.01 odd=1bb,1/3,0.6,1.25,2 | python3 -c 'import hashlib, json, sys; print(hashlib.sha256(json.dumps(json.loads(sys.stdin.readline())["spots"]).encode()).hexdigest()[:12])')
[ "$SEEN" = "$MARK" ] || { echo "WRONG BOT: the mark is $SEEN and must be $MARK. Nothing was played"; exit 1; }
echo "$(date -u +%T) the mark is right: $WORD, $READ"
case $WORD$TAG in D-tiny | five-D-tiny) STEPS=${STEPS:-river gain turn} ;; esac
for STEP in ${STEPS:-river turn}; do
  PARTS=$MACHINE; TIMES=$((1 + ${MORE:-0}))
  case $STEP:$WORD$TAG in
    river:D-tiny | river:five-D-tiny) N=80 DEALS=500 ;; turn:D-tiny | turn:five-D-tiny) N=240 DEALS=25 ;; gain:D-tiny | gain:five-D-tiny) N=200 DEALS=500; TIMES=1; [ $MACHINE != 1/1 ] || PARTS=$(seq -f %g/10 10) ;;
    river:C | river:C5 | river:C-* | river:C5-*) N=80 DEALS=1000 ;; turn:C | turn:C5 | turn:C-* | turn:C5-*) N=240 DEALS=25 ;; gain:C*) echo "$WORD needs no gain"; exit 1 ;;
    river:*) N=80 DEALS=250 ;; turn:*) N=80 DEALS=25 ;; gain:*) N=100 DEALS=500; TIMES=1 ;;
    *) echo "STEPS: river, turn, gain"; exit 1 ;;
  esac
  echo "$(date -u +%T) $STEP $WORD"
  (unset BOT C C5 D D2 CHECK PLAIN; [ "$WORD" = full ] || export "${WORD#five-}=1"
   for PART in $PARTS; do NUMBERS=$((N * TIMES)) DEALS=$DEALS NAME=$WORD$TAG MACHINE=$PART bash docs/research/runs/exam/thinker/holes/run.sh "$STEP" || exit 1; done) || exit 1
done
echo "$(date -u +%T) done: commit docs/research/runs/exam/thinker/holes/rows/$WORD$TAG-* unread. Read: candidate.py $WORD$TAG"

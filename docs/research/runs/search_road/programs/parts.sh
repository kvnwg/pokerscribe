# The settings and sizes of ../PLAN.md, for helper.sh and for the main machine. PART names the part; pieces are ROW:FIRST TABLE NUMBER:HOW MANY, 20 hands a number. FROM and TO: a share of `outside` or `strangers`.
LIVE=98/16/s60 LIVE_TURN=48/400/s200 STOP=0.004 HANDS=20 PAIRS=1000
UNTIL=${UNTIL:-2026-12-26T08:50:00Z}            # no new piece after this; a piece takes 5 to 10 minutes and the rows are opened at 09:00 at the latest
pieces() { for ((i = $2; i < $3; i += 50)); do echo "$1:$i:50"; done; }
turns() { for ((i = 0; i < $1; i += 50)); do for r in "${@:2}"; do echo "$r:$i:50"; done; done; }      # several rows turn about
NEEDS_BIG=1
case $PART in
  outside)   NEEDS=B; PIECES=$(pieces outside ${FROM:-0} ${TO:-2000});;
  strangers) NEEDS=other; PIECES=$(pieces strangers ${FROM:-0} ${TO:-1000});;
  weak)      NEEDS=; PIECES=$(turns 1000 formula amateur learned);;
  attackers) NEEDS=; PIECES="$(pieces copies 0 300) wide-t:0:10 $(pieces fcpa6 0 500) wide-t:10:40";;
  explain)   NEEDS=B; PIECES="$(pieces slow-turn 0 200) $(pieces guess 0 300)";;
  files)     NEEDS="B base other"; NEEDS_BIG=; PIECES=$(turns 1000 fine-other coarse);;
  told)      NEEDS=B; PIECES=$(pieces told ${FROM:-1400} ${TO:-2000});;      # first: git apply docs/research/runs/search_road/programs/told.patch
  *) echo "PART: outside, strangers, weak, attackers, explain, files or told"; exit 1;;
esac

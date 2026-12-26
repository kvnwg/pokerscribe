# The settings and sizes of ../PLAN.md, for helper.sh and for the main machine. PART names the part; pieces are ROW:FIRST TABLE NUMBER:HOW MANY, 20 hands a number.
LIVE=98/16/s60 LIVE_TURN=48/16/s60 STOP=0.004 HANDS=20 PAIRS=1000
pieces() { for ((i = $2; i < $3; i += 50)); do echo "$1:$i:50"; done; }
turns() { for ((i = 0; i < $1; i += 50)); do for r in "${@:2}"; do echo "$r:$i:50"; done; done; }      # several rows turn about
case $PART in
  outside)   NEEDS=B; PIECES=$(pieces outside 0 ${OUTSIDE:-2000});;
  strangers) NEEDS=other; PIECES=$(pieces strangers 0 1000);;
  weak)      NEEDS=; PIECES="$(turns 300 formula amateur learned) $(pieces copies 0 300) $(pieces fcpa6 0 500) wide-t:0:10 wide-t:10:40";;
  explain)   NEEDS="B base"; PIECES="$(pieces guess 0 300) $(pieces slow-turn 0 200) $(pieces coarse 0 200)";;
  *) echo "PART: outside, strangers, weak or explain"; exit 1;;
esac

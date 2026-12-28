# The counted hands of docs/research/runs/week_bot/thinkers/README.md. Goes on where it stopped.
. "$(dirname "$0")/names.sh"; O=$S/res/thinkers; mkdir -p $O; cd $S
go() { n=$1; shift; [ -s $O/$n.done ] && return; cp $O/$n.jsonl $O/$n.old 2>/dev/null; $X --plain "$F" "$@" --hands 50 --threads 4 --each no --done $O/$n.jsonl >> $O/$n.jsonl 2>> $O/$n.err && date -u > $O/$n.done; echo "$n: exit $? $(date -u +%H:%M)"; }
go C --arms "$C,$OLD" --table "strong:$WK" --seed 1319841 --count 2000 --pairs 100 --ways own,all
go lone --arms "$C" --table "lone:$WK" --seed 1319842 --count 800 --pairs 100 --ways own,all
go D --arms "$D" --table "strong:$WK" --seed 1319841 --count 1440 --pairs 40 --ways all --whole-from 20
echo all done

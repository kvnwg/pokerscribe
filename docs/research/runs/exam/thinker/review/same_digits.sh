S=/tmp/claude-0/s/572616098997/scratchpad; F=$S/lab/B.bps; at() { echo "blueprint:$1?tables=$S/lab/$2&read=never-all-in+near-all-in&map=1"; }
C="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
Q="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2"
P=$(at $F k10); COUNCIL="council:${P#blueprint:}&$C"
run() { # which table hands count ways arms
  nice -n 5 $S/k-$1/engine/target/release/examples/forks --plain "$P" --arms "$6" --table "$2" --players ${PL:-1316601} --seed 1319419 --hands $3 --first 0 --count $4 --pairs 50 --ways $5 --whole-from 20 --threads 2 2>$S/digits.err
}
strip() { python3 -c "
import json,sys
out=[]
for l in sys.stdin:
    r=json.loads(l); r.pop('seconds',None)
    for a in r['arms']:
        a.pop('thinking',None); a.pop('pricing',None)
    r['each']=[[[x for i,x in enumerate(h) if i!=1] for h in arm] for arm in r['each']]
    out.append((r['number'],json.dumps(r,sort_keys=True)))
for _,x in sorted(out): print(x)"; }
for spec in "formula 100 4 own" "amateur 100 4 own" "learned 100 4 own" "strong:$(at $S/lab/S.bps k10s) 100 4 own,all" "lone:same 60 4 own,all" "folk:tiny 100 4 own"; do
  set -- $spec; A="$COUNCIL,same,cut:$COUNCIL"; T=$1; case $T in folk*) A="$COUNCIL,same";; esac
  PL=1316601; case $T in folk*) PL=1317858;; esac
  for w in old new; do run $w "$T" $2 $3 $4 "$A" | strip > $S/dig-$w.txt; done
  echo "${T%%\?*}: $(wc -l < $S/dig-old.txt) rows, forks $(python3 -c "
import json;print([sum(json.loads(l)['arms'][i]['forks'] for l in open('$S/dig-new.txt')) for i in range(len('$A'.split(',')))])"), $(cmp $S/dig-old.txt $S/dig-new.txt && echo same)"
done
B="both:$COUNCIL|over:$Q@$P"
for spec in "formula 40 2 own" "fcpa6 20 2 own,all"; do set -- $spec; [ $1 = fcpa6 ] && A="$B" || A="$COUNCIL,$B"
  for w in old new; do run $w "$1" $2 $3 $4 "$A" | strip > $S/dig-$w.txt; done
  echo "$1 with search: $(wc -l < $S/dig-old.txt) rows, forks $(python3 -c "
import json;print([a['forks'] for l in open('$S/dig-new.txt') for a in json.loads(l)['arms']])"), $(cmp $S/dig-old.txt $S/dig-new.txt && echo same)"
done; date -u

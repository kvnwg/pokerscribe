"""Where the notes on a player move: jumps.py TRACK [1 for the weak ones]. One row per hand (room --track --every 1). STRONG_TABLES.md, "What makes a seat climb"."""
import csv,sys,math
from collections import defaultdict
from statistics import mean,pstdev
rows=[r for r in csv.DictReader([x for x in open(sys.argv[1]) if not x.startswith('#')]) if r['weak']==(sys.argv[2] if len(sys.argv)>2 else '0')]
by=defaultdict(dict)
for r in rows: by[(r['arm'],r['session'],r['player'])][int(r['hand'])]=r
inc=[]
for k,h in by.items():
    for n in range(0,299):
        a,b=h[n],h[n+1]
        inc.append((k,float(b['sure'])-float(a['sure']),a['did'],int(b['shown'])-int(a['shown'])))
x=[i[1] for i in inc]; print(f"{len(by)} players, {len(x)} hands: mean {mean(x):+.4f} a hand, sd {pstdev(x):.3f}; after 299 hands luck alone spreads the seats by {pstdev(x)*math.sqrt(299):.1f}, seen {pstdev([float(h[299]['sure']) for h in by.values()]):.1f}")
# does a seat that climbs in the first half climb in the second?
first=[float(h[150]['sure']) for h in by.values()]; second=[float(h[299]['sure'])-float(h[150]['sure']) for h in by.values()]
mf,ms=mean(first),mean(second); print(f"correlation of the first and the second half: {sum((a-mf)*(b-ms) for a,b in zip(first,second))/len(first)/pstdev(first)/pstdev(second):+.2f}")
groups=defaultdict(list)
for _,d,did,shown in inc:
    g=('shown' if shown else 'not shown')+(', only before the flop' if '/' not in did else ', after the flop too') if did.strip('f/') else 'folded at once' if did else 'no move'
    groups[g].append(d)
tot=sum(v*v for v in x)
for g,v in sorted(groups.items()): print(f"  {g:36} {100*len(v)/len(x):5.1f}% of the hands, mean {mean(v):+.3f}, brings {sum(v)/len(by):+6.2f} a player, {100*sum(a*a for a in v)/tot:4.0f}% of the scatter")
up=sorted(x,reverse=True); print("the largest 1%% of the steps up bring %+.1f a player, the largest 1%% down %+.1f"%(sum(up[:len(x)//100])/len(by),sum(up[-(len(x)//100):])/len(by)), "the largest up", [round(v,1) for v in up[:4]])
lines=defaultdict(list)
for _,d,did,shown in inc: lines[did+(' S' if shown else '')].append(d)
big=sorted(((sum(v)/len(by),len(v),mean(v),k) for k,v in lines.items() if len(v)>=30),reverse=True)
print("lines that push most up:", "; ".join(f"{k} {s:+.2f} a player ({n}x {m:+.2f})" for s,n,m,k in big[:7])); print("most down:", "; ".join(f"{k} {s:+.2f} ({n}x {m:+.2f})" for s,n,m,k in big[-5:]))

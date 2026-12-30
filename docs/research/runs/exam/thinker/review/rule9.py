"""The reviewer's own reading of the rule 9 row (`thinker` on big-tree among five of the outside bot), from the raw numbers alone.
  python3 rule9.py big-tree-among-outside-1318982.jsonl.gz     (claude/search-road-1, docs/research/runs/exam/thinker/results/)"""
import gzip,json,math,sys
import numpy as np
L=[json.loads(l) for l in gzip.open(sys.argv[1])]
N=sum(r['hands'] for r in L)
def say(x): return f"{x.mean():+.2f} +- {x.std(ddof=1)/math.sqrt(len(x)):.2f}"
f=np.array([r['arms'][0]['ways'][2]/r['hands'] for r in L]); c=np.array([r['arms'][0]['chips']/r['hands'] for r in L])
print('forks',say(f),' chips',say(c),' apart',say(f-c)); h=len(L)//2
print('first half',say(f[:h]),' second half',say(f[h:]),' in parts of 100 numbers',np.round(f.reshape(-1,100).mean(1),1))
P,E=(np.array([x[k] for r in L for x in r['each'][0]])/100 for k in (0,2)); o=np.argsort(-abs(E)); v=E**2
print(f"spread a hand {math.sqrt(v.sum()/N):.2f} bb, the ten largest hold {v[o[:10]].sum()/v.sum():.0%} of the noise; without the 50 largest hands {E[o[50:]].sum()/N*100:+.2f}")
for lo,hi in ((0,5),(5,10),(10,20),(20,1e9)): m=(P>=lo)&(P<hi); print(f"pots from {lo} bb: {m.sum()/N:.1%} of the hands, {E[m].sum()/N*100:+.2f}")
w=np.minimum(1,P/20); print(f"small pots looked at less often (from 20): the variance x{(v/w).sum()/v.sum():.1f}, for {w.mean():.0%} of the thinking hands")

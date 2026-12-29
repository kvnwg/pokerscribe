import sys, itertools
import numpy as np
from tryout import Dump, product, finish, bits
d=Dump("rows/read-Bk.jsonl","dump/Bk",["e0","S","L1","L3","f00","g20s","g20t","g20u","g20v","g200"])
def fin(ps,b=0): return finish(product(ps),b)
sets={"ours":[1],"S":[2],"L1":[3],"L3":[4],"f00":[5],"ours+f00 (same groups)":[1,5],"ours+S":[1,2],"ours+L1":[1,3],"ours+S+L1":[1,2,3],"ours+S+L1+L3":[1,2,3,4],"ours+S+L1+L3+f00":[1,2,3,4,5],
 "ours blurred, 200 groups":[10],"ours blurred, 4 x 20":[6,7,8,9],"ours + blurred 20s":[1,6],"ours + all blurred":[1,6,7,8,9,10]}
o=[np.argsort(r["strong"]) for r in d.rivers]; T=[]
for r in d.rivers:
    t=product(r["p"][:,0]); T.append(t/t.sum())
pot=np.array([r["pot"] for r in d.rivers],float); w=pot/pot.sum()
base=None
for name,k in sets.items():
    G=[fin(r["p"][:,k].mean(axis=1)) for r in d.rivers]
    gap=np.array([(np.cumsum(g[i]-t[i])**2).mean() for g,t,i in zip(G,T,o)])*1000
    l1=np.array([abs(g-t).sum()/2 for g,t in zip(G,T)])
    if base is None: base=gap
    diff=w*(gap-base)*len(w)
    print(f"{name:28s} gap {w@gap:5.1f} (against ours {diff.mean():+.1f} ± {diff.std()/len(w)**.5:.1f})   share of hands misplaced {w@l1:.3f}")

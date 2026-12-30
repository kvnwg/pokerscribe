"""Where ruler and chips part, from the rows that hold their single hands (exams FIVE and FOUR, weak tables): by hand number and by the pot on the flop."""
import os,sys
import numpy as np
from exam import load
S=os.environ['OUT']+'/'; K=('formula','amateur','learned')
cuts={'hands 1 to 30':lambda h:h[:,5]<30,'hands 31 to 100':lambda h:(h[:,5]>=30)&(h[:,5]<100),'hands 101 to 300':lambda h:h[:,5]>=100,'over before the flop, or no turn there':lambda h:h[:,4]==0}
of=lambda lo,hi:(lambda h:(h[:,4]>0)&(h[:,4]>=lo*100)&(h[:,4]<hi*100))
cuts.update({'flop pot under 5 blinds':of(0,5),'5 to 10':of(5,10),'10 to 20 (counted up to twice)':of(10,20),'20 and more (every one looked at)':of(20,1e9)})
def fig(x): x=np.asarray(x); return x.mean(),x.std(ddof=1)/len(x)**.5
def mean(fs): return sum(f[0] for f in fs)/len(fs),sum(f[1]**2 for f in fs)**.5/len(fs)
D={}
for ex in('rows','rows-FOUR'):
  for k in K:
    for t in '12':
      R=load(S+ex,f'{k}-{t}').values(); D[ex,k,t]=[[np.array(r['each'][i]).reshape(-1,6) for i in(0,1,3)] for r in R]
print('| Hands | formula | amateur | learned | all three |')
for n,c in cuts.items():
  out=[]
  for k in K:
    per=[]
    for ex in('rows','rows-FOUR'):
      per.append(mean([fig([np.mean([(h[c(h),2]-h[c(h),3]).sum()/300 for h in s]) for s in D[ex,k,t]]) for t in '12']))
    w=[1/p[1]**2 for p in per]; out.append((sum(p[0]*x for p,x in zip(per,w))/sum(w),sum(w)**-.5))
  out.append(mean(out)); print('|',n,'|',' | '.join(f'{a:+.2f} ± {b:.2f}' for a,b in out),'|')

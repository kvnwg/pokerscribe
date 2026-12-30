"""Does the ruler stretch a lead, whichever way it points? The gap as a share of the lead, over every run that stands by itself."""
import os,sys
R=[] # name, lead by the ruler, gap, error
import os,sys
import numpy as np
from exam import load
S=os.environ['OUT']+'/'; K=('formula','amateur','learned')
def fig(x): x=np.asarray(x); return x.mean(),x.std(ddof=1)/len(x)**.5
def mean(fs): return sum(f[0] for f in fs)/len(fs),sum(f[1]**2 for f in fs)**.5/len(fs)
for ex in('rows','rows-FOUR'):
    for k in K:
        L=[];G=[]
        for t in '12':
            r=list(load(S+ex,f'{k}-{t}').values()); a=(0,1,3)
            L.append(fig([np.mean([x['arms'][i]['ways'][1] for i in a])/300 for x in r])); G.append(fig([np.mean([x['arms'][i]['ways'][1]-x['arms'][i]['chips'] for i in a])/300 for x in r]))
        R.append((ex+' '+k,mean(L)[0],*mean(G)))
    for c in('check-bad',):
        r=list(load(S+ex,c).values()); w=1 if any(x['arms'][0]['ways'][1] for x in r) else 2
        R.append((ex+' '+c,fig([x['arms'][0]['ways'][w]/300 for x in r])[0],*fig([(x['arms'][0]['ways'][w]-x['arms'][0]['chips'])/300 for x in r])))
R+=[('review formula',-14.8,-1.9,2.9),('review amateur',-36.8,-5.7,3.4),('review learned',-19.3,-2.4,3.0),('ruler.py formula',16.47,-2.17,6.58)]
R+=[('room formula',41.43,-.17,1.43),('room amateur',18.25,-.77,1.55),('room learned',28.21,-.52,1.50)]
def beta(rs): d=sum(l*l/e/e for _,l,g,e in rs); return sum(l*g/e/e for _,l,g,e in rs)/d,d**-.5
import json,csv
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
for k in K:
    r=[json.loads(l) for l in open(f'{S}big-{k}.jsonl') if l.strip()]; r=[x for x in r if 'arms' in x]
    R.append(('big '+k,fig([x['arms'][0]['ways'][2]/300 for x in r])[0],*fig([(x['arms'][0]['ways'][2]-x['arms'][0]['chips'])/300 for x in r])))
for ex in('rows','rows-FOUR'):
    r=list(load(S+ex,'check-weak').values()); w=1 if any(x['arms'][0]['ways'][1] for x in r) else 2
    R.append((ex+' check-weak',fig([x['arms'][0]['ways'][w]/300 for x in r])[0],*fig([(x['arms'][0]['ways'][w]-x['arms'][0]['chips'])/300 for x in r])))
r=list(csv.DictReader(open(S+'room/exam_thinker_results_part-5_rows/sharp-weak.csv'))); R.append(('sharp-weak',fig([float(x['forks'])/300 for x in r])[0],*fig([(float(x['forks'])-float(x['chips']))/300 for x in r])))
from second import load as br
_,b,_,_=br(os.environ['ROWS']); B=[]
for c in('check-bad','check-weak'):
    r=list(b[c].values()); w=2 if any(x['arms'][0]['ways'][2] for x in r) else 1; R.append(('braver '+c,fig([x['arms'][0]['ways'][w]/300 for x in r])[0],*fig([(x['arms'][0]['ways'][w]-x['arms'][0]['chips'])/300 for x in r])))
for k in K:
    L=[];G=[]
    for t in '12':
        r=list(b[f'{k}-{t}'].values()); L.append(fig([np.mean([x['arms'][i]['ways'][1] for i in(0,1)])/300 for x in r])); G.append(fig([np.mean([x['arms'][i]['ways'][1]-x['arms'][i]['chips'] for i in(0,1)])/300 for x in r]))
    B.append(('braver '+k,mean(L)[0],*mean(G)))
print()
for n,l,g,e in R+B: print(f'{n:24} lead {l:+7.2f} gap {g:+6.2f} ± {e:4.2f}  toward a larger lead {(g if l>0 else -g)/e:+.1f} errors')
f=lambda n,x:print(f'{n}: {100*beta(x)[0]:+.1f} ± {100*beta(x)[1]:.1f} parts in 100')
rm=[r for r in R if 'room' in r[0]]; ru=[r for r in R if 'room' not in r[0]]
f('the exam\'s ruler before the braver weak tables',ru); f('the room',rm); f('braver, weak tables',B); f('ruler, all',ru+B); f('all',R+B)

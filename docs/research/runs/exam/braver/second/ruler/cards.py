"""Which runs share cards: two sessions in which the plain file won exactly the same."""
import json,os,sys,glob,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from exam import load
from second import load as br
O=os.environ['OUT']+'/'; runs={}
for ex in('rows','rows-FOUR'):
    for p in [f'{k}-{t}' for k in('formula','amateur','learned') for t in '12']+['check-bad','check-weak']: runs[ex+' '+p]={r['file'] for r in load(O+ex,p).values()}
_,b,_,_=br(os.environ['ROWS'])
for p,r in b.items():
    if p.split('-')[0] in('formula','amateur','learned','check'): runs['braver '+p]={x['file'] for x in r.values()}

n=list(runs)
print("pairs with more than one session in ten alike:",[(a,c,len(runs[a]&runs[c]),len(runs[a]),len(runs[c])) for i,a in enumerate(n) for c in n[i+1:] if len(runs[a]&runs[c])>.1*min(len(runs[a]),len(runs[c]))])

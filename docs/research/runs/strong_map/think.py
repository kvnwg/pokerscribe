import json,sys,math
from collections import defaultdict
for f in sys.argv[1:]:
    h=defaultdict(lambda: defaultdict(float)); N=0; miss=0; used=0
    for l in open(f):
        x=json.loads(l)
        if x.get('done'): N=x['hands']; continue
        if 'b' not in x: continue
        d=0.; bad=0.
        for p,b,v in zip(x['p'],x['b'],x['v']):
            if v is None: bad+=abs(b-p); continue
            d+=(b-p)*v
        miss+=bad; used+=1
        for k in ('all',x['street'],'facing' if x['call']>0 else 'nothing'): h[k][x['hand']]+=d
    print(f.split('/')[-1],'hands',N,'decisions',used,'share of moves without a figure %.4f'%(miss/max(used,1)))
    for k,g in h.items():
        s=sum(g.values()); q=sum(a*a for a in g.values()); m=s/N
        print('  thinking over the file,',k,'%+.2f ± %.2f'%(100*m,100*math.sqrt((q/N-m*m)/N)))

import csv,glob,sys,numpy as np
O=sys.argv[1]; who=sys.argv[2] if len(sys.argv)>2 else 'trap-all'
def rows(n):
    d={}
    for f in glob.glob(f'{O}/{n}_{who}_*.csv'):
        for r in csv.DictReader(open(f)): d[int(r['deal'])]=float(r['all_in_equity'])/int(r['hands'])/100
    return d
P=rows('plain'); D={n:rows(n) for n in ('gives6','small1','stabs10','stabs100','storms100','station')}; D={k:v for k,v in D.items() if v}
one=lambda v:'%+.3f ± %.3f'%(v.mean(),v.std(ddof=1)/len(v)**.5)
print('plain files',len(P),one(np.array(list(P.values()))),'big blinds a hand')
for n,d in D.items():
    k=sorted(set(d)&set(P)); print('%-10s strike %s (%d deals)'%(n,one(np.array([d[x]-P[x] for x in k])),len(k)),' less '.join(['']) , {m:one(np.array([d[x]-e[x] for x in k if x in e])) for m,e in D.items() if m in('gives6','small1') and m!=n})

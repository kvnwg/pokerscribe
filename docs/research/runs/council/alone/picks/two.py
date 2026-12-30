import sys,numpy as np; from importlib import import_module
import csv,glob
def rows(O,n,who):
    d={}
    for f in glob.glob(f'{O}/{n}_{who}_*.csv'):
        for r in csv.DictReader(open(f)): d[int(r['deal'])]=float(r['all_in_equity'])/int(r['hands'])/100
    return d
if __name__=='__main__':
    O,a,b=sys.argv[1:4]
    for who in ('trap-all','trap6'):
        x,y=rows(O,a,who),rows(O,b,who); k=sorted(set(x)&set(y)); v=np.array([x[i]-y[i] for i in k]); s=[v[np.array([i//200==j for i in k])].mean().round(2) for j in sorted({i//200 for i in k})]
        print(who,a,'less',b,'%+.3f ± %.3f'%(v.mean(),v.std(ddof=1)/len(v)**.5),len(k),s, a,'%+.3f'%np.mean([x[i] for i in k]),b,'%+.3f'%np.mean([y[i] for i in k]))

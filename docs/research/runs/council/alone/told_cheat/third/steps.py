"""Looked at, not a tool: the steps of the sureness hand by hand, of weak players and of the cheat in costume, and the share of hands over other lines (paths.pkl: the H lines of ../purse/'s books). README.md here."""
import pickle,glob,csv
from statistics import mean
L='ROWS/'
P=pickle.load(open(L+'paths.pkl','rb'))
weak={}
for t,p in P.items():
    kind=t.split('-')[1]; n=int(t[1])
    for s in {s for s,_ in p}:
        top=sorted(((p[s,i][-1],i) for i in range(1,6) if (s,i) in p),reverse=True)[:n]
        weak.setdefault(kind,[]).extend(p[s,i] for _,i in top)
cost={}
for w in ('small-0.04','five-0.04','small-0.1'):
    for f in glob.glob(L+f'costume/{w}/*/0/*.csv'):
        if 'moves' in f: continue
        by={}
        for r in csv.DictReader(open(f)): by.setdefault(r['session'],[]).append(float(r['sure']))
        cost.setdefault(w,[]).extend(by.values())
def capped(v,c):
    out=[0.0]; 
    for a,b in zip(v,v[1:]): out.append(out[-1]+min(c,b-a))
    return out
def share(vs,c,r):
    n=k=0
    for v in vs:
        u=capped(v,c)
        for h,x in enumerate(u): n+=1; k+= x>=2.94+r*h
    return k/n
names=list(weak)+list(cost); allv={**weak,**cost}
print('cap rise '+' '.join(n.rjust(10) for n in names))
for c in (99,1.0,0.5,0.3,0.2):
    for r in (0.04,0.0,0.1):
        print(f'{c:4} {r:4} '+' '.join(f'{share(allv[n],c,r):.0%}'.rjust(10) for n in names))
# steps
for n in names:
    d=[b-a for v in allv[n] for a,b in zip(v[40:],v[41:])]
    d.sort(); m=len(d)
    print(n,'mean',round(mean(d),3),'over +0.05',round(sum(x>.05 for x in d)/m,2),'q',[round(d[int(q*m)],2) for q in (.1,.25,.5,.75,.9,.95)])
print('--- strong strangers at the mixed tables (everybody who is not among the 2 or 3 surest), weak ones, trap-all')
strong=[]
for t,p in P.items():
    n=int(t[1])
    for s in {s for s,_ in p}:
        rest=sorted(((p[s,i][-1],i) for i in range(1,6) if (s,i) in p),reverse=True)[n:]
        strong+= [p[s,i] for _,i in rest]
allw=[v for k in weak.values() for v in k]
def tr(pat):
    out=[]
    for f in glob.glob(L+pat):
        if 'moves' in f: continue
        by={}
        for r in csv.DictReader(open(f)): by.setdefault(r['session'],[]).append(float(r['sure']))
        out+=by.values()
    return out
ta=tr('loud/small/0/bits*.csv')
for c,r in ((99,.04),(1.5,0),(1,0),(1,.02),(1,.04)):
    print(c,r,'strong',f'{share(strong,c,r):.1%}','weak',f'{share(allw,c,r):.1%}','trap-all',f'{share(ta,c,r):.0%}')
# late in the evening only

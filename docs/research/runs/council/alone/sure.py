"""What the council's choices were worth, by how sure it was: python3 sure.py LOG... For each open decision: the least `sure` of the players still in, and the price of its choice over the file's move."""
import sys,statistics as st,collections,os
def read(path):
    D=[]; d=None
    for l in open(path):
        h,_,r=l.rstrip('\n').partition(',')
        if h=='D':
            first,*pl=r.split(';'); x=first.split(',')
            d=dict(session=int(x[1]),hand=int(x[2]),street=int(x[4]),live=int(x[5]),home=x[10],chosen=x[11],sure=min(float(p.split(',')[1]) for p in pl),paid=min(float(p.split(',')[2]) for p in pl),hands=min(int(p.split(',')[0]) for p in pl),price={})
            D.append(d)
        elif h=='C':
            x=r.split(','); d['price'][x[0]]=float(x[1])
    return D
cuts=[(-9e9,2.944),(2.944,4.595),(4.595,6.907),(6.907,9.21),(9.21,15),(15,30),(30,9e9)]
for p in sys.argv[1:]:
    D=read(p); S={d['session'] for d in D}; per=len(S)*3
    print(os.path.basename(p),'sessions',len(S),'open decisions',len(D),'changed',sum(d['home']!=d['chosen'] for d in D))
    for a,b in cuts:
        x=[d for d in D if a<=d['sure']<b]; c=[d for d in x if d['home']!=d['chosen']]
        g=[d['price'].get(d['chosen'],0) for d in c]
        if x: print(f'  sure {a if a>-1e9 else "":>6} to {b if b<1e9 else "":>6}: open {len(x):5} changed {len(c):4}  worth {sum(g)/per:+7.2f} bb/100 ± {(sum(v*v for v in g))**.5/per:5.2f}')

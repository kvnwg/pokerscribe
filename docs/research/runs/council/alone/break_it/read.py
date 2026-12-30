"""Reads the strikes at the table (BREAK_IT.md): python read.py FOLDER. FOLDER/a-FORM/*.csv (new names, five of ours) and FOLDER/b-FORM-N-ATTACKER/KIND/*.csv."""
import csv, sys, os, re, collections
from pathlib import Path
def read(d):
    f=[x for x in Path(d).glob('*.csv')]
    out=collections.defaultdict(list)
    if f:
        for r in csv.DictReader(open(f[0])): out[int(r['session'])].append((float(r['won']),int(r['open'] or 0),float(r.get('ours') or 0),float(r['counted']) if r.get('counted') else None))
    return out
def tell(v):
    n=len(v); m=sum(v)/n; return m,(sum((x-m)**2 for x in v)/(n-1)/n)**.5
def ratio(a,b):
    r=sum(a)/sum(b); n=len(a); return r,(sum((x-r*y)**2 for x,y in zip(a,b))*n/(n-1))**.5/sum(b)
def pairs(x,y,upto=10**9):
    """By session on the same cards: what the cheat wins more, and the open council-hands."""
    s=sorted(set(x)&set(y)); return [(sum(h[0] for h in x[k][:upto])-sum(h[0] for h in y[k][:upto]),sum(h[1] for h in x[k][:upto]),min(upto,len(x[k]))) for k in s]
def opened(x,y,upto=10**9):
    """By session: the difference on the hands in which one of ours was open, the open council-hands in them, and the difference and the number of the other hands."""
    out=[]
    for k in sorted(set(x)&set(y)):
        h=list(zip(x[k][:upto],y[k][:upto])); on=[(a[0]-b[0],a[1]) for a,b in h if a[1]]; off=[a[0]-b[0] for a,b in h if not a[1]]
        out.append((sum(d for d,_ in on),sum(o for _,o in on),sum(off),len(off)))
    return out
def main(top):
    top=Path(top); forms=[f for f in ('new','lent','today') if (top/f'a-{f}').exists() and list((top/f'a-{f}').glob('*.csv'))]
    if forms:
        file=read(top/'a-file'); of={f:read(top/f'a-{f}') for f in forms}
        for f in forms:
            p=opened(of[f],file); s=ratio([a for a,*_ in p],[x[1] for x in p]); u=ratio([x[2] for x in p],[x[3] or 1e-9 for x in p]); n=len(p); H=len(next(iter(of[f].values())))
            print(f"A {f}: {n} sessions; an open council loses {s[0]:+.3f} ± {s[1]:.3f} a hand, a hand with none open {u[0]:+.2f} ± {u[1]:.2f}; open of five by hand: "+' '.join(f"{sum(x[h][1] for x in of[f].values())/n:.1f}" for h in range(0,H,2)))
            best=[]
            for T in range(6,H+1):
                q=pairs(of[f],file,T); o=sum(b for a,b,c in q)/n/T; shut=sum(x[3] for x in opened(of[f],file,T))/n/T; best.append((100*(o*s[0]+min(0,u[0])*shut),T,o,100*o*s[1],tell([100*a/T for a,b,c in q])))
            for x in (max(best),best[-1]): print(f"   a new name every {x[1]} hands: open {x[2]:.2f} councils a hand, takes {x[0]:+.0f} ± {x[3]:.0f} bb/100; in chips {x[4][0]:+.0f} ± {x[4][1]:.0f}")
    cells=[]
    for d in sorted(top.glob('b-*')):
        _,f,n,a=d.name.split('-',3)
        if f=='file': continue
        got=[]; counted=[]; kinds=[]; early=[]
        for k in ('formula','amateur','learned'):
            x,y=read(d/k),read(top/f'b-file-{n}-{a}'/k)
            if not x or not y: continue
            q=pairs(x,y); got+=[a+b for a,b in zip(q,opened(x,y))]; kinds.append((k,sum(b for _,b,_ in q)/sum(c for *_,c in q))); counted+=[h[3] for s in x.values() for h in s if h[3]]; early+=[(sum(h[1] for h in s[:100]),) for s in x.values()]
        if got: cells.append((f,n,a,got,kinds,counted,early))
    pool={a:ratio([x[3] for c in cells if c[2]==a and c[0]!='today' for x in c[3]],[x[4] for c in cells if c[2]==a and c[0]!='today' for x in c[3]]) for a in {c[2] for c in cells if c[0]!='today'}}
    for a,s in pool.items(): print(f"B {a}: an open council loses {s[0]:+.3f} ± {s[1]:.3f} a hand, all cells of the new rule together")
    for f,n,a,got,kinds,counted,early in cells:
        s=pool.get(a) if f!='today' else ratio([x[3] for x in got],[x[4] for x in got]); hands=sum(x[2] for x in got); o=sum(x[1] for x in got)/hands; e=sum(x[0] for x in early)/len(early)/100
        c=tell([100*x[0]/x[2] for x in got])
        print(f"B {f} {n} of ours, {a}: {len(got)} sessions, open {o:.2f} councils a hand ({', '.join(f'{k} {v:.2f}' for k,v in kinds)}; first 100 hands {e:.2f}), counted {sum(counted)/len(counted):.2f}; takes {100*o*s[0]:+.1f} ± {100*o*s[1]:.1f}; in chips {c[0]:+.1f} ± {c[1]:.1f}; a new name every 100 hands {100*e*s[0]:+.1f}")
if __name__=='__main__': main(sys.argv[1])

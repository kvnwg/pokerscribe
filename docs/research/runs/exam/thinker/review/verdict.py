"""What the plan's rules say about a bad bot, from the reviewer's rows: python3 verdict.py FOLDER ARM      (ARM 0: cut, 1: pure)
The even table numbers are test 1, the odd ones test 2. The file sits against itself in the first step, so that step is exactly 0 here."""
import json,math,os,sys
import numpy as np
D,K=sys.argv[1],int(sys.argv[2])
def row(n):
    p=f"{D}/{n}.jsonl"
    if not os.path.exists(p) or os.path.getsize(p)==0: return None
    return np.array([r['arms'][K]['ways'][2]/r['hands'] for r in sorted((json.loads(l) for l in open(p)),key=lambda r:r['number'])])
def ms(x): return x.mean(),x.std(ddof=1)/math.sqrt(len(x))
def pool(rows,cut=slice(None)):
    m=[ms(x[cut]) for x in rows]; return sum(a for a,_ in m)/len(m),math.sqrt(sum(b*b for _,b in m))/len(m)
T={n:row('bad-'+n) for n in ('copies','strangers','formula','amateur','learned','lone','fcpa6','fcpa6-his','wide-t')}
for n,x in T.items(): print(f"{n:10}", 'not played' if x is None else "%+.2f ± %.2f  (%d numbers)"%(*ms(x),len(x)))
def ask(name,tables):
    r=[T[t] for t in tables if T[t] is not None]
    if len(r)<len(tables): return print(name,'waits')
    a,b=pool(r,slice(0,None,2)),pool(r,slice(1,None,2)); print(f"{name}: test 1 {a[0]:+.2f} ± {a[1]:.2f} z {a[0]/a[1]:.1f}, test 2 {b[0]:+.2f} ± {b[1]:.2f} z {b[0]/b[1]:.1f}: {'a clear win' if min(a[0]/a[1],b[0]/b[1])>=2.5 else 'no clear win'}")
def limit(name,x,l,sign=1):
    if x is None: return print(name,'waits')
    m,s=ms(x); bound=sign*m-1.96*s; print(f"{name}: worst {bound:+.2f}, limit {l}: {'holds' if bound>l else 'BROKEN'}")
ask('strong files',('copies','strangers')); ask('weak tables',('formula','amateur','learned'))
limit('strangers alone',T['strangers'],-.75)
for k in ('formula','amateur','learned'): limit(k,T[k],-2)
limit('the other seating (the lone stranger wins less)',T['lone'],-.75,-1)      # his chips count there
for n,l in (('fcpa6',10),('fcpa6-his',10),('wide-t',20)):
    if T[n] is not None: m,s=ms(T[n]); print(f"{n}: he wins {m:+.1f} ± {s:.1f} more from it, limit {l}: {'holds' if m+2.06*s<l else 'BROKEN' if m-2.06*s>l else 'not settled'}")

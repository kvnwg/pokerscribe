# Where the account loses sight of what a weak player gives away: python where.py ROWS HANDS SESSIONS (ACCOUNT.md)
import csv,sys
from collections import defaultdict
from statistics import mean,stdev
rows=list(csv.DictReader(open(sys.argv[1])))
hands=int(sys.argv[2]); sess=int(sys.argv[3]); F=100/(hands*5)
def table(name,f,kinds=('formula','amateur','learned')):
    out=[]
    for k in kinds:
        s=defaultdict(float)
        for r in rows:
            if r['kind']==k: s[r['session']]+=f(r)
        v=[s[str(i)]*F for i in range(sess)]
        out.append((mean(v),stdev(v)/len(v)**.5))
    print(f"{name:62}"+''.join(f"{a:8.1f} ± {b:4.1f}" for a,b in out)+f"   mean {mean(a for a,_ in out):6.1f}")
m=lambda r: float(r['mean']); st=lambda r: float(r['strict']); g=lambda r: float(r['gain']); w=lambda r: float(r['weight'])
print('bb per 100 hands of one weak player')
table('truly given away, all hands',m)
table('strict minus gain, all hands',lambda r: st(r)-g(r))
table('BOOKED TODAY: strict minus gain, shown',lambda r:(st(r)-g(r))*(r['end']=='S'))
table('  strict alone, shown',lambda r:st(r)*(r['end']=='S'))
table('  shown, by the plain difference',lambda r:m(r)*(r['end']=='S'))
table('  shown, plain where strict>0, minus gain',lambda r:((m(r) if st(r)>0 else 0)-g(r))*(r['end']=='S'))
table('  with the weight for our own folds',lambda r:(st(r)-g(r))*(r['end']=='S')*w(r))
for e,n in [('f','the player folded'),('u','we folded last'),('o','another folded last')]:
    table('not shown, '+n+': truly',lambda r:m(r)*(r['end']==e))
    table('not shown, '+n+': strict-gain',lambda r:(st(r)-g(r))*(r['end']==e))
for s,n in enumerate(['before the flop','flop','turn','river']):
    table('truly, '+n,lambda r:m(r)*(r['street']==str(s)))
    table('  booked today, '+n,lambda r:(st(r)-g(r))*(r['street']==str(s))*(r['end']=='S'))
for d,n in [('f','folds'),('c','calls'),('r','raises')]:
    table('before the flop, truly, '+n,lambda r:m(r)*(r['street']=='0' and r['did']==d))
for lo,hi in [(0,.0001),(.0001,.05),(.05,.2),(.2,1.01)]:
    table(f'truly, moves our file makes with chance {lo} to {hi}',lambda r:m(r)*(lo<=float(r['chance'])<hi))
n=defaultdict(set)
for r in rows: n[r['kind'],r['end']].add((r['session'],r['hand'],r['player']))
for k in ('formula','amateur','learned'): print(k,{e:round(len(n[k,e])/(hands*5*sess),3) for e in 'Sfuo'})

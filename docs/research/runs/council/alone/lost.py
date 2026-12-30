"""How often one of five councils takes another for a stranger (log odds of ln 19 or more), and the count m that it then has. python3 lost.py ODDS..."""
import sys,math,collections,os
G=math.log(19)
for p in sys.argv[1:]:
    looks=collections.defaultdict(lambda: collections.defaultdict(dict))
    for l in open(p):
        k,h,us,seat,odds,acc=l.split()[:6]
        looks[int(h)][(int(k),int(us))][int(seat)]=float(odds)
    print(os.path.basename(p))
    for h in sorted(looks):
        n=lost=0; m=collections.Counter(); att=0; ns=set()
        for (k,us),row in looks[h].items():
            ns.add(k)
            mates=[s for s in row if s!=0]
            x=sum(row[s]>=G for s in mates); n+=len(mates); lost+=x
            a=row.get(0,-9)>=G; att+=a
            m[1+len(mates)-x+(0 if a else 1)]+=1
        t=sum(m.values()); inv=sum(c*(1/k**2) for k,c in m.items())/t
        if h in (5,10,20,40,60,80,100,120,150,200,300) or len(looks)<8: print(f'  hand {h:3} sessions {len(ns):3} pairs lost {lost/n:.3f} attacker ruled out {att/t:.2f} count m {dict(sorted(m.items()))}  mean 1/m2 {inv:.4f} (1/25 = 0.04)')

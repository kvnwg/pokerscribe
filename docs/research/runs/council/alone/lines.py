"""Which line tells a strong stranger from a weak player best? lines.py STRONG.track WEAK-KIND.track... : one row per hand (room --track --every 1).
STRONG_TABLES.md, "Which line is best". For each family of lines: the share of the weak players' hands that stay open where the strong stranger's are open as often as said."""
import csv,sys,math,os
from collections import defaultdict
from statistics import mean
def load(path,weak):
    by=defaultdict(dict)
    for r in csv.DictReader([x for x in open(path) if not x.startswith('#')]):
        if r['weak']==weak: by[(r['session'],r['player'])][int(r['hand'])]=(float(r['sure']),int(r['in_it']),int(r['after_flop']),int(r['shown']))
    return [[h[n] for n in range(300)] for h in by.values()]
def capped(h,cap):
    out=[0.0]
    for a,b in zip(h,h[1:]): out.append(out[-1]+min(b[0]-a[0],cap))
    return out
G=math.log(19)
FAM={ # name: function (history, parameter) -> the parameter's margins by hand: open where >= 0
 "higher line (sure=)": lambda h,p:[x[0]-G-p for x in h],
 "rising a hand (rise=)": lambda h,p:[x[0]-G-p*n for n,x in enumerate(h)],
 "rising a hand he is in": lambda h,p:[x[0]-G-4*p*x[1] for x in h],
 "rising a hand he acts in after the flop": lambda h,p:[x[0]-G-7*p*x[2] for x in h],
 "rising with the root of the hands": lambda h,p:[x[0]-G-10*p*math.sqrt(n) for n,x in enumerate(h)],
 "rising a hand, from 1.5": lambda h,p:[x[0]-1.5-p*n for n,x in enumerate(h)],
 "rising a hand, from 1.5, never under 2.94": lambda h,p:[x[0]-max(G,1.5+p*n) for n,x in enumerate(h)],
 "rising a hand, from 0, never under 2.94": lambda h,p:[x[0]-max(G,p*n) for n,x in enumerate(h)],
 "no hand says more than 1, higher line": lambda h,p:[c-G-p for c in capped(h,1.0)],
 "no hand says more than 0.5, higher line": lambda h,p:[c-G-p for c in capped(h,0.5)],
 "no hand says more than 1, rising a hand": lambda h,p:[c-G-p*n for n,c in enumerate(capped(h,1.0))],
}
def share(hs,f,p): return mean(sum(m>=0 for m in f(h,p)[1:])/299 for h in hs)
strong=load(sys.argv[1],'0'); weak={os.path.basename(p)[5:-6]:load(p,'1') for p in sys.argv[2:]}
print("players:",len(strong),"strong;",", ".join(f"{k} {len(v)}" for k,v in weak.items()))
print("today's line: strong %.1f%%; "%(100*share(strong,FAM["higher line (sure=)"],0))+", ".join(f"{k} {100*share(v,FAM['higher line (sure=)'],0):.0f}%" for k,v in weak.items()))
for name,p in (("rising a hand (rise=)",.02),("rising a hand (rise=)",.04),("rising a hand (rise=)",.06),("higher line (sure=)",math.log(999)-G)):
    print(f"{name} {p:.2f}: strong {100*share(strong,FAM[name],p):.1f}%; "+", ".join(f"{k} {100*share(v,FAM[name],p):.0f}%" for k,v in weak.items()))
for target in (0.10,0.05,0.025):
    print(f"-- strong ones open in {100*target:.1f}% of their hands:")
    for name,f in FAM.items():
        lo,hi=(-3.0,40.0) if "higher" in name else (-0.05,0.6)
        for _ in range(26):
            mid=(lo+hi)/2
            if share(strong,f,mid)>target: lo=mid
            else: hi=mid
        got={k:share(v,f,hi) for k,v in weak.items()}
        print(f"  {name:42} {hi:6.3f}: "+", ".join(f"{k} {100*x:.0f}%" for k,x in got.items())+f" | mean {100*mean(got.values()):.1f}%")

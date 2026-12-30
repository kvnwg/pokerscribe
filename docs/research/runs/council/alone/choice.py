"""choice.py: which forms went into the exam of 30 December 2026. Everything that rule 1 and the bar at strong tables ask for, printed once (README.md, "Two steeper rises"; safer/README.md, "Candidate B is `trim`")."""
import os,sys,statistics as st
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import read as R
every={**R.OLD,**R.FORMS}
print('== weak tables, less today\'s, priced (rule 1: 0.04 and 0.06 must keep 90 of 100)')
for base,names in (('lent-rise-0.02',('lent-rise-0.04','lent-rise-0.06')),('lent-rise-0.02',('trim-rise-0.02',)),('lent-rise-0.04',('trim-rise-0.04',))):
    R.keeps('formula,amateur,learned',base,*names)
print('== strong tables, less today\'s, priced; the bar: above -0.33 in the middle, above -0.75 less two errors')
d=R.everything(['small','second'])
def m(x): return st.mean(x),st.stdev(x)/len(x)**.5
for name in ('lent','lent-rise-0.02','lent-rise-0.04','lent-rise-0.06','trim-rise-0.02','trim-rise-0.04'):
    by={k:[x[every[name]][1]-x[every['today']][1] for (q,_),x in sorted(d.items()) if q==k and every[name] in x and every['today'] in x] for k in ('small','second')}
    if min(map(len,by.values()))<8: print(f'{name:16} too few',{k:len(v) for k,v in by.items()}); continue
    a={k:m(v) for k,v in by.items()}; mid=sum(x for x,_ in a.values())/2; e=sum(x*x for _,x in a.values())**.5/2
    print(f'{name:16} '+' | '.join(f'{k} {x:+.2f} ± {y:.2f} ({len(by[k])})' for k,(x,y) in a.items())+f' | both {mid:+.2f} ± {e:.2f}, less two errors {mid-2*e:+.2f}: {"HOLDS" if mid>-0.33 and mid-2*e>-0.75 else "no"}')

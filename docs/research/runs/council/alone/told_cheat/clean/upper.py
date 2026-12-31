import sys,glob,os,csv,math
from collections import defaultdict
from statistics import mean
sys.path.insert(0,'/home/user/pokerscribe/docs/research/runs/council/alone/told_cheat/clean')
import ours
S='/tmp/claude-0/s/111531316381/scratchpad/clean/ours'
odds={}
over,moves_,books=defaultdict(list),defaultdict(lambda: defaultdict(list)),{}
alone=ours.sessions(S,None)
lost=defaultdict(lambda: defaultdict(list)); 
U=[(u,f) for u in (.3,.4,.5,.6,.7,.8,.9) for f in (0,3,6)]
for f in sorted(glob.glob(S+'/m*.books')):
    if not os.path.exists(f[:-6]+'.csv'): continue
    kind=tuple(os.path.basename(f)[:-6].split('-')[:2])
    od=defaultdict(lambda: defaultdict(dict))
    for l in open(f):
        if l[0]!='H': continue
        head,*rest=l.strip().split(';'); _,arm,s,h=head.split(',')
        if arm=='1':
            for x in rest:
                y=x.split(','); od[int(s)][int(h)][int(y[0])]=float(y[2])
    mv=defaultdict(list)
    for r in csv.DictReader(x for x in open(f[:-6]+'.moves.csv') if x[0]!='#'):
        if r['arm']=='1': mv[int(r['session'])].append(r)
    for s,hands in ours.book(f).items():
        two=alone[kind,s]; over[kind].append(two['900:0.19']-two['B'])
        L=defaultdict(float)
        for r in mv[s]:
            h=int(r['hand']); key=(int(r['street']),int(r['pot']),int(r['bet']),int(r['ours_in']))
            who=[a[4] for a in hands[h][1] if a[:4]==key and len(a[4])==int(r['live'])][0]
            if all(hands[h][0][p][3] for p in who): continue
            for u,free in U:
                if any(od[s][h][p]>free+u*h for p in who): L[u,free]+=float(r['bb'])/3
        for k in U: lost[k][kind].append(L[k])
print('E over B', ours.show(ours.both(over)))
for k in U:
    left={t:[a-b for a,b in zip(over[t],lost[k][t])] for t in over}
    print(f"line {k[1]}+{k[0]}*h: costs {ours.show(ours.both(lost[k]))}, left over B {ours.show(ours.both(left))} | "+', '.join(f"{t[0][1]} {t[1]} {mean(lost[k][t]):+.1f}" for t in sorted(over)))

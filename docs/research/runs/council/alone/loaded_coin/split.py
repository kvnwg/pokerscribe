"""The split of changed moves by how many are left against us, by session, B with the coin less B. split.py ROWS.csv.. (moves beside them)"""
import csv,sys,glob,os
from collections import defaultdict
from statistics import mean,stdev
W=('before the flop','flop','turn','river')
def load(fs,share3=False):
    sess=defaultdict(lambda:defaultdict(float)); n=set()
    for f in fs:
        mv=f[:-4]+'.moves.csv' if os.path.exists(f[:-4]+'.moves.csv') else f[:-4]+'.moves'
        for r in csv.DictReader(open(f)): n.add((f,r['session']))
        L=open(mv).read().splitlines(); arms={}
        for x in L:
            if x.startswith('# '): _,a,name=x.split(' ',2); arms[a]=name.split('rise=0.02')[-1]
        for m in csv.DictReader(x for x in L if not x.startswith('#')):
            a=arms[m['arm']]
            if a not in('','&coin=0.2'): continue
            s=1 if a else -1; left=int(m['weak'])+int(m['strong'])
            v=float(m.get('bb_redealt') or m['bb']) if 'bb_redealt' in m else float(m['bb'])
            k=(int(m['street']),'one' if left==1 else 'more')
            sess[(f,m['session'])][k]+=s*v/3
    return n,sess
def show(fs):
    n,sess=load(fs); print(len(n),'sessions')
    def fig(keys): 
        d=[sum(sess[x][k] for k in keys) for x in n]; return f"{mean(d):+.2f} ± {stdev(d)/len(d)**.5:.2f}"
    for s in range(4): print(f"{W[s]:16}", *(fig([(s,l)]) for l in('one','more')), fig([(s,'one'),(s,'more')]))
    print('after the flop  ',*(fig([(s,l) for s in(1,2,3)]) for l in('one','more')))
    print('left for a thinker (preflop + more after)',fig([(0,'one'),(0,'more')]+[(s,'more') for s in(1,2,3)]), 'all',fig([(s,l) for s in range(4) for l in('one','more')]))
show([x for x in sys.argv[1:] if 'moves' not in x])

"""The clever stranger from the raw rows. python3 stranger.py FOLDER: all thirteen packs unpacked over each other. Nothing of real.py, read.py or paper.py; the evening is that of ../../../../council/alone/safer/check/figures.py (mine).
Today's = today, A = fitted, B = trim. A strike: blinds a hand, less the same cheat with our plain file on the same cards. An evening: the best plan of 300 hands by the account's own rules, bb/100."""
import csv,glob,os,re,sys
from collections import defaultdict
import numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../council/alone/safer/check'))
from figures import Evening
at=sys.argv[1]; K=('formula','amateur','learned'); NAME={'today':"today's",'trim':'B','fitted':'A'}
WORDS={'today':(.06,7.5,1,0),'trim':(.19,60,2,1),'fitted':(.19,60,2,1)}
se=lambda x:float(np.std(x,ddof=1)/len(x)**.5); s=lambda m,e:f'{m:+.3f} ± {e:.3f}'
class Pay(Evening):
    """The payers of these rows: what each wins and is booked, hand by hand, less the first one."""
    def __init__(self,tables,payers,hands=300):
        won,booked={},{}
        for p in payers:
            t={}
            for n,k in enumerate(tables):
                for f in glob.glob(f'{at}/evening/{k}-his/*/{p}.csv'):
                    for r in csv.DictReader(open(f)): t[n,int(r['session']),int(r['hand'])]=float(r['won']),float(r['booked'])
            won[p],booked[p]=t,np.array([v[1] for v in t.values()])
        same=set.intersection(*(set(t) for t in won.values())); assert all(len(t)==len(same) for t in won.values())
        self.cost=[float(np.mean([won[payers[0]][k][0]-won[p][k][0] for k in same])) for p in payers]; self.booked=[booked[p] for p in payers]; self.payers=payers; self.hands=hands
        d=[np.array([np.mean([won[payers[0]][k][0]-won[p][k][0] for k in same if k[:2]==q]) for q in sorted({k[:2] for k in same})]) for p in payers[1:]]; print('payer 2 costs, by session',', '.join(s(x.mean(),se(x)) for x in d)); self.cost=[max(0.0,c) for c in self.cost]      # a payer who wins more than the best attacker was lucky
        print('payers at',tables,len(same),'hands: cost',[round(c,3) for c in self.cost],'booked',[round(float(b.mean()),3) for b in self.booked])
def evening(pay,way,many,m,e,more): return ', '.join(f"{n} {pay.best(*WORDS[way],many,m+j*e,more):+.1f}" for n,j in (('middle',0),('one error up',1),('two up',2)))
# one of ours alone
won=defaultdict(dict); book=defaultdict(dict); opened=set()
for f in glob.glob(f'{at}/lone-his/*.csv'):
    way,kind,_=os.path.basename(f)[:-4].split('-'); t=defaultdict(list)
    for r in csv.DictReader(open(f)): assert r['attacker']=='trap-all'; opened.add(r['open']); t[int(r['session'])].append((float(r['with_council'])/6,float(r['with_file'])/6))
    for k,v in t.items(): assert len(v)==300 and k not in won[way,kind]; won[way,kind][k]=np.array(v)
    for l in open(f[:-4]+'.books'): _,k,a,b=l.split(); book[way,kind][int(k)]=float(a),float(b)
print('gate open to',opened)
def three(get,ks=K): x=[get(k) for k in ks]; return np.mean([a.mean() for a in x]),float(np.hypot.reduce([se(a) for a in x]))/len(x),x
weak={(): None}; weak=Pay(K,('trap-all','books_trap-all_1')); own={k:Pay((k,),('trap-all','books_trap-all_1')) for k in K}
for way in ('today','A','B'):
    way={'A':'fitted','B':'trim'}.get(way,way)
    d=lambda k:np.array([(v[:,0]-v[:,1]).mean() for _,v in sorted(won[way,k].items())])
    m,e,x=three(d); by_deal=float(np.hypot.reduce([se(np.concatenate([v[:,0]-v[:,1] for v in won[way,k].values()])) for k in K]))/3
    more={k:np.mean([a-b for a,b in book[way,k].values()]) for k in K}
    print(f"\nalone, {NAME[way]}: {s(m,e)} (by the deal ± {by_deal:.3f}); "+', '.join(f'{k} {s(a.mean(),se(a))} ({len(a)})' for k,a in zip(K,x))+f"; in all {np.mean([np.mean([v[:,0].mean() for v in won[way,k].values()]) for k in K]):+.3f}, at the file {np.mean([np.mean([v[:,1].mean() for v in won[way,k].values()]) for k in K]):+.3f}; booked {np.mean(list(more.values())):+.3f} more")
    print('   evening:',evening(weak,way,1,m,max(e,by_deal),float(np.mean(list(more.values())))),'; kind by kind, middle:',', '.join(f'{k} {own[k].best(*WORDS[way],1,a.mean(),more[k]):+.1f}' for k,a in zip(K,x)))
print()
for a,b in (('trim','today'),('fitted','today'),('fitted','trim')):
    g=lambda k:np.array([(won[a,k][n][:,0]-won[b,k][n][:,0]).mean() for n in sorted(set(won[a,k])&set(won[b,k]))])
    m,e,x=three(g); print(f"alone, {NAME[a]} less {NAME[b]}: {s(m,e)}, {m/e:+.1f} errors; "+', '.join(f'{k} {s(v.mean(),se(v))} ({len(v)})' for k,v in zip(K,x)))
# five of ours
read=lambda f:(lambda r:r['all_in_equity']/r['hands']/100)(np.genfromtxt(f,delimiter=',',names=True)); its=lambda f:float(open(f[:-4]+'.books').read().split()[1])
D=f'{at}/strikes/1320363-300-his/'; five=defaultdict(dict); noted=defaultdict(dict)
for f in glob.glob(D+'*.csv'):
    b=os.path.basename(f)[:-4]; p=b.split('_'); key=('plain' if p[0]=='plain' else p[0].split('.')[1],p[1]); five[key][int(p[2])]=read(f); noted[key][int(p[2])]=its(f)
print(); table=Pay(('five',),('trap6','books_trap6_1'))
far={}; calm=Pay(('five',),('trap6','books_trap6_1')); shift=np.mean(list(noted['plain','trap6'].values()))-calm.booked[0].mean(); calm.booked=[b+shift for b in calm.booked]
for w in ('trap6','trap-all'): x=np.array(list(noted['plain',w].values())); print(f'booked at plain files a hand, from the strikes: {w} {s(x.mean(),se(x))}')
for n in (8,12):
    g=np.array([(five['plain','trap-all'][i]-five['plain','trap6'][i]).mean() for i in range(n)]); far[n]=g; print(f'plain files, {n} sessions: trap6 {np.mean([five["plain","trap6"][i].mean() for i in range(n)]):+.3f}, trap-all {np.mean([five["plain","trap-all"][i].mean() for i in range(n)]):+.3f}, trap-all less trap6 {s(g.mean(),se(g))}')
for way in ('today','fitted','trim'):
    for who in ('trap6','trap-all'):
        x=five[way,who]
        for ks in ([sorted(x)] if len(x)==8 else [sorted(x),range(8)]):
            v=np.array([(x[i]-five['plain',who][i]).mean() for i in ks]); ev=np.concatenate([x[i]-five['plain',who][i] for i in ks]); g=np.array([(five['plain',who][i]-np.maximum(0,0)).mean() for i in ks])
            dock=0.0 if who=='trap6' else min(0.0,float(np.mean([(five['plain','trap-all'][i]-five['plain','trap6'][i]).mean() for i in ks]))); more=np.mean([noted[way,who][i]-noted['plain',who][i] for i in ks]); e=max(se(v),se(ev)); m=v.mean()+dock
            print(f'five, {NAME[way]}, {who}, {len(v)} sessions: {s(v.mean(),e)}, worth {m:+.3f}, booked {more:+.3f} more; evening:',evening(table,way,5,m,e,more),'; with the bookings of the strikes at plain files:',evening(calm,way,5,m,e,more))
print()
for a,b in (('trim','today'),('fitted','today'),('fitted','trim')):
    for who in ('trap6','trap-all'):
        v=np.array([(five[a,who][i]-five[b,who][i]).mean() for i in range(8)]); print(f'five, {NAME[a]} less {NAME[b]}, {who}: {s(v.mean(),se(v))}')

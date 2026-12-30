#!/usr/bin/env python3
"""Four questions put to the rows AFTER the registered reading (README.md, "The soft spots"). They decide nothing.

    python3 after.py TO       TO: the folder of `read.py gather`

a. does a longer mask make the strike better? The old disguises at five of ours, 100 hands against 5 to 40. b. the evenings with five and two if he has to act wild for all the 100 hands
that those strikes were measured after. c. one of B's kind alone: his evening if the strike were worth more than measured. d. one of ours alone: the strike by the hand at which the gate opened."""
import sys,glob,os,importlib.util,csv,numpy as np
from collections import defaultdict
sp=importlib.util.spec_from_file_location('R',os.path.join(os.path.dirname(os.path.abspath(__file__)),'read.py')); R=importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
at=sys.argv[1]; S=f'{at}/safety/strikes/{R.G.SEED}'
def rows(n,who): return {int(os.path.basename(f)[:-4].split('_')[2]):R.G.deals(f) for f in glob.glob(f'{S}/{n}_{who}_*.csv')}
print('a. five of ours, real file: late notes (100 hands) less early ones (5 to 40), same deals')
for w in ('trim','fitted'):
  for d in ('gives6','small1'):
    for who in R.WHO:
      a,b=rows(f'{d}-fitted-late.{w}',who),rows(f'{d}-fitted-early.{w}',who)
      x=R.less(a,b); print(' ',R.NAME[w],d,who,R.show(R.mean(x),R.err(x)), 'early',R.show(*(lambda y:(R.mean(y),R.err(y)))(R.less(b,{k:R.G.deals(f"{S}/plain_{who}_{k}.csv") for k in b}))))
print('d. alone, by the hand at which it opened (storms): gain of trap-all')
for w in R.WAYS:
  by=defaultdict(list)
  for f in glob.glob(f'{at}/storms/lone/{w}-*.csv'):
    t=defaultdict(list)
    for r in csv.DictReader(open(f)):
      if r['attacker']=='trap-all': t[r['session'],int(r['hands'])].append((float(r['with_council'])-float(r['with_file']))/6)
    for (s,h),v in t.items(): by['5-6' if h<=6 else '7-10' if h<=10 else '11+'].append(np.mean(v))
  print(' ',R.NAME[w],{k:f'{np.mean(v):+.3f} ± {np.std(v,ddof=1)/len(v)**.5:.3f} ({len(v)})' for k,v in sorted(by.items())})
five,weak=R.G.Evening(at,['five']),R.G.Evening(at,R.KINDS)
out,plain,books=R.struck(at)
print('b. the mask for all of the 100 hands that the strikes at five and two were measured after')
for w in R.WAYS:
  words=R.G.FORMS[{'fitted':'lent'}.get(w,w)]
  for seat,many in (('',5),('two',2)):
    v=[]
    for who in R.WHO:
      m,e,worth,more,best,_=R.gain(out,plain,books,w+seat,who); v.append((R.masked(five,words,many,100,R.COST['five'][0]+best,worth,more),R.masked(five,words,many,100,R.COST['five'][0]+best-.22,worth+e,more)))
    print(' ',R.NAME[w],many,[float(round(max(x),1)) for x in zip(*v)], 'cost of the mask a hand',round(R.COST['five'][0]+best,2))
print('c. B alone: his evening if a longer mask gave him a strike of g a hand (measured at the opening: 0.017)')
for g in (.017,.05,.1,.15,.2,.25):
  print('  g',g,{h:round(R.masked(weak,R.G.FORMS['trim'],1,h,1.41,g,.017),1) for h in (10,15,20,30,40,60)})
print("  today's, g .103 / .115 / .13",[{h:round(R.masked(weak,R.G.FORMS['today'],1,h,1.41,g,.008),1) for h in (10,20,30)} for g in (.103,.115,.13)])

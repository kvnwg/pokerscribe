"""Priced less chips in the rows of the council's room: played less the plain file's on the same cards, beside the prices."""
import csv,glob,os,sys,collections
import numpy as np
roots=sys.argv[1:]
G=collections.defaultdict(dict) # (kind,tables,seed,session)->{(arm):(gap parts, chips, priced)}
seen=collections.Counter(); bad=0
for root in roots:
  for f in glob.glob(root+'/**/*.csv',recursive=True):
    with open(f) as h:
      r=csv.DictReader(h)
      if not r.fieldnames or 'priced_1' not in r.fieldnames: seen['no prices']+=1; continue
      S=collections.defaultdict(dict)
      for x in r: S[(x['table'],x['tables'],x['seed'],x['session'],x['hands'])][x['arm']]=x
    for k,arms in S.items():
      if 'plain' not in arms: seen['no plain']+=1; continue
      p=arms['plain']
      for a,x in arms.items():
        if a=='plain': continue
        if x.get('switched') and float(x['switched'])!=0: seen['switched']+=1
        if float(x['priced'])==0 and int(x['changed'])>0: seen['not priced']+=1; continue
        pr=np.array([float(x['priced_%d'%i]) for i in (1,2,3)]); ch=np.array([float(x['played_%d'%i])-float(p['played_%d'%i]) for i in (1,2,3)])
        G[k][(a,'file='in a)]=(pr,ch,root,int(x['changed']))
print(dict(seen),len(G),'sessions')
def line(name,rows,scale=1/3):
  g=np.array(rows); n=len(g)
  if n<2: return
  m=g.mean(0)*scale; e=g.std(0,ddof=1)/n**.5*scale
  print(f"{name:34}{n:6} "+"  ".join(f"{a:+7.2f} ± {b:4.2f}" for a,b in zip(m,e)))
print("priced less chips, bb/100 of the session: all | hands 1-30 | 31-100 | 101-300 | priced")
def rows(keys):
  out=[]
  for k in keys:
    v=[np.r_[(p-c).sum(),p-c,p.sum()] for p,c,_,_ in G[k].values()]
    out.append(np.mean(v,0)*300/int(k[4]))
  return out
kinds=sorted({k[0] for k in G})
for root in roots:
  sub={k:{a:v for a,v in G[k].items() if v[2]==root} for k in G}
for kd in kinds:
  ks=[k for k in G if k[0]==kd]; line(kd,rows(ks))
  for sd in sorted({(k[1],k[2]) for k in ks}): line('   tables %s cards %s'%sd,rows([k for k in ks if (k[1],k[2])==sd]))
three=[k for k in G if k[0] in('formula','amateur','learned')]
line('formula+amateur+learned',rows(three)); line('all kinds',rows(list(G)))

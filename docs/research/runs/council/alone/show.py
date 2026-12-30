import csv,glob,os,statistics as st,sys
new,old={}, {}
def load(pat,to):
    for p in sorted(glob.glob(os.path.expanduser(pat))):
        for r in csv.DictReader(open(p)): to.setdefault((r['table'],int(r['session'])),{})[r['arm']]=(float(r['played'])/3,float(r['priced'])/3,r)
load('~/alone/rows/*.csv',new); load('~/bold-real/all/forms/*.csv',old)
B='salt=1&home=seat&'
N={'alone-fitted':B+'pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03','alone-agreed':B+'pays=0.19&credit=60&copies=2&counts=now&agree=off&bluffs=agree','alone-today':B+'pays=0.06&credit=60&copies=2&counts=now','alone-fitted-30':B+'pays=0.19&credit=30&copies=2&counts=now&agree=off&bluffs=agree&pull=1:1:0.03'}
O={'today':B+'pays=0.06&credit=7.5','V2':B+'pays=0.19&credit=5&agree=off&bluffs=agree','bold-agreed':B+'pays=0.06&credit=7.5&bold=0.19:1:agreed','bold-fitted':B+'pays=0.06&credit=7.5&bold=0.19:1:agreed&pull=1:1:0.03'}
K=['formula','amateur','learned','gut','folk']
bad=[k for k in new if abs(new[k]['plain'][0]-old[k]['plain'][0])>1e-6]
print('sessions a kind:',{k:sum(1 for x in new if x[0]==k) for k in K},'| plain rows differ in',len(bad))
def line(name,f):
    m=[]
    for k in K:
        x=[f(s) for s in new if s[0]==k]
        if len(x)>1: m.append((st.mean(x),st.stdev(x)/len(x)**.5))
    o=f'{name:28}'+' '.join(f'{a:+7.1f} ±{e:4.1f}' for a,e in m)
    if len(m)>1: o+=f' | mean {sum(a for a,_ in m)/len(m):+6.1f} ±{(sum(e*e for _,e in m))**.5/len(m):4.1f}'
    print(o)
print(' '*28+' '.join(f'{k:>13}' for k in K))
for n,a in O.items(): line(n+' over file',lambda s:old[s][a][1])
for n,a in N.items(): line(n+' over file',lambda s:new[s][a][1])
for n,a in N.items(): line(n+' less today',lambda s:new[s][a][1]-old[s][O['today']][1])
for n,a in list(N.items())[:2]: line(n+' less '+('bold-fitted' if 'fitted' in n else 'bold-agreed'),lambda s:new[s][a][1]-old[s][O['bold-fitted' if 'fitted' in n else 'bold-agreed']][1])
line('alone-fitted chips -today',lambda s:new[s][N['alone-fitted']][0]-old[s][O['today']][0])

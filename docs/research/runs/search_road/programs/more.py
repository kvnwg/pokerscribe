"""The deciding row by machine, without its best and worst hundredth, and the chips against the forks over all rows: python3 more.py from the repository's root, the packed rows of the other branches in ~/lab/open."""
import importlib.util,json,math,os
s=importlib.util.spec_from_file_location("e","docs/research/runs/search_road/programs/explain.py"); e=importlib.util.module_from_spec(s); s.loader.exec_module(e)
L=e.rows_of([os.path.expanduser('~/lab/open'),'docs/research/runs/search_road/rows'])
o=e.parse(L['outside'],'outside')
f=lambda ns,g:e.shown(e.mean([o[n] for n in ns],g))
for a,b in((0,700),(700,1400),(1400,2000)): print('outside',a,b-1,'full',f(range(a,b),e.way(0)),'river',f(range(a,b),e.way(1)))
x=sorted((e.way(0)(r)/r['hands'] for r in o.values())); n=len(x); k=n//100
t=x[k:-k]; print('without the best and worst 1 in 100 table numbers:',e.shown(e.v.forks_read.mean(t)),'; median',round(x[n//2],2),'; biggest',[round(v) for v in x[-4:]],'smallest',[round(v) for v in x[:4]])
z=0;c=0
for row in e.NAMES:
    if row in('fcpa6','wide-t') or row not in L: continue
    P=e.parse(L[row],row); 
    ns=sorted(P)[:450] if row=='formula' else sorted(P)
    rs=[P[n] for n in ns]
    g=e.mean(rs,lambda r:r['arms'][0]['ways'][2]-r['arms'][0]['chips'])
    if row=='formula': print('formula cut to 450: full gap',e.shown(g),round(abs(g[0]/g[1]),2),'chips',e.shown(e.mean(rs,lambda r:r['arms'][0]['chips'])))
    z+=(g[0]/g[1])**2;c+=1
print('chips against forks, first arm of',c,'rows: sum of squares',round(z,1))
# decisions where full's streets: share of hands in which it thinks
print('hands with thinking',sum(1 for r in o.values() for h in r['each'][0] if h[1]>0.001)/40000)

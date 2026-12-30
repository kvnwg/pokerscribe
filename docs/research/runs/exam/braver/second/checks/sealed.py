"""The sealed people from the raw blocks: python3 sealed.py FOLDER (rows and versions.json). Own lines, nothing of tools/council."""
import glob,json,os,sys
import math
at=sys.argv[1]; names={v:k for k,v in json.load(open(os.path.join(at,'versions.json'))).items()}
call={'plain':'plain file','today':"today's",'chosen':'B','other':'A'}; B=[]
for f in sorted(glob.glob(os.path.join(at,'sealed-*.jsonl'))):
    B.append({names[r['agent']]:r for r in map(json.loads,open(f))}); assert len(B[-1])==4
print(len(B),'blocks,',sorted({(r['sessions'],r['hands'],r['seed'],r['illegal']) for b in B for r in b.values()}))
def fig(x): m=sum(x)/len(x); return m,(sum((y-m)**2 for y in x)/(len(x)-1)/len(x))**.5
def out(n,x,e=None):
    m,s=fig(x); t=f'{n:22} {m:+7.2f} ± {s:.2f} by the ten blocks'
    if e: q=math.sqrt(sum(y*y for y in e))/len(e); t+=f', ± {q:.2f} by the tables inside them, {m/q:+.1f} errors'
    print(t+'; blocks above 0: %d'%sum(y>0 for y in x))
for k in('plain','today','other','chosen'): out(call[k],[b[k]['bb_per_100'] for b in B],[b[k]['error'] for b in B])
for k in('plain','other','chosen'):
    d=[b[k]['bb_per_100']-b['today']['bb_per_100'] for b in B]; assert all(abs(x-b[k]['more_than_the_first'])<1e-6 for x,b in zip(d,B)); out(call[k]+" less today's",d,[b[k]['error_of_that'] for b in B])
out('B less A',[b['chosen']['bb_per_100']-b['other']['bb_per_100'] for b in B]); out('A less plain',[b['other']['bb_per_100']-b['plain']['bb_per_100'] for b in B]); out('B less plain',[b['chosen']['bb_per_100']-b['plain']['bb_per_100'] for b in B])

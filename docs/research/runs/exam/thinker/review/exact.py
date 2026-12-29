import json,sys,glob,os
for f in sorted(glob.glob(sys.argv[1]+'/*.jsonl')):
    r=[json.loads(l) for l in open(f)]
    if not r: continue
    same=all(all(x['arms'][0][k]==x['arms'][1][k] for k in ('ways','chips','decisions','forks','odd')) for x in r)
    gap=max((abs(a-b) for x in r for a,b in zip(x['arms'][0]['ways']+[x['arms'][0]['chips']],x['arms'][1]['ways']+[x['arms'][1]['chips']])),default=0)
    print(os.path.basename(f)[:-6],len(r),'numbers of',r[0]['hands'],'alike to the last digit:',same,'largest gap',gap,'forks',sum(x['arms'][0]['forks'] for x in r),sum(x['arms'][1]['forks'] for x in r),'odd',sum(a['odd'] for x in r for a in x['arms']))

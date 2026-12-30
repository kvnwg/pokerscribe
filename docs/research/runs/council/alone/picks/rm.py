import csv,sys,numpy as np
al=[]
for k in ('formula','amateur','learned'):
    try: r=list(csv.DictReader(open(f'{sys.argv[1]}/{k}.csv')))
    except OSError: continue
    arms=sorted({x['arm'] for x in r if x['arm']!='plain'},key=len); by={a:{x['session']:x for x in r if x['arm']==a} for a in arms}
    S=sorted(by[arms[1]]); h=int(r[0]['hands']) if int(r[0]['hands']) else 100
    f=lambda a,c:np.array([float(by[a][s][c]) for s in S])*100/h
    one=lambda v:'%+.2f ± %.2f'%(v.mean(),v.std(ddof=1)/len(v)**.5)
    d=f(arms[1],'priced')-f(arms[0],'priced'); al.append(d)
    print(k,len(S),'evenings of',h,'| priced',one(f(arms[0],'priced')),'with the word',one(f(arms[1],'priced')),'less',one(d),'| first 30 hands',one(f(arms[1],'priced_1')-f(arms[0],'priced_1')),'31-100',one(f(arms[1],'priced_2')-f(arms[0],'priced_2')),'after',one(f(arms[1],'priced_3')-f(arms[0],'priced_3')),'| open hands',f(arms[0],'open').mean().round(2),f(arms[1],'open').mean().round(2),'changed',f(arms[0],'changed').mean().round(2),f(arms[1],'changed').mean().round(2),'chips less',one(f(arms[1],'played')-f(arms[0],'played')))
if len(al)>1: print('mean of the kinds %+.2f ± %.2f'%(np.mean([d.mean() for d in al]),np.sqrt(sum(d.var(ddof=1)/len(d) for d in al))/len(al)))

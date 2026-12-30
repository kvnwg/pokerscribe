# Five of the outside bot: the three practice blocks together (24 sessions each), bb/100 more than our file, changes and switch together.
import csv,math,sys,collections
P=sys.argv[1]; rows=collections.defaultdict(dict)
for b in ['B.0','fresh-B.1','fresh-B.2']:
    for r in csv.DictReader(open(f'{P}/{b}.csv')):
        a=r['arm']; n='plain' if a=='plain' else 'V0' if a.endswith('credit=7.5') else 'V2' if 'second' not in a else 'V' if 'agree=off' in a else 'T'
        rows[n][b,int(r['session'])]={k:float(r[k])/float(r['hands'])*100 for k in ('priced','switched','second','played')}
def ms(v): v=list(v); m=sum(v)/len(v); return '%+.2f ± %.2f'%(m,math.sqrt(sum((x-m)**2 for x in v)/(len(v)-1)/len(v)))
for n in ('V0','V2','T','V'):
    d=rows[n]
    print(n,len(d),'sessions: changes',ms(x['priced'] for x in d.values()),'switch',ms(x['switched'] for x in d.values()),'both',ms(x['priced']+x['switched'] for x in d.values()),'less today\'s',ms(d[k]['priced']+d[k]['switched']-rows['V0'][k]['priced'] for k in d),'FILE2 in %.2f%%'%(sum(x['second'] for x in d.values())/len(d)))

import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f)); r=d['report']
    print(f, r['deals'],'deals',r['hands'],'hands', round(d['seconds'],1),'s')
    for x in r['results']:
        a=x.get('aivat') or {}
        print('  %-28s %+9.2f se %6.2f | aivat %+9.2f se %6.2f | illegal %d unexplained %s'%(x['agent'],x['bb_per_100'],x['se'],a.get('bb_per_100',0),a.get('se',0),x['illegal_actions'],a.get('unexplained_decisions')))
    for o in d.get('other_seats',[]):
        if 'decisions' in o: print('  ',{k:o[k] for k in('decisions','refused','bad_answers','notes','sources','mean_ms','worst_ms','examples')})

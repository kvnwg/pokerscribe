"""summary.txt: a finished run folder's CPU rates, memory, spreads, off-tree shares and problem counts.

    python3 measure.py DIR READ.json      # DIR: results.tar.xz unpacked; READ: read.json
"""
import glob, json, os, sys
from collections import defaultdict
d, rd = sys.argv[1], sys.argv[2]
cpu, units, priv, n, retry = defaultdict(float), defaultdict(int), defaultdict(int), defaultdict(int), 0
per = defaultdict(list)
for f in glob.glob(os.path.join(d, 's1b-sc-*.done.json')):
    r = json.load(open(f)); c = r['shard'].split('-')[0]; a = r['command']
    u = int(a[a.index('--deals')+1]) if '--deals' in a else (int(a[3]) if 'compare.py' in a[1] else 0)
    cpu[c] += r['cpu_seconds']; units[c] += u; n[c] += 1; priv[c] = max(priv[c], r['memory']['private'])
    if u: per[c].append(r['cpu_seconds']/u)
    retry += r['attempt'] > 1
print('retried', retry, 'cpu hours', round(sum(cpu.values())/3600, 2))
for c in sorted(cpu):
    x = sorted(per[c]); print(c, n[c], 'shards', units[c], 'units', f"{cpu[c]/units[c]:.2f} cpu s a unit (shards {x[0]:.2f} to {x[-1]:.2f})" if units[c] else f"{cpu[c]:.0f} s", f"private {priv[c]/1e9:.2f} GB")
g = json.load(open(rd))
for k, v in g['figures'].items(): print(f"{k:42s} {v['bb100']:+8.2f} se {v['se'] or 0:6.2f} z {v['z'] or 0:+.2f} n {v['units']} sd {v['sd']:.0f} ci {v['ci95'][0]:+.1f} {v['ci95'][1]:+.1f}")
print(json.dumps(g['speed']['S_off']['all'])); print(json.dumps(g['speed']['S_fix']['all']))
for a, c in g['counts'].items(): print(a, {k: v for k, v in c.items()})
print({k: v for k, v in g['shards'].items() if len(v['read']) < v['planned'] or v['failed_left_out']} or 'every shard read')
# Off the abstract tree: R+'s decisions at the tables it could not follow (it then checks or calls), once a deck.
st, tb, bad = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0, 0])
for f in sorted(glob.glob(os.path.join(d, 's1b-sc-t?-*-[0-9][0-9][0-9].json'))):
    c = os.path.basename(f).split('-')[2]
    for t, v in json.load(open(f))['tables'].items():
        if c == 'to':
            for x in v['off_tree'].values():
                for s, (a, b) in x.items():
                    for k in (st[s], tb[t]): k[0] += a; k[1] += b
        for nm, x in v['agent_by_name'].items():
            k = bad['R+' if nm.startswith('blueprint') else {'to': 'S_off', 'tf': 'S_fix', 'ts': 'S'}[c]]
            for i, y in enumerate(('decisions', 'unreplayable', 'hand_over')): k[i] += x[y]
show = lambda x: {k: f'{b} of {a}, {100 * b / a:.1f}%' for k, (a, b) in x.items()}
print("R+'s decisions off its tree, by street", show(st), 'by table', show(tb))
print('at the tables: decisions, unreplayable, hand over', dict(bad))
il = [json.load(open(f)) for f in glob.glob(os.path.join(d, 's1b-sc-[wf]?-[0-9][0-9][0-9].json'))]
print('illegal actions in LBR6, by it and by the opponents', sum(x['illegal_lbr6'] for x in il), sum(x['illegal_opponents'] for x in il))
print('illegal actions in the arena', sum(r['illegal_actions'] for f in glob.glob(os.path.join(d, 's1b-sc-a?-[0-9][0-9][0-9].json')) for r in json.load(open(f))['results']))
for k, v in g['per_table'].items(): print(k, {t: f"{x['bb100']:+.0f} +- {x['se'] or 0:.0f}" for t, x in v.items()})
# Did the search run in every condition? LBR6's shards count it; compare.py's don't, so there the hands an arm
# plays differently are counted (S_off and S_fix differ only once a pot of three or more was searched).
for c in ('wo', 'fo'):
    t = defaultdict(int)
    for f in glob.glob(os.path.join(d, f's1b-sc-{c}-[0-9][0-9][0-9].json')):
        for r in json.load(open(f))['search6'].values():
            for k in ('decisions', 'searched', 'multiway', 'fallback'): t[k] += r[k]
    print('searched by S_off under', {'wo': 'wide-T', 'fo': 'fcpa6'}[c], dict(t))
v = {c: {(t, f[-8:-5], i): x for f in glob.glob(os.path.join(d, f's1b-sc-{c}-*-[0-9][0-9][0-9].json'))
         for t, y in json.load(open(f))['tables'].items() for i, x in enumerate(y['resampled'])} for c in ('to', 'tf')}
print('hands at the tables', len(v['to']), 'S_off not as R+ in', sum(x != 0 for x in v['to'].values()),
      'S_fix not as S_off in', sum(v['tf'][k] != x for k, x in v['to'].items()))

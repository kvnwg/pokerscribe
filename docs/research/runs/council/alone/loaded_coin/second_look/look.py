"""look.py ROWS.csv LOOK [ARM]: the coin on two sets of deals of its own, beside a die, the pricing itself and the cards that lay there. bb/100, one standard error by session."""
import csv, sys
from collections import defaultdict
import numpy as np
rows = [x for x in csv.DictReader(open(sys.argv[1])) if x['arm'] != 'plain']
arms = list(dict.fromkeys(x['arm'] for x in rows)); hands = float(rows[0]['hands'])
plain = {x['session']: float(x['played']) for x in csv.DictReader(open(sys.argv[1])) if x['arm'] == 'plain'}
arm = sys.argv[3] if len(sys.argv) > 3 else '1'
mine = [x for x in rows if x['arm'] == arms[int(arm) - 1]]
S = [x['session'] for x in mine]
look = [x for x in csv.DictReader(open(sys.argv[2])) if x['arm'] == arm and x['session'] in set(S)]
K = {s: i for i, s in enumerate(S)}
class Sum(dict):
    def add(self, name, s, v):
        self.setdefault(name, np.zeros(len(S)))[K[s]] += v
def show(name, v, scale=100 / hands):
    v = v * scale; print(f"{name:62} {v.mean():+7.2f} ± {v.std(ddof=1) / len(v) ** .5:.2f}")
g, n, where, calls = Sum(), defaultdict(float), Sum(), Sum()
rng = np.random.default_rng(1)
sign = lambda w: 'raise' if w[0] in 'RA' else 'fold' if w[0] == 'F' else 'call' if w[0] in 'CX' else w
skipped = 0
for x in look:
    s = x['session']; m = [y.split(':') for y in x['moves'].split(' ')]
    q1, q2, q3 = [{y[0]: float(y[k]) for y in m} for k in (3, 4, 5)]; p = {y[0]: float(y[1]) for y in m}; said = {y[0]: y[2] for y in m}
    often = [a for a in p if p[a] >= .2 - 1e-9]
    if any(a not in p for a in said.values()): skipped += 1; continue
    q = {a: (q1[a] + q2[a]) / 2 for a in p}
    by = lambda pick, q: sum(p[h] * (q[pick(h)] - q[h]) for h in p)
    g.add('the coin, on cards drawn by what they did', s, by(said.get, q)); g.add('the coin, on the cards that lay there', s, by(said.get, q3))
    g.add('  drawn less lay there', s, by(said.get, q) - by(said.get, q3))
    turned = any(h != a for h, a in said.items()); n['spots'] += 1; n['turned'] += turned; n['two'] += len(often) > 1; n['share'] += sum(p[h] for h in p if said[h] != h)
    if len(often) > 1:
        w = np.array([p[a] for a in often]); r = often[rng.choice(len(often), p=w / w.sum())]; die = lambda h: r if h in often else h
        g.add('a die among the same moves, at every spot with two', s, by(die, q))
        if turned: g.add('a die where the coin fell', s, by(die, q))
        u = often[rng.integers(len(often))]; g.add('every one of them as likely as another, at every spot', s, by(lambda h: u if h in often else h, q))
        a, b = (max(often, key=q1.get), max(often, key=q2.get))
        best = (by(lambda h: a, q2) + by(lambda h: b, q1)) / 2
        g.add('the pricing itself picks on other deals, at every spot', s, best)
        if turned: g.add('the pricing itself picks, where the coin fell', s, best)
        top = max(often, key=p.get); g.add("always the file's favourite", s, by(lambda h: top if h in often else h, q))
        n['agree'] += turned and max(q, key=q.get) in {a for h, a in said.items() if h != a}
    street = ['before the flop', 'flop', 'turn', 'river'][int(x['street'])]; bet = 'facing a bet' if int(x['bet']) > int(x['ours_in']) else 'nobody has bet'
    for h, a in said.items():
        if h != a:
            v = p[h] * (q[a] - q[h]); where.add(f"{street}, {bet}", s, v); where.add(f"{h if h in 'FXC' else 'R'} -> {a if a in 'FXC' else 'R'} ({bet})", s, v); where.add(f"live {x['live']}", s, v)
            n[f"{street}, {bet}"] += p[h]; n[f"{h if h in 'FXC' else 'R'} -> {a if a in 'FXC' else 'R'} ({bet})"] += p[h]; n[f"live {x['live']}"] += p[h]
    for k in ('live', 'out'): calls.add('miss ' + k, s, float(x['miss_' + k])); calls.add('spread ' + k, s, float(x['spread_' + k]))
    n['none'] += int(x['none']); n['never'] += int(x['never'])
moves = sum(int(x['moves']) for x in mine)
print(f"{len(S)} sessions, {moves} decisions; {n['spots']:.0f} spots looked at, {n['two']:.0f} with two moves often enough, the coin has a side at {n['turned']:.0f}; moves turned {100 * n['share'] / moves:.2f}% ; skipped {skipped}")
print(f"seats that no hand explains: {n['none']:.0f}; seats whose real hand the drawn ones can't be: {n['never']:.0f}")
show("the program's own figure, 200 deals (redealt)", np.array([float(x['redealt']) for x in mine]) if 'redealt' in mine[0] else np.zeros(len(S)))
show("the program's own figure, cards that lay there", np.array([float(x['priced']) for x in mine]))
for k in g: show(k, g[k])
show('chips, the bot less the plain file on the same cards', np.array([float(x['played']) - plain[x['session']] for x in mine]))
print('-- where it comes from (cards drawn)')
for k in sorted(where): print(f"{100 * n[k] / moves:5.2f}% of the moves", end=' '); show(k, where[k])
print('-- are the drawn hands the real ones? rank of the hand among all, real less drawn, in standard errors (by spot, and with sessions as the unit)')
for k in ('live', 'out'):
    a, b = calls['miss ' + k], calls['spread ' + k]; print(k, f"{a.sum() / b.sum() ** .5:+.2f}", f"{a.mean() / (a.std(ddof=1) / len(a) ** .5):+.2f}", f"mean miss a spot {a.sum() / n['spots']:+.4f}")

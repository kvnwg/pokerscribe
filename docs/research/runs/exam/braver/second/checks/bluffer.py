#!/usr/bin/env python3
"""The wild bluffer on the real file, worked out again (../CHECKS.md, part 3). Uses nothing of ../../../../council/alone/storms/read.py or after.py.

    python3 bluffer.py PACKS OLD      PACKS: a folder with the twelve unpacked packs, one folder each. OLD: the gathered rows of before (safety/strikes, safety/lone, safety/pay)

Blinds a hand or bb/100, ± one standard error: the greater of by evening and by deal."""
import csv, glob, os, re, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../council/alone/safer/check'))
from figures import Evening, FORMS, KINDS, SEED, books, deals
P, OLD = sys.argv[1:3]
SEEDED = f'{OLD}/safety/strikes/{SEED}'
WAYS = ('today', 'trim', 'fitted'); NAME = {'today': "today's", 'trim': 'B', 'fitted': 'A'}
WORDS = {'today': FORMS['today'], 'trim': FORMS['trim'], 'fitted': FORMS['lent']}
RISE = {'today': 0., 'trim': .02, 'fitted': .02}; GATE = np.log(19)
MASK = {'weak': (1.41, .28), 'five': (.37, .22)}; BOOKED = .13
se = lambda x: float(np.std(x, ddof=1) / len(x) ** .5)
err = lambda rows: max(se([r.mean() for r in rows]), se(np.concatenate(rows)))
show = lambda m, e: f'{m:+.3f} ± {e:.3f}'
def one(pattern):
    f = glob.glob(f'{P}/*/{pattern}'); assert len(f) == 1, (pattern, f); return f[0]

# 1. The blocks, by their rows and not by their marks
print('THE BLOCKS'); want = []
for k in range(0, 16, 4):
    for w in WAYS:
        for tail, name in (('', 'five'), ('two', 'two'), ('strangers', 'strangers')):
            want.append((f'{name}:{w}:{k}', [f'strikes/storms100-late.{w}{tail}_{a}_{s}_{s}_100.{x}' for a in ('trap6', 'trap-all') for s in range(k, k+4) for x in ('csv', 'books')]))
    want.append((f'strangers:plain:{k}', [f'strikes/storms100-late.plainstrangers_{a}_{s}.{x}' for a in ('trap6', 'trap-all') for s in range(k, k+4) for x in ('csv', 'books')]))
for s in range(4):
    for w in WAYS:
        for kind in KINDS: want.append((f'alone:{w}:{kind}:{8*s}', [f'lone/{w}-{kind}-*.{x}' for x in ('csv', 'books', 'sure', 'odds')]))
want.append(('check:0', ['check/plain_trap-all_0.csv', 'check/plain_trap6_0.csv', 'check/today-formula.csv']))
bad = []
for name, files in want:
    for f in files:
        n = len(glob.glob(f'{P}/*/{f}')); need = 4 if '*' in f else 1
        if n != need: bad.append((name, f, n))
marks = defaultdict(list)
for d in glob.glob(f'{P}/*/done-*'): marks[os.path.basename(d)].append(d.split(os.sep)[-2])
short = [f for f in glob.glob(f'{P}/*/strikes/*.csv') if len(deals(f)) != 300]
print(f'{len(want)} blocks asked for; rows missing or twice: {bad or "none"}; strikes without their 300 deals: {len(short)}')
print(f'marks: {len(marks)} names; in two packs: ' + ', '.join(f'{k[5:]} ({" and ".join(sorted(v))})' for k, v in sorted(marks.items()) if len(v) > 1) + ' (the first mark took 0 s and has no rows beside it)')

# the check rows
same = []
for a in ('trap-all', 'trap6'): same.append(open(one(f'check/plain_{a}_0.csv')).read() == open(f'{SEEDED}/plain_{a}_0.csv').read())
new = [tuple(r.values()) for r in csv.DictReader(open(one('check/today-formula.csv')))]
old = [tuple(r.values()) for r in csv.DictReader(open(f'{OLD}/safety/lone/today-formula.csv')) if r['attacker'] == 'trap-all' and r['session'] == '0']
print(f'check rows: plain files {same}; one alone, {len(new)} deals like before: {new == old}')

# 2. alone
def lone(files):
    by, open_at = defaultdict(dict), {}
    for f in files:
        for r in csv.DictReader(open(f)):
            s = int(r['session']); open_at[s] = int(r['hands'])
            d = by[r['attacker'], s]; assert int(r['deal']) not in d
            d[int(r['deal'])] = float(r['with_council']) / 6, float(r['with_file']) / 6
    return {k: np.array([v[d] for d in sorted(v)]) for k, v in by.items()}, open_at
new, old, opened, notes = {}, {}, {}, defaultdict(list)
for w in WAYS:
    for k in KINDS:
        f = glob.glob(f'{P}/*/lone/{w}-{k}-*.csv')
        new[w, k], opened[w, k] = lone(f); old[w, k], _ = lone([f'{OLD}/safety/lone/{w}-{k}.csv'])
        for x in f:
            for line in open(x[:-4] + '.books'): a, s, y, n = line.split(); notes[w, a].append((float(y), float(n)))
def strike(w, a, rows=new, less=None, sessions=None):
    """mean over the three kinds; `less`: another (way, rows) on the same deals instead of the plain file"""
    m, e, n = [], [], 0
    for k in KINDS:
        x = []
        for (b, s), v in sorted(rows[w, k].items()):
            if b != a or (sessions and s not in sessions): continue
            if less is None: x.append(v[:, 0] - v[:, 1])
            else:
                u = less[1][less[0], k].get((a, s))
                if u is not None: assert len(u) == len(v); x.append(v[:, 0] - u[:, 0])
        m.append(np.mean([y.mean() for y in x])); e.append(err(x)); n += len(x)
    return np.mean(m), np.hypot.reduce(e) / 3, n
print('\nSTRIKES ALONE, after storms, less the plain file on the same deals')
first = lambda x, rise: next((n for n in sorted(x) if n >= 5 and x[n] >= GATE + rise * n), 100)
N = {}
for w in WAYS:
    n = []
    for k in KINDS:
        by = defaultdict(dict)
        for f in glob.glob(f'{P}/*/lone/{w}-{k}-*.odds'):
            for l in open(f): s, h, x = l.split(); by[int(s)][int(h)] = float(x)
        n += [first(v, RISE[w]) for v in by.values()]
        assert w != 'today' or all(first(v, 0) == opened[w, k][s] for s, v in by.items())
    N[w, 1] = np.array(n)
    print(f'{NAME[w]:8}' + '; '.join(f'{a} {show(*strike(w, a)[:2])} ({strike(w, a)[2]} sessions), after limping {show(*strike(w, a, old)[:2])}, storms less limping {show(*strike(w, a, new, (w, old))[:2])}' for a in ('trap-all', 'trap6'))
          + f'; opens after {np.mean(n):.1f} hands, half within {np.percentile(n, 25):.0f} to {np.percentile(n, 75):.0f}')
for w in ('trim', 'fitted'):
    print(f"{NAME[w]} less today's: " + '; '.join(f'{a} {show(*strike(w, a, new, ("today", new))[:2])}' for a in ('trap-all', 'trap6')))

# five and two
plain = {(a, s): deals(f'{SEEDED}/plain_{a}_{s}.csv') for a in ('trap-all', 'trap6', 'fcpa6') for s in range(16)}
flat = lambda a: np.concatenate([list(plain[a, s].values()) for s in range(16)])
wins = {a: flat(a).mean() for a in ('trap-all', 'trap6', 'fcpa6')}; top = max(('trap6', 'fcpa6'), key=wins.get)      # as `behind` in figures.py: the one who wins most among the steady two
behind = lambda a: min(0., wins[a] - wins[top])
print('\nSTRIKES AT FIVE AND TWO, less plain files; at plain files the attackers win ' + ', '.join(f'{a} {v:+.3f}' for a, v in wins.items()))
S = {}
for w in WAYS:
    for many, tail in ((5, ''), (2, 'two')):
        for a in ('trap-all', 'trap6'):
            x, b = [], []
            for s in range(16):
                f = one(f'strikes/storms100-late.{w}{tail}_{a}_{s}_{s}_100.csv'); d = deals(f); assert d.keys() == plain[a, s].keys()
                x.append(np.array([d[i] - plain[a, s][i] for i in d])); b.append(books(f[:-4] + '.books') - books(f'{SEEDED}/plain_{a}_{s}.books'))
            S[w, many, a] = x, np.mean(b)
    odds = defaultdict(dict)
    f = glob.glob(f'{P}/*/notes/storms100-{"today" if w == "today" else "fitted"}-late.odds'); assert len({tuple(sorted(open(g))) for g in f}) == 1   # the lines' order hangs on the threads
    for l in open(f[0]):
        s, h, c, p, x, _ = l.split()
        if p == '0' and int(s) < 16: odds[int(s), int(c)][int(h)] = float(x)
    N[w, 5] = N[w, 2] = np.array([first(v, RISE[w]) for v in odds.values()])
    print(f'{NAME[w]:8}' + '; '.join(f'{m} {a} {show(np.mean([y.mean() for y in S[w, m, a][0]]), err(S[w, m, a][0]))}' for m in (5, 2) for a in ('trap-all', 'trap6')) + f'; opens after {N[w, 5].mean():.1f} hands')
for w in ('trim', 'fitted'):
    print(f"{NAME[w]} less today's: " + '; '.join(f'{m} {a} {show(np.mean([(y-z).mean() for y, z in zip(S[w, m, a][0], S["today", m, a][0])]), err([y-z for y, z in zip(S[w, m, a][0], S["today", m, a][0])]))}' for m in (5, 2) for a in ('trap-all', 'trap6')))

# 3. the evening: figures.py's own account (credit, price, copies, lent, never below 0), begun with what the mask gave away, over the hands that are left
T = {'five': Evening(OLD, ['five']), 'weak': Evening(OLD, KINDS)}
def evening(w, many, m, more, n, mask, table, step=.05):
    if n != int(n):         # the mean count of hands isn't whole: between the two evenings beside it
        low = int(n); return (1 - n + low) * evening(w, many, m, more, low, mask, table, step) + (n - low) * evening(w, many, m, more, low + 1, mask, table, step)
    pays, credit, copies, lent = WORDS[w]
    # the gifts of the mask are booked in each account in full: a start that is higher by n x BOOKED
    credit = credit + n * BOOKED * many ** lent
    left = 300 - n
    return (left * T[table].best(pays, credit, copies, lent, many, m, more, step=step, hands=left) - 100 * n * mask) / 300
E = {}
print('\nHIS EVENING, bb/100, the middle and (one error up on the strike and one down on the mask)')
for many in (1, 2, 5):
    for w in WAYS:
        best = []
        n = N[w, many].mean()
        for a in (('trap-all',) if many == 1 else ('trap-all', 'trap6')):
            if many == 1: (m, e, _), more, (mask, off), table = strike(w, a), np.mean([y - z for y, z in notes[w, a]]), MASK['weak'], 'weak'
            else:
                x, more = S[w, many, a]; m, e = np.mean([y.mean() for y in x]) + behind(a), err(x); mask, off = MASK['five'][0] + wins[top], MASK['five'][1]; table = 'five'
            best.append((evening(w, many, m, more, n, mask, table), evening(w, many, m + e, more, n, mask - off, table), a, evening(w, many, m, more, n, 0, table), evening(w, many, m, more, 100, mask, table)))
        E[w, many] = b = max(best)
        print(f"{ {1: 'alone', 2: 'two', 5: 'five'}[many]:6}{NAME[w]:8} {b[0]:+.1f} ({max(x[1] for x in best):+.1f}) with {b[2]}, mask of {n:.1f} hands; mask for nothing {b[3]:+.1f}; charged all 100 hands {b[4]:+.1f}")
        E[w, many, 'up'] = max(x[1] for x in best)
    for w in ('trim', 'fitted'): print(f"      {NAME[w]} less today's {E[w, many][0] - E['today', many][0]:+.1f} ({E[w, many, 'up'] - E['today', many, 'up']:+.1f}), 5 allowed")

# 4. a longer mask against B alone
print('\nA LONGER MASK, B ALONE: the strike a hand that puts his evening 5 above today\'s (middle), and how far from the measured one')
m, e, _ = strike('trim', 'trap-all'); more = np.mean([y - z for y, z in notes['trim', 'trap-all']])
def need(n, goal, w='trim'):
    lo, hi = -1., 3.
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if evening(w, 1, mid, more, n, 1.41, 'weak', .2) < goal else (lo, mid)
    return hi
for n in (10, 20, 30, 50, 100):
    x, up = need(n, E['today', 1][0] + 5), need(n, 0)
    print(f'after {n:3} hands: {x:.3f} a hand, {x - m:+.3f} above the measured {m:+.3f} ({(x - m) / e:.0f} of its errors); to earn anything at all {up:.3f}')
one5 = [np.mean([y.mean() for y in S['trim', k, a][0]]) / k for k in (5, 2) for a in ('trap-all', 'trap6')]
print('what one of B is worth to him among five and two, after 100 hands: ' + ', '.join(f'{x:.3f}' for x in one5))
print(f'if B alone gave {max(one5):.3f} from the first open hand: evening after 10, 20, 30, 50, 100 hands ' + ', '.join(f"{evening('trim', 1, max(one5), more, n, 1.41, 'weak', .2):+.1f}" for n in (10, 20, 30, 50, 100)))
free, _, _ = strike('trim', 'trap6')
print(f"if trap6 could play that table as well as trap-all (he can't): B alone after {N['trim', 1].mean():.1f} hands {evening('trim', 1, free, more, N['trim', 1].mean(), 1.41, 'weak', .2):+.1f}")
print("B less today's alone, the error of the strikes on the same deals alone: %.1f bb/100 an evening" % (strike('trim', 'trap-all', new, ('today', new))[1] * (300 - N['trim', 1].mean()) / 3))
for a in ('trap-all', 'trap6'):      # the older disguises among five: after 100 hands less after 5 to 40
    for g in ('gives6', 'small1'):
        x = []
        for s in range(16):
            u, v = (glob.glob(f'{SEEDED}/{g}-fitted-{t}.trim_{a}_{s}_*.csv') for t in ('late', 'early'))
            if len(u) == len(v) == 1: u, v = deals(u[0]), deals(v[0]); x.append(np.array([u[i] - v[i] for i in u]))
        print(f'five of B, {g}, {a}: after 100 hands less after 5 to 40: ' + (f'{show(np.mean([y.mean() for y in x]), err(x))} ({len(x)} evenings)' if x else 'no rows'))
print('is there a trend? strike by session against the hand at which the gate opened, a slope a hand, and by thirds')
for w in WAYS:
    for a in ('trap-all', 'trap6'):
        x, y = [], []
        for k in KINDS:
            v = [(opened[w, k][s], (r[:, 0] - r[:, 1]).mean()) for (b, s), r in new[w, k].items() if b == a]
            c = np.mean([q[1] for q in v]); x += [q[0] for q in v]; y += [q[1] for q in v]
        x, y = np.array(x, float), np.array(y); d = x - x.mean(); g = (d * y).sum() / (d * d).sum(); r = y - y.mean() - g * d; o = (r @ r / (len(x) - 2) / (d @ d)) ** .5
        cut = [(x <= 6), (x > 6) & (x <= 10), x > 10]
        print(f'  {NAME[w]:8}{a:9} {g:+.4f} ± {o:.4f}; ' + ', '.join(f'{t} {show(y[c].mean(), se(y[c]))} ({c.sum()})' for t, c in zip(('5 to 6', '7 to 10', '11 on'), cut)) + f'; latest {x.max():.0f}')

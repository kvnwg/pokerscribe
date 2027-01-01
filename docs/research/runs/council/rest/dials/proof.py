#!/usr/bin/env python3
"""The lab's proof of README.md, its lines 1, 3 and 4: proof.py FOLDER, with p1/ (`next` leads) and p2/ (the base bot of the kit leads), an evening a file. Nothing is read before all 96 are there.
Line 2, without the plan, is held by engine/crates/council/tests/dials.rs."""
import glob
import math
import os
import sys

import dials

KNOWN = (6.4, 0.8)      # margin=0.7 over `next` in the lab: MORE_DICE.md


def load(folder, tables):
    got = {}
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        table, number = os.path.basename(f)[:-4].rsplit('-', 1)
        text = open(f, encoding='utf-8').read()
        forms = text.splitlines()[0].split()[2:]
        got.setdefault(table, {})[int(number)] = dials.evening(text, forms)
    if {t: len(x) for t, x in got.items()} != {t: 12 for t in tables}:
        sys.exit(f'NOT WHOLE: {folder} {({t: len(x) for t, x in got.items()})}')
    return got, forms


def weak(got, i, j=None, tables=dials.WEAK):
    return dials.together([dials.mean(e[0][i] - (e[0][j] if j is not None else 0) for e in got[t].values()) for t in tables])


def near(p, q=(0.0, 0.0)):
    return abs(p[0] - q[0]) <= 2 * math.hypot(p[1], q[1])


def main(folder):
    one, forms1 = load(os.path.join(folder, 'p1'), dials.WEAK)
    two, forms2 = load(os.path.join(folder, 'p2'), dials.TABLES)
    i, own, shared, alone = (forms1.index(x) for x in ('own:', 'own:', 'margin=0.7', 'own:margin=0.7'))
    n = sum(e[2][i][0] for x in one.values() for e in x.values())
    other = sum(e[2][i][1] for x in one.values() for e in x.values())
    worth = sum(abs(e[0][i]) for x in one.values() for e in x.values())
    good = [other == 0 and worth == 0]
    print(f'1. The base bot asked by itself: another move at {other} of {n} decisions, {worth} in all: {good[0]}')
    p = weak(one, shared)
    good.append(near(p, KNOWN))
    print(f'3. margin=0.7 over `next`: {dials.say(p)}, the page has {dials.say(KNOWN)}: {good[-1]}. By itself {dials.say(weak(one, alone))}; ' + ', '.join(f'{t} {dials.say(weak(one, shared, tables=(t,)))}' for t in dials.WEAK))
    p = weak(one, shared, alone)
    good.append(near(p))
    print(f'4. Shared less by itself, margin=0.7 under `next`: {dials.say(p)}: {good[-1]}')
    shared, alone = forms2.index('margin=0.35'), forms2.index('own:margin=0.35')
    for name, tables in (('the three weak kinds', dials.WEAK), ('all five tables', dials.TABLES)):
        p = weak(two, shared, alone, tables)
        good.append(near(p))
        print(f'   margin=0.35 under the base bot, {name}: {dials.say(p)} ({dials.say(weak(two, shared, tables=tables))} and {dials.say(weak(two, alone, tables=tables))}): {good[-1]}')
    print('THE PROOF HOLDS' if all(good) else 'IT DOES NOT HOLD')
    print('\nBeside it, for the choice of the crosses and the sizes: every form over the base bot, the weak kinds, folk, gut; the error that the deals alone make; ms at an open decision')
    for k, f in enumerate(forms2):
        deals = math.sqrt(sum(sum(e[1][k] for e in two[t].values()) / 144 for t in dials.WEAK)) / 3
        print(f'   {f:<18}{dials.say(weak(two, k))}  {dials.say(weak(two, k, tables=("folk",)))}  {dials.say(weak(two, k, tables=("gut",)))}   {deals:.2f}')
    for t in dials.TABLES:
        c = [sum(e[3][k] for e in two[t].values()) / 12 for k in range(3)]
        print(f'   {t}: {sum(e[2][0][0] for e in two[t].values()) / 12:.0f} open decisions an evening, {c[1] / 1e3:.0f} s for the play-outs, {c[2] / 1e3:.0f} s for the prices')


if __name__ == '__main__':
    main(sys.argv[1])

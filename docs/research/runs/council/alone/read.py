#!/usr/bin/env python3
"""The new trust rule at weak and strong tables: python3 read.py weak | strong | surer      (from this folder; README.md)

Every figure is bb/100 with one standard error over sessions, each changed move priced by 60 play-outs against the players at the table. The forms' names are the page's.
`weak` pairs with the rows of the first rented job (../bold/rented/rows.tar.xz), which were played on the same cards."""
import csv
import glob
import io
import os
import statistics as st
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'salt=1&home=seat&'
WAY, FIT, NEW = '&agree=off&bluffs=agree', '&pull=1:1:0.03', '&copies=2&counts=now'
OLD = {'today': B + 'pays=0.06&credit=7.5', 'V2': B + 'pays=0.19&credit=5' + WAY, 'bold-agreed': B + 'pays=0.06&credit=7.5&bold=0.19:1:agreed',
       'bold-fitted': B + 'pays=0.06&credit=7.5&bold=0.19:1:agreed' + FIT}
FORMS = {'alone-fitted': B + 'pays=0.19&credit=60' + NEW + WAY + FIT, 'alone-fitted, 99.9%': B + 'pays=0.19&credit=60' + NEW + WAY + FIT + '&sure=0.999',
         'alone-fitted, 99%': B + 'pays=0.19&credit=60' + NEW + WAY + FIT + '&sure=0.99', 'alone-fitted, 99.99%': B + 'pays=0.19&credit=60' + NEW + WAY + FIT + '&sure=0.9999',
         'alone-fitted-30': B + 'pays=0.19&credit=30' + NEW + WAY + FIT, 'alone-agreed': B + 'pays=0.19&credit=60' + NEW + WAY, 'alone-today': B + 'pays=0.06&credit=60' + NEW}
WEAK, STRONG = ['formula', 'amateur', 'learned', 'gut', 'folk'], ['small', 'second']


def take(rows, text, name):
    """Rows by (kind, session) and arm: chips and priced, bb/100. A figure that is there twice must be the same."""
    for r in csv.DictReader(text):
        at, x = rows.setdefault((name.split('-')[0], int(r['session'])), {}), (float(r['played']) / 3, float(r['priced']) / 3)
        assert int(r['illegal']) == 0, (name, r['session'])
        old = at.setdefault(r['arm'], x)
        assert abs(old[0] - x[0]) < 1e-3 and abs(old[1] - x[1]) < 1e-3, (name, r['session'], r['arm'], old, x)


def rows(*folders):
    out = {}
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(HERE, 'rows', folder, '*.csv'))):
            with open(path) as f:
                take(out, f, os.path.basename(path))
    return out


def rented():
    out = {}
    with tarfile.open(os.path.join(HERE, '..', 'bold', 'rented', 'rows.tar.xz')) as tar:
        for m in tar:
            if '/forms/' in '/' + m.name and m.name.endswith('.csv'):
                take(out, io.TextIOWrapper(tar.extractfile(m)), os.path.basename(m.name))
    return out


def mean(x):
    return st.mean(x), st.stdev(x) / len(x) ** 0.5


def table(kinds, data, lines):
    """One line for each (name, figure of a session's arms, or None where the session lacks an arm)."""
    print(' ' * 34 + ''.join(f'{k:>16}' for k in kinds) + f'{"mean of them":>16}')
    for name, figure in lines:
        by = {k: [x for x in (figure(at) for (kind, _), at in data.items() if kind == k) if x is not None] for k in kinds}
        have = {k: mean(x) for k, x in by.items() if len(x) > 7}
        if have:
            text = ''.join(f'{have[k][0]:+9.1f} ± {have[k][1]:4.1f}' if k in have else f'{"":>16}' for k in kinds)
            if len(have) == len(kinds) > 1:
                text += f'{sum(a for a, _ in have.values()) / len(kinds):+9.1f} ± {sum(e * e for _, e in have.values()) ** 0.5 / len(kinds):4.1f}'
            print(f'{name:34}' + text)


def less(a, b=None, what=1):
    return lambda at: None if a not in at or (b and b not in at) else at[a][what] - (at[b][what] if b else 0)


def main(which):
    kinds = STRONG if which != 'weak' else WEAK
    data = rows('strong', 'surer') if which != 'weak' else rows('weak', 'surer', 'lines/*')
    data = {k: v for k, v in data.items() if k[0] in kinds}
    if which == 'weak':
        for key, at in rented().items():
            if key in data:
                assert abs(at['plain'][0] - data[key]['plain'][0]) < 1e-3, ('other cards', key)
                data[key] = {**at, **data[key]}
    print('sessions:', {k: sum(1 for x in data if x[0] == k) for k in kinds})
    every = {**OLD, **FORMS}
    print('over the plain file, priced')
    table(kinds, data, [(n, less(a)) for n, a in every.items()])
    print("less today's council, on the same cards, priced")
    table(kinds, data, [(n, less(a, OLD['today'])) for n, a in every.items() if n != 'today'])
    print('less alone-fitted, on the same cards, priced')
    table(kinds, data, [(n, less(a, FORMS['alone-fitted'])) for n, a in FORMS.items() if n != 'alone-fitted'])
    print("alone-fitted less today's in chips, as the hands fell")
    table(kinds, data, [('alone-fitted', less(FORMS['alone-fitted'], OLD['today'], 0))])


if __name__ == '__main__':
    main(sys.argv[1])

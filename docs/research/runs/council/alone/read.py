#!/usr/bin/env python3
"""The new trust rule at weak and strong tables (from this folder; README.md):

    python3 read.py weak | strong | surer
    python3 read.py keeps KIND,KIND BASE FORM...     the lead of BASE and each FORM over today's council on the evenings that all of them have, and how much of BASE's lead each keeps

The forms and their names are those of forms.txt; the free machines' rows lie in rows/ or packed in rows.tar.xz. Every figure is bb/100 with one standard error over sessions, each changed move priced by
itself, unless it says "chips". `weak` and `keeps` pair with the rows of the first rented job (../bold/rented/rows.tar.xz), which were played on the same cards."""
import csv
import fnmatch
import glob
import io
import os
import random
import statistics as st
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
B = 'salt=1&home=seat&'
WAY, FIT, NEW = '&agree=off&bluffs=agree', '&pull=1:1:0.03', '&copies=2&counts=now'
OLD = {'today': B + 'pays=0.06&credit=7.5', 'V2': B + 'pays=0.19&credit=5' + WAY, 'bold-agreed': B + 'pays=0.06&credit=7.5&bold=0.19:1:agreed',
       'bold-fitted': B + 'pays=0.06&credit=7.5&bold=0.19:1:agreed' + FIT}
FORMS = {name: words for name, words in (x.rstrip('\n').split('\t') for x in open(os.path.join(HERE, 'forms.txt'), encoding='utf-8') if x.strip()) if name != 'today'}
FORMS['alone-fitted-0.9999'] = FORMS['alone-fitted'] + '&sure=0.9999'
WEAK, STRONG = ['formula', 'amateur', 'learned', 'gut', 'folk'], ['small', 'second']


def take(rows, text, name):
    """Rows by (kind, session) and arm: chips and priced, bb/100. A figure that is there twice must be the same."""
    for r in csv.DictReader(text):
        at, x = rows.setdefault((name.split('-')[0], int(r['session'])), {}), (float(r['played']) / 3, float(r['priced']) / 3)
        assert int(r['illegal']) == 0, (name, r['session'])
        old = at.setdefault(r['arm'], x)
        assert abs(old[0] - x[0]) < 1e-3 and abs(old[1] - x[1]) < 1e-3, (name, r['session'], r['arm'], old, x)


def rows(*folders):
    """The rows of these folders of rows/. A free machine may push a round again with more forms: every file is read, and `take` holds the figures against each other."""
    out, here, packed = {}, os.path.join(HERE, 'rows'), os.path.join(HERE, 'rows.tar.xz')
    if os.path.exists(packed):
        with tarfile.open(packed) as tar:
            for m in sorted(tar, key=lambda m: m.name):
                if m.name.endswith('.csv') and any(fnmatch.fnmatch(os.path.dirname(m.name), 'rows/' + x) for x in folders):
                    take(out, io.TextIOWrapper(tar.extractfile(m)), os.path.basename(m.name))
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(here, folder, '*.csv'))):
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


def everything(kinds):
    """The rows of these kinds, the weak ones with the rented job's beside them."""
    data = {}
    if any(k in STRONG for k in kinds):
        data.update(rows('strong*', 'surer'))
    if any(k in WEAK for k in kinds):
        weak = rows('weak', 'surer', 'lines/*')
        for key, at in rented().items():
            assert key not in weak or abs(at['plain'][0] - weak[key]['plain'][0]) < 1e-3, ('other cards', key)
            if key in weak:
                weak[key] = {**at, **weak[key]}
        data.update(weak)
    return {k: v for k, v in data.items() if k[0] in kinds}


def keeps(kinds, base, *names):
    """On the evenings that today's, `base` and all of `names` have: each one's lead over today's, and its part of base's lead. The errors of the last two columns: 400 times other evenings drawn."""
    kinds, forms, every = kinds.split(','), [base, *names], {**OLD, **FORMS}
    at = {k: [x for (kind, _), x in sorted(everything(kinds).items()) if kind == k and all(every[n] in x for n in ['today', *forms])] for k in kinds}
    print('evenings:', {k: len(x) for k, x in at.items()})
    if any(len(x) < 8 for x in at.values()):
        return print('too few')
    rng = random.Random(1)
    draws = [{k: [rng.randrange(len(x)) for _ in x] for k, x in at.items()} for _ in range(400)]
    for text, what in (('priced', 1), ('chips', 0)):
        lead = {n: {k: [y[every[n]][what] - y[every['today']][what] for y in x] for k, x in at.items()} for n in forms}
        whole = {n: st.mean(st.mean(x) for x in lead[n].values()) for n in forms}
        drawn = {n: [st.mean(st.mean(lead[n][k][j] for j in d[k]) for k in kinds) for d in draws] for n in forms}
        print(f"less today's council, {text}")
        for n in forms:
            part = [100 * a / b for a, b in zip(drawn[n], drawn[base])]
            print(f'{n:24}' + ' '.join(f'{k} {m:+6.1f} ± {e:4.1f} |' for k, (m, e) in ((k, mean(x)) for k, x in lead[n].items()))
                  + f' together {whole[n]:+6.1f} ± {st.stdev(drawn[n]):4.1f} | keeps {100 * whole[n] / whole[base]:.0f} ± {st.stdev(part):.0f} of 100')


def main(which):
    kinds = STRONG if which != 'weak' else WEAK
    data = everything(kinds)
    print('sessions:', {k: sum(1 for x in data if x[0] == k) for k in kinds})
    every = {**OLD, **FORMS}
    print('over the plain file, priced')
    table(kinds, data, [(n, less(a)) for n, a in every.items()])
    print("less today's council, on the same cards, priced")
    table(kinds, data, [(n, less(a, OLD['today'])) for n, a in every.items() if n != 'today'])
    print('less alone-fitted, on the same cards, priced')
    table(kinds, data, [(n, less(a, FORMS['alone-fitted'])) for n, a in FORMS.items() if n != 'alone-fitted'])
    print('less `lent`, on the same cards, priced')
    table(kinds, data, [(n, less(a, FORMS['lent'])) for n, a in FORMS.items() if n != 'lent'])
    print("less today's in chips, as the hands fell")
    table(kinds, data, [(n, less(a, OLD['today'], 0)) for n, a in FORMS.items()])


if __name__ == '__main__':
    keeps(*sys.argv[2:]) if sys.argv[1] == 'keeps' else main(sys.argv[1])

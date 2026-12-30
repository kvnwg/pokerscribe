"""Looked at after the reading, so it decides nothing: on which street does the thinking add less to `four-flopturn` than to `five`?

    python3 by_street.py FOLDER_WITH_FIVES_ROWS FOLDER_WITH_FOURS_ROWS small second bot formula amateur learned      # about 40 seconds a table

It takes the rows of both exams, both tests: what `both` (council and thinking) wins more than `council` in the same seat on the same cards, by the street of the changed move. Chips a hand
with a big blind of 100 are bb/100. `five`'s own table isn't in it: with five of `five` the old rows have another first arm."""
import glob, json, math, os, tarfile, sys
def rows(folder, part):
    out = {}
    for f in glob.glob(f'{folder}/{part}.from-*.tar.xz'):
        with tarfile.open(f) as t:
            for m in t:
                if m.name.endswith('.jsonl') and not os.path.basename(m.name).startswith('._'):
                    for l in t.extractfile(m):
                        r = json.loads(l); a = r['arms']
                        out[r['number']] = (r['hands'], [(x['streets'], x['decisions'], x['forks'], x['thinking'], x['ways']) for x in a[:2]])
    return out
def f(x):
    m = sum(x) / len(x); return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))
for t in sys.argv[3:]:
    for folder, name in ((sys.argv[1], 'five'), (sys.argv[2], 'four')):
        r = {}
        for k in (1, 2):
            for n, v in rows(folder, f'{t}-{k}').items(): r[k, n] = v
        d = [[(v[1][1][0][s] - v[1][0][0][s]) / v[0] for v in r.values()] for s in range(1, 4)]
        tot = f([sum(x) for x in zip(*d)]); st = [f(x) for x in d]; h = sum(v[0] for v in r.values())
        print(f"{t:8} {name}: thinking adds {tot[0]:+.2f} ± {tot[1]:.2f} | flop {st[0][0]:+.2f} ± {st[0][1]:.2f}, turn {st[1][0]:+.2f} ± {st[1][1]:.2f}, river {st[2][0]:+.2f} ± {st[2][1]:.2f} | {h:,} hands, in 100 of them {sum(v[1][1][2] for v in r.values())/h*100:.1f} moves changed, council {sum(v[1][0][2] for v in r.values())/h*100:.1f}", flush=True)

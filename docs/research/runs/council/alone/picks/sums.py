# sums.py ROWS : each cell of picks.sh in bb/100, by the reading of ../PICKS.md
import sys, numpy as np
from pk import read, load, W
at = sys.argv[1]
ROOF = {'T5': 36.4, 'B5': 62.6, 'T2': 12.8, 'B2': 17.5}; PAPER = {'T5': (13.5, 22.8), 'B5': (.9, 2.7), 'T2': (7.7, 9.0), 'B2': (3.2, 8.4)}
FORM = {'T5': (.30, 0), 'T2': (.12, 0), 'B5': (4.75, .19), 'B2': (.76, .19)}
by = lambda f: {(x['session'], x['hand']): x for x in load(f)}
plain = {t: {w: by(f'{at}/plain{t}/{w}.csv') for w in ('file', 'limps_1', 'trap-all')} for t in '52'}
def less(t, a, b, few):      # what `a` wins less `b` with the cards in `few`, a hand
    p = plain[t]; v = np.array([float(p[a][k]['won']) - float(p[b][k]['won']) for k in p[b] if few(int(p[b][k]['tenth']))]); return v.mean(), v.std() / len(v) ** .5
bad = lambda x: x > 2
for t in '52': print('plain files, chair', t, 'other cards: weak hand less our file %+.2f ± %.2f, trap-all less our file %+.2f ± %.2f; all cards: trap-all less our file %+.2f ± %.2f' % (*less(t, 'limps_1', 'file', bad), *less(t, 'trap-all', 'file', bad), *less(t, 'trap-all', 'file', lambda x: True)))
for cell in ('T5', 'B5', 'T2', 'B2'):
    for way in ('eager', 'patient'):
        import os.path
        if not os.path.exists(f'{at}/{way}/{cell}/done'): continue
        r, n, S, ch, good, fl = read(f'{at}/{way}/{cell}/picks_trap-all_limps_1.csv', *((FORM[cell][0], int(cell[1]), FORM[cell][1])))
        own = [sum(ch[j] * W[int(r[j]['tenth'])] for j in range(n) if r[j]['session'] == s) / 300 for s in sorted({x['session'] for x in r})]
        A, G = sum(ch) / S, sum(ch[j] for j in range(n) if good[j]) / S
        shut = [j for j in range(n) if r[j]['want'] == '1' and fl('high', j) < 0 and fl('paid', j) > 0]
        weak = sum(x['want'] == '2' for x in r) / n; one = sum(fl('cost', j) for j in range(n)) / n
        cost = 100 * (one - weak * less(cell[1], 'limps_1', 'file', bad)[0])
        take, e = ROOF[cell] * np.mean(own), ROOF[cell] * np.std(own, ddof=1) / S ** .5
        # and against `trap-all` with every hand, which needs no steering: what the hands of our file's leave lying at plain files
        book = sum(x['want'] in '03' for x in r) / n
        f = plain[cell[1]]['file']; base = np.array([fl('won', j) - float(f[r[j]['session'], r[j]['hand']]['won']) for j in range(n)])
        print(f'{cell} {way:8} charged {A:5.1f}, good {G / max(A, 1e-9):4.0%}; wanted and shut {len(shut) / S:4.1f}, opened {sum(ch[j] > 0 for j in shut) / max(1, len(shut)):4.0%}; strikes {take:+5.1f} ± {e:.1f} (all alike {ROOF[cell] * A / 300:+5.1f}), steering -{cost:4.1f}, left {take - cost:+5.1f}; paper {PAPER[cell][0]:+5.1f} without picking, {PAPER[cell][1]:+5.1f} with; book hands {book:.0%} leave {100 * book * less(cell[1], "trap-all", "file", bad)[0]:.0f}; chips less our file on the same cards {100 * base.mean():+.0f} ± {100 * base.std() / n ** .5:.0f}')

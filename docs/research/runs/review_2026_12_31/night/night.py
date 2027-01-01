#!/usr/bin/env python3
"""The night kit of the review of 31 December 2026 (PLAN.md): who plays what, in which order, and what the rows say.

night.py sizes [N]            core hours, and the hours of N machines
night.py share M N            the blocks of machine M of N in their order: WHAT FIRST COUNT, one a line
night.py play WHAT FIRST COUNT   plays a block, rows on stdout. BIN, FIVE, CARDS, MEND and WEEK (GROUPS@FILE) name the files
night.py same FILE            whether two bots that need no file did at the folk's tables 0 to 19 what they did on 25 December (exam/after/known.json)
night.py try                  two hands of every part, never counted, and a check number for each: the same on every machine
night.py read FOLDER          the one reading, when everything is there (FOLDER: rows of all machines, packed or not). It reads nothing before
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import tarfile

import names

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ('formula', 'amateur', 'learned')
FOLK = 1317844       # the folk's open people, tables 0 to 399: the older bots' rows lie there (exam/after)
GUT = 1322848        # gut's people (1,322,842 was set aside, PLAN.md, The rules of the run)
FOLK_CARDS = None    # `evenings` takes the cards of those rows by itself
HANDS = int(os.environ.get('HANDS', 300))
RELATED = int(os.environ.get('RELATED', 60))      # evenings of each kind in part 2, with and without relatives
SHORT = float(os.environ.get('SHORT', 1))          # the lab's tries play a part of everything

# What is played: the part, the program, who against whom (or who alone), the table, the seed of the people, the seed of the cards, evenings, evenings in a block, core seconds an evening of 300 hands.
PIECES = {
    'folk-price': (1, 'price', 'next B', 'folk:still', FOLK, 1322841, 400, 20, 490),
    'folk-next': (1, 'chips', 'next', 'folk', FOLK, FOLK_CARDS, 400, 20, 240),
    'folk-B': (1, 'chips', 'B', 'folk', FOLK, FOLK_CARDS, 400, 20, 175),
    'folk-five': (1, 'chips', 'five', 'folk', FOLK, FOLK_CARDS, 400, 20, 175),
    'gut-price': (1, 'price', 'next B', 'gut', GUT, 1322843, 200, 20, 190),
    'gut-next': (1, 'chips', 'next', 'gut', GUT, FOLK_CARDS, 200, 20, 135),
    'gut-B': (1, 'chips', 'B', 'gut', GUT, FOLK_CARDS, 200, 20, 110),
    'gut-five': (1, 'chips', 'five', 'gut', GUT, FOLK_CARDS, 200, 20, 110),
    'week': (3, 'forks', 'next alone', 'strong:week', None, 1322844, 170, 17, 310),
}
SECONDS = {'with': (585, 450, 440), 'without': (295, 230, 210)}
for i, kind in enumerate(KINDS):
    for how in ('with', 'without'):
        PIECES[f'{kind}-{how}'] = (2, 'price', 'next B', kind, 1316697, 1322845 + i, RELATED, 10, SECONDS[how][i])
ORDER = (1, 3, 2)
PRACTICE = 1322880   # the cards of what is only tried
LAB = bool(os.environ.get('LAB'))      # a try in the lab: practice cards and practice people of gut, and no row of B0's


def evenings(what):
    n = PIECES[what][6]
    return n if SHORT == 1 else max(2, round(n * SHORT))


def blocks():
    """All blocks, part 1 first, then 3, then 2, and in each part the longest first."""
    out = []
    for what, p in PIECES.items():
        n = evenings(what)
        out += [(ORDER.index(p[0]), -p[8] * min(p[7], n - first), what, first, min(p[7], n - first)) for first in range(0, n, p[7])]
    return sorted(out, key=lambda b: (b[0], b[1], list(PIECES).index(b[2]), b[3]))


def share(m, n):
    """Block by block to whoever has least to do so far: everybody gets a mix, in the common order, and all are done at about the same time."""
    load, mine = [0.0] * n, []
    for _, less, what, first, count in blocks():
        k = min(range(n), key=lambda i: (load[i], i))
        load[k] -= less
        if k == m - 1:
            mine.append((what, first, count))
    return mine, load


def command(what, first, count, hands=None, seed=None):
    _, how, who, table, players, cards, *_ = PIECES[what]
    env = os.environ
    if LAB:
        seed, players = PRACTICE, PRACTICE if players == GUT else players
    kinds = names.LEFT[what.split('-')[0]] if what.endswith('-without') else names.KINDS
    bot = names.names(env['FIVE'], env['CARDS'], env['MEND'], kinds)
    where = ['--first', first, '--hands', hands or HANDS, '--threads', env.get('THREADS', 4)]
    if how == 'chips':
        out = ['evenings', '--agent', bot[who], '--table', table, '--players', players, '--sessions', count] + (['--seed', seed] if seed else [])
    else:
        a, b = (bot[x] if x != 'alone' else 'file:' + bot[x] for x in who.split())
        out = ['forks', '--plain', bot['file'], '--arms', f'more:{a} than {b}', '--seed', seed or cards, '--count', count, '--each', 'no']
        if how == 'price':
            out += ['--price-on', bot['on'], '--deals', 100, '--table', table, '--players', players]
        else:      # the exam's words at strong tables
            out += ['--table', 'strong:week:' + env['WEEK'], '--ways', 'own,all', '--own-parts', 40, '--last-cards', 24, '--pairs', 300, '--whole-from', 20]
    return [str(x) for x in [os.path.join(env['BIN'], out[0])] + out[1:] + where]


def play(what, first, count):
    return subprocess.call(command(what, first, count), stdin=subprocess.DEVNULL)


def practice(what):
    """The sha256 of two practice hands' row, without the seconds in it."""
    out = subprocess.run(command(what, 0, 1, hands=2, seed=PRACTICE), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    d = json.loads(out)
    d.pop('seconds', None)
    for arm in d.get('arms', []):
        arm.pop('thinking', None), arm.pop('pricing', None)
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()


# --- the reading ---------------------------------------------------------------------------------------

def rows(folder):
    """{what: {evening: bb/100}} and the same for the chips beside a price. Every evening once, and nothing that isn't in the plan."""
    texts, checks = [], {}
    for at, _, files in sorted(os.walk(folder)):
        for f in sorted(files):
            path = os.path.join(at, f)
            if f.endswith('.tar.xz'):
                with tarfile.open(path) as z:
                    checks[f] = ''.join(z.extractfile(m).read().decode() for m in z.getmembers() if os.path.basename(m.name) == 'practice.txt')
                    texts += [(os.path.basename(m.name), z.extractfile(m).read().decode()) for m in z.getmembers() if m.isfile() and m.name.endswith('.jsonl')]
            elif f.endswith('.jsonl'):
                texts.append((f, open(path, encoding='utf-8').read()))
    if len(set(checks.values())) > 1:
        sys.exit('THE PRACTICE HANDS DIFFER, so nothing is read: ' + ', '.join(f'{f} {hashlib.sha256(x.encode()).hexdigest()[:8]}' for f, x in sorted(checks.items())))
    main, chips, odd = {}, {}, 0
    for name, text in texts:
        what = name[:-len('.jsonl')].rsplit('.', 1)[0]
        if what not in PIECES:
            continue
        for line in text.splitlines():
            d = json.loads(line)
            if PIECES[what][1] == 'chips':
                n, x, c, off = d['session'], d['bb_per_100'][0], None, sum(d['illegal'])
            else:
                arm, k = d['arms'][0], 1.0 / d['hands']      # chips over the evening, 100 a blind: bb/100
                n, x, c, off = d['number'], arm['ways'][1] * k, arm['chips'] * k, arm['odd']
                assert d['hands'] == HANDS, f'{name}: an evening of {d["hands"]} hands'
            had = main.setdefault(what, {}).setdefault(n, x)
            assert abs(had - x) < 1e-6, f'{what}, evening {n}: two rows that differ'
            if c is not None:
                chips.setdefault(what, {})[n] = c
            odd += off
    missing = [f'{what} {sorted(set(range(evenings(what))) - set(main.get(what, {})))[:5]}' for what in PIECES if set(main.get(what, {})) != set(range(evenings(what)))]
    if missing:
        sys.exit('NOT WHOLE, so nothing is read: ' + '; '.join(missing))
    return main, chips, odd


def mean(xs):
    xs = list(xs)
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def less(a, b):
    return mean(a[n] - b[n] for n in sorted(a))


def together(parts, weights=None):
    w = weights or [1 / len(parts)] * len(parts)
    return sum(k * p[0] for k, p in zip(w, parts)), math.sqrt(sum((k * p[1]) ** 2 for k, p in zip(w, parts)))


def say(p, digits=2):
    return f'{p[0]:+.{digits}f} ± {p[1]:.{digits}f}'


def ends(p):
    return p[0] - 1.96 * p[1], p[0] + 1.96 * p[1]


def old_rows(path):
    return {d['session']: d['bb_per_100'][0] for d in map(json.loads, open(path, encoding='utf-8')) if d['session'] < 400}


def people(p):
    low, high = ends(p)
    return 'STANDS' if low > 25 else 'FALLS' if high < 25 else 'OPEN'


def relatives(with_, without):
    return 'HANGS ON RELATIVES' if ends(without)[1] < with_[0] / 2 else 'NOT SHOWN TO HANG ON RELATIVES'


def stranger(p):
    return 'HOLDS' if ends(p)[0] > -0.75 else 'DOES NOT HOLD'


def ahead(p):
    return 'AHEAD' if p[0] >= 2 * p[1] else 'NOT AHEAD BY 2 ERRORS'


def read(folder):
    main, chips, odd = rows(folder)
    print('Everything is there. bb/100, one standard error over evenings\n')
    print('1. PEOPLE')
    b0 = {t: dict.fromkeys(range(400), 0.0) if LAB else old_rows(os.path.join(HERE, path)) for t, path in (('folk', '../../exam/after/b0-rows.jsonl'), ('gut', 'b0-gut.jsonl'))}
    for t in ('folk', 'gut'):
        won = {b: main[f'{t}-{b}'] for b in ('next', 'B', 'five')}
        won['B0'] = {n: b0[t][n] for n in won['next']}
        price = mean(main[f'{t}-price'].values())
        print(f'  {t}: next less B {say(price)} (95%: {ends(price)[0]:+.1f} to {ends(price)[1]:+.1f}); by the coin in plain chips {say(mean(chips[f"{t}-price"].values()), 1)}')
        print('    whole evenings in plain chips: ' + ', '.join(f'{b} {say(mean(x.values()), 1)}' for b, x in won.items()))
        print('    ' + ', '.join(f'{a} less {b} {say(less(won[a], won[b]), 1)}' for a, b in (('next', 'B'), ('next', 'five'), ('B', 'five'), ('next', 'B0'), ('B', 'B0'), ('five', 'B0'))))
        apart = price[0] - less(won['next'], won['B'])[0], math.hypot(price[1], less(won['next'], won['B'])[1])
        print(f'    the ruler less those chips {say(apart, 1)}' + (': MORE THAN 2.5 ERRORS APART' if abs(apart[0]) > 2.5 * apart[1] else ''))
        if t == 'folk':
            print(f'    "+33 more at weak tables", the line at 25: {people(price)}. The forecast was 14 to 17')
        print(f'    next against B0: {ahead(less(won["next"], won["B0"]))}')
    print('2. WITHOUT RELATIVES')
    both = {how: [mean(main[f'{k}-{how}'].values()) for k in KINDS] for how in ('with', 'without')}
    for i, k in enumerate(KINDS):
        a, b = main[f'{k}-with'], main[f'{k}-without']
        print(f'  {k}: with {say(both["with"][i])}, without {say(both["without"][i])}, less {say(less(a, b))}; chips by the coin {say(mean(chips[f"{k}-with"].values()), 1)} and {say(mean(chips[f"{k}-without"].values()), 1)}')
    w, o = together(both['with']), together(both['without'])
    half = together([mean(main[f'{k}-without'][n] - main[f'{k}-with'][n] / 2 for n in main[f'{k}-with']) for k in KINDS])
    print(f'  all three: with {say(w)}, without {say(o)} (upper 95% end {ends(o)[1]:+.2f}, half of what stands with them {w[0] / 2:+.2f}): {relatives(w, o)}')
    print(f'  beside it, both errors counted: without less half of with {say(half)}')
    print('3. AN UNKNOWN STRONG ONE')
    p = mean(main['week'].values())
    print(f'  next less its own file with the thinking, at five week bots: {say(p)} (95% lower end {ends(p)[0]:+.2f}, the line is -0.75): {stranger(p)}; in plain chips {say(mean(chips["week"].values()), 1)}')
    print(f'\nMoves that somebody may not make, or chances other than told: {odd}')


def main(args):
    if args[:1] == ['sizes']:
        n = int(args[1]) if len(args) > 1 else 17
        load = share(1, n)[1]
        for part in ORDER:
            print(f'part {part}: {sum(-b[1] for b in blocks() if ORDER[b[0]] == part) * HANDS / 300 / 3600:.0f} core hours')
        print(f'all: {sum(load) / 3600:.0f} core hours, {max(load) / 4 / 3600:.2f} hours on the longest of {n} machines of 4 cores')
    elif args[:1] == ['share'] and len(args) == 3:
        for b in share(int(args[1]), int(args[2]))[0]:
            print(*b)
    elif args[:1] == ['play'] and len(args) == 4:
        sys.exit(play(args[1], int(args[2]), int(args[3])))
    elif args[:1] == ['same'] and len(args) == 2:
        known = json.load(open(os.path.join(HERE, '../../exam/after/known.json'), encoding='utf-8'))['people']['rows']
        here = [json.loads(line)['bb_per_100'] for line in open(args[1], encoding='utf-8')]
        if len(here) != len(known) or any(abs(x - y) > 1e-9 for a, b in zip(here, known) for x, y in zip(a, b)):
            sys.exit("the folk's tables are not those of the older rows")
    elif args == ['try']:
        for what in PIECES:
            print(what, practice(what), flush=True)
    elif args[:1] == ['read'] and len(args) == 2:
        read(args[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])

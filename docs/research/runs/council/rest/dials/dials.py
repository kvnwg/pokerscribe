#!/usr/bin/env python3
"""The kit of all small dials (README.md): who plays what, and what the rows say.

dials.py sizes [N]           core hours, and the hours of N machines
dials.py share M N           the evenings of machine M of N in their order: TABLE NUMBER, one a line
dials.py play TABLE NUMBER FILE   an evening, rows to FILE. BIN, FIVE, CARDS and MEND name the files
dials.py try FOLDER          practice at every table, never counted: the base bot asked by itself has to play the base bot's moves. Prints a check number for each: the same on every machine
dials.py read FOLDER         the one reading, when everything is there (FOLDER: the packs of all machines). It reads nothing before
SECOND='FORM FORM'           before any of them: the second look at the winners, on evenings of its own
"""
import hashlib
import math
import os
import re
import subprocess
import sys
import tarfile

TABLES = ('formula', 'amateur', 'learned', 'folk', 'gut')
WEAK = TABLES[:3]
# The base bot: `next`'s council to the letter, with the two words that sit in the exam (test_dials.py holds it against FROZEN_NEXT.md)
COUNCIL = 'salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1'
PLAN, TOLD, BASE = 'ahead=12:2&trust=10:0.2', 'shared=off', 'deals=2&margin=0.7'
SINGLES = ('margin=1', 'margin=0.5', 'margin=0.35', 'hedge=0', 'hedge=0.15', 'door=0.01', 'fits=10:0.3', 'rise=0.01',
           'say=G:2', 'say=G:0.5', 'say=T:2', 'say=T:0.5', 'say=D:2', 'say=D:0.5', 'say=R:2', 'say=R:0.5')
CROSSED = ('margin=0.35', 'hedge=0', 'door=0.01')         # the three best dials of the lab's proof, each at its best value (README.md)
CROSSES = tuple('&'.join(x for i, x in enumerate(CROSSED) if n >> i & 1) for n in (3, 5, 6, 7))
FORMS = SINGLES + CROSSES
PEOPLE = {'formula': 1316651, 'amateur': 1316651, 'learned': 1316651, 'folk': 1317853, 'gut': 1323251}
FIRST = {'cards': 1323241, 'number': 9000, 'rounds': 110}      # the first look
AGAIN = {'cards': 1323246, 'number': 9500, 'rounds': 70}       # the winners' second look
SECONDS = {'formula': 470, 'amateur': 430, 'learned': 370, 'folk': 400, 'gut': 180}      # of a core for an evening: the lab's with 100 deals a price, and a third more for the bigger file
HANDS, DEALS = int(os.environ.get('HANDS', 300)), int(os.environ.get('DEALS', 100))
PRACTICE = {'cards': 1323279, 'people': 1323280, 'hands': 40, 'deals': 20}
KNOWN = (-4.80, 0.52)      # `margin=1` under this base bot on the real file: MORE_DICE_REAL.md
NOT_SAFE = {      # who loosens the safety, and what the pages have for the cheats
    'margin': 'daring: both words of the base bot gave the cheats at most 0.9 ± 1.9 more than `next` (alone/told_cheat/dice/README.md). Below 0.7 nobody has asked them',
    'hedge': 'the brake against copies of our file: twice and three times of it took 2.4 and 3.6 off an attacker\'s 14.9 (council/PLAN.md, 484 to 509). Below 0.3 nobody has asked',
    'door': 'the door of a bot that isn\'t told: a flat one lost about 0.5 among strong strangers (alone/STRONG_TABLES.md). The cheats haven\'t been asked',
    'fits': 'the lock: 10 + 0.3 left the clever cheat +2.8 ± 0.7 (up to +4.5) and the told one +4.8 (up to +7.6), 5 and 7.5 allowed; 10 + 0.2 about 0.7 of that (alone/told_cheat/fits/README.md)',
}
LOOSER = ('margin=0.5', 'margin=0.35', 'hedge=0', 'hedge=0.15', 'door=0.01', 'fits=10:0.3')

second = tuple(os.environ.get('SECOND', '').split())
LOOK = dict(AGAIN if second else FIRST)
PART = 0.67 if second else 1      # of those seconds: fewer forms, fewer moves to price
LOOK['rounds'] = int(os.environ.get('ROUNDS', LOOK['rounds']))      # the lab's tries play fewer
forms = second or FORMS


def evenings():
    return [(t, LOOK['number'] + r) for r in range(LOOK['rounds']) for t in TABLES]


def share(m, n):
    """Evening by evening to whoever has least to do so far, in the common order: everybody gets a mix, and all are done at about the same time."""
    load, mine = [0.0] * n, []
    for t, number in evenings():
        k = min(range(n), key=lambda i: (load[i], i))
        load[k] += PART * SECONDS[t]
        if k == m - 1:
            mine.append((t, number))
    return mine, load


def command(table, number, out, practice=False):
    env = os.environ
    file = f'{env["FIVE"]}?tables={env["CARDS"]}&read=never-all-in+near-all-in+tiny-first&map=1&patch={env["MEND"]}?from=1.6&kinds=GTDR&notes=on&gate=on&hedge=0.3'
    cards, people, hands, deals = LOOK['cards'] + TABLES.index(table), PEOPLE[table], HANDS, DEALS
    if practice:
        cards, hands, deals = PRACTICE['cards'], PRACTICE['hands'], PRACTICE['deals']
        people = PRACTICE['people'] if table == 'gut' else people
    return [env['BIN'], file, table, people, cards, number, 1, hands, deals, out, 1, f'{COUNCIL}&{BASE}&{PLAN}&{TOLD}', f'{COUNCIL}&{TOLD}', *forms, *(['own:'] if practice else [])]


def play(table, number, out, practice=False):
    return subprocess.call([str(x) for x in command(table, number, out, practice)], stdin=subprocess.DEVNULL)


def practice(folder):
    outs = {t: os.path.join(folder, f'practice-{t}') for t in TABLES}
    running = {t: subprocess.Popen([str(x) for x in command(t, i, outs[t], True)], stdin=subprocess.DEVNULL) for i, t in enumerate(TABLES)}
    wrong, seen = [t for t, p in running.items() if p.wait()], 0
    if wrong:
        sys.exit(f'it stopped at {wrong}')
    for t in TABLES:
        rows = [line.rstrip('\n').split(',') for line in open(outs[t], encoding='utf-8') if line[0] != '#']
        if any(r[12][0] != r[12][-1] for r in rows):
            sys.exit(f'{t}: the base bot asked by itself plays another move')
        seen += len(rows)
        kept = '\n'.join(','.join(r[:6] + r[9:]) for r in rows)
        print(t, len(rows), hashlib.sha256(kept.encode()).hexdigest(), flush=True)
    if seen < 20:
        sys.exit(f'only {seen} open decisions in all the practice')


# --- the reading ---------------------------------------------------------------------------------------

def evening(text, asked):
    """What every form wins more than the base bot in an evening, bb/100; the noise of the deals in it; open decisions, those with another move, odd ranges, and ms for the play-outs and for the prices."""
    lines = text.splitlines()
    assert lines[0].split() == ['#', 'base', *asked], 'other forms than asked'
    won, noise, sums = [0.0] * len(asked), [0.0] * len(asked), [[0, 0] for _ in asked]
    count = [0, 0.0, 0.0]
    for line in lines[1:]:
        r = line.split(',')
        worth, errors = ([float(x) for x in r[k].split('|')] for k in (10, 11))
        assert len(r[12]) == len(asked) + 1 and worth[0] == 0
        count = [count[0] + int(r[4]), count[1] + float(r[7]), count[2] + float(r[8])]
        for i, x in enumerate(r[12][1:]):
            k = ord(x) - ord('a')
            won[i] += worth[k]
            noise[i] += errors[k] ** 2
            sums[i][0] += 1
            sums[i][1] += x != r[12][0]
    return [x * 100 / HANDS for x in won], [x * (100 / HANDS) ** 2 for x in noise], sums, count


def gather(folder):
    """{(table, number): evening}. Every evening once; the same one from two machines has to be the same."""
    got, checks = {}, {}

    def take(name, text):
        m = re.fullmatch(r'(\w+)-(\d+)\.csv', os.path.basename(name))
        if m and (m[1], int(m[2])) in wanted:
            e = evening(text, forms)
            had = got.setdefault((m[1], int(m[2])), e)
            assert had[0] == e[0], f'{name}: two evenings that differ'
    wanted = set(evenings())
    for at, _, files in sorted(os.walk(folder)):
        for f in sorted(files):
            path = os.path.join(at, f)
            if f.endswith('.tar.xz'):
                with tarfile.open(path) as z:
                    for x in z:
                        if x.isfile() and os.path.basename(x.name) == 'practice.txt':
                            checks[f] = z.extractfile(x).read().decode()
                        elif x.isfile() and x.name.endswith('.csv'):
                            take(x.name, z.extractfile(x).read().decode())
            elif f.endswith('.csv'):
                take(path, open(path, encoding='utf-8').read())
    if len(set(checks.values())) > 1:
        sys.exit('THE PRACTICE HANDS DIFFER, so nothing is read: ' + ', '.join(f'{f} {hashlib.sha256(x.encode()).hexdigest()[:8]}' for f, x in sorted(checks.items())))
    missing = sorted(wanted - set(got))
    if missing:
        sys.exit(f'NOT WHOLE, so nothing is read: {len(missing)} evenings are missing, the first {missing[:5]}')
    return got


def mean(xs):
    xs = list(xs)
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def together(parts):
    return sum(p[0] for p in parts) / len(parts), math.sqrt(sum(p[1] ** 2 for p in parts)) / len(parts)


def figures(got, form, less=None):
    """By table; `weak`: the mean of the three weak kinds, whose players were made by those who made our models; `others`: that of the folk and gut, whom others made blind."""
    i, j = forms.index(form), None if less is None else forms.index(less)
    out = {t: mean(e[0][i] - (0 if j is None else e[0][j]) for (x, _), e in sorted(got.items()) if x == t) for t in TABLES}
    return {**out, 'weak': together([out[t] for t in WEAK]), 'others': together([out['folk'], out['gut']])}


def holds(by, errors):
    """The rule: so many errors ahead at the three weak kinds together, by at least +1, and not 2 errors behind at the folk or at gut."""
    return by['weak'][0] >= max(1.0, errors * by['weak'][1]) and all(by[t][0] > -2 * by[t][1] for t in ('folk', 'gut'))


def parts(form):
    return form.split('&')


def worth_it(won, got):
    """Those of `won` in their order, but a cross only if it is also 2 errors ahead of each other winner that is a part of it."""
    def ahead(form, other):
        x = figures(got, form, other)['weak']
        return x[0] >= 2 * x[1]
    return [f for f in won if all(ahead(f, g) for g in won if set(parts(g)) < set(parts(f)))]


def asked_again(won, got):
    """The second look: the best of `won`, its parts that won by themselves, then the next best until there are four; and the best margin crossed with the best hedge, if that cross wasn't asked yet."""
    fair = worth_it(won, got)
    out = fair[:1] + [g for g in won if fair and g in parts(fair[0]) and g != fair[0]]
    out += [f for f in fair if f not in out][:max(0, 4 - len(out))]
    best = [next((f for f in won if f.startswith(x) and '&' not in f), None) for x in ('margin=', 'hedge=')]
    cross = '&'.join(best) if all(best) else None
    return out + ([cross] if cross and cross not in forms else [])


def say(p):
    return f'{p[0]:+6.2f} ± {p[1]:4.2f}'


def unsafe(form):
    return [NOT_SAFE[x.split('=')[0]] for x in parts(form) if x in LOOSER]


def read(folder):
    got = gather(folder)
    look, errors = ('THE SECOND LOOK', 2.0) if second else ('THE FIRST LOOK', 2.5)
    print(f'{look}: {LOOK["rounds"]} evenings at each of the five tables, everything is there. bb/100 more than the base bot (`next` with {BASE}), one standard error over evenings\n')
    by = {f: figures(got, f) for f in forms}
    if 'margin=1' in forms:
        x, e = by['margin=1']['weak']
        off = (x - KNOWN[0]) / math.hypot(e, KNOWN[1])
        print(f'The figure we know: margin=1 has {say((x, e))} at the weak kinds, MORE_DICE_REAL {say(KNOWN)}, {abs(off):.1f} errors apart: ' + ('THE CHAIR AGREES' if abs(off) <= 2 else 'THE CHAIR IS WRONG, nothing below counts') + '\n')
    names = ('weak', *WEAK, 'others', 'folk', 'gut')
    print(f'{"":<34}' + ''.join(f'{t:>15}' for t in names) + '   other moves, noise of the deals')
    for f in sorted(forms, key=lambda f: -by[f]['weak'][0]):
        i = forms.index(f)
        other = [sum(e[2][i][k] for (t, _), e in got.items() if t in WEAK) for k in (0, 1)]
        deals = math.sqrt(sum(sum(e[1][i] for (t, _), e in got.items() if t == w) / LOOK['rounds'] ** 2 for w in WEAK)) / 3
        print(f'{f:<34}' + ''.join(f'{say(by[f][t]):>15}' for t in names) + f'   {100 * other[1] / max(1, other[0]):4.1f}%, {deals:.2f}')
    won = [f for f in sorted(forms, key=lambda f: -by[f]['weak'][0]) if holds(by[f], errors)]      # the best first
    print(f'\n{"HOLD AGAIN" if second else "GO ON to the second look"}: ' + (', '.join(won) or 'none'))
    for f in won:
        for x in unsafe(f):
            print(f'  {f} loosens the safety: {x}')
    if second and won:
        print('TO THE EXAM: ' + worth_it(won, got)[0])      # a single form is always there, or a cross without one
    elif won:
        print(f'The words for the second look: SECOND={"~~".join(asked_again(won, got))}')
    counts = [sum(e[3][k] for e in got.values()) for k in range(3)]
    n = sum(e[2][0][0] for e in got.values())
    print(f'\nOdd ranges: {counts[0]}. {n / len(got):.0f} open decisions an evening, {counts[1] / max(1, n):.0f} ms for the play-outs and {counts[2] / max(1, n):.0f} ms for the prices at each')


def main(args):
    if args[:1] == ['sizes']:
        n = int(args[1]) if len(args) > 1 else 17
        load = share(1, n)[1]
        print(f'{len(forms)} forms, {len(evenings())} evenings: {sum(load) / 3600:.0f} core hours, {max(load) / 4 / 3600:.2f} hours on the longest of {n} machines of 4 cores')
    elif args[:1] == ['share'] and len(args) == 3:
        for x in share(int(args[1]), int(args[2]))[0]:
            print(*x)
    elif args[:1] == ['play'] and len(args) == 4:
        sys.exit(play(args[1], int(args[2]), args[3]))
    elif args[:1] == ['try'] and len(args) == 2:
        practice(args[1])
    elif args[:1] == ['read'] and len(args) == 2:
        read(args[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])

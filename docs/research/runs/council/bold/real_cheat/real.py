#!/usr/bin/env python3
"""The reading of REAL_FILES.md: what a strong stranger with a file of his own takes from today's council, from B (`trim`) and from A (`fitted`).

    python3 real.py gather TO ARCHIVE...     the machines' archives (rows/machine-*.tar.xz) in a new folder TO
    python3 real.py perfect TO FOLDER        beside them the perfect cheat's rows on the same cards: FOLDER is what ../../alone/safer/read.py gather made
    python3 real.py read TO                  the reading

Big blinds a hand, or bb/100 where it says so, ± one standard error (by session or by deal, the larger one)."""
import csv
import importlib.util
import math
import os
import re
import shutil
import sys
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

# Two programs here are called read.py: the one beside this gets a name of its own, and finds the other one by itself.
SPEC = importlib.util.spec_from_file_location("cheats", Path(__file__).resolve().parent / "read.py")
T = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(T)

R, Q, P, show = T.R, T.Q, T.P, T.show
KINDS = ("formula", "amateur", "learned")
WAYS = {"today": "today's council", "trim": "B, trim-rise-0.02", "fitted": "A, lent-rise-0.02"}
# Beside its way of playing: the price of a hand, how it goes with the number of ours (copies=), the credit, whether that is shared (lent=), and by how much the gate climbs with every hand.
WORDS = {"today": (0.06, 1, 7.5, 0, 0.0), "trim": (0.19, 2, 60, 1, 0.02), "fitted": (0.19, 2, 60, 1, 0.02)}
CHEATS = {"": "the perfect cheat (has our file)", "-his": "the realistic cheat (has his own)"}
STRIKES = "1320363-300"


def gather(to, *archives):
    to = Path(to)
    if to.exists(): sys.exit(f"{to} is there: take a new folder")
    for a in archives:
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(a) as tar: tar.extractall(tmp, filter="data")
            for f in sorted(x for x in Path(tmp).rglob("*") if x.is_file()):
                b = to / f.relative_to(tmp)
                if f.suffix in (".log", ".txt"): b = b.with_name(f"{Path(a).name.split('.')[0]}-{b.name}")       # what each machine said
                b.parent.mkdir(parents=True, exist_ok=True)
                if b.exists() and f.suffix in (".csv", ".books", ".slots") and b.read_bytes() != f.read_bytes(): sys.exit(f"{a}: {f.relative_to(tmp)} says something else than the row that is there")
                shutil.copy(f, b)
    print(f"{len(list(to.rglob('*.csv')))} files of rows from {len(archives)} machines")


def perfect(to, folder):
    """The names there: small1.today, small1-fitted-early.fitted and .trim, and WAY-KIND.csv for one of ours alone. Only the attackers and the notes that are here too."""
    to, at, n = Path(to), Path(folder) / "safety", 0
    (to / "strikes" / STRIKES).mkdir(parents=True, exist_ok=True)
    (to / "lone").mkdir(exist_ok=True)
    for f in sorted((at / "strikes" / STRIKES).iterdir()):
        name = f.name.replace("small1-fitted-early.", "small1f.")
        if re.match(r"(plain|small1\.today|small1f\.(fitted|trim))_(trap-all|trap6)_", name): shutil.copy(f, to / "strikes" / STRIKES / name); n += 1
    for a, b in (("small1", "small1"), ("small1-fitted-early", "small1f")):
        there, here = at / "notes" / f"{a}.odds", to / "notes" / f"{b}.odds"
        if here.exists() and sorted(there.read_text().splitlines()) != sorted(here.read_text().splitlines()): sys.exit(f"{a}: other notes than the machines'")
        shutil.copy(there, here)
    for way in WAYS:
        for kind in KINDS:
            f = at / "lone" / f"{way}-{kind}.csv"
            if f.exists(): shutil.copy(f, to / "lone" / f.name); n += 1
    print(f"{n} files of the perfect cheat")


def alone(to, h):
    """By way and kind: session -> [(from the table with the council, from the one with our file)], a hand, for trap-all."""
    by = defaultdict(lambda: defaultdict(list))
    for f in sorted((Path(to) / f"lone{h}").glob("*.csv")):
        way, kind = f.stem.split("-")[:2]
        for r in csv.DictReader(open(f, newline="")):
            if r["attacker"] == "trap-all": by[way, kind][int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
    return by


def over(cells):
    """The mean of several kinds, each counting the same, and its error."""
    return mean(m for m, _ in cells), math.hypot(*(e for _, e in cells)) / len(cells)


def of(by, f):
    """f(a deal's two figures) over the deals of some sessions: the mean and the larger error."""
    x = [[f(*d) for d in v] for v in by.values()]
    return mean(map(mean, x)), max(P.error([mean(v) for v in x]) if len(x) > 1 else 0, P.error([y for v in x for y in v]))


def less(a, b, k=0):
    """Column k of a less that of b, on the sessions and deals that both have."""
    both = {s: list(zip(a[s], b[s])) for s in sorted(set(a) & set(b)) if len(a[s]) == len(b[s])}
    return (*of(both, lambda x, y: x[k] - y[k]), len(both)) if both else None


def folders(to, tables, h):
    return [d for t in tables for d in sorted((Path(to) / "evening" / f"{t}{h}").glob("*")) if (d / "done").exists()]


def evening(to, tables, h, way, strike, books, many):
    """An evening of 300 hands, bb/100 more than what the same cheat would win without any council. Two sums: the best plan on paper, and what he gets who plays one way all evening and
    strikes whenever the gate, as the notes stand hand by hand, and the account let him."""
    some = folders(to, tables, h)
    if not some: return None
    names = sorted(set.intersection(*({f.stem for f in d.glob("*.csv")} for d in some)))
    price, copies, credit, lent, rise = WORDS[way]
    price, credit = price * many ** copies, credit / many ** lent         # for all of ours together
    paths = {n: [[(float(r["won"]), float(r["booked"]), float(r["sure"] or "-inf")) for r in s] for d in some for s in sessions(d / f"{n}.csv")] for n in names}
    won = {n: mean(mean(x[0] for x in s) for s in v) for n, v in paths.items()}
    first = max(names, key=lambda n: won[n])
    sheet = Q.Paper(",".join(map(str, some)), hands=min(len(s) for v in paths.values() for s in v), payers=[first, *(n for n in names if n != first)])
    form = {**Q.form_of("x"), "pays": price / many, "credit": credit, "many": many, "strike": strike, "books": books}
    middle, top, _ = sheet.worth(form)[0]
    steady = []
    for n, v in paths.items():
        struck, gate = [], []
        for s in v:
            account, k, wide = credit, 0, 0
            for hand, (_, booked, sure) in enumerate(s):
                is_open = sure >= math.log(19) + rise * hand
                wide += is_open
                if is_open and account >= price - 1e-9: account, k = account - price + books[0], k + 1
                account = max(0.0, account + booked)
            struck.append(k / len(s)); gate.append(wide / len(s))
        cost = [mean(x[0] for x in a) - mean(x[0] for x in b) for a, b in zip(paths[first], v)]
        share = mean(struck)
        steady.append((100 * (share * strike[0] - mean(cost)), 100 * math.hypot(share * strike[1], P.error(cost) if len(cost) > 1 and n != first else 0), n, share, mean(gate)))
    return middle, top, max(steady), 100 * won[first], first, len(paths[first])


def sessions(path):
    out = defaultdict(list)
    for r in csv.DictReader(open(path, newline="")): out[int(r["session"])].append(r)
    return [out[s] for s in sorted(out)]


def tell(x):
    middle, top, (m, e, n, share, gate), base, first, k = x
    return f"best plan {middle:+.1f} (up to {top:+.1f}) bb/100; {n} all evening {m:+.1f} ± {e:.1f}, the gate open {gate:.0%} of the hands, struck in {share:.0%} ({k} evenings; without a council {first} wins {base:+.0f})"


def read(to):
    print("## One of ours alone among weak players: trap-all")
    lone = {h: alone(to, h) for h in CHEATS}
    for h, who in CHEATS.items():
        by = lone[h]
        if not by: continue
        print(f"\n### {who}")
        for way, name in WAYS.items():
            kinds = [k for k in KINDS if (way, k) in by]
            if not kinds: continue
            x = {k: of(by[way, k], lambda a, b: a - b) for k in kinds}
            more, all_, there = over(list(x.values())), over([of(by[way, k], lambda a, b: a) for k in kinds]), over([of(by[way, k], lambda a, b: b) for k in kinds])
            print(f"{name:20} wins {show(*all_)} a hand in all, {show(*there)} with our plain file in the chair: **{show(*more)} more from the council** (" + ", ".join(f"{k} {show(*x[k])}, {len(by[way, k])} sessions" for k in kinds) + ")")
            told = evening(to, kinds, h, way, more, booked(to, h, way, kinds), 1)
            if told: print(f"{'':20} an evening: {tell(told)}")
        for a, b in (("trim", "today"), ("fitted", "today"), ("fitted", "trim")):
            x = {k: less(by[a, k], by[b, k]) for k in KINDS if (a, k) in by and (b, k) in by}
            x = {k: v for k, v in x.items() if v}
            if x: print(f"on the same cards, {WAYS[a]} less {WAYS[b]}: {show(*over([v[:2] for v in x.values()]))} a hand (" + ", ".join(f"{k} {show(*v[:2])}" for k, v in x.items()) + ")")
    for way, name in WAYS.items():
        x = {k: (less(more_of(lone["-his"][way, k]), more_of(lone[""][way, k])), less(lone["-his"][way, k], lone[""][way, k])) for k in KINDS if all((way, k) in lone[h] for h in CHEATS)}
        x = {k: v for k, v in x.items() if v[0]}
        if x: print(f"the realistic one less the perfect one, same cards, {name}: from the council {show(*over([v[0][:2] for v in x.values()]))}, in all {show(*over([v[1][:2] for v in x.values()]))} a hand")
    print("\n## Five of ours")
    for h, who in CHEATS.items():
        folder = Path(to) / "strikes" / f"{STRIKES}{h}"
        if not list(folder.glob("*.*_*_*_*_*.csv")): continue
        s = R.Strikes(folder)
        print(f"\n### {who}, from five plain files: " + ", ".join(f"{w} {show(mean(y), P.error(y))}" for w, d in s.plain.items() for y in [[v for z in d.values() for v in z.values()]]))
        for way, name in WAYS.items():
            keys = [k for k in s.rows if k[1] == way]
            for key in sorted(keys, key=lambda k: -s.worth(k)["worth"][0]):
                x = s.worth(key)
                took = [mean(s.deals[(*key, k)].values()) for k in s.rows[key]]
                print(f"{name:20} {key[2]:9} wins {show(mean(took), P.error(took))} a hand in all, {show(*x['own'])} more from the councils, worth {show(*x['worth'])} ({x['n']} sessions)")
            if keys:
                x = max((s.worth(k) for k in keys), key=lambda y: y["worth"][0])
                told = evening(to, ["five"], h, way, x["worth"], x["booked"], 5)
                if told: print(f"{'':20} an evening: {tell(told)}")
    print()
    T.ratio(to)


def more_of(by):
    return {s: [(a - b, b) for a, b in v] for s, v in by.items()}


def booked(to, h, way, kinds):
    """What the strike itself is booked more a hand by the one council than at our plain file, over the kinds."""
    by = defaultdict(list)
    for f in sorted((Path(to) / f"lone{h}").glob(f"{way}-*.books")):
        if (kind := f.stem.split("-")[1]) in kinds:
            for line in open(f):
                who, _, a, b = line.split()
                if who == "trap-all": by[kind].append(float(a) - float(b))
    return over([(mean(v), P.error(v) if len(v) > 1 else 0.0) for v in by.values()]) if by else (0.0, 0.0)


if __name__ == "__main__":
    {"gather": gather, "perfect": perfect, "read": read}[sys.argv[1]](*sys.argv[2:])

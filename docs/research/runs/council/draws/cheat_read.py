"""Step 3 of README.md, once all machines have said ALL ITS ROWS ARE THERE: `python3 cheat_read.py ROWS...`, packs (machine-*.tar.xz) or folders of cheat.sh.

What a cheat wins more from B with the word `draws=real` than from B, on the same deals, and what an evening of 300 hands brings him, bb/100. One standard error by session; every table counts the same.
The evenings are put together as in ../alone/told_cheat/read.py: the strikes of the first round and of the one after 60 hands, and the share of the hands in which ours is open to him."""
import csv
import io
import math
import re
import sys
import tarfile
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

CHEATS = {"p": "the perfect one, who has our file", "w": "the wild one, who has our file", "c": "the clever one with a file of his own"}
LATE = {"p": "l", "w": "l", "c": "n"}
STRONG, WEAK = ("small", "second"), ("formula", "amateur", "learned")
UNTOLD, TOLD = 0.105, 0.97       # of the hands of an evening among strangers he may strike in (../alone/told_cheat/README.md): B untold, by its account; told, by the notes, with either line
EARLY = 50 / 291                 # of his striking hands those before the 60th
HANDS, LIMIT, Z = 300, 5.0, 1.96
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


def files(places):
    for place in map(Path, places):
        for pack in [place] if place.is_file() else sorted(place.rglob("machine-*.tar.xz")):
            with tarfile.open(pack) as t:
                yield from ((Path(m.name).name, t.extractfile(m).read().decode()) for m in t if m.isfile() and m.name.endswith((".csv", ".done")))
        if place.is_dir():
            yield from ((p.name, p.read_text(encoding="utf-8")) for p in sorted(place.rglob("*")) if p.suffix in (".csv", ".done"))


def read(places):
    """{(cheat, way): {table: {session: (what he wins more than from our file, what he wins from our file, the hands before he strikes)}}}, a hand, from whole blocks only"""
    there = {}
    for name, text in files(places):
        assert name not in there, f"{name} is there twice"
        there[name] = text
    out = defaultdict(lambda: defaultdict(dict))
    for name, text in sorted(there.items()):
        got = re.fullmatch(r"(x-([a-z]+)-\d+)-([pwcln])-(trim|word)\.csv", name)
        if not got or f"{got[1]}.done" not in there:
            continue
        one = defaultdict(list)
        for r in csv.DictReader(io.StringIO(text)):
            one[int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6, int(r["hands"])))
        for session, x in one.items():
            a, b = mean(v[0] for v in x), mean(v[1] for v in x)
            out[got[3], got[4]][got[2]][session] = (a - b, b, x[0][2])
    return out


def both(by):
    """Every table the same: {table: [a figure a session]}"""
    parts = [(mean(x), stdev(x) / len(x) ** 0.5 if len(x) > 1 else 0.0) for x in by.values() if x]
    return sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)


def evening(rows, cheat, way, share, tables):
    """bb/100 of an evening more than from our plain file, a figure a session. The wild one hides first, and gives up meanwhile what the best attacker wins; the others need no mask."""
    out = {}
    for t in tables:
        early, late = rows[cheat, way].get(t, {}), rows[LATE[cheat], way].get(t, {})
        cost = max(0.0, mean(v[1] for v in rows["p", way][t].values())) if rows["p", way].get(t) else 0.0
        out[t] = []
        for k in early.keys() & late.keys():
            g, h = EARLY * early[k][0] + (1 - EARLY) * late[k][0], early[k][2] if cheat == "w" else 0
            out[t].append(100 * ((1 - h / HANDS) * share * g - h / HANDS * cost))
    return {t: x for t, x in out.items() if x}


def main(places):
    rows = read(places)
    tables = [t for t in (*STRONG, *WEAK) if t in rows["p", "word"]]
    print("sessions: " + ", ".join(f"{t} {len(rows['p', 'word'][t])}" for t in tables))
    verdicts = []
    for c, name in CHEATS.items():
        print(f"\n== {name}")
        for strike, label in ((c, "after about 10 hands"), (LATE[c], "after 60 hands")):
            if c == "w" and strike == "l":
                continue
            word, trim = rows[strike, "word"], rows[strike, "trim"]
            for where, among in ((STRONG, "among strangers"), (WEAK, "beside weak ones")):
                ts = [t for t in where if word.get(t)]
                if ts:
                    of = lambda f: both({t: [f(word[t][k], trim[t][k]) for k in word[t]] for t in ts})
                    print(f"a strike {label}, {among:17}: from B {show(of(lambda w, b: b[0]))}, with the word {show(of(lambda w, b: w[0]))}, more with it {show(of(lambda w, b: w[0] - b[0]))} blinds a hand; "
                          f"the gate opens after {of(lambda w, b: b[2])[0]:.0f} and {of(lambda w, b: w[2])[0]:.0f} hands")
        strong = [t for t in STRONG if t in tables]
        if not strong:
            continue
        end = {(way, share): both(evening(rows, c, way, share, strong)) for way in ("trim", "word") for share in (UNTOLD, TOLD)}
        up = lambda x: (max(0.0, x[0]), max(0.0, x[0] + Z * x[1]))
        for label, share in (("B, not told", UNTOLD), ("told that it sits alone", TOLD)):
            (m, u), (n, v) = up(end["trim", share]), up(end["word", share])
            print(f"an evening among strangers, {label:24}: {m:.1f} (up to {u:.1f}), with the word {n:.1f} (up to {v:.1f})")
        (m, u), (n, v) = up(end["word", TOLD]), up(end["trim", UNTOLD])
        verdicts.append("HOLDS" if m - n <= LIMIT and u - v <= LIMIT else "FAILS" if m - n > LIMIT else "THE ROWS CAN'T TELL")
        print(f"RULE: the told form with the word less B untold: {m - n:+.1f} by the middle, {u - v:+.1f} upper against upper (limit {LIMIT:.0f}): {verdicts[-1]}")
    print("\nTHE TOLD FORM WITH THE WORD: " + ("HOLDS against all three" if set(verdicts) == {"HOLDS"} else "; ".join(f"{CHEATS[c].split(',')[0]}: {v}" for c, v in zip(CHEATS, verdicts))))


if __name__ == "__main__":
    main(sys.argv[1:])

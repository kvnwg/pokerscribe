"""The reading of README.md here, once all machines have said ALL ITS ROWS ARE THERE.

    python3 read.py FOLDER      FOLDER: the machines' packs (machine-*.tar.xz), or their rows unpacked

Big blinds a hand, or bb/100 where it says so; one standard error by session, and every table counts the same."""
import csv
import glob
import math
import os
import re
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean, stdev

CHEATS = {"p": "the perfect one, who has our file", "w": "the wild one, who has our file", "c": "the clever one with a file of his own"}
WAYS = {"best": "B untold, our best bot", "today": "the council before it", "trim": "TOLD B, the form's ceiling", "third": "told B with the third answer", "mask": "the same, and his own file is a carried one"}
TABLES = {"small": "small", "second": "second", "bot": "the outside bot"}
SHARE = {"best": 0.105, "today": 0.719}      # of the hands of an evening he may strike in, by the account: untold, as ../among_strangers/real/reading.txt has them; a told one never says no (0.981 there, 1 here)
ROWS_OF = {"best": "trim"}      # B untold plays the strikes of `trim`: the word changes the account only
HANDS, WAIT, LIMIT, Z = 300, 100, 5.0, 1.96
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


def whole(at):
    """The blocks that are whole, from all machines: {file name: path}"""
    packs, one = sorted(glob.glob(os.path.join(at, "**", "machine-*.tar.xz"), recursive=True)), {}
    out = tempfile.mkdtemp() if packs else at
    for k, pack in enumerate(packs):
        with tarfile.open(pack) as t:
            t.extractall(os.path.join(out, str(k)), filter="data")
    for done in glob.glob(os.path.join(out, "**", "*.done"), recursive=True):
        for f in glob.glob(glob.escape(done[:-5]) + "-*.csv"):
            assert os.path.basename(f) not in one, f"twice: {f}"
            one[os.path.basename(f)] = f
    return one


def both(by):
    """Every table the same: {table: [a figure a session]}"""
    parts = [(mean(x), stdev(x) / len(x) ** .5 if len(x) > 1 else 0.0) for x in by.values() if x]
    return sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)


def rows(files, kind):
    """{(cheat, way, attacker): {table: {session: (what he wins more than from our file, what he wins from our file, the hands before he strikes)}}}"""
    out = defaultdict(lambda: defaultdict(dict))
    for name, path in sorted(files.items()):
        got = re.fullmatch(kind + r"-([a-z]+)-(\d+)-([pwc])-([a-z]+)\.csv", name)
        if not got:
            continue
        table, _, cheat, way = got.groups()
        one = defaultdict(list)
        for r in csv.DictReader(open(path)):
            one[r["attacker"], int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6, int(r["hands"])))
        for (who, session), x in one.items():
            a, b = mean(v[0] for v in x), mean(v[1] for v in x)
            out[cheat, way, who][table][session] = (a - b, b, x[0][2])
    return out


def evening(got, way, cost, free=False):
    """By table: what each session makes of an evening, bb/100 more than from our file. He hides for h hands, in which he gives up what the best attacker wins there, and strikes in the rest."""
    return {t: [100 * ((1 - h / HANDS) * SHARE.get(way, 1.0) * g - (0 if free else h / HANDS * cost[t])) for g, _, h in x.values()] for t, x in got.items()}


def main(at):
    files = whole(at)
    x = rows(files, "x")
    per = lambda got, k=0: {t: [v[k] for v in s.values()] for t, s in got.items()}
    print("sessions: " + "; ".join(f"{c} " + ", ".join(f"{TABLES[t]} {len(s)}" for t, s in x[c, "third", "trap-all"].items()) for c in CHEATS))
    six, trap = x["p", "third", "trap6"], x["p", "third", "trap-all"]
    print("trap-all less trap6 from our plain file: " + show(both({t: [trap[t][k][1] - v[1] for k, v in s.items()] for t, s in six.items()})))
    verdicts, first = [], []
    for c, name in CHEATS.items():
        plain = x[c, "today", "trap-all"]
        cost = {t: max(0.0, mean(v[1] for v in s.values())) for t, s in plain.items()}
        print(f"\n== {name}. From our plain file he wins " + show(both(per(plain, 1))) + " a hand")
        ends = {}
        for way in WAYS:
            got = x.get((c, ROWS_OF.get(way, way), "trap-all"))
            if not got:
                continue
            hides = sorted(v[2] for s in got.values() for v in s.values())
            e = both(evening(got, way, cost))
            f = both(evening(got, way, cost, True))
            ends[way] = [(max(0.0, m), max(0.0, m + Z * s)) for m, s in (e, f)]
            print(f"{WAYS[way]:48} a strike {show(both(per(got)))} (" + ", ".join(f"{TABLES[t]} {show(both({t: v}))}" for t, v in per(got).items()) + f"); the gate opens after {hides[len(hides) // 2]} hands (middle), never in {mean(h >= WAIT for h in hides):.0%}; "
                  f"an evening {e[0]:+.1f} (up to {e[0] + Z * e[1]:+.1f}), the mask for nothing {f[0]:+.1f} (up to {f[0] + Z * f[1]:+.1f}) bb/100")
        less = lambda a, b: both({t: [v[0] - x[c, b, "trap-all"][t][k][0] for k, v in s.items() if k in x[c, b, "trap-all"][t]] for t, s in x[c, a, "trap-all"].items() if t in x[c, b, "trap-all"]})
        print("on the same cards, a hand: " + "; ".join(f"{a} less {b} {show(less(a, b))}" for a, b in (("third", "today"), ("third", "trim"), ("trim", "today"), ("mask", "third")) if (c, a, "trap-all") in x))
        for way in ("trim", "third"):
            (m, u), (m0, u0), (m1, u1) = ends[way][0], ends["best"][0], ends["today"][0]
            (n, v), (n0, v0), (n1, v1) = ends[way][1], ends["best"][1], ends["today"][1]
            word = "HOLDS" if m - m0 <= LIMIT and u - u0 <= LIMIT else "FAILS" if m - m0 > LIMIT else "THE ROWS CAN'T TELL"
            print(f"{'RULE' if way == 'trim' else 'beside it'}: {WAYS[way]} less B untold, an evening: {m - m0:+.1f} by the middle, {u - u0:+.1f} upper against upper (limit {LIMIT:.0f}): {word}. With the mask for nothing {n - n0:+.1f} and {v - v0:+.1f}. Less the council before it {m - m1:+.1f} and {u - u1:+.1f}, for nothing {n - n1:+.1f} and {v - v1:+.1f}")
            if way == "trim":
                verdicts.append(word)
                first.append(f"{name}: {m:.1f} (up to {u:.1f}); with the mask for nothing {n:.1f} (up to {v:.1f})")
    print("\nWHAT AN EVENING BRINGS A CHEAT FROM TOLD B (the ceiling of `trim-rise-0.04-told`), bb/100 more than from our plain file\n   " + "\n   ".join(first))
    print("TOLD B: " + ("HOLDS against all three" if set(verdicts) == {"HOLDS"} else "; ".join(f"{c}: {v}" for c, v in zip(CHEATS, verdicts))))
    k = rows(files, "k")
    print("\n== beside weak players: the third answer less without it (it may only shut the gate)")
    for c in "pw":
        a, b = k.get((c, "third", "trap-all"), {}), k.get((c, "trim", "trap-all"), {})
        pairs = [(v, b[t][s]) for t, x in a.items() for s, v in x.items()]
        if pairs:
            d = [v[0] - w[0] for v, w in pairs]
            print(f"{CHEATS[c]}: {len(pairs)} sessions; opens earlier in {sum(v[2] < w[2] for v, w in pairs)}, later in {sum(v[2] > w[2] for v, w in pairs)}; a strike {mean(v[0] for v, _ in pairs):+.3f}, without it {mean(w[0] for _, w in pairs):+.3f}, less {show((mean(d), stdev(d) / len(d) ** .5 if len(d) > 1 else 0.0))}")


if __name__ == "__main__":
    main(*sys.argv[1:])

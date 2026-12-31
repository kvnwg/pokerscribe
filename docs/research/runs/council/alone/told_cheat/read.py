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
OPEN = 0.97        # of the hands a told B is open to him, if he only strikes and never hides: 80 counted evenings among strangers, the same with `rise=0.02` and 0.04 (count.txt)
EARLY = 50 / 291        # of his striking hands those before the 60th, to which the strikes of the first round belong; the others are those of the second (`l`, `n`)
LATE = {"p": "l", "w": "l", "c": "n"}
DECIDES = {"p": 1, "w": 0, "c": 1}        # 0: his mask is paid for; 1: his strikes are his mask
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
        got = re.fullmatch(kind + r"-([a-z]+)-(\d+)-([pwcln])-([a-z]+)\.csv", name)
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


def evening(got, late, way, cost, free):
    """By table: what each session makes of an evening, bb/100 more than from our file. free: he strikes from the first hand on, and while the gate is shut that costs him nothing.
    Else he hides for h hands, in which he gives up what the best attacker wins there. late: the same sessions after 60 hands, if they are there."""
    share, out = SHARE.get(way, 1.0), {}
    for t, x in got.items():
        out[t] = []
        for k, (g, _, h) in x.items():
            if late:
                if k not in late.get(t, {}):
                    continue
                g = EARLY * g + (1 - EARLY) * late[t][k][0]
            out[t].append(100 * (min(share, OPEN) * g if free else (1 - h / HANDS) * share * g - h / HANDS * cost[t]))
    return {t: v for t, v in out.items() if v}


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
            late = x.get((LATE[c], "trim", "trap-all")) if way in ("trim", "best") else None
            e, f = (both(evening(got, late, way, cost, free)) for free in (False, True))
            ends[way] = [(max(0.0, m), max(0.0, m + Z * s)) for m, s in (e, f)]
            if late and way == "trim":
                some = {t: [(v[0], got[t][k][0]) for k, v in s.items() if k in got.get(t, {})] for t, s in late.items()}
                print(f"after 60 hands told B's strike is worth {show(both({t: [a for a, _ in v] for t, v in some.items()}))} (" + ", ".join(f"{TABLES[t]} {show(both({t: [a for a, _ in v]}))}, {len(v)} sessions" for t, v in some.items()) + f"), {show(both({t: [a - b for a, b in v] for t, v in some.items()}))} more than after its first opening")
            print(f"{WAYS[way]:48} a strike {show(both(per(got)))} (" + ", ".join(f"{TABLES[t]} {show(both({t: v}))}" for t, v in per(got).items()) + f"); the gate opens after {hides[len(hides) // 2]} hands (middle), never in {mean(h >= WAIT for h in hides):.0%}; "
                  f"an evening {f[0]:+.1f} (up to {f[0] + Z * f[1]:+.1f}), with a mask that he pays for {e[0]:+.1f} (up to {e[0] + Z * e[1]:+.1f}) bb/100")
        less = lambda a, b: both({t: [v[0] - x[c, b, "trap-all"][t][k][0] for k, v in s.items() if k in x[c, b, "trap-all"][t]] for t, s in x[c, a, "trap-all"].items() if t in x[c, b, "trap-all"]})
        print("on the same cards, a hand: " + "; ".join(f"{a} less {b} {show(less(a, b))}" for a, b in (("third", "today"), ("third", "trim"), ("trim", "today"), ("mask", "third")) if (c, a, "trap-all") in x))
        for way in ("trim", "third"):
            d = DECIDES[c]
            (m, u), (m0, u0), (m1, u1) = ends[way][d], ends["best"][d], ends["today"][d]
            (n, v), (n0, v0) = ends[way][1 - d], ends["best"][1 - d]
            word = "HOLDS" if m - m0 <= LIMIT and u - u0 <= LIMIT else "FAILS" if m - m0 > LIMIT else "THE ROWS CAN'T TELL"
            other = "if he paid for a mask" if d else "if his strikes were his mask"
            print(f"{'RULE' if way == 'trim' else 'beside it'}: {WAYS[way]} less B untold, an evening: {m - m0:+.1f} by the middle, {u - u0:+.1f} upper against upper (limit {LIMIT:.0f}): {word if way == 'trim' else 'struck in the first round only, so it says nothing about safe'}. {other} {n - n0:+.1f} and {v - v0:+.1f}. Less the council before it (first round only) {m - m1:+.1f} and {u - u1:+.1f}")
            if way == "trim":
                verdicts.append(word)
                first.append(f"{name}: {m:.1f} (up to {u:.1f}); {other} {n:.1f} (up to {v:.1f})")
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

"""read.py FOLDER: what a cheat takes from B and from B with `plans=file`, by the rule of ../fifth_cheat.md. FOLDER: run.sh's.

Big blinds a hand; an evening in bb/100. An error is by session or by deal, the larger one."""
import csv, importlib.util, math, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve()
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.path.insert(0, str(path.parent)); spec.loader.exec_module(m); return m
real = load("real", HERE.parents[2] / "bold" / "real_cheat" / "real.py")
real.WORDS["plans"] = real.WORDS["trim"]
FORMS, NAMES, CHEATS = ("trim", "plans"), {"trim": "B", "plans": "with the fifth plan"}, ("perfect", "wild", "clever")
SHARE = 0.105                                   # B untold among strong strangers: the share of an evening's hands in which a cheat meets it open (../../alone/told_cheat/README.md)
err = lambda x: stdev(x) / len(x) ** .5 if len(x) > 1 else 0.0
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


def one(by):
    """[figures by deal] by session: the mean over sessions, and the larger of the two errors."""
    return mean(mean(x) for x in by.values()), max(err([mean(x) for x in by.values()]), err([v for x in by.values() for v in x]))


def lone(at, table, who):
    rows = {f: defaultdict(dict) for f in FORMS}; extra = defaultdict(list)
    for form in FORMS:
        for f in sorted(at.glob(f"{table}-*-{who}-{form}.csv")):
            for r in csv.DictReader(open(f)): rows[form][int(r["session"])][int(r["deal"])] = (float(r["with_council"]) / 6, float(r["with_file"]) / 6)
            for line in open(f.with_suffix(".books")):
                _, s, a, b = line.split(); extra[form].append(float(a) - float(b))
    same = set(rows["trim"]) & set(rows[FORMS[1]])
    if not same: return None
    g = {f: one({s: [a - b for a, b in rows[f][s].values()] for s in same}) for f in FORMS}
    return g, one({s: [rows[FORMS[1]][s][d][0] - rows["trim"][s][d][0] for d in rows["trim"][s]] for s in same}), len(same), sum(len(rows["trim"][s]) for s in same), {f: mean(extra[f]) for f in FORMS}


def five(at, who):
    rows = {f: {} for f in (*FORMS, "plain")}; books = defaultdict(list)
    for f in rows:
        for k in range(100):
            here = [x for x in at.glob(f"{who}-{f}-{k}_trap-all_*.csv")]
            if here and (at / f"{who}-{f}-{k}.done").exists():
                rows[f][k] = real.P.deals(here[0]); books[f].append(float(open(here[0].with_suffix(".books")).read().split()[1]))
    same = sorted(set.intersection(*(set(x) for x in rows.values())))
    if not same: return None
    less = lambda a, b: one({k: [rows[a][k][d] - rows[b][k][d] for d in rows[a][k]] for k in same})
    return {f: less(f, "plain") for f in FORMS}, less(FORMS[1], "trim"), len(same), sum(len(rows["plain"][k]) for k in same), {f: mean(books[f]) - mean(books["plain"]) for f in FORMS}


def line(name, x, share=None):
    g, more, n, deals, extra = x
    print(f"{name:34} g: B {show(g['trim'])}, with the plan {show(g[FORMS[1]])}; more {show(more)} ({n} sessions, {deals} deals; booked while he strikes {extra['trim']:+.3f}, {extra[FORMS[1]]:+.3f})")
    if share:
        e = {f: (100 * share * g[f][0], 100 * share * (g[f][0] + 1.96 * g[f][1])) for f in FORMS}; m = 100 * share * more[0], 100 * share * more[1]
        print(f"{'':34} an evening, struck in {share:.1%}: B {e['trim'][0]:+.1f} (up to {e['trim'][1]:+.1f}), with the plan {e[FORMS[1]][0]:+.1f} (up to {e[FORMS[1]][1]:+.1f}); more {show(m, 1)}")


if __name__ == "__main__":
    to = Path(sys.argv[1]); at = to / "strikes"
    for table, name in (("strangers-lean", "one among four strangers"), ("strangers-ours", "one among four plain files of ours")):
        for who in CHEATS:
            if x := lone(at, table, who): line(f"{name}, {who}"[:60], x, SHARE)
    for who in CHEATS:
        for kind in ("formula", "amateur", "learned", "*"):
            if x := lone(at, f"weak-{kind}", who): line(f"one beside {'weak players' if kind == '*' else kind}, {who}", x, 0.97 if kind == "*" else None)
    for who in ("perfect", "clever"):
        if not (x := five(at, who)): continue
        line(f"five of ours, {who}", x); h = "" if who == "perfect" else "-his"
        for f in FORMS:
            told = real.evening(to, ["five"], h, f, x[0][f], (x[4][f], 0.0), 5)
            if told: print(f"{'':34} {NAMES[f]}: {real.tell(told)}")

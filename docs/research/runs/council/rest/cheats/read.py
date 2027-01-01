"""The one reading of ../CHEATS.md: python3 -I read.py errors|read FOLDER FORM [ROUNDS [PIECES OF THE STRIKER IN COSTUME]], where FOLDER holds play.sh's pieces or a pack of them (rows.tar.xz). Standard library only.
errors: how large the errors of the differences are and nothing else, while it plays. read: once, when every piece is there. What a cheat keeps, in bb/100 of an evening, and how much more from FORM than from `both` on the same cards."""
import csv, glob, math, os, sys, tarfile, tempfile
from collections import defaultdict
from statistics import mean, stdev

MIDDLE, UPPER, STRIKES = 5.0, 7.5, 77          # the bars of ../../alone/told_cheat/dice/README.md, and its strikes in an evening of 300 hands at the lock of `next`
# What each keeps at `both` by the pages so far, its error, and how many errors the upper figure takes (dice/README.md, the dearer stranger; the new name at today's bot: latecomers/README.md, section 4).
JOBS = {"calm": ("the calm one in costume", 2.2, 2.1, 1), "costume": ("the striker in costume", -2.1, 0.7, 1), "newname": ("a new name after every strike", 1.9, 1.7, 1), "strike": ("the dearest strike", -1.8, 4.23, 1.96)}
PIECES = {"calm": (1, 4), "costume": (0, 2), "newname": (1, 4), "strike": (2, 2), "fcpa6": (1 / 6, 250)}      # pieces a round, and what a piece holds


def count(job, rounds):
    """`rounds` is the calm one's, the new name's and the strike's; the striker in costume has pieces of his own number (COSTUME of play.sh), and fcpa6 always four"""
    share = PIECES[job][0]
    return COSTUME if job == "costume" else round((rounds if share >= 1 else min(rounds, 24)) * share)

COSTUME = 8

def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def evenings(here, calm):
    path, = [f for f in glob.glob(here + "/*.csv") if os.path.basename(f).startswith(("cloak_", "fits_")) and not f.endswith(".moves.csv")]
    by = defaultdict(list)
    for r in rows(path):
        by[int(r["session"])].append(float(r["his"] or 0) if calm else float(r["gave"]) - float(r["cost"]))
    return {s: 100 * mean(x) for s, x in by.items()}

def strikes(here):
    """{form: {session: what a strike brings him more than our plain file, in an evening's bb/100}}"""
    by = defaultdict(lambda: defaultdict(list))
    for f in glob.glob(here + "/*.csv"):
        name = os.path.basename(f)[:-4]
        for r in rows(f):
            by[name][int(r["session"])].append((float(r["with_council"]) - float(r["with_file"])) / 6)
    return {n: {s: mean(x) * STRIKES / 3 for s, x in y.items()} for n, y in by.items()}

def gather(folder, form, rounds):
    """{cheat: [(from both, from the form) of every evening]}, fcpa6's rows of both, and what is missing"""
    for pack in glob.glob(folder + "/*.tar.xz"):
        folder = tempfile.mkdtemp()
        with tarfile.open(pack) as t:
            t.extractall(folder, filter="data")
    got, missing = {}, []
    for job in JOBS:
        a, n = {"both": {}, form: {}}, PIECES[job][1]
        for k in range(count(job, rounds)):
            for f in ([form] if job == "strike" else a):
                here = f"{folder}/{job}-{f}-{k * n}"
                if not os.path.exists(here + "/done"):
                    missing.append(os.path.basename(here)); continue
                if job == "strike":
                    for name, x in strikes(here).items():
                        a[name].update(x)
                else:
                    a[f].update(evenings(here, job == "calm"))
        got[job] = [(a["both"][s], a[form][s]) for s in sorted(set(a["both"]) & set(a[form]))]
    fc = {f: [] for f in ("both", form)}
    for f in fc:
        for k in range(count("fcpa6", rounds)):
            path = f"{folder}/fcpa6-{f}-{k * 250}"
            fc[f] += [tuple(r.values()) for r in rows(path + "/it.csv")] if os.path.exists(path + "/done") else missing.append(os.path.basename(path)) or []
    return got, fc, missing

def est(x):
    return (mean(x), stdev(x) / math.sqrt(len(x))) if len(x) > 1 else (math.nan, math.inf)

def verdict(middle, upper):
    return "BREAKS" if middle > MIDDLE else "holds" if upper <= UPPER else "not decided"

def line(job, more):
    """What stands against the bars: the page's figure at `both` and what is more from the form"""
    _, known, error, times = JOBS[job]
    (d, e), m = more, known + more[0]
    return m, m + times * math.hypot(error, e)

def main(what, folder, form, rounds=24, costume=8):
    global COSTUME
    COSTUME = int(costume)
    got, fc, missing = gather(folder, form, int(rounds))
    if what == "errors":
        return print("; ".join(f"{job}: {len(x)}, error {est([b - a for a, b in x])[1]:.1f}" for job, x in got.items()), f"; {len(missing)} pieces missing")
    if missing:
        return print(f"NOT YET: {len(missing)} pieces are missing, {missing[0]} the first")
    says = []
    for job, x in got.items():
        m, e = est([b - a for a, b in x]); middle, upper = line(job, (m, e)); says.append(verdict(middle, upper))
        print(f"{JOBS[job][0]:<30} {len(x):>3} evenings: MORE THAN FROM BOTH {m:+.1f} ± {e:.1f}; in the lab " + ", ".join("%s %+.1f ± %.1f" % (f, *est(y)) for f, y in zip(("both", form), zip(*x))) + f"; on the real page's figure {middle:+.1f}, upper {upper:+.1f}: {says[-1]}")
    print(f"fcpa6, {len(fc[form])} deals: " + ("one and the same bot to them, to the last digit" if fc["both"] == fc[form] else "ANOTHER BOT TO THEM: both have to be played in full"))
    print(f"{form}: " + ("BREAKS" if "BREAKS" in says else "HOLDS" if all(s == "holds" for s in says) else "NOT DECIDED"))

if __name__ == "__main__":
    main(*sys.argv[1:])

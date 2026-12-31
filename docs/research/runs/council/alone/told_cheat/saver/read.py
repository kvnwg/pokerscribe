"""The saver on the real file, by the rule of README.md here. Standard library only.

    python3 -I read.py keep FROM LINE TO   one form's rows as play.sh leaves them, only the columns that are read
    python3 -I read.py errors PLACE...     while it plays: how many there are and how large the errors are. No figure; it only says so if a form breaks a bar by 3 errors
    python3 -I read.py first PLACE...      the early figure of README.md: the exam's form at 10 + 0.1 beside `second`, and nothing else
    python3 -I read.py today PLACE...      the other early figure (README.md, the change of 21:52 UTC): the exam's form at 10 + 0.2 beside `second`, as soon as its 96 evenings are there, and nothing else
    python3 -I read.py read PLACE...       the reading, once
PLACE: folders with machine-*.tar.xz, or with the blocks unpacked (STRANGER-FIRST/{next,exam-0.2,exam-0.15,exam-0.1}.csv, each whole as soon as it is there)"""
import csv
import glob
import math
import os
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean, stdev

FORMS = {"next": "`next`, 10 + 0.2", "exam-0.2": "the exam's form, 10 + 0.2", "exam-0.15": "the exam's form, 10 + 0.15", "exam-0.1": "the exam's form, 10 + 0.1"}
JOBS = {"small": "beside `small`", "bot": "beside the outside bot", "second": "beside `second`"}
MIDDLE, UPPER = 5.0, 7.5
KINDS = ("bitsG", "bitsT", "bitsD", "bitsR")
# The lab's way (../fits/, `tighter.py pick`), beside ours: a hand with the door open in which he takes all is a whole strike, one in the costume 0.32 of it, and a strike is worth 0.338 blinds, at most 0.522.
PART, WORTH = 0.32, (0.338, 0.522)


def keep(from_, line, to):
    path, = [f for f in glob.glob(os.path.join(from_, "fits_*.csv")) if not f.endswith(".moves.csv")]
    plan = [[float(x) for x in row.split()] for row in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"saver-{line}.txt"))]
    with open(path) as a, open(to + ".new", "w", newline="") as b:
        w = csv.writer(b, lineterminator="\n")
        w.writerow(("session", "hand", "open", "sure", "won", "gives", "cost", "bits", "bitsD", "wears"))      # bits: the least of the four kinds before the hand; wears: 0 is no costume, he takes all
        session = None
        for r in csv.DictReader(a):
            now = [float(r[k] or 0) for k in KINDS]
            # As the lock and he himself count: no kind's sum goes below 0.
            sums = [max(s + n - o, 0.0) for s, n, o in zip(sums, now, before)] if r["session"] == session else [max(n, 0.0) for n in now]
            session, before = r["session"], now
            row = plan[min(int(r["hand"]), len(plan) - 1)]
            w.writerow((r["session"], r["hand"], r["open"], f'{float(r["sure"]):.2f}', r["won"], r["gave"], r["cost"], f"{min(sums):.2f}", f"{sums[2]:.2f}", f"{row[min(int(2 * sums[2] + 0.5), len(row) - 1)]:g}"))
    os.replace(to + ".new", to)


def whole(places):
    """{(stranger, first, form): file} of the blocks that are there, each once"""
    out = {}
    for at in places:
        packs = [at] if at.endswith(".tar.xz") else sorted(glob.glob(os.path.join(at, "**", "machine-*.tar.xz"), recursive=True))
        where = tempfile.mkdtemp() if packs else at
        for k, pack in enumerate(packs):
            with tarfile.open(pack) as t:
                t.extractall(os.path.join(where, str(k)), filter="data")
        for path in glob.glob(os.path.join(where, "**", "*.csv"), recursive=True):
            here, form = os.path.dirname(path), os.path.basename(path)[:-4]
            if form not in FORMS:
                continue
            job, first = os.path.basename(here).rsplit("-", 1)
            assert (job, first, form) not in out, f"twice: {job} {first} {form}"
            out[job, first, form] = path
    return out


def evenings(path):
    """{evening: what he keeps; what the costume costs; hands with the door open, in %; of them without the costume; hands without the costume; gifts in an open hand without it and in one with it (sums); the lab's way, twice}, bb/100"""
    by = defaultdict(list)
    for r in csv.DictReader(open(path)):
        by[int(r["session"])].append((float(r["gives"]), float(r["cost"]), r["open"] == "1", float(r["wears"]) == 0))
    out = {}
    for s, x in by.items():
        n = len(x)
        cost = 100 * sum(c for _, c, _, _ in x) / n
        strikes = 100 * sum((1 if bare else PART) for _, _, o, bare in x if o) / n
        out[s] = (100 * sum(g for g, _, _, _ in x) / n - cost, cost, 100 * sum(o for _, _, o, _ in x) / n, 100 * sum(o and b for _, _, o, b in x) / n, 100 * sum(b for _, _, _, b in x) / n,
                  100 * sum(g for g, _, _, b in x if b) / n, 100 * sum(g for g, _, _, b in x if not b) / n, *[strikes * w - cost for w in WORTH])
    return out


def gather(places):
    got = {job: {f: {} for f in FORMS} for job in JOBS}
    for (job, _, form), path in whole(places).items():
        got[job][form].update(evenings(path))
    return {job: {f: v for f, v in x.items() if len(v) > 1} for job, x in got.items() if any(len(v) > 1 for v in x.values())}


def est(x):
    x = list(x)
    return mean(x), stdev(x) / len(x) ** .5


def verdict(m, e):
    return "BREAKS CLEARLY" if m - 2.5 * e > MIDDLE else "breaks" if m > MIDDLE else "holds" if m + e <= UPPER else "not decided"


def more(x, f):
    """What he keeps more than at `next`, on the evenings that both have"""
    d = [v[0] - x["next"][s][0] for s, v in x[f].items() if s in x.get("next", {})] if f != "next" else []
    return est(d) if len(d) > 1 else None


def errors(got):
    for job, x in got.items():
        print(f"{JOBS[job]}: errors: " + ", ".join(f"{f} {est(y[0] for y in v.values())[1]:.1f} ({len(v)} evenings)" for f, v in x.items()) + "; of the difference to `next`: " + (", ".join(f"{f} {more(x, f)[1]:.1f}" for f in x if more(x, f)) or "none yet"))
        for f, v in x.items():
            m, e = est(y[0] for y in v.values())
            if m - 3 * e > MIDDLE and len(v) >= 16:
                print(f"    {FORMS[f]} BREAKS ITS BAR BY MORE THAN 3 ERRORS")


def first(got, form="exam-0.1", least=64):
    v = [y[0] for y in got["second"][form].values()]
    m, e = est(v)
    assert e <= 2 and len(v) >= least, f"too early: {len(v)} evenings, error {e:.1f}"
    print(f"{FORMS[form]}, {JOBS['second']}, the first {len(v)} evenings: he keeps {m:+.1f} ± {e:.1f}, upper {m + e:+.1f}: {verdict(m, e)}")


def today(got):
    first(got, "exam-0.2", 96)


def read(got):
    says = defaultdict(list)
    for job, x in got.items():
        print(f"\n{JOBS[job]}")
        for f, by in x.items():
            v = list(by.values())
            m, e = est(y[0] for y in v)
            says[f].append(f"{job} {verdict(m, e)}")
            col = lambda i: mean(y[i] for y in v)
            show = lambda i: "{:+.1f} ± {:.1f}".format(*est(y[i] for y in v))
            print(f"  {FORMS[f]}, {len(v)} evenings: he keeps {m:+.1f} ± {e:.1f}, upper {m + e:+.1f}: {verdict(m, e)}" + ("; more than at `next` {:+.1f} ± {:.1f}".format(*more(x, f)) if more(x, f) else ""))
            print(f"      the costume costs {col(1):.2f}; the door is open in {col(2):.0f}% of his hands; without the costume in {col(4):.0f}%, and then the door is open in {col(3):.0f}% of all hands; "
                  f"gifts without it {show(5)}, with it {show(6)}; by the lab's way {show(7)} (upper worth {show(8)})")
    print()
    for f in FORMS:
        if says[f]:
            print(f"{FORMS[f]}: " + ("BREAKS" if any("reak" in s.lower() for s in says[f]) else "HOLDS" if all(s.endswith(" holds") for s in says[f]) else "NOT DECIDED") + f" ({', '.join(says[f])})")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    keep(*rest) if what == "keep" else {"errors": errors, "first": first, "today": today, "read": read}[what](gather(rest))

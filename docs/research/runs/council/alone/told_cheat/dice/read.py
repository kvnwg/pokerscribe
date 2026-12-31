"""The cheats against more dice, by the rule of README.md here. Standard library only.

    python3 -I read.py keep FROM TO        one form's rows as play.sh leaves them, only the columns that are read
    python3 -I read.py errors PLACE...     while it plays: how many there are and how large the errors are. No figure; it only says so if a form breaks a bar by 3 errors
    python3 -I read.py read PLACE...       the reading, once
PLACE: folders with machine-*.tar.xz, or with the blocks unpacked (JOB-FIRST/{next,deals,margin,both}.csv and `done`)"""
import csv
import glob
import math
import os
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean, stdev

FORMS, NAMES = ("next", "deals", "margin", "both"), {"next": "`next` as it is", "deals": "deals=2", "margin": "margin=0.7", "both": "both"}
MIDDLE, UPPER = 5.0, 7.5
STRIKES = 77                 # in an evening of 300 hands at the lock of `next`, 10 + 0.2 a hand (../../../../exam/told/PLAN.md)
KNOWN = (-1.6, 7.6 / 1.96)   # what strikes bring in an evening at `next` by its own page, and one error (+6.0 with 1.96 of them on top)
JOBS = {"calm-small": "the calm cheat who knows the plans, beside `small`", "calm-bot": "the same, beside the outside bot",
        "striker-small": "the striker dressed as a double, beside `small`", "strike-small": "strikes of the wild one, beside `small`", "strike-bot": "the same, beside the outside bot"}


KINDS = ("bitsG", "bitsT", "bitsD", "bitsR")


def bits(r, sums):
    """The least of the four kinds before the hand, as the lock counts it: no kind's sum goes below 0. The calm cheat's rows have the sums so; the striker's have them without the stop (put right on 31 December, 19:50 UTC, before anybody had read one)"""
    if "floored" in r:
        x = [float(y) for y in r["floored"].split(";") if y]
        return f"{min(x):.2f}" if x else ""
    now, (session, before, kept) = [float(r[k] or 0) for k in KINDS], sums or (None, None, None)
    sums[:] = (r["session"], now, [max(k + n - b, 0.0) for k, n, b in zip(kept, now, before)] if session == r["session"] else [max(n, 0.0) for n in now])
    return f"{min(sums[2]):.2f}"


def keep(from_, to):
    path, = [f for f in glob.glob(os.path.join(from_, "*.csv")) if os.path.basename(f).startswith(("cloak_", "fits_")) and not f.endswith(".moves.csv")]
    calm = os.path.basename(path).startswith("cloak_")
    with open(path) as a, open(to + ".new", "w", newline="") as b:
        w = csv.writer(b, lineterminator="\n")
        w.writerow(("session", "hand", "open", "sure", "won", "gives", "cost", "bits"))      # bits: the least of the four kinds before the hand
        sums = []
        for r in csv.DictReader(a):
            w.writerow((r["session"], r["hand"], r["open"], f'{float(r["sure"]):.2f}', r["won"], r["his"] or 0 if calm else r["gave"], r["cost"], bits(r, sums)))
    os.replace(to + ".new", to)


def whole(places):
    """{(job, first): folder} of the blocks that are whole, each once"""
    out = {}
    for at in places:
        packs = [at] if at.endswith(".tar.xz") else sorted(glob.glob(os.path.join(at, "**", "machine-*.tar.xz"), recursive=True))
        where = tempfile.mkdtemp() if packs else at
        for k, pack in enumerate(packs):
            with tarfile.open(pack) as t:
                t.extractall(os.path.join(where, str(k)), filter="data")
        for done in glob.glob(os.path.join(where, "**", "done"), recursive=True):
            here = os.path.dirname(done)
            job, first = os.path.basename(here).rsplit("-", 1)
            assert (job, first) not in out, f"twice: {job} {first}"
            out[job, first] = here
    return out


def evenings(path, striker):
    """{evening: (what he keeps, bb/100; share of hands with the door open; what he gives up by his own sums)}"""
    by = defaultdict(list)
    for r in csv.DictReader(open(path)):
        by[int(r["session"])].append((float(r["gives"]), float(r["cost"]), float(r["open"])))
    out = {}
    for s, x in by.items():
        gives, cost, is_open = (100 * mean(y) for y in zip(*x))
        out[s] = (gives - (cost if striker else 0.0), is_open, cost)
    return out


def strikes(path):
    """{session: what a strike brings him more than our file, in an evening's bb/100}"""
    by = defaultdict(list)
    for r in csv.DictReader(open(path)):
        by[int(r["session"])].append((float(r["with_council"]) - float(r["with_file"])) / 6)
    return {s: (mean(x) * STRIKES / 3, math.nan, math.nan) for s, x in by.items()}


def gather(places):
    got = {job: {f: {} for f in FORMS} for job in JOBS}
    for (job, _), here in whole(places).items():
        for f in FORMS:
            path = os.path.join(here, f + ".csv")
            if f == "deals" and not os.path.exists(path):      # left out since 16:50 UTC
                continue
            got[job][f].update(strikes(path) if job.startswith("strike-") else evenings(path, job.startswith("striker")))
    for job, x in got.items():
        assert set(x["next"]) == set(x["margin"]) == set(x["both"]) >= set(x["deals"]), f"{job}: not the same evenings at the forms"
    return got


def est(x):
    return (mean(x), stdev(x) / len(x) ** .5) if len(x) > 1 else (math.nan, math.inf)


def figures(got):
    """[(cheat, {form: (keeps, error)}, {form: (more than from next, error)}, how many)]; the strikes beside both strangers are one figure, each stranger the same"""
    out, parts = [], []
    for job, x in got.items():
        n = len(x["next"])
        if n < 2:
            continue
        keeps = {f: est([v[0] for v in x[f].values()]) for f in FORMS}
        more = {f: est([x[f][s][0] - x["next"][s][0] for s in x[f]]) for f in FORMS[1:]}
        out.append((JOBS[job], job, keeps, more, n))
        if job.startswith("strike-"):
            parts.append((keeps, more, n))
    if len(parts) == 2:
        two = lambda k: {f: (sum(p[k][f][0] for p in parts) / 2, math.hypot(*(p[k][f][1] for p in parts)) / 2) for f in parts[0][k]}
        out.append(("strikes, beside both strangers", "strike", two(0), two(1), parts[0][2] + parts[1][2]))
    return out


def evening(job, keeps, more, form):
    """What is held against the bars: (middle, its error, upper)"""
    if job == "strike":
        d, e = more.get(form, (0.0, 0.0))
        return KNOWN[0] + d, e, KNOWN[0] + d + 1.96 * math.hypot(KNOWN[1], e)
    m, e = keeps[form]
    return m, e, m + e


def verdict(m, e, upper):
    return "BREAKS CLEARLY" if m - 2.5 * e > MIDDLE else "breaks" if m > MIDDLE else "holds" if upper <= UPPER else "not decided"


def errors(got):
    for name, job, keeps, more, n in figures(got):
        print(f"{name}: {n}; errors: " + ", ".join(f"{NAMES[f]} {keeps[f][1]:.1f}" for f in FORMS) + "; of the difference to `next`: " + ", ".join(f"{NAMES[f]} {more[f][1]:.1f}" for f in FORMS[1:]))
        if job not in ("strike-small", "strike-bot"):
            for f in FORMS:
                m, e, _ = evening(job, keeps, more, f)
                if m - 3 * e > MIDDLE and n >= 16:
                    print(f"    {NAMES[f]} BREAKS ITS BAR BY MORE THAN 3 ERRORS")


def read(got):
    for name, job, keeps, more, n in figures(got):
        print(f"\n{name}, {n} {'sessions' if job.startswith('strike') and job != 'striker-small' else 'evenings'}")
        for f in FORMS:
            m, e = keeps[f]
            line = f"  {NAMES[f]}: {m:+.1f} ± {e:.1f}" + (f"; more than from `next` {more[f][0]:+.1f} ± {more[f][1]:.1f}" if f in more else "")
            if job in ("strike-small", "strike-bot"):
                print(line)
                continue
            m, e, upper = evening(job, keeps, more, f)
            line += f"; against the bars {m:+.1f}, upper {upper:+.1f}: {verdict(m, e, upper)}"
            if job != "strike":
                x = got[job][f].values()
                line += f"; the door is open in {mean(v[1] for v in x):.0f}%, he gives up {mean(v[2] for v in x):.1f}"
            print(line)
    print()
    for f in FORMS:
        says = [verdict(*evening(job, keeps, more, f)) for _, job, keeps, more, _ in figures(got) if job not in ("strike-small", "strike-bot")]
        print(f"{NAMES[f]}: " + ("BREAKS" if any("reak" in s.lower() for s in says) else "HOLDS" if all(s == "holds" for s in says) else "NOT DECIDED") + f" ({', '.join(says)})")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    keep(*rest) if what == "keep" else {"errors": errors, "read": read}[what](gather(rest))

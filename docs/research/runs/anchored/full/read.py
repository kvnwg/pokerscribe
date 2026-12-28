"""Reads D's and D2's rows beside the deciding test's by README.md. Written before anybody saw a row of any of them:

    python3 read.py --full PATH ... --d PATH ... [--look PATH ...] [--d2 PATH ...]

--full: the deciding test's packed rows (rows.tar.gz), folders with them, or .jsonl files. --d: D's, the parts d-outside, d-weak and d-strangers (leave
d-strangers out if D met another stranger than `full`; it is then read with --other-stranger PATH, as a brake of D's own). --look: the part d-look (or d2-look). --d2: D2's parts;
then D2's own rule is read as well ("D2: only the bets are held back").
It opens nothing before 09:00 UTC on 26 December 2026: D is read after the deciding test.
"""

import argparse
import datetime
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("verdict", HERE.parent.parent / "search_road/programs/verdict.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

STREETS = ["before the flop", "flop", "turn", "river"]
FULL, D, C = 0, 0, 1  # the arms' places: `full` first in its rows, D and C in D's
ALL = 2  # "all hands averaged"


def value(r, arm):
    return r["arms"][arm]["ways"][ALL]


def shown(x):
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def paired(full, d, get_full, get_d):
    """D minus `full` on the table numbers both have: bb/100, its error, and how many numbers."""
    both = sorted(full.keys() & d.keys())
    if len(both) < 2:
        return None
    x = [(get_d(d[n]) / d[n]["hands"]) - (get_full(full[n]) / full[n]["hands"]) for n in both]
    return *v.forks_read.mean(x), len(both)


def better(minus):
    """README.md's rule for the place of `full`. minus: {row: (bb/100, error, numbers) or None}."""
    x = minus.get("outside")
    if not x or x[0] < 2 * x[1] or x[0] <= 0:
        return False, "it isn't 2 errors ahead of `full` at outside"
    behind = [r for r in v.BRAKES if minus.get(r) and minus[r][0] <= -2 * minus[r][1] and minus[r][0] < 0]
    return not behind, "2 errors behind `full` at " + ", ".join(behind) if behind else "2 errors ahead of `full` at outside, and behind it nowhere"


def own(d, more):
    """D's word by the deciding test's five points, at 2.5 errors and at 2.8 (outside and brakes)."""
    fill = {r: d.get(r, (0.0, 1.0)) for r in v.JUDGED}  # a brake that wasn't played can't trip
    word = v.verdict(fill, more)
    strict = v.verdict(fill, more, again=v.JUDGED)[0]
    return word, "YES" if strict == "YES" else word[0] if word[0] in ("NO", "THE RIVER") else "AGAIN"


def who(full, word, strict, is_better):
    """The table of README.md. full: the deciding test's word."""
    if full == "YES":
        return "D goes to the exam" if word == "YES" and is_better else "`full` goes to the exam"
    if strict == "YES":
        return "D goes to the exam"
    if strict == "AGAIN":
        return "nobody yet: D gets one second look"
    return "nobody" + ("; C is the one to look at, by its own test" if strict == "THE RIVER" else "")


def third(own, minus):
    """D2's rule: it is the third try on the same hands. own: its figures, {row: (bb/100, error)}. minus: D2 less the better of `full` and D. The points that fail."""
    x, e = own["outside"]
    fails = []
    if x < 2.9 * e or x < v.FLOOR:
        fails.append(f"1: outside is {shown((x, e))}, and 2.9 errors and +{v.FLOOR:g} were asked")
    fails += [f"2: {r} is {shown(own[r])}" for r in v.BRAKES if r in own and own[r][0] <= -2.5 * own[r][1]]
    for point, rows in ((3, ["outside"]), (4, v.WEAK)):
        fails += [f"{point}: {shown(minus[r])} against the better one at {r}" for r in rows if minus.get(r) and minus[r][0] <= -2 * minus[r][1]]
    return fails


def read_third(paths, full, d):
    """D2 beside the better of `full` and D at `outside`, on the table numbers all three have."""
    d2 = {r: v.parse(x, r) for r, x in v.lines_of(paths).items()}
    judged = {r: x for r, x in v.cut(d2).items() if x}
    missing = [r for r in ["outside"] + v.WEAK if r not in judged]
    bad = v.instrument(judged) + ([f"D2 has no row {', '.join(missing)}"] if missing else [])
    if bad:
        print("\nD2, THE INSTRUMENT FIRST, nothing is read as a result:\n  " + "\n  ".join(bad))
        return 1
    all3 = sorted(full["outside"].keys() & d["outside"].keys() & d2["outside"].keys())
    at = {name: sum(value(x["outside"][n], 0) for n in all3) for name, x in (("`full`", full), ("D", d))}
    name = max(at, key=at.get)
    best = {"`full`": full, "D": d}[name]
    own_d2, own_c2, less = v.figures(judged)
    minus = {r: paired(best[r], d2[r], lambda x: value(x, 0), lambda x: value(x, 0)) for r in v.JUDGED}
    print(f"\nD2. The better one at outside, on {len(all3):,} table numbers all three have: {name}\n{'row':10} {'hands of D2':>11}  {'D2':>14}  {'C2':>14}  {'D2 minus C2':>14}  {'D2 minus ' + name:>16}")
    for r in judged:
        print(f"{r:10} {len(judged[r]) * judged[r][0]['hands']:11,}  {shown(own_d2[r]):>14}  {shown(own_c2[r]):>14}  {shown(less[r]):>14}  {shown(minus[r]) if minus[r] else 'no hands together':>16}")
    for r in judged:
        for s in (1, 2, 3) if minus[r] else ():
            street = lambda x: x["arms"][0]["streets"][s]
            print(f"  {r:10} {STREETS[s]:6} D2 minus {name} {shown(paired(best[r], d2[r], street, street)):>14}")
    fails = third(own_d2, minus)
    print("\nD2: " + ("OUT, point " + "; ".join(fails) if fails else "all four points hold: D2 GOES TO THE EXAM") + ".")
    return 0


def look(paths, full):
    """The part d-look: is `full` the same bot here and there, and what do its rare moves do?"""
    rows, detail = {}, {}
    for _, lines in v.files_of(paths):
        for r in map(json.loads, (x for x in lines if x.strip())):
            (detail if "detail" in r else rows)[r["number"]] = r
    both = sorted(rows.keys() & full.keys())
    keep = ("chips", "ways", "decisions", "forks", "odd")
    other = [n for n in both if any(rows[n]["arms"][FULL][k] != full[n]["arms"][FULL][k] for k in keep)]
    print(f"\n`full` played by this engine and by the deciding test's: {len(both)} table numbers, {len(other)} differ" + (f" ({other[:10]})" if other else ""))
    hands = sum(r["hands"] for r in rows.values())
    for arm, name in ((0, "full"), (1, "D")):
        for s in (1, 2, 3):
            forks = [f for r in detail.values() for f in r["detail"][arm] if f[1] == s]
            rare = [[k for k in f[7] if k[0] == 4] for f in forks]
            per = [sum(k[2] for f in r["detail"][arm] if f[1] == s for k in f[7] if k[0] == 4) / rows[n]["hands"] for n, r in detail.items()]
            print(f"  {name:5} {STREETS[s]:6} {len(forks):5} forks, {sum(map(bool, rare)):5} with a raise the file hardly makes, worth {shown(v.forks_read.mean(per))} in {hands:,} hands")
    return bool(both) and not other


def main(args, now=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--full", nargs="+", required=True)
    p.add_argument("--d", nargs="+", required=True)
    p.add_argument("--look", nargs="+", default=[])
    p.add_argument("--other-stranger", nargs="+", default=[])
    p.add_argument("--d2", nargs="+", default=[])
    a = p.parse_args(args)
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if now < v.OPENS:
        print("NOT YET: D is read after the deciding test, not before 09:00 UTC. Nothing was opened.")
        return 2
    full = {r: v.parse(x, r) for r, x in v.lines_of(a.full).items()}
    d = {r: v.parse(x, r) for r, x in v.lines_of(a.d).items()}
    alone = {r: v.parse(x, r) for r, x in v.lines_of(a.other_stranger).items()}["strangers"]
    judged = {r: x for r, x in v.cut({**d, **({"strangers": alone} if alone else {})}).items() if x}
    bad = v.instrument(judged) + v.instrument(v.cut({r: x for r, x in full.items() if x or r in v.WEAK}))
    if a.look and not look(a.look, full["outside"]):
        bad.append("`full` isn't the same bot in the two engines: D minus `full` can't be read")
    if bad:
        print("THE INSTRUMENT FIRST, nothing is read as a result:\n  " + "\n  ".join(bad))
        return 1
    if not a.look:
        print("(d-look isn't here: that `full` is the same bot in both engines isn't shown)")

    all_full, _, more_full = v.figures(v.cut(full))
    word_full = v.verdict(all_full, more_full)
    own_d, own_c, d_less_c = v.figures(judged)
    minus = {r: paired(full[r], d[r], lambda x: value(x, FULL), lambda x: value(x, D)) for r in v.JUDGED}
    print(f"\n{'row':10} {'hands of D':>10}  {'D':>14}  {'C':>14}  {'D minus C':>14}  {'D minus full':>14}  on hands   bb/100, one standard error")
    for r in v.JUDGED:
        if r in judged:
            m = minus[r]
            print(f"{r:10} {len(judged[r]) * judged[r][0]['hands']:10,}  {shown(own_d[r]):>14}  {shown(own_c[r]):>14}  {shown(d_less_c[r]):>14}  " + (f"{shown(m):>14}  {m[2] * judged[r][0]['hands']:,}" if m else "another stranger, or no hands together"))
        else:
            print(f"{r:10} not played by D")
    print("\nBy street, on the hands both played: D, `full`, D minus `full`")
    for r in v.JUDGED:
        if minus[r]:
            both = sorted(full[r].keys() & d[r].keys())
            for s in (1, 2, 3):
                at = lambda x: x["arms"][0]["streets"][s]
                each = [v.forks_read.mean([at(rows[n]) / rows[n]["hands"] for n in both]) for rows in (d[r], full[r])]
                print(f"  {r:10} {STREETS[s]:6} {shown(each[0]):>14}  {shown(each[1]):>14}  {shown(paired(full[r], d[r], at, at)):>14}")

    word, strict = own(own_d, d_less_c)
    is_better, why = better(minus)
    print(f"\n`full`, by its own test: {word_full[0]} ({word_full[1]}).")
    print(f"D, by the same lines: {word[0]} ({word[1]}). At 2.8 errors: {strict}.")
    print(f"D in the place of `full`: {'yes' if is_better else 'no'}, {why}.")
    print("At the worst, two errors below, D: " + ", ".join(f"{r} {own_d[r][0] - 2 * own_d[r][1]:+.2f}" for r in v.BRAKES if r in own_d) + ".")
    print(f"\nWHO{', without D2' if a.d2 else ''}: {who(word_full[0], word[0], strict, is_better)}.")
    return read_third(a.d2, full, d) if a.d2 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

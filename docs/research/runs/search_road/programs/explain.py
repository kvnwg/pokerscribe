"""The rows that decide nothing, read beside the verdict: python3 explain.py PATH [PATH ...]

PATH: the packed rows (rows.tar.gz) of all machines, folders with them, or single .jsonl files, as for verdict.py. Written on 26 December 2026 at
07:30 UTC, before anybody had opened a counted row. It opens nothing before 09:00 UTC either. What it prints:

  each row   `full`, `river` and `full` minus `river`, with the split by street; the check of the instrument beside it, for every row alike
  told       `told` minus `full` on the table numbers both have (PLAN.md, "The row told")
  slow-turn  the turn solved to its end minus `full`, on the same hands
  guess      each other blind share minus `full`, on the same hands
  thinker    `full` at `outside` minus the quick thinker's +3.13 ± 0.37 at the same table, on other hands
  speed      how long it thinks: a decision on average, and a hand in which it thinks at p50, p95, p99 and the longest

A row whose instrument fails (odd isn't 0, or the chips more than 3 errors from the forks) is named and its figures aren't printed.
"""

import datetime
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("verdict", HERE / "verdict.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

ALL = 2  # "all hands averaged"
THINKER = (3.13, 0.37)  # ../../exam/thinker/results/big-tree-among-outside-1318982.txt
STREETS = {1: "flop", 2: "turn", 3: "river"}
ARMS = {
    "slow-turn": ["full", "turn to its end"],
    "guess": ["blind 0.05", "full", "blind 0.5", "0.2, 0.6 after an odd size"],
    "told": ["told"],
    "fcpa6": ["full"],
    "wide-t": ["full"],
}
NAMES = ["outside", "strangers", "formula", "amateur", "learned", "copies", "coarse", "fine-other", "slow-turn", "guess", "told", "fcpa6", "wide-t"]


def rows_of(paths):
    """{row: {table number: line}} of everything there, unread until the clock allows it."""
    out = {}
    for name, lines in v.files_of(paths):
        row = next((r for r in NAMES if name.startswith(r + "-")), None)
        if row:
            out.setdefault(row, []).extend(x for x in lines if x.strip())
    return out


def parse(lines, row):
    rows = {}
    for r in map(json.loads, lines):
        assert r["number"] not in rows, f"{row}: table number {r['number']} twice"
        assert len(r["arms"]) == len(ARMS.get(row, "xx")), f"{row}: {len(r['arms'])} arms"
        rows[r["number"]] = r
    return rows


def way(arm):
    return lambda r: r["arms"][arm]["ways"][ALL]


def street(arm, s):
    return lambda r: r["arms"][arm]["streets"][s]


def mean(rows, get):
    return v.forks_read.mean([get(r) / r["hands"] for r in rows])


def shown(x):
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def wrong(rows, names):
    """What is wrong with the instrument in this row, or nothing."""
    bad = []
    for a, name in enumerate(names):
        odd = sum(r["arms"][a]["odd"] for r in rows)
        gap = mean(rows, lambda r: r["arms"][a]["ways"][ALL] - r["arms"][a]["chips"])
        if odd:
            bad.append(f"{name}: odd is {odd}")
        if abs(gap[0]) > 3 * gap[1]:
            bad.append(f"{name}: the chips are {abs(gap[0]) / gap[1] if gap[1] else float('inf'):.1f} errors from the forks")
    return bad


def beside(a, b, get_a, get_b):
    """a minus b on the table numbers both have."""
    both = sorted(a.keys() & b.keys())
    return v.forks_read.mean([get_a(a[n]) / a[n]["hands"] - get_b(b[n]) / b[n]["hands"] for n in both]), both


def main(args, now=None):
    lines = rows_of(args)
    print("table numbers there: " + ", ".join(f"{r} {len(lines[r]):,}" for r in NAMES if r in lines))
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if now < v.OPENS:
        print("NOT YET: nothing is opened before 09:00 UTC.")
        return 2
    rows, good = {r: parse(x, r) for r, x in lines.items()}, set()
    for row in (r for r in NAMES if r in rows):
        names, rs = ARMS.get(row, ["full", "river"]), [rows[row][n] for n in sorted(rows[row])]
        if len(rs) < 2:
            print(f"\n{row}: {len(rs)} table number, too short")
            continue
        print(f"\n{row}, {sum(r['hands'] for r in rs):,} hands")
        bad = wrong(rs, names)
        if bad:
            print("  THE INSTRUMENT FIRST, not read: " + "; ".join(bad))
            continue
        good.add(row)
        for a, name in enumerate(names):
            print(f"  {name:28} {shown(mean(rs, way(a))):>15}   " + ", ".join(f"{STREETS[s]} {shown(mean(rs, street(a, s)))}" for s in STREETS) + f"   chips {shown(mean(rs, lambda r: r['arms'][a]['chips']))}")
        base = names.index("full") if "full" in names else None
        for a, name in enumerate(names):
            if base is not None and a != base:
                first, second = (base, a) if name == "river" else (a, base)
                print(f"  {names[first] + ' minus ' + names[second]:28} {shown(mean(rs, lambda r: way(first)(r) - way(second)(r))):>15}   "
                      + ", ".join(f"{STREETS[s]} {shown(mean(rs, lambda r: street(first, s)(r) - street(second, s)(r)))}" for s in STREETS))
    if {"told", "outside"} <= good:
        x, both = beside(rows["told"], rows["outside"], way(0), way(0))
        print(f"\ntold minus full, the same {len(both) * 20:,} hands: {shown(x)}   " + ", ".join(f"{STREETS[s]} {shown(beside(rows['told'], rows['outside'], street(0, s), street(0, s))[0])}" for s in STREETS))
        print(f"  full on these hands alone: {shown(mean([rows['outside'][n] for n in both], way(0)))}")
    if "outside" in good:
        x = mean(list(rows["outside"].values()), way(0))
        print(f"\nfull at outside minus the quick thinker there, other hands: {shown((x[0] - THINKER[0], (x[1] ** 2 + THINKER[1] ** 2) ** 0.5))}")
        took, arm = sorted(e[1] for r in rows["outside"].values() for e in r["each"][0] if e[1] > 0.001), [r["arms"][0] for r in rows["outside"].values()]
        if took:
            at = lambda q: took[min(len(took) - 1, int(q * len(took)))]
            print(f"thinking of full at outside, four tables at a time on 4 cores: {sum(a['thinking'] for a in arm) / max(1, sum(a['decisions'] for a in arm)):.1f} s a decision on average; "
                  f"a hand in which it thinks, all its decisions together: p50 {at(0.5):.1f} s, p95 {at(0.95):.1f} s, p99 {at(0.99):.1f} s, the longest {took[-1]:.1f} s, {len(took):,} such hands")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

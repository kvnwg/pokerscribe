"""The verdict of ../PLAN.md, "How it is read", put into code before anybody saw a counted row: python3 verdict.py [--again ROW,...] PATH [PATH ...]

PATH: the packed rows (rows.tar.gz) of all machines, folders with them, or single .jsonl files. Rows that decide nothing are left alone.
It opens nothing before the clock says 09:00 UTC on 26 December 2026, also when `outside` has its 2,000 table numbers earlier: all rows are opened
together. Then it checks the instrument ("Before it is read"), and only if that holds it prints the figures and one of five verdicts:

  YES       point 1
  NO        point 2, or a second reading that didn't become a yes (point 4)
  THE RIVER point 3: `full` isn't ahead of the river's search alone
  AGAIN     point 4 (`outside`) or 5 (a brake): that table is played once more, as many hands on fresh table numbers
  HELD      point 5: a brake is still below zero after its second half

Beneath the verdict it prints how large a loss each brake still allows (an independent reviewer's wish, 04:23 UTC, before anything was opened).
That line decides nothing.

--again: rows that have been played twice. They are read at 2.8 errors instead of 2.5, and there is no third time.
"""

import datetime
import importlib.util
import io
import json
import pathlib
import sys
import tarfile

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("forks_read", HERE.parent.parent / "exam/thinker/read.py")
forks_read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forks_read)

WEAK = ["formula", "amateur", "learned"]
BRAKES = ["strangers"] + WEAK
JUDGED = ["outside"] + BRAKES
FULL, RIVER = 0, 1
LENGTH, OPENS = 2000, datetime.datetime(2026, 12, 26, 9, 0, tzinfo=datetime.timezone.utc)
FLOOR = 1.0
REFUSES = {"strangers": 0.75, "formula": 2.0, "amateur": 2.0, "learned": 2.0}  # the loss that the exam refuses at such a table


def files_of(paths):
    """Every .jsonl beneath the paths, packed or not: its name and its lines."""
    for p in map(pathlib.Path, paths):
        for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
            if f.suffix == ".jsonl":
                yield f.name, f.read_text().splitlines()
            elif f.name.endswith((".tar.gz", ".tar.xz")):
                with tarfile.open(f) as t:
                    for m in t.getmembers():
                        if m.isfile() and m.name.endswith(".jsonl"):
                            yield pathlib.Path(m.name).name, io.TextIOWrapper(t.extractfile(m)).read().splitlines()


def lines_of(paths):
    """The judged rows' lines, unread: {row: [line, ...]}."""
    out = {r: [] for r in JUDGED}
    for name, lines in files_of(paths):
        row = name.split("-")[0]
        if row in out:
            out[row] += [x for x in lines if x.strip()]
    return out


def parse(lines, row):
    rows = {}
    for r in map(json.loads, lines):
        assert r["number"] not in rows, f"{row}: table number {r['number']} twice"
        assert len(r["arms"]) == 2, f"{row}: {len(r['arms'])} arms, not full and river"
        rows[r["number"]] = r
    assert len({r["hands"] for r in rows.values()}) <= 1, f"{row}: the table numbers have different lengths"
    return rows


def cut(rows, again=()):
    """Rows that take turns are cut to the same number of tables. One that was played a second time keeps all it has."""
    turn = [r for r in WEAK if rows[r] and r not in again]
    if turn:
        n = min(len(rows[r]) for r in turn)
        for r in turn:
            rows[r] = {k: rows[r][k] for k in sorted(rows[r])[:n]}
    return {r: [v[k] for k in sorted(v)] for r, v in rows.items()}


def instrument(rows):
    """What has to be looked at before anything is read as a result."""
    bad = []
    for row, rs in rows.items():
        if len(rs) < 2:
            bad.append(f"{row}: {len(rs)} table numbers")
            continue
        for a, name in ((FULL, "full"), (RIVER, "river")):
            odd = sum(r["arms"][a]["odd"] for r in rs)
            if odd:
                bad.append(f"{row}, {name}: odd is {odd}")
            m, e, _ = forks_read.read(rs, lambda r: r["arms"][a]["ways"][2] - r["arms"][a]["chips"])
            if abs(m) > 3 * e:
                bad.append(f"{row}, {name}: the plain chips are {abs(m) / e if e else float('inf'):.1f} errors from the forks")
    return bad


def figures(rows):
    full = {row: forks_read.read(rs, lambda r: r["arms"][FULL]["ways"][2])[:2] for row, rs in rows.items()}
    river = {row: forks_read.read(rs, lambda r: r["arms"][RIVER]["ways"][2])[:2] for row, rs in rows.items()}
    more = {row: forks_read.read(rs, lambda r: r["arms"][FULL]["ways"][2] - r["arms"][RIVER]["ways"][2])[:2] for row, rs in rows.items()}
    return full, river, more


def verdict(full, more, again=()):
    """The five points of the plan. full and more: {row: (bb/100, error)}. Returns the word, the reason and the rows to play once more."""
    bar = {row: 2.8 if row in again else 2.5 for row in JUDGED}
    x, e = full["outside"]
    if x <= -bar["outside"] * e or x + 2 * e < FLOOR:
        return "NO", f"outside is {x:+.2f} ± {e:.2f}: " + ("below zero" if x <= -bar["outside"] * e else f"even with two errors more it is under +{FLOOR:g}"), []
    if more["outside"][0] <= 0:
        return "THE RIVER", f"full minus river at outside is {more['outside'][0]:+.2f} ± {more['outside'][1]:.2f}: nothing pays for more than the river", []
    tripped = [r for r in BRAKES if full[r][0] <= -bar[r] * full[r][1]]
    told = ", ".join(f"{r} {full[r][0]:+.2f} ± {full[r][1]:.2f}" for r in tripped)
    if x < bar["outside"] * e or x < FLOOR:
        why = f"outside is {x:+.2f} ± {e:.2f}, and at least {bar['outside']} errors and +{FLOOR:g} were asked"
        if "outside" in again:
            return "NO", why + ". It was the second time, there is no third", []
        return "AGAIN", why + (f"; a brake tripped as well: {told}" if tripped else ""), ["outside"] + [r for r in tripped if r not in again]
    if [r for r in tripped if r in again]:
        return "HELD", f"outside says yes ({x:+.2f} ± {e:.2f}), but this beat us twice: {told}", []
    if tripped:
        return "AGAIN", f"outside says yes ({x:+.2f} ± {e:.2f}), but a brake tripped: {told}", tripped
    return "YES", f"outside is {x:+.2f} ± {e:.2f}, and no brake tripped", []


def worst(full):
    """What the brakes can't see: the loss that two errors still allow at each, and where that is more than the exam lets through."""
    low = {r: full[r][0] - 2 * full[r][1] for r in BRAKES}
    text = "At the worst, two errors below: " + ", ".join(f"{r} {low[r]:+.2f}" for r in BRAKES) + "."
    blind = [f"{r} ({REFUSES[r]:g})" for r in BRAKES if low[r] < -REFUSES[r]]
    return text + (" The loss that the exam refuses isn't ruled out at " + ", ".join(blind) + "." if blind else " Nowhere is that the loss which the exam refuses.")


def main(args, now=None):
    again = []
    if "--again" in args:
        i = args.index("--again")
        again = args[i + 1].split(",")
        args = args[:i] + args[i + 2 :]
        assert set(again) <= set(JUDGED), f"--again: {again}"
    now = now or datetime.datetime.now(datetime.timezone.utc)
    lines = lines_of(args)
    print("table numbers there: " + ", ".join(f"{r} {len(v):,}" for r, v in lines.items()))
    if now < OPENS:
        print(f"NOT YET: it isn't 09:00 UTC (outside has {len(lines['outside']):,} of {LENGTH:,} table numbers). Nothing was opened.")
        return 2
    rows = cut({r: parse(v, r) for r, v in lines.items()}, again)
    bad = instrument(rows)
    if bad:
        print("THE INSTRUMENT FIRST, nothing is read as a result:\n  " + "\n  ".join(bad))
        return 1
    full, river, more = figures(rows)
    print(f"{'row':10} {'hands':>7}  {'full':>16}  {'river':>16}  {'full minus river':>16}   bb/100 over the plain file, one standard error")
    for r in JUDGED:
        hands = len(rows[r]) * rows[r][0]["hands"]
        print(f"{r:10} {hands:7,}  " + "  ".join(f"{f'{v[r][0]:+.2f} ± {v[r][1]:.2f}':>16}" for v in (full, river, more)))
    word, why, more_play = verdict(full, more, again)
    print(f"\n{word}: {why}.\n{worst(full)}")
    for r in more_play:
        print(f"Play {r} once more: {len(rows[r]):,} fresh table numbers, then read again with --again {','.join(sorted(set(again) | set(more_play)))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

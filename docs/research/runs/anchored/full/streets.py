"""Where search wins, street by street: python3 streets.py NAME,NAME PATH [PATH ...]

PATH: packed rows (rows.tar.gz), folders with them or .jsonl files, as verdict.py takes them; NAMES: the arms in their order. bb/100 more than the plain
file, one standard error over table numbers. It refuses before the deciding test was read (09:00 UTC on 26 December 2026).
"""

import datetime
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("verdict", HERE.parent.parent / "search_road/programs/verdict.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

if __name__ == "__main__":
    if datetime.datetime.now(datetime.timezone.utc) < v.OPENS:
        sys.exit("NOT YET")
    names = sys.argv[1].split(",")
    mean = lambda rows, f: "%+.2f ± %.2f" % v.forks_read.mean([f(r) / r["hands"] for r in rows])
    print(f"{'':10} {'':6} {'hands':>7}  {'':10}" + "".join(f"{x:>15}" for x in ("everything", "flop", "turn", "river")) + f"{'forks a hand':>14}")
    for row, lines in v.lines_of(sys.argv[2:]).items():
        rows = list(v.parse(lines, row).values())
        for a, name in enumerate(names) if len(rows) > 1 else ():
            hands = sum(r["hands"] for r in rows)
            streets = [mean(rows, lambda r: r["arms"][a]["streets"][s]) for s in (1, 2, 3)]
            print(f"{row:10} {name:6} {hands:7,}  {'':10}" + "".join(f"{x:>15}" for x in [mean(rows, lambda r: r["arms"][a]["ways"][2])] + streets) + f"{sum(r['arms'][a]['forks'] for r in rows) / hands:14.2f}")

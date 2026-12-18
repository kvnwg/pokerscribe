"""AIVAT for limp menus: the exploratory repeat's figure (EXPLORE.md), beside the first run's.

    python3 explore.py   # reads explore/*.json and validation/*.json, prints a markdown table

Exploratory: after the verdict, it changes none.
"""

import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
# summarize.py by its path: other run folders have a module of that name too.
_spec = importlib.util.spec_from_file_location("limps_summarize", HERE / "summarize.py")
_summarize = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_summarize)
pool = _summarize.pool


def minus_main(report: dict) -> tuple[float, float]:
    """AIVAT minus main, bb/100 for the measured agent (index 1), with its SE."""
    agent = next(r for r in report["results"] if r["index"] == 1)
    return agent["aivat"]["minus_main"], agent["aivat"]["minus_main_se"]


def line(name: str, figures: list[tuple[float, float]]) -> str:
    d, se = pool(figures)
    return f"| {name} | {len(figures)} | {d:+.3f} ± {se:.3f} | {d / se:+.2f} |"


def main(here: Path = HERE) -> None:
    first = {a: [] for a in "SME"}
    for arm in "SME":
        for mid in ("X2", "X3", "X2r", "X3r"):
            first[arm].append(minus_main(json.load(open(here / f"validation/{arm}-{mid}.json"))))
    repeat = {a: [] for a in "SME"}
    rows = []
    for path in sorted((here / "explore").glob("*-R*.json")):
        report = json.load(open(path))
        arm = path.stem.split("-")[0]
        d, se = minus_main(report)
        repeat[arm].append((d, se))
        shared = "on" if report["config"]["shared_randomness"] else "off"
        rows.append(f"| {path.stem} | {shared} | {report['config']['seed']} | {d:+.3f} ± {se:.3f} | {d / se:+.2f} |")
    print("| Match | Shared randomness | Seed | AIVAT minus main | z |")
    print("| --- | --- | ---: | ---: | ---: |")
    print("\n".join(rows))
    print()
    print("| Pooled | Matches | AIVAT minus main | z |")
    print("| --- | ---: | ---: | ---: |")
    for arm in "SME":
        if repeat[arm]:
            print(line(f"repeat, arm {arm}", repeat[arm]))
    every = [f for arm in "SME" for f in repeat[arm]]
    if every:
        print(line("repeat, all arms", every))
    for arm in "SME":
        print(line(f"first run (agreement), arm {arm}", first[arm]))
    print(line("first run (agreement), all arms", [f for a in "SME" for f in first[a]]))
    if every:
        both = every + [f for a in "SME" for f in first[a]]
        print(line("both, all arms", both))
        for arm in "SME":
            print(line(f"both, arm {arm}", repeat[arm] + first[arm]))
    if every:
        d, se = pool(every)
        z = d / se
        verdict = "repeats (z +2 or more)" if z >= 2 else "no clear repeat (z below +2)"
        print(f"\nThe repeat, pooled over {len(every)} matches: z {z:+.2f}, {verdict}.")
    assert all(math.isfinite(x) for f in every for x in f)


if __name__ == "__main__":
    main()

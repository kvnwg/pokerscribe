"""Does the council win more if it plans ahead? `python3 read.py FOLDER...`, folders with build/TABLE-ROUND[-why].csv from play.sh. bb/100, one standard error, by session. The rule: ../PLANNING_BUILD.md."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ladder import told  # noqa: E402

TABLES = ("folk", "formula", "amateur", "learned", "gut")
FOUR, THREE = TABLES[:4], TABLES[1:4]
FORMS = [("B, `trim`", "B"), ("the truth", "see=truth"), ("the five in our types' words", "see=words"), ("our four kinds, no caution", "free")]


def form(arm):
    who = arm.split("&")[0] if arm.startswith("see=") else "B" if "pays=" in arm else "free"
    return who + (" draws=real" if "draws=real" in arm else ""), "ahead=" in arm


def main():
    v = {}
    for path in sorted(x for folder in sys.argv[1:] for x in Path(folder).glob("build/*.csv")):
        table = path.stem.split("-")[0]
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        plain = {int(x["session"]): float(x["played"]) for x in rows if x["arm"] == "plain"}
        for x in rows:
            if x["arm"] != "plain":
                bb, session = 100 / int(x["hands"]), int(x["session"])
                for figure, value in (("priced", float(x["priced"]) * bb), ("chips", (float(x["played"]) - plain[session]) * bb)):
                    of = v.setdefault((figure, table, *form(x["arm"])), {})
                    assert of.setdefault(session, value) == value, f"{path}: session {session} was played twice, and not alike"

    def rows_of(figure, table, who, ahead):
        with_it, without = v.get((figure, table, who, True), {}), v.get((figure, table, who, False), {})
        both = sorted(with_it.keys() & without.keys())
        a, b = (np.array([x[k] for k in both]) for x in (with_it, without))
        return {"without": b, "with": a, "the plan brings": a - b}[ahead]

    for who_told, who in FORMS + [(f"{a}, with real draws", f"{b} draws=real") for a, b in FORMS]:
        tables = [t for t in TABLES if len(rows_of("priced", t, who, "with")) > 1]
        if not tables:
            continue
        print(f"{who_told}: " + ", ".join(f"{t} {len(rows_of('priced', t, who, 'with'))}" for t in tables) + " sessions")
        for figure in ("priced", "chips"):
            for what in ("without", "with", "the plan brings"):
                each = {t: rows_of(figure, t, who, what) for t in tables}
                means = "".join(f" | {name} {told([each[t] for t in ts])}" for name, ts in (("the four", FOUR), ("the three", THREE)) if all(t in each for t in ts))
                print(f"  {figure:7}{what:16}" + " | ".join(f"{t} {told([x])}" for t, x in each.items()) + means)

    def lead(who, ts):
        d = [rows_of("priced", t, who, "the plan brings") for t in ts]
        if any(len(x) < 32 for x in d):
            return None
        return np.mean([x.mean() for x in d]), np.sqrt(sum(x.var(ddof=1) / len(x) for x in d)) / len(d)

    for words in ("", " draws=real"):
        if any(("priced", t, "B" + words, True) in v for t in TABLES):
            print(f"B{words}: ", end="")
            rule(lead, words)


def rule(lead, extra):
    b = {name: lead("B" + extra, ts) for name, ts in (("four", FOUR), ("three", THREE), ("folk", FOUR[:1]), ("gut", TABLES[4:]))}
    if any(x is None for x in b.values()):
        print("the rule: fewer than 32 sessions at a table, nothing is claimed")
        return
    clear = lambda x: x[0] >= 10 and x[0] >= 2.5 * x[1]
    behind = [name for name in ("folk", "gut") if b[name][0] < -b[name][1]]
    print(f"the rule: {b['four'][0]:+.1f} ± {b['four'][1]:.1f} in the mean of the folk and the three, {b['four'][0] / b['four'][1]:.1f} errors; behind by more than one error at: {', '.join(behind) or 'neither'}")
    words = lead("see=words" + extra, THREE)
    if clear(b["four"]) and not behind:
        print("THE PLAN GOES ON IN B")
    elif words and clear(words):
        print(f"NOT IN B; told in our words the plan brings {words[0]:+.1f} ± {words[1]:.1f}: THE LEARNER FOR THE ANSWERS COMES FIRST")
    else:
        print("NOT IN B" + (f", and told in our words it brings {words[0]:+.1f} ± {words[1]:.1f}: DROPPED FOR THE COUNCIL" if words else "; the words aren't there yet"))


if __name__ == "__main__":
    main()

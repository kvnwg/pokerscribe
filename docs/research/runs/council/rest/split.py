"""The ladder's last step in its parts: `python3 split.py FOLDER`, with rows/ from ladder.sh and split/ from split.sh. Whole rounds only. bb/100, one standard error, by session."""
import csv
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

from ladder import read, told

PARTS = ("holds", "answers", "leads")
NAMES = {"holds": "what they hold", "answers": "how they answer a bet", "leads": "what they do when they may check"}


def main():
    folder = Path(sys.argv[1])
    ladder, _, _ = read([folder])
    tables = [t for t in ("formula", "amateur", "learned") if list(folder.glob(f"split/{t}-*.csv"))]
    rounds = sorted(set.intersection(*[{int(p.stem.rsplit("-", 1)[1]) for p in folder.glob(f"split/{t}-*.csv")} for t in tables]))
    assert rounds == list(range(len(rounds))), "rounds are missing"
    of = {}
    for t in tables:
        for r in rounds:
            with open(folder / "split" / f"{t}-{r:02d}.csv", newline="", encoding="utf-8") as f:
                for x in sorted(csv.DictReader(f), key=lambda x: int(x["session"])):
                    if x["arm"] != "plain":
                        parts = frozenset(x["arm"].split("told=")[1].split("+"))
                        for figure, value in (("priced", float(x["priced"])), ("chips", float(x["played"]))):
                            of.setdefault((figure, t, parts), []).append(value * 100 / int(x["hands"]))
    of = {k: np.array(v) for k, v in of.items()}
    n = len(of["priced", tables[0], frozenset(["holds"])])
    for t in tables:
        of["priced", t, frozenset()] = ladder["priced", t, "studied"][:n]
        of["priced", t, frozenset(PARTS)] = ladder["priced", t, "truth"][:n]
    v = lambda t, s: of["priced", t, frozenset(s)]
    print(f"{len(rounds)} rounds, {n} sessions a table; bb/100 priced")

    def line(label, f):
        print(f"{label:46} {told([f(t) for t in tables])} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables))

    for s in [()] + [(p,) for p in PARTS] + [("holds", "answers"), ("holds", "leads"), ("answers", "leads"), PARTS]:
        line("told " + (" + ".join(s) or "nothing (rung 5)") + (" (rung 6)" if len(s) == 3 else ""), lambda t, s=s: v(t, s))
    print("\neach part's share of the step: its mean gain over the six orders")
    share = {}
    for p in PARTS:
        share[p] = lambda t, p=p: np.mean([v(t, o[: o.index(p) + 1]) - v(t, o[: o.index(p)]) for o in permutations(PARTS)], axis=0)
        line(NAMES[p], share[p])
        line("    told first", lambda t, p=p: v(t, [p]) - v(t, []))
        line("    told last", lambda t, p=p: v(t, PARTS) - v(t, [q for q in PARTS if q != p]))
    order = sorted(PARTS, key=lambda p: -np.mean([share[p](t).mean() for t in tables]))
    print("\nthe order: " + " > ".join(NAMES[p] for p in order) + "\n  the first less the second: " + told([share[order[0]](t) - share[order[1]](t) for t in tables]))


if __name__ == "__main__":
    main()

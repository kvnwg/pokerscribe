"""Where could the right answers to a bet come from? `python3 answers.py FOLDER`, with answers/ from answers.sh. bb/100, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import told

FREE = [("truth", "from the five themselves"), ("words", "the five, in our types' words"), ("often", "how often is right, with whose hands is ours"), ("ours", "our types' mean"), ("mean", "the crowd's mean"),
        ("100", "learned on 100 evenings with the crowd"), ("tonight", "learned this evening, all five together"), ("met", "types from 100 evenings in kind T, nothing told")]


def name(words):
    w = dict(x.split("=", 1) for x in words.split("&") if "=" in x)
    form = "A" if "pays" in w else "free"
    return form, "met" if "met" in w else w.get("by", "truth") if "told" in w else ""


def main():
    v = {}
    for path in Path(sys.argv[1]).glob("answers/*.csv"):
        with open(path, newline="", encoding="utf-8") as f:
            rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
        for x in rows:
            if x["arm"] != "plain":
                bb = 100 / int(x["hands"])
                v.setdefault(("priced", path.stem, *name(x["arm"])), []).append(float(x["priced"]) * bb)
                v.setdefault(("chips", path.stem, *name(x["arm"])), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    v = {k: np.array(x) for k, x in v.items()}
    tables = [t for t in ("formula", "amateur", "learned") if ("priced", t, "free", "") in v]
    print(f"{len(v['priced', tables[0], 'free', ''])} sessions a table; bb/100 priced, the mean of {', '.join(tables)}, then each")

    def line(label, f):
        print(f"{label:52} {told([f(t) for t in tables])} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables))

    p = lambda t, form, by, figure="priced": v[figure, t, form, by]
    line("rung 3, four kinds, no caution", lambda t: p(t, "free", ""))
    print("and more than that, if their answers to a bet come from")
    for by, label in FREE:
        line("  " + label, lambda t, by=by: p(t, "free", by) - p(t, "free", ""))
        line("      in chips", lambda t, by=by: p(t, "free", by, "chips") - p(t, "free", "", "chips"))
    line("often, more than our types' mean", lambda t: p(t, "free", "often") - p(t, "free", "ours"))
    whole = np.mean([(p(t, "free", "truth") - p(t, "free", "")).mean() for t in tables])
    parts = [p(t, "free", "often") - p(t, "free", "") for t in tables]
    share = np.mean([x.mean() for x in parts]) / whole
    rest = [x - share * (p(t, "free", "truth") - p(t, "free", "")) for t, x in zip(tables, parts)]
    print(f"how often alone: {100 * share:.0f} ± {100 * np.sqrt(sum(x.var(ddof=1) / len(x) for x in rest)) / len(rest) / whole:.0f} of 100 parts of what the true answers bring")
    print("\nin the exam's form (A: purse, gate, caution)")
    line("A", lambda t: p(t, "A", ""))
    for by, label in (("truth", "A with the five's own answers, less A"), ("often", "A with how often right, less A")):
        line(label, lambda t, by=by: p(t, "A", by) - p(t, "A", ""))


if __name__ == "__main__":
    main()

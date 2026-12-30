"""New numbers, or new words? `python3 words.py FOLDER`, with rows/ from ladder.sh and words/ from words.sh. bb/100 priced, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import read, told

SEERS = [("strangers", "12 of the crowd, nobody told apart"), ("mean", "the crowd's mean, in our types' words"), ("words", "the very player, in our types' words"), ("fine", "the same, prices told finely")]


def main():
    folder = Path(sys.argv[1])
    of, _, _ = read([folder])
    got = {}
    for path in folder.glob("words/*.csv"):
        with open(path, newline="", encoding="utf-8") as f:
            for x in sorted(csv.DictReader(f), key=lambda x: int(x["session"])):
                if x["arm"] != "plain":
                    got.setdefault((path.stem, x["arm"].split("&")[0].removeprefix("see=")), []).append(float(x["priced"]) * 100 / int(x["hands"]))
    tables = [t for t in ("formula", "amateur", "learned") if (t, "words") in got]
    n = min(min(len(v) for v in got.values()), min(len(of["priced", t, "studied"]) for t in tables))
    v = {k: np.array(x)[:n] for k, x in got.items()}
    for t in tables:
        for name in ("studied", "maker", "truth"):
            v[t, name] = of["priced", t, name][:n]
    two = [t for t in tables if t != "learned"]
    print(f"{n} sessions a table; bb/100 priced; the mean of {' and '.join(two)}, where the gap is, then each")

    def line(label, f):
        print(f"{label:44} {told([f(t) for t in two])} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables))

    line("rung 5, our best kind, 2,000 hands watched", lambda t: v[t, "studied"])
    for name, label in SEERS:
        line(label, lambda t, name=name: v[t, name])
    line("200 of the crowd, and who fits", lambda t: v[t, "maker"])
    line("rung 6, the truth", lambda t: v[t, "truth"])
    print("\nhow much of the way from rung 5 to rung 6")
    way = [np.array(v[t, "truth"] - v[t, "studied"]) for t in two]
    for name, label in [*SEERS, ("maker", "200 of the crowd, and who fits")]:
        got = [v[t, name] - v[t, "studied"] for t in two]
        share = np.mean([x.mean() for x in got]) / np.mean([x.mean() for x in way])
        rest = [g - share * w for g, w in zip(got, way)]
        error = np.sqrt(sum(x.var(ddof=1) / n for x in rest)) / len(two) / np.mean([x.mean() for x in way])
        print(f"{label:44} {100 * share:4.0f} ± {100 * error:3.0f} of 100")
    print()
    line("finer prices bring", lambda t: v[t, "fine"] - v[t, "words"])
    line("what the words can't say", lambda t: v[t, "truth"] - v[t, "words"])
    line("the person, on top of the crowd's mean", lambda t: v[t, "words"] - v[t, "mean"])


if __name__ == "__main__":
    main()

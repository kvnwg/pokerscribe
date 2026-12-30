"""The fifth plan at the mixed tables of the real file, read once: `python3 read.py FOLDER...` (told_real.sh's packs, unpacked). bb/100, priced, one standard error; the rule: README.md."""
import csv
import glob
import os
import statistics as st
import sys
from collections import defaultdict

KINDS = ("folk", "formula", "amateur", "learned", "gut")
PAIRS = (("F", "T", "the fifth plan brings, told"), ("T", "B", "told and with the door, less our best bot"), ("F", "B", "both, less our best bot"))


def arm(words):
    return words if words == "plain" else ("F" if "plans=file" in words else "T") if "shared=off" in words else "B"


def rows(folders):
    out, strangers = defaultdict(lambda: defaultdict(dict)), defaultdict(int)
    for f in sorted(x for folder in folders for x in glob.glob(os.path.join(folder, "**", "r[23]-told-*.csv"), recursive=True)):
        if f.endswith(".moves.csv"):
            continue
        weak, _, kind, _, stranger = os.path.basename(f)[:-4].split("-")
        with open(f, encoding="utf-8") as text:
            for x in csv.DictReader(text):
                assert int(x["illegal"]) == 0, f
                of = out[weak, kind][int(x["session"])]
                assert arm(x["arm"]) not in of, f"{f}: session {x['session']} twice"
                of[arm(x["arm"])] = (100 * float(x["priced"]) / int(x["hands"]), 100 * int(x["open"]) / int(x["hands"]))
                strangers[stranger] += x["arm"] == "plain"
    return out, strangers


def mean(figs):
    return sum(m for m, _ in figs) / len(figs), sum(e * e for _, e in figs) ** 0.5 / len(figs)


def fig(x):
    return st.mean(x), st.stdev(x) / len(x) ** 0.5


def main(folders):
    all_, strangers = rows(folders)
    print("sessions: " + "; ".join(f"{w[1]} weak {k} {len(all_[w, k])}" for w in ("r2", "r3") for k in KINDS) + "; by stranger: " + ", ".join(f"{k} {n}" for k, n in sorted(strangers.items())))
    if min(len(all_[w, k]) for w in ("r2", "r3") for k in KINDS) < 32:
        sys.exit("NOT WHOLE: under 32 sessions at a table, nothing is read")
    for a, b, name in PAIRS:
        both = []
        print(f"\n| {name} | " + " | ".join(KINDS) + " | together |\n| --- |" + " ---: |" * 6)
        for w, title in (("r2", "two weak ones"), ("r3", "three weak ones")):
            figs = [fig([x[a][0] - x[b][0] for x in all_[w, k].values()]) for k in KINDS]
            both.append(mean(figs))
            print(f"| {title} | " + " | ".join(f"{m:+.2f} ± {e:.2f}" for m, e in figs + [both[-1]]) + " |")
        m, e = mean(both)
        # Two and three weak ones share their people and cards in one evening: the careful error takes them together.
        careful = mean([fig([(all_["r2", k][s][a][0] - all_["r2", k][s][b][0] + all_["r3", k][s][a][0] - all_["r3", k][s][b][0]) / 2 for s in all_["r2", k].keys() & all_["r3", k].keys()]) for k in KINDS])[1]
        e = max(e, careful)
        print(f"\nBoth tables: {m:+.2f} ± {e:.2f} ({m / e:+.1f} errors). Open in " + ", ".join(f"{st.mean(x[c][1] for k in KINDS for x in all_[w, k].values()):.1f}% ({c}, {w[1]} weak)" for w in ("r2", "r3") for c in (a, b)))
        if (a, b) == ("F", "T"):
            print("\n" + ("THE FIFTH PLAN IS NO BURDEN AT MIXED TABLES" if m > -e else "WITHOUT THE FIFTH PLAN: it is behind by more than one error") + (" AND IT IS CLEARLY AHEAD (2.5 errors)" if m > 2.5 * e else ""))


if __name__ == "__main__":
    main(sys.argv[1:])

"""FIVE_NEXT.md, read once: `python3 five_next.py FOLDER...`. Five weak ones of one kind, one standard error by session of 300 hands."""
import csv
import glob
import os
import statistics as st
import sys
from collections import defaultdict

SIZES = {"formula": 64, "amateur": 96, "learned": 144}
FORMS = (("C", "the form with its lock"), ("F", "the same with the fifth plan"))


def arm(words):
    return words if words == "plain" else ("F" if "plans=file" in words else "C") if "shared=off" in words else "B"


def rows(folders):
    out = defaultdict(lambda: defaultdict(dict))
    for f in sorted(x for folder in folders for x in glob.glob(os.path.join(folder, "**", "*.csv"), recursive=True)):
        with open(f, encoding="utf-8") as text:
            for x in csv.DictReader(text):
                of = out[os.path.basename(f).split("-")[0]][int(x["session"])]
                assert arm(x["arm"]) not in of, f"{f}: session {x['session']} twice"
                of[arm(x["arm"])] = (100 * float(x["priced"]) / int(x["hands"]), 100 * int(x["open"]) / int(x["hands"]))
    return out


def less(sessions, form, what):
    d = [x[form][what] - x["B"][what] for x in sessions.values()]
    return st.mean(d), st.stdev(d) / len(d) ** 0.5


def main(folders):
    all_ = rows(folders)
    missing = {k: n - len(all_[k]) for k, n in SIZES.items() if len(all_[k]) < n}
    if missing:
        sys.exit(f"NOT WHOLE, nothing is read: sessions missing {missing}")
    for form, name in FORMS:
        figs = {what: [less(all_[k], form, what) for k in SIZES] for what in (0, 1)}
        mean = {w: (sum(x[0] for x in f) / 3, sum(x[1] ** 2 for x in f) ** 0.5 / 3) for w, f in figs.items()}
        print(f"\n| {name}, less our best bot | " + " | ".join(SIZES) + " | mean of the three |\n| --- |" + " ---: |" * 4)
        for w, title in ((1, "hands of 100 in which it is open"), (0, "bb/100, priced")):
            print(f"| {title} | " + " | ".join(f"{m:+.2f} ± {e:.2f}" for m, e in figs[w] + [mean[w]]) + " |")
        fewer = [f"it may be open in more than 2 hands of 100 fewer at {k}" for k, (m, e) in zip(SIZES, figs[1]) if m - 1.96 * e < -2]
        alarm = [f"2.5 errors behind in chips at {k}" for k, (m, e) in zip([*SIZES, "the mean"], figs[0] + [mean[0]]) if m < -2.5 * e]
        print("\n" + ("IT SITS" if not fewer + alarm else "NO MACHINE STARTS WITH IT: " + "; ".join(fewer + alarm)))


if __name__ == "__main__":
    main(sys.argv[1:])

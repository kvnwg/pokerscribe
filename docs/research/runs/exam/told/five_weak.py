"""FIVE_WEAK.md, read once: `python3 five_weak.py FOLDER`. Five weak ones of one kind, bb/100, priced, by session of 300 hands. `--spread`: only how far one hand is off, no mean."""
import csv
import glob
import os
import statistics as st
import sys
from collections import defaultdict

KINDS = ("formula", "amateur", "learned")
PAIRS = (("T", "B", "typed form less B"), ("D", "B", "with the door less B"), ("D", "T", "the door alone"), ("Tr", "Br", "the same with real draws: typed form less B"), ("Dr", "Br", "with the door less B"),
         ("Dr", "Tr", "the door alone"), ("Br", "B", "only shown: real draws in B"), ("Dr", "B", "only shown: door and real draws less B"))


def arm(words):
    if words == "plain":
        return words
    return ("D" if "door=" in words else "T" if "shared=off" in words else "B") + ("r" if "draws=real" in words else "")


def rows(folder):
    out = defaultdict(lambda: defaultdict(dict))
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        kind = os.path.basename(f).split("-")[0]
        with open(f, encoding="utf-8") as text:
            for x in csv.DictReader(text):
                of = out[kind][int(x["session"])]
                assert arm(x["arm"]) not in of or x["arm"] == "plain", f"{f}: session {x['session']} twice"
                # Chips, and the hands in which the council was open, of 100.
                of[arm(x["arm"])] = (100 * float(x["priced"]) / int(x["hands"]), 100 * int(x["open"]) / int(x["hands"]))
    return out


def fig(sessions, a, b, what=0):
    d = [x[a][what] - x[b][what] for x in sessions.values() if a in x and b in x]
    return (st.mean(d), st.stdev(d) / len(d) ** 0.5, len(d)) if len(d) > 2 else None


def main(args):
    all_ = rows([a for a in args if a != "--spread"][0])
    print("; ".join(f"{k}: {len(all_[k])} sessions" for k in KINDS))
    if "--spread" in args:
        for k in KINDS:
            print(k, "; ".join(f"{a} less {b}: {fig(all_[k], a, b)[1] * fig(all_[k], a, b)[2] ** 0.5 * 300 ** 0.5 / 100:.2f} bb a hand" for a, b, _ in PAIRS if fig(all_[k], a, b)))
        return
    means = {}
    for what, title in ((1, "hands of 100 in which it is open"), (0, "bb/100, priced")):
        print(f"\n| {title} | " + " | ".join(KINDS) + " | mean of the three |\n| --- |" + " ---: |" * 4)
        for a, b, name in PAIRS:
            figs = [fig(all_[k], a, b, what) for k in KINDS]
            if None in figs:
                print(f"| {name} | not whole |")
                continue
            means[a, b, what] = figs + [(sum(x[0] for x in figs) / 3, sum(x[1] ** 2 for x in figs) ** 0.5 / 3, 0)]
            print(f"| {name} | " + " | ".join(f"{m:+.2f} ± {e:.2f}" for m, e, _ in means[a, b, what]) + " |")
    print()
    for r in ("", "r"):
        if (f"D{r}", f"B{r}", 0) not in means:
            continue
        places = KINDS + ("the mean",)
        less = [f"more than 2 hands of 100 fewer than B at {k}" for k, (m, e, _) in zip(KINDS, means[f"D{r}", f"B{r}", 1]) if m - 1.96 * e < -2]
        less += [f"clearly fewer hands than the typed form at {k}" for k, (m, e, _) in zip(KINDS, means[f"D{r}", f"T{r}", 1]) if m < -1.96 * e]
        alarm = [f"2.5 errors behind at {k}" for k, (m, e, _) in zip(places, means[f"D{r}", f"B{r}", 0]) if m < -2.5 * e]
        print(f"{'with' if r else 'without'} real draws: " + ("THE FORM WITH THE DOOR SITS" if not less + alarm else "NO MACHINE STARTS: " + "; ".join(less + alarm)))


if __name__ == "__main__":
    main(sys.argv[1:])

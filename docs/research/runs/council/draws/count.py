"""In how many hands of an evening is the gate open to a cheat who only strikes, by B's notes with `draws=real` and without? `python3 count.py OUT`, the folder of count.sh; the way of ../alone/told_cheat/count.py."""
import csv
import math
import sys
from collections import defaultdict
from statistics import mean, median, stdev


def sure(path):
    by = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by[r["session"]].append(float(r["sure"] or 0))
    return by


def main(out):
    for at in ("small", "second"):
        ways = {way: sure(f"{out}/{at}-{way}/trap-all.csv") for way in ("old", "real")}
        assert ways["old"].keys() == ways["real"].keys()
        for rise in (0.02, 0.04):
            opened = {w: {s: [h for h in range(5, len(v)) if v[h] >= math.log(19) + rise * h] for s, v in by.items()} for w, by in ways.items()}
            share = {w: [len(o) / 300 for o in by.values()] for w, by in opened.items()}
            more = [b - a for a, b in zip(share["old"], share["real"])]
            err = lambda x: stdev(x) / len(x) ** 0.5
            print(f"beside {at}, rise {rise}, {len(more)} evenings: open in {mean(share['old']):.1%} ± {err(share['old']):.1%}, with the word {mean(share['real']):.1%} ± {err(share['real']):.1%}, more {100 * mean(more):+.2f} ± {100 * err(more):.2f} points; "
                  f"first after {median(o[0] if o else 300 for o in opened['old'].values()):.0f} and {median(o[0] if o else 300 for o in opened['real'].values()):.0f} hands")


if __name__ == "__main__":
    main(sys.argv[1])

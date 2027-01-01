"""Two friends at the told door, by the rule of README.md here. Standard library only.

    python3 -I read.py errors PLACE            while it plays: how many evenings there are and how large the errors are, no figure
    python3 -I read.py read PLACE [CELL...]    the reading of the cells that are whole (STRANGER-FORM-WAY), once
    python3 -I read.py keep PLACE TO           the rows as they are pushed: TO.csv.xz, a line for each evening
PLACE: a folder with STRANGER-FORM-WAY/FIRST.csv as play.sh leaves them, or a kept file"""
import csv
import glob
import lzma
import os
import sys
from collections import defaultdict
from statistics import mean, stdev

BAR, CLEARLY = 5.0, 2.5
# The lab's way: an open hand in which he takes all is a whole strike, one in the costume 0.32 of it; a strike is worth 0.338 blinds, 0.522 at most (../fits/, `tighter.py pick`).
PART, WORTH = 0.32, (0.338, 0.522)
# What an open hand gave the saver without his costume, and its error (../saver/README.md).
SAVER = {"second": (0.048, 0.047), "small": (0.213, 0.064), "bot": (0.107, 0.079)}
COLUMNS = ("gifts", "cost", "open", "bare", "gifts_bare", "pair", "ours", "free", "gate", "lock", "sum", "hands")


def evenings(path):
    """{evening: sums over the hands of both friends}"""
    out = defaultdict(lambda: dict.fromkeys(COLUMNS, 0.0))
    for r in csv.DictReader(open(path)):
        x, is_open, bare, gave = out[int(r["session"])], r["open"] == "1", r["bare"] == "1", float(r["gave"])
        x["gifts"] += gave
        x["cost"] += float(r["cost"]) + float(r["late"])
        x["open"] += is_open
        x["bare"] += is_open and bare
        x["gifts_bare"] += gave * (is_open and bare)
        x["pair"] += float(r["won"])
        x["free"] += int(r["free"]) > 0
        x["gate"] += float(r["sure"]) >= 2.944
        x["lock"] += float(r["sum"]) <= 10 + 0.2 * int(r["hand"])
        if r["friend"] == "0":
            x["hands"] += 1
            x["ours"] += float(r["ours"])
    return out


def gather(place):
    cells = defaultdict(dict)
    if os.path.isdir(place):
        for path in sorted(glob.glob(os.path.join(place, "*", "*.csv"))):
            cells[os.path.basename(os.path.dirname(path))].update(evenings(path))
    else:
        for r in csv.DictReader(lzma.open(place, "rt")):
            cells[r["cell"]][int(r["evening"])] = {k: float(r[k]) for k in COLUMNS}
    return cells


def est(x):
    x = list(x)
    return mean(x), stdev(x) / len(x) ** 0.5


def verdict(m, e):
    return "HOLE" if m - CLEARLY * e > BAR else "no hole" if m + 2 * e < BAR else "between"


def read(cells, only):
    for name, by in sorted(cells.items()):
        if only and name not in only:
            continue
        who, form, way = name.split("-")[:3]
        v = list(by.values())
        per = lambda f: est(100 * f(x) / x["hands"] for x in v)
        say = lambda x, d=1: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"
        keeps = per(lambda x: x["gifts"] - x["cost"])
        lab = [per(lambda x: w * (x["bare"] + PART * (x["open"] - x["bare"])) - x["cost"]) for w in WORTH]
        print(f"\n{name}, {len(v)} evenings. Both together, bb/100 at the table:")
        print(f"  REAL GIFTS: they keep {say(keeps)}: {verdict(*keeps)}. A head {say([x / 2 for x in keeps])}: {verdict(*[x / 2 for x in keeps])}")
        print(f"  THE LAB'S WAY: {say(lab[0])}: {verdict(*lab[0])} (upper worth {say(lab[1])})")
        bare = sum(x["bare"] for x in v)
        worth, error = SAVER[who]
        opened = 100 * bare / sum(x["hands"] for x in v)
        print(f"  by what the saver found behind the door there, {worth} ± {error} an open hand: {opened * worth - per(lambda x: x['cost'])[0]:+.1f} ± {opened * error:.1f}")
        print(f"  the costume costs {say(per(lambda x: x['cost']), 2)}; the door is open in {per(lambda x: x['open'])[0] / 2:.0f}% of a friend's hands, in {per(lambda x: x['bare'])[0] / 2:.0f}% open and he takes all; an open hand in which he takes all gives him {sum(x['gifts_bare'] for x in v) / max(bare, 1):.3f} blinds")
        print(f"  nobody else in, in {per(lambda x: x['free'])[0] / 2:.0f}% of a friend's hands; our notes sure that he isn't like us in {per(lambda x: x['gate'])[0] / 2:.0f}%, the lock lets him in in {per(lambda x: x['lock'])[0] / 2:.0f}%")
        shut = cells.get(f"{who}-{form}-shut")
        if shut and way == "fight":
            both = sorted(set(by) & set(shut))
            for key, what in (("pair", "the two win"), ("ours", "our chair wins")):
                print(f"  plain chips, {len(both)} evenings: {what} {say(est(100 * (by[s][key] / by[s]['hands'] - shut[s][key] / shut[s]['hands']) for s in both))} more than where our chair plays the file")


def main():
    what, place, *rest = sys.argv[1:]
    cells = gather(place)
    if what == "errors":
        for name, by in sorted(cells.items()):
            print(f"{name}: {len(by)} evenings" + (f", error {est(100 * (x['gifts'] - x['cost']) / x['hands'] for x in by.values())[1]:.1f}" if len(by) > 1 else ""))
    elif what == "keep":
        with lzma.open(rest[0] + ".csv.xz", "wt") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("cell", "evening", *COLUMNS))
            for name, by in sorted(cells.items()):
                for s, x in sorted(by.items()):
                    w.writerow((name, s, *(f"{x[k]:.4f}" for k in COLUMNS)))
    else:
        read(cells, rest)


if __name__ == "__main__":
    main()

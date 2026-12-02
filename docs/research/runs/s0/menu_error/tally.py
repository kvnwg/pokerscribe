"""The bots' actions before the turn against the blueprint's menu, binned by size.

Reads the tallies `bank harvest --tally` writes (one JSON a lineup: for each kind and size of
bot action, how many, how many off the menu, how many where the abstract game had stopped
following the hand, and the summed distance of the off-menu raises to the nearest menu raise)
and prints a Markdown table by street, kind and size bin. Bins are coarse on purpose: the
random bot's sizes are uniform, so they include sizes the out-of-distribution set keeps for
reports (ROADMAP 2.6), which must not be singled out.

    python docs/research/runs/s0/menu_error/tally.py M1.tally.json M2.tally.json ...
"""

import json
import re
import sys
from collections import defaultdict

PREFLOP_OPEN = [(0, 2.25, "open to 2bb or less"), (2.25, 3.25, "open to 2.5 to 3bb"),
                (3.25, 4.25, "open to 3.5 to 4bb"), (4.25, 99, "open to 4.5bb or more")]
PREFLOP_RAISE = [(0, 1.875, "re-raise under 2x"), (1.875, 2.875, "re-raise 2 to 2.75x"),
                 (2.875, 3.875, "re-raise 3 to 3.75x"), (3.875, 99, "re-raise 4x or more")]
FLOP = [(0, 0.225, "under 0.25"), (0.225, 0.425, "0.25 to 0.4"), (0.425, 0.625, "0.45 to 0.6"),
        (0.625, 0.875, "0.65 to 0.85"), (0.875, 1.275, "0.9 to 1.25"), (1.275, 99, "over 1.25")]


def bin_of(label):
    street, rest = label.split(" ", 1)
    if rest == "limp":
        return "preflop", "limp"
    if rest.endswith("all-in"):
        return street, rest
    if street == "preflop":
        m = re.match(r"open ([\d.]+)bb", rest)
        if m:
            x = float(m.group(1))
            return street, next(n for lo, hi, n in PREFLOP_OPEN if lo <= x < hi)
        x = float(re.match(r"raise ([\d.]+)x", rest).group(1))
        return street, next(n for lo, hi, n in PREFLOP_RAISE if lo <= x < hi)
    kind, x = rest.split(" ")
    x = float(x)
    return street, f"{kind} " + next(n for lo, hi, n in FLOP if lo <= x < hi)


def main(paths):
    total = defaultdict(lambda: [0, 0, 0, 0.0])
    for p in paths:
        for label, t in json.load(open(p)).items():
            a = total[bin_of(label)]
            a[0] += t["count"]
            a[1] += t["off"]
            a[2] += t["untracked"]
            a[3] += t["distance"]
    n = sum(a[0] for a in total.values())
    print("| Street | Bot action | Share of actions | Off the menu | Untracked | Mean distance to the menu |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for street in ["preflop", "flop"]:
        rows = [(k, a) for k, a in total.items() if k[0] == street]
        rows.sort(key=lambda kv: -kv[1][0])
        for (s, name), (count, off, untracked, dist) in rows:
            unit = {"preflop": "bb" if "open" in name else "x"}.get(s, " pots")
            mean = f"{dist / off:.2f}{unit}" if off and "all-in" not in name and name != "limp" else ""
            print(f"| {s} | {name} | {100 * count / n:.1f}% | {100 * off / count:.0f}% "
                  f"| {100 * untracked / count:.0f}% | {mean} |")
    off = sum(a[1] for a in total.values())
    un = sum(a[2] for a in total.values())
    print(f"\n{n} bot actions; {100 * off / n:.1f}% off the menu, {100 * un / n:.1f}% untracked")


if __name__ == "__main__":
    main(sys.argv[1:])

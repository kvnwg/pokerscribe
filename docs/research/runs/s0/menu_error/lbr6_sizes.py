"""LBR6-wide-T's local decisions by street and bet taken, from an `lbr6` report (`--out`).

For each bet, the decisions that took it and what it added over the best of fcpa's options
(fold, check or call, pot, all in) at the same decision by LBR6's own local values, in bb/100
of the match and in big blinds a decision. A local estimate: LBR6 values a bet as if the
opponents' answers ended its interest in the hand (check or call afterwards).

    python docs/research/runs/s0/menu_error/lbr6_sizes.py report.json
"""

import json
import sys


def main(path):
    r = json.load(open(path))
    hands = r["hands"]
    by_size = r["stats"]["by_size"]
    bb = 100.0
    total = sum(g["over_fcpa"] for g in by_size.values())
    print("| Street, bet | Decisions | Over fcpa, bb/100 | Over fcpa, bb a decision |")
    print("| --- | ---: | ---: | ---: |")
    for label, g in sorted(by_size.items(), key=lambda kv: -kv[1]["over_fcpa"]):
        if g["over_fcpa"] <= 0:
            continue
        print(f"| {label} | {g['count']:,} | {g['over_fcpa'] / bb / hands * 100:.1f} "
              f"| {g['over_fcpa'] / bb / g['count']:.2f} |")
    print(f"\n{hands:,} hands; over fcpa in all {total / bb / hands * 100:.1f} bb/100")


if __name__ == "__main__":
    main(sys.argv[1])

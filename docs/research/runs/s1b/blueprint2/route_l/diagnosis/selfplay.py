"""PREREG section 4.4: the strategies themselves, from the self-play counts.

Reads results/self/{arm}_{seed}-{n}M.json (examples/preflop_lines, 50,000 deals on 1,316,049,
each file at all six seats against itself) and prints, for every file: by position, how often
the seat limps or open-raises first in (the small blind's complete is a limp), and limps or
raises behind a limper; the share of hands by preflop line; the share of hands that see a flop
with three or more players, overall and inside each line. Reported, no rule.

    python3 selfplay.py [--dir DIR] [--json OUT]
"""

import argparse
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SELF = os.path.join(HERE, "results", "self")
POSITIONS = ["UTG", "HJ", "CO", "BTN", "SB", "BB"]
LINES = ["no-flop", "sb-limped", "limped", "limp-raised", "raised"]
NAME = re.compile(r"^([SME])_(\d)-(\d+)M\.json$")


def pct(x):
    return "    -" if x is None else f"{100 * x:5.1f}"


def summarize(report):
    pos = {p["position"]: p for p in report["by_position"]}
    lines = {l["line"]: l for l in report["lines"]}
    return {
        "hands": report["hands"],
        "illegal": report["illegal"],
        "flop_share": report["flops"] / report["hands"],
        "three_or_more_share_of_hands": report["three_or_more_share_of_hands"],
        "three_or_more_share_of_flops": report["three_or_more_share_of_flops"],
        "positions": {
            p: {
                "first_in_limp": pos[p]["first_in"]["limp_rate"],
                "first_in_raise": pos[p]["first_in"]["raise_rate"],
                "first_in_chances": pos[p]["first_in"]["chances"],
                "behind_limp": pos[p]["behind_limpers"]["limp_rate"],
                "behind_raise": pos[p]["behind_limpers"]["raise_rate"],
                "behind_chances": pos[p]["behind_limpers"]["chances"],
                "limps_per_hand": pos[p]["limps_per_hand"],
            }
            for p in POSITIONS
        },
        "lines": {
            l: {
                "share": lines[l]["share"],
                "three_or_more_share_of_hands": lines[l]["three_or_more"] / report["hands"],
                "three_or_more_share_of_line": lines[l]["three_or_more_share_of_line"],
            }
            for l in LINES
        },
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", default=SELF, help="the self-play reports (default results/self)")
    ap.add_argument("--json", help="also write the figures here")
    args = ap.parse_args()

    files = {}
    for path in sorted(glob.glob(os.path.join(args.dir, "*.json"))):
        m = NAME.match(os.path.basename(path))
        if m:
            with open(path) as f:
                files[os.path.basename(path)[:-5]] = summarize(json.load(f))
    if not files:
        raise SystemExit(f"no self-play reports in {args.dir}")
    order = sorted(files, key=lambda n: (int(n.split("-")[1][:-1]), n[2], "SME".index(n[0])))

    print("Self-play counts (50,000 deals, every seat the same file), percentages")
    print()
    print("Hands by line, and hands that see a flop with 3+ players (overall, then inside each line)")
    head = "file      " + " ".join(f"{l:>11}" for l in LINES) + "   3+/hands  3+/flops"
    print(head)
    for n in order:
        s = files[n]
        row = " ".join(f"{pct(s['lines'][l]['share']):>11}" for l in LINES)
        print(f"{n:<10}{row}   {pct(s['three_or_more_share_of_hands']):>8}  "
              f"{pct(s['three_or_more_share_of_flops']):>8}")
    print()
    print("3+ flops by line, as a share of all hands")
    print("file      " + " ".join(f"{l:>11}" for l in LINES))
    for n in order:
        s = files[n]
        print(f"{n:<10}" + " ".join(
            f"{pct(s['lines'][l]['three_or_more_share_of_hands']):>11}" for l in LINES))
    print()
    print("First in (everyone before folded; the small blind's complete is a limp): limp / open-raise")
    print("file      " + " ".join(f"{p:>12}" for p in POSITIONS))
    for n in order:
        s = files[n]["positions"]
        cells = [f"{pct(s[p]['first_in_limp'])}/{pct(s[p]['first_in_raise'])}" for p in POSITIONS]
        print(f"{n:<10}" + " ".join(f"{c:>12}" for c in cells))
    print()
    print("Behind one or more limpers (no raise yet): limp / raise (the big blind's check is "
          "neither)")
    print("file      " + " ".join(f"{p:>12}" for p in POSITIONS))
    for n in order:
        s = files[n]["positions"]
        cells = [f"{pct(s[p]['behind_limp'])}/{pct(s[p]['behind_raise'])}" for p in POSITIONS]
        print(f"{n:<10}" + " ".join(f"{c:>12}" for c in cells))
    bad = [n for n in order if files[n]["illegal"]]
    print()
    print("illegal actions: " + (", ".join(bad) if bad else "none"))

    if args.json:
        with open(args.json, "w") as f:
            json.dump(files, f, indent=1, sort_keys=True)
            f.write("\n")


if __name__ == "__main__":
    main()

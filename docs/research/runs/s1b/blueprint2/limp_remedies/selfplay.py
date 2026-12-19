"""PREREG section 4.4: the restricted arms' strategies, from the self-play counts.

Reads the 64M self-play reports (examples/preflop_lines, 50,000 deals on 1,316,049, each file at
all six seats against itself): S, M and E from the diagnosis (route_l/diagnosis/results/self),
F, L2 and L1 from this folder (results/self). Prints the same tables as the diagnosis's
selfplay.py, which supplies `summarize`. Reported, no rule.

    python3 selfplay.py [--json OUT]
"""

import argparse
import importlib.util
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "..", "route_l", "diagnosis")
DIRS = [os.path.join(DIAG, "results", "self"), os.path.join(HERE, "results", "self")]
ARMS = ["S", "M", "E", "F", "L2", "L1"]
NAME = re.compile(r"^(S|M|E|F|L2|L1)_(\d)-64M\.json$")

spec = importlib.util.spec_from_file_location("diag_selfplay", os.path.join(DIAG, "selfplay.py"))
diag = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diag)
LINES, POSITIONS, pct = diag.LINES, diag.POSITIONS, diag.pct


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", help="also write the figures here")
    args = ap.parse_args()

    files = {}
    for d in DIRS:
        for name in sorted(os.listdir(d)):
            m = NAME.match(name)
            if m:
                with open(os.path.join(d, name)) as f:
                    files[name[:-5]] = diag.summarize(json.load(f))
    if not files:
        raise SystemExit("no 64M self-play reports")
    order = sorted(files, key=lambda n: (n.split("_")[1], ARMS.index(n.split("_")[0])))

    print("Self-play counts at 64M (50,000 deals, every seat the same file), percentages")
    print()
    print("Hands by line, and hands that see a flop with 3+ players (overall, then of flops)")
    print("file        " + " ".join(f"{l:>11}" for l in LINES) + "   3+/hands  3+/flops")
    for n in order:
        s = files[n]
        row = " ".join(f"{pct(s['lines'][l]['share']):>11}" for l in LINES)
        print(f"{n:<12}{row}   {pct(s['three_or_more_share_of_hands']):>8}  "
              f"{pct(s['three_or_more_share_of_flops']):>8}")
    print()
    print("3+ flops by line, as a share of all hands")
    print("file        " + " ".join(f"{l:>11}" for l in LINES))
    for n in order:
        s = files[n]
        print(f"{n:<12}" + " ".join(
            f"{pct(s['lines'][l]['three_or_more_share_of_hands']):>11}" for l in LINES))
    print()
    print("First in (everyone before folded; the small blind's complete is a limp): limp / open-raise")
    print("file        " + " ".join(f"{p:>12}" for p in POSITIONS))
    for n in order:
        s = files[n]["positions"]
        cells = [f"{pct(s[p]['first_in_limp'])}/{pct(s[p]['first_in_raise'])}" for p in POSITIONS]
        print(f"{n:<12}" + " ".join(f"{c:>12}" for c in cells))
    print()
    print("Behind one or more limpers (no raise yet): limp / raise (the big blind's check is "
          "neither)")
    print("file        " + " ".join(f"{p:>12}" for p in POSITIONS))
    for n in order:
        s = files[n]["positions"]
        cells = [f"{pct(s[p]['behind_limp'])}/{pct(s[p]['behind_raise'])}" for p in POSITIONS]
        print(f"{n:<12}" + " ".join(f"{c:>12}" for c in cells))
    bad = [n for n in order if files[n]["illegal"]]
    print()
    print("illegal actions: " + (", ".join(bad) if bad else "none"))

    if args.json:
        with open(args.json, "w") as f:
            json.dump(files, f, indent=1, sort_keys=True)
            f.write("\n")


if __name__ == "__main__":
    main()

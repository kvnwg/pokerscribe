#!/usr/bin/env python3
"""The cheat's early look (README.md): early.py FOLDER reads what early.sh played. Blinds a hand, one standard error by deal of six hands. Standard library only."""
import csv
import glob
import math
import os
import re
import sys

WHO, LIMIT, ERRORS = ("trap-all", "trap6", "fcpa6"), 0.02, 3.0


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def five(folder):
    """{attacker: {deal: blinds a hand}} at five plain files and at five coins."""
    out = {"plain": {a: {} for a in WHO}, "coin": {a: {} for a in WHO}}
    for path in glob.glob(os.path.join(folder, "*.csv")):
        if found := re.fullmatch(r"(plain|coin)_(%s)_\d+(_\d+_\d+)?\.csv" % "|".join(WHO), os.path.basename(path)):
            with open(path) as f:
                out[found[1]][found[2]].update({int(r["deal"]): float(r["all_in_equity"]) / 600 for r in csv.DictReader(f)})
    return out


def one(folder):
    """The same for one of ours among four strangers."""
    out = {"plain": {a: {} for a in WHO}, "coin": {a: {} for a in WHO}}
    for path in glob.glob(os.path.join(folder, "lone-*-*.csv")):
        with open(path) as f:
            for r in csv.DictReader(f):
                out["plain"][r["attacker"]][int(r["deal"])] = float(r["with_file"]) / 6
                if "with_council" in r:
                    out["coin"][r["attacker"]][int(r["deal"])] = float(r["with_council"]) / 6
    return out


def worth(got):
    """{attacker: (more from the coin, behind the best at the plain file, the worth), each with its error}, and who is the best."""
    best = max(WHO, key=lambda a: mean(got["plain"][a].values())[0])
    out = {}
    for a in WHO:
        plain = got["plain"][a]
        more = mean([x - plain[k] for k, x in got["coin"][a].items()])
        behind = (0.0, 0.0) if a == best else mean([got["plain"][best][k] - x for k, x in plain.items()])
        out[a] = more, behind, (more[0] - behind[0], math.hypot(more[1], behind[1]))
    return out, best


def main(folder):
    failed = []
    show = lambda fig: "{:+.3f} ± {:.3f}".format(*fig)
    for name, got in (("Five of ours", five(folder)), ("One of ours among four strangers", one(folder))):
        said, best = worth(got)
        print(f"**{name}:** {len(got['coin'][best])} deals of six hands with the coin, {len(got['plain'][best])} with our plain file; `{best}` is the best there ({show(mean(got['plain'][best].values()))}).\n")
        print("| Attacker | He wins more from the coin | He is behind the best at the plain file | The worth of his strike |\n| --- | ---: | ---: | ---: |")
        for a, (more, behind, w) in said.items():
            print(f"| `{a}` | {show(more)} | {show(behind) if a != best else 'the best'} | **{show(w)}** |")
            if w[0] - ERRORS * w[1] > LIMIT:
                failed.append(f"{a} at {name.lower()}")
        print()
    print(f"**{'FAILED: ' + ', '.join(failed) if failed else 'Nothing shown: none of the six is above the limit by three errors'}.**")
    return failed


if __name__ == "__main__":
    if not os.path.exists(os.path.join(sys.argv[1], "end")):
        sys.exit("Not whole, so nothing is read")
    main(sys.argv[1])

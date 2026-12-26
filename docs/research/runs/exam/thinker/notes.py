"""Rules 14 and 14b in README.md: what the council's notes lose when small pots are looked at less often. Standard library only.

    python3 notes.py FOLDER [180]        # how many table numbers a row has: 40 (rule 14), 180 (rule 14b). FOLDER/formula-0.jsonl (every hand looked at), FOLDER/formula-20.jsonl (--whole-from 20), and the same for amateur and learned
"""
import json
import math
import os
import sys


def rows(path):
    with open(path, encoding="utf-8") as f:
        return {r["number"]: r for r in map(json.loads, f)}


def fig(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def main(folder, count=40):
    adds = lambda r: (r["arms"][1]["ways"][1] - r["arms"][0]["ways"][1]) / r["hands"]      # cut minus council, the bot's own hand averaged. A chip a hand is one bb/100
    gaps = []
    print("| Table | Hands | `cut` minus council, every hand looked at | Small pots less often | Apart | Errors |\n| --- | --- | --- | --- | --- | --- |")
    for t in ("formula", "amateur", "learned"):
        whole, some = (rows(os.path.join(folder, f"{t}-{w}.jsonl")) for w in (0, 20))
        if sorted(whole) != list(range(count)) or sorted(some) != list(range(count)):
            sys.exit(f"{t}: {len(whole)} and {len(some)} of {count} numbers are here. Not read")
        if any(a["odd"] for r in [*whole.values(), *some.values()] for a in r["arms"]):
            sys.exit(f"{t}: a bot said something else about its hand than it played")
        a, b, d = fig([adds(whole[n]) for n in range(count)]), fig([adds(some[n]) for n in range(count)]), fig([adds(some[n]) - adds(whole[n]) for n in range(count)])
        gaps.append(d)
        print(f"| `{t}` | {sum(r['hands'] for r in whole.values()):,} | {a[0]:+.2f} ± {a[1]:.2f} | {b[0]:+.2f} ± {b[1]:.2f} | {d[0]:+.2f} ± {d[1]:.2f} | {abs(d[0]) / d[1]:.1f} |")
    m, e = sum(d[0] for d in gaps) / 3, math.sqrt(sum(d[1] ** 2 for d in gaps)) / 3
    print(f"\nOver the three together: {m:+.2f} ± {e:.2f} apart. The gap plus 2 errors is {abs(m) + 2 * e:.2f}, asked is below 0.5")
    print("At each table less than 3 errors apart:", "yes" if all(abs(d[0]) < 3 * d[1] for d in gaps) else "NO")


if __name__ == "__main__":
    main(sys.argv[1], *map(int, sys.argv[2:]))

#!/usr/bin/env python3
"""The look of part 10 of README.md: what the mend costs under the council, by the size of the raise that it answers.

    python3 read_sizes.py SIZES_FOLDER [PART8_COUNCIL_FOLDER]

SIZES_FOLDER has sizes.sh's rows. With part 8's rows it first checks that these are the same hands: every total of every table the same. bb/100 of all hands, patched less plain,
one table one number, one error. A class goes by the biggest raise of another seat before the flop, in times our largest size there; what is decided after the flop counts to it too."""

import json
import math
import sys
from pathlib import Path

SIZES = ["under 1.6, or no raise", "1.6 to 2", "2 to 2.4", "2.4 to 3", "3 to 4", "4 and more"]
SAME = ("chips", "decisions", "forks", "noise", "odd", "streets", "ways")


def rows(path):
    return {r["number"]: r for r in map(json.loads, open(path))}


def mean(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs))


def main():
    folder, old = Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None
    out = {}
    for path in sorted(folder.glob("*.jsonl")):
        kind, new = path.stem, rows(path)
        if old:
            was = rows(old / path.name)
            off = [n for n, r in new.items() if n in was and any(a[k] != b[k] for a, b in zip(r["arms"], was[n]["arms"]) for k in SAME)]
            print(f"{kind}: {len(new)} tables, {len(set(new) & set(was))} of part 8's {len(was)}, {len(off)} not the same")
        tables = list(new.values())

        def cost(classes, arms=(0, 1)):  # bb/100 of all hands, by table
            return [sum(r["arms"][1]["sizes"][c][2] - r["arms"][0]["sizes"][c][2] for c in classes) / r["hands"] for r in tables]

        def count(classes, arm=1):
            return sum(r["arms"][arm]["sizes"][c][0] for r in tables for c in classes)

        hands = sum(r["hands"] for r in tables)
        whole, se = mean(cost(range(24)))
        print(f"  all: {whole:+.2f} ± {se:.2f} bb/100 over {hands:,} hands")
        print(f"  {'raise, in times ours':24}{'decisions before':>17}{'per 1,000 hands':>16}{'bb/100':>16}{'before the flop':>17}{'after it':>16}{'share':>7}")
        out[kind] = {"all": whole}
        for again, name in ((0, "first raises"), (1, "re-raises"), (None, "both")):
            print(f"  {name}")
            for size, label in enumerate(SIZES):
                before = [6 * a + size for a in ((0, 1) if again is None else (again,))]
                if again == 1 and size == 0:
                    continue
                after = [12 + c for c in before]
                (m, e), (x, f), (y, g) = mean(cost(before + after)), mean(cost(before)), mean(cost(after))
                n = count(before)
                print(f"    {label:22}{n:17,}{1000 * n / hands:16.1f}{m:+9.2f} ± {e:.2f}{x:+10.2f} ± {f:.2f}{y:+9.2f} ± {g:.2f}{m / whole:7.0%}")
                out[kind][name, size] = (m, e)
    if len(out) == 3:
        print("mean of the three kinds:")
        whole = sum(k["all"] for k in out.values()) / 3
        for name in ("first raises", "re-raises", "both"):
            for size in range(1 if name == "re-raises" else 0, 6):
                m, e = sum(k[name, size][0] for k in out.values()) / 3, math.sqrt(sum(k[name, size][1] ** 2 for k in out.values())) / 3
                print(f"  {name}, {SIZES[size]}: {m:+.2f} ± {e:.2f}, {m / whole:.0%} of {whole:+.2f}")


main()

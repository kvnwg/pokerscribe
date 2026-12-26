"""What fcpa6 wins from the lab's files, by rule 5 of README.md: ``python3 -I attack.py FOLDER`` (attack.sh's folder). A6, in bb/100, differences deal by deal."""
import csv
import glob
import math
import os
import sys

SEEDS, LINE = (1, 2), 2.0       # the owner's line for a price, bb/100
WENT_ON = (("quarter", "27"), ("lowered", "27"))


def rows(path: str) -> dict:
    with open(path) as f:
        return {int(r["deal"]): float(r["a6"]) / int(r["hands"]) for r in csv.DictReader(f)}       # 100 chips a big blind, so chips a hand are bb/100


def mean(v: list) -> tuple:
    m = math.fsum(v) / len(v)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def together(files: list) -> dict:
    return {k: math.fsum(f[k] for f in files) / len(files) for k in files[0] if all(k in f for f in files)}


def more(a: dict, b: dict) -> tuple:
    return mean([a[k] - b[k] for k in a if k in b])


def show(x: tuple) -> str:
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def verdict(x: tuple) -> str:
    if x[0] > 2.5 * x[1]:
        return "A PRICE: to the owner with its size"
    return "no price" if x[0] + 2.5 * x[1] < LINE else f"NOT KNOWN: it could be more than {LINE:g}"


def main(folder: str) -> None:
    got = {}
    for path in glob.glob(os.path.join(folder, "attack", "*.csv")):
        way, seed, m = os.path.basename(path)[:-4].rsplit("-", 2)
        got[way, int(seed), m] = rows(path)
    print("| File | Million rounds | Training 1 | Training 2 |\n| --- | --- | --- | --- |")
    for way, m in sorted({(w, m) for w, _, m in got}, key=lambda x: (float(x[1]), x[0])):
        print(f"| `{way}` | {m} | " + " | ".join(show(mean(list(got[way, s, m].values()))) if (way, s, m) in got else "" for s in SEEDS) + " |")

    def beside(what: str, a: tuple, b: tuple) -> None:
        if not all((w, s, m) in got for w, m in a + b for s in SEEDS):
            print(f"{what}: not everything is played yet")
            return
        x = more(*(together([got[w, s, m] for w, m in side for s in SEEDS]) for side in (a, b)))
        each = [show(more(*(together([got[w, s, m] for w, m in side]) for side in (a, b)))) for s in SEEDS]
        print(f"{what}: {show(x)} (z {x[0] / x[1]:+.1f}; by training {', '.join(each)}). {verdict(x)}")
    print("\nWhat fcpa6 wins more:")
    planned, short, hour = (("planned", "27"),), (("short", "9"),), (("quarter", "13.5"),)
    beside("A. from files that went on than from one planned that long", WENT_ON, planned)
    for w in WENT_ON:
        beside(f"   `{w[0]}` alone", (w,), planned)
    beside("B. from files that went on than from the file before", WENT_ON, short)
    beside("C. one hour after going on than from the file before", hour, short)
    beside("   for scale: from one planned that long than from the file before", planned, short)


if __name__ == "__main__":
    main(sys.argv[1])

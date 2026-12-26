"""The lab's answer by README.md's rule: ``python3 -I read.py FOLDER`` (lab.sh's), and by attack.sh's files if they are there. bb/100, differences deal by deal, ± the error of the deals."""
import array
import csv
import glob
import math
import os
import sys

HANDS, LENGTHS, SEEDS, LIMIT, SURE = ("0.005", "0.02"), (250000, 1250000, 6250000), (1, 2), 0.4, 2.5


def deals(folder: str, name: str, seat: int) -> dict:
    """Seat 0: the file alone among two strangers. Seat 1: a stranger alone among two of it."""
    out = {}
    for path in glob.glob(os.path.join(folder, "match", f"{name}-strategy-*.f32")):
        start, x = int(path.rsplit("-", 1)[1][:-4]), array.array("f")
        with open(path, "rb") as f:
            x.frombytes(f.read())
        out.update({start + i: 100 * x[2 * i + seat] for i in range(len(x) // 2)})
    return out


def mean(v: list) -> tuple:
    m = math.fsum(v) / len(v)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def less(a: dict, b: dict) -> dict:
    assert a.keys() == b.keys(), "not the same deals"
    return {k: a[k] - b[k] for k in a}


def together(files: list) -> dict:
    return {k: math.fsum(f[k] for f in files) / len(files) for k in files[0]}


def show(x: tuple) -> str:
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def main(folder: str) -> None:
    price = {}
    for seat, say in enumerate(("The file alone among two strangers", "A stranger alone among two of it")):
        print(f"\n| {say}: with the hand minus without | " + " | ".join(f"{n / 1e6:g} million rounds" for n in LENGTHS) + " |\n| --- |" + " --- |" * len(LENGTHS))
        got = {(e, s, n): deals(folder, f"e{e}-{s}-{n}", seat) for e in ("0",) + HANDS for s in SEEDS for n in LENGTHS}
        for e in HANDS:
            row = []
            for n in LENGTHS:
                each = [less(got[e, s, n], got["0", s, n]) for s in SEEDS]
                price[seat, e, n] = together(each)
                row.append(f"**{show(mean(list(price[seat, e, n].values())))}** ({', '.join(f'{mean(list(x.values()))[0]:+.2f}' for x in each)})")
            print(f"| {e} | " + " | ".join(row) + " |")
        print("| Without it, outright | " + " | ".join(show(mean(list(together([got["0", s, n] for s in SEEDS]).values()))) for n in LENGTHS) + " |")
    print()
    for e in HANDS:
        x = mean(list(less(price[0, e, LENGTHS[-1]], price[0, e, LENGTHS[0]]).values()))
        print(f"{e}: from the shortest to the longest training the price changes by {show(x)}: {'IT GROWS' if x[0] < -SURE * x[1] else 'it does not grow'}")
    a, b = (mean(list(price[seat, HANDS[0], LENGTHS[-1]].values())) for seat in (0, 1))
    print(f"0.005 alone: {'CLOSED' if a[0] - SURE * a[1] > -LIMIT else 'ASK BEFORE THE LAUNCH'}. A stranger among two of it: {'fine' if b[0] + SURE * b[1] < LIMIT else 'ASK BEFORE THE LAUNCH'}")
    six = {}
    for path in glob.glob(os.path.join(folder, "attack", "*.csv")):
        with open(path) as f:
            six[os.path.basename(path)[:-4]] = {int(r["deal"]): float(r["a6"]) / int(r["hands"]) for r in csv.DictReader(f)}
    if len(six) == 4:
        each = [less(six[f"e0.005-{s}"], six[f"e0-{s}"]) for s in SEEDS]
        x = mean(list(together(each).values()))
        print(f"fcpa6 wins more from 0.005: {show(x)} ({', '.join(show(mean(list(y.values()))) for y in each)}): "
              + ("A PRICE" if x[0] > SURE * x[1] else "no price" if x[0] + SURE * x[1] < 2 else "NOT KNOWN"))
        print("fcpa6 wins outright: " + ", ".join(f"{k} {show(mean(list(v.values())))}" for k, v in sorted(six.items())))


if __name__ == "__main__":
    main(sys.argv[1])

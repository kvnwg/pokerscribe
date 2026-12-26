"""The lab's answers by README.md's rule: ``python3 -I read.py FOLDER`` (lab.sh's and read.sh's folder). A file's edge is half its result alone among two
strangers less half a stranger's alone among two of it, in bb/100. All files play the same deals, so differences are taken deal by deal."""
import array
import glob
import math
import os
import sys

WAYS, SEEDS, LAST, FIRST = ("planned", "same", "quarter", "kept", "lowered"), (1, 2), "27", "9"


def deals(folder: str, name: str) -> dict:
    out = {}
    for path in glob.glob(os.path.join(folder, "match", f"{name}-file-*.f32")):
        start, x = int(path.rsplit("-", 1)[1][:-4]), array.array("f")
        with open(path, "rb") as f:
            x.frombytes(f.read())
        out.update({start + i: 50 * (x[2 * i] - x[2 * i + 1]) for i in range(len(x) // 2)})
    return out


def mean(v: list) -> tuple:
    m = math.fsum(v) / len(v)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def less(a: dict, b: dict) -> dict:
    return {k: a[k] - b[k] for k in a if k in b}


def both(got: dict, way: str, m: str) -> dict:
    """The mean of the two trainings, deal by deal."""
    a, b = (got[way, s, m] for s in SEEDS)
    return {k: (a[k] + b[k]) / 2 for k in a if k in b}


def show(x: tuple) -> str:
    return f"{x[0]:+.3f} ± {x[1]:.3f}"


def main(folder: str) -> None:
    got = {}
    for path in glob.glob(os.path.join(folder, "match", "*.done")):
        way, seed, m = os.path.basename(path)[:-5].rsplit("-", 2)
        got[way, int(seed), m] = deals(folder, f"{way}-{seed}-{m}")
    print("| Way | Million rounds | Training 1 | Training 2 | Both |\n| --- | --- | --- | --- | --- |")
    for way, m in sorted({(w, m) for w, _, m in got}, key=lambda x: (x[0], float(x[1]))):
        row = [show(mean(list(got[way, s, m].values()))) if (way, s, m) in got else "" for s in SEEDS]
        print(f"| `{way}` | {m} | {row[0]} | {row[1]} | {show(mean(list(both(got, way, m).values()))) if all(row) else ''} |")
    need = [(w, LAST) for w in WAYS] + [("quarter", "13.5"), ("short", FIRST), ("low", FIRST)]
    if not all((w, s, m) in got for w, m in need for s in SEEDS):
        print("\nNot everything that the rule needs is played yet.")
        return
    d = mean(list(less(both(got, "quarter", LAST), both(got, "quarter", "13.5")).values()))
    print(f"\nD, the last doubling: {show(d)}. A quarter of it: {d[0] / 4:.3f}")

    def beside(a: str, b: str, m: str = LAST) -> tuple:
        each = [mean(list(less(got[a, s, m], got[b, s, m]).values())) for s in SEEDS]
        x = mean(list(less(both(got, a, m), both(got, b, m)).values()))
        print(f"{a} less {b}: {show(x)} (z {x[0] / x[1]:+.1f}); by training {show(each[0])}, {show(each[1])}")
        return x
    for n, other in ((1, "same"), (2, "planned")):
        x = beside("quarter", other)
        holds = x[0] >= -d[0] / 4 and x[0] >= -2.5 * x[1]
        print(f"  Rule {n}: {'HOLDS' if holds else 'FAILS: to the owner first'}")
    x = beside("lowered", "kept")
    print(f"  Rule 4: {'THE FLOOR STAYS, lowering it is clearly worse' if x[0] < -2.5 * x[1] else 'the kit lowers the floor'}")
    print("What a floor near the largest regrets costs: after 9 million rounds, after 27, and what is left of that if it goes down at 9:")
    beside("low", "short", FIRST), beside("kept", "quarter"), beside("lowered", "quarter")


if __name__ == "__main__":
    main(sys.argv[1])

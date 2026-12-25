"""Question 6 of README.md: ``python3 -I blind.py FOLDER``. How much of what more training brings among strangers does a match beside an old file with our own card
groups show? The files of a run that went on, 9 to 27 million rounds, from ``match`` and ``match-old`` (read.sh), the same deals in both."""
import array
import glob
import math
import os
import sys

FILES = (("short", "9"), ("quarter", "13.5"), ("quarter", "18"), ("quarter", "22.5"), ("quarter", "27"))


def deals(folder: str, name: str) -> dict:
    """A file's edge, deal by deal, as in read.py."""
    out = {}
    for path in glob.glob(os.path.join(folder, f"{name}-file-*.f32")):
        start, x = int(path.rsplit("-", 1)[1][:-4]), array.array("f")
        with open(path, "rb") as f:
            x.frombytes(f.read())
        out.update({start + i: 50 * (x[2 * i] - x[2 * i + 1]) for i in range(len(x) // 2)})
    return out


def mean(v: list) -> tuple:
    m = math.fsum(v) / len(v)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def main(folder: str) -> None:
    got = {}
    for where in ("match", "match-old"):
        for way, m in FILES:
            a, b = (deals(os.path.join(folder, where), f"{way}-{s}-{m}") for s in (1, 2))
            got[where, m] = {k: (a[k] + b[k]) / 2 for k in a if k in b}
    print("| Million rounds | Among strangers | Beside the old file |\n| --- | --- | --- |")
    for _, m in FILES:
        print(f"| {m} | " + " | ".join("{:+.3f} ± {:.3f}".format(*mean(list(got[w, m].values()))) for w in ("match", "match-old")) + " |")
    print("\n| From, to | Gain among strangers | Beside the old file | Share |\n| --- | --- | --- | --- |")
    for a, b in (("9", "13.5"), ("13.5", "18"), ("18", "22.5"), ("22.5", "27"), ("13.5", "27"), ("9", "27")):
        x, y = (mean([got[w, b][k] - got[w, a][k] for k in got[w, b] if k in got[w, a]]) for w in ("match", "match-old"))
        print(f"| {a} to {b} | {x[0]:+.3f} ± {x[1]:.3f} | {y[0]:+.3f} ± {y[1]:.3f} | {y[0] / x[0]:.2f} ± {math.hypot(y[1], x[1] * y[0] / x[0]) / abs(x[0]):.2f} |")


if __name__ == "__main__":
    main(sys.argv[1])

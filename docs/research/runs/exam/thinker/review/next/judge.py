"""The three counts of one bad bot at each weak table, by the rule in plan.txt: python3 judge.py. Standard library only. The error of a difference takes in that sessions 0 to 199 of both runs lie on the same cards."""
import json
import math
import os
import tarfile

with tarfile.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows.tar.xz")) as tar:
    ROWS = {m.name: {r["number"]: r["arms"] for r in map(json.loads, tar.extractfile(m).read().decode().splitlines())} for m in tar.getmembers()}
mean = lambda x: sum(x) / len(x)
cov = lambda x, y: sum((a - mean(x)) * (b - mean(y)) for a, b in zip(x, y)) / (len(x) - 1)
fig = lambda x: (mean(x), math.sqrt(cov(x, x) / len(x)))


def less(w, c):
    return mean(w) - mean(c), math.sqrt(cov(w, w) / len(w) + cov(c, c) / len(c) - 2 * cov(w, c[:len(w)]) / len(c))


said, all_ = (lambda f: f"{f[0]:+.1f} ± {f[1]:.1f}"), []
print("| Five of | Whole rivers, one chair | Plain chips | Forks one by one | Whole less chips | Whole less forks |\n| --- " + "| ---: " * 5 + "|")
for t in ("formula", "amateur", "learned"):
    more, alone = ROWS[f"more-{t}.txt"], ROWS[f"alone-{t}.txt"]
    assert sorted(more) == list(range(200)) and sorted(alone) == list(range(600)) and not any(a["odd"] for r in (*more.values(), *alone.values()) for a in r)
    w = [more[i][0]["ways"][1] / 300 for i in range(200)]
    chips, forks = ([alone[i][0][k] / 300 if k == "chips" else alone[i][0][k][1] / 300 for i in range(600)] for k in ("chips", "ways"))
    all_.append([fig(w), fig(chips), fig(forks), less(w, chips), less(w, forks)])
    print(f"| `{t}` | " + " | ".join(map(said, all_[-1])) + " |")
three = [(mean([x[0] for x in f]), math.sqrt(sum(x[1] ** 2 for x in f)) / 3) for f in zip(*all_)]
print("| **All three** | " + " | ".join(map(said, three)) + " |")
print("Errors apart, at most:", round(max(abs(f[0] / f[1]) for x in (*all_, three) for f in x[3:]), 1))

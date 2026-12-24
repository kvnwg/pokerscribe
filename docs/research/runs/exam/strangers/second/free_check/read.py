"""The free check's figures (PLAN.md) from the raw files in results/. Standard library only."""
import json
import math
import os

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def load(name):
    with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def lone(name):
    x = next(r for r in load(name)["results"] if r["seats"] == 1)
    assert x["illegal_actions"] == 0
    return x["bb_per_100"], x["se"]


for part in ("early", "late"):
    (a, sa), (b, sb) = lone(part + "-a"), lone(part + "-b")
    print(f"{part}: new alone {a:+.2f} ± {sa:.2f}, old alone {b:+.2f} ± {sb:.2f}, "
          f"new minus old {(a - b) / 2:+.2f} ± {math.hypot(sa, sb) / 2:.2f}")
for name in sorted(f[:-5] for f in os.listdir(HERE) if "think" in f):
    x = load(name)
    n, (s, s2) = x["sessions"], x["minus"][0]["sums"]
    assert not any(x["illegal"])
    print(f"{name}: {s / n:+.2f} ± {math.sqrt((s2 - s * s / n) / (n - 1) / n):.2f} on {n:,} sessions")

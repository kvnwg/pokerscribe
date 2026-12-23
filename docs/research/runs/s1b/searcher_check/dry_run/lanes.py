"""Does a sound leaf table pass the check's 99% bar in every lane, not only lane 0? (REVIEW_2.md,
finding 3, its first step.)

    python3 docs/research/runs/s1b/searcher_check/dry_run/lanes.py TABLE.leaf ...

For each table: every 46th turn start in each of its lanes, then the check's own look (which reads
a different lane at each start), then every start in every lane. Needs numpy; $0, a minute."""
import json
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                *[".."] * 6)))
from tools.s1b_sc import leaf_build as B  # noqa: E402


def lanes(path: str) -> None:
    with open(path, "rb") as f:
        f.seek(8)
        n = struct.unpack("<Q", f.read(8))[0]
        h = json.loads(f.read(n))
    starts, b, ls = len(h["nodes"]), h["buckets"], h["lanes"]
    m = np.memmap(path, dtype="<f4", mode="r", offset=16 + n, shape=(starts, ls, b, b))
    i = np.arange(b)
    d = (i[:, None] - i[None, :]).ravel().astype(float)

    def corr(part):
        y = np.array(part).reshape(-1, ls, b * b).astype(float)
        y -= y.mean(-1, keepdims=True)
        return (y @ d) / (np.sqrt((d * d).sum() * (y * y).sum(-1)) + 1e-30)
    c = corr(m[::46])
    print(f"{b} buckets, {ls} lanes, {starts:,} turn starts")
    print("lane  median  lowest 1%  lowest  at or below 0")
    for k in range(ls):
        x = np.sort(c[:, k])
        print(f"{k:4d}  {np.median(x):+.3f}     {x[len(x) // 100]:+.3f}  {x[0]:+.3f}  {(x <= 0).sum()}")
    look = B.values(path)
    print("the check's look:", {k: round(v, 3) for k, v in look.items() if isinstance(v, float)},
          "most in a row at or below 0:", look["most_in_a_row"])
    bad = sum(int((corr(m[a:a + 2000]) <= 0).sum()) for a in range(0, starts, 2000))
    print(f"all starts, all lanes, at or below 0: {bad} of {starts * ls:,}\n")


for p in sys.argv[1:]:
    lanes(p)

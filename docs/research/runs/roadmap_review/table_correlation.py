"""Are the held-out tables' results independent of each other? (roadmap review, 2 Dec 2026)

    python docs/research/runs/roadmap_review/table_correlation.py
    python docs/research/runs/roadmap_review/table_correlation.py path/to/g4-tables.tar.xz

Reads G4's saved table runs (`runs/phase8/results/gate2/g4-tables.tar.xz`, the per-hand lists
`tools/compare.py --save` writes) and, for each seed, compares two standard errors of the four
held-out tables pooled on the "replayed 6 times" figure:

- as `tools/compare.py`'s ALL line and `tools/phase8_gate/g4.py` pool them: every deck of every
  table one independent unit;
- with the deck as the unit across the tables: `compare.paired` deals deck d of every table from
  the same hand seed (`seed * 100003 + d`), so the four tables share their cards deck by deck.

It also prints the correlation of the per-deck figures between tables, and the same for the two
tuning tables G4 ran on seed 8501. Standard library only; reads the archive in place.
"""
from __future__ import annotations

import io
import json
import math
import os
import sys
import tarfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "phase8", "results", "gate2", "g4-tables.tar.xz")
HELD_OUT = ["heldout", "regulars", "switchers", "wildcards"]
TUNING = ["stations", "mixed"]


def load(path: str) -> dict:
    """{(seed, table): {deck: mean of the deck's hands, bb/100}} from the archive."""
    out = {}
    with tarfile.open(path, "r:xz") as tar:
        for m in tar.getmembers():
            if not m.isfile() or not m.name.endswith(".json"):
                continue
            j = json.load(io.TextIOWrapper(tar.extractfile(m), encoding="utf-8"))
            s = j["save"]
            acc, cnt = defaultdict(float), defaultdict(int)
            for deck, v in zip(s["decks"], s["resampled"]):
                acc[deck] += v
                cnt[deck] += 1
            out[(j["seed"], j["table"])] = ({d: 100.0 * acc[d] / cnt[d] for d in acc},
                                            j["reading"]["replayed_6"])
    return out


def mean_se(xs):
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(var / n)


def corr(a: dict, b: dict, keys) -> float:
    xa = [a[k] for k in keys]
    xb = [b[k] for k in keys]
    ma, mb = sum(xa) / len(xa), sum(xb) / len(xb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(xa, xb))
    va = sum((x - ma) ** 2 for x in xa)
    vb = sum((y - mb) ** 2 for y in xb)
    return cov / math.sqrt(va * vb)


def main(argv) -> int:
    path = argv[1] if len(argv) > 1 else DEFAULT
    runs = load(path)
    for seed in sorted({s for s, _ in runs}):
        tables = [t for t in HELD_OUT if (seed, t) in runs]
        data = {t: runs[(seed, t)][0] for t in tables}
        print(f"seed {seed}")
        for t in tables:
            m, se = mean_se(list(data[t].values()))
            rep = runs[(seed, t)][1]
            print(f"  {t:<10} {m:+7.2f} +/- {se:4.2f}   (the run's own report {rep['bb_per_100']:+7.2f}"
                  f" +/- {rep['se']:4.2f})")
        keys = sorted(set.intersection(*(set(v) for v in data.values())))
        pairs = [(a, b) for i, a in enumerate(tables) for b in tables[i + 1:]]
        cs = [corr(data[a], data[b], keys) for a, b in pairs]
        print("  correlation of the per-deck figures between held-out tables: "
              + ", ".join(f"{a[:4]}-{b[:4]} {c:+.2f}" for (a, b), c in zip(pairs, cs)))
        units = [data[t][k] for t in tables for k in keys]
        m, se_ind = mean_se(units)
        _, se_deck = mean_se([sum(data[t][k] for t in tables) / len(tables) for k in keys])
        print(f"  pooled {m:+.2f}: SE as independent units {se_ind:.3f} (z {m / se_ind:+.2f}); "
              f"SE with the deck as the unit {se_deck:.3f} (z {m / se_deck:+.2f}); ratio {se_deck / se_ind:.3f}")
        extra = [t for t in TUNING if (seed, t) in runs]
        for t in extra:
            k2 = sorted(set(keys) & set(runs[(seed, t)][0]))
            cs2 = [corr(runs[(seed, t)][0], data[h], k2) for h in tables]
            print(f"  tuning table {t} against the held-out ones (same seed, same decks): "
                  + ", ".join(f"{c:+.2f}" for c in cs2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

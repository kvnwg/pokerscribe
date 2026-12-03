"""G(Y) - G(X) paired hand by hand (the same deals): LIMP_ALTERNATIVES.md, section 5.

    python g_diff.py --x-original X-none-*.json --x-twin X-fold-*.json \
        --y-original Y-none-*.json --y-twin Y-fold-*.json [--name "M - L"]

Per hand of class A: (Y's replayed value - X's) at the original table minus the same at the
twin table, with compare.py's deck-clustered SE; per table and pooled (the mean of the tables).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import compare, limps, merged, pooled  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    for k in ("x-original", "x-twin", "y-original", "y-twin"):
        ap.add_argument("--" + k, nargs="+", required=True)
    ap.add_argument("--name", default="Y - X")
    a = ap.parse_args()
    xo, xt, yo, yt = (merged(getattr(a, k)) for k in ("x_original", "x_twin", "y_original", "y_twin"))
    rows = []
    print(f"{a.name}: G(Y) - G(X), paired by hand (bb/100 over all hands)")
    for t in sorted(xo["tables"]):
        p = [d["tables"][t]["per_hand"] for d in (xo, xt, yo, yt)]
        assert all(q["decks"] == p[0]["decks"] for q in p), "the same decks"
        cls = [limps(x) >= 1 for x in p[0]["tags"]]
        assert all([limps(x) >= 1 for x in q["tags"]] == cls for q in p)
        vals = [((y_o - x_o) - (y_t - x_t)) if c else 0.0
                for x_o, x_t, y_o, y_t, c in zip(p[0]["resampled"], p[1]["resampled"], p[2]["resampled"],
                                                 p[3]["resampled"], cls)]
        g, se = compare.summary(vals, list(p[0]["decks"]))
        rows.append((g, se))
        print(f"{t:9s} {g:+7.2f} ± {se:5.2f}")
    g, se = pooled(rows)
    print(f"POOLED    {g:+7.2f} ± {se:5.2f} (z {g / se:+.2f})")


if __name__ == "__main__":
    main()

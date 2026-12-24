"""After the fact, not a rule: the R gaps' SE with the shared decks' noise put back.

    python r_deck_se.py [--out results/r_deck_se.txt]

The registered R figures (../PREREG_LENGTH.md, 8.2) use a two-sample t on the runs' scores. Every
run meets the same decks, so the part of the deck noise that all of an arm's runs share (how these
decks happen to suit that arm) moves the gap but not the spread between runs, and that SE leaves
it out: it answers "would new trainings give this on these decks?", not "on new decks?". Here

    SE^2 = s_a^2/n_a + s_b^2/n_b + c_aa + c_bb - 2 c_ab

with s the runs' spread (training noise plus each run's own deck noise) and c the mean evaluation
covariance of two different runs, within an arm or across arms, from the per-deck values. No
interval is given and no reading changes: the registered ones stand.
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("by_table", os.path.join(HERE, "by_table.py"))
bt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bt)
an, xo = bt.an, bt.xo
M = an.M
ASKS = [("64M", [(1.0, 64 * M)]), ("256M", [(1.0, 256 * M)]), ("512M", [(1.0, 512 * M)]),
        ("64M to 256M", [(1.0, 256 * M), (-1.0, 64 * M)]),
        ("256M to 512M", [(1.0, 512 * M), (-1.0, 256 * M)]),
        ("64M to 512M", [(1.0, 512 * M), (-1.0, 64 * M)])]


def vec(run: dict, terms: list):
    """The run's per-deck values over all seven tables end to end, combined over lengths."""
    v, n = None, None
    for w, r in terms:
        s, h = xo.deck_vector(run[r])
        v = [w * x for x in s] if v is None else [a + w * b for a, b in zip(v, s)]
        n = h
    return v, n


def gap(a: dict, b: dict) -> dict:
    na, nb = list(a), list(b)
    hands = a[na[0]][1]
    cov = xo.eval_cov([a[x][0] for x in na] + [b[x][0] for x in nb], hands)
    val = [100 * sum(d[x][0]) / hands for d, xs in ((a, na), (b, nb)) for x in xs]
    ia, ib = range(len(na)), range(len(na), len(na) + len(nb))

    def mean(ix):
        return sum(val[i] for i in ix) / len(ix)

    def s2(ix):
        m = mean(ix)
        return sum((val[i] - m) ** 2 for i in ix) / (len(ix) - 1)

    def within(ix):
        return sum(cov[i][j] for i in ix for j in ix if i != j) / (len(ix) * (len(ix) - 1))

    cross = sum(cov[i][j] for i in ia for j in ib) / (len(ia) * len(ib))
    shared = within(ia) + within(ib) - 2 * cross
    se2 = s2(ia) / len(ia) + s2(ib) / len(ib) + shared
    reg = xo.two_arm([val[i] for i in ia], [val[i] for i in ib])
    se = math.sqrt(max(se2, 0.0))
    diff = mean(ia) - mean(ib)
    return {"diff": diff, "se": se, "shared": math.sqrt(max(shared, 0.0)), "reg": reg,
            "n": (len(ia), len(ib))}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=os.path.join(HERE, "results", "r_deck_se.txt"))
    a = p.parse_args()
    data = bt.load(False)
    out = ["R gaps with the shared decks' noise in the SE (after the fact, not a rule), bb/100", "",
           "| Arms | Length | Runs | Gap | Registered SE | Shared-deck part | SE with both |",
           "|---|---|---|---|---|---|---|"]
    for x, y in (("M", "S"), ("L2", "S"), ("L2", "M")):
        for name, terms in ASKS:
            vs = [{k: vec(r, terms) for k, r in data[arm].items() if all(t in r for _, t in terms)}
                  for arm in (x, y)]
            if min(map(len, vs)) < 2:
                continue
            g = gap(*vs)
            out.append(f"| {x} less {y} | {name} | {g['n'][0]}, {g['n'][1]} | {g['diff']:+.2f} | "
                       f"{g['reg']['se']:.2f} | {g['shared']:.2f} | {g['se']:.2f} |")
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

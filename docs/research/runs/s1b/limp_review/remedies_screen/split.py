"""SPLIT.md: MW's 64M files with a pot raise read as all in, by the binary in --lbr6.

    python split.py run --lbr6 FILE --k10 DIR --work DIR --raw DIR
    python split.py read --raw DIR > results/split.txt
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze as an  # noqa: E402
import readings as r  # noqa: E402

MISREAD = r.READ + "+multiway-raise-all-in"
CELLS = ["line limped & players 3+", "players 3+"]


def run(a) -> None:
    files = r.Files(a.work)
    screen = r.LBR6
    r.LBR6 = os.path.abspath(a.lbr6)
    for d in ("split", "split_check"):
        os.makedirs(os.path.join(r.RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    with open(os.path.join(r.RESULTS, "split", "binary_sha256.txt"), "w") as f:
        f.write(f"{r.sha256(r.LBR6)}  lbr6 (SPLIT.md's build)\n")

    def go(folder, name, settings, seed, read, deals):
        r.lbr6(name, settings, r.blueprint(files.path("MW", seed), None, read),
               r.blueprint(files.path("S", seed)), deals, r.FCPA6_SEED, a.k10,
               os.path.join(a.raw, folder), os.path.join(r.RESULTS, folder, name + ".json"),
               a.threads, f"{folder} {settings}")
    # The new build plays MW as the screen's binary did, row for row (2,000 deals).
    go("split_check", "new", "fcpa6", 1, r.READ, 2_000)
    new, r.LBR6 = r.LBR6, screen
    go("split_check", "screen", "fcpa6", 1, r.READ, 2_000)
    r.LBR6 = new
    import gzip
    rows = [gzip.open(os.path.join(a.raw, "split_check", n + ".lines.csv.gz")).read() for n in ("new", "screen")]
    if rows[0] != rows[1]:
        raise SystemExit("split failed: the new build doesn't play as the screen's binary")
    with open(os.path.join(r.RESULTS, "split", "binary_sha256.txt"), "a") as f:
        f.write("2,000 deals against MW_1 equal the screen's binary's, row for row\n")
    for seed in (1, 2):
        go("split", f"MWx_{seed}-fcpa6", "fcpa6", seed, MISREAD, r.FCPA6_DEALS)
        go("split", f"MW_{seed}-menu6", "menu6", seed, r.READ, r.FCPA6_DEALS)
        go("split", f"MWx_{seed}-menu6", "menu6", seed, MISREAD, r.FCPA6_DEALS)


def read(a) -> None:
    def deal(folder, name):
        return an.diag.per_deal(os.path.join(a.raw, folder, name + ".lines.csv.gz"))[0]
    parts = {}
    for s in (1, 2):
        m, mw = deal("fcpa6", f"M_{s}-64M"), deal("fcpa6", f"MW_{s}-64M")
        xf, wm, xm = (deal("split", f"{n}") for n in (f"MWx_{s}-fcpa6", f"MW_{s}-menu6", f"MWx_{s}-menu6"))
        for c in CELLS:
            parts[s, c] = {"G = M - MW, fcpa6": m[c] - mw[c], "MWx - MW, fcpa6": xf[c] - mw[c],
                           "MWx - MW, menu6 (side effect)": xm[c] - wm[c],
                           "B": (xf[c] - mw[c]) - (xm[c] - wm[c]), "MWx - M, fcpa6": xf[c] - m[c]}
    for c in CELLS:
        print(f"\n## {c}, bb/100\n")
        for k in parts[1, c]:
            f = {s: an.figure(parts[s, c][k]) for s in (1, 2)}
            p = an.pool(f[1], f[2])
            print(f"  {k:32s} s1 {an.fmt(f[1])}   s2 {an.fmt(f[2])}   pooled {an.fmt(p)}  z {an.z(p):+.2f}")
        g, b = ((parts[1, c][k] + parts[2, c][k]) / 2 for k in ("G = M - MW, fcpa6", "B"))
        share = b.mean() / g.mean()
        e = b - share * g
        se = e.std(ddof=1) / np.sqrt(len(e)) / abs(g.mean())
        lo, hi = share - 1.96 * se, share + 1.96 * se
        side = "(b), reading it right" if share >= 0.75 else "(a), having trained against it" if share <= 0.25 else "both"
        crosses = any(lo < t < hi for t in (0.25, 0.75))
        print(f"  share b = {share:.2f} ± {se:.2f}, 95% {lo:.2f} to {hi:.2f}: {'leans to ' if crosses else ''}{side}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run", "read"])
    ap.add_argument("--lbr6")
    ap.add_argument("--k10")
    ap.add_argument("--work")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--threads", default="4")
    a = ap.parse_args()
    run(a) if a.what == "run" else read(a)

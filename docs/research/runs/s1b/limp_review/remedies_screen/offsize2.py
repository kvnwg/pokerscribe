"""OFFSIZE2.md: S, SW, L2 and L2W against `off6`, beside OFFSIZE.md's M, MW and MWI.

    python offsize2.py run --lbr6 FILE --k10 DIR --work DIR --raw DIR
    python offsize2.py read --raw DIR [--check] > results/offsize2.txt    (--check: fcpa6 only, all known)
"""
from __future__ import annotations

import argparse
import os

from offsize import CELL, X3, an, r

ALL = ["S", "M", "MW", "MWI", "L2", "L2W", "SW"]


def run(a) -> None:
    files, r.LBR6 = r.Files(a.work), os.path.abspath(a.lbr6)
    with open(os.path.join(r.RESULTS, "off6", "binary_sha256.txt")) as f:
        if f.read().split()[0] != r.sha256(r.LBR6):
            raise SystemExit("offsize2 failed: not OFFSIZE.md's binary")
    for seed in (1, 2):
        for arm in ("S", "L2W", "L2", "SW"):
            name = f"{arm}_{seed}"
            r.lbr6(name, "off6", r.blueprint(files.path(arm, seed), None, r.READ), r.blueprint(files.path("S", seed)),
                   r.FCPA6_DEALS, r.FCPA6_SEED, a.k10, os.path.join(a.raw, "off6"),
                   os.path.join(r.RESULTS, "off6", name + ".json"), a.threads, "off6 off6")


def read(a) -> None:
    for x in ("fcpa6",) if a.check else ("off6", "fcpa6"):
        v = {(y, s): an.diag.per_deal(os.path.join(a.raw, x, f"{y}_{s}" + ("" if x == "off6" else "-64M") + ".lines.csv.gz"))[0]
             for y in ALL for s in (1, 2)}
        print(f"\n## {x}, bb/100 (SE over deals of the two seeds' mean){'' if x == 'off6' else ', known'}")

        def line(name, f):
            per = {s: an.figure(f(s)) for s in (1, 2)}
            m = an.figure((f(1) + f(2)) / 2)
            print(f"  {name:22s} s1 {an.fmt(per[1])}   s2 {an.fmt(per[2])}   both {an.fmt(m)}  z {an.z(m):+.2f}")
            return per, m
        for cell in (X3, "total"):
            print(f"\n{cell}, over S")
            over = {y: line(y, lambda s: v[y, s][cell] - v["S", s][cell]) for y in ALL[1:]}
            for y in ("MWI", "L2W"):
                line(f"{y} - SW", lambda s: v[y, s][cell] - v["SW", s][cell])
            if cell != X3:
                continue
            if an.z(over["M"][1]) < 2.5:
                print("  X3(M) is not above zero: the rule is not read")
                continue
            for y in ("MW", "MWI", "L2", "L2W"):
                per, d = line(f"D3 {y} - M", lambda s: v[y, s][cell] - v["M", s][cell])
                ratio = over[y][1][0] / over["M"][1][0]
                ok = ratio <= 0.5 and an.z(d) <= -2.5 and all(per[s][0] < 0 for s in per)
                print(f"    X3 ratio {ratio:.2f}: closes the hole {ok}")
        print(f"\n{CELL}")
        for y in ("L2", "L2W"):
            line(f"L({y})", lambda s: v[y, s][CELL])
        m = (v["L2", 1][CELL] + v["L2", 2][CELL]) / 2
        g = m - (v["L2W", 1][CELL] + v["L2W", 2][CELL]) / 2
        share = g.mean() / m.mean()
        se = (g - share * m).std(ddof=1) / len(m) ** 0.5 / abs(m.mean())
        lo, hi = share - 1.96 * se, share + 1.96 * se
        says = ("holds" if lo >= 0.25 else "does not hold" if hi < 0.25
                else f"not settled, on the {'holds' if share >= 0.25 else 'does-not-hold'} side")
        print(f"  L2W: share of L2's repaired {share:.2f} ± {se:.2f}, 95% {lo:.2f} to {hi:.2f}: "
              + (says if x == "off6" else "known"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["run", "read"])
    ap.add_argument("--lbr6")
    ap.add_argument("--k10")
    ap.add_argument("--work")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--threads", default="4")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    run(a) if a.what == "run" else read(a)

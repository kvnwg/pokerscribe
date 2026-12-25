"""OFFSIZE.md: M, MW and MWI against fcpa6 with half-pot and two-pot bets and raises (`off6`).

    python offsize.py run --lbr6 FILE --k10 DIR --work DIR --raw DIR
    python offsize.py read --raw DIR > results/offsize.txt
"""
from __future__ import annotations

import argparse
import gzip
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze as an  # noqa: E402
import readings as r  # noqa: E402

ARMS = ["M", "MW", "MWI"]
CELL, X3 = "line limped & players 3+", "players 3+"


def run(a) -> None:
    files, screen, new = r.Files(a.work), r.LBR6, os.path.abspath(a.lbr6)
    for d in ("off6", "off6_check"):
        os.makedirs(os.path.join(r.RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)

    def go(folder, name, settings, arm, seed, deals, binary):
        r.LBR6 = binary
        r.lbr6(name, settings, r.blueprint(files.path(arm, seed), None, r.READ), r.blueprint(files.path("S", seed)),
               deals, r.FCPA6_SEED, a.k10, os.path.join(a.raw, folder),
               os.path.join(r.RESULTS, folder, name + ".json"), a.threads, f"{folder} {settings}")
    # The new build plays MW as the screen's binary did, row for row (2,000 deals).
    go("off6_check", "new", "fcpa6", "MW", 1, 2_000, new)
    go("off6_check", "screen", "fcpa6", "MW", 1, 2_000, screen)
    rows = [gzip.open(os.path.join(a.raw, "off6_check", n + ".lines.csv.gz")).read() for n in ("new", "screen")]
    if rows[0] != rows[1]:
        raise SystemExit("offsize failed: the new build doesn't play as the screen's binary")
    with open(os.path.join(r.RESULTS, "off6", "binary_sha256.txt"), "w") as f:
        f.write(f"{r.sha256(new)}  lbr6 (OFFSIZE.md's build)\n"
                "2,000 deals against MW_1 equal the screen's binary's, row for row\n")
    for seed in (1, 2):
        for arm in ARMS:
            go("off6", f"{arm}_{seed}", "off6", arm, seed, r.FCPA6_DEALS, new)


def read(a) -> None:
    def deal(folder, name):
        return an.diag.per_deal(os.path.join(a.raw, folder, name + ".lines.csv.gz"))[0]
    v = {(x, y, s): deal(x, f"{y}_{s}" + ("" if x == "off6" else "-64M")) for x in ("off6", "fcpa6") for y in ARMS for s in (1, 2)}

    def line(name, f):
        per = {s: an.figure(f(s)) for s in (1, 2)}
        m = an.figure((f(1) + f(2)) / 2)
        print(f"  {name:22s} s1 {an.fmt(per[1])}   s2 {an.fmt(per[2])}   both {an.fmt(m)}  z {an.z(m):+.2f}")
        return m
    for x in ("off6", "fcpa6"):
        print(f"\n## {x}, bb/100 (SE over deals of the two seeds' mean)\n\n{CELL}")
        lm = line("L(M)", lambda s: v[x, "M", s][CELL])
        for y in ARMS[1:]:
            line(f"L({y})", lambda s: v[x, y, s][CELL])
        for y in ARMS[1:]:
            line(f"L(M) - L({y})", lambda s: v[x, "M", s][CELL] - v[x, y, s][CELL])
        for y in ARMS[1:]:
            if an.z(lm) < 2.5:
                print(f"  {y}: no hole to repair, the share is not read")
                continue
            m, g = ((v[x, "M", 1][CELL] + v[x, "M", 2][CELL]) / 2,
                    sum(v[x, "M", s][CELL] - v[x, y, s][CELL] for s in (1, 2)) / 2)
            share = g.mean() / m.mean()
            e = g - share * m
            se = e.std(ddof=1) / len(e) ** 0.5 / abs(m.mean())
            lo, hi = share - 1.96 * se, share + 1.96 * se
            says = "holds" if lo >= 0.25 else "does not hold" if hi < 0.25 else f"not settled, on the {'holds' if share >= 0.25 else 'does-not-hold'} side"
            print(f"  {y}: share repaired {share:.2f} ± {se:.2f}, 95% {lo:.2f} to {hi:.2f}" + (f": {says}" if x == "off6" else " (known)"))
        print(X3)
        for y in ARMS[1:]:
            line(f"M - {y}", lambda s: v[x, "M", s][X3] - v[x, y, s][X3])
    print("\nL(M), off6 minus fcpa6")
    line("", lambda s: v["off6", "M", s][CELL] - v["fcpa6", "M", s][CELL])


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

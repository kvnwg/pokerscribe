"""The chance of each outcome of the searcher check's rule at the planned sizes (../REVIEW.md).

Calls ``tools/s1b_sc/read.py``'s own ``rule`` with the config's bars, on normal draws of its figures
with PLAN.md's SDs and pairing. Then the same for the rule and split the review proposes, and one
exploiter's chance to pass by its size. No hand is played; needs numpy. From the repo's root:

    python3 docs/research/runs/s1b/searcher_check/review/rule_odds.py
"""
import collections
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 6)))
from tools.s1b_sc.make_config import RULES  # noqa: E402
from tools.s1b_sc.read import rule  # noqa: E402

RNG = np.random.default_rng(20261222)
# PLAN.md, "What each size can see": SD of S_off - R+, S_fix - R+, S_fix - S_off, and the units.
TABLES, ARENA = (126, 207, 180, 35_000), (301, 356, 214, 24_000)
WIDE, FCPA = (783, 3_000), (470, 6_000)
KINDS = ("forward", "forward with one open", "exploiter fails", "no gain", "loses")


def pair(sd, off, diff, n):
    """Draws of (S_off - R+, S_fix - R+) with the plan's three SDs."""
    a, b, d, units = sd
    c = (a * a + b * b - d * d) / 2
    return RNG.multivariate_normal([off, off + diff],
                                   np.array([[a * a, c], [c, b * b]]) / units, n)


def planned(toff, dt, aoff, da, de_wide, de_fcpa, n=20_000):
    t, a = pair(TABLES, toff, dt, n), pair(ARENA, aoff, da, n)
    sw, sf = WIDE[0] / math.sqrt(WIDE[1]), FCPA[0] / math.sqrt(FCPA[1])
    w, f = RNG.normal(de_wide, sw, n), RNG.normal(de_fcpa, sf, n)
    st = [x / math.sqrt(TABLES[3]) for x in TABLES[:3]]
    sa = [x / math.sqrt(ARENA[3]) for x in ARENA[:3]]
    out = collections.Counter()
    for i in range(n):
        def fig(m, s):
            return {"bb100": m, "se": s, "z": m / s}
        r = rule({"Da = S_fix - S_off, arena": fig(a[i, 1] - a[i, 0], sa[2]),
                  "Dt = S_fix - S_off, tables": fig(t[i, 1] - t[i, 0], st[2]),
                  "S_off - R+, arena": fig(a[i, 0], sa[0]),
                  "S_fix - R+, arena": fig(a[i, 1], sa[1]),
                  "S_off - R+, tables": fig(t[i, 0], st[0]),
                  "S_fix - R+, tables": fig(t[i, 1], st[1]),
                  "De wide-t on S_off": fig(w[i], sw), "De fcpa6 on S_off": fig(f[i], sf)}, RULES)
        kind = ("loses" if r["gain"] == "loses" else "no gain" if r["gain"] != "gains" else
                "exploiter fails" if "none goes" in r["outcome"] else
                "forward with one open" if "open here" in r["outcome"] else "forward")
        out[r["setting"], kind] += 1
    return [[100 * out[x, k] / n for k in KINDS] for x in ("S_off", "S_fix")]


def proposed(toff, aoff, de_wide, de_fcpa, n_wide, n_fcpa, n=200_000):
    """The review's version: S_off judged; a gain at the tables counts only if the arena's point
    estimate is at least 0; the exploiters read by the plan's screen, at larger sizes."""
    st, sa = TABLES[0] / math.sqrt(TABLES[3]), ARENA[0] / math.sqrt(ARENA[3])
    t, a = RNG.normal(toff, st, n), RNG.normal(aoff, sa, n)
    sw, sf = WIDE[0] / math.sqrt(n_wide), FCPA[0] / math.sqrt(n_fcpa)
    w, f = RNG.normal(de_wide, sw, n), RNG.normal(de_fcpa, sf, n)
    lose = (t / st <= -2) | (a / sa <= -2)
    gain = ~lose & ((a / sa >= 2.5) | ((t / st >= 2.5) & (a >= 0)))
    pw, pf = w + 1.96 * sw < 20, f + 1.96 * sf < 10
    bad = (~pw & (w - 1.96 * sw > 0)) | (~pf & (f - 1.96 * sf > 0))      # the plan's screen
    return [100 * float(x.mean()) for x in (gain & pw & pf, gain & ~(pw & pf) & ~bad, gain & bad,
                                            ~gain & ~lose, lose)]


CASES = [  # name, tables (S_off, S_fix - S_off), arena (the same), De wide-T, De fcpa6
    ("no effect, De 0/0", 0, 0, 0, 0, 0, 0),
    ("lab gain, no S_fix edge, De 0/0", 3, 0, 5, 0, 0, 0),
    ("lab gain, De -170/0", 3, 0, 5, 0, -170, 0),
    ("lab gain, De -50/-10", 3, 0, 5, 0, -50, -10),
    ("lab gain, De +10/+5 (inside Te)", 3, 0, 5, 0, 10, 5),
    ("small gain +1.5/+2, De -50/-10", 1.5, 0, 2, 0, -50, -10),
    ("tables +3, arena 0, De -50/-10", 3, 0, 0, 0, -50, -10),
    ("tables +3, arena -3, De -50/-10", 3, 0, -3, 0, -50, -10),
    ("tables +3, arena -5, De -50/-10", 3, 0, -5, 0, -50, -10),
    ("S_fix +2/+2 over S_off, De -50/-10", 3, 2, 5, 2, -50, -10),
    ("S_fix +4/+4 over S_off, De -50/-10", 3, 4, 5, 4, -50, -10),
    ("lab gain, De +20/+10 (at Te)", 3, 0, 5, 0, 20, 10),
    ("lab gain, De +30/0", 3, 0, 5, 0, 30, 0),
    ("lab gain, De 0/+15", 3, 0, 5, 0, 0, 15),
    ("S_fix bots +5, copies -2, De -50/-10", 3, 5, 5, -2, -50, -10),
    ("S_fix bots +5, copies -4, De -50/-10", 3, 5, 5, -4, -50, -10),
    ("S_fix bots +5.7, copies -24, De -50/-10", 3, 5.7, 5, -24, -50, -10),
]


def main():
    print("Percent. Columns: " + ", ".join(KINDS))
    print(f"{'As planned':40s} X = S_off" + " " * 26 + "X = S_fix")
    for name, *a in CASES:
        off, fix = planned(*a)
        print(f"{name:40s} " + " ".join(f"{x:5.1f}" for x in off) + "    "
              + " ".join(f"{x:5.1f}" for x in fix) + f"    S_fix chosen {sum(fix):5.1f}")
    for nw, nf in ((9_000, 14_000), (12_000, 17_300)):
        print(f"\nAs proposed (S_off; wide-T {nw:,d}, fcpa6 {nf:,d})")
        for name, toff, dt, aoff, da, dw, df in CASES:
            if not dt and not da:
                print(f"{name:40s} "
                      + " ".join(f"{x:5.1f}" for x in proposed(toff, aoff, dw, df, nw, nf)))
    # PLAN.md's core-hours: S_fix's tables 118 and arena 65; 8.9 and 5.28 a 1,000 deals of each LBR6.
    print("\nCost: core-hours, dollars (central; high with the plan's factors)")
    for name, tables, arena, nw, nf in (
            ("as planned", 1, 1, 3, 6), ("A: S_fix in the arena only", 0, 1, 9, 14),
            ("B: no S_fix", 0, 0, 12, 17.3), ("A at B's exploiter sizes", 0, 1, 12, 17.3)):
        lbr = (nw - 3) * 8.9 + (nf - 6) * 5.28
        mid = 424 - (1 - tables) * 118 - (1 - arena) * 65 + lbr
        high = 573 - (1 - tables) * 118 * 1.2 - (1 - arena) * 65 * 1.5 + lbr * 1.5
        print(f"{name:28s}{mid:5.0f}, ${(mid / 54.4 + 0.35) * 2.342:5.2f}; "
              f"{high:5.0f}, ${(high / 54.4 + 0.5) * 2.342:5.2f}")
    print("\nOne exploiter: its chance to pass by true De; the De its screen catches 4 times in 5")
    des = (-10, -5, 0, 5)
    for name, sd, te, sizes in (("wide-T", WIDE[0], 20, (3_000, 9_000, 12_000, 22_000)),
                                ("fcpa6", FCPA[0], 10, (6_000, 14_000, 17_300, 100_000))):
        for n in sizes:
            se = sd / math.sqrt(n)
            ch = [0.5 * (1 + math.erf((te - 1.96 * se - d) / se / math.sqrt(2))) for d in des]
            print(f"{name:7s}{n:8,d} deals, SE {se:5.2f}: "
                  + ", ".join(f"{d:+d}: {c:.2f}" for d, c in zip(des, ch))
                  + f"; catches {max(1.96 * se, te - 1.96 * se) + 0.8416 * se:+.0f}")


if __name__ == "__main__":
    main()

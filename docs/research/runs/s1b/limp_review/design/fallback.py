"""Item 7's arithmetic (PREREG.md, section 2), from figures already in the repository:
A0 and Route L (experiments.md, "S1b Route L: A0 and the training run"), the crossover
(../../blueprint2/crossover/README.md), MANAGER.md's LBR6-wide-T SE on Mark 3. No new data.

    python fallback.py > results/fallback.txt
"""
from __future__ import annotations

from math import erf, sqrt, asin, pi, log2


def phi(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


# A0 (bb/100, paired SE); R+ is Mark 3's 1,024M file, M2048 and M4096 the same run's later files.
d4, s4 = 2.65, 0.60     # 4,096M minus R+, decks 1,302,961
d4r, s4r = 2.46, 0.64   # repeat, fresh decks 1,302,971
d2, s2 = 1.73, 0.51     # 2,048M minus R+, decks 1,302,961 (the same as d4)
g, sg = 0.92, 0.46      # d4 - d2, paired on 1,302,961
w4, sw4 = 10.32, 6.59   # LBR6-wide-T De against 4,096M (6,000 deals, 1,302,969)
w2, sw2 = 4.34, 5.81    # against 2,048M, the same deals
f4, sf4 = 1.25, 2.84    # fcpa6 (20,000 deals, 1,302,968)
f2, sf2 = 1.19, 2.50
TE_W, TE_F, Z95, Z = 20.0, 10.0, 1.96, 2.5


def section(t: str) -> None:
    print(f"\n## {t}\n")


section("1. The strength repeat d2' (bar: d2' >= 2.5 SE on fresh decks)")
for se_new, hands in ((s2, "60,000 hands a table, as A0"), (s2 / sqrt(2), "120,000 hands a table")):
    bar = Z * se_new
    a = phi((d2 - bar) / se_new)
    b = phi((d2 - bar) / sqrt(s2 ** 2 + se_new ** 2))
    # (c): an estimate of the 2,048M gap that leaves d2's own decks partly out: mean(d4, d4') - g.
    cov_d4_d2 = (s4 ** 2 + s2 ** 2 - sg ** 2) / 2
    cov_d4_g = s4 ** 2 - cov_d4_d2
    est = (d4 + d4r) / 2 - g
    var = 0.25 * (s4 ** 2 + s4r ** 2) + sg ** 2 - cov_d4_g
    c = phi((est - bar) / sqrt(var + se_new ** 2))
    print(f"- {hands}: SE about {se_new:.2f}, bar {bar:.2f}. P(pass): (a) {a:.2f}, (b) {b:.2f}, "
          f"(c) {c:.2f} [estimate {est:+.2f} +/- {sqrt(var):.2f}]")
# Sensitivity: a repeat whose SE comes out like d4's (0.60) rather than d2's.
se_new = 0.60
print(f"- if the repeat's SE is 0.60 (as d4's): (b) {phi((d2 - Z * se_new) / sqrt(s2 ** 2 + se_new ** 2)):.2f}")

section("2. The wide-T split: 4,096M fails, 2,048M passes")
print(f"- Bounds: 4,096M {w4 + Z95 * sw4:.2f}, 2,048M {w2 + Z95 * sw2:.2f} (Te {TE_W:.0f}).")
# One file's LBR6-wide-T SE at 6,000 deals, from Mark 3's +320.3 +/- 17.5 at 2,000 deals.
s1 = 17.5 * sqrt(2000 / 6000)
r4R = 1 - sw4 ** 2 / (2 * s1 ** 2)
r2R = 1 - sw2 ** 2 / (2 * s1 ** 2)
print(f"- One file's wide-T SE at 6,000 deals: about {s1:.1f}. Deal-level correlation solved from "
      f"the published SEs: 4,096M with R+ {r4R:.2f}, 2,048M with R+ {r2R:.2f}.")
print("- The paired difference w4 - w2 (4,096M against 2,048M on the same deals), by the "
      "correlation r42 of the two files' deal results:")
for r42 in (r4R, (r4R + r2R) / 2, 0.90):
    se = sqrt(2 * s1 ** 2 * (1 - r42))
    print(f"  - r42 {r42:.2f}: {w4 - w2:+.2f} +/- {se:.2f}, z {(w4 - w2) / se:+.2f}")
rm = (r4R + r2R) / 2 + 0.02
cov = s1 ** 2 * (1 + rm - r4R - r2R)
rho = cov / (sw4 * sw2)
print(f"- The correlation of the two De readings (both subtract the same R+ rows), r42 = {rm:.2f}: {rho:.2f}.")

section("3. How often a file passes wide-T at 6,000 deals, by its true De")
se = (sw4 + sw2) / 2
cut = TE_W - Z95 * se
print(f"- With SE {se:.1f}, a file passes when its reading is below {cut:.1f}.")
for true in (0.0, 4.34, 7.0, 10.32, 15.0):
    print(f"  - true De {true:5.2f}: P(pass) {phi((cut - true) / se):.2f}")
for sd_, what in ((510.0, "Mark 3's files, A0's 4,096M"), (669.0, "limped files, Route L's L4096")):
    se_ = sd_ / sqrt(6000)
    print(f"- With item 6's planning SD for {what} ({sd_:.0f} a deal, SE {se_:.2f}): "
          + ", ".join(f"true {t:g} P {phi((TE_W - Z95 * se_ - t) / se_):.2f}" for t in (0.0, 7.0, 10.0, 15.0)))
# Both readings from one common true De (the precision-weighted mean), correlation rho:
# P(one passes and the other fails), by the bivariate normal at the median (arcsine rule) as a check.
wm = (w4 / sw4 ** 2 + w2 / sw2 ** 2) / (1 / sw4 ** 2 + 1 / sw2 ** 2)
p = phi((cut - wm) / se)
both = 0.25 + asin(rho) / (2 * pi) if abs(p - 0.5) < 0.1 else None
print(f"- If both files had the same true De ({wm:.1f}, the precision-weighted mean), each passes with "
      f"P {p:.2f}; with the readings' correlation {rho:.2f}, one passes and the other fails with P "
      f"about {2 * (p - both):.2f}." if both is not None else "")

section("4. The lab's trend of LBR6-wide-T with training (crossover, C, 3 runs, k10)")
lab = {64: 307, 256: 323, 512: 327, 1024: 333, 2048: 335}
print("- C's A6: " + ", ".join(f"{k}M {v}" for k, v in lab.items()) +
      " (bb/100; SE about 2 to 3 an arm mean).")
slope = (lab[256] - lab[64]) / 2
print(f"- 64M to 256M: {slope:+.1f} a doubling; 256M to 2,048M: {(lab[2048] - lab[256]) / 3:+.1f} a doubling.")
for full in (1024, 2048, 4096):
    labn = full / 18.4
    print(f"- full {full:,}M is about lab {labn:.0f}M on t1 (18.4 N)")
pred2 = slope * log2(2048 / 1024)
pred4 = slope * log2(4096 / 1024)
print(f"- If full scale follows the lab's 64M-to-256M slope (it sits there on t1), De relative to R+ "
      f"(1,024M) would be about {pred2:+.1f} at 2,048M and {pred4:+.1f} at 4,096M. Measured "
      f"{w2:+.2f} +/- {sw2:.2f} and {w4:+.2f} +/- {sw4:.2f}: z {(w2 - pred2) / sw2:+.2f} and "
      f"{(w4 - pred4) / sw4:+.2f}.")
print(f"- Pooled slope from A0 (De a doubling past R+, weighted): "
      f"{((w2 / 1) / sw2 ** 2 + (w4 / 2) / (sw4 / 2) ** 2) / (1 / sw2 ** 2 + 1 / (sw4 / 2) ** 2):+.1f}")

section("5. fcpa6 at the same files")
print(f"- f4 {f4:+.2f} +/- {sf4:.2f}, f2 {f2:+.2f} +/- {sf2:.2f}: flat. The drift is in the sizes off "
      "the menu, not in the menu's own lines.")

section("6. Pass probabilities with more deals (item 9; the gate formula and Te unchanged)")
# Item 6's model and planning figures (lbr6_power lane, results/power.txt, commit 31d0344):
# P(pass) = Phi((Te - 1.96 SE - mu) / sqrt(SE^2 + tau^2)), SE = SD / sqrt(deals); tau, the
# spread between trainings, only for a file not trained yet. SD per deal: wide-T 510 for Mark
# 3's files (A0's 4,096M), 669 for limped files (Route L's L4096); fcpa6 478 (Route L's, the
# limp candidate). tau: wide-T 5.04, fcpa6 1.16 (item 6's final planning taus; 2.52 before its third replicate).
SD_W_MARK3, SD_W_LIMP, SD_F_LIMP, TAU_W, TAU_F = 510.0, 669.0, 478.0, 5.04, 1.16
MU_L2_F = 1.25 + (3.52 / 7.51) * (9.27 - 1.25)  # Mark 3's +1.25 plus 0.47 of Route L's limp part
print("Item 6's model and planning figures (results/power.txt of the lbr6_power lane).")
for name, mu, sd, tau, te, deals in (
        ("wide-T, Mark 3's 4,096M (the file exists: tau 0), true De 10", 10.0, SD_W_MARK3, 0.0, TE_W,
         (6000, 22000, 24000)),
        ("wide-T, Route L's L4096 (exists), true De 10", 10.0, SD_W_LIMP, 0.0, TE_W, (6000, 22000, 24000)),
        ("wide-T, a fresh L2 training, true mean De 10", 10.0, SD_W_LIMP, TAU_W, TE_W, (6000, 22000, 24000)),
        (f"fcpa6, a fresh L2 training at 4,096M, true mean De about {MU_L2_F:.1f}", MU_L2_F, SD_F_LIMP, TAU_F,
         TE_F, (20000, 80000, 100000))):
    for n in deals:
        se_n = sd / sqrt(n)
        print(f"- {name}: {n:,} deals, SE {se_n:.2f}, P(pass) "
              f"{phi((te - Z95 * se_n - mu) / sqrt(se_n ** 2 + tau ** 2)):.2f}")


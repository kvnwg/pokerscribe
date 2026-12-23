"""Item 10's arithmetic: pass probabilities at the formal sizes and costs at measured rates.

Standard library only; no file is read, every input is a constant below with its source.

    python -I synthesis.py > results/synthesis.txt

Formal sizes (Kevin, 22 Dec 2026; CLAUDE.md): LBR6-fcpa6 100,000 deals, LBR6-wide-T 22,000,
strength 150,000 hands a table, each read; thresholds unchanged (De + 1.96 SE < Te, Te 10 and 20;
strength x >= 2.5 SE, read twice on fresh decks).

Model (item 6, ../lbr6_power/README.md): a condition on a file not yet trained passes with
P = Phi((Te - 1.96 SE - mu) / sqrt(SE^2 + tau^2)), SE = SD / sqrt(deals), tau the spread between
trainings. For a file that exists, tau = 0. Strength: the two reads of one file share its true
value v (spread tau), so P = E_v[Phi((v - 2.5 SE) / SE)^2]; an arm comparison of two fresh
trainings has v's spread sqrt(2) tau. Conditions are taken as independent (item 6 gives the range
over correlations; it is narrow at these sizes).

True values (mu) are scenarios, not readings: each is named with where it comes from.
"""
from __future__ import annotations

from math import erf, exp, pi, sqrt


def phi(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


# ---- Sizes, bars ---------------------------------------------------------------------------
N_F, N_W, N_S = 100_000, 22_000, 150_000          # formal sizes (22 Dec)
N_F0, N_W0, N_S0 = 20_000, 6_000, 60_000          # A0's sizes: screening only (M1, M2)
TE_F, TE_W, Z95, ZS = 10.0, 20.0, 1.96, 2.5

# ---- Item 6's planning inputs (../lbr6_power/README.md, "The variance inputs") -------------
SD_F, SD_W, SD_S = 478.0, 669.0, 156.0            # a deal / a sqrt(hand a table); Route L's
TAU_F, TAU_W, TAU_S = 1.16, 5.04, 0.66            # final planning taus (wide-T, strength: upper bounds)

# ---- Full-scale readings (experiments.md, "S1b Route L: A0 and the training run") ----------
F_MARK3_4096, W_MARK3_4096 = 1.25, 10.32          # A0: De against Mark 3's 4,096M
F_L4096, W_L4096 = 9.27, 11.89                    # Route L: De against L4096
X4 = 4.61                                         # L4096 minus Mark 3's 4,096M, matched iterations
LIMP_PART_F = F_L4096 - F_MARK3_4096              # 8.02; item 6's direct re-read L4096 - M4096: +8.02
# ---- Lab ratio of L2's fcpa6 excess to M's (item 6's three replicates each) -----------------
M_MINUS_S = (7.41, 7.61, 5.77)
L2_MINUS_S = (4.16, 2.89, 4.89)
R_L2 = sum(L2_MINUS_S) / sum(M_MINUS_S)           # 0.574
R_L2_EARLY = 3.52 / 7.51                          # 0.469, the ratio fallback.py used before


def p_exploiter(mu: float, sd: float, n: int, te: float, tau: float) -> float:
    se = sd / sqrt(n)
    return phi((te - Z95 * se - mu) / sqrt(se * se + tau * tau))


def p_strength_twice(mu: float, n: int, tau_v: float, sd: float = SD_S) -> float:
    """Both reads of one file pass x >= 2.5 SE; the file's true value v ~ N(mu, tau_v^2)."""
    se = sd / sqrt(n)
    if tau_v == 0.0:
        return phi((mu - ZS * se) / se) ** 2
    total, k = 0.0, 4001
    lo, hi = mu - 8 * tau_v, mu + 8 * tau_v
    step = (hi - lo) / (k - 1)
    for i in range(k):
        v = lo + i * step
        w = exp(-0.5 * ((v - mu) / tau_v) ** 2) / (tau_v * sqrt(2 * pi)) * step
        total += w * phi((v - ZS * se) / se) ** 2
    return total


def section(t: str) -> None:
    print(f"\n## {t}\n")


# ---- Costs: measured rates ------------------------------------------------------------------
PRICE = {"c4a-highcpu-64": 1.60, "c4a-highmem-64": 2.42}   # $/h, Spot + disk (PLAN.md, section 4)
VCPU = 64
CORE_S = {"fcpa6": 0.0083, "wide": 0.41, "hand_table": 0.060}  # item 6, measured; A0 ran 0.83 x these
TABLES = 7
S_SPEED = {"central": 410_000, "slow": 330_000}   # it/s, six-lean dense unpruned (PLAN.md); Route L's
#   M ran 278,917 to 318,572 with S / M 1.37 at full scale, i.e. S about 380,000 to 436,000
RHO = {  # time an iteration, relative to S
    "L2": {"central": 1.094, "slow": 1.222},      # cost.py: the lab's 1.13 to 1.22, shrunk as Route L's
    "M": {"central": 1.37, "slow": 1.37},         # Route L, measured at full scale
    "MW": {"central": 1.37 * 1.10, "slow": 1.37 * 1.25},  # ASSUMED: M plus one raise size in pots of 3+
}
CKPT = 1.04                                       # checkpoints, 4% of training (PLAN.md)
OVER = {  # hours (central, slow), cost.py
    "boot": (0.5, 0.5), "uploads": (0.5, 0.5), "preempt": (0.9, 2.4), "br6": (1.4, 1.8),
    "switches": (0.2, 0.3),
}


def train_h(iters: float, case: str, arm: str) -> float:
    rho = 1.0 if arm == "S" else RHO[arm][case]
    return iters / (S_SPEED[case] / rho) / 3600 * CKPT


def read_h(hand_tables: float = 0.0, fcpa6: float = 0.0, wide: float = 0.0) -> float:
    s = hand_tables * CORE_S["hand_table"] + fcpa6 * CORE_S["fcpa6"] + wide * CORE_S["wide"]
    return s / VCPU / 3600


def stage_reads(n_arms: int, formal: bool) -> float:
    """Readings at one stage of an arm comparison with S plus (n_arms - 1) other arms.

    Each other arm against S (x, and its repeat at the formal stage); every arm against the
    current base, with a repeat at the formal stage (the base gate's own strength reading for
    whichever file is selected); Route L's file (M) against S, reported; the exploiters on every
    trained file and on M's file. The base's exploiter rows are reused when the deals are the ones
    it was read on (m4r's)."""
    n = N_S if formal else N_S0
    others = n_arms - 1
    reads = 2 if formal else 1
    ht = TABLES * (others * n * reads                     # x(Y - S), repeat at the formal stage
                   + n_arms * n * reads                   # every arm against the base
                   + n)                                   # M against S, reported
    files = n_arms + 1                                    # the arms and M's stage file
    return read_h(ht, files * (N_F if formal else N_F0), files * (N_W if formal else N_W0))


def comparison(arms: tuple[str, ...], case: str, last: float = 4.096e9) -> dict[str, float]:
    """Train every arm to `last`; screening reads at each earlier stage from 1,024M, formal at `last`."""
    i = 0 if case == "central" else 1
    tr = sum(train_h(last, case, a) for a in arms)
    early = {4.096e9: 2, 2.048e9: 1}[last]
    rd = stage_reads(len(arms), False) * early + stage_reads(len(arms), True)
    over = OVER["boot"][i] + OVER["uploads"][i] + OVER["preempt"][i] + OVER["br6"][i] + OVER["switches"][i]
    return {"train": tr, "read": rd, "over": over, "total": tr + rd + over}


def main() -> None:
    print("# Item 10: pass probabilities at the formal sizes, costs at measured rates")
    print(f"\nSizes: fcpa6 {N_F:,} deals (SE {SD_F / sqrt(N_F):.2f}), wide-T {N_W:,} "
          f"(SE {SD_W / sqrt(N_W):.2f}), strength {N_S:,} hands a table (SE {SD_S / sqrt(N_S):.2f}).")
    print(f"Taus: fcpa6 {TAU_F}, wide-T {TAU_W}, strength {TAU_S} (item 6's final planning values).")
    te_f_eff = TE_F - Z95 * SD_F / sqrt(N_F)
    te_w_eff = TE_W - Z95 * SD_W / sqrt(N_W)
    print(f"A reading passes fcpa6 when De < {te_f_eff:.2f}, wide-T when De < {te_w_eff:.2f} "
          f"(Mark 3's SD 510: {TE_W - Z95 * 510 / sqrt(N_W):.2f}).")

    section("1. Each condition, by candidate (scenarios for the true values)")
    mu_l2 = (F_MARK3_4096 + R_L2_EARLY * LIMP_PART_F, F_MARK3_4096 + R_L2 * LIMP_PART_F)
    print(f"L2's fcpa6 at 4,096M, Mark 3's +{F_MARK3_4096} plus the lab's L2/M share of Route L's "
          f"limp part ({LIMP_PART_F:.2f}): share {R_L2_EARLY:.2f} gives {mu_l2[0]:.2f}, share "
          f"{R_L2:.2f} (three replicates) gives {mu_l2[1]:.2f}.")
    rows = [
        ("M as trained (L4096, exists; plug-in of its readings)", F_L4096, W_L4096, 0.0, 0.0),
        ("Mark 3's game, a fresh S training at 4,096M", F_MARK3_4096, W_MARK3_4096, TAU_F, TAU_W),
        (f"L2 fresh at 4,096M, fcpa6 {mu_l2[0]:.1f}, wide-T 10", mu_l2[0], 10.0, TAU_F, TAU_W),
        (f"L2 fresh at 4,096M, fcpa6 {mu_l2[1]:.1f}, wide-T 12", mu_l2[1], 12.0, TAU_F, TAU_W),
    ]
    for r in (0.25, 0.5, 0.75):
        mu = F_L4096 - r * LIMP_PART_F
        rows.append((f"M plus a remedy removing {r:.0%} of M's limp part, fcpa6 {mu:.1f}, wide-T 12",
                     mu, 12.0, TAU_F, TAU_W))
    for name, mf, mw, tf, tw in rows:
        pf = p_exploiter(mf, SD_F, N_F, TE_F, tf)
        pw = p_exploiter(mw, SD_W, N_W, TE_W, tw)
        pf0 = p_exploiter(mf, SD_F, N_F0, TE_F, tf)
        pw0 = p_exploiter(mw, SD_W, N_W0, TE_W, tw)
        print(f"- {name}: fcpa6 {pf:.2f}, wide-T {pw:.2f}, both {pf * pw:.2f} "
              f"(at A0's 20,000 / 6,000: {pf0:.2f}, {pw0:.2f}, {pf0 * pw0:.2f})")
    # The remedy's share needed for 0.8 on fcpa6
    need = TE_F - Z95 * SD_F / sqrt(N_F) - 0.8416 * sqrt((SD_F / sqrt(N_F)) ** 2 + TAU_F ** 2)
    print(f"- fcpa6 passes with 0.80 when the true excess is below {need:.2f}: a remedy must remove "
          f"{(F_L4096 - need) / LIMP_PART_F:.0%} of M's limp part ({F_L4096} - {need:.2f}) / "
          f"{LIMP_PART_F:.2f}. The remedies screen's 'closes' bar is half (X3 <= 0.5 X3(M)).")

    section("2. Strength: arm Y selected over a fresh S (x and its repeat, both >= 2.5 SE)")
    tau_pair = sqrt(2) * TAU_S
    print(f"Two fresh trainings: the gap's spread between trainings {tau_pair:.2f} (strength tau "
          f"{TAU_S}, an upper bound). Route L's x4, M over Mark 3's game: +{X4}.")
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        mu = f * X4
        print(f"- true gap {mu:+.2f} ({f:.0%} of x4): P {p_strength_twice(mu, N_S, tau_pair):.2f} "
              f"(the evaluation alone {p_strength_twice(mu, N_S, 0.0):.2f}; at 120,000 hands "
              f"{p_strength_twice(mu, 120_000, tau_pair):.2f})")

    section("3. Selection of L2 over S at 4,096M (rule 1: strength twice, both exploiters)")
    for f in (0.25, 0.5, 0.75, 1.0):
        ps = p_strength_twice(f * X4, N_S, tau_pair)
        for mf, mw in ((mu_l2[0], 10.0), (mu_l2[1], 12.0)):
            pe = p_exploiter(mf, SD_F, N_F, TE_F, TAU_F) * p_exploiter(mw, SD_W, N_W, TE_W, TAU_W)
            print(f"- L2 keeps {f:.0%} of x4, fcpa6 {mf:.1f}, wide-T {mw:.0f}: {ps * pe:.2f}")

    section("4. Costs at measured rates (c4a-highcpu-64, one arm trained at a time)")
    p = PRICE["c4a-highcpu-64"]
    for arms in (("S", "L2"), ("S", "MW"), ("S", "L2", "MW")):
        c, s = comparison(arms, "central"), comparison(arms, "slow")
        print(f"- {' + '.join(arms)} to 4,096M, one seed each, every reading (M4 at the formal "
              f"sizes), BR6: central {c['total']:.1f} h ${c['total'] * p:.1f} (training "
              f"{c['train']:.1f} h, readings {c['read']:.1f} h, other {c['over']:.1f} h); slow "
              f"{s['total']:.1f} h ${s['total'] * p:.1f}")
    f4 = stage_reads(2, True)
    print(f"- M4's readings alone, two arms at the formal sizes: {f4:.2f} h, ${f4 * p:.2f} "
          f"(at A0's sizes {stage_reads(2, False):.2f} h)")
    for arms in (("S", "L2"), ("S", "MW")):
        c = comparison(arms, "central")
        rep = c["train"] + c["read"] + 0.5 + 0.45
        s = comparison(arms, "slow")
        rep_s = s["train"] + s["read"] + 0.5 + 1.2
        cont = train_h(16.384e9 - 4.096e9, "central", arms[1]) + 1.2
        cont_s = train_h(16.384e9 - 4.096e9, "slow", arms[1]) + 1.6
        m1 = 0.5 + sum(train_h(1.024e9, "central", a) for a in arms) + stage_reads(2, False)
        print(f"\n{' + '.join(arms)}:")
        print(f"- minimum: calibration stop ${(0.5 + 0.5) * p:.1f}; futility stop at 1,024M ${m1 * p:.1f}")
        print(f"- a second seed each (only if ambiguous): +${rep * p:.1f} central, +${rep_s * p:.1f} slow")
        print(f"- the selected arm ({arms[1]}) on to 16,384M: +${cont * p:.1f} central, +${cont_s * p:.1f} slow")
        print(f"- expected, the comparison with a second seed 0.4 of the time: "
              f"${(c['total'] + 0.4 * rep) * p:.1f}; with the continuation ${(c['total'] + 0.4 * rep + cont) * p:.1f}")
        print(f"- maximum (slow, a second seed, the continuation): ${(s['total'] + rep_s + cont_s) * p:.1f}")

    section("5. Selection at 2,048M instead of 4,096M (the formal sizes, the same rule)")
    # Mark 3's 2,048M (A0): fcpa6 +1.19, wide-T +4.34. Route L's limp part at 2,048M is not in the
    # repository; the scenarios take it as at 4,096M. M's edge over Mark 3's game at 2,048M:
    # x4 - (Route L's last doubling +0.18) + (Mark 3's +0.92) = 5.35.
    x2 = X4 - 0.18 + 0.92
    f2, w2 = 1.19, 4.34
    mu_l2_2 = (f2 + R_L2_EARLY * LIMP_PART_F, f2 + R_L2 * LIMP_PART_F)
    pf = p_exploiter(f2, SD_F, N_F, TE_F, TAU_F)
    pw = p_exploiter(w2, SD_W, N_W, TE_W, TAU_W)
    print(f"- a fresh S at 2,048M (fcpa6 {f2}, wide-T {w2}): fcpa6 {pf:.2f}, wide-T {pw:.2f}, both {pf * pw:.2f}")
    for mf, mw in ((mu_l2_2[0], w2), (mu_l2_2[1], w2 + 1.57)):
        pf = p_exploiter(mf, SD_F, N_F, TE_F, TAU_F)
        pw = p_exploiter(mw, SD_W, N_W, TE_W, TAU_W)
        print(f"- L2 fresh at 2,048M (fcpa6 {mf:.1f}, wide-T {mw:.1f}): fcpa6 {pf:.2f}, wide-T {pw:.2f}, "
              f"both {pf * pw:.2f}")
        for f in (0.25, 0.5, 0.75):
            ps = p_strength_twice(f * x2, N_S, tau_pair)
            print(f"  - keeping {f:.0%} of M's edge at 2,048M ({f * x2:+.2f}): selected {ps * pf * pw:.2f}")
    for arms in (("S", "L2"), ("S", "MW")):
        c, s = comparison(arms, "central", 2.048e9), comparison(arms, "slow", 2.048e9)
        rep = c["train"] + c["read"] + 0.5 + 0.45
        rep_s = s["train"] + s["read"] + 0.5 + 1.2
        print(f"- {' + '.join(arms)} to 2,048M, the formal reading there, BR6: central "
              f"${c['total'] * p:.1f}, slow ${s['total'] * p:.1f}; a second seed each +${rep * p:.1f} "
              f"central, +${rep_s * p:.1f} slow; expected (second seed 0.4 of the time) "
              f"${(c['total'] + 0.4 * rep) * p:.1f}; slow with a second seed ${(s['total'] + rep_s) * p:.1f}")

    section("6. Smaller steps, for comparison")
    pm = PRICE["c4a-highmem-64"]
    cont_l = train_h(4.096e9, "central", "M") + 0.5 + 0.5 + read_h(2 * TABLES * N_S, N_F, N_W)
    cont_l_s = train_h(4.096e9, "slow", "M") * 1.15 + 0.5 + 1.2 + read_h(2 * TABLES * N_S, N_F, N_W)
    print(f"- Route L's file on to 8,192M from its 4,096M checkpoint (highmem, as Route L), read at the "
          f"formal sizes against R+: central ${cont_l * pm:.1f}, slow ${cont_l_s * pm:.1f}")
    gate = read_h(2 * TABLES * N_S, 2 * N_F, 2 * N_W)
    print(f"- One base gate's readings at the formal sizes, both files on each exploiter: "
          f"{gate:.2f} h, ${gate * p:.2f} (item 6: $0.99 at $1.579 an hour)")


if __name__ == "__main__":
    main()

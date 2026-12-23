"""Item 10's arithmetic: pass chances at the formal sizes against the new base, and costs.

Standard library only; no file is read, every input is a constant below with its source.

    python -I synthesis.py > results/synthesis.txt

The base is M4, Mark 3's 4,096M file (S1b's base candidate since 23 Dec 2026, #311); before that
this script measured against R+ (the version of commit df7d35a). Formal sizes (Kevin, 22 Dec
2026; CLAUDE.md): LBR6-fcpa6 100,000 deals, LBR6-wide-T 22,000, strength 150,000 hands a table,
each read; thresholds unchanged (De + 1.96 SE < Te, Te 10 and 20; strength >= 2.5 SE, read twice
on fresh decks): rule `final` of tools/s1b_bp2/read.py.

Model (item 6, ../lbr6_power/README.md): a condition passes with
P = Phi((Te - 1.96 SE - mu) / sqrt(SE^2 + spread^2)), SE = SD / sqrt(deals). `spread` is how
unsure we are of the file's true excess: 0 if it were known, the SE of the evidence so far for a
file that exists, and tau (between trainings) as well for one not trained yet. Leaving the
evidence's SE out, as this script first did for L4096, makes a coin flip look like a certainty.
Strength: the two reads of one file share its true value v, so P = E_v[Phi((v - 2.5 SE) / SE)^2].
Conditions are taken as independent.
"""
from __future__ import annotations

from math import erf, exp, pi, sqrt


def phi(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


# ---- Sizes, bars ---------------------------------------------------------------------------
N_F, N_W, N_S = 100_000, 22_000, 150_000          # formal sizes (22 Dec)
N_F0, N_W0, N_S0 = 20_000, 6_000, 60_000          # A0's sizes: screening only
TE_F, TE_W, Z95, ZS = 10.0, 20.0, 1.96, 2.5

# ---- Item 6's planning inputs (../lbr6_power/README.md, "The variance inputs") -------------
SD_F, SD_W, SD_S = 478.0, 669.0, 156.0            # a deal / a sqrt(hand a table); Route L's
TAU_F, TAU_W, TAU_S = 1.16, 5.04, 0.66            # final planning taus (wide-T, strength: upper bounds)

# ---- Full-scale readings, (bb/100, SE) ------------------------------------------------------
# De against R+ on A0's deals (17 Dec; experiments.md, "S1b Route L: A0 and the training run")
L_F, L_W = (9.27, 3.38), (11.89, 8.64)            # L4096
M4_F_OLD, M4_W_OLD = (1.25, 2.84), (10.32, 6.59)  # M4
# M4 against R+ on fresh deals at the formal sizes (23 Dec, #311)
M4_F_NEW, M4_W_NEW = (0.00, 1.27), (0.78, 3.52)
X4 = (4.61, 0.45)                                 # L4096 minus M4 at the tables, 120,000 hands a table
# ---- Lab ratio of L2's fcpa6 excess to M's (item 6's three replicates each) -----------------
M_MINUS_S = (7.41, 7.61, 5.77)
L2_MINUS_S = (4.16, 2.89, 4.89)
R_L2 = sum(L2_MINUS_S) / sum(M_MINUS_S)           # 0.574
R_L2_EARLY = 3.52 / 7.51                          # 0.469, the first two replicates'


def against_m4(l_r: tuple, m_old: tuple, m_new: tuple, corr: float | None = None) -> tuple:
    """L4096's excess over M4 (estimate, SE) from three readings: L - R+ and M4 - R+ on the same
    deals (they share R+'s rows, so their errors go together) and M4 - R+ on fresh deals.

    The correlation of the first two isn't in the repository. None takes the SD of L - M4 to be
    that of L - R+ (M4 and R+ are the same game), which fixes it; `corr` sets it directly.
    Least squares: the fresh reading corrects M4's old one, and so part of L's."""
    a, sa = l_r
    b, sb = m_old
    c, sc = m_new
    cov = sb * sb / 2 if corr is None else corr * sa * sb
    beta = cov / (sb * sb)
    m = (b / sb ** 2 + c / sc ** 2) / (1 / sb ** 2 + 1 / sc ** 2)
    vm = 1 / (1 / sb ** 2 + 1 / sc ** 2)
    est = a - beta * (b - m) - m
    return est, sqrt(sa * sa - cov * cov / (sb * sb) + (1 - beta) ** 2 * vm)


def p_exploiter(mu: float, sd: float, n: int, te: float, spread: float) -> float:
    se = sd / sqrt(n)
    return phi((te - Z95 * se - mu) / sqrt(se * se + spread * spread))


def p_strength_twice(mu: float, n: int, spread: float, sd: float = SD_S) -> float:
    """Both reads of one file pass y >= 2.5 SE; the file's true value v ~ N(mu, spread^2)."""
    se = sd / sqrt(n)
    if spread == 0.0:
        return phi((mu - ZS * se) / se) ** 2
    total, k = 0.0, 4001
    lo, hi = mu - 8 * spread, mu + 8 * spread
    step = (hi - lo) / (k - 1)
    for i in range(k):
        v = lo + i * step
        w = exp(-0.5 * ((v - mu) / spread) ** 2) / (spread * sqrt(2 * pi)) * step
        total += w * phi((v - ZS * se) / se) ** 2
    return total


def l4096_test(corr: float | None = None) -> dict:
    """The fresh formal test of L4096 against M4, condition by condition."""
    f = against_m4(L_F, M4_F_OLD, M4_F_NEW, corr)
    w = against_m4(L_W, M4_W_OLD, M4_W_NEW, corr)
    ps = p_strength_twice(X4[0], N_S, X4[1])
    pf = p_exploiter(f[0], SD_F, N_F, TE_F, f[1])
    pw = p_exploiter(w[0], SD_W, N_W, TE_W, w[1])
    return {"fcpa6": f, "wide": w, "p_strength": ps, "p_fcpa6": pf, "p_wide": pw, "p": ps * pf * pw}


def excess_if_passed(mu: float, sd: float, n: int, te: float, spread: float) -> float:
    """The true excess to expect of a file that has just passed (its reading fell under the line)."""
    se = sd / sqrt(n)
    s = sqrt(se * se + spread * spread)
    z = (te - Z95 * se - mu) / s
    return mu - spread * spread / s * exp(-0.5 * z * z) / sqrt(2 * pi) / phi(z)


def section(t: str) -> None:
    print(f"\n## {t}\n")


# ---- Costs: measured rates ------------------------------------------------------------------
PRICE = {"c4a-highcpu-64": 1.60, "c4a-highmem-64": 2.42}   # $/h, Spot + disk (PLAN.md, section 4)
VCPU = 64
# Core-seconds. The exploiters: item 6. Strength: m4r/PREREG.md's 5.0 vCPU-hours for two reads of
# 150,000 hands at seven tables (after #291's faster matches); item 6 had 0.060, from before it.
CORE_S = {"fcpa6": 0.0083, "wide": 0.41, "hand_table": 5.0 * 3600 / (2 * 7 * 150_000)}
ARENA_CORE_S = 3600.0                             # 3M deals (GATE_PROPOSALS_2026-12-22.md)
M4R_HOURS = 24 / 60                               # M4's test, boot to done (experiments.md, #311)
TABLES = 7
S_SPEED = {"central": 410_000, "slow": 330_000}   # it/s, six-lean dense unpruned (PLAN.md); Route L's
#   M ran 278,917 to 318,572 with S / M 1.37 at full scale, i.e. S about 380,000 to 436,000
RHO = {  # time an iteration, relative to S
    "S": {"central": 1.0, "slow": 1.0},
    "SW": {"central": 1.10, "slow": 1.25},        # ASSUMED, as MW
    "L2": {"central": 1.094, "slow": 1.222},      # cost.py: the lab's 1.13 to 1.22, shrunk as Route L's
    "M": {"central": 1.37, "slow": 1.37},         # Route L, measured at full scale
    "MW": {"central": 1.37 * 1.10, "slow": 1.37 * 1.25},  # ASSUMED: M plus one raise size in pots of 3+
}
CKPT = 1.04                                       # checkpoints, 4% of training (PLAN.md)
OVER = {"boot": (0.5, 0.5), "uploads": (0.5, 0.5), "br6": (1.4, 1.8)}  # hours (central, slow), cost.py
PREEMPT_AN_ARM = (0.45, 1.2)                      # cost.py's 0.9 and 2.4 for two arms


def train_h(iters: float, case: str, arm: str) -> float:
    return iters / (S_SPEED[case] / RHO[arm][case]) / 3600 * CKPT


def read_h(hand_tables: float = 0.0, fcpa6: float = 0.0, wide: float = 0.0, arenas: int = 0) -> float:
    s = (hand_tables * CORE_S["hand_table"] + fcpa6 * CORE_S["fcpa6"] + wide * CORE_S["wide"]
         + arenas * ARENA_CORE_S)
    return s / VCPU / 3600


def stage_reads(n_arms: int, formal: bool) -> float:
    """One stage's readings. Every arm against the base (Mark 3's file of the same stage before
    the last), twice at the formal stage; the two arms against each other, if two, as often; every
    arm against Route L's file of the stage, once, reported; both exploiters on every arm and on
    the base, on the same fresh deals; the arena, formal stage only."""
    n = N_S if formal else N_S0
    reads = 2 if formal else 1
    pairs = n_arms * (n_arms - 1) // 2
    ht = TABLES * n * ((n_arms + pairs) * reads + n_arms)
    files = n_arms + 1
    return read_h(ht, files * (N_F if formal else N_F0), files * (N_W if formal else N_W0),
                  n_arms if formal else 0)


def run(arms: tuple[str, ...], case: str) -> dict[str, float]:
    """Train every arm to 4,096M; screening readings at 1,024M and 2,048M, formal at 4,096M."""
    i = 0 if case == "central" else 1
    tr = sum(train_h(4.096e9, case, a) for a in arms)
    rd = 2 * stage_reads(len(arms), False) + stage_reads(len(arms), True)
    over = sum(v[i] for v in OVER.values()) + len(arms) * PREEMPT_AN_ARM[i]
    return {"train": tr, "read": rd, "over": over, "total": tr + rd + over}


def main() -> None:
    print("# Item 10: pass chances at the formal sizes against Mark 3's 4,096M (M4), and costs")
    print(f"\nSizes: fcpa6 {N_F:,} deals (SE {SD_F / sqrt(N_F):.2f}), wide-T {N_W:,} "
          f"(SE {SD_W / sqrt(N_W):.2f}), strength {N_S:,} hands a table (SE {SD_S / sqrt(N_S):.2f}).")
    print(f"A reading passes fcpa6 when De < {TE_F - Z95 * SD_F / sqrt(N_F):.2f}, wide-T when De < "
          f"{TE_W - Z95 * SD_W / sqrt(N_W):.2f}, strength when it is over {ZS * SD_S / sqrt(N_S):.2f}.")

    section("1. A fresh formal test of L4096 against M4")
    for name, corr in (("central: L - M4 as noisy as L - R+", None), ("the old errors unrelated", 0.0),
                       ("the old errors closely related (0.8)", 0.8)):
        t = l4096_test(corr)
        print(f"- {name}: excess fcpa6 {t['fcpa6'][0]:+.1f} +/- {t['fcpa6'][1]:.1f}, wide-T "
              f"{t['wide'][0]:+.1f} +/- {t['wide'][1]:.1f}. P: strength twice {t['p_strength']:.2f}, "
              f"fcpa6 {t['p_fcpa6']:.2f}, wide-T {t['p_wide']:.2f}, all four {t['p']:.2f}")
    print("- fcpa6, if the true excess were known: " + ", ".join(
        f"{mu:+d}: {p_exploiter(mu, SD_F, N_F, TE_F, 0.0):.2f}" for mu in range(3, 11)))
    print("- wide-T, the same: " + ", ".join(
        f"{mu:+d}: {p_exploiter(mu, SD_W, N_W, TE_W, 0.0):.2f}" for mu in (0, 5, 10, 15, 20)))
    dF, sF = l4096_test()["fcpa6"]
    print(f"- If it passes fcpa6, its true excess there is still about "
          f"{excess_if_passed(dF, SD_F, N_F, TE_F, sF):+.1f}: a pass is not a repair")
    r = p_exploiter(L_F[0], SD_F, N_F, TE_F, L_F[1])
    print(f"- Correction: against R+ this script gave fcpa6 {p_exploiter(L_F[0], SD_F, N_F, TE_F, 0.0):.2f} "
          f"by taking {L_F[0]:+} as exact; with its SE of {L_F[1]} it is {r:.2f}.")
    reads = read_h(2 * TABLES * N_S, 2 * N_F, 2 * N_W, 1)
    p = PRICE["c4a-highcpu-64"]
    boot = M4R_HOURS - read_h(2 * TABLES * N_S, 2 * N_F, 2 * N_W)
    slow = M4R_HOURS + boot / 2 + 2 * reads
    print(f"- Cost: readings {reads * VCPU:.1f} vCPU-hours ({reads * 60:.0f} minutes); M4's own test took "
          f"{M4R_HOURS * 60:.0f} minutes, ${M4R_HOURS * p:.2f}. L4096's file is 2.5 times as big and "
          f"fewer shards fit in memory: ${(M4R_HOURS + read_h(arenas=1)) * p:.2f} to ${slow * p:.2f}.")

    section("2. Trees not trained yet, each condition against M4 at 4,096M")
    dF, sF = l4096_test()["fcpa6"]
    dW, sW = l4096_test()["wide"]
    print(f"M's excess over M4 as in section 1: fcpa6 {dF:.1f} +/- {sF:.1f}, wide-T {dW:.1f} +/- {sW:.1f}. "
          "L2 takes the lab's share of both; a remedy removes its share of fcpa6's only.")
    ex = {}
    for name, share, wshare in (("a fresh S", 0.0, 0.0), (f"L2 (share {R_L2_EARLY:.2f})", R_L2_EARLY, R_L2_EARLY),
                                (f"L2 (share {R_L2:.2f})", R_L2, R_L2), ("MW removing 25%", 0.75, 1.0),
                                ("MW removing 50%", 0.5, 1.0), ("MW removing 75%", 0.25, 1.0)):
        pf = p_exploiter(share * dF, SD_F, N_F, TE_F, sqrt(TAU_F ** 2 + (share * sF) ** 2))
        pw = p_exploiter(wshare * dW, SD_W, N_W, TE_W, sqrt(TAU_W ** 2 + (wshare * sW) ** 2))
        ex[name] = pf * pw
        print(f"- {name}: fcpa6 {share * dF:.1f}: {pf:.2f}; wide-T {wshare * dW:.1f}: {pw:.2f}; both {pf * pw:.2f}")
    q = 0.0
    while p_exploiter((1 - q) * dF, SD_F, N_F, TE_F, sqrt(TAU_F ** 2 + ((1 - q) * sF) ** 2)) < 0.8:
        q += 0.001
    print(f"- a remedy passes fcpa6 with 0.80 when it removes {q:.0%} of M's excess (the screen's bar: half)")

    section("3. Strength of a fresh tree over M4, read twice, and the whole test")
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        ps = p_strength_twice(f * X4[0], N_S, sqrt(TAU_S ** 2 + (f * X4[1]) ** 2))
        l2 = [ps * ex[k] for k in ex if k.startswith("L2")]
        print(f"- keeping {f:.0%} of x4 ({f * X4[0]:+.2f}): strength {ps:.2f}; L2 passes all four "
              f"{min(l2):.2f} to {max(l2):.2f}; MW at half {ps * ex['MW removing 50%']:.2f}")

    section("4. Cost of a training run to 4,096M (c4a-highcpu-64), readings and BR6 included")
    for arms in (("MW",), ("L2",), ("MW", "SW"), ("L2", "S")):
        c, s = run(arms, "central"), run(arms, "slow")
        m1 = 0.5 + sum(train_h(1.024e9, "central", a) for a in arms) + stage_reads(len(arms), False)
        on = train_h(12.288e9, "central", arms[0]) + 1.2, train_h(12.288e9, "slow", arms[0]) + 1.6
        print(f"- {' + '.join(arms)}: calibration stop ${1.0 * p:.1f}, stop at 1,024M ${m1 * p:.1f}; central "
              f"{c['total']:.1f} h ${c['total'] * p:.1f} (training {c['train']:.1f} h, readings "
              f"{c['read']:.1f} h); slow {s['total']:.1f} h ${s['total'] * p:.1f}; {arms[0]} on to 16,384M "
              f"+${on[0] * p:.1f} to +${on[1] * p:.1f}; at most ${(s['total'] + on[1]) * p:.1f}")

    section("5. What the order of spending is worth")
    t = l4096_test()
    for what, cost in (("4,096M's leaf tables (about $10)", 10.0),
                       ("the leaf tables and the searcher check (about $10 + $18)", 28.0)):
        print(f"- {what} bought first, then L4096 passes: {t['p']:.2f} x ${cost:.0f} = "
              f"${t['p'] * cost:.1f} expected to be bought again")


if __name__ == "__main__":
    main()

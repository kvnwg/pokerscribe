"""Item 10's arithmetic: pass chances at the formal sizes against the new base, and costs.

Standard library only; no file is read, every input is a constant below with its source.

    python -I synthesis.py > results/synthesis.txt

The base is M4, Mark 3's 4,096M file (S1b's base candidate since 23 Dec 2026, #311); before that
this script measured against R+ (the version of commit df7d35a). The trees are the remedies
screen's (item 5, #302): MW is M with a pot-size raise in pots of three or more, MWI adds
isolation raises that grow with the limpers, L2W and SW are L2 and S with MW's raise; R is the
router, M4 with L4096 answering after an opponent's limp (no training). Formal sizes (Kevin, 22 Dec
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
# ---- The lab, against S at 64M (#302; two trainings an arm, SE over deals of their mean) ----
LAB_DE = {"M": (5.33, 1.04), "MW": (0.81, 1.05), "L2W": (-0.56, 1.00), "SW": (-2.55, 0.95)}  # fcpa6
LAB_DE_M = {"M": (9.16, 1.06), "R": (1.23, 0.44)}  # fcpa6 limping as M does (the exploiter's preflop M)
LAB_T_R = (1.04, 0.85)                            # the router's strength over S
SE_R_OVER_M = 0.85 / 1.29                         # its SE over M's: it plays S's hands exactly
WIDE_SHARE = {"MW": 1.0, "MWI": 1.0, "L2W": 0.57, "SW": 0.0}  # of M's wide-T excess: no arm's total
#   is clearly below M's (#302, one seed, SE 9), so MW and MWI keep all of it; L2W L2's share of
#   fcpa6's (item 6's three replicates)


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
VISITS = {"S": 809, "SW": 813, "L2W": 936, "MI": 1066, "M": 1125, "MW": 1153}  # nodes an iteration, #302
VISITS["MWI"] = VISITS["MI"] * VISITS["MW"] / VISITS["M"]                      # not measured yet
# Route L's 1.37 is 0.985 of M's visits over S's (1.39): at full scale time follows the visits.
# Slow: 10% more for the trees with a larger array than M's (PLAN.md's allowance), 7% for the small.
_PER_VISIT = 1.37 / (VISITS["M"] / VISITS["S"])
RHO = {a: {"central": max(1.0, v / VISITS["S"] * _PER_VISIT),
           "slow": max(1.0, v / VISITS["S"] * _PER_VISIT) * {"S": 1.0, "M": 1.0, "SW": 1.07, "L2W": 1.07}.get(a, 1.10)}
       for a, v in VISITS.items()}
# Counted at 200 buckets (results/sizes_k200.md)
DENSE_GB = {"S": 35.46, "SW": 39.43, "L2W": 41.72, "M": 88.39, "MWI": 99.47, "MW": 122.75}
TURN_STARTS = {"S": 45_999, "SW": 54_829, "L2W": 59_699, "M": 120_922, "MWI": 118_590, "MW": 153_592}
EXPORT_PEAK = 130 / 88.39                         # dense + file + weights over dense (PLAN.md, M)


def machine(arms: tuple[str, ...]) -> str:
    """The 128 GB machine if every arm's export peak fits with 10% to spare, else the 512 GB one."""
    peak = max(DENSE_GB[a] for a in arms) * EXPORT_PEAK
    return "c4a-highcpu-64" if peak < 0.9 * 128 else "c4a-highmem-64"


CKPT = 1.04                                       # checkpoints, 4% of training (PLAN.md)
OVER = {"boot": (0.5, 0.5), "uploads": (0.5, 0.5)}  # hours (central, slow), cost.py
BR6 = (1.4, 1.8)                                  # for M's tree (PLAN.md); by array size on a larger one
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
    br6 = BR6[i] * max(1.0, DENSE_GB[arms[0]] / DENSE_GB["M"])
    over = sum(v[i] for v in OVER.values()) + br6 + len(arms) * PREEMPT_AN_ARM[i]
    h = tr + rd + over
    return {"train": tr, "read": rd, "over": over, "total": h, "usd": h * PRICE[machine(arms)]}


def leaf_tables(arm: str) -> tuple[float, float, float]:
    """Search's leaf tables for a file: hours, $, GB of tables. Mark 3's build took 4.35 h for 45,999
    turn starts; a start of a limping tree costs up to 1.431 times one of Mark 3's (measured on
    Route L's, experiments.md, 17 Dec), and L2W is taken half way."""
    a_start = {"S": 1.0, "SW": 1.0, "L2W": 1.2155}.get(arm, 1.431)
    h = 4.35 * TURN_STARTS[arm] / TURN_STARTS["S"] * a_start
    return h, h * 1.76, 117.8 * TURN_STARTS[arm] / TURN_STARTS["S"]


def excess(arm: str) -> tuple[float, float]:
    """An untrained tree's fcpa6 excess over M4: L4096's, times the lab's share of M's excess that the
    arm keeps. The spread adds that share's own SE, L4096's and tau."""
    dF, sF = l4096_test()["fcpa6"]
    de = LAB_DE["MW" if arm == "MWI" else arm]
    share, se = de[0] / LAB_DE["M"][0], de[1] / LAB_DE["M"][0]
    return share * dF, sqrt((share * sF) ** 2 + (se * dF) ** 2 + TAU_F ** 2)


def router(gain: float, spread: float = 0.0) -> dict:
    """One formal reading of R against M4. Both gate exploiters never limp first, so R plays M4's
    hands against them card for card: De is 0 and both conditions pass untested. `limper` is the
    proposed extra one: fcpa6 with L4096's own preflop, which limps, against R and M4."""
    sd = SD_S * SE_R_OVER_M
    dF, sF = l4096_test()["fcpa6"]
    scale = dF / LAB_DE["M"][0]                   # full scale over the lab, on M's excess
    de = LAB_DE_M["R"][0] * scale
    sd_f = SD_F * 0.62 / 1.50                     # R's SE over M's on the same deals (#302)
    spread_f = sqrt((LAB_DE_M["R"][1] * scale) ** 2 + (LAB_DE_M["R"][0] * sF / LAB_DE["M"][0]) ** 2)
    return {"strength": p_strength_twice(gain, N_S, spread, sd), "bar": ZS * sd / sqrt(N_S),
            "limper": (de, spread_f, sd_f / sqrt(N_F)),
            "p_limper": {te: p_exploiter(de, sd_f, N_F, te, spread_f) for te in (5.0, 10.0)}}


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
    dW, sW = l4096_test()["wide"]
    print("fcpa6: M's excess over M4 (section 1) times the lab's share of it (#302, total De).")
    ex = {}
    for arm in ("MW", "MWI", "L2W", "SW"):
        m, sp = excess(arm)
        ws = WIDE_SHARE[arm]
        pf = p_exploiter(m, SD_F, N_F, TE_F, sp)
        pw = p_exploiter(ws * dW, SD_W, N_W, TE_W, sqrt(TAU_W ** 2 + (ws * sW) ** 2))
        ex[arm] = pf * pw
        note = " (fcpa6 taken as MW's: not read yet)" if arm == "MWI" else ""
        print(f"- {arm}: fcpa6 {m:+.1f} +/- {sp:.1f}: {pf:.2f}; wide-T {ws * dW:+.1f}: {pw:.2f}; both {pf * pw:.2f}{note}")

    section("3. Strength of a fresh tree over M4, read twice, and the whole test")
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        ps = p_strength_twice(f * X4[0], N_S, sqrt(TAU_S ** 2 + (f * X4[1]) ** 2))
        print(f"- keeping {f:.0%} of x4 ({f * X4[0]:+.2f}): strength {ps:.2f}; all four "
              + ", ".join(f"{a} {ps * ex[a]:.2f}" for a in ex if a != "SW" or f == 0.0))

    section("4. Cost of a training run to 4,096M, readings and BR6 included")
    for a in ("MW", "MWI", "L2W", "SW"):
        print(f"- {a}: dense {DENSE_GB[a]:.0f} GB, export peak about {DENSE_GB[a] * EXPORT_PEAK:.0f} GB, "
              f"{machine((a,))}; time an iteration {RHO[a]['central']:.2f} to {RHO[a]['slow']:.2f} times S's")
    for arms in (("MW",), ("MWI",), ("L2W",), ("SW",), ("MWI", "SW")):
        p = PRICE[machine(arms)]
        c, w = run(arms, "central"), run(arms, "slow")
        m1 = 0.5 + sum(train_h(1.024e9, "central", a) for a in arms) + stage_reads(len(arms), False)
        on = train_h(12.288e9, "central", arms[0]) + 1.2, train_h(12.288e9, "slow", arms[0]) + 1.6
        print(f"- {' + '.join(arms)} at ${p:.2f}/h: calibration stop ${1.0 * p:.1f}, stop at 1,024M ${m1 * p:.1f}; "
              f"central {c['total']:.1f} h ${c['usd']:.1f} (training {c['train']:.1f} h, readings {c['read']:.1f} h); "
              f"slow {w['total']:.1f} h ${w['usd']:.1f}; {arms[0]} on to 16,384M +${on[0] * p:.1f} to "
              f"+${on[1] * p:.1f}; at most ${w['usd'] + on[1] * p:.1f}")
    print("- Search's leaf tables afterwards: " + "; ".join(
        "{} {:.1f} h ${:.0f} ({:.0f} GB)".format(a, *leaf_tables(a)) for a in ("S", "SW", "L2W", "MWI", "M", "MW")))

    section("5. The router at full scale: M4, with L4096 after an opponent's limp (no training)")
    r = router(0.0)
    print(f"- Strength bar {r['bar']:.2f} (it plays M4's hands card for card where no opponent limps, so its SE is "
          f"{SE_R_OVER_M:.2f} of a new file's)")
    print("- Strength twice, by the share of x4 that comes from playing opponents' limps: " + ", ".join(
        f"{f:.0%} ({f * X4[0]:+.2f}) {router(f * X4[0])['strength']:.2f}" for f in (0.0, 0.1, 0.15, 0.25, 0.5)))
    print(f"- Strength twice, on the lab's own reading at 64M ({LAB_T_R[0]:+.2f} +/- {LAB_T_R[1]:.2f}): "
          f"{router(*LAB_T_R)['strength']:.2f}")
    d, sp, se = r["limper"]
    print(f"- fcpa6 and wide-T as the gate runs them: De 0 by construction, 1.00 each, nothing tested")
    print(f"- An exploiter that limps (fcpa6 with L4096's preflop), router less M4: {d:+.1f} +/- {sp:.1f} expected, SE "
          f"{se:.2f} at 100,000 deals: passes a bar of 5 with {r['p_limper'][5.0]:.2f}, of 10 with "
          f"{r['p_limper'][10.0]:.2f}")
    extra = read_h(fcpa6=3 * N_F)
    p = PRICE["c4a-highcpu-64"]
    print(f"- Cost: the readings of section 1 plus that exploiter on the router, M4 and L4096 "
          f"(+{extra * VCPU:.1f} vCPU-hours): ${(M4R_HOURS + read_h(arenas=1) + extra) * p:.2f} to "
          f"${(slow + 2 * extra) * p:.2f}")

    section("6. The x4 split as part of a paid reading")
    for rate in (50, 20):
        h = 840_000 / rate / 3600
        print(f"- at {rate} hands a second a process: {h:.1f} core-hours, {h / VCPU * 60:.0f} minutes on 64, "
              f"${h / VCPU * p:.2f}")
    print(f"- with about 10 minutes to fetch the two files, the 1,400 shards and the tables: "
          f"${(840_000 / 50 / 3600 / VCPU + 1 / 6) * p:.2f} to ${(840_000 / 20 / 3600 / VCPU + 1 / 6) * p:.2f}")


if __name__ == "__main__":
    main()

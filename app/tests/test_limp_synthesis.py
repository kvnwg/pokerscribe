"""The limp review's synthesis arithmetic (docs/research/runs/s1b/limp_review/design/synthesis.py):
the pass-chance model, L4096's excess over Mark 3's 4,096M, and the costs against what was paid."""

import importlib.util
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "docs", "research", "runs", "s1b", "limp_review", "design", "synthesis.py")


def load():
    spec = importlib.util.spec_from_file_location("limp_synthesis", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_exploiter_model():
    s = load()
    se = s.SD_F / math.sqrt(s.N_F)
    # A known excess exactly on the line a reading must beat passes half the time; at the limit, 1 in 40.
    assert abs(s.p_exploiter(s.TE_F - 1.96 * se, s.SD_F, s.N_F, s.TE_F, 0.0) - 0.5) < 1e-12
    assert abs(s.p_exploiter(s.TE_F, s.SD_F, s.N_F, s.TE_F, 0.0) - 0.025) < 1e-3
    # Being unsure of the excess lowers a likely pass and raises an unlikely one.
    assert s.p_exploiter(2.0, s.SD_F, s.N_F, s.TE_F, 3.0) < s.p_exploiter(2.0, s.SD_F, s.N_F, s.TE_F, 0.0)
    assert s.p_exploiter(9.0, s.SD_F, s.N_F, s.TE_F, 3.0) > s.p_exploiter(9.0, s.SD_F, s.N_F, s.TE_F, 0.0)


def test_the_strength_condition_read_twice():
    s = load()
    se = s.SD_S / math.sqrt(s.N_S)
    assert abs(s.p_strength_twice(2.5 * se, s.N_S, 0.0) - 0.25) < 1e-12
    rng, hits, n = random.Random(1), 0, 200_000
    for _ in range(n):
        v = rng.gauss(1.0, 0.9)
        hits += rng.gauss(v, se) >= 2.5 * se and rng.gauss(v, se) >= 2.5 * se
    assert abs(s.p_strength_twice(1.0, s.N_S, 0.9) - hits / n) < 0.005


def test_l4096s_excess_over_the_new_base():
    s = load()
    # Without the fresh reading it is the plain difference of the two old ones, as noisy as L - R+.
    est, se = s.against_m4(s.L_F, s.M4_F_OLD, (0.0, 1e9))
    assert abs(est - 8.02) < 1e-6 and abs(se - s.L_F[1]) < 1e-6
    # Unrelated errors: L's own reading less the two readings of the base pooled.
    est, se = s.against_m4((9.0, 3.0), (1.0, 2.0), (3.0, 2.0), corr=0.0)
    assert abs(est - 7.0) < 1e-9 and abs(se - math.sqrt(9 + 2)) < 1e-9
    # Related errors, by simulation: unbiased, with the stated SE.
    rng, sa, sb, sc, corr = random.Random(2), 3.38, 2.84, 1.27, 0.8
    errs = []
    for _ in range(40_000):
        x, y = rng.gauss(0, 1), rng.gauss(0, 1)
        a, b, c = 8 + sa * x, sb * (corr * x + math.sqrt(1 - corr ** 2) * y), rng.gauss(0, sc)
        errs.append(s.against_m4((a, sa), (b, sb), (c, sc), corr)[0] - 8)
    mean = sum(errs) / len(errs)
    sd = math.sqrt(sum((e - mean) ** 2 for e in errs) / len(errs))
    assert abs(mean) < 0.05 and abs(sd - s.against_m4((8, sa), (0, sb), (0, sc), corr)[1]) < 0.05


def test_a_pass_is_not_a_repair():
    s = load()
    (mu, spread), se = s.l4096_test()["fcpa6"], s.SD_F / math.sqrt(s.N_F)
    rng, passed = random.Random(3), []
    for _ in range(200_000):
        v = rng.gauss(mu, spread)
        if rng.gauss(v, se) + 1.96 * se < s.TE_F:
            passed.append(v)
    want = sum(passed) / len(passed)
    assert abs(s.excess_if_passed(mu, s.SD_F, s.N_F, s.TE_F, spread) - want) < 0.05
    assert abs(s.l4096_test()["p_fcpa6"] - len(passed) / 200_000) < 0.005


def test_the_costs_agree_with_what_was_paid():
    s = load()
    # m4r/PREREG.md: 10.5 vCPU-hours for one base test, both files on each exploiter.
    assert abs(s.read_h(2 * s.TABLES * s.N_S, 2 * s.N_F, 2 * s.N_W) * 64 - 10.5) < 0.1
    # Route L trained M to 4,096M for $10.57 with its readings, on a machine at $2.42 an hour (4.4 h).
    assert s.machine(("M",)) == "c4a-highmem-64" and 3.5 < s.train_h(4.096e9, "central", "M") < 4.4
    one, two = s.run(("MWI",), "central"), s.run(("MWI", "SW"), "central")
    assert two["total"] > one["total"] > one["train"] > 0
    assert s.run(("MWI",), "slow")["usd"] > one["usd"]
    # The judged leaf build: 4.35 hours; Route L's tree about 16.4 hours, $28.9 (LAUNCH_FINAL.md).
    assert abs(s.leaf_tables("S")[0] - 4.35) < 1e-9
    assert abs(s.leaf_tables("M")[0] - 16.4) < 0.1 and abs(s.leaf_tables("M")[1] - 28.9) < 0.2


def test_the_machine_holds_the_export():
    s = load()
    # The first draft priced MW on the 128 GB machine, which its export doesn't fit.
    assert s.machine(("MW",)) == s.machine(("MWI",)) == s.machine(("L2W", "MWI")) == "c4a-highmem-64"
    assert s.machine(("L2W",)) == s.machine(("SW",)) == "c4a-highcpu-64"
    assert s.run(("L2W",), "central")["usd"] < s.run(("MWI",), "central")["usd"] < s.run(("MW",), "central")["usd"]


def test_the_router_is_not_tested_by_the_gate():
    s = load()
    r = s.router(0.0)
    assert r["strength"] < 0.001                    # nothing gained, nothing passed
    assert s.router(1.15)["strength"] > s.router(0.46)["strength"]
    assert r["p_limper"][10.0] > r["p_limper"][5.0] > 0.5
    # By simulation: the proposed limping exploiter at a bar of 5.
    de, spread, se = r["limper"]
    rng, n = random.Random(4), 200_000
    hits = sum(rng.gauss(rng.gauss(de, spread), se) + 1.96 * se < 5.0 for _ in range(n))
    assert abs(r["p_limper"][5.0] - hits / n) < 0.005


def test_an_untrained_trees_excess_scales_the_labs():
    s = load()
    m, _ = s.l4096_test()["fcpa6"]
    assert abs(s.excess("M")[0] - m) < 1e-9
    assert s.excess("SW")[0] < s.excess("L2W")[0] < 0 < s.excess("MW")[0] < m
    assert s.excess("MW")[1] > s.TAU_F              # the lab share's own SE is carried

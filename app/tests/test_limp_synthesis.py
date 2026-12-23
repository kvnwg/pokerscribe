"""The limp review's synthesis arithmetic (docs/research/runs/s1b/limp_review/design/synthesis.py):
the pass-probability model matches item 6's, and the reading costs match item 6's measured figure."""

import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "docs", "research", "runs", "s1b", "limp_review", "design", "synthesis.py")


def load():
    spec = importlib.util.spec_from_file_location("limp_synthesis", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_exploiter_model_is_item_6s():
    s = load()
    # A file that exists (tau 0) exactly at the threshold that a reading must beat passes half the time.
    se = s.SD_F / math.sqrt(s.N_F)
    assert abs(s.p_exploiter(s.TE_F - 1.96 * se, s.SD_F, s.N_F, s.TE_F, 0.0) - 0.5) < 1e-12
    # Route L's file, its readings taken as true: fcpa6 about 0.07 at 100,000 deals (projected bound 12.23).
    assert abs(s.p_exploiter(s.F_L4096, s.SD_F, s.N_F, s.TE_F, 0.0) - 0.07) < 0.01
    # The training spread lowers a likely pass and raises an unlikely one.
    assert s.p_exploiter(2.0, s.SD_F, s.N_F, s.TE_F, s.TAU_F) < s.p_exploiter(2.0, s.SD_F, s.N_F, s.TE_F, 0.0)
    assert s.p_exploiter(9.0, s.SD_F, s.N_F, s.TE_F, s.TAU_F) > s.p_exploiter(9.0, s.SD_F, s.N_F, s.TE_F, 0.0)


def test_the_strength_condition_read_twice():
    s = load()
    se = s.SD_S / math.sqrt(s.N_S)
    # With no training spread, two independent reads each pass with Phi((mu - 2.5 SE) / SE).
    assert abs(s.p_strength_twice(2.5 * se, s.N_S, 0.0) - 0.25) < 1e-12
    # With a spread the integral agrees with a coarse direct sum.
    mu, tau = 1.0, 0.9
    got = s.p_strength_twice(mu, s.N_S, tau)
    n, want = 20001, 0.0
    for i in range(n):
        v = mu - 10 * tau + 20 * tau * i / (n - 1)
        w = math.exp(-0.5 * ((v - mu) / tau) ** 2) / (tau * math.sqrt(2 * math.pi)) * (20 * tau / (n - 1))
        want += w * s.phi((v - 2.5 * se) / se) ** 2
    assert abs(got - want) < 1e-6


def test_a_gates_readings_cost_what_item_6_measured():
    s = load()
    hours = s.read_h(2 * s.TABLES * s.N_S, 2 * s.N_F, 2 * s.N_W)
    # Item 6: $0.99 a gate at $1.579 an hour for 64 vCPUs.
    assert abs(hours * 1.579 - 0.99) < 0.03
    # The formal stage costs more than a screening stage, and a third arm adds to both.
    assert s.stage_reads(2, True) > s.stage_reads(2, False)
    assert s.stage_reads(3, True) > s.stage_reads(2, True)
    c = s.comparison(("S", "L2"), "central")
    assert c["total"] > c["train"] > 0
    assert s.comparison(("S", "L2"), "central", 2.048e9)["total"] < c["total"]

"""tools/sequential.py: the group-sequential bars and chances behind rule 1's group-sequential
reading (adopted by Kevin on 3 Dec 2026; `docs/research/runs/sequential/README.md`).

The anchors are published values, not our own output: the Lan-DeMets O'Brien-Fleming bars for
four equal looks at one-sided 0.025 (gsDesign's sfLDOF: 4.3326, 2.9631, 2.3590, 2.0141), the
classic O'Brien-Fleming constants and Pocock's constant for two-sided 0.05 (Jennison and
Turnbull 2000, tables 2.1 and 2.3), and a plain simulation of the random walk.
"""

import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))

import sequential as s  # noqa: E402

FOUR = np.arange(1, 5) / 4


def test_alpha_is_todays_rule():
    assert s.ALPHA == pytest.approx(0.0062097, abs=1e-7)
    assert s.fixed_power(2.5) == pytest.approx(0.5)
    assert s.fixed_power(0.0) == pytest.approx(s.ALPHA)
    assert s.norm_ppf(0.975) == pytest.approx(1.959964, abs=1e-6)


def test_spending_functions_end_at_alpha():
    for f in (s.obf_spending, s.pocock_spending):
        assert f(0.0) == 0.0
        assert f(1.0) == pytest.approx(s.ALPHA, rel=1e-9)
        assert f(0.25) < f(0.5) < f(0.75) < f(1.0)
    # O'Brien-Fleming-type spends almost nothing at the first quarter.
    assert s.obf_spending(0.25) < 1e-4 * s.ALPHA


def test_lan_demets_obrien_fleming_bars_match_gsdesign():
    bars = s.spending_bars(FOUR, alpha=0.025, points=601)
    assert bars == pytest.approx([4.3326, 2.9631, 2.3590, 2.0141], abs=2e-3)


def test_classic_obrien_fleming_constants_match_the_tables():
    # c sqrt(K) / sqrt(K) at the last look: C_B(K, 0.05) two-sided, 2.5% each side.
    for k, c in ((2, 1.977), (4, 2.024), (5, 2.040)):
        assert s.obrien_fleming_bars(k, alpha=0.025, points=401)[-1] == pytest.approx(c, abs=2e-3)


def test_pocock_constant_spends_alpha():
    # C_P(4, 0.05) = 2.361: four looks at that bar pass a gate with no edge 2.5% of the time.
    assert s.run(FOUR, np.full(4, 2.361), 0.0).passes == pytest.approx(0.025, abs=2e-4)


def test_our_design_spends_exactly_alpha_and_ends_near_2_5():
    bars = s.spending_bars(FOUR, points=601)
    assert bars == pytest.approx([5.35, 3.70, 2.96, 2.53], abs=0.01)
    o = s.run(FOUR, bars, 0.0)
    assert o.passes == pytest.approx(s.ALPHA, rel=2e-3)
    assert o.pass_by_look.sum() == pytest.approx(o.passes)
    assert o.stop_by_look.sum() == pytest.approx(1.0, abs=1e-9)
    # A single look is today's rule.
    assert s.spending_bars([1.0])[0] == pytest.approx(2.5, abs=1e-6)


def test_run_matches_a_plain_simulation():
    """The integration against brute force: random walks with drift, read at four looks."""
    rng = np.random.default_rng(7)
    bars = np.array([3.0, 2.6, 2.4, 2.2])  # loose bars, so the chances are large enough to see
    fut = np.array([-np.inf, 0.0, 0.0, -np.inf])
    drift = 1.5
    n = 400_000
    steps = rng.standard_normal((n, 4)) * math.sqrt(0.25) + drift * 0.25
    z = np.cumsum(steps, axis=1) / np.sqrt(FOUR)
    alive = np.ones(n, bool)
    passed = np.zeros(n, bool)
    t_end = np.ones(n)
    for k in range(4):
        up = alive & (z[:, k] >= bars[k])
        down = alive & (z[:, k] < fut[k]) & (k < 3)
        passed |= up
        t_end[up | down] = FOUR[k]
        alive &= ~(up | down)
    o = s.run(FOUR, bars, drift, fut)
    se = math.sqrt(o.passes * (1 - o.passes) / n)
    assert passed.mean() == pytest.approx(o.passes, abs=4 * se)
    assert t_end.mean() == pytest.approx(o.expected_t, abs=4 * t_end.std() / math.sqrt(n))


def test_futility_is_non_binding():
    """A futility stop can only lower the chance of passing, with no edge and with one."""
    bars = s.spending_bars(FOUR, points=401)
    fut = np.array([-np.inf, 0.0, 0.0, -np.inf])
    for drift in (0.0, 2.5):
        assert s.run(FOUR, bars, drift, fut).passes <= s.run(FOUR, bars, drift).passes


def test_inflation_keeps_todays_power():
    bars = s.spending_bars(FOUR, points=401)
    r = s.inflation(FOUR, bars, 2.5, points=401)
    assert 1.0 < r < 1.03
    assert s.run(FOUR, bars, 2.5 * math.sqrt(r), points=401).passes == pytest.approx(0.5, abs=1e-6)


def test_looks_must_rise_to_one():
    with pytest.raises(ValueError):
        s.spending_bars([0.5, 0.9])
    with pytest.raises(ValueError):
        s.spending_bars([0.5, 0.5, 1.0])


def test_median_unbiased_single_look_is_the_plain_estimate():
    estimate = s.median_unbiased([1.0], np.array([2.5]), 0, 3.1, points=201)
    assert estimate == pytest.approx(3.1, abs=1e-6)


def test_stagewise_chance_is_uniform_at_the_true_edge():
    """At the true drift, the chance of a result further up than the one seen is uniform over
    runs, which is what makes the estimate median-unbiased."""
    rng = np.random.default_rng(11)
    bars = s.spending_bars(FOUR, points=301)
    drift = 3.0
    u = []
    for _ in range(600):
        z = np.cumsum(rng.standard_normal(4) * 0.5 + drift * 0.25) / np.sqrt(FOUR)
        k = next(j for j in range(4) if z[j] >= bars[j] or j == 3)
        u.append(s.beyond(FOUR, bars, drift, k, z[k], points=301))
    u = np.array(u)
    assert u.mean() == pytest.approx(0.5, abs=4 * math.sqrt(1 / 12 / len(u)))
    assert (u < 0.5).mean() == pytest.approx(0.5, abs=4 * math.sqrt(0.25 / len(u)))


def test_plan_puts_looks_on_whole_chunks():
    p = s.plan(30_000, 2_000)
    assert p["largest_n"] == 32_000
    assert p["look_after_chunk"] == [4, 8, 12, 16]
    assert p["bars"] == pytest.approx([5.35, 3.70, 2.96, 2.53], abs=0.01)
    q = s.plan(26_800, 1_000)
    assert q["largest_n"] == 28_000 and q["look_deals"][-1] == 28_000
    assert all(b > 2.5 for b in q["bars"])

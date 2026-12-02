"""tools/variance.py: the arena's rows read as the arena wrote them, every estimator built from
them, and control variates that never see a deal's own result.

`data/arena_rows_3max.bin` and `.json` were written by the arena binary (`arena --agents
mixed,mixed-loose --players 3 --deals 40 --seed 3 --stack-bb 20 --threads 1 --rows ...
--out ...`), so the file format is pinned on both sides.
"""

import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))

import variance  # noqa: E402

ROWS = os.path.join(HERE, "data", "arena_rows_3max.bin")
REPORT = os.path.join(HERE, "data", "arena_rows_3max.json")


@pytest.fixture(scope="module")
def match():
    header, rows = variance.load_rows(ROWS)
    return header, rows, variance.Match(header, rows, "fixture")


def test_the_rows_add_up_to_the_arenas_report(match):
    header, rows, m = match
    report = json.load(open(REPORT))
    assert header["fields"][:5] == ["deal", "rotation", "actual", "main", "aivat"]
    assert header["fields"][5:] == ["part:" + k for k in variance.PARTS]
    assert m.deals == 40 and m.replays == 3 and m.players == 3
    mine = next(r for r in report["results"] if r["index"] == header["agent"])
    for samples, figure in (
        (m.deal_mean(m.main), mine["bb_per_100"]),
        (m.deal_mean(m.actual), mine["actual_bb_per_100"]),
        (m.deal_mean(m.aivat), mine["aivat"]["bb_per_100"]),
        (m.deal_mean(m.aivat - m.main), mine["aivat"]["minus_main"]),
        (m.deal_mean(m.aivat - m.actual), mine["aivat"]["minus_actual"]),
    ):
        mean, _ = variance.stats(m.per_100(samples))
        assert mean == pytest.approx(figure, abs=1e-9)
    _, se = variance.stats(m.per_100(m.deal_mean(m.main)))
    assert se == pytest.approx(mine["se"], rel=1e-9)
    # AIVAT is the real chips minus its corrections, hand by hand.
    assert np.allclose(m.aivat, m.actual - m.parts.sum(axis=-1), atol=1e-6)
    # The deal's correction adds up to 0 over a duplicate deal's rotations.
    assert np.allclose(m.parts[:, :, 0].sum(axis=1), 0.0, atol=1e-6)


def test_plain_play_is_the_rotation_plain_play_would_have_used(match):
    _, rows, m = match
    assert m.has_plain
    deals = np.arange(m.deals)
    # The rows are in deal and rotation order, so row deal * 3 + deal % 3 is plain play's hand.
    expected = rows[deals * 3 + deals % 3, 2] / m.places
    assert np.array_equal(m.plain(m.actual), expected)


def test_every_estimator_and_check_is_reported(match):
    *_, m = match
    result = variance.analyse(m, [3.0, 10.0], batches=4)
    names = set(result["estimators"])
    assert {"plain", "plain+equity", "plain+aivat", "duplicate", "main", "aivat"} <= names
    assert {"plain+deal", "plain+deal+cards", "duplicate+cards", "duplicate+cards+own"} <= names
    assert {"cv:main+aivat", "cv:parts", "cv:parts+equity", "cv:plain+parts+equity"} <= names
    first = result["estimators"]["plain"]
    assert first["hands_ratio"] == pytest.approx(1.0)
    assert result["estimators"]["main"]["hands"] == 40 * 3
    assert set(result["checks"]) == {"aivat-main", "aivat-actual", "main-actual"}
    assert set(result["between_seats"]) == {"actual", "main", "aivat"}
    assert all(0.0 <= v < 1.0 for v in result["between_seats"].values())
    text = variance.markdown(result, [3.0, 10.0])
    assert "| aivat |" in text and "aivat-main" in text


def test_hands_for_a_gate():
    # (2.5 x 1000 / 3)^2 hands for an edge of 3 bb/100 with an sd of 1000 bb/100 a hand.
    assert variance.hands_for(1000.0, 3.0) == pytest.approx((2.5 * 1000 / 3) ** 2)


def test_crossfit_weights_never_see_a_deals_own_result():
    rng = np.random.default_rng(1)
    n = 200
    x = rng.normal(size=(n, 2))
    y = 3.0 * x[:, 0] - x[:, 1] + rng.normal(size=n)
    base, _ = variance.crossfit(y, x)
    for i in (0, 1, 57):
        bumped = y.copy()
        bumped[i] += 10.0
        out, _ = variance.crossfit(bumped, x)
        # Deal i's own sample moves by exactly the bump: its weights came from the other half.
        assert out[i] - base[i] == pytest.approx(10.0)
    frozen, w = variance.crossfit(y, x, frozen=np.array([3.0, -1.0]))
    assert np.allclose(frozen, y - x @ np.array([3.0, -1.0]))


def test_crossfit_keeps_the_mean_and_cuts_the_variance():
    # y = effect + a zero-mean term the covariates explain + noise.
    rng = np.random.default_rng(7)
    estimates, raw_sd, cv_sd = [], [], []
    for _ in range(300):
        n = 400
        x = rng.normal(size=(n, 3))
        y = 0.5 + x @ np.array([2.0, 0.0, -1.0]) + rng.normal(size=n)
        out, _ = variance.crossfit(y, x)
        estimates.append(out.mean())
        raw_sd.append(y.std())
        cv_sd.append(out.std())
    se_of_mean = np.std(estimates) / np.sqrt(len(estimates))
    assert abs(np.mean(estimates) - 0.5) < 4 * se_of_mean
    assert np.mean(cv_sd) < 0.5 * np.mean(raw_sd)


def test_part_of_aivat_is_the_real_chips_less_those_corrections(match):
    *_, m = match
    est = variance.estimators(m)
    per_deal = lambda x: m.per_100(m.deal_mean(x))  # noqa: E731
    k = {name: i for i, name in enumerate(variance.PARTS)}
    cards = m.parts[..., k["flop"]] + m.parts[..., k["turn"]] + m.parts[..., k["river"]]
    own = m.parts[..., k["own-preflop"]] + m.parts[..., k["own-postflop"]]
    assert np.allclose(est["duplicate+cards"][0], per_deal(m.actual - cards))
    assert np.allclose(est["duplicate+cards+own"][0], per_deal(m.actual - cards - own))
    plain = lambda x: m.per_100(m.plain(x))  # noqa: E731
    assert np.allclose(est["plain+deal"][0], plain(m.actual - m.parts[..., k["deal"]]))
    assert np.allclose(
        est["plain+deal+cards"][0], plain(m.actual - m.parts[..., k["deal"]] - cards)
    )
    # Every part taken away gives AIVAT itself.
    assert np.allclose(per_deal(m.actual - m.parts.sum(axis=-1)), est["aivat"][0], atol=1e-6)

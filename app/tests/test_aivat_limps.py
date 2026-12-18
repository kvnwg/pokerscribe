"""AIVAT's validation for limp menus (docs/research/runs/variance/limps/): the plans say what
PREREG.md says, every seed is the allocation's, the frozen estimator's hashes are the ones the
approval names, and the summary's figures are built as validate.py builds them."""

import importlib.util
import json
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIMPS = os.path.join(ROOT, "docs", "research", "runs", "variance", "limps")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import seeds  # noqa: E402
import variance  # noqa: E402

ROWS = os.path.join(HERE, "data", "arena_rows_3max.bin")

FROZEN = {
    "engine/crates/arena/src/aivat.rs": "aad5ab6d868c57a6b0a15883cd65263ee759a40e2d4d5b358b9d3a1bea4c8d63",
    "engine/crates/arena/src/luck.rs": "3f2d9f6393ea1d33660bed587a1befef9a822c58e1b94745551f6519d33cf715",
}


def load(name):
    with open(os.path.join(LIMPS, name)) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def summarize():
    spec = importlib.util.spec_from_file_location("limps_summarize", os.path.join(LIMPS, "summarize.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_estimator_named_is_the_frozen_one():
    assert load("limps.json")["estimator"] == FROZEN


def test_the_plans_mirror_the_local_part_arm_by_arm():
    top = load("limps.json")
    assert top["training"] == {
        "players": 6,
        "stack_bb": 100,
        "stages": [1000000, 4000000, 16000000],
        "threads": 4,
    }
    menus = {arm: a["menu"] for arm, a in top["arms"].items()}
    assert menus == {"S": "six-lean", "M": "spec:limp=merged", "E": "spec:limp=all"}
    for arm in "SME":
        plan = load(f"plan-{arm}.json")
        ids = [m["id"] for m in plan["matches"]]
        assert ids == [f"{arm}-{x}" for x in ("X1", "X2", "X3", "X1r", "X2r", "X3r")]
        for m in plan["matches"]:
            assert m["players"] == 6 and m["stack_bb"] == 100 and m["lineup"] == "1,0,0,0,0,0"
            if m["kind"] == "identical":
                assert m["files"] == [f"{arm}/strategy-16000000.bps"] * 2
                assert m["deals"] == 500000 and not m["shared"]
            else:
                assert m["files"] == [f"{arm}/strategy-4000000.bps", f"{arm}/strategy-16000000.bps"]
                assert m["deals"] == 1000000
        assert [m["shared"] for m in plan["matches"]] == [False, False, True] * 2
        assert plan["pairs"] == [[f"{arm}-X2", f"{arm}-X2r"], [f"{arm}-X3", f"{arm}-X3r"]]


def test_every_seed_is_the_allocations_and_none_is_used_twice():
    top = load("limps.json")
    used = [a["train_seed"] for a in top["arms"].values()]
    for arm in "SME":
        used += [m["seed"] for m in load(f"plan-{arm}.json")["matches"]]
    used += list(top["timing"]["seeds"].values())
    for kind in ("agreement", "identical"):
        used += list(top["coverage"][kind]["seeds"].values())
    assert len(used) == len(set(used)) == 3 + 18 + 3 + 6
    reg = seeds.load()
    (alloc,) = [a for a in reg["allocations"] if a["name"] == "s0-1-aivat-limps"]
    lo, hi = alloc["seeds"]
    assert all(lo <= s <= hi for s in used)
    assert seeds.problems(reg) == []


def test_pooling_and_the_deals_ratio(summarize):
    assert summarize.deals_ratio(0.5, 1.0) == pytest.approx(0.25)
    mean, se = summarize.pool([(1.0, 1.0), (3.0, 1.0)])
    assert mean == pytest.approx(2.0) and se == pytest.approx(1 / math.sqrt(2))
    mean, se = summarize.pool([(0.0, 1.0), (4.0, 2.0)])
    assert mean == pytest.approx(0.8) and se == pytest.approx(math.sqrt(0.8))


def test_the_wall_clock_is_the_last_seconds_line(summarize):
    log = "agent 0: +1.2\n12.5 s\nsomething\n301.7 s\n"
    assert summarize.seconds(log) == pytest.approx(301.7)
    assert summarize.seconds("no time here\n") is None


def test_a_matchs_figures_are_validate_pys(summarize):
    from pathlib import Path

    f = summarize.match_figures(Path(ROWS))
    header, rows = variance.load_rows(ROWS)
    m = variance.Match(header, rows, "fixture")
    main = m.per_100(m.deal_mean(m.main))
    aivat = m.per_100(m.deal_mean(m.aivat))
    assert f["deals"] == 40 and f["hands"] == 120
    assert f["aivat-main"] == pytest.approx(variance.stats(aivat - main))
    assert f["ratio"] == pytest.approx((np.std(aivat, ddof=1) / np.std(main, ddof=1)) ** 2)


@pytest.fixture(scope="module")
def explore():
    spec = importlib.util.spec_from_file_location("limps_explore", os.path.join(LIMPS, "explore.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fake_report(seed, d, se, shared=False):
    """A match report with what explore.py reads: the measured agent is index 1."""
    other = {"index": 0, "aivat": {"minus_main": -d / 5, "minus_main_se": se / 5}}
    agent = {"index": 1, "aivat": {"minus_main": d, "minus_main_se": se}}
    return {"config": {"seed": seed, "shared_randomness": shared}, "results": [other, agent]}


def test_the_repeat_reads_the_measured_agent_and_pools_by_inverse_variance(explore, tmp_path, capsys):
    (tmp_path / "validation").mkdir()
    (tmp_path / "explore").mkdir()
    for arm in "SME":
        for mid in ("X2", "X3", "X2r", "X3r"):
            with open(tmp_path / "validation" / f"{arm}-{mid}.json", "w") as f:
                json.dump(fake_report(1, 0.0, 0.3), f)
    # Two repeat matches of arm S, +0.3 with SE 0.3 and +0.6 with SE 0.6: pooled by inverse
    # variance (weights 4 to 1), 0.36 with SE 1 / sqrt(1/0.09 + 1/0.36).
    for name, d, se, shared in (("S-R1", 0.3, 0.3, False), ("S-R2", 0.6, 0.6, True)):
        with open(tmp_path / "explore" / f"{name}.json", "w") as f:
            json.dump(fake_report(7, d, se, shared), f)
    explore.main(tmp_path)
    out = capsys.readouterr().out
    se = 1 / math.sqrt(1 / 0.09 + 1 / 0.36)
    assert f"| repeat, arm S | 2 | +0.360 ± {se:.3f} | {0.36 / se:+.2f} |" in out
    assert "| S-R2 | on | 7 | +0.600 ± 0.600 | +1.00 |" in out
    assert "| first run (agreement), all arms | 12 | +0.000 ± 0.087 | +0.00 |" in out
    assert "no clear repeat (z below +2)" in out


def test_the_pooled_figures_are_the_ones_the_readme_gives(explore, capsys):
    explore.main()
    out = capsys.readouterr().out
    assert "| first run (agreement), all arms | 12 | +0.291 ± 0.089 | +3.27 |" in out
    assert "| repeat, all arms | 12 | +0.022 ± 0.089 | +0.25 |" in out
    assert "| both, all arms | 24 | +0.157 ± 0.063 | +2.49 |" in out
    assert out.rstrip().endswith("no clear repeat (z below +2).")
    readme = (explore.HERE / "README.md").read_text()
    for figure in ("+0.29 ± 0.09", "+0.02 ± 0.09", "+0.16 ± 0.06"):
        assert figure in readme

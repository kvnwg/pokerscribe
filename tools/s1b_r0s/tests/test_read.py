"""tools/s1b_r0s/read.py: the prefix rule, the per-deck sums, the reading and the pilot's rules,
on synthetic shards with known values, and on a run of the job on the stand-in."""
import json
import math
import os
import sys

import pytest

from tools.s1b_r0s import read as R
from tools.s1b_r0s.tests.test_s1b_r0s import ROOT, Setup, done_names, load  # noqa: F401
from tools.s1b_r0s import job as J

sys.path.insert(0, os.path.join(ROOT, "tools"))
import compare  # noqa: E402


def small_cfg():
    cfg = load()
    cfg["tables_run"].update(hands=12, names=["mixed", "stations"],
                             seeds={"mixed": 1301568, "stations": 1301569})
    for c, n in zip(cfg["comparisons"], (12, 6, 6)):
        c["shard_hands"] = n
    return cfg


def value(comp, table, hand):
    """A known replayed value for a hand: deck-level effects plus noise, different by arm."""
    deck = hand // 6
    base = {"b": -0.2, "t": 0.1, "p": 0.12}[comp]
    return base + 0.05 * ((deck * 7 + hand * 3 + len(table) + ord(comp)) % 11 - 5)


def write_shard(folder, cfg, comp, table, k, *, seed=None, done=True, failed=False):
    c = next(x for x in cfg["comparisons"] if x["name"] == comp)
    n = c["shard_hands"]
    first = k * n
    name = f"{J.PREFIX}{comp}-{table}-{k:02d}"
    if failed:
        with open(os.path.join(folder, name + ".failed.json"), "w") as f:
            json.dump({"shard": name}, f)
        return
    hands = range(first, first + n)
    saved = {"args": {"other": R.agent_name(cfg, c["other"]), "base": R.agent_name(cfg, c["base"]),
                      "seed": seed or cfg["tables_run"]["seeds"][table], "first_hand": first,
                      "hands": n, "tables": table},
             "tables": {table: {"resampled": [value(comp, table, h) for h in hands],
                                "decks": [h // 6 for h in hands], "agent": {"decisions": n},
                                "cpu_seconds": 1.0}}}
    with open(os.path.join(folder, name + ".json"), "w") as f:
        json.dump(saved, f)
    if done:
        with open(os.path.join(folder, name + ".done.json"), "w") as f:
            json.dump({"shard": name}, f)


def write_all(folder, cfg, skip=()):
    for c in cfg["comparisons"]:
        for tb in cfg["tables_run"]["names"]:
            for k in range(cfg["tables_run"]["hands"] // c["shard_hands"]):
                if (c["name"], tb, k) not in skip:
                    write_shard(folder, cfg, c["name"], tb, k)


def test_the_figures_are_compares_and_h_pairs_decks(tmp_path):
    cfg = small_cfg()
    write_all(str(tmp_path), cfg)
    got = R.read(cfg, str(tmp_path))
    f = got["figures"]
    for label, comp in (("G = S - R+", "t"), ("R+ - B0", "b"), ("P = S_pf - R+", "p")):
        vals, units = [], []
        for tb in cfg["tables_run"]["names"]:
            vals += [value(comp, tb, h) for h in range(12)]
            units += [(tb, h // 6) for h in range(12)]
        m, se = compare.summary(vals, units)
        assert f[label]["bb100"] == pytest.approx(m) and f[label]["se"] == pytest.approx(se)
    # H: each deck's b sum plus its t sum, the SE from those sums.
    cells = [(sum(value("b", tb, h) + value("t", tb, h) for h in range(6 * d, 6 * d + 6)), 6)
             for tb in cfg["tables_run"]["names"] for d in range(2)]
    n = sum(h for _, h in cells)
    m = sum(x for x, _ in cells) / n
    ss = sum((x - h * m) ** 2 for x, h in cells)
    assert f["H = S - B0"]["bb100"] == pytest.approx(100 * m)
    assert f["H = S - B0"]["se"] == pytest.approx(100 * math.sqrt(ss * 4 / 3) / n)
    assert f["H = S - B0"]["bb100"] == pytest.approx(f["R+ - B0"]["bb100"]
                                                     + f["G = S - R+"]["bb100"])
    assert f["S_pf - S"]["bb100"] == pytest.approx(f["P = S_pf - R+"]["bb100"]
                                                   - f["G = S - R+"]["bb100"])
    assert got["reading"] in ("closes the gap", "falls short", "can't tell")
    assert got["short_of_plan"] == {"b": False, "t": False, "p": False}
    assert got["counts"]["G = S - R+"]["mixed"]["agent"] == {"decisions": 12}


def test_a_stop_is_read_as_a_prefix_and_a_failed_index_is_left_out_everywhere(tmp_path):
    cfg = small_cfg()
    # t: index 1 missing at stations (a stop): only index 0 is read, at both tables.
    # p: index 0 failed twice at mixed: left out at both tables; index 1 still counts.
    write_all(str(tmp_path), cfg, skip={("t", "stations", 1), ("p", "mixed", 0)})
    write_shard(str(tmp_path), cfg, "t", "mixed", 1)            # done at mixed only
    write_shard(str(tmp_path), cfg, "p", "mixed", 0, failed=True)
    got = R.read(cfg, str(tmp_path))
    assert got["shards"]["t"] == {"read": 1, "planned": 2, "failed_left_out": [],
                                  "hands_a_table": 6}
    assert got["shards"]["p"] == {"read": 1, "planned": 2, "failed_left_out": [0],
                                  "hands_a_table": 6}
    assert got["figures"]["G = S - R+"]["hands"] == 12
    assert got["figures"]["H = S - B0"]["hands"] == 12          # t's decks only
    assert got["decks_left_out_of_sums"]["H = S - B0"] == 2     # b's deck 1 at each table
    assert got["figures"]["S_pf - S"]["hands"] == 0             # p deck 1, t deck 0: none shared
    assert got["short_of_plan"]["t"] and got["short_of_plan"]["p"]


def test_a_shard_of_another_run_is_refused(tmp_path):
    cfg = small_cfg()
    write_all(str(tmp_path), cfg, skip={("t", "mixed", 0)})
    write_shard(str(tmp_path), cfg, "t", "mixed", 0, seed=7)
    with pytest.raises(R.ReadError, match="seed"):
        R.read(cfg, str(tmp_path))


def test_fieller_odds_and_the_size_rule():
    got = R.fieller({"bb100": 13.44, "se": 2.0}, 13.44, 2.14)
    assert got["f"] == pytest.approx(1.0) and got["lo"] < 1.0 < got["hi"] and got["bounded"]
    assert not R.fieller({"bb100": 1.0, "se": 1.0}, 1.0, 1.0)["bounded"]
    o = R.odds(-4.9, 4.0)
    assert sum(o.values()) == pytest.approx(1.0)
    assert o["can't tell"] == pytest.approx(0.58, abs=0.01)     # REVIEW.md, S2
    assert o["falls short"] == pytest.approx(0.36, abs=0.01)
    # The lab's 588 bb/100 a hand as a deck's sum (5.88 bb x sqrt(6)): 5,400 hands a table give
    # an SE of 3.02, over 3.0, so the rule gives 6,000 (REVIEW.md, M1).
    sd = 5.88 * math.sqrt(6)
    assert R.projected_se(sd, 5400, 7) == pytest.approx(3.02, abs=0.01)
    assert R.projected_se(sd, 6000, 7) == pytest.approx(100 * sd / (6 * math.sqrt(7000)))
    assert R.size_n(sd, 7) == 6000
    assert R.size_n(1.0, 7) == 3000 and R.size_n(1000.0, 7) == 12000


def test_the_reader_on_a_run_of_the_job(tmp_path):
    """The job on the stand-in, then the reader on its folder: every shard read, the H decks
    paired, nothing left out."""
    s = Setup(str(tmp_path))
    assert s.run().returncode == 0
    got = R.read(s.cfg, s.dir)
    assert {k: v["read"] for k, v in got["shards"].items()} == {"b": 1, "t": 2, "p": 2}
    assert got["figures"]["H = S - B0"]["hands"] == 24
    assert got["decks_left_out_of_sums"] == {"H = S - B0": 0, "H_pf = S_pf - B0": 0,
                                             "S_pf - S": 0}

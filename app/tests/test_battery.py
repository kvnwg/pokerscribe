"""The measurement tools of S0-min item 2 (the roadmap of 2 Dec 2026): the seed registry
(docs/research/seeds.json, tools/seeds.py), the leaderboard's format (tools/leaderboard.py), the
opponent sets beside the tables (tools/simulate.py) and the standard battery (tools/battery.py)
end to end on a tiny run.
"""
import copy
import csv
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import battery
        import leaderboard
        import seeds
        import simulate
    finally:
        sys.path.remove(TOOLS)
    return seeds, leaderboard, simulate, battery


# The seed registry


def test_the_seed_registry_is_sound_and_holds_section_2_4s_block(tools):
    seeds = tools[0]
    reg = seeds.load()
    assert seeds.problems(reg) == []
    assert reg["block"] == [1300001, 1399999] and reg["training_seed"] == 1
    m = reg["milestones"]
    assert m["S0"][0] == 1300001 and m["S1a"][0] == 1301001 and m["S1b"][0] == 1302001
    assert m["search"][0] == 1303001 and m["N0"][0] == 1304001 and m["N3"][1] == 1307999
    assert m["later"][0] == 1310001
    for al in reg["allocations"]:
        assert os.path.isfile(os.path.join(ROOT, al["registered_in"])), al["name"]


def test_the_registry_catches_overlaps_strays_and_missing_fields(tools):
    seeds = tools[0]
    reg = seeds.load()
    bad = copy.deepcopy(reg)
    s1a = reg["milestones"]["S1a"][0]  # numbers worked out, so the scan below doesn't meet them
    bad["allocations"].append(dict(bad["allocations"][0], name="again"))  # overlaps the first
    bad["allocations"].append({"name": "outside", "milestone": "S0", "seeds": [s1a, s1a + 1],
                               "use": "x", "registered_in": "x", "date": "x"})  # in S1a's part
    bad["allocations"].append({"name": "bare", "milestone": "S1a", "seeds": [s1a + 499, s1a + 499]})
    bad["milestones"]["S1b"] = [s1a + 899, s1a + 1999]  # overlaps S1a
    found = "\n".join(seeds.problems(bad))
    assert "the allocations battery-b0-arena and again overlap" in found
    assert "outside: 1301001 to 1301002 is not inside S0's" in found
    assert "bare: no use" in found and "bare: no date" in found
    assert "S1a (1301001 to 1302000) and S1b (1301900 to 1303000) overlap" in found
    assert seeds.check(1300001, 1300064, "battery-b0-arena", reg) == []
    assert seeds.check(1300001, 1300065, "battery-b0-arena", reg)
    assert seeds.check(1, 2, "no such use", reg)
    assert seeds.owner(1300201, reg) == "battery-heldout" and seeds.owner(1300201 + 1, reg) is None


def test_every_seed_of_the_block_written_in_the_repository_is_allocated(tools):
    seeds = tools[0]
    stray = [f for f in seeds.scan() if f[3] is None]
    assert stray == [], "seeds of the block used outside every allocation (docs/research/seeds.json)"
    assert seeds.SEED_USE.search("--seed 1300001").group(1) == "1300001"
    assert seeds.SEED_USE.search("seeds: 1,300,201 to ...").group(1) == "1,300,201"
    assert seeds.SEED_USE.search("seed 13000012") is None  # a longer number isn't one of the block


# The leaderboard's format


def test_a_leaderboard_row_needs_its_figures_paired_and_its_source(tools, tmp_path):
    lb = tools[1]
    good = lb.blank_row(version="x", agent="b0", format="6-max 100bb", status="baseline", date="2026-12-02",
                        b0_set="B0", b0_bb100="0", b0_se="1.5", source="docs/research/experiments.md#Phase 6 + README.md")
    rows = [good,
            lb.blank_row(version="x", status="won", b0_bb100="3", heldout_se="nan", source="nowhere.md"),
            lb.blank_row(version="y", status="pending", source="README.md#no such words anywhere 1300001"),
            lb.blank_row(version="z", status="pending", source="../README.md"),
            lb.blank_row(version="w", status="pending", source=os.path.join(ROOT, "README.md"))]
    found = "\n".join(lb.problems(rows))
    assert "line 2" not in found  # the good row
    assert found.count("is outside the repository") == 2
    for words in ("the version is there twice", "status 'won'", "b0_bb100 and b0_se go together",
                  "b0_bb100 without b0_set", "heldout_se 'nan' is not a number", "nowhere.md is not a file",
                  "README.md has no 'no such words anywhere 1300001'", "line 5 (z): ../", "line 6 (w): /"):
        assert words in found, words
    with pytest.raises(KeyError):
        lb.blank_row(nonsense=1)


def test_writing_a_row_replaces_the_same_version_and_keeps_the_rest(tools, tmp_path):
    lb = tools[1]
    path = str(tmp_path / "board.csv")
    lb.write_row(lb.blank_row(version="a", status="reported", notes="first"), path)
    lb.write_row(lb.blank_row(version="b", status="reported"), path)
    lb.write_row(lb.blank_row(version="a", status="rejected", notes="again, with a comma"), path)
    rows = lb.read(path)
    assert [(r["version"], r["status"], r["notes"]) for r in rows] == [
        ("a", "rejected", "again, with a comma"), ("b", "reported", "")]
    with open(path, newline="") as f:
        assert next(csv.reader(f)) == lb.COLUMNS


# The opponent sets (section 2.6)


def test_the_opponent_sets_sit_beside_the_tables_and_never_overlap(tools):
    sim = tools[2]
    sets = sim.OPPONENT_SETS
    assert sets["training"]["tables"] == sim.TUNING_TABLES
    assert sets["development"]["tables"] == sim.HELD_OUT_TABLES
    # The held-out tables as G4 judged them: S1b keeps them for continuity (section 2.6).
    assert sim.HELD_OUT_TABLES == ("heldout", "regulars", "switchers", "wildcards")
    named = [t for s in sets.values() for t in s["tables"]]
    assert sorted(named) == sorted(sim.TABLES), "every table is in exactly one set"
    assert "never tuning" in sets["development"]["use"]
    # The arena's simple bots, as the engine names them (all training opponents).
    with open(os.path.join(ROOT, "engine", "crates", "arena", "src", "bots.rs")) as f:
        builtin = re.search(r"pub const BUILTIN: \[&str; \d+\] = \[(.*?)\];", f.read(), re.S).group(1)
    assert sim.ARENA_BOTS == tuple(re.findall(r'"([^"]+)"', builtin))


# The standard battery


def test_the_battery_takes_its_seeds_and_tables_from_the_registry_and_the_simulator(tools):
    seeds, _, sim, battery = tools
    assert battery.held_out_tables() == list(sim.HELD_OUT_TABLES)
    for name in (battery.ARENA, battery.ARENA_REPEAT, battery.HELDOUT, battery.HELDOUT_REPEAT, battery.LBR6):
        first, last = seeds.allocation(name)
        assert seeds.load()["milestones"]["S0"][0] <= first <= last
    assert battery.compare_can_seat("blueprint:x.bps") and battery.compare_can_seat("lbr-call")
    assert not battery.compare_can_seat("search:x.bps") and not battery.compare_can_seat("tag")


def test_the_battery_pools_the_held_out_tables_deck_by_deck(tools):
    battery = tools[3]
    save = {"tables": {"t1": {"resampled": [1.0, -1.0, 2.0, 0.0], "decks": [0, 0, 1, 1]},
                       "t2": {"resampled": [0.5, 0.5], "decks": [0, 0]}}}
    r = battery.heldout_reading(save)
    assert r["pooled"]["hands"] == 6 and r["pooled"]["bb_per_100"] == pytest.approx(100 * 3 / 6)
    # Three units (t1 deck 0, t1 deck 1, t2 deck 0) with sums 0, 2, 1 and sizes 2, 2, 2.
    mean = 0.5
    ss = sum((s - 2 * mean) ** 2 for s in (0.0, 2.0, 1.0))
    assert r["pooled"]["se"] == pytest.approx(100 * (ss * 3 / 2) ** 0.5 / 6)
    assert r["tables"]["t2"]["se"] == 0 and r["tables"]["t2"]["z"] is None


def test_the_battery_runs_end_to_end_and_writes_its_row(tools, tmp_path, monkeypatch):
    pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")
    _, lb, sim, battery = tools
    board = str(tmp_path / "board.csv")
    out = tmp_path / "run"
    assert battery.main(["lbr-call", "--version", "tiny", "--deals", "4", "--hands", "12", "--processes", "2",
                         "--jobs", "2", "--out", str(out), "--leaderboard", board,
                         "--source", "docs/research/seeds.json"]) == 0
    result = json.loads((out / "battery.json").read_text())
    assert result["b0_arena"]["seeds"] == [1300001, 1300002] and result["b0_arena"]["illegal_actions"] == 0
    assert result["heldout"]["seed"] == 1300201 and set(result["heldout"]["tables"]) == set(sim.HELD_OUT_TABLES)
    assert result["heldout"]["pooled"]["hands"] == 12 * len(sim.HELD_OUT_TABLES)
    assert "not built" in result["lbr6"]["skipped"]
    (row,) = lb.read(board)
    assert lb.problems([row]) == []
    assert row["version"] == "tiny" and row["status"] == "reported" and row["b0_seeds"] == "1300001-1300002"
    assert row["heldout_seeds"] == "1300201" and row["heldout_hands"] == str(12 * len(sim.HELD_OUT_TABLES))
    assert float(row["heldout_bb100"]) == pytest.approx(result["heldout"]["pooled"]["bb_per_100"], abs=0.006)

    # An agent tools/compare.py can't seat: the arena slot runs, the held-out slot says why not.
    # The repository's own leaderboard (here a stand-in) is never written with a source outside
    # the repository.
    assert battery.main(["tag", "--version", "tiny-tag", "--players", "2", "--deals", "2", "--processes", "1",
                         "--out", str(tmp_path / "tag"), "--leaderboard", board]) == 0
    tag = json.loads((tmp_path / "tag" / "battery.json").read_text())
    assert "can't seat tag" in tag["heldout"]["skipped"] and tag["b0_arena"]["seeds"] == [1300001, 1300001]
    assert [r["version"] for r in lb.read(board)] == ["tiny", "tiny-tag"]
    monkeypatch.setattr(lb, "PATH", board)
    assert battery.main(["tag", "--version", "never", "--players", "2", "--deals", "2", "--processes", "1",
                         "--out", str(tmp_path / "never")]) == 1
    assert [r["version"] for r in lb.read(board)] == ["tiny", "tiny-tag"]

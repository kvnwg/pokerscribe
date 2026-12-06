"""Runs played in shards (tools/shards.py). Each shard plays the hands the whole run plays
there, so the shards' rows put end to end are the whole run's, hand for hand; the merge step on
the shards gives the whole run's figures, and on an unsharded run the figures it printed.

compare.py's shards (`--first-hand`) run here; the arena's (`arena --first-deal`) and lbr6's
(`lbr6 --first-deal`) need those programs (built in CI, python.yml)."""
import json
import math
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")
RELEASE = os.path.join(ROOT, "engine", "target", "release")
# A variant whose hands part from the base at these tables (3 of 36 hands at each).
VARIANT = '{"bet_size": 0.3, "stab": 0.9, "semibluff": false, "value_bet_hu": 0.4}'


@pytest.fixture(scope="module")
def shards():
    sys.path.insert(0, TOOLS)
    try:
        import shards
    finally:
        sys.path.remove(TOOLS)
    return shards


def _run(args):
    out = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout


def _compare(tmp_path, name, hands, first=0, jobs=1, seed=31):
    path = tmp_path / f"{name}.json"
    text = _run([sys.executable, os.path.join(TOOLS, "compare.py"), VARIANT, str(hands),
                 "--tables", "stations,fish247", "--seed", str(seed), "--resample", "2", "--first-hand", str(first),
                 "--jobs", str(jobs), "--save", str(path)])
    return str(path), text


def _close(merged, printed):
    """A figure the merge step computed against one compare.py printed to one decimal."""
    return abs(merged - printed) <= 0.05 + 1e-9


def test_compare_shards_are_the_whole_run_and_merge_to_its_figures(shards, tmp_path):
    whole, text = _compare(tmp_path, "whole", 36)
    parts = [_compare(tmp_path, "a", 12)[0], _compare(tmp_path, "b", 18, first=12, jobs=2)[0],
             _compare(tmp_path, "c", 6, first=30)[0]]
    saved = json.load(open(whole))
    loaded = [json.load(open(p)) for p in parts]
    for table in ("stations", "fish247"):
        w = saved["tables"][table]
        assert w["decks"] == [d for d in range(6) for _ in range(6)]  # a hand from each seat of each deck
        for key in shards.HAND_LISTS:
            joined = sum((p["tables"][table][key] for p in loaded), [])
            assert json.dumps(joined) == json.dumps(w[key]), (table, key)  # NaN as NaN
        assert sum(p["tables"][table]["replayed"] for p in loaded) == w["replayed"] > 0
        for c in shards.COUNTS:
            assert {k: sum(p["tables"][table][c].get(k, 0) for p in loaded) for k in w[c]} == w[c]

    one = shards.merge_tables([whole])
    split = shards.merge_tables(parts)
    for t in ("stations", "fish247"):
        for k in ("difference", "luck_adjusted", "replayed", "replayed_raw"):
            assert split["tables"][t][k]["bb100"] == pytest.approx(one["tables"][t][k]["bb100"], abs=1e-9)
            assert split["tables"][t][k]["se"] == pytest.approx(one["tables"][t][k]["se"], abs=1e-9)
        assert split["tables"][t]["hands"] == 36 and split["tables"][t]["differ"] == one["tables"][t]["differ"]
    for k in ("difference", "luck_adjusted", "replayed"):
        assert split["all"][k]["bb100"] == pytest.approx(one["all"][k]["bb100"], abs=1e-9)
        assert split["all"][k]["se"] == pytest.approx(one["all"][k]["se"], abs=1e-9)

    # The merge of the unsharded run gives the figures it printed (to their one decimal).
    for t in ("stations", "fish247"):
        line = next(x for x in text.splitlines() if x.startswith(t))
        d, de = map(float, re.search(r"difference +([-+]?\d+\.\d) ± +(\d+\.\d)", line).groups())
        assert _close(one["tables"][t]["difference"]["bb100"], d) and _close(one["tables"][t]["difference"]["se"], de)
        ad, ade = map(float, re.search(r"luck-adjusted +([-+]?\d+\.\d) ± +(\d+\.\d)", line).groups())
        assert _close(one["tables"][t]["luck_adjusted"]["bb100"], ad)
        assert _close(one["tables"][t]["luck_adjusted"]["se"], ade)
        i = text.splitlines().index(line)
        rep = next(x for x in text.splitlines()[i:] if "replayed 2 times" in x)
        rs, rse, rr, rre = map(float, re.search(
            r"luck-adjusted +([-+]?\d+\.\d) ± +(\d+\.\d) \(raw +([-+]?\d+\.\d) ± +(\d+\.\d)\)", rep).groups())
        assert _close(one["tables"][t]["replayed"]["bb100"], rs) and _close(one["tables"][t]["replayed"]["se"], rse)
        assert _close(one["tables"][t]["replayed_raw"]["bb100"], rr)
        assert _close(one["tables"][t]["replayed_raw"]["se"], rre)
    line = next(x for x in text.splitlines() if x.startswith("ALL"))
    for name, key in (("difference", "difference"), ("luck-adjusted", "luck_adjusted"),
                      ("replayed 2 times", "replayed")):
        x, se = map(float, re.search(name + r" +([-+]?\d+\.\d) ± +(\d+\.\d)", line).groups())
        assert _close(one["all"][key]["bb100"], x) and _close(one["all"][key]["se"], se), name

    # Refused: a gap, a shard played twice, another seed, a first hand inside a deck.
    with pytest.raises(shards.ShardError, match="missing"):
        shards.merge_tables([parts[0], parts[2]])
    with pytest.raises(shards.ShardError, match="played twice"):
        shards.merge_tables([parts[0], whole])
    other, _ = _compare(tmp_path, "other", 12, first=12, seed=32)
    with pytest.raises(shards.ShardError, match="seed"):
        shards.merge_tables([parts[0], other, parts[2]])
    out = subprocess.run([sys.executable, os.path.join(TOOLS, "compare.py"), "{}", "12", "--first-hand", "3"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 2 and "whole decks" in out.stderr


def _program(name):
    path = os.path.join(RELEASE, name)
    if not os.path.isfile(path):
        pytest.skip(f"the {name} program isn't built (cargo build --release --bin {name} in engine/)")
    return path


def test_arena_shards_merge_to_the_whole_match(shards, tmp_path):
    arena = _program("arena")
    common = ["--agents", "mixed,mixed-loose", "--players", "6", "--seed", "12", "--stack-bb", "20",
              "--threads", "2"]

    def play(name, deals, first=0):
        rows, out = tmp_path / f"{name}.rows", tmp_path / f"{name}.json"
        _run([arena, *common, "--deals", str(deals), "--first-deal", str(first), "--rows", str(rows),
              "--out", str(out)])
        return str(rows), json.load(open(out))

    whole, report = play("whole", 70)
    parts = [play("a", 25)[0], play("b", 39, first=25)[0], play("c", 6, first=64)[0]]
    header, rows = shards.read_arena_rows(whole)
    joined = sum((shards.read_arena_rows(p)[1] for p in parts), [])
    assert joined == rows
    assert header["config"].get("first_deal") is None
    assert shards.read_arena_rows(parts[1])[0]["config"]["first_deal"] == 25

    r = next(x for x in report["results"] if x["index"] == header["agent"])
    for merged in (shards.merge_arena([whole]), shards.merge_arena(parts)):
        assert merged["deals"] == 70 and merged["hands"] == r["hands"]
        assert merged["main"]["bb100"] == pytest.approx(r["bb_per_100"], rel=1e-9, abs=1e-9)
        assert merged["main"]["se"] == pytest.approx(r["se"], rel=1e-9)
        assert merged["actual"]["bb100"] == pytest.approx(r["actual_bb_per_100"], rel=1e-9, abs=1e-9)
        assert merged["actual"]["se"] == pytest.approx(r["actual_se"], rel=1e-9)
        assert merged["aivat"]["bb100"] == pytest.approx(r["aivat"]["bb_per_100"], rel=1e-9, abs=1e-9)
        assert merged["aivat"]["se"] == pytest.approx(r["aivat"]["se"], rel=1e-9)
        assert merged["plain_se"] == pytest.approx(r["plain_se"], rel=1e-9)
    with pytest.raises(shards.ShardError, match="missing"):
        shards.merge_arena([parts[0], parts[2]])


def test_lbr6_shards_merge_to_the_whole_run(shards, tmp_path):
    lbr6 = _program("lbr6")
    common = ["--settings", "fcpa6", "--players", "3", "--seed", "5", "--threads", "2", "--max-runouts", "200",
              "--preflop-boards", "20"]

    def play(name, against, deals, first=0):
        csv, out = tmp_path / f"{name}.csv", tmp_path / f"{name}.json"
        _run([lbr6, "--against", against, *common, "--deals", str(deals), "--first-deal", str(first),
              "--deal-rows", str(csv), "--out", str(out)])
        return str(csv), str(out)

    whole = play("whole", "agent:tag", 16)
    parts = [play("a", "agent:tag", 5), play("b", "agent:tag", 11, first=5)]
    lines = lambda p: open(p).read().splitlines()  # noqa: E731
    assert sum((lines(c)[1:] for c, _ in parts), []) == lines(whole[0])[1:]
    report = json.load(open(whole[1]))
    assert "first_deal" not in report and json.load(open(parts[1][1]))["first_deal"] == 5
    for merged in (shards.merge_lbr6([whole[0]], [whole[1]]),
                   shards.merge_lbr6([c for c, _ in parts], [o for _, o in parts])):
        assert merged["deals"] == 16 and merged["hands"] == report["hands"]
        for k in ("actual", "all_in_equity", "a6", "a6_minus_all_in_equity"):
            assert merged[k]["bb100"] == pytest.approx(report[k]["bb_per_100"], rel=1e-9, abs=1e-9), k
            assert merged[k]["se"] == pytest.approx(report[k]["se"], rel=1e-9), k
        assert merged["a6_hands"] == report["a6_hands"]
        assert merged["illegal_lbr6"] == merged["illegal_opponents"] == 0

    # --minus: another arm on the same deals, the difference deal by deal (S1b's De).
    call = play("call", "agent:call", 16)
    merged = shards.merge_lbr6([c for c, _ in parts], minus=[call[0]])
    rows = [shards.read_lbr6_rows([whole[0]]), shards.read_lbr6_rows([call[0]])]
    d = [(a["all_in_equity"] - b["all_in_equity"]) / a["hands"] for a, b in zip(*rows)]
    mean = sum(d) / len(d)
    se = math.sqrt(sum((x - mean) ** 2 for x in d) / (len(d) - 1) / len(d))
    assert merged["minus"]["all_in_equity"]["bb100"] == pytest.approx(mean, rel=1e-12)
    assert merged["minus"]["all_in_equity"]["se"] == pytest.approx(se, rel=1e-12)
    with pytest.raises(shards.ShardError, match="missing"):
        shards.merge_lbr6([parts[1][0]])


def test_the_searchers_counts_add_up(shards):
    a = {"decisions": 10, "searched": 4, "solves": 7, "heaviest_work": 300, "blueprint_decisions": 6,
         "blueprint_off_tree_share": 0.5, "threads": 2, "clock_ms": 5000.0}
    b = {"decisions": 5, "searched": 2, "solves": 1, "heaviest_work": 900, "blueprint_decisions": 2,
         "blueprint_off_tree_share": 0.0, "threads": 2, "clock_ms": 5000.0}
    s = shards.sum_counts([a, b])
    assert (s["decisions"], s["searched"], s["solves"], s["blueprint_decisions"]) == (15, 6, 8, 8)
    assert s["heaviest_work"] == 900
    assert s["blueprint_off_tree_share"] == pytest.approx(3 / 8)
    assert (s["threads"], s["clock_ms"]) == (2, 5000.0)  # settings, not counts
    with pytest.raises(shards.ShardError, match="threads"):
        shards.sum_counts([a, dict(b, threads=4)])
    # The preflop search's solve times (search lbr6, preflop=two): joined in order.
    s = shards.sum_counts([dict(a, preflop_solve_ms=[3.5, 1.0]), dict(b, preflop_solve_ms=[2.0])])
    assert s["preflop_solve_ms"] == [3.5, 1.0, 2.0]

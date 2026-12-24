"""The readers of the search repairs (docs/research/runs/search_next): the rules of PLAN.md on made-up runs."""
import importlib.util
import json
import random
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "docs/research/runs/search_next"


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("/", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(copies, others, noise=0.1, seed=1, looks=2):
    """One searcher's readings: its score among copies and at the seven tables, the same hands for every run of a seed."""
    rng = random.Random(seed)
    out = []
    for t in ["copies"] + [f"table{k}" for k in range(7)]:
        luck = [[rng.gauss(0, noise) for _ in range(40)] for _ in range(3)]
        score = copies if t == "copies" else others
        hands = lambda level: [[looks * (level + x) for x in street] for street in luck]
        out.append({"table": t, "hand_looks": [[looks] * 40] * 3,
                    "readers": [{"hands": hands(2.0)}, {"hands": hands(score)}]})
    return {"b": out}


def written(tmp_path, runs, part="blind"):
    for share, r in runs.items():
        (tmp_path / f"{part}-{share}-1.json").write_text(json.dumps(r))
    return load("repairs_read").load(tmp_path, part, 1)


def test_the_smallest_share_wins_that_no_bigger_one_clearly_beats(tmp_path):
    read = load("repairs_read")
    runs = written(tmp_path, {"0": run(2.0, -4.0), "0.05": run(1.95, -1.0), "0.1": run(1.9, -0.2), "0.2": run(1.8, -0.25),
                              "0.5": run(1.2, 0.5)})
    # 0.5 is best at the tables, but keeps only 60% among copies; 0.2 isn't better than 0.1.
    assert read.chosen(runs) == "0.1"
    assert not read.bar(runs["0.5"])[1] and read.bar(runs["0.5"])[0]
    fine, kept, failed, _ = read.bar(runs["0.1"])
    assert kept and not fine and len(failed) == 21


def test_a_gain_is_paired_hand_by_hand(tmp_path):
    read = load("repairs_read")
    runs = written(tmp_path, {"0": run(2.0, -4.0, noise=3.0), "0.1": run(1.9, -3.5, noise=3.0)})
    mean, error = read.average(runs["0.1"], runs["0"])
    assert mean == pytest.approx(0.5) and error == pytest.approx(0.0, abs=1e-9)
    assert read.average(runs["0"])[1] > 0.05


def test_runs_on_other_hands_are_refused(tmp_path):
    with pytest.raises(ValueError, match="same hands"):
        written(tmp_path, {"0": run(2.0, -4.0), "0.1": run(1.9, -3.5, looks=3)})


def rivers(tmp_path, losses):
    for n, loss in losses.items():
        spots = [{"table": "stations", "deal": d, "pot": 1000.0, "file": [0.2 + 0.01 * d], "searcher": [loss + 0.001 * d],
                  "seconds": [n / 1e5]} for d in range(20)]
        (tmp_path / f"river-{n}-1.json").write_text(json.dumps({"a_spots": [{"kind": "river3", "spots": spots}]}))
    return load("repairs_read").spots(tmp_path, 1)


def test_more_iterations_stop_paying_under_a_tenth_of_a_big_blind(tmp_path, capsys):
    # A pot of 10 big blinds: 1% of it is 0.1 of a big blind.
    runs = rivers(tmp_path, {4096: 0.14, 32768: 0.035, 65536: 0.02, 131072: 0.012, 200000: 0.011})
    read = load("repairs_read")
    assert list(runs) == [4096, 32768, 65536, 131072, 200000]
    assert read.enough(runs) == 65536
    read.river(tmp_path, 1)
    out = capsys.readouterr().out
    assert "The rule's choice: 65,536" in out and out.count("| fails |") == 1

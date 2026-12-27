"""The longer training's kit (tools/full_size/longer.py): what differs from `five`'s own training and nothing else, that no new file lies on top of `five`, that the time, the
cap and the disk fit together, and that nothing can be launched before the lab's word and the owner's cap."""
import fnmatch
import importlib.util
import json
import os

import pytest

from tools.cloud import settings as cloud
from tools.full_size import finer, kit, longer
from tools.full_size import job as J
from tools.full_size import one_tree as O

HERE = os.path.join(kit.RUNS, "next_tree", "long_training")
EXAMPLE = os.path.join(HERE, "cloud-long-tree-1.env.example")
ROWS = sorted(longer.LIMITS)


def of(row, reading="a page"):
    return {"form": "five", "cards": row[1], "length": row[0], "reading": reading}


def committed(row):
    with open(os.path.join(HERE, "plans", f"{row[0]}-{row[1]}.json"), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(autouse=True)
def tables(monkeypatch):
    """No card tables lie on a test machine: the committed plan says their bytes and sums, and the sums have to be the lab's."""
    own = committed(("four", "flopturn"))["own_tables"]
    assert {t: x["sha256"] for t, x in own["files"].items()} == finer.SUMS["flopturn"]
    monkeypatch.setattr(finer, "tables", lambda f: json.loads(json.dumps(own)))


@pytest.fixture
def example():
    return cloud.load(EXAMPLE, environ={}, require_file=True)


@pytest.mark.parametrize("row", ROWS)
def test_the_committed_plans_are_the_makers_and_the_job_takes_them(row):
    cfg = longer.plan(of(row))
    assert cfg == committed(row)
    longer.launch(of(row))          # the job's own check of a config
    with pytest.raises(SystemExit, match="hasn't said yes"):
        longer.launch(of(row, ""))


@pytest.mark.parametrize("row", ROWS)
def test_only_the_length_and_what_hangs_on_it_differs_from_fives_training(row):
    new, old = longer.plan(of(row)), (finer if row[1] != "k200" else O).plan(of(row))
    t, u = new["training"], old["training"]
    times = {"four": 4, "eight": 8}[row[0]]
    assert t["at"][-1] == times * u["at"][-1] and t["max_iterations"] == t["at"][-1] and all(x % t["round"] == 0 for x in t["at"])
    a, b = t["trainer"]["spec"]["training"], u["trainer"]["spec"]["training"]
    assert a["linear"] == [4 * x for x in b["linear"]] and a["linear"][1] <= t["at"][1]
    assert (a["compact_scale"], a["regret_floor"]) == (25.0, -8e7) and -2 ** 31 / 25 < -8e7        # room below the floor in the engine's whole numbers
    for x in (a, b):
        x.pop("linear"), x.pop("seed"), x.pop("compact_scale"), x.pop("regret_floor")
    for x in (t, u):
        for k in ("at", "max_iterations", "slowest", "slowest_start", "end_by"):
            x.pop(k)
    for x in (new, old):
        x["files"].pop("plain"), x["agents"].pop("plain"), x.pop("kind"), x.pop("about"), x.pop("matches"), x["attack"].pop("seed"), x["attack"]["last"].pop("seed")
    assert (new.pop("stop"), new["attack"].pop("stop")) == ({"p1": 1.5, "p2": 0.75}, {"p1": 5.0, "p2": 5.0}) and new["attack"]["deals"] == 600000
    assert (old.pop("stop"), old["attack"].pop("stop")) == ({"p1": 3.0, "p2": 1.5}, {"p1": 8.0, "p2": 8.0})
    assert new == old


def test_a_healthy_file_stays_and_a_broken_one_ends_the_run():
    """The errors are those that `five`'s own matches had (0.21 and 0.22, fcpa6 0.63)."""
    job = object.__new__(longer.K.J.Job)
    job.cfg = longer.plan(of(("four", "flopturn")))

    def over(label, alone=0.0, other=0.0, more=0.0):
        return job.over(label, {"plain": {"alone": {"bb100": alone, "se": 0.21}, "plain_alone": {"bb100": other, "se": 0.22}}, "attack": {"more": {"bb100": more, "se": 0.63}}})
    assert not over("p1", -0.46, 0.46, 1.7) and not over("p2", -0.46, 0.46, 1.7)      # as far behind as `five`'s own quarter was behind the finished `five`
    assert not over("p1", -2.0) and over("p1", -2.1)["seat"] == "alone" and over("p1", 0, 2.1)["seat"] == "plain_alone"
    assert not over("p2", -1.25) and over("p2", -1.3)["seat"] == "alone" and over("p2", 0, 0, 6.7)["seat"] == "attack" and not over("p2", 0, 0, 6.5)


def test_no_new_file_lies_on_top_of_five(example):
    for row in ROWS:
        cfg = longer.plan(of(row))
        plain = cfg["files"]["plain"]["file"]
        assert plain == f"one-tree-{longer.FIVE}.bps" and plain not in [f"{cfg['kind']}-{x}.bps" for x in cfg["training"]["at"]]
        assert not [p for p in example.artifact_patterns if fnmatch.fnmatch(plain, p)]
        assert all(any(fnmatch.fnmatch(f"{cfg['kind']}-{x}.bps", p) for p in example.artifact_patterns) for x in cfg["training"]["at"])
    seeds = {longer.SEED + i for i in range(5)} | {longer.ATTACKER, longer.OTHER}
    assert len(seeds) == 7 and not seeds & {O.SEED + i for i in range(8)}


@pytest.mark.parametrize("row", ROWS)
def test_the_time_the_cap_and_the_disk_fit_together(row, example):
    slowest, start, end_by, cap = longer.LIMITS[row]
    minutes, rounds = 60 * cap / example.price_per_hour, longer.AT[row[0]][-1]
    after = J.AFTER / 60 + (finer.JOB.LONGER / 60 if row[1] != "k200" else 0)
    assert end_by + after + int(example.BUDGET_MARGIN_MINUTES) <= minutes
    assert longer.ENOUGH <= slowest * 60 * (end_by - 33) / rounds < 1.0 <= 125000 * 60 * (end_by - 33) / rounds        # at the slowest speed that goes on, nine tenths; all at 125,000
    assert start > slowest
    e = {k: int(v) for k, v in longer.env(of(row)).items() if k.endswith("_GB")}
    assert 2 * e["CHECKPOINT_GB"] + e["ARTIFACTS_GB"] + 30 < e["DISK_SIZE_GB"] and e["TRAINER_MEMORY_GB"] + 15 < O.HOLDS["c4a-highcpu-64"]


def test_the_example_is_the_committed_rows_and_eight_times_needs_the_owners_cap(example, monkeypatch, tmp_path):
    f = longer.form()
    with open(EXAMPLE, encoding="utf-8") as x:
        said = dict(line.rstrip("\n").split("=", 1) for line in x if "=" in line and not line.startswith("#"))
    assert f == {**of(("four", "flopturn")), "reading": f["reading"]} and {k: said[k] for k in longer.env(f)} == longer.env(f)
    spec = importlib.util.spec_from_file_location("long_prepare", os.path.join(HERE, "prepare.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    monkeypatch.setattr(longer, "form", lambda: of(("eight", "k200")))
    assert P.settings("1.45").startswith("STOP: the example's cap is $17.00") and P.settings("1.60").startswith("NO LAUNCH")
    assert P.fives("speed (big-tree: 227,144), beside big-tree") == "speed (five: 157,291), beside five"
    with pytest.raises(SystemExit):
        longer.limits(of(("four", "flop")))

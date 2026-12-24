"""A full-size file by the new trainer with 128 hands a deal (tools/hands_file): the config of both
trees, the whole run and a restart on tools/big_tree's stand-in program, and the refusals. What the
two jobs share is tested in tools/big_tree/tests."""
import json
import os

import pytest

from tools.big_tree import job as B
from tools.big_tree import make_config as BMC
from tools.big_tree.tests import test_big_tree as T
from tools.hands_file import job as J
from tools.hands_file import make_config as MC

TREES = sorted(MC.TREES)


class Machine(T.Machine):
    module, plan, python = "tools.hands_file.job", staticmethod(lambda: MC.plan("bigger")), staticmethod(J.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.speed = MC.TREES["bigger"]["speed"]


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


@pytest.mark.parametrize("tree", TREES)
def test_the_plan_is_the_big_trees_with_another_trainer(tree):
    cfg, old, t = MC.plan(tree), BMC.plan(), MC.TREES[tree]
    spec, was = cfg["training"]["trainer"]["spec"], old["training"]["trainer"]["spec"]
    assert spec["training"].pop("every_hand") is True and spec["training"].pop("hands_per_deal") == 128
    for x in (spec, was):
        x["training"].pop("seed"), x["training"].pop("linear")
        x.pop("menu"), x.pop("limp", None)
    assert spec == was
    assert cfg["files"] == old["files"] and cfg["tables"] == old["tables"] and cfg["memory"] == old["memory"]
    # 40 discounts over 27% of the rounds expected. The most rounds are twice those.
    every, end = MC.linear(tree)
    whole = J.points(MC.plan(tree), t["speed"])["at"][3]
    assert end == 40 * every and end / whole == pytest.approx(0.27, abs=0.01)
    assert cfg["training"]["max_iterations"] == pytest.approx(2 * whole, rel=0.01)
    assert t["speed"] == 2 * t["slowest"] or t["speed"] == pytest.approx(2 * t["slowest"], rel=0.02)


def test_the_trees():
    today, bigger = (MC.plan(x)["training"]["trainer"]["spec"] for x in ("today", "bigger"))
    assert today["menu"] == "six-lean" and "limp" not in today
    assert bigger["menu"] == "six-mwi" and bigger["limp"] == "merged"


def test_every_seed_is_this_kits_own():
    seeds = []
    for tree in TREES:
        cfg = MC.plan(tree)
        seeds += [cfg["training"]["trainer"]["spec"]["training"]["seed"], *(c["seed"] for c in cfg["matches"].values())]
    assert sorted(seeds) == [*range(1317441, 1317450), *range(1317451, 1317460)]


@pytest.mark.parametrize("tree", TREES)
def test_the_launchs_config_is_the_plan_with_its_sources(tree):
    cfg = MC.launch(tree)
    assert MC.same_plan(cfg, MC.plan(tree)) and cfg["sources"]["python"] == J.python_sources()
    assert "tools/hands_file/job.py" in J.python_sources() and "tools/big_tree/job.py" in J.python_sources()


def test_the_whole_run(machine):
    r = machine.run(FAKE_TIES="p1=-3,p2=-1,p3=0,p4=0.5")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at = s["points"]["at"]
    assert at == J.points(machine.cfg, machine.speed)["at"]
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"hands-file-{at[3]}.bps"}
    assert (s["format"], s["kind"]) == ("hands-file/1", "hands-file")
    assert [x["both"]["bb100"] for x in s["curve"]] == pytest.approx([-3, -1, 0, 0.5])


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    T.stop_when(machine, lambda: os.path.exists(points) and machine.calls("train"), FAKE_TRAIN_SLEEP=0.7)
    pts = machine.read("points")
    r = machine.run()
    assert r.returncode == 0, r.err
    a, b = machine.calls("train")
    assert machine.read("points") == pts and int(b[0]) >= int(a[0]) and a[1] == b[1]


@pytest.mark.parametrize("change", [
    lambda t: t.pop("every_hand"),
    lambda t: t.update(every_hand=False),
    lambda t: t.pop("hands_per_deal"),
    lambda t: t.update(hands_per_deal=0),
    lambda t: t.update(hands_per_deal=666),
    lambda t: t.update(hands_per_deal=True),
    lambda t: t.pop("dense"),
    lambda t: t.pop("linear"),
])
def test_another_trainer_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg["training"]["trainer"]["spec"]["training"])
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


def test_the_two_jobs_refuse_each_others_configs(machine):
    with pytest.raises(J.Refused):
        B.check_config(machine.cfg)
    cfg = json.loads(json.dumps(machine.cfg))
    cfg["sources"]["python"].pop("tools/hands_file/job.py")
    with pytest.raises(J.Refused, match="sha256s"):
        J.check_config(cfg)

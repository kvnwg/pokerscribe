"""A full-size file by the new trainer with 128 hands a deal (tools/hands_file): the config of both
trees, the whole run and a restart on tools/big_tree's stand-in program, and the refusals. What the
two jobs share is tested in tools/big_tree/tests."""
import importlib.util
import json
import os

import pytest

from tools.big_tree import job as B
from tools.big_tree import make_config as BMC
from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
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
    # At the start only a run at a quarter of the speed stops, after the second file one at half of it.
    assert t["speed"] == pytest.approx(4 * t["slowest"], rel=0.04) and t["speed"] == pytest.approx(2 * t["slowest_again"], rel=0.02)
    assert cfg["again"] == {"slowest": t["slowest_again"], "least_minutes": 30}
    assert all(c["deals"] == 2000000 for c in cfg["matches"].values())


def test_the_trees():
    today, bigger = (MC.plan(x)["training"]["trainer"]["spec"] for x in ("today", "bigger"))
    assert today["menu"] == "six-lean" and "limp" not in today
    assert bigger["menu"] == "six-mwi" and bigger["limp"] == "merged"
    cfg = MC.plan("bigger")
    assert cfg["training"]["minutes"] == [30, 60, 90, 120] and cfg["stop_behind"] == {"p1": 2.0, "p2": 1.25}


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
    r = machine.run(FAKE_TIES="p1=-1.8,p2=-1,p3=0,p4=0.5")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at = s["points"]["at"]
    # A steady speed changes the third and fourth length by no more than the rounding.
    first = s["points"]["first_at"]
    assert first == J.points(machine.cfg, machine.speed)["at"] and at[:2] == first[:2]
    assert at[2:] == pytest.approx(first[2:], rel=0.005) and s["points"]["again"]["iterations_per_second"] == pytest.approx(machine.speed)
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"hands-file-{at[3]}.bps"}
    assert (s["format"], s["kind"]) == ("hands-file/1", "hands-file")
    assert [x["both"]["bb100"] for x in s["curve"]] == pytest.approx([-1.8, -1, 0, 0.5])
    # Three legs of one training, each from the last one's checkpoint, and every file's matches played once.
    assert machine.calls("train") == [["7000000", str(at[0])], [str(at[0]), str(at[1])], [str(at[1]), str(at[3])]]
    games = [tuple(x) for x in machine.calls("arena")]
    assert len(games) == len(set(games)) == 16
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n


@pytest.mark.parametrize("ties, end, legs", [
    ("p1=-2.4,p2=0,p3=0,p4=0", "p1", 1), ("p1=-2.1,p2=-1.5,p3=0,p4=0", "p2", 2),
    ("p1=-2.1,p2=-1.3,p3=-9,p4=-5", None, 3)])      # with an error of 0.05, 2.1 behind isn't clearly over 2
def test_an_early_look_stops_only_a_file_that_is_clearly_behind(machine, ties, end, legs):
    r = machine.run(FAKE_TIES=ties, FAKE_SE=0.1)
    assert r.returncode == 0, r.err
    out, s = machine.read("summary")["outcome"], machine.read("summary")
    assert len(machine.calls("train")) == legs and s["complete"]
    if end:
        assert out["end"] == "stopped early" and out["at"] == end and "exam" not in out
        assert len(s["training"]["files"]) == len(s["curve"]) == legs
    else:
        assert out["end"] == "trained"


def test_the_first_leg_ends_at_the_first_file_in_words_the_engine_takes(machine):
    """The dry run found it: the engine refuses an empty list of stages, and a look at the first file made one."""
    assert machine.run(FAKE_TIES="p1=-4").returncode == 0
    with open(os.path.join(machine.dir, "s1b-bp2-trainer-p1.json")) as f:
        leg = json.load(f)
    assert leg["strategies"] == {"first": leg["until"], "factor": 2} and leg["until"] == machine.read("points")["at"][0]


# --- the speed, read twice ---------------------------------------------------------------------

def test_a_slow_start_costs_the_longest_file_nothing(machine):
    """The start at 0.4 of the real speed: the first two files are short, and the last one is still 120 minutes long."""
    r = machine.run(FAKE_SPEED=62000, FAKE_TRAIN_SPEED=155000, FAKE_TIES="p4=0.5")
    assert r.returncode == 0, r.err
    s, whole = machine.read("summary"), 155000 * 7200
    p = s["points"]
    assert s["outcome"]["end"] == "trained" and p["first_at"][3] == pytest.approx(0.4 * whole, rel=0.01)
    assert p["at"][:2] == p["first_at"][:2] and p["at"][3] == pytest.approx(whole, rel=0.02)
    assert p["at"][2] - p["at"][1] == pytest.approx((p["at"][3] - p["at"][1]) / 2, abs=250000)
    assert p["again"]["iterations_per_second"] == pytest.approx(155000) and not p["again"]["at_the_most"]
    assert [x["iterations"] for x in s["training"]["files"]] == p["at"]
    assert s["outcome"]["exam"] == f"hands-file-{p['at'][3]}.bps"
    n = len(machine.calls("train"))
    assert machine.run().returncode == 0 and machine.read("points") == p and len(machine.calls("train")) == n


def test_a_fast_start_leaves_the_last_files_their_time(machine):
    """The start at 1.6 times the real speed: the first two files took 96 minutes, and 30 more are left, not 24."""
    assert machine.run(FAKE_SPEED=248000, FAKE_TRAIN_SPEED=155000).returncode == 0
    p = machine.read("points")
    assert p["again"]["minutes_so_far"] == pytest.approx(96, rel=0.01) and p["again"]["minutes_left"] == 30
    assert p["at"][3] - p["at"][1] == pytest.approx(155000 * 1800, abs=250000) and p["at"][3] < p["first_at"][3]


def test_a_start_over_the_most_rounds_is_no_reason_to_stop(machine):
    r = machine.run(FAKE_SPEED=400000)
    assert r.returncode == 0, r.err
    p, most = machine.read("points"), machine.cfg["training"]["max_iterations"]
    assert p["first_at"][3] == p["at"][3] == most and p["again"]["at_the_most"]


@pytest.mark.parametrize("start, later, end", [(39000, 155000, "the start"), (41000, 77000, "p2"), (41000, 79000, None)])
def test_a_run_that_is_too_slow_ends_and_is_not_started_again(machine, start, later, end):
    r = machine.run(FAKE_SPEED=start, FAKE_TRAIN_SPEED=later)
    assert r.returncode == 0, r.err                 # an exit of its own would be a crash to the machine, and start again
    s = machine.read("summary")
    if end is None:
        assert s["outcome"]["end"] == "trained"
        return
    slowest, speed = {"the start": (40000, start), "p2": (78000, later)}[end]
    assert s["complete"] and s["outcome"] == {"end": "stopped early", "at": end, "speed": pytest.approx(speed), "slowest": slowest}
    assert len(machine.calls("train")) == (0 if end == "the start" else 2)
    text = prepare().result(machine.dir)
    assert f"STOPPED EARLY at {end}: {speed:,} iterations/s, the plan needs {slowest:,}" in text and "For the exam" not in text


def test_without_the_second_files_clock_the_lengths_stay(machine):
    assert machine.run(FAKE_LOSE_MACHINE=2, FAKE_SPEED=62000, FAKE_TRAIN_SPEED=155000).returncode != 0
    r = machine.run(FAKE_TRAIN_SPEED=155000)
    assert r.returncode == 0, r.err
    p = machine.read("points")
    assert p["again"] is None and p["at"] == J.points({**machine.cfg, "training": {**machine.cfg["training"], "trainer": {
        "spec": {"training": {"linear": [1, 1]}}}}}, 62000)["at"]
    assert "lengths stay" in r.err or "stay as they were" in r.err


def test_the_lengths_set_again(machine):
    cfg = machine.cfg
    files = [{"train_seconds": 1800}, {"train_seconds": 3600}]
    new = J.lengths_again(cfg, [100000000, 380000000, 1, 2], files)
    assert new["at"] == [100000000, 380000000, 660000000, 940000000]        # 280 million in half an hour, an hour left
    assert J.lengths_again(cfg, [100000000, 380000000], [{"train_seconds": None}, files[1]]) is None
    for bad in (None, {"slowest": 78000}, {"slowest": 39000, "least_minutes": 30}, {"slowest": 78000, "least_minutes": 61},
                {"slowest": 78000, "least_minutes": 0}):
        with pytest.raises(J.Refused, match="again"):
            J.check_config({**cfg, "again": bad})


def test_a_machine_lost_during_a_look_plays_only_what_is_missing(machine):
    machine.cfg["matches"]["p2a"].update(deals=40, shard_deals=2)
    T.stop_when(machine, lambda: len(machine.calls("arena")) > 3)
    r = machine.run()
    assert r.returncode == 0, r.err
    assert [x[0] for x in machine.calls("train")][:1] == ["7000000"] and len(machine.calls("train")) == 3
    games = [tuple(x) for x in machine.calls("arena")]
    assert len(games) - len(set(games)) <= 4        # at most what was being played on the four cores


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    T.stop_when(machine, lambda: os.path.exists(points) and machine.calls("train"), FAKE_TRAIN_SLEEP=0.7)
    pts = machine.read("points")
    r = machine.run(FAKE_SPEED=machine.speed // 3, FAKE_TRAIN_SPEED=machine.speed)      # the start isn't read again
    assert r.returncode == 0, r.err
    a, b = machine.calls("train")[:2]
    assert machine.read("points")["first_at"] == pts["at"] and int(b[0]) >= int(a[0]) and a[1] == b[1]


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


@pytest.mark.parametrize("looks", [None, {"p4": 1.0}, {"p2": 0}, {"p5": 1}])
def test_looks_that_make_no_sense_are_refused(machine, looks):
    machine.cfg["stop_behind"] = looks
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


def test_the_two_jobs_refuse_each_others_configs(machine):
    with pytest.raises(J.Refused):
        B.check_config(machine.cfg)
    cfg = json.loads(json.dumps(machine.cfg))
    cfg["sources"]["python"].pop("tools/hands_file/job.py")
    with pytest.raises(J.Refused, match="sha256s"):
        J.check_config(cfg)


# --- the launch's small steps ------------------------------------------------------------------

FOLDER = os.path.join(T.ROOT, "docs", "research", "runs", "trainer_hands", "full_size")


def prepare():
    spec = importlib.util.spec_from_file_location("hands_file_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "hands-file.json")) as f:
        assert json.load(f) == MC.plan(prepare().TREE)


def test_the_settings_step_fills_in_the_account_and_passes_the_cloud_tools_own_check(tmp_path):
    prep = prepare()
    with open(tmp_path / "cloud-fast64.env", "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)) == "ready"
    s = cloud.load(str(tmp_path / "cloud-hands-file.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "hands-file-1")
    assert s.BUDGET_USD == 7.0 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
    # A Spot stop keeps the disk, and recover starts the same machine again; only a normal end deletes both.
    assert s.TERMINATION_ACTION == "STOP" and s.RECREATE_AFTER_FAILED_STARTS == 30 and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_PYTHON_MODULE == "tools.hands_file.job"
    assert {"log.jsonl", "stages.jsonl", "hands-file-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert MC.same_plan(cfg, MC.plan(prep.TREE)) and cfg["sources"]["python"] == J.python_sources()
    assert "stop" in prep.settings(str(tmp_path))       # never written over


def test_the_result_in_words(machine):
    assert machine.run(FAKE_TIES="p1=-4", FAKE_SE=0.1).returncode == 0
    text = prepare().result(machine.dir)
    assert "STOPPED EARLY at p1: -4.00 ± 0.05 beside R4, the plan allows -2.00" in text and "DONE" not in text


@pytest.mark.parametrize("last, asks", [(-0.6, True), (-0.55, False), (0.3, False)])
def test_a_last_file_that_is_behind_goes_to_the_owner_before_the_exam(machine, last, asks):
    assert machine.run(FAKE_TIES=f"p4={last}").returncode == 0
    text = prepare().result(machine.dir)
    assert "For the exam: hands-file-" in text and ("NO EXAM before the owner has seen" in text) is asks


def test_every_launch_command_stands_alone():
    text = open(os.path.join(FOLDER, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 9
    assert all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)

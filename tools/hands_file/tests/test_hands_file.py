"""A full-size file by the new trainer with 128 hands a deal (tools/hands_file): the config of both
trees, the whole run and a restart on tools/big_tree's stand-in program, and the refusals. What the
two jobs share is tested in tools/big_tree/tests."""
import importlib.util
import json
import os
import shutil

import pytest

from tools.big_tree import job as B
from tools.big_tree import make_config as BMC
from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
from tools.hands_file import job as J
from tools.hands_file import make_config as MC
from tools.many_cores import job as S
from tools.many_cores import make_config as SMC

TREES = sorted(MC.TREES)
# The speed test's numbers, these tests' own: whatever the real ones will be, nothing here changes.
AS_PLANNED = {"test": "1" * 40, "verdict": "train", "threads": 64, "merge_every": 64, "written_first": False, "speed": 155000}
OTHERS = {**AS_PLANNED, "verdict": "ask", "threads": 48, "merge_every": 16, "written_first": True, "speed": 100000}


class Machine(T.Machine):
    module, plan, python = "tools.hands_file.job", staticmethod(lambda: MC.plan("bigger", AS_PLANNED)), staticmethod(J.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.speed = AS_PLANNED["speed"]


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


@pytest.mark.parametrize("n", [AS_PLANNED, OTHERS])
@pytest.mark.parametrize("tree", TREES)
def test_the_plan_is_the_big_trees_with_another_trainer(tree, n):
    cfg, old, t = MC.plan(tree, n), BMC.plan(), MC.TREES[tree]
    new, before = cfg["training"]["trainer"], old["training"]["trainer"]
    # The threads share the busiest rows in the way that the speed test timed. The test's four numbers go where they belong.
    assert new.pop("sharing") == {"patient": True, "merge_every": n["merge_every"]} and new.pop("written_first") is n["written_first"]
    spec, was = new["spec"], before["spec"]
    assert spec["training"].pop("every_hand") is True and spec["training"].pop("hands_per_deal") == 128
    assert spec["training"].pop("threads") == n["threads"] and was["training"].pop("threads") == cfg["training"]["cores"] == 64
    for x in (spec, was):
        x["training"].pop("seed"), x["training"].pop("linear")
        x.pop("menu"), x.pop("limp", None)
    assert new == before
    assert cfg["files"] == old["files"] and cfg["tables"] == old["tables"] and cfg["memory"] == old["memory"]
    # 40 discounts over 27% of the rounds expected. The most rounds are twice those.
    every, end = MC.linear(tree, n)
    speed = MC.expected(tree, n)
    assert speed == (220000 if tree == "today" else n["speed"])
    whole = J.points(MC.plan(tree, n), speed)["at"][3]
    assert end == 40 * every and end / whole == pytest.approx(0.27, abs=0.02)
    assert cfg["training"]["max_iterations"] == pytest.approx(2 * whole, rel=0.01)
    # One floor for the speed, at the start and after the second file: half of what the plan was made for.
    assert cfg["training"]["slowest"] == cfg["again"]["slowest"] == t["slowest"] == {"today": 110000, "bigger": 78000}[tree]
    assert cfg["again"]["least_minutes"] == 30 and all(c["deals"] == 2000000 for c in cfg["matches"].values())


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
    cfg = MC.launch(tree, OTHERS)
    assert MC.same_plan(cfg, MC.plan(tree, OTHERS)) and cfg["sources"]["python"] == J.python_sources()
    assert "tools/hands_file/job.py" in J.python_sources() and "tools/big_tree/job.py" in J.python_sources()


def test_the_whole_run(machine):
    machine.cfg["training"]["trainer"]["written_first"] = True
    machine.cfg["training"]["trainer"]["spec"]["training"]["threads"] = 62
    r = machine.run(FAKE_TIES="p1=-1.8,p2=-1,p3=0,p4=0.5")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["speed"]["threads"] == 62 and s["training"]["cores"] == 64         # the hours count the machine, not the threads
    for leg in ("start", "p1", "p2", "p4"):         # every start of the trainer is told how to share, and where its memory comes from
        with open(os.path.join(machine.dir, f"s1b-bp2-trainer-{leg}.json")) as f:
            x = json.load(f)
        assert (x["sharing"], x["written_first"], x["spec"]["training"]["threads"]) == ({"patient": True, "merge_every": 64}, True, 62)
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
    """The start at 0.52 of the real speed: the first two files are short, and the last one is still 120 minutes long."""
    r = machine.run(FAKE_SPEED=80600, FAKE_TRAIN_SPEED=155000, FAKE_TIES="p4=0.5")
    assert r.returncode == 0, r.err
    s, whole = machine.read("summary"), 155000 * 7200
    p = s["points"]
    assert s["outcome"]["end"] == "trained" and p["first_at"][3] == pytest.approx(0.52 * whole, rel=0.01)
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


@pytest.mark.parametrize("start, later, end", [(77000, 155000, "the start"), (79000, 77000, "p2"), (79000, 79000, None)])
def test_a_run_that_is_too_slow_ends_and_is_not_started_again(machine, start, later, end):
    r = machine.run(FAKE_SPEED=start, FAKE_TRAIN_SPEED=later)
    assert r.returncode == 0, r.err                 # an exit of its own would be a crash to the machine, and start again
    s = machine.read("summary")
    if end is None:
        assert s["outcome"]["end"] == "trained"
        return
    slowest, speed = 78000, {"the start": start, "p2": later}[end]
    assert s["complete"] and s["outcome"] == {"end": "stopped early", "at": end, "speed": pytest.approx(speed), "slowest": slowest}
    assert len(machine.calls("train")) == (0 if end == "the start" else 2)
    text = prepare().result(machine.dir)
    assert f"STOPPED EARLY at {end}: {speed:,} iterations/s, the plan needs {slowest:,}" in text and "For the exam" not in text


def test_without_the_second_files_clock_the_lengths_stay(machine):
    assert machine.run(FAKE_LOSE_MACHINE=2, FAKE_SPEED=80000, FAKE_TRAIN_SPEED=155000).returncode != 0
    r = machine.run(FAKE_TRAIN_SPEED=155000)
    assert r.returncode == 0, r.err
    p = machine.read("points")
    assert p["again"] is None and p["at"] == J.points({**machine.cfg, "training": {**machine.cfg["training"], "trainer": {
        "spec": {"training": {"linear": [1, 1]}}}}}, 80000)["at"]
    assert "lengths stay" in r.err or "stay as they were" in r.err


def test_the_lengths_set_again(machine):
    cfg = machine.cfg
    files = [{"train_seconds": 1800}, {"train_seconds": 3600}]
    new = J.lengths_again(cfg, [100000000, 380000000, 1, 2], files)
    assert new["at"] == [100000000, 380000000, 660000000, 940000000]        # 280 million in half an hour, an hour left
    assert J.lengths_again(cfg, [100000000, 380000000], [{"train_seconds": None}, files[1]]) is None
    for bad in (None, {"slowest": 78000}, {"slowest": 77000, "least_minutes": 30}, {"slowest": 78000, "least_minutes": 61},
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
    lambda t: t.update(threads=65),
    lambda t: t.update(threads=31),
    lambda t: t.update(threads=62.0),
])
def test_another_trainer_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg["training"]["trainer"]["spec"]["training"])
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


@pytest.mark.parametrize("change", [
    lambda t: t.pop("sharing"),             # the first start's way, a quarter of the speed on 64 cores
    lambda t: t.update(sharing={"patient": True}),
    lambda t: t.update(sharing={"patient": False, "merge_every": 64}),
    lambda t: t.update(sharing={"patient": True, "merge_every": 0}),
    lambda t: t.pop("written_first"),
    lambda t: t.update(written_first=None),
])
def test_a_training_that_shares_as_the_first_start_did_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg["training"]["trainer"])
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


def speeds(rates, fresh=(100000, 90000), lost=0, merge=()):
    """The speed test's own record, by its own reader. ``rates``: the new way's, by threads. ``fresh``: a start with its memory written first, and without.
    ``merge``: merging every 16, 8 and 64 rounds, if that was timed."""
    cfg = SMC.plan()
    legs = {("new-written", f"new-{n}"): (n, x) for n, x in rates.items()}
    legs.update({("new-written", "fresh"): (64, fresh[0]), ("new", "new-64"): (64, fresh[1])})
    lines = [{"event": "speed", "start": a, "leg": b, "threads": n, "rounds_per_second": x} for (a, b), (n, x) in legs.items()]
    lines += [{"event": "speed", "start": a, "leg": b, "threads": 64, "merge_every": n, "rounds_per_second": x}
              for (a, b), n, x in zip(cfg["read"]["merge"], (16, 8, 64), merge)]
    lines.append({"event": "updates", "start": "count", "added": {"regrets": 10, "strategies": 10}, "lost": {"regrets": lost, "strategies": 0.0}})
    return {"build": "2" * 40, "complete": True, "outcome": S.reading(cfg, lines)}


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """prepare.py on copies of the two committed files that it writes."""
    prep = prepare()
    monkeypatch.setattr(MC, "NUMBERS", str(tmp_path / "speed-test.json"))
    for x in ("LAUNCH.md", "cloud-hands-file-2.env.example"):
        shutil.copy(os.path.join(FOLDER, x), tmp_path)
    prep.HERE = prep.B.HERE = str(tmp_path)
    prep.conf = tmp_path / "conf"
    prep.conf.mkdir()
    (prep.conf / "cloud-fast64.env").write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")

    def write(x):
        (tmp_path / "many-cores-summary.json").write_text(json.dumps(x))
        return prep.numbers(str(tmp_path))
    prep.write = write
    return prep


@pytest.mark.parametrize("rates, merge, fresh, want, says", [
    ({64: 171000, 62: 170000, 48: 150000, 32: 100000}, (168000, 160000, 171000), (100000, 90000), (62, 16, True, 170000),
     "wrote 62 threads that merge every 16 rounds, memory written first: yes, 170,000"),
    ({64: 99000, 62: 98000, 48: 97500, 32: 70000}, (90000, 91000), (90000, 90000), (48, 64, False, 100000), "ASK THE OWNER FIRST"),
])
def test_the_speed_tests_four_numbers_go_in(kit, rates, merge, fresh, want, says):
    assert says in kit.write(speeds(rates, fresh, merge=merge))
    n = MC.numbers()
    assert (n["threads"], n["merge_every"], n["written_first"], n["speed"], n["test"]) == (*want, "2" * 40)
    cfg = MC.plan("bigger")
    assert cfg["training"]["trainer"]["sharing"]["merge_every"] == want[1]
    assert cfg == json.load(open(os.path.join(kit.HERE, "hands-file.json"))) and cfg["training"]["trainer"]["spec"]["training"]["threads"] == want[0]
    J.check_config({**cfg, "build": "0" * 40, "sources": {"python": J.python_sources()}})


@pytest.mark.parametrize("x", [speeds({64: 77000}), speeds({64: 200000}, lost=1), speeds({}), {**speeds({64: 200000}), "complete": False}])
def test_a_speed_test_that_says_no_gives_no_numbers(kit, x):
    assert "NOTHING WRITTEN" in kit.write(x) and not os.path.exists(MC.NUMBERS)


def test_no_launch_before_the_speed_tests_numbers_are_in(kit):
    json.dump({**AS_PLANNED, "test": None}, open(MC.NUMBERS, "w"))
    with pytest.raises(SystemExit, match="aren't in yet"):
        kit.settings(str(kit.conf))
    assert os.listdir(kit.conf) == ["cloud-fast64.env"]


def test_the_settings_step_fills_in_the_account_and_passes_the_cloud_tools_own_check(kit):
    kit.write(speeds({64: 160000}))
    # The first start's two files still lie there. They are neither read nor changed: its name would add its cost to this run, and its cap is too high.
    old = {"cloud-hands-file.env": "PROJECT=old\nRUN_NAME=hands-file-1\nBUDGET_USD=7.00\n", "hands-file-launch.json": "{}\n"}
    for name, text in old.items():
        (kit.conf / name).write_text(text)
    assert kit.settings(str(kit.conf)) == "ready"
    assert {name: (kit.conf / name).read_text() for name in old} == old
    s = cloud.load(str(kit.conf / "cloud-hands-file-2.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "hands-file-2")
    assert s.BUDGET_USD == 6.15 and s.DISK_SIZE_GB == 500 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
    # A Spot stop keeps the disk, and recover starts the same machine again; only a normal end deletes both.
    assert s.TERMINATION_ACTION == "STOP" and s.RECREATE_AFTER_FAILED_STARTS == 30 and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_PYTHON_MODULE == "tools.hands_file.job"
    assert {"log.jsonl", "stages.jsonl", "hands-file-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert os.path.basename(s.TRAINER_CONFIG) == "hands-file-2-launch.json"
    assert MC.same_plan(cfg, MC.plan(kit.TREE)) and cfg["sources"]["python"] == J.python_sources()
    assert "stop" in kit.settings(str(kit.conf))        # never written over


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
    # Nothing in it touches the first start's settings, or puts this run's results beside the first one's.
    assert "cloud-hands-file.env" not in "".join(b[0] for b in blocks) and "~/hands-file/" not in text

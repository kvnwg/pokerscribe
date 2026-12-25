"""A training that goes on from another run's checkpoint (tools/going_on): the config, the whole run and its restarts on a stand-in program,
the stops, a stretch that takes too long, and the launch's small steps with a stand-in for gcloud. What it shares with the jobs before
is tested in tools/big_tree/tests and tools/hands_file/tests."""
import importlib.util
import json
import os
import re
import shutil
import sys

import pytest

from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
from tools.cloud.supervisor import parse_checkpoint_object
from tools.going_on import job as J
from tools.going_on import make_config as MC
from tools.hands_file import job as HJ
from tools.hands_file import make_config as H

FOLDER = os.path.join(T.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "longer")
N = 1600000000
START = {"test": "1" * 40, "file": f"hands-file-{N}.bps", "bytes": 1, "sha256": "a" * 64, "iterations": N, "speed": 220000, "highest": 0.3}


def uptime():
    with open("/proc/uptime") as f:
        return float(f.read().split()[0]) / 60


class Machine(T.Machine):
    module, plan, python = "tools.going_on.job", staticmethod(lambda: MC.plan(START)), staticmethod(J.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.speed = START["speed"]
        self.cfg["training"]["end_by"] += uptime()          # as if this computer had just been switched on
        os.remove(self.engine)
        os.symlink(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_tools.py"), self.engine)
        f = self.cfg["files"]["start"]
        self.write(os.path.join(self.dir, f["file"]), "the first run's last file\n", f)
        # What tools/cloud brings from the bucket: the first run's checkpoint and its log.
        self.checkpoint(iterations=N, scale=100.0)
        with open(os.path.join(self.dir, "log.jsonl"), "w") as f:
            f.write(json.dumps({"from": 0, "to": N, "seconds": 7300.0}) + "\n")

    def checkpoint(self, **kw):
        with open(os.path.join(self.dir, "checkpoint.ckpt"), "w") as f:
            json.dump(kw, f)

    def leg(self, name):
        with open(os.path.join(self.dir, f"s1b-bp2-trainer-{name}.json")) as f:
            return json.load(f)


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


# --- the plan ----------------------------------------------------------------------------------

def test_the_training_is_the_first_runs_in_another_unit_with_a_lower_floor():
    cfg, old = MC.plan(START), H.plan("bigger")
    new, before = cfg["training"]["trainer"], old["training"]["trainer"]
    was = before["spec"]["training"]
    assert new.pop("goes_on_from") == {"iterations": N, "compact_scale": 100.0, "regret_floor": -3.1e6, "linear": was["linear"]}
    assert new["spec"]["training"].pop("compact_scale") == 25.0 and was.pop("compact_scale") == 100.0
    assert new["spec"]["training"].pop("regret_floor") == -8e7 and was.pop("regret_floor") == -3.1e6
    assert new == before        # seed, threads, discounts, sharing, tree: nothing else changes
    assert cfg["tables"] == old["tables"] and cfg["files"]["R4"] == old["files"]["R4"]
    assert {**cfg["memory"], "reserve_gb": 30} == old["memory"] and cfg["memory"]["reserve_gb"] == 40     # two files of the bigger tree in the matches
    assert cfg["training"]["max_iterations"] == pytest.approx(N + 2 * 220000 * 240 * 60, abs=250000)


def test_every_file_plays_the_same_deals_on_this_kits_own_seeds():
    c = MC.plan(START)["matches"]
    assert {(x["seed"], frozenset((x["agent"], x["field"])) - set(J.LABELS)) for x in c.values()} == {
        (1317833, frozenset({"R4"})), (1317834, frozenset({"R4"})), (1317835, frozenset({"start"})), (1317836, frozenset({"start"}))}
    assert all(c[p + s]["agent" if s in "ac" else "field"] == p for p in J.LABELS for s in "abcd")
    with open(os.path.join(T.ROOT, "docs", "research", "seeds.json")) as f:
        assert "the paid run's matches 1,317,833 to 1,317,836" in f.read()


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "longer.json")) as f:
        assert json.load(f) == MC.plan()


def test_the_launchs_config_is_the_plan_with_its_sources():
    cfg = MC.launch(START)
    assert MC.same_plan(cfg, MC.plan(START)) and "tools/going_on/job.py" in cfg["sources"]["python"] and "tools/hands_file/job.py" in cfg["sources"]["python"]
    with pytest.raises(SystemExit, match="aren't in yet"):
        MC.launch({**START, "test": None})


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    r = machine.run(FAKE_TIES="start=-0.3,p1=-0.1,p2=0.1,p3=0.3")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at = s["points"]["at"]
    # Four hours of its own, whatever the first run trained: 80 minutes to each file.
    assert at == pytest.approx([N + 220000 * 60 * m for m in (80, 160, 240)], rel=0.002) and s["points"]["cut"] == []
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"longer-{at[2]}.bps"} and s["kind"] == "going-on"
    assert machine.calls("stretch")[0][0] == str(N)
    assert machine.calls("train") == [[str(N + 7000000), str(at[0])], [str(at[0]), str(at[1])], [str(at[1]), str(at[2])]]
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told the same
        x = machine.leg(leg)
        assert x["goes_on_from"]["iterations"] == N and x["spec"]["training"]["compact_scale"] == 25.0 and x["stage_prefix"] == "longer"
        assert x["sharing"] == {"patient": True, "merge_every": 64} and x["written_first"] is True
    assert machine.leg("p1")["strategies"] == {"first": at[0], "factor": 2}      # the engine refuses an empty list
    assert [x["over_start"]["bb100"] for x in s["curve"]] == pytest.approx([0.2, 0.4, 0.6])
    assert [x["both"]["bb100"] for x in s["curve"]] == pytest.approx([-0.1, 0.1, 0.3])
    # A file's cost has the first run's time in it, by the trainer's log.
    assert s["training"]["files"][2]["train_seconds"] == pytest.approx(7300 + 240 * 60, rel=0.01) and s["training"]["log_misses"] is None
    games = [tuple(x) for x in machine.calls("arena")]
    assert len(games) == len(set(games)) == 24
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n        # a second start does nothing again
    text = prepare(START).result(machine.dir)
    assert f"For the exam: longer-{at[2]}.bps" in text and "+0.60 ± 0.05 over the file it went on from" in text and "NO EXAM" not in text


def test_a_run_that_gets_slower_costs_rounds_and_not_time(machine):
    """The first stretch reads 220,000 a second and the training then does 150,000: the second and the third file still come after 80 minutes more each."""
    assert machine.run(FAKE_TRAIN_SPEED=150000, FAKE_TIES="p1=1,p2=1,p3=1").returncode == 0
    p = machine.read("points")
    slow = 7000000 / 220000 + (p["at"][0] - N - 7000000) / 150000       # the first file came late: it was fixed at the first speed
    assert slow > 110 * 60 and p["speeds"][0] == pytest.approx(220000) and p["speeds"][1:] == pytest.approx([150000] * 2, rel=0.01)
    assert p["at"][1] - p["at"][0] == pytest.approx(150000 * (160 * 60 - slow), rel=0.01)
    assert p["at"][2] - p["at"][1] == pytest.approx(150000 * 80 * 60, rel=0.01)


def test_a_stretch_over_its_time_is_saved_and_its_file_written_there(machine):
    t = machine.cfg["training"]
    t.update(minutes=[80.0, 160.0, 160.01], over=1.0001, least_seconds=0.5)
    r = machine.run(FAKE_SLOW=3, FAKE_TIES="p1=1,p2=1,p3=1")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at, cut = s["points"]["at"], s["points"]["cut"]
    assert [x["label"] for x in cut] == ["p3"] and at[1] < at[2] < cut[0]["planned"] and at[2] % 250000 == 0
    assert s["outcome"] == {"end": "trained", "exam": f"longer-{at[2]}.bps"} and "over its time" in r.err
    a, b = machine.calls("train")[-2:]
    assert a == [str(at[1]), str(cut[0]["planned"])] and int(b[0]) < at[2] == int(b[1])
    assert "p3 was over its time" in prepare(START).result(machine.dir)


def test_time_lost_to_stops_shortens_the_last_stretch_and_not_the_cap(machine):
    """Another start of the machine took all but 30 minutes: the last stretch is fitted into them."""
    begin = os.path.join(machine.dir, J.CLOCK)
    t = machine.cfg["training"]
    t["minutes"] = [10.0, 20.0, 100.0]
    json.dump([[0, 60 * 288]], open(begin, "w"))
    r = machine.run(FAKE_TIES="p1=1,p2=1,p3=1")
    assert r.returncode == 0, r.err
    at, clock = machine.read("points")["at"], machine.read("clock")
    assert at[1] - at[0] == pytest.approx(220000 * 600, rel=0.03)         # the first file has the slow start in it
    assert at[2] - at[1] == pytest.approx(220000 * 0.95 * 30 * 60, rel=0.02)
    assert len(clock) == 2 and clock[0] == [0, 60 * 288] and clock[1][1] - clock[1][0] == pytest.approx(60 * uptime(), abs=30)


def test_without_time_for_another_file_the_run_ends_with_the_ones_it_has(machine):
    json.dump([[0, 60 * 312]], open(os.path.join(machine.dir, J.CLOCK), "w"))
    r = machine.run(FAKE_TIES="p1=1,p2=1,p3=1")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at, o = s["points"]["at"], s["outcome"]
    assert len(at) == 1 and at[0] - N == pytest.approx(7000000 + 220000 * 600, rel=0.01)       # the least a stretch gets
    assert (o["end"], o["at"], o["file"]) == ("stopped early", "p1", f"longer-{at[0]}.bps") and 0 < o["minutes_left"] < 6.1
    assert "too few for the next file" in prepare(START).result(machine.dir)


def test_the_machines_time_is_counted_over_its_starts():
    a = J.seen([], 1000.0, 1300.0)
    assert a == [[1000.0, 1300.0]] and J.seen(a, 1001.5, 1400.0) == [[1000.0, 1400.0]]       # the clock was set by a second
    assert J.seen(a, 5000.0, 5060.0) == [[1000.0, 1300.0], [5000.0, 5060.0]]


@pytest.mark.parametrize("start, later, end", [(109000, 220000, "the start"), (220000, 109000, "p1"), (111000, 111000, None)])
def test_a_run_that_is_too_slow_ends_and_is_not_started_again(machine, start, later, end):
    r = machine.run(FAKE_SPEED=start, FAKE_TRAIN_SPEED=later, FAKE_TIES="p1=1,p2=1,p3=1")
    assert r.returncode == 0, r.err         # an exit of its own would be a crash to the machine, and start again
    o = machine.read("summary")["outcome"]
    if end is None:
        assert o["end"] == "trained"
        return
    assert (o["end"], o["at"], o["slowest"]) == ("stopped early", end, 110000) and o["speed"] == pytest.approx(109000, rel=0.02)
    assert ("file" in o) is (end == "p1") and "exam" not in o
    text = prepare(START).result(machine.dir)
    assert f"STOPPED EARLY at {end}: " in text and ("the owner's word" in text) is (end == "p1") and "DONE" not in text


@pytest.mark.parametrize("ties, end", [
    ("start=0,p1=-0.2,p2=1,p3=1", "p1"),            # clearly behind the start: something is broken
    ("start=0,p1=-0.1,p2=0.04,p3=1", "p2"),          # not clearly behind, and then too little
    ("start=0,p1=0.0,p2=0.2,p3=0.2", None)])
def test_a_gain_that_is_too_small_ends_the_run_and_keeps_its_file(machine, ties, end):
    r = machine.run(FAKE_TIES=ties, FAKE_SE=0.1)        # 0.05 on the figure
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    o, label = s["outcome"], end
    if end is None:
        assert o["end"] == "trained"
        return
    n = J.LABELS.index(label) + 1
    assert (o["end"], o["at"]) == ("stopped early", label) and len(machine.calls("train")) == n == len(s["curve"])
    assert o["file"] == s["training"]["files"][-1]["file"] and o["over_start"] == s["curve"][-1]["over_start"]
    assert "the plan asks for" in prepare(START).result(machine.dir)


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    T.stop_when(machine, lambda: os.path.exists(points) and machine.calls("train"), FAKE_TRAIN_SLEEP=0.7)
    pts = machine.read("points")
    r = machine.run(FAKE_SPEED=120000, FAKE_TRAIN_SPEED=220000, FAKE_TIES="p1=1,p2=1,p3=1")         # the start isn't read again
    assert r.returncode == 0, r.err
    a, b = machine.calls("train")[:2]
    assert machine.read("points")["at"][0] == pts["at"][0] and int(b[0]) >= int(a[0]) and a[1] == b[1]


def test_a_machine_lost_between_a_file_and_its_line_costs_only_the_line(machine):
    machine.cfg["stop"] = {}
    assert machine.run(FAKE_LOSE_MACHINE=1).returncode != 0
    assert not os.path.exists(os.path.join(machine.dir, "stages.jsonl"))
    r = machine.run()
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["outcome"]["end"] == "trained" and [x["train_seconds"] is None for x in s["training"]["files"]] == [True, False, False]


# --- what isn't there or doesn't fit ------------------------------------------------------------

def test_without_the_first_runs_checkpoint_nothing_starts(machine):
    os.remove(os.path.join(machine.dir, "checkpoint.ckpt"))
    r = machine.run()
    assert r.returncode == 2 and "nothing to go on from" in r.err and not machine.calls("stretch") and not machine.calls("train")


def test_another_checkpoint_is_the_engines_to_refuse(machine):
    machine.checkpoint(iterations=N - 250000, scale=100.0)
    r = machine.run()
    assert r.returncode == 1 and "not the one to go on from" in r.err


def test_another_file_to_go_on_from_is_refused(machine):
    with open(os.path.join(machine.dir, START["file"]), "a") as f:
        f.write("x")
    r = machine.run()
    assert r.returncode == 2 and START["file"] in r.err


@pytest.mark.parametrize("change", [
    lambda c: c["training"]["trainer"].pop("goes_on_from"),
    lambda c: c["training"]["trainer"]["goes_on_from"].update(iterations=0),
    lambda c: c["training"]["trainer"]["goes_on_from"].update(linear=[1, 40]),                         # discounts that would start again
    lambda c: c["training"]["trainer"]["goes_on_from"].update(iterations=400000000),                   # or that still run
    lambda c: c["training"]["trainer"]["spec"]["training"].update(compact_scale=200.0),                # less room than before
    lambda c: c["training"]["trainer"]["spec"]["training"].update(regret_floor=-3e6),                  # a higher floor
    lambda c: c["training"]["trainer"]["spec"]["training"].update(regret_floor=-9e7),                  # or one that the numbers don't reach
    lambda c: c["training"]["trainer"]["goes_on_from"].pop("regret_floor"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(threads=65),
    lambda c: c["training"]["trainer"].pop("sharing"),
    lambda c: c["training"].update(minutes=[80, 160]),
    lambda c: c["training"].update(over=1),
    lambda c: c["training"].update(end_by=200),
    lambda c: c["training"].update(max_iterations=N),
    lambda c: c["files"].pop("start"),
    lambda c: c["files"]["start"].update(sha256=None),
    lambda c: c["matches"].pop("p2c"),
    lambda c: c.pop("stop"),
    lambda c: c["stop"].update(p3={"least": 0, "errors": 0}),
    lambda c: c["sources"]["python"].pop("tools/going_on/job.py"),
    lambda c: c.update(kind="hands-file"),
])
def test_a_config_that_makes_no_sense_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the launch's small steps --------------------------------------------------------------------

def prepare(start=None):
    spec = importlib.util.spec_from_file_location("going_on_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if start:
        mod.make_config = mod.B.make_config = lambda: type("MC", (), {**vars(MC), "start": staticmethod(lambda: start)})
    return mod


GCLOUD = '''#!{python}
# gcloud storage ls -l, cat -r and cp on a folder in the bucket's place.
import os, shutil, sys
root, what, args = {root!r}, sys.argv[2], sys.argv[3:]
here = lambda url: os.path.join(root, url[len("gs://bucket-b/"):])
if what == "ls":
    d = here(args[-1])
    names = sorted(os.listdir(d)) if os.path.isdir(d) else sys.exit("ERROR: gs://bucket-b matched no objects")
    for x in names:
        print(f"{{os.path.getsize(os.path.join(d, x)):>12}}  2026-12-25T08:30:00Z  {{args[-1]}}{{x}}")
    print(f"TOTAL: {{len(names)}} objects, 1 bytes")
elif what == "cat":
    a, b = map(int, args[1].split("-"))
    with open(here(args[2]), "rb") as f:
        sys.stdout.buffer.write(f.read()[a:b + 1])
elif what == "cp" and not os.environ.get("FAKE_NO_COPY"):
    os.makedirs(os.path.dirname(here(args[1])), exist_ok=True)
    shutil.copy(here(args[0]), here(args[1]))
'''
OLD, NEW = "00000007-20261225T081000Z-checkpoint.ckpt", "00000008-20261225T083000Z-checkpoint.ckpt"


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """prepare.py on copies of the committed files that it writes, and a bucket with the first run in it."""
    prep, root = prepare(), tmp_path / "bucket"
    monkeypatch.setattr(MC, "START", str(tmp_path / "start.json"))
    shutil.copy(os.path.join(FOLDER, "cloud-hands-file-3.env.example"), tmp_path)
    prep.HERE = prep.B.HERE = str(tmp_path)
    prep.conf = tmp_path / "conf"
    prep.conf.mkdir()
    (prep.conf / "cloud-fast64.env").write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "gcloud").write_text(GCLOUD.format(python=sys.executable, root=str(root)))
    (bin_ / "gcloud").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    prep.first, prep.this = root / "runs" / "hands-file-2", root / "runs" / "hands-file-3"
    for x in ("checkpoints", "artifacts"):
        (prep.first / x).mkdir(parents=True)
    (prep.first / "artifacts" / "log.jsonl").write_text('{"from":0}\n')
    (prep.first / "artifacts" / "log.jsonl.old").write_text("another\n")
    r4 = MC.plan(START)["files"]["R4"]
    prep.fetched = [root / "runs" / "six-lean-1" / "artifacts" / r4["file"], prep.first / "artifacts" / START["file"]]
    for path, size in zip(prep.fetched, (r4["bytes"], 16500000000)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
        os.truncate(path, size)         # takes no room

    def checkpoint(name, iterations=N, scale=100.0, seed=1317451, linear=tuple(H.linear("bigger")), floor=-3100000.0):
        head = prep.HEAD.pack(b"PSCFRCK1", 2, 3, 128.0, seed, 1, *linear, 0, 0, 0.0, 0.0, 1, floor, 1, scale, 62, 6, iterations)
        (prep.first / "checkpoints" / name).write_bytes(head + b"the numbers")

    def first_run(**kw):
        x = {"label": "p4", "file": START["file"], "bytes": 16500000000, "sha256": "b" * 64, "iterations": N,
             "edges": {"highest": 0.31, "at_ceiling": 0, "at_floor": 3, "slots": 100}, **kw}
        s = {"build": "2" * 40, "complete": True, "kind": HJ.KIND, "outcome": {"end": "trained", "exam": START["file"]}, "speed": {"iterations_per_second": 200000},
             "points": {"again": {"iterations_per_second": 224600.4}}, "training": {"files": [{"label": "p3"}, x]},
             "curve": [{"label": "p3"}, {"label": "p4", "both": {"bb100": -0.21, "se": 0.1}}]}
        (tmp_path / "s1b-bp2-summary.json").write_text(json.dumps(s))
        return s
    prep.checkpoint, prep.first_run, prep.folder = checkpoint, first_run, tmp_path
    return prep


def test_what_the_first_run_ended_with_goes_in(kit):
    kit.first_run()
    text = kit.numbers(str(kit.folder))
    assert "wrote hands-file-1600000000.bps: 1,600,000,000 rounds, 224,600 a second, -0.21 ± 0.10 beside R4" in text
    assert "at 31% of the top, 8% in the new unit; 3.0% of its numbers sit at the floor" in text and "ASK" not in text
    cfg = MC.plan()
    assert cfg == json.load(open(kit.folder / "longer.json")) and cfg["files"]["start"] == {"file": START["file"], "bytes": 16500000000, "sha256": "b" * 64}
    J.check_config({**cfg, "build": "0" * 40, "sources": {"python": J.python_sources()}})


@pytest.mark.parametrize("change", [lambda s: s.update(complete=False), lambda s: s["outcome"].update(end="stopped early"),
                                    lambda s: s["outcome"].update(exam="another.bps"), lambda s: s.update(kind="big-tree"),
                                    lambda s: s["training"]["files"][-1].update(edges=None)])
def test_a_first_run_that_isnt_whole_gives_nothing(kit, change):
    s = kit.first_run()
    change(s)
    (kit.folder / "s1b-bp2-summary.json").write_text(json.dumps(s))
    assert "NOTHING WRITTEN" in kit.numbers(str(kit.folder)) and not os.path.exists(MC.START)


def test_numbers_cut_off_or_a_slow_first_run_go_to_the_owner(kit):
    s = kit.first_run(edges={"highest": 1.0, "at_ceiling": 12, "at_floor": 0, "slots": 100})
    s["points"]["again"]["iterations_per_second"] = 120000
    (kit.folder / "s1b-bp2-summary.json").write_text(json.dumps(s))
    text = kit.numbers(str(kit.folder))
    assert "12 numbers were already cut off" in text and "near the stop at 110,000" in text and text.count("ASK THE OWNER FIRST") == 2


def ready(kit):
    kit.first_run()
    kit.numbers(str(kit.folder))
    assert kit.settings(str(kit.conf)) == "ready"


def test_the_settings_pass_the_cloud_tools_own_check(kit):
    ready(kit)
    s = cloud.load(str(kit.conf / "cloud-hands-file-3.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "hands-file-3")
    assert s.BUDGET_USD == 9.95 and s.DISK_SIZE_GB == 500 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
    assert s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True and s.TRAINER_PYTHON_MODULE == J.main.__module__
    # The log comes back from this run's own folder, where the bucket step put the first run's.
    assert {"log.jsonl", "stages.jsonl", "longer-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    with open(kit.conf / "cloud-hands-file-3.env") as f:
        assert "REUSE_ARTIFACTS=six-lean-1:strategy-4096000000.bps,hands-file-2:hands-file-1600000000.bps\n" in f.readlines()
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert MC.same_plan(cfg, MC.plan()) and "stop" in kit.settings(str(kit.conf))       # never written over


def test_the_bucket_step_copies_the_last_checkpoint_and_the_log(kit, capfd):
    ready(kit)
    kit.checkpoint(OLD, iterations=N - 5)
    kit.checkpoint(NEW)
    said = kit.bucket(str(kit.conf))
    assert said == "the bucket is ready: a checkpoint of 0.0 GB at 1,600,000,000 rounds, and the log"
    assert os.listdir(kit.this / "checkpoints") == [NEW] and os.listdir(kit.this / "artifacts") == ["log.jsonl"]
    assert sorted(os.listdir(kit.first / "checkpoints")) == [OLD, NEW]          # the first run keeps its own
    c = parse_checkpoint_object("checkpoints/" + NEW)                           # and the machine will find it by this name
    assert (c.seq, c.name) == (8, "checkpoint.ckpt")
    assert kit.bucket(str(kit.conf)) == said and "bucket-b" not in said + "".join(capfd.readouterr())


@pytest.mark.parametrize("wrong", [{"iterations": N - 250000}, {"scale": 25.0}, {"floor": -8e7}, {"seed": 1317441}, {"linear": (1, 40)}])
def test_a_wrong_checkpoint_is_found_before_it_costs_anything(kit, wrong):
    ready(kit)
    kit.checkpoint(NEW, **wrong)
    assert "ANOTHER CHECKPOINT" in kit.bucket(str(kit.conf)) and not kit.this.exists()


def test_what_the_bucket_step_refuses(kit, monkeypatch):
    ready(kit)
    assert "HAS NO CHECKPOINT" in kit.bucket(str(kit.conf))
    kit.checkpoint(NEW)
    monkeypatch.setenv("FAKE_NO_COPY", "1")
    assert "DIDN'T ARRIVE" in kit.bucket(str(kit.conf))
    monkeypatch.delenv("FAKE_NO_COPY")
    (kit.this / "checkpoints").mkdir(parents=True)
    (kit.this / "checkpoints" / "00000009-20261225T120000Z-checkpoint.ckpt").write_text("this run's own")
    assert "OF ITS OWN ALREADY" in kit.bucket(str(kit.conf))
    shutil.rmtree(kit.this)
    (kit.this / "artifacts").mkdir(parents=True)
    (kit.this / "artifacts" / "log.jsonl").write_text('{"from":0}\n{"from":1600000000}\n')        # this run has trained: its log is longer
    assert "FILES OF ITS OWN ALREADY" in kit.bucket(str(kit.conf)) and not (kit.this / "checkpoints").exists()
    shutil.rmtree(kit.this)
    for path in kit.fetched:            # a file that the machine is to fetch, cut short or not there
        size = path.stat().st_size
        os.truncate(path, 5)
        assert f"{path.name} ISN'T IN THE BUCKET with its {size:,} bytes" in kit.bucket(str(kit.conf)) and not kit.this.exists()
        os.truncate(path, size)
    os.remove(kit.first / "artifacts" / "log.jsonl")
    assert "log.jsonl isn't in the bucket" in kit.bucket(str(kit.conf))


def test_every_launch_command_stands_alone():
    text = open(os.path.join(FOLDER, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 9 and all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)
    assert not re.search(r"cloud-hands-file(-2)?\.env", "".join(b[0] for b in blocks))      # never another run's settings

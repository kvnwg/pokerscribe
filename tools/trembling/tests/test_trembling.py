"""The full-size training with a trembling hand (tools/trembling): the config is big-tree's but for the hand, the whole run and its restarts on a
stand-in program, the stops, and the launch's small steps. What it shares with the jobs before is tested in tools/big_tree/tests,
tools/hands_file/tests and tools/going_on/tests."""
import importlib.util
import json
import os
import shutil
import sys

import pytest

from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
from tools.hands_file import make_config as H
from tools.trembling import job as J
from tools.trembling import make_config as MC

FOLDER = os.path.join(T.ROOT, "docs", "research", "runs", "trainer_hands", "tremble_full")
HAND = {"form": "plain", "chance": 0.01, "reading": "a page"}
TIES = "plain=0,p1=0,p2=0,p3=0"


def uptime():
    with open("/proc/uptime") as f:
        return float(f.read().split()[0]) / 60


class Machine(T.Machine):
    module, plan, python = "tools.trembling.job", staticmethod(lambda: MC.plan(HAND)), staticmethod(J.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.speed = 220000
        self.cfg["training"]["end_by"] += uptime()          # as if this computer had just been switched on
        os.remove(self.engine)
        os.symlink(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_tools.py"), self.engine)
        f = self.cfg["files"]["plain"]
        self.write(os.path.join(self.dir, f["file"]), "big-tree\n", f)

    def leg(self, name):
        with open(os.path.join(self.dir, f"s1b-bp2-trainer-{name}.json")) as f:
            return json.load(f)


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


# --- the plan ----------------------------------------------------------------------------------

@pytest.mark.parametrize("form, chance, words", [("plain", 0.005, {"chance": 0.005}), ("corrected", 0.02, {"chance": 0.02, "corrected": 0.1})])
def test_the_training_is_big_trees_but_for_the_hand_and_the_seed(form, chance, words):
    with open(os.path.join(H.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "hands-file.json")) as f:
        old = json.load(f)          # the plan that big-tree was launched with
    cfg = MC.plan({**HAND, "form": form, "chance": chance})
    new, before = cfg["training"]["trainer"], old["training"]["trainer"]
    assert new["spec"]["training"].pop("tremble") == words and "tremble" not in before["spec"]["training"]
    assert (new["spec"]["training"].pop("seed"), before["spec"]["training"].pop("seed")) == (1318276, 1317451)
    assert new == before
    assert cfg["tables"] == old["tables"] and cfg["files"]["R4"] == old["files"]["R4"] and cfg["training"]["calibration"] == old["training"]["calibration"]


def test_the_files_are_where_big_trees_were():
    with open(os.path.join(H.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "RESULTS.md")) as f:
        text = f.read()
    assert MC.AT == [408750000, 817750000, 1438500000] and all(x in text for x in ("| 408.75 |", "| 817.75 |", "| **1,438.5** |"))
    assert MC.plan(HAND)["files"]["plain"]["file"] == "hands-file-1438500000.bps"


def test_every_file_plays_the_same_deals_on_this_kits_own_seeds():
    c = MC.plan(HAND)["matches"]
    assert {(x["seed"], frozenset((x["agent"], x["field"])) - set(J.LABELS)) for x in c.values()} == {
        (1318277, frozenset({"R4"})), (1318278, frozenset({"R4"})), (1318279, frozenset({"plain"})), (1318280, frozenset({"plain"}))}
    assert all(c[p + s]["agent" if s in "ac" else "field"] == p for p in J.LABELS for s in "abcd")


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "tremble-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_hand_that_a_reading_chose():
    cfg = MC.launch(HAND)
    assert MC.same_plan(cfg, MC.plan(HAND)) and {"tools/trembling/job.py", "tools/going_on/job.py", "tools/hands_file/job.py"} <= set(cfg["sources"]["python"])
    for h in ({"form": None, "chance": None, "reading": None}, {**HAND, "reading": None}):
        with pytest.raises(SystemExit, match="isn't chosen yet"):
            MC.launch(h)
    for h in ({**HAND, "chance": 0.05}, {**HAND, "form": "both"}):
        with pytest.raises(SystemExit, match="plain or corrected"):
            MC.launch(h)


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    r = machine.run(FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == MC.AT and s["points"]["cut"] == []
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": "trembling-1438500000.bps"} and s["kind"] == "trembling"
    assert machine.calls("train") == [["7000000", "408750000"], ["408750000", "817750000"], ["817750000", "1438500000"]]
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told the same
        x = machine.leg(leg)
        assert x["spec"]["training"]["tremble"] == {"chance": 0.01} and x["stage_prefix"] == "trembling" and "goes_on_from" not in x
        assert x["sharing"] == {"patient": True, "merge_every": 64} and x["written_first"] is True
    assert machine.leg("p1")["strategies"] == {"first": 408750000, "factor": 2}      # the engine refuses an empty list
    assert [x["both"]["bb100"] for x in s["curve"]] == pytest.approx([0.2, 0.5, 0.7])
    # Beside big-tree each seating stands by itself.
    assert [x["plain"]["alone"]["bb100"] for x in s["curve"]] == pytest.approx([-0.4, -0.1, 0.1])
    assert [x["plain"]["plain_alone"]["bb100"] for x in s["curve"]] == pytest.approx([0.4, 0.1, -0.1])
    games = [tuple(x) for x in machine.calls("arena")]
    assert len(games) == len(set(games)) == 24
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n        # a second start does nothing again
    text = prepare().result(machine.dir)
    assert "For the exam: trembling-1438500000.bps" in text and "NO EXAM" not in text and "it alone among five big-tree +0.10 ± " in text


def test_a_match_runs_on_two_threads_and_takes_two_of_the_cores(machine):
    assert machine.run(FAKE_TIES=TIES).returncode == 0
    d = machine.dir
    done = [json.load(open(os.path.join(d, x))) for x in os.listdir(d) if "curve-" in x and x.endswith(".done.json")]
    assert len(done) == 24 and all(x["command"][x["command"].index("--threads") + 1] == "2" for x in done)
    c = MC.plan(HAND)
    m, reserve, each = c["matches"].values(), c["memory"]["reserve_gb"], c["memory"]["shard_gb"]["arena"]
    assert {(x["deals"], x["shard_deals"]) for x in m} == {(2000000, 100000)} and 1.25 * 2.25 * c["slots"] / 2 + reserve < 132 and each > 2.25


def test_a_file_that_gets_worse_with_training_is_asked_about(machine):
    r = machine.run(FAKE_TIES="plain=0,p1=0,p2=-0.3,p3=-0.6", FAKE_SE=0.05)
    assert r.returncode == 0, r.err
    assert "alone among big-tree it got clearly worse with training" in prepare().result(machine.dir)


def test_no_speed_changes_the_rounds(machine):
    assert machine.run(FAKE_SPEED=300000, FAKE_TRAIN_SPEED=150000, FAKE_TIES=TIES).returncode == 0
    assert machine.read("points")["at"] == MC.AT


def test_a_trainer_that_doesnt_know_the_hand_is_refused(machine):
    r = machine.run(FAKE_FORGETS=1, FAKE_TIES=TIES)
    assert r.returncode == 2 and "trains with None, not with {'chance': 0.01}" in r.err and not machine.calls("train")
    assert not os.path.exists(os.path.join(machine.dir, "s1b-bp2-speed.json"))       # killed at its first line


@pytest.mark.parametrize("start, later, end", [(159000, 220000, "the start"), (220000, 139000, "p1"), (161000, 142000, None)])
def test_a_run_that_is_too_slow_ends_and_is_not_started_again(machine, start, later, end):
    r = machine.run(FAKE_SPEED=start, FAKE_TRAIN_SPEED=later, FAKE_TIES=TIES)
    assert r.returncode == 0, r.err         # an exit of its own would be a crash to the machine, and start again
    o = machine.read("summary")["outcome"]
    if end is None:
        assert o["end"] == "trained"
        return
    floor = 160000 if end == "the start" else 140000
    assert (o["end"], o["at"], o["slowest"]) == ("stopped early", end, floor) and "exam" not in o
    text = prepare().result(machine.dir)
    assert f"STOPPED EARLY at {end}: " in text and f"the plan needs {floor:,}" in text and "DONE" not in text


@pytest.mark.parametrize("ties, end", [
    ("plain=0,p1=-1.8,p2=0,p3=0", "p1"),            # clearly over 1.5
    ("plain=0,p1=-1.55,p2=-0.95,p3=0", "p2"),        # not clearly, and then clearly over 0.75
    ("plain=0,p1=-1.55,p2=-0.8,p3=-5", None)])
def test_a_file_clearly_behind_big_tree_ends_the_run(machine, ties, end):
    r = machine.run(FAKE_TIES=ties, FAKE_SE=0.05)
    assert r.returncode == 0, r.err
    s, text = machine.read("summary"), prepare().result(machine.dir)
    o = s["outcome"]
    if end is None:
        assert o["end"] == "trained" and "NO EXAM before the manager has seen this" in text
        return
    assert (o["end"], o["at"], o["seat"]) == ("stopped early", end, "alone") and len(s["curve"]) == J.LABELS.index(end) + 1
    assert "it alone among five big-tree reads" in text and "clearly over the" in text and "DONE" not in text


def test_each_seating_is_read_by_itself():
    """The trap of the pilot: a file that loses 19 alone, and five of which make a stranger lose 113, is 47 ahead on average."""
    x = lambda a, b, se=0.2: {"alone": {"bb100": a, "se": se}, "plain_alone": {"bb100": b, "se": se}}  # noqa: E731
    assert J.too_much(x(-19, -113), 0.75) == "alone" and J.too_much(x(19, 113), 0.75) == "plain_alone"
    assert J.too_much(x(-1.24, 1.24), 0.75) is None and J.too_much(x(-1.26, 0), 0.75) == "alone" and J.too_much(x(0, 1.26), 0.75) == "plain_alone"


def test_a_last_stretch_over_the_machines_time_is_saved_and_its_file_written_there(machine):
    machine.cfg["training"]["least_seconds"] = 0.5
    points = os.path.join(machine.dir, J.POINTS)
    json.dump([[0, 60 * (MC.END_BY - 0.15)]], open(os.path.join(machine.dir, J.CLOCK), "w"))       # nine seconds are left
    r = machine.run(FAKE_SLOW=3, FAKE_TIES=TIES)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at, cut = s["points"]["at"], s["points"]["cut"]
    assert cut == [{"label": "p3", "planned": MC.AT[2]}] and at[:2] == MC.AT[:2] and at[1] < at[2] < MC.AT[2] and at[2] % 250000 == 0, open(points).read()
    assert s["outcome"] == {"end": "trained", "exam": f"trembling-{at[2]}.bps"}
    text = prepare().result(machine.dir)
    assert "p3 was over its time: its file was planned at 1,438,500,000 rounds" in text
    assert "NO EXAM before the manager has seen this: it has only 6" in text        # 60% and a bit of the rounds: more than the hand differs


def test_without_time_for_another_file_the_run_ends_with_the_ones_it_has(machine):
    json.dump([[0, 60 * (MC.END_BY - 5)]], open(os.path.join(machine.dir, J.CLOCK), "w"))
    r = machine.run(FAKE_TIES=TIES)
    assert r.returncode == 0, r.err
    o = machine.read("summary")["outcome"]
    assert (o["end"], o["at"], o["file"]) == ("stopped early", "p1", "trembling-408750000.bps") and 0 < o["minutes_left"] < 5.1
    assert "too few for the next file" in prepare().result(machine.dir)


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    T.stop_when(machine, lambda: os.path.exists(points) and len(machine.calls("train")) > 1, FAKE_TIES=TIES)
    r = machine.run(FAKE_TIES=TIES)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == MC.AT and s["outcome"]["end"] == "trained"
    assert len(machine.calls("stretch")) == 1       # the start isn't read again


@pytest.mark.parametrize("change", [
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("tremble"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(tremble=None),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(tremble={"chance": 0}),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(tremble={"chance": 0.01, "least": 0.1}),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(tremble={"chance": 0.01, "corrected": 2}),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(threads=65),
    lambda c: c["training"]["trainer"].update(goes_on_from={}),
    lambda c: c["training"]["trainer"].pop("sharing"),
    lambda c: c["training"].update(at=MC.AT[:2]),
    lambda c: c["training"].update(at=[1, *MC.AT[1:]]),
    lambda c: c["training"].update(at=[MC.AT[1], MC.AT[0], MC.AT[2]]),
    lambda c: c["training"].update(max_iterations=1000000000),
    lambda c: c["files"].pop("plain"),
    lambda c: c["training"].update(slowest_start=100000),
    lambda c: c.update(match_threads=64),
    lambda c: c["matches"].pop("p2c"),
    lambda c: c.pop("stop"),
    lambda c: c["stop"].update(p3=1),
    lambda c: c["sources"]["python"].pop("tools/trembling/job.py"),
    lambda c: c.update(kind="hands-file"),
])
def test_a_config_that_makes_no_sense_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the launch's small steps --------------------------------------------------------------------

def prepare():
    spec = importlib.util.spec_from_file_location("tremble_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """prepare.py on copies of the committed files that it writes, and a gcloud that lists what a file says."""
    prep = prepare()
    monkeypatch.setattr(MC, "HAND", str(tmp_path / "hand.json"))
    (tmp_path / "hand.json").write_text(json.dumps({"form": None, "chance": None, "reading": None}))        # as before step 0
    shutil.copy(os.path.join(FOLDER, "cloud-hands-file-3.env.example"), tmp_path)
    prep.HERE = prep.B.HERE = str(tmp_path)
    prep.conf = tmp_path / "conf"
    prep.conf.mkdir()
    (prep.conf / "cloud-fast64.env").write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    prep.there = tmp_path / "there.json"
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "gcloud").write_text(f"#!{sys.executable}\nimport json, sys\nurl = sys.argv[-1]\nn = json.load(open({str(prep.there)!r})).get(url[len('gs://bucket-b/runs/'):])\n"
                                 "sys.exit('ERROR: gs://bucket-b matched no objects') if n is None else print(f'  {n}  2026-12-25T08:30:00Z  {url}\\nTOTAL: 1 objects, {n} bytes')\n")
    (bin_ / "gcloud").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    return prep


def test_the_hand_goes_in_once_a_reading_is_named(kit):
    assert "NOTHING WRITTEN" in kit.hand("plain", "0.01", " ")
    assert MC.hand()["form"] is None
    assert kit.hand("corrected", "0.02", "tremble/README.md, the reading") == 'wrote the corrected hand with a chance of 0.02: {"chance": 0.02, "corrected": 0.1}'
    with open(os.path.join(kit.HERE, "tremble-full.json")) as f:
        assert json.load(f) == MC.plan()
    assert MC.launch()["training"]["trainer"]["spec"]["training"]["tremble"] == {"chance": 0.02, "corrected": 0.1}
    with pytest.raises(SystemExit):
        kit.hand("plain", "0.05", "a page")     # the pilot's cliff
    assert MC.hand()["form"] == "corrected"


def test_the_settings_pass_the_cloud_tools_own_check(kit):
    with pytest.raises(SystemExit, match="isn't chosen yet"):
        kit.settings(str(kit.conf))
    kit.hand("plain", "0.01", "a page")
    assert kit.settings(str(kit.conf)) == "ready: the plain hand with a chance of 0.01, from a page"
    s = cloud.load(str(kit.conf / "cloud-hands-file-3.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "hands-file-3")
    assert s.BUDGET_USD == 6.0 and s.DISK_SIZE_GB == 500 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
    assert s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True and s.TRAINER_PYTHON_MODULE == J.main.__module__
    assert {"log.jsonl", "stages.jsonl", "trembling-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    J.check_config(json.load(open(s.TRAINER_CONFIG)))
    assert "stop" in kit.settings(str(kit.conf))       # never written over


def test_the_two_files_are_looked_for_in_the_bucket(kit, capfd):
    kit.hand("plain", "0.01", "a page")
    kit.settings(str(kit.conf))
    r4, plain = "six-lean-1/artifacts/strategy-4096000000.bps", "hands-file-2/artifacts/hands-file-1438500000.bps"
    whole = {r4: 5881958700, plain: 16501669795}
    for there, said in ((whole, "the bucket has R4 and big-tree"), ({r4: 5881958700}, "hands-file-1438500000.bps ISN'T"),
                        ({**whole, plain: 5}, "hands-file-1438500000.bps ISN'T"), ({plain: 16501669795}, "strategy-4096000000.bps ISN'T")):
        kit.there.write_text(json.dumps(there))
        assert kit.bucket(str(kit.conf)).startswith(said)
    assert "bucket-b" not in "".join(capfd.readouterr())


def test_the_time_and_the_price():
    """All training ends early enough for the last file, its matches and the uploads, and big-tree's speed less 6% trains every round."""
    s = cloud.load(os.path.join(FOLDER, "cloud-hands-file-3.env.example"), environ={}, require_file=True)
    hour = 1.52 + s.disk_price_per_hour
    cap = 60 * s.BUDGET_USD / hour
    assert MC.END_BY + 15 < cap - s.BUDGET_MARGIN_MINUTES and MC.END_BY + 15 + 116e9 / 65e6 / 60 < cap
    # The build and the two files, another start of the trainer for each file, and each early file with its matches.
    for_training = 60 * (MC.END_BY - 15 - 5 - 3 * 2.5 - 2 * (3.5 + 4))
    assert 198613 * 0.95 * for_training > MC.AT[2] > 198613 * 0.9 * for_training > 0.94 * MC.AT[2]
    assert 0.7 < MC.SLOWEST * for_training / MC.AT[2] < 0.8

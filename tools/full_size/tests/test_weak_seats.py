"""The full-size training with weak seats (tools/full_size): the config is big-tree's but for the weak seats, the whole run and its restarts on a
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
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import weak_seats as MC
from tools.hands_file import make_config as H

FOLDER = os.path.join(T.ROOT, "docs", "research", "runs", "trainer_hands", "weak_seats_full")
FORM = {"chance": 0.1, "kinds": "GTDR", "reading": "a page"}
SEATS = {"chance": 0.1, "kinds": "GTDR", "people": 1318281}
TIES = "plain=0,p1=0,p2=0,p3=0"


def uptime():
    with open("/proc/uptime") as f:
        return float(f.read().split()[0]) / 60


class Machine(T.Machine):
    module, plan, python = "tools.full_size.job", staticmethod(lambda: MC.plan(FORM)), staticmethod(J.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.speed = 190000
        self.cfg["attack"].update(deals=40, shard_deals=20)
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

def test_the_training_is_big_trees_but_for_the_weak_seats_and_the_seed():
    with open(os.path.join(H.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "hands-file.json")) as f:
        old = json.load(f)          # the plan that big-tree was launched with
    cfg = MC.plan(FORM)
    new, before = cfg["training"]["trainer"], old["training"]["trainer"]
    assert new["spec"]["training"].pop("weak_seats") == SEATS and "weak_seats" not in before["spec"]["training"]
    assert (new["spec"]["training"].pop("seed"), before["spec"]["training"].pop("seed")) == (1318276, 1317451)
    assert new == before
    assert cfg["tables"] == old["tables"] and cfg["files"]["R4"] == old["files"]["R4"] and cfg["training"]["calibration"] == old["training"]["calibration"]


def test_the_first_two_files_are_where_big_trees_were():
    with open(os.path.join(H.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "RESULTS.md")) as f:
        text = f.read()
    assert K.BIG_TREE == [408750000, 817750000, 1438500000] and all(x in text for x in ("| 408.75 |", "| 817.75 |", "| **1,438.5** |"))
    assert MC.plan(FORM)["training"]["at"] == [*K.BIG_TREE[:2], 1190000000]
    assert all(K.BIG_TREE[1] < x < K.BIG_TREE[2] for x in MC.LAST.values()) and sorted(MC.LAST.values(), reverse=True) == [MC.LAST[x] for x in sorted(MC.LAST)]
    assert MC.plan(FORM)["files"]["plain"]["file"] == "hands-file-1438500000.bps"


def test_every_file_plays_the_same_deals_on_this_kits_own_seeds():
    c = MC.plan(FORM)["matches"]
    assert {(x["seed"], frozenset((x["agent"], x["field"])) - set(J.LABELS)) for x in c.values()} == {
        (1318277, frozenset({"R4"})), (1318278, frozenset({"R4"})), (1318279, frozenset({"plain"})), (1318280, frozenset({"plain"}))}
    assert all(c[p + s]["agent" if s in "ac" else "field"] == p for p in J.LABELS for s in "abcd")


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "weak-seats-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_form_that_a_reading_chose():
    cfg = MC.launch(FORM)
    assert MC.same_plan(cfg, MC.plan(FORM)) and {"tools/full_size/job.py", "tools/going_on/job.py", "tools/hands_file/job.py"} <= set(cfg["sources"]["python"])
    for f in ({"chance": None, "kinds": None, "reading": None}, {**FORM, "reading": None}):
        with pytest.raises(SystemExit, match="aren't chosen yet"):
            MC.launch(f)
    for f in ({**FORM, "chance": 0.5}, {**FORM, "kinds": ""}, {**FORM, "kinds": "RG"}, {**FORM, "kinds": "GX"}, {**FORM, "kinds": "GG"}):
        with pytest.raises(SystemExit, match="the weak seats: a chance"):
            MC.launch(f)
    assert MC.weak_seats({**FORM, "kinds": "GR"})["kinds"] == "GR"


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    at = MC.plan(FORM)["training"]["at"]
    r = machine.run(FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7", FAKE_ATTACK="plain=20,p1=24,p2=23,p3=22", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == at and s["points"]["cut"] == []
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": "weak-seats-1190000000.bps"} and s["kind"] == "weak-seats"
    assert machine.calls("train") == [["7000000", "408750000"], ["408750000", "817750000"], ["817750000", "1190000000"]]
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told the same
        x = machine.leg(leg)
        assert x["spec"]["training"]["weak_seats"] == SEATS and x["stage_prefix"] == "weak-seats" and "goes_on_from" not in x
        assert x["sharing"] == {"patient": True, "merge_every": 64} and x["written_first"] is True
    assert machine.leg("p1")["strategies"] == {"first": 408750000, "factor": 2}      # the engine refuses an empty list
    assert [x["both"]["bb100"] for x in s["curve"]] == pytest.approx([0.2, 0.5, 0.7])
    # Beside big-tree each seating stands by itself.
    assert [x["plain"]["alone"]["bb100"] for x in s["curve"]] == pytest.approx([-0.4, -0.1, 0.1])
    assert [x["plain"]["plain_alone"]["bb100"] for x in s["curve"]] == pytest.approx([0.4, 0.1, -0.1])
    games = [tuple(x) for x in machine.calls("arena")]
    assert len(games) == len(set(games)) == 24
    # The attacker: the plain file once, then each new file, all on the same deals.
    assert sorted(machine.calls("lbr6")) == sorted([f, "fcpa6", "1318282", k] for f in ["hands-file-1438500000", *(f"weak-seats-{x}" for x in at)] for k in ("0", "20"))
    more = [x["attack"]["more"] for x in s["curve"]]
    assert [x["bb100"] for x in more] == pytest.approx([4, 3, 2], abs=1) and all(0 < x["se"] < 0.5 for x in more)
    assert [x["attack"]["wins"]["bb100"] for x in s["curve"]] == pytest.approx([24, 23, 22], abs=1.5)
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n        # a second start does nothing again
    text = prepare().STEPS.result(machine.dir)
    assert "For the exam: weak-seats-1190000000.bps" in text and "NO EXAM" not in text and "it alone among five big-tree +0.10 ± " in text
    assert f"what fcpa6 wins more from it than from big-tree {more[-1]['bb100']:+.2f} ± " in text


def test_a_match_and_an_attack_run_on_two_threads_and_take_two_of_the_cores(machine):
    assert machine.run(FAKE_TIES=TIES).returncode == 0
    d = machine.dir
    done = [json.load(open(os.path.join(d, x))) for x in os.listdir(d) if ("curve-" in x or "attack-" in x) and x.endswith(".done.json")]
    assert len(done) == 24 + 8 and all(x["command"][x["command"].index("--threads") + 1] == "2" for x in done)
    c = MC.plan(FORM)
    m, reserve, each = c["matches"].values(), c["memory"]["reserve_gb"], c["memory"]["shard_gb"]["arena"]
    assert {(x["deals"], x["shard_deals"]) for x in m} == {(2000000, 100000)} and 1.25 * 2.25 * c["slots"] / 2 + reserve < 132 and each > 2.25
    a = c["attack"]
    assert a["deals"] / a["shard_deals"] == 32 and c["memory"]["shard_gb"]["lbr6"] == each
    said = next(x["command"] for x in done if "attack-p1-" in x["shard"])
    assert said[1] == "lbr6" and said[said.index("--against") + 1].startswith("blueprint:weak-seats-408750000.bps?") and said[said.index("--play") + 1].startswith("blueprint:strategy-4096000000.bps?")


def test_a_file_that_gets_worse_with_training_is_asked_about(machine):
    r = machine.run(FAKE_TIES="plain=0,p1=0,p2=-0.3,p3=-0.6", FAKE_SE=0.05)
    assert r.returncode == 0, r.err
    assert "alone among big-tree it got clearly worse with training" in prepare().STEPS.result(machine.dir)


def test_no_speed_changes_the_rounds(machine):
    assert machine.run(FAKE_SPEED=300000, FAKE_TRAIN_SPEED=150000, FAKE_TIES=TIES).returncode == 0
    assert machine.read("points")["at"] == machine.cfg["training"]["at"]


def test_a_trainer_that_doesnt_know_the_weak_seats_is_refused(machine):
    r = machine.run(FAKE_FORGETS=1, FAKE_TIES=TIES)
    assert r.returncode == 2 and 'trains with {"weak_seats": null}, not with {"weak_seats": {"chance": 0.1, "kinds": "GTDR"' in r.err and not machine.calls("train")
    assert not os.path.exists(os.path.join(machine.dir, "s1b-bp2-speed.json"))       # killed at its first line


@pytest.mark.parametrize("start, later, end", [(136000, 190000, "the start"), (190000, 119000, "p1"), (138000, 121000, None)])
def test_a_run_that_is_too_slow_ends_and_is_not_started_again(machine, start, later, end):
    r = machine.run(FAKE_SPEED=start, FAKE_TRAIN_SPEED=later, FAKE_TIES=TIES)
    assert r.returncode == 0, r.err         # an exit of its own would be a crash to the machine, and start again
    o = machine.read("summary")["outcome"]
    if end is None:
        assert o["end"] == "trained"
        return
    floor = 137000 if end == "the start" else 120000
    assert (o["end"], o["at"], o["slowest"]) == ("stopped early", end, floor) and "exam" not in o
    text = prepare().STEPS.result(machine.dir)
    assert f"STOPPED EARLY at {end}: " in text and f"the plan needs {floor:,}" in text and "DONE" not in text


@pytest.mark.parametrize("ties, end", [
    ("plain=0,p1=-1.8,p2=0,p3=0", "p1"),            # clearly over 1.5
    ("plain=0,p1=-1.55,p2=-0.95,p3=0", "p2"),        # not clearly, and then clearly over 0.75
    ("plain=0,p1=-1.55,p2=-0.8,p3=-5", None)])
def test_a_file_clearly_behind_big_tree_ends_the_run(machine, ties, end):
    r = machine.run(FAKE_TIES=ties, FAKE_SE=0.05)
    assert r.returncode == 0, r.err
    s, text = machine.read("summary"), prepare().STEPS.result(machine.dir)
    o = s["outcome"]
    if end is None:
        assert o["end"] == "trained" and "NO EXAM before the manager has seen this" in text
        return
    assert (o["end"], o["at"], o["seat"]) == ("stopped early", end, "alone") and len(s["curve"]) == J.LABELS.index(end) + 1
    assert "it alone among five big-tree reads" in text and "clearly over the" in text and "DONE" not in text


@pytest.mark.parametrize("wins, end", [
    ("plain=20,p1=30,p2=20,p3=20", "p1"),           # 10 more, clearly over 8
    ("plain=20,p1=27,p2=27,p3=20", "p2"),           # 7 more is allowed at first, and then clearly over 5
    ("plain=20,p1=27,p2=24,p3=28", None)])
def test_an_attacker_that_wins_clearly_more_ends_the_run(machine, wins, end):
    r = machine.run(FAKE_TIES=TIES, FAKE_ATTACK=wins, FAKE_LBR6_SD=1)
    assert r.returncode == 0, r.err
    s, text = machine.read("summary"), prepare().STEPS.result(machine.dir)
    o = s["outcome"]
    if end is None:
        assert o["end"] == "trained" and "NO EXAM before the manager has seen this: fcpa6 wins over 5 more" in text
        return
    assert (o["end"], o["at"], o["seat"], o["allowed"]) == ("stopped early", end, "attack", MC.ATTACK[end])
    assert "what fcpa6 wins more from it than from big-tree reads" in text and "clearly over the" in text and "DONE" not in text


def test_an_attacker_that_reads_too_high_by_luck_doesnt_end_it(machine):
    machine.cfg["attack"].update(deals=4, shard_deals=2)
    r = machine.run(FAKE_TIES=TIES, FAKE_ATTACK="plain=20,p1=30,p2=27,p3=22", FAKE_LBR6_SD=60)
    assert r.returncode == 0 and machine.read("summary")["outcome"]["end"] == "trained", r.err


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
    plan = machine.cfg["training"]["at"]
    assert cut == [{"label": "p3", "planned": plan[2]}] and at[:2] == plan[:2] and at[1] < at[2] < plan[2] and at[2] % 250000 == 0, open(points).read()
    assert s["outcome"] == {"end": "trained", "exam": f"weak-seats-{at[2]}.bps"}
    text = prepare().STEPS.result(machine.dir)
    assert "p3 was over its time: its file was planned at 1,190,000,000 rounds" in text
    assert "NO EXAM before the manager has seen this: it has only 5" in text        # under 60% of big-tree's rounds


def test_without_time_for_another_file_the_run_ends_with_the_ones_it_has(machine):
    json.dump([[0, 60 * (MC.END_BY - 5)]], open(os.path.join(machine.dir, J.CLOCK), "w"))
    r = machine.run(FAKE_TIES=TIES)
    assert r.returncode == 0, r.err
    o = machine.read("summary")["outcome"]
    assert (o["end"], o["at"], o["file"]) == ("stopped early", "p1", "weak-seats-408750000.bps") and 0 < o["minutes_left"] < 5.1
    assert "too few for the next file" in prepare().STEPS.result(machine.dir)


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    T.stop_when(machine, lambda: os.path.exists(points) and len(machine.calls("train")) > 1, FAKE_TIES=TIES)
    r = machine.run(FAKE_TIES=TIES)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == machine.cfg["training"]["at"] and s["outcome"]["end"] == "trained"
    assert len(machine.calls("stretch")) == 1       # the start isn't read again


@pytest.mark.parametrize("change", [
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("weak_seats"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(weak_seats=None),
    lambda c: c["training"].pop("change"),
    lambda c: c["training"].update(change="tremble"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(threads=65),
    lambda c: c["training"]["trainer"].update(goes_on_from={}),
    lambda c: c["training"]["trainer"].pop("sharing"),
    lambda c: c["training"]["trainer"].update(written_first=False),
    lambda c: c["training"].update(at=K.BIG_TREE[:2]),
    lambda c: c["training"].update(at=[1, *K.BIG_TREE[1:]]),
    lambda c: c["training"].update(at=[K.BIG_TREE[1], K.BIG_TREE[0], K.BIG_TREE[2]]),
    lambda c: c["training"].update(max_iterations=1000000000),
    lambda c: c["files"].pop("plain"),
    lambda c: c["training"].update(slowest_start=100000),
    lambda c: c.update(match_threads=64),
    lambda c: c["matches"].pop("p2c"),
    lambda c: c.pop("stop"),
    lambda c: c["stop"].update(p3=1),
    lambda c: c.pop("attack"),
    lambda c: c["attack"].update(settings="off6"),
    lambda c: c["attack"].update(deals=30001),
    lambda c: c["attack"]["stop"].update(p3=5),
    lambda c: c.update(play="R+"),
    lambda c: c["sources"]["python"].pop("tools/full_size/job.py"),
    lambda c: c.update(kind="hands-file"),
])
def test_a_config_that_makes_no_sense_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the launch's small steps --------------------------------------------------------------------

def prepare():
    spec = importlib.util.spec_from_file_location("weak_seats_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """prepare.py on copies of the committed files that it writes, and a gcloud that lists what a file says."""
    prep = prepare()
    monkeypatch.setattr(MC, "FORM", str(tmp_path / "form.json"))
    (tmp_path / "form.json").write_text(json.dumps({"chance": None, "kinds": None, "reading": None}))        # as before step 0
    shutil.copy(os.path.join(FOLDER, "cloud-hands-file-3.env.example"), tmp_path)
    prep.HERE = prep.STEPS.b.HERE = str(tmp_path)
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


def test_the_form_goes_in_once_a_reading_is_named(kit):
    assert "NOTHING WRITTEN" in kit.form("0.1", "GTDR", " ")
    assert MC.form()["chance"] is None
    assert kit.form("0.05", "GTDR", "weak_seats/README.md, the reading") == "wrote weak seats with a chance of 0.05 and the kinds GTDR, the last file after 1,290,000,000 rounds"
    with open(os.path.join(kit.HERE, "weak-seats-full.json")) as f:
        assert json.load(f) == MC.plan()
    assert MC.launch()["training"]["trainer"]["spec"]["training"]["weak_seats"] == {**SEATS, "chance": 0.05}
    with pytest.raises(SystemExit):
        kit.form("0.3", "GTDR", "a page")       # nobody has read it
    assert MC.form()["chance"] == 0.05


def test_the_settings_pass_the_cloud_tools_own_check(kit):
    with pytest.raises(SystemExit, match="aren't chosen yet"):
        kit.STEPS.settings(str(kit.conf))
    kit.form("0.1", "GTDR", "a page")
    assert kit.STEPS.settings(str(kit.conf)) == "ready: weak seats with a chance of 0.1 and the kinds GTDR, cap $6.00, from a page"
    s = cloud.load(str(kit.conf / "cloud-hands-file-3.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "hands-file-3")
    assert s.BUDGET_USD == 6.0 and s.DISK_SIZE_GB == 500 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
    assert s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True and s.TRAINER_PYTHON_MODULE == J.main.__module__
    assert (s.TRAINER_CARGO_BIN, s.TRAINER_CARGO_PACKAGE) == ("trainer", "trainer")
    assert {"log.jsonl", "stages.jsonl", "weak-seats-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    J.check_config(json.load(open(s.TRAINER_CONFIG)))
    assert "stop" in kit.STEPS.settings(str(kit.conf))       # never written over


def test_the_two_files_are_looked_for_in_the_bucket(kit, capfd):
    kit.form("0.1", "GTDR", "a page")
    kit.STEPS.settings(str(kit.conf))
    r4, plain = "six-lean-1/artifacts/strategy-4096000000.bps", "hands-file-2/artifacts/hands-file-1438500000.bps"
    whole = {r4: 5881958700, plain: 16501669795}
    for there, said in ((whole, "the bucket has R4 and big-tree"), ({r4: 5881958700}, "hands-file-1438500000.bps ISN'T"),
                        ({**whole, plain: 5}, "hands-file-1438500000.bps ISN'T"), ({plain: 16501669795}, "strategy-4096000000.bps ISN'T")):
        kit.there.write_text(json.dumps(there))
        assert kit.STEPS.bucket(str(kit.conf)).startswith(said)
    assert "bucket-b" not in "".join(capfd.readouterr())


def test_the_time_and_the_price():
    """All training ends early enough for the last file, its matches and the uploads, and the speed that the lab expects trains every round."""
    s = cloud.load(os.path.join(FOLDER, "cloud-hands-file-3.env.example"), environ={}, require_file=True)
    hour = 1.52 + s.disk_price_per_hour
    cap = 60 * s.BUDGET_USD / hour
    assert MC.END_BY + 17 < cap - s.BUDGET_MARGIN_MINUTES + 1 and MC.END_BY + 17 + 116e9 / 65e6 / 60 < cap
    # The build and the two files, another start of the trainer for each file, and each early file with its matches and its attack.
    for_training = 60 * (MC.END_BY - 15 - 5 - 3 * 2.5 - 2 * (3.5 + 4) - 5 - 2.5)
    speed = {0.02: 0.96, 0.05: 0.9, 0.1: 0.83, 0.2: 0.7}       # against big-tree's, on 4 threads (README.md, part 1)
    assert set(speed) == set(MC.LAST)
    for p, last in MC.LAST.items():
        assert 0.97 * last < 198613 * speed[p] * for_training, p
    # The slowest run that no stop ends has a last file that prepare.py lets through.
    assert K.ENOUGH < MC.SLOWEST * for_training / K.BIG_TREE[2] < 0.67

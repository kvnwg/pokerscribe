"""The next tree's full-size training (tools/full_size/next_tree.py): the config is big-tree's but for the tree and the length, the run with the
attacker with other bets at its end, the stops by length and form, and the launch's small steps. What it shares with the other kit is tested in
test_weak_seats.py."""
import importlib.util
import json
import os
import shutil
import time

import pytest

from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import next_tree as MC
from tools.full_size.tests import test_weak_seats as W
from tools.hands_file import make_config as H

FOLDER = os.path.join(W.T.ROOT, "docs", "research", "runs", "next_tree", "full_size")
FORM = {"form": "wide", "length": "long", "reading": "a page"}
SHORT, TWO = {**FORM, "length": "short"}, {**FORM, "form": "two"}
FORMS = [FORM, SHORT, TWO, {**TWO, "length": "short"}]


class Machine(W.Machine):
    plan = staticmethod(lambda: MC.plan(FORM))

    def __init__(self, tmp):
        super().__init__(tmp)
        self.cfg["attack"]["last"].update(deals=40, shard_deals=20)


@pytest.fixture
def machine(tmp_path, monkeypatch):
    chosen(tmp_path, monkeypatch, FORM)
    return Machine(str(tmp_path))


def chosen(tmp_path, monkeypatch, f):
    """form.json, as step 0 leaves it."""
    path = tmp_path / "form.json"
    path.write_text(json.dumps(f))
    monkeypatch.setattr(MC, "FORM", str(path))


@pytest.fixture
def trees(tmp_path, monkeypatch):
    """The lab's page, as it has to be."""
    path = tmp_path / "trees.txt"
    path.write_text(f"mwi six-mwi\nwide {MC.WIDE}\nbetween {MC.BETWEEN}\n")
    monkeypatch.setattr(MC, "TREES", str(path))
    return path


def prepare():
    spec = importlib.util.spec_from_file_location("next_tree_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan ----------------------------------------------------------------------------------

@pytest.mark.parametrize("f", FORMS)
def test_the_training_is_big_trees_but_for_the_tree_the_length_and_the_seed(f):
    with open(os.path.join(H.ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "hands-file.json")) as x:
        old = json.load(x)          # the plan that big-tree was launched with
    cfg = MC.plan(f)
    new, before = cfg["training"]["trainer"], old["training"]["trainer"]
    assert new["spec"].pop("menu") == "spec:" + {"wide": MC.WIDE, "two": MC.BETWEEN}[f["form"]] and before["spec"].pop("menu") == "six-mwi"
    assert before["spec"].pop("limp") == "merged" and "limp" not in new["spec"] and MC.WIDE.endswith(" limp=merged") and MC.BETWEEN.endswith(" limp=merged")
    assert (new["spec"]["training"].pop("seed"), before["spec"]["training"].pop("seed")) == (1318276, 1317451)
    assert (new.pop("every_minutes"), before.pop("every_minutes")) == (50.0, 30.0)
    linear, was = new["spec"]["training"].pop("linear"), before["spec"]["training"].pop("linear")
    assert new == before
    # The discounts take the same part of the training as big-tree's, about 31%, and end before the second file.
    at = cfg["training"]["at"]
    assert linear[1] / at[-1] == pytest.approx(was[1] / K.BIG_TREE[2], rel=0.02) and linear[1] / linear[0] == was[1] / was[0] and linear[1] <= at[1]
    assert cfg["tables"] == old["tables"] and cfg["files"]["R4"] == old["files"]["R4"] and cfg["files"]["plain"]["file"] == "hands-file-1438500000.bps"


def test_the_stops_go_by_the_rounds_and_two_has_more_room():
    stops = lambda f: (MC.plan(f)["training"]["at"], *MC.plan(f)["stop"].values(), *MC.plan(f)["attack"]["stop"].values())  # noqa: E731
    assert stops(FORM) == (K.BIG_TREE, 1.5, 0.75, 8.0, 5.0)
    assert stops(SHORT) == ([204250000, *K.BIG_TREE[:2]], 3.0, 1.5, 8.0, 8.0)
    assert stops(TWO) == (K.BIG_TREE, 4.5, 3.75, 11.0, 8.0)


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "next-tree-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_form_that_a_reading_chose_and_the_labs_own_tree(trees):
    for f in FORMS:
        cfg = MC.launch(f)
        assert MC.same_plan(cfg, MC.plan(f)) and "tools/full_size/job.py" in cfg["sources"]["python"]
    for f in ({"form": None, "length": None, "reading": None}, {**FORM, "reading": None}, {**FORM, "length": None}):
        with pytest.raises(SystemExit, match="aren't chosen yet"):
            MC.launch(f)
    for f in ({**FORM, "form": "lean"}, {**FORM, "length": "longer"}):
        with pytest.raises(SystemExit, match="a form out of wide, two and a length out of long, short"):
            MC.launch(f)
    trees.write_text(trees.read_text().replace("3x,4.3x", "3x,4.4x"))
    with pytest.raises(SystemExit, match="has no `wide` with this kit's menu"):
        MC.launch(FORM)
    assert MC.launch(TWO)
    trees.unlink()
    with pytest.raises(SystemExit, match="has no `between` with this kit's menu"):
        MC.launch(TWO)


def test_the_labs_page_has_this_kits_trees_once_it_is_here():
    if os.path.exists(MC.TREES):
        MC.known(FORM), MC.known(TWO)


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    r = machine.run(FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7", FAKE_ATTACK="plain=20,p1=24,p2=23,p3=22", FAKE_LAST="plain=50,p1=99,p2=99,p3=41", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s, at = machine.read("summary"), K.BIG_TREE
    assert s["points"] == {**s["points"], "at": at, "cut": []} and s["outcome"] == {"end": "trained", "exam": "next-tree-1438500000.bps"} and s["kind"] == "next-tree"
    assert machine.calls("train") == [["7000000", "408750000"], ["408750000", "817750000"], ["817750000", "1438500000"]]
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told the same
        x = machine.leg(leg)
        assert x["spec"]["menu"] == "spec:" + MC.WIDE and "limp" not in x["spec"] and "weak_seats" not in x["spec"]["training"] and x["stage_prefix"] == "next-tree"
    # fcpa6 plays every file, and the attacker with other bets only the last one and big-tree.
    said = {(x[0], x[1], x[2]) for x in machine.calls("lbr6")}
    files = ["hands-file-1438500000", *(f"next-tree-{x}" for x in at)]
    assert said == {(f, "fcpa6", "1318282") for f in files} | {(f, "off6", "1318295") for f in (files[0], files[-1])} and len(machine.calls("lbr6")) == 12
    assert ["attack_last" in x for x in s["curve"]] == [False, False, True]
    last = s["curve"][-1]["attack_last"]
    assert last["more"]["bb100"] == pytest.approx(-9, abs=1) and last["wins"]["bb100"] == pytest.approx(41, abs=1.5)
    assert not os.path.exists(os.path.join(machine.dir, "checkpoint.ckpt"))         # its upload would take half an hour, for nobody
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n        # a second start does nothing again
    text = prepare().STEPS.result(machine.dir)
    assert "For the exam: next-tree-1438500000.bps" in text and "NO EXAM" not in text
    assert f"the same for the attacker with other bets {last['more']['bb100']:+.2f} ± " in text


def test_a_file_with_too_few_rounds_is_asked_about(machine):
    assert machine.run(FAKE_TIES=W.TIES).returncode == 0
    path = os.path.join(machine.dir, "s1b-bp2-summary.json")
    s = machine.read("summary")
    for share, asked in ((0.91, 0), (0.89, 1)):
        s["training"]["files"][-1]["iterations"] = int(share * K.BIG_TREE[2])
        with open(path, "w") as f:
            json.dump(s, f)
        assert prepare().STEPS.result(machine.dir).count("NO EXAM before the manager has seen this: it has only 8") == asked


def test_another_tree_is_refused_before_it_trains(machine):
    r = machine.run(FAKE_PLACES=8250834215)
    assert r.returncode == 2 and "isn't the one that was asked for: 8,24" in r.err and "not 11,379,723,991" in r.err and not machine.calls("train")
    assert not os.path.exists(os.path.join(machine.dir, "s1b-bp2-speed.json"))


def test_the_supervisors_stop_at_the_cap_ends_the_training_in_time(machine):
    """A dearer machine, or hours of waiting after a Spot stop: the cap comes before `end_by`, and the supervisor says when."""
    machine.cfg["training"]["least_seconds"] = 0.5
    r = machine.run(FAKE_SLOW=3, FAKE_TIES=W.TIES, PSCLOUD_STOP_AT=time.time() + J.AFTER + 9)
    s = machine.read("summary")
    at, cut = s["points"]["at"], s["points"]["cut"]
    assert r.returncode == 0 and cut == [{"label": "p3", "planned": K.BIG_TREE[2]}] and at[1] < at[2] < K.BIG_TREE[2], r.err
    assert s["outcome"] == {"end": "trained", "exam": f"next-tree-{at[2]}.bps"} and "attack_last" in s["curve"][-1]


def test_a_run_that_is_only_stopped_keeps_its_checkpoint(machine):
    points = os.path.join(machine.dir, J.POINTS)
    W.T.stop_when(machine, lambda: os.path.exists(points) and len(machine.calls("train")) > 1, FAKE_TIES=W.TIES)
    assert os.path.exists(os.path.join(machine.dir, "checkpoint.ckpt"))


def test_an_attacker_with_other_bets_stops_nothing_but_the_page_asks(machine):
    r = machine.run(FAKE_TIES=W.TIES, FAKE_LAST="plain=50,p3=58", FAKE_LBR6_SD=2)
    assert r.returncode == 0 and machine.read("summary")["outcome"]["end"] == "trained", r.err
    text = prepare().STEPS.result(machine.dir)
    assert text.count("NO EXAM before the manager has seen this") == 1 and "the attacker with other bets wins clearly more from it than from big-tree, +" in text


def test_both_attackers_take_r4s_play_before_the_flop_against_every_file(machine):
    """Else the engine takes the attacked file's own, and the two wouldn't be one attacker."""
    assert machine.run(FAKE_TIES=W.TIES).returncode == 0
    d = machine.dir
    said = [json.load(open(os.path.join(d, x)))["command"] for x in os.listdir(d) if ("attack-" in x or "-last-" in x) and x.endswith(".done.json")]
    assert len(said) == 12 and {x[x.index("--play") + 1].split("?")[0] for x in said} == {"blueprint:strategy-4096000000.bps"}


def test_an_attacker_with_other_bets_that_fails_doesnt_take_the_run_with_it(machine):
    r = machine.run(FAKE_TIES=W.TIES, FAKE_FAIL="lbr6:1318295:0=9")
    s = machine.read("summary")
    assert r.returncode == 0 and s["complete"] and s["outcome"]["end"] == "trained" and "attack_last" not in s["curve"][-1], r.err
    text = prepare().STEPS.result(machine.dir)
    assert "DONE. For the exam: next-tree-1438500000.bps" in text and "NO EXAM before the manager has seen this: the attacker with other bets didn't get through" in text


def test_a_file_that_plays_two_files_part_may_misread_big_tree(machine, tmp_path, monkeypatch):
    """What ends `wide` doesn't end `between`, and the page asks later too."""
    machine.cfg.update({k: MC.plan(TWO)[k] for k in ("stop",)})
    r = machine.run(FAKE_TIES="plain=0,p1=-3,p2=-3,p3=-3", FAKE_SE=0.05)
    assert r.returncode == 0 and machine.read("summary")["outcome"]["end"] == "trained", r.err
    assert "it loses more than 0.75 to big-tree in one seating" in prepare().STEPS.result(machine.dir)
    chosen(tmp_path, monkeypatch, TWO)
    assert "NO EXAM" not in prepare().STEPS.result(machine.dir)


@pytest.mark.parametrize("ties, wins, end, seat", [
    ("plain=0,p1=-1.8", "plain=0", "p1", "alone"), ("plain=0,p2=-1", "plain=0", "p2", "alone"), ("plain=0", "plain=20,p2=27", "p2", "attack")])
def test_the_stops_end_it(machine, ties, wins, end, seat):
    r = machine.run(FAKE_TIES=ties, FAKE_SE=0.05, FAKE_ATTACK=wins, FAKE_LBR6_SD=1)
    assert r.returncode == 0, r.err
    o = machine.read("summary")["outcome"]
    assert (o["end"], o["at"], o["seat"]) == ("stopped early", end, seat) and not [x for x in machine.calls("lbr6") if x[1] == "off6"]


@pytest.mark.parametrize("change", [
    lambda c: c["training"].update(change="weak_seats"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(linear=[1, 900000000]),
    lambda c: c["attack"].update(last={}),
    lambda c: c["attack"]["last"].update(settings="fcpa6"),
    lambda c: c["attack"]["last"].update(deals=30001),
    lambda c: c["attack"]["last"].update(deals=0),
    lambda c: c["attack"]["last"].update(stop={"p1": 1.0}),
    lambda c: c["attack"]["last"].pop("seed"),
    lambda c: c["training"].update(places=11.4e9),
])
def test_a_config_that_makes_no_sense_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the launch's small steps --------------------------------------------------------------------

@pytest.fixture
def steps(tmp_path, monkeypatch, trees):
    """prepare.py on copies of the committed files that it writes."""
    chosen(tmp_path, monkeypatch, {"form": None, "length": None, "reading": None})
    shutil.copy(os.path.join(FOLDER, "cloud-next-tree-1.env.example"), tmp_path)
    prep = prepare()
    prep.STEPS.b.HERE = str(tmp_path)
    prep.conf = str(tmp_path / "conf")
    os.mkdir(prep.conf)
    with open(os.path.join(prep.conf, "cloud-fast64.env"), "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    return prep


def test_the_form_goes_in_once_a_reading_is_named(steps, trees):
    assert "NOTHING WRITTEN" in steps.form("wide", "long", " ") and MC.form()["form"] is None
    for bad in (("lean", "long"), ("wide", "longer")):
        with pytest.raises(SystemExit):
            steps.form(*bad, "a page")
    assert steps.form("two", "short", "next_tree/README.md") == "wrote the tree `between`, the short training, the last file after 817,750,000 rounds"
    with open(os.path.join(steps.STEPS.b.HERE, "next-tree-full.json")) as f:
        assert json.load(f) == MC.plan() == MC.plan({**TWO, "length": "short"})
    trees.unlink()
    with pytest.raises(SystemExit, match="the lab read another tree"):
        steps.form("wide", "long", "a page")
    assert MC.form()["form"] == "two"


@pytest.mark.parametrize("which, length, cap", [("wide", "long", 9.5), ("two", "short", 7.5)])
def test_the_settings_pass_the_cloud_tools_own_check(steps, which, length, cap):
    with pytest.raises(SystemExit, match="aren't chosen yet"):
        steps.STEPS.settings(steps.conf)
    steps.form(which, length, "a page")
    said = steps.STEPS.settings(steps.conf)
    assert said.startswith("ready: the tree `") and said.endswith(f"the {length} training, cap ${cap:.2f}, from a page")
    s = cloud.load(os.path.join(steps.conf, "cloud-next-tree-1.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME, s.BUDGET_USD) == ("p", "bucket-b", "s", "next-tree-1", cap)
    assert s.MACHINE_TYPE == "c4a-standard-64" and s.spot and s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_PYTHON_MODULE == J.main.__module__ and (s.TRAINER_CARGO_BIN, s.TRAINER_CARGO_PACKAGE) == ("trainer", "trainer")
    assert {"log.jsonl", "stages.jsonl", "next-tree-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    J.check_config(json.load(open(s.TRAINER_CONFIG)))
    assert "stop" in steps.STEPS.settings(steps.conf)       # never written over


def example():
    return cloud.load(os.path.join(FOLDER, "cloud-next-tree-1.env.example"), environ={}, require_file=True)


def test_the_disk_and_the_memory_hold_it():
    s, slots = example(), max(MC.SLOTS.values())
    assert 12 * slots / 1e9 <= s.CHECKPOINT_GB < 12 * slots / 1e9 + 1
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB == 500 and s.CHECKPOINTS_ON_DISK == 2       # the trainer waits for room (engine, `has_room`)
    assert s.CHECKPOINT_GB * 1000 / s.DISK_THROUGHPUT_MBPS < 0.6 * s.PREEMPTION_NOTICE_SECONDS      # a save fits into Google's notice
    c = MC.plan(FORM)
    # A process takes its memory and a quarter to spare (tools/s1b_r0s/job.py), and all of a file's matches have to fit.
    assert 1.25 * c["memory"]["shard_gb"]["arena"] * c["slots"] / c["match_threads"] + c["memory"]["reserve_gb"] < 256


@pytest.mark.parametrize("length", sorted(MC.LENGTH))
def test_the_time_and_the_price(length):
    """All training ends early enough for the last file, its matches and the uploads, and the speed that the lab expects trains every round."""
    # With today's price `end_by` comes before the supervisor's stop. With a dearer one the job asks and ends its training a little earlier.
    s, x = example(), MC.LENGTH[length]
    hour = 1.74 + s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour         # the dearest machine that LAUNCH.md, step 4, lets through
    assert s.SPOT_PRICE_PER_HOUR < 1.74 and x["cap"] <= s.BUDGET_USD
    # Minutes. After a training that the time cut off: its save, one more start with the file and a save, the matches, fcpa6 and the other attacker.
    cap, after = 60 * x["cap"] / hour, 1.5 + 9 + 4.5 + 2.5 + 2.5
    today = 60 * x["cap"] / (s.SPOT_PRICE_PER_HOUR + s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour)
    assert after < J.AFTER / 60 and x["end_by"] + J.AFTER / 60 < today - s.BUDGET_MARGIN_MINUTES
    assert x["end_by"] + after < cap - s.BUDGET_MARGIN_MINUTES
    # Of the two states that a cut leaves, the second is deleted: one goes up, and the last file beside it. The small results don't wait for them.
    assert x["end_by"] + 1.5 + 160e9 / 75e6 / 60 < cap
    # Before the last training is over: the build and the files, four starts of the trainer, two files, two files' matches, three files' attacks.
    for_training = 60 * (x["end_by"] - 19 - 27 - 9 - 7.5)
    assert x["at"][-1] < 0.77 * 198613 * for_training                       # `wide` made 0.77 of today's rounds here (README.md, part 1)
    assert 0.6 < x["slowest"] * for_training / x["at"][-1] < 0.67            # the slowest run that no stop ends: `result` asks about its file (ENOUGH)
    assert x["slowest_start"] / x["slowest"] == pytest.approx(227144 / 198613, rel=0.02)

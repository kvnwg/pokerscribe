"""The one tree's full-size training (tools/full_size/one_tree.py): the config is the next tree's but for the sharing, the tree, the seeds and the
machine, a trainer that doesn't share is stopped before it trains, and the launch's small steps. What it has in common with the other kits is tested
in test_weak_seats.py and test_next_tree.py."""
import importlib.util
import json
import os
import shutil

import pytest

from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import next_tree as N
from tools.full_size import one_tree as MC
from tools.full_size.tests import test_weak_seats as W

FOLDER = os.path.dirname(MC.FORM)
RICH6 = {"form": "rich6", "reading": "a page"}
FORMS = [RICH6, {**RICH6, "form": "rich"}]
AT = N.LENGTH["short"]["at"]


class Machine(W.Machine):
    plan = staticmethod(lambda: MC.plan(RICH6))

    def __init__(self, tmp):
        super().__init__(tmp)
        self.cfg["attack"]["last"].update(deals=40, shard_deals=20)


def chosen(tmp_path, monkeypatch, f):
    """form.json, as step 0 leaves it."""
    path = tmp_path / "form.json"
    path.write_text(json.dumps(f))
    monkeypatch.setattr(MC, "FORM", str(path))


@pytest.fixture
def machine(tmp_path, monkeypatch):
    chosen(tmp_path, monkeypatch, RICH6)
    return Machine(str(tmp_path))


@pytest.fixture
def trees(tmp_path, monkeypatch):
    """The lab's page, as it has to be."""
    path = tmp_path / "trees.txt"
    path.write_text(f"mwi own six-mwi\nrich spr13 {MC.RICH}\nrich6 spr13 {MC.RICH6}\n")
    monkeypatch.setattr(MC, "TREES", str(path))
    return path


def prepare():
    spec = importlib.util.spec_from_file_location("one_tree_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan ----------------------------------------------------------------------------------

@pytest.mark.parametrize("f", FORMS)
def test_it_is_the_next_trees_training_but_shared(f):
    new, old = MC.plan(f), N.plan({"form": "wide", "length": "short", "reading": "a page"})
    a, b = new["training"]["trainer"], old["training"]["trainer"]
    assert a["spec"].pop("share") == "spr13" and "share" not in b["spec"]
    assert a["spec"].pop("menu") == "spec:" + MC.TREE[f["form"]] and b["spec"].pop("menu") == "spec:" + N.WIDE
    assert a["spec"]["training"].pop("seed") == 1319721 and b["spec"]["training"].pop("seed")
    assert (a.pop("every_minutes"), b.pop("every_minutes")) == (30.0, 50.0)     # a save is as quick here as big-tree's was
    assert a == b and new["training"]["at"] == AT and new["training"]["places"] == MC.SLOTS[f["form"]]
    assert (new["stop"], new["attack"]["stop"]) == (old["stop"], old["attack"]["stop"]) and new["tables"] == old["tables"] and new["files"] == old["files"]
    seeds = [1319721, *(new["matches"][f"p1{x}"]["seed"] for x in "abcd"), new["attack"]["seed"], new["attack"]["last"]["seed"]]
    assert seeds == list(range(1319721, 1319728))


def test_the_trees_differ_in_the_big_raises_and_the_smallest_bet_alone():
    a, b = (dict(x.split("=", 1) for x in MC.TREE[k].split(" ")) for k in ("rich", "rich6"))
    assert set(a) == set(b) and {k: (a[k], b[k]) for k in a if a[k] != b[k]} == {
        **{f"pre_{x}": ("2.5x+1.5l,a/3x,1.25,a/2.25x,1.1,a/a", "2.5x+1.5l,6x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a") for x in ("hu", "mw")},
        "open_sb": ("3x+1.5l,a", "3x+1.5l,6x+1.5l,a"), **{f"{x}_hu": (a[f"{x}_hu"], "m," + a[f"{x}_hu"]) for x in ("flop", "turn", "river")}}


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "one-tree-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_form_that_a_reading_chose_and_the_labs_own_tree(trees):
    for f in FORMS:
        assert MC.same_plan(MC.launch(f), MC.plan(f))
    for f in ({"form": None, "reading": None}, {**RICH6, "reading": None}):
        with pytest.raises(SystemExit, match="isn't chosen yet"):
            MC.launch(f)
    with pytest.raises(SystemExit, match="a form out of rich6, rich"):
        MC.launch({**RICH6, "form": "lean"})
    whole = trees.read_text()
    for wrong in (whole.replace("6x+1.5l", "5x+1.5l"), whole.replace("rich6 spr13", "rich6 own")):
        trees.write_text(wrong)
        with pytest.raises(SystemExit, match="has no `rich6` with this kit's sharing and menu"):
            MC.launch(RICH6)
    trees.unlink()
    with pytest.raises(SystemExit, match="the lab read another tree"):
        MC.launch(RICH6)


def test_the_labs_page_has_this_kits_trees_once_it_is_here():
    if os.path.exists(MC.TREES):
        MC.known(FORMS[0]), MC.known(FORMS[1])


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    r = machine.run(FAKE_PLACES=MC.SLOTS["rich6"], FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7", FAKE_ATTACK="plain=20,p1=24,p2=23,p3=22", FAKE_LAST="plain=50,p1=99,p2=99,p3=41", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["outcome"] == {"end": "trained", "exam": f"one-tree-{AT[-1]}.bps"} and s["kind"] == "one-tree" and s["points"]["at"] == AT
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told to share
        x = machine.leg(leg)
        assert x["spec"]["menu"] == "spec:" + MC.RICH6 and x["spec"]["share"] == "spr13" and x["stage_prefix"] == "one-tree"
    text = prepare().STEPS.result(machine.dir)
    assert f"For the exam: one-tree-{AT[-1]}.bps" in text and "NO EXAM" not in text


def test_a_trainer_that_does_not_share_is_stopped_before_it_trains(machine):
    """Without sharing the same menu has 22.8 billion places, three times as many."""
    r = machine.run(FAKE_PLACES=22810000000)
    assert r.returncode == 2 and "isn't the one that was asked for" in r.err and "not 7,798,495,715" in r.err and not machine.calls("train")


# --- the launch's small steps ------------------------------------------------------------------

@pytest.fixture
def steps(tmp_path, monkeypatch, trees):
    """prepare.py on copies of the committed files that it writes."""
    chosen(tmp_path, monkeypatch, {"form": None, "reading": None})
    shutil.copy(os.path.join(FOLDER, "cloud-one-tree-1.env.example"), tmp_path)
    prep = prepare()
    prep.STEPS.b.HERE = str(tmp_path)
    prep.conf = str(tmp_path / "conf")
    os.mkdir(prep.conf)
    with open(os.path.join(prep.conf, "cloud-fast64.env"), "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    return prep


def test_the_form_goes_in_once_a_reading_is_named_and_the_settings_pass(steps):
    assert "NOTHING WRITTEN" in steps.form("rich6", " ") and MC.form()["form"] is None
    with pytest.raises(SystemExit, match="isn't chosen yet"):
        steps.STEPS.settings(steps.conf)
    with pytest.raises(SystemExit, match="a form out of"):
        steps.form("lean", "a page")
    assert steps.form("rich", "a page") == "wrote the tree `rich`, shared after the flop, the last file after 817,750,000 rounds"
    assert steps.STEPS.settings(steps.conf) == "ready: the tree `rich`, shared after the flop, cap $6.00, from a page"
    s = cloud.load(os.path.join(steps.conf, "cloud-one-tree-1.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and (s.RUN_NAME, s.BUDGET_USD, s.MACHINE_TYPE) == ("one-tree-1", 6.0, "c4a-highcpu-64")
    assert s.spot and s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True and s.TRAINER_PYTHON_MODULE == J.main.__module__
    assert (s.TRAINER_CARGO_BIN, s.TRAINER_CARGO_PACKAGE) == ("trainer", "trainer")
    assert {"log.jsonl", "stages.jsonl", "one-tree-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert cfg["training"]["places"] == MC.SLOTS["rich"]
    assert "stop" in steps.STEPS.settings(steps.conf)       # never written over


def example():
    return cloud.load(os.path.join(FOLDER, "cloud-one-tree-1.env.example"), environ={}, require_file=True)


def test_the_disk_and_the_memory_hold_it():
    s, slots, c = example(), max(MC.SLOTS.values()), MC.plan(RICH6)
    assert 12 * slots / 1e9 <= s.CHECKPOINT_GB < 12 * slots / 1e9 + 1
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB == 350 and s.CHECKPOINTS_ON_DISK == 2
    assert s.CHECKPOINT_GB * 1000 / s.DISK_THROUGHPUT_MBPS < 0.6 * s.PREEMPTION_NOTICE_SECONDS      # a save fits into Google's notice
    assert s.CHECKPOINT_GB < 99.1                   # big-tree's, which ran on this machine with 110.8 GB at the most
    # A process takes 4.7 GB with this tree (dry_run/README.md) and gets a quarter to spare (tools/s1b_r0s/job.py). 16 of them use all 64 cores, and
    # the machine has 134.8 GB as the system counts it.
    assert c["match_threads"] == 4 and c["slots"] // c["match_threads"] == 16
    assert 1.25 * c["memory"]["shard_gb"]["arena"] * 16 + c["memory"]["reserve_gb"] < 134.8
    assert c["memory"]["reserve_gb"] > (2 * slots + 16501669795 + 5881958700) / 1e9         # the three files, mapped


def test_the_time_and_the_price():
    """All training ends early enough for the last file, its matches and the uploads, and the speed that is expected trains every round."""
    s, x = example(), MC.LENGTH
    hour = 1.50 + s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour          # the dearest machine that LAUNCH.md, step 4, lets through
    assert s.SPOT_PRICE_PER_HOUR < 1.50 and x["cap"] == s.BUDGET_USD
    cap = 60 * x["cap"] / hour
    # Minutes. After a training that the time cut off: its save, one more start with the file and a save, the matches, fcpa6 and the other attacker.
    after = 1 + 6 + 7 + 4 + 4
    assert after <= J.AFTER / 60 and x["end_by"] + J.AFTER / 60 <= cap - s.BUDGET_MARGIN_MINUTES
    assert x["end_by"] + 1 + (s.CHECKPOINT_GB + 16) * 1000 / 75 / 60 < cap      # the last save and file going up
    # Before the last training is over: the build and the files, four starts of the trainer, two files, two files' matches, three files' attacks.
    for_training = 60 * (x["end_by"] - 19 - 19 - 14 - 11)
    assert x["at"][-1] < 0.70 * 198613 * for_training
    assert 0.55 < x["slowest"] * for_training / x["at"][-1] < 0.67           # the slowest run that no stop ends: `result` asks about its file (ENOUGH)

"""The one tree's full-size training (tools/full_size/one_tree.py): one word chooses the tree and all that hangs on it, the config is else the next
tree's, a trainer with another tree is stopped before it trains, and the launch's small steps. What it has in common with the other kits is tested
in test_weak_seats.py and test_next_tree.py."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import kit
from tools.full_size import next_tree as N
from tools.full_size import one_tree as MC
from tools.full_size.tests import test_weak_seats as W

FOLDER = os.path.dirname(MC.FORM)
FIVE, SIX, WIDE = FORMS = [{"form": x, "reading": "a page"} for x in ("five", "six", "wide")]
AT = N.LENGTH["short"]["at"]
each = pytest.mark.parametrize("f", FORMS, ids=lambda f: f["form"])


class Machine(W.Machine):
    plan = staticmethod(lambda: MC.plan())          # the tree in form.json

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
    chosen(tmp_path, monkeypatch, FIVE)
    return Machine(str(tmp_path))


@pytest.fixture
def trees(tmp_path, monkeypatch):
    """The lab's page, as it has to be."""
    path = tmp_path / "trees.txt"
    path.write_text(f"mwi own six-mwi\nsix spr13 {MC.SIX}\nfive spr13 {MC.FIVE}\nwide own {N.WIDE}\n")
    monkeypatch.setattr(MC, "TREES", str(path))
    return path


def prepare():
    spec = importlib.util.spec_from_file_location("one_tree_prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan ----------------------------------------------------------------------------------

@each
def test_it_is_the_next_trees_training_but_for_the_tree_and_what_hangs_on_it(f):
    x, new, old = MC.FORMS[f["form"]], MC.plan(f), N.plan({"form": "wide", "length": "short", "reading": "a page"})
    a, b = new["training"]["trainer"], old["training"]["trainer"]
    assert a["spec"].pop("share", None) == {"five": "spr13", "six": "spr13", "wide": None}[f["form"]] and "share" not in b["spec"]
    assert a["spec"].pop("menu") == "spec:" + x["menu"] and b["spec"].pop("menu") == "spec:" + N.WIDE
    assert a["spec"]["training"].pop("seed") == 1319721 and b["spec"]["training"].pop("seed")
    assert (a.pop("every_minutes"), b.pop("every_minutes")) == (x["every"], 50.0)
    assert a == b and new["training"]["at"] == AT
    assert (new["stop"], new["attack"]["stop"]) == (old["stop"], old["attack"]["stop"]) and new["tables"] == old["tables"] and new["files"] == old["files"]
    seeds = [1319721, *(new["matches"][f"p1{y}"]["seed"] for y in "abcd"), new["attack"]["seed"], new["attack"]["last"]["seed"]]
    assert seeds == list(range(1319721, 1319728))


def test_wide_is_the_next_trees_own_kit_again():
    """The last fallback: the same menu, places, machine, time and price as in ../full_size, which had its dry run and two readers."""
    a, b = MC.plan(WIDE), N.plan({"form": "wide", "length": "short", "reading": "a page"})
    assert {k: v for k, v in a["training"].items() if k != "trainer"} == {k: v for k, v in b["training"].items() if k != "trainer"}
    assert (a["memory"], a["match_threads"], a["slots"]) == (b["memory"], b["match_threads"], b["slots"]) and MC.cap(WIDE) == N.LENGTH["short"]["cap"]
    old = cloud.load(os.path.join(MC.K.RUNS, "next_tree", "full_size", "cloud-next-tree-1.env.example"), environ={}, require_file=True)
    for k, v in MC.env(WIDE).items():
        assert k in ("BUDGET_USD", "CHECKPOINT_GB") or str(old.values[k]) == str(type(old.values[k])(v)), k


def test_six_has_the_sizes_that_the_page_says():
    a = dict(x.split("=", 1) for x in MC.SIX.split(" "))
    raises = "a/3x,1.25,2,a/2.25x,1.1,a/a"
    assert set(a) == {x.split("=")[0] for x in N.WIDE.split(" ")}
    assert a == {**a, "pre_hu": "2.5x+1.5l,6x+1.5l," + raises, "pre_mw": "2.5x+1.5l,6x+1.5l," + raises, "open_sb": "3x+1.5l,6x+1.5l,a", "limp": "merged",
                 "flop_hu": "0.33,0.5,0.75,1,1.5,a/0.75,a/a"}
    # `five` is the same without the first raise to 6, and nothing else.
    b = dict(x.split("=", 1) for x in MC.FIVE.split(" "))
    assert b == {**a, "pre_hu": "2.5x+1.5l," + raises, "pre_mw": "2.5x+1.5l," + raises, "open_sb": "3x+1.5l,a"}
    x, y = ({k: v for k, v in MC.FORMS[z].items() if k not in ("menu", "checkpoint", "files", "memory")} for z in ("five", "six"))
    assert x == y       # and it has the limits, the machine and the cap that `six` had


def test_the_places_are_the_engines_own_count():
    """counts.txt is what the engine printed. Each tree of a plan has to have exactly these, and no two of them are near each other."""
    with open(os.path.join(FOLDER, "counts.txt")) as x:
        said = {line.split(" ")[0]: json.loads(line[line.index("["):]) for line in x if "[" in line and not line.startswith("#")}
    assert {k: tuple(v) for k, v in said.items()} == MC.ACTIONS
    want = {"five": 5496955745, "six": 6012835315, "wide": 11379723991}
    assert {f["form"]: MC.plan(f)["training"]["places"] for f in FORMS} == want == {k: MC.places(k) for k in MC.FORMS}
    assert {k: MC.places(k, 5) for k in MC.FORMS} == {"five": 425336075, "six": 604380640, "wide": 487469371}       # the dry runs' trees


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "one-tree-full.json")) as f:
        assert json.load(f) == MC.plan()


def test_no_launch_without_a_form_that_a_reading_chose_and_the_labs_own_tree(trees):
    for f in FORMS:
        assert MC.same_plan(MC.launch(f), MC.plan(f))
    for f in ({"form": None, "reading": None}, {**SIX, "reading": None}):
        with pytest.raises(SystemExit, match="isn't chosen yet"):
            MC.launch(f)
    with pytest.raises(SystemExit, match="a form out of five, six, wide"):
        MC.launch({**SIX, "form": "lean"})
    whole = trees.read_text()
    for wrong in (whole.replace("five spr13 pre_hu=2.5x", "five spr13 pre_hu=2x"), whole.replace("five spr13", "five own"), whole.replace("six ", "seven ").replace("five ", "six ")):
        trees.write_text(wrong)
        with pytest.raises(SystemExit, match="has no `five` with this kit's sharing and menu"):
            MC.launch(FIVE)
    trees.unlink()
    with pytest.raises(SystemExit, match="the lab read another tree"):
        MC.launch(FIVE)


def test_a_tree_that_stands_on_the_labs_page_is_this_kits():
    for f in FORMS:
        if MC.lab_tree(f["form"]):
            MC.known(f)


# --- the run -----------------------------------------------------------------------------------

@each
def test_the_whole_run(tmp_path, monkeypatch, f):
    chosen(tmp_path, monkeypatch, f)
    machine, x = Machine(str(tmp_path)), MC.FORMS[f["form"]]
    r = machine.run(FAKE_PLACES=MC.places(f["form"]), FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7", FAKE_ATTACK="plain=20,p1=24,p2=23,p3=22", FAKE_LAST="plain=50,p1=99,p2=99,p3=41", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["outcome"] == {"end": "trained", "exam": f"one-tree-{AT[-1]}.bps"} and s["kind"] == "one-tree" and s["points"]["at"] == AT
    for leg in ("start", "p1", "p2", "p3"):     # every start of the trainer is told the tree, and to share or not
        y = machine.leg(leg)
        assert y["spec"]["menu"] == "spec:" + x["menu"] and y["spec"].get("share") == x["share"] and y["stage_prefix"] == "one-tree"
    steps, there = prepare().STEPS, {x["file"]: x["bytes"] for x in s["training"]["files"]}
    (tmp_path / "cloud-one-tree-1.env").write_text("BUCKET=b\nRUN_NAME=one-tree-1\n")

    def gcloud(cmd, **_):       # the bucket's own list
        file = cmd[-1].split("/")[-1]
        assert cmd[:-1] == ["gcloud", "storage", "ls", "-l"] and cmd[-1] == f"gs://b/runs/one-tree-1/artifacts/{file}"
        return subprocess.CompletedProcess(cmd, 0, f"{there[file]}  2026-12-26T20:00:00Z  {cmd[-1]}\nTOTAL: 1 objects\n".encode() if file in there else b"")
    monkeypatch.setattr(kit.subprocess, "run", gcloud)
    text = steps.result(machine.dir, str(tmp_path))
    assert f"DONE. For the exam: one-tree-{AT[-1]}.bps" in text and "NO EXAM" not in text and "NOT DONE" not in text
    # A file that isn't there, or not whole, may be on the machine's disk alone: then it isn't done, and nobody may clean up.
    last = f"one-tree-{AT[-1]}.bps"
    for size in (there.pop(last) - 1, None):
        there.update({} if size is None else {last: size})
        text = steps.result(machine.dir, str(tmp_path))
        assert f"NOT DONE: {last} can't be seen" in text and "NO `cleanup`" in text and "DONE. For" not in text
        there.pop(last, None)


@each
def test_a_trainer_with_another_tree_is_stopped_before_it_trains(tmp_path, monkeypatch, f):
    """The other forms, big-tree's tree, and the same menu with a copy for every line: 13.2 billion places for `six`, 11.2 for `five` (12.1 as BR6 trains it)."""
    chosen(tmp_path, monkeypatch, f)
    others = {MC.places(k) for k in MC.FORMS if k != f["form"]} | {8250834215} | {"five": {11206732145, 12135781745}, "six": {13210000000}, "wide": {5810000000}}[f["form"]]
    for i, n in enumerate(sorted(others)):
        os.mkdir(tmp_path / str(i))
        machine = Machine(str(tmp_path / str(i)))
        r = machine.run(FAKE_PLACES=n)
        assert r.returncode == 2 and "isn't the one that was asked for" in r.err and f"not {MC.places(f['form']):,}" in r.err and not machine.calls("train"), n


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


@each
def test_the_form_goes_in_once_a_reading_is_named_and_the_settings_pass(steps, f):
    name, x = f["form"], MC.FORMS[f["form"]]
    assert "NOTHING WRITTEN" in steps.form(name, " ") and MC.form()["form"] is None
    with pytest.raises(SystemExit, match="isn't chosen yet"):
        steps.STEPS.settings(steps.conf)
    with pytest.raises(SystemExit, match="a form out of"):
        steps.form("lean", "a page")
    said = f"the tree `{name}`, {'shared after the flop' if x['share'] else 'every line its own copy'}, on {x['machine']['MACHINE_TYPE']}"
    assert steps.form(name, "a page") == f"wrote {said}, the last file after 817,750,000 rounds"
    assert steps.STEPS.settings(steps.conf) == f"ready: {said}, cap ${x['cap']:.2f}, from a page"
    s = cloud.load(os.path.join(steps.conf, "cloud-one-tree-1.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and s.RUN_NAME == "one-tree-1"
    assert {k: str(s.values[k]) for k in MC.env(f)} == {k: str(type(s.values[k])(v)) for k, v in MC.env(f).items()}
    assert s.spot and s.TERMINATION_ACTION == "STOP" and s.DELETE_WHEN_FINISHED is True and s.TRAINER_PYTHON_MODULE == J.main.__module__
    assert (s.TRAINER_CARGO_BIN, s.TRAINER_CARGO_PACKAGE) == ("trainer", "trainer")
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert cfg["training"]["places"] == MC.places(name)
    assert "stop" in steps.STEPS.settings(steps.conf)       # never written over


@pytest.fixture
def made(steps, monkeypatch):
    """Both trees' settings, made ahead. The bucket has what the config names, and nothing is changed in the checkout, whatever this one looks like."""
    steps.dirty = ""
    monkeypatch.setattr(steps.STEPS.b, "subprocess", SimpleNamespace(run=lambda *_, **__: SimpleNamespace(stdout=steps.dirty)))
    monkeypatch.setattr(type(steps.STEPS), "holds", staticmethod(lambda env, run, file, size: size in (16501669795, 5881958700)))
    said = steps.ahead("1.40", "1.70", steps.conf)       # today's prices, under the plan's: the plan's stay
    assert said.count("sources match; the bucket has R4 and big-tree; reckoned at $1.") == 2 and said.endswith("Nothing is chosen and nothing is launched")
    assert "tree `five`" in said and "cap $6.50" in said and "tree `wide`" in said and "cap $7.50" in said
    return steps


@pytest.mark.parametrize("f", [FIVE, WIDE], ids=lambda f: f["form"])
def test_both_are_made_ahead_and_one_word_chooses(made, f):
    name, x, path = f["form"], MC.FORMS[f["form"]], os.path.join(made.conf, "cloud-one-tree-1.env")
    repo = MC.form()
    assert not os.path.exists(path)
    assert "NO LAUNCH" not in made.ahead("1.40", "1.70", made.conf)        # again, after a pull
    assert made.choose(name, "a page", made.conf) == f"CHOSEN: {MC.say(f)}, cap ${x['cap']:.2f}, from a page"
    s = cloud.load(path, environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and (s.RUN_NAME, s.PROJECT, s.BUCKET, float(s.BUDGET_USD)) == ("one-tree-1", "p", "bucket-b", x["cap"])
    assert {k: str(s.values[k]) for k in MC.env(f)} == {k: str(type(s.values[k])(v)) for k, v in MC.env(f).items()}
    assert s.TRAINER_CONFIG == os.path.join(made.conf, "one-tree-1-launch.json") and json.load(open(s.TRAINER_CONFIG)) == MC.launch(f)
    for again in (lambda: made.ahead("1.40", "1.70", made.conf), lambda: made.choose("five", "a page", made.conf)):
        with pytest.raises(SystemExit, match="Stop"):
            again()
    assert MC.form() == repo and made.STEPS.b.PLAN == "one-tree-full.json"       # the repo's own form stays as it is


def test_todays_prices_go_into_the_settings_and_too_high_a_price_stops_the_launch(made):
    said = made.ahead("1.47", "1.80", made.conf).splitlines()
    assert said[0].endswith("reckoned at $1.470 an hour") and "NO LAUNCH" in said[1] and "more than $1.74" in said[1]
    env = {x: made.STEPS.env(os.path.join(made.conf, f"one-tree-1-{x}")) for x in ("five", "wide")}
    assert (float(env["five"]["SPOT_PRICE_PER_HOUR"]), float(env["wide"]["SPOT_PRICE_PER_HOUR"])) == (1.47, 1.80)
    with pytest.raises(SystemExit, match="more than .1.74"):
        made.choose("wide", "a page", made.conf)
    for two in (("0", "1.7"), ("145", "171")):
        with pytest.raises(SystemExit, match="two prices"):
            made.ahead(*two, made.conf)
    made.choose("five", "a page", made.conf)
    assert made.STEPS.env(made.conf)["SPOT_PRICE_PER_HOUR"] == "1.470000"


def test_the_result_is_read_for_the_tree_that_was_chosen(made, monkeypatch):
    seen, repo = [], MC.form()
    monkeypatch.setattr(made.STEPS, "result", lambda folder, conf: seen.append((folder, MC.form()["form"], made.STEPS.env(conf)["RUN_NAME"])) or "DONE")
    made.choose("wide", "a page", made.conf)
    assert made.result("down", made.conf) == "DONE" and seen == [("down", "wide", "one-tree-1")] and MC.form() == repo


def test_choosing_stops_with_an_error_so_that_the_launch_behind_it_doesnt_run(made, monkeypatch):
    path = os.path.join(made.conf, "one-tree-1-wide", "cloud-one-tree-1.env")
    with open(path) as x:
        good = x.read()
    for word, page, match in (("six", "a page", "one of five, wide"), ("wide", " ", "one of five, wide")):
        with pytest.raises(SystemExit, match=match):
            made.choose(word, page, made.conf)
    for a, b, match in (("BUDGET_USD=7.50", "BUDGET_USD=7.60", "another cap"), ("SPOT_PRICE_PER_HOUR=1.714176", "SPOT_PRICE_PER_HOUR=1.75", "more than .1.74"),
                        ("DISK_SIZE_GB=500", "DISK_SIZE_GB=400", "another cap, machine or disk")):
        assert good.count(a) == 1
        with open(path, "w") as x:
            x.write(good.replace(a, b))
        with pytest.raises(SystemExit, match=match):
            made.choose("wide", "a page", made.conf)
    with open(path, "w") as x:
        x.write(good.replace("SPOT_PRICE_PER_HOUR=1.714176", "SPOT_PRICE_PER_HOUR=1.73"))      # today's price, still under the limit
    made.dirty = " M tools/full_size/job.py"
    with pytest.raises(SystemExit, match="the code has changed"):
        made.choose("wide", "a page", made.conf)
    made.dirty = ""
    with monkeypatch.context() as m, pytest.raises(SystemExit, match="the code has changed"):
        m.setattr(MC.K.MC, "commit", lambda: "1" * 40)      # a pull after `ahead`
        made.choose("wide", "a page", made.conf)
    assert not os.path.exists(os.path.join(made.conf, "cloud-one-tree-1.env"))
    assert made.choose("wide", "a page", made.conf).startswith("CHOSEN: the tree `wide`")


def test_without_the_bucket_or_the_trees_nothing_is_ready(steps, monkeypatch):
    with pytest.raises(SystemExit, match="`ahead` comes first"):
        steps.choose("five", "a page", steps.conf)
    monkeypatch.setattr(type(steps.STEPS), "holds", staticmethod(lambda *_: False))
    with pytest.raises(SystemExit, match="five: NOT READY.*ISN'T IN THE BUCKET"):
        steps.ahead("1.40", "1.70", steps.conf)


def test_a_line_that_the_settings_lack_is_no_quiet_loss(steps):
    path = os.path.join(steps.STEPS.b.HERE, "cloud-one-tree-1.env.example")
    with open(path) as x:
        text = x.read()
    with open(path, "w") as x:
        x.write(text.replace("\nCHECKPOINT_GB=", "\n#CHECKPOINT_GB="))
    steps.form("wide", "a page")
    with pytest.raises(SystemExit, match="has 0 lines CHECKPOINT_GB=, not one"):
        steps.STEPS.settings(steps.conf)


def settings(f, tmp_path):
    """The form's settings, as `prepare.py settings` fills them."""
    with open(os.path.join(FOLDER, "cloud-one-tree-1.env.example")) as x:
        lines = [f"{k}={MC.env(f).get(k, v)}\n" for k, v in (y.rstrip("\n").split("=", 1) for y in x if "=" in y and not y.startswith("#"))]
    (tmp_path / "s.env").write_text("".join(lines))
    return cloud.load(str(tmp_path / "s.env"), environ={}, require_file=True)


def test_the_committed_settings_are_the_first_forms(tmp_path):
    s = cloud.load(os.path.join(FOLDER, "cloud-one-tree-1.env.example"), environ={}, require_file=True)
    assert s.values == {**settings(FIVE, tmp_path).values} and MC.FIRST == "five"


def test_the_bucket_gets_everything_that_a_new_machine_needs(tmp_path):
    """The first dry run (26 December 2026): a shared tree's saved state is refused without the trainer's groups.json, and it wasn't uploaded."""
    assert {"log.jsonl", "stages.jsonl", "groups.json", "one-tree-*.bps", "small-one-tree-*.bps", "s1b-bp2-*"} == set(settings(FIVE, tmp_path).artifact_patterns)


@each
def test_the_disk_and_the_memory_hold_it(tmp_path, f):
    s, places, c = settings(f, tmp_path), MC.places(f["form"]), MC.plan(f)
    holds, copies = MC.HOLDS[s.MACHINE_TYPE], c["slots"] // c["match_threads"]
    assert 12 * places / 1e9 <= s.CHECKPOINT_GB < 12 * places / 1e9 + 1
    fetched = (16501669795 + 5881958700) / 1e9
    assert 3 * 2 * places / 1e9 + fetched <= s.ARTIFACTS_GB < 3 * 2 * places / 1e9 + fetched + 2
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB <= 500 and s.CHECKPOINTS_ON_DISK == 2
    assert s.CHECKPOINT_GB * 1000 / s.DISK_THROUGHPUT_MBPS < 0.6 * s.PREEMPTION_NOTICE_SECONDS      # a save fits into Google's notice
    assert 12 * places / 1e9 + 14 < s.TRAINER_MEMORY_GB < holds - 10        # big-tree took 11.8 GB beside its numbers
    assert copies * c["match_threads"] == 64        # all cores, each process with a quarter to spare (tools/s1b_r0s/job.py)
    assert 1.25 * c["memory"]["shard_gb"]["arena"] * copies + c["memory"]["reserve_gb"] < holds
    assert c["memory"]["reserve_gb"] > 2 * places / 1e9 + fetched           # the three files, mapped


# Of big-tree's rounds a second, one_tree/README.md, "Time and price". `five` made 1.05 times `six`'s rounds on the same three machines. `wide` made 0.61 to 0.75 in the longer look's four pairs.
SPEED = {"five": 0.72, "six": 0.69, "wide": 0.70}
DEAREST = {"c4a-highcpu-64": 1.50, "c4a-standard-64": 1.74}         # what LAUNCH.md, step 4, lets through
# Minutes before the last training is over: the build and the files, four starts of the trainer, two files with their matches and three files' attacks.
BEFORE = {"five": 19 + 18 + 14 + 11, "six": 19 + 19 + 14 + 11, "wide": 19 + 27 + 9 + 7.5}


@each
def test_the_time_and_the_price(tmp_path, f):
    """All training ends early enough for the last file, its matches and the uploads, and the speed that is expected trains every round."""
    s, x = settings(f, tmp_path), MC.FORMS[f["form"]]
    fixed = s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour
    today, dearest = (60 * x["cap"] / (price + fixed) for price in (s.SPOT_PRICE_PER_HOUR, DEAREST[s.MACHINE_TYPE]))        # minutes under the cap
    assert dearest < today and x["cap"] == s.BUDGET_USD < 10        # over 10 dollars a plan needs a review of its own
    # After a training that the time cut off: its save, one more start with the file and a save, the matches, fcpa6 and the other attacker.
    after = 1.5 + 9 + 4.5 + 2.5 + 2.5 if x["match"][0] == 2 else 1 + 6 + 7 + 4 + 4
    assert after <= J.AFTER / 60 and x["end_by"] + J.AFTER / 60 <= today - s.BUDGET_MARGIN_MINUTES and x["end_by"] + after <= dearest - s.BUDGET_MARGIN_MINUTES
    last = (s.CHECKPOINT_GB + 2 * MC.places(f["form"]) / 1e9) * 1000 / 75 / 60          # the last save and file going up
    assert x["end_by"] + 1.5 + last < dearest and last < s.BUDGET_MARGIN_MINUTES
    seconds = 60 * (x["end_by"] - BEFORE[f["form"]])
    assert AT[-1] < SPEED[f["form"]] * 198613 * seconds
    assert 0.55 < x["slowest"] * seconds / AT[-1] < 0.67                # the slowest run that no stop ends: `result` asks about its file (ENOUGH)
    assert 1.1 < x["slowest_start"] / x["slowest"] < 1.16 and x["slowest"] < 0.75 * SPEED[f["form"]] * 198613       # and no stop for a slow hour


@pytest.mark.parametrize("how, status", [("saves", 75), ("deaf", -9)])
def test_a_trainer_that_hangs_is_ended_and_the_next_start_goes_on(machine, how, status):
    machine.cfg["training"]["quiet"] = 1
    env = {"FAKE_PLACES": MC.places("five"), "FAKE_TIES": W.TIES, "FAKE_HANG": how}
    r = machine.run(**env)
    assert r.returncode == 1 and f"the trainer exited with status {status}" in r.err and "SIGTERM" in r.err and ("SIGKILL" in r.err) == (how == "deaf")
    r = machine.run(**env)          # the supervisor's next start
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["complete"] and s["outcome"]["end"] == "trained" and s["points"]["at"] == AT and s["points"]["cut"] == []


def test_a_trainer_that_waits_for_room_isnt_ended(machine):
    # It says so every minute (train.rs, wait_for_room), and an hour is the longest it waits: more than the quarter of an hour without a word.
    machine.cfg["training"]["quiet"] = 1
    r = machine.run(FAKE_PLACES=MC.places("five"), FAKE_TIES=W.TIES, FAKE_HANG="waits")
    assert r.returncode == 0 and "has said nothing" not in r.err, r.err
    assert machine.read("summary")["outcome"]["end"] == "trained"


def test_the_plan_waits_a_quarter_of_an_hour_for_a_word_of_the_trainer(machine):
    assert "quiet" not in machine.cfg["training"] and J.QUIET == 900
    for x in (0, -1, "900"):
        machine.cfg["training"]["quiet"] = x
        with pytest.raises(J.Refused, match="training.quiet"):
            J.check_config(machine.cfg)


def test_the_exams_chance_follows_the_lead_that_is_left_and_the_worst_weak_kind(monkeypatch, capsys):
    spec = importlib.util.spec_from_file_location("one_tree_chances", os.path.join(FOLDER, "chances.py"))
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    wide = ["strangers=+1.26±0.11", "formula=+0.11±0.15", "amateur=-0.36±0.19", "learned=+1.13±0.17"]

    def chance(words, left):
        return C.chance(C.figures(words), left, 60, C.random.Random(1))["adopt"]
    assert chance(wide, 1.0) > 0.95 and 0.4 < chance(wide, 0.5) < 0.95 and chance(wide, 0.0) < 0.15
    assert chance([wide[0], "formula=-2.4±0.2", *wide[2:]], 1.0) < 0.1        # the exam's limit at one weak kind, however good it is elsewhere
    with pytest.raises(SystemExit, match="strangers and formula"):
        C.figures(wide[:3])
    # Condition 5, settled before any reading: a quarter of the lead at 60 card groups is lost, and the chance is one half or more.
    assert (C.COUNTS, C.BAR) == (0.75, 0.50) and C.COUNTS in C.LEFT
    monkeypatch.setattr(sys, "argv", ["chances.py", *wide, "repeats=60"])
    C.main()
    said = capsys.readouterr().out
    assert "**25%: the row that counts**" in said and "HOLDS" in said and "FAILS" not in said
    monkeypatch.setattr(sys, "argv", ["chances.py", "strangers=+0.30±0.16", *wide[1:], "repeats=60"])
    C.main()
    assert "FAILS" in capsys.readouterr().out


def test_the_finer_cards_are_read_over_both_machines_and_five_gets_the_share_that_is_left(tmp_path, monkeypatch, capsys):
    spec = importlib.util.spec_from_file_location("one_tree_condition4", os.path.join(FOLDER, "condition4.py"))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    assert (R.LEAST, R.BEFORE) == (0.5, 1.26)
    # `five`: its own lead times what finer cards leave of `wide`'s, never more than all of it, never under nothing.
    assert R.for_five((0.9, 0.12), (0.63, 0.16)) == pytest.approx((0.45, 0.129), abs=1e-3)
    assert R.for_five((0.9, 0.12), (1.5, 0.16)) == (0.9, 0.12) and R.for_five((0.9, 0.12), (-0.2, 0.16))[0] == 0

    def machine(name, lead):
        out = tmp_path / name
        out.mkdir()
        for table in (*R.L.BOTH, *R.L.WEAK):
            for tree, more in (("wide", lead), ("mwi", 0.0)):
                rows = [more + (0.1 if i % 2 and tree == "wide" else 0.0) for i in range(40)]
                (out / f"{table}-final-{tree}.jsonl").write_text(json.dumps({"arm": "160", "illegal": 0, "seed": 1, "rows": rows}) + "\n")
        return str(out)
    a, b, low = machine("a", 1.0), machine("b", 0.6), machine("low", 0.1)
    monkeypatch.setattr(R.C, "chance", lambda figs, left, repeats, rng: R.C.Counter(adopt=0.9 if figs["strangers"][0] * left > 0.3 else 0.2))
    R.main([a, b])
    said = capsys.readouterr().out
    assert "| among strangers | **+0.85 ± 0.20** | +1.05 ± 0.01 | +0.65 ± 0.01 |" in said and "over 2 machines, 0.5 is asked for: HOLDS" in said
    assert "Condition 5, `wide`: chances.py strangers=+0.85±0.20 formula=+0.85±0.20" in said and "HOLDS. It means" in said
    R.main([low])       # one machine alone: the luck of its trainings is in the error
    said = capsys.readouterr().out
    assert "+0.15 ± 0.20 among strangers over 1 machine, 0.5 is asked for: FAILS" in said and "FAILS. It means" in said
    five = ["five=+0.90±0.12", "formula=+0.10±0.20", "amateur=-0.30±0.20", "learned=+0.50±0.20"]
    R.main([a, b, *five])
    assert "Condition 5, `five`: chances.py strangers=+0.61±0.16 formula=+0.10±0.20 amateur=-0.30±0.20" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="five and formula"):
        R.main([a, b, five[0]])
    os.remove(os.path.join(b, "folk-final-wide.jsonl"))
    with pytest.raises(SystemExit, match="NOT READ: rows are missing for weak tables, folk"):
        R.main([a, b])


def test_a_rehearsal_that_fails_takes_its_programs_with_it():
    """On 26 December 2026 the trainer of a failed dry run went on beside the next try, on a machine with room for one."""
    code = """
import subprocess, sys
from tools.full_size import rehearsal
r = rehearsal.Rehearsal.__new__(rehearsal.Rehearsal)
r.started = [subprocess.Popen(["bash", "-c", "sleep 300 & echo $!; wait"], stdout=subprocess.PIPE, text=True)]
print(r.started[0].stdout.readline().strip(), flush=True)
def fault():
    raise AssertionError("the speed test ran past the first file")
r.steps = fault
try:
    r.run()
except AssertionError:
    r.started[0].wait(timeout=20)
    sys.exit(0)
sys.exit(1)
"""
    got = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=kit.ROOT, timeout=60)
    assert got.returncode == 0, got.stderr
    child = f"/proc/{int(got.stdout)}/stat"
    for _ in range(100):        # gone, or a dead entry that nobody has collected yet
        if not os.path.exists(child) or open(child).read().rsplit(")", 1)[1].split()[0] == "Z":
            return
        time.sleep(0.1)
    raise AssertionError("the trainer's stand-in is still running")


# --- the exam and the check for holes: two pages from the training's record ------------------------------------------

BYTES = {"five": 10_996_000_000, "wide": 22_760_000_000}


@pytest.fixture
def trained(made, tmp_path, monkeypatch):
    """A training that has ended, its small results on the Mac, and pages of their own for what is written."""
    def of(name, words="DONE. For the exam: x"):
        made.choose(name, "a page", made.conf)
        files = [{"file": f"one-tree-{n}.bps", "bytes": BYTES[name] + n, "sha256": f"{n % 10}" * 64} for n in MC.AT]
        down = tmp_path / "down"
        down.mkdir(exist_ok=True)
        (down / "s1b-bp2-summary.json").write_text(json.dumps({"complete": True, "training": {"files": files}}))
        monkeypatch.setattr(made.STEPS, "result", lambda *_: words)
        return str(down), files[-1]
    (tmp_path / "holes").mkdir()
    monkeypatch.setattr(made.exams, "NEW_FILE", str(tmp_path / "new_file.json"))
    monkeypatch.setattr(made, "HOLES", str(tmp_path / "holes" / "steps.json"))
    made.of = of
    return made


@pytest.mark.parametrize("name", ["five", "wide"])
def test_the_exam_and_the_check_for_holes_get_the_file_from_the_record(trained, tmp_path, monkeypatch, name):
    down, last = trained.of(name)
    assert f"{last['bytes']:,} bytes" in trained.pages(down, conf=trained.conf)
    cfg = trained.exams.two_councils()          # as the exam's own kit makes it, from the page
    assert cfg["files"][name] == {**last, "cards": "k200", "read": "never-all-in+near-all-in+tiny-first"} and trained.exams.READ_NOW == cfg["files"][name]["read"]     # as our best bot reads since 26 December
    assert {name, f"{name}-council"} <= set(cfg["rows"]) and cfg["rows"][name]["best"] == trained.exams.BEST and cfg["rows"][f"{name}-council"]["through"] == name
    # The check for holes asks what the exam asks, on a machine where it fits.
    job = trained.exam.Job(json.loads(json.dumps(cfg)), str(tmp_path / "job"), text="", blueprint="/bin/blueprint")
    job.threads, said = 64, {}
    monkeypatch.setattr(job, "run_one", lambda what, cmd, **more: said.update(cmd=[str(c) for c in cmd]) or (_ for _ in ()).throw(trained.exam.Failed("enough")))
    w, fixed = job.where(name), job.where("r-plus")
    game = {"buckets": [200, 200, 200], "actions": 60949741, "groups": 1} if name == "five" else None
    monkeypatch.setattr(trained.exam, "game_of", lambda path: game if path == w["path"] else {})
    monkeypatch.setattr(trained.exam.os.path, "getsize", lambda path: {w["path"]: last["bytes"], fixed["path"]: 5881958696}[path])
    needs = trained.exam.own_tree_needs(w["path"], fixed["path"])
    monkeypatch.undo()
    with open(tmp_path / "holes" / "steps.json") as f:
        s = json.load(f)["steps"][0]
    job.run_one = lambda what, cmd, **more: said.update(cmd=[str(c) for c in cmd]) or (_ for _ in ()).throw(trained.exam.Failed("enough"))
    with pytest.raises(trained.exam.Failed):
        job.respond(name, needs["times"])
    fill = {"{program:blueprint}": "/bin/blueprint", "{file:%s}" % name: w["path"], "{cards:%s}" % name: w["cards"], "{scratch}/answer.bps": os.path.join(job.work, "answer.bps"), "{threads}": "64"}
    assert [fill.get(x, x) for x in s["runs"][0]["cmd"]] == said["cmd"] and abs(s["gb"] - needs["gb"]) < 0.1
    assert s["limit"] * 60 >= needs["seconds"] - 10 and s["expects"] < s["minutes"] < s["limit"]


def test_the_check_for_holes_is_a_whole_job(trained, tmp_path, monkeypatch):
    down, last = trained.of("five")
    trained.pages(down, conf=trained.conf)
    for x in ("cloud-one-tree-holes.env.example", "readers.py"):
        shutil.copy(os.path.join(FOLDER, "holes", x), tmp_path / "holes")
    spec = importlib.util.spec_from_file_location("holes_prepare", os.path.join(kit.RUNS, "exam", "after", "prepare.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    P.job(str(tmp_path / "holes"))
    (tmp_path / "mac").mkdir()
    (tmp_path / "mac" / P.OLD).write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=a@b\n")
    assert P.settings(str(tmp_path / "mac")) == "ready: br6" and "together about 93 minutes and $2.71, cap $5.00" in P.price()
    s = cloud.load(str(tmp_path / "mac" / "cloud-one-tree-holes.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and (s.RUN_NAME, s.MACHINE_TYPE, float(s.BUDGET_USD)) == ("one-tree-holes", "c4a-standard-64", 5.0)
    assert s.values["REUSE_ARTIFACTS"] == [f"one-tree-1:{last['file']}"] and s.values["TRAINER_FILES"] == ["~/abstraction/k200"]
    assert float(s.TRAINER_MEMORY_GB) >= json.load(open(tmp_path / "holes" / "steps.json"))["steps"][0]["gb"] and s.disk_needed_gb() <= int(s.DISK_SIZE_GB)
    (tmp_path / "after-br6.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 4000}))
    for won, word in ((6.1, "No hole"), (6.3, "A HOLE")):
        (tmp_path / "after-br6--answer.jsonl").write_text(json.dumps({"iterations": 7460000000, "train_seconds": 4000.0, "value": {"bb_per_100": won, "std_err": 0.4}}))
        assert word in P.result(str(tmp_path))


def test_no_page_without_a_training_that_is_done_or_against_a_doubt(trained):
    down, _ = trained.of("five", "NOT FINISHED")
    with pytest.raises(SystemExit, match="the training isn't done"):
        trained.pages(down, conf=trained.conf)
    trained.STEPS.result = lambda *_: "DONE. For the exam: x\nNO EXAM before the manager has seen this: why"
    with pytest.raises(SystemExit, match="the manager looks at that first"):
        trained.pages(down, conf=trained.conf)
    assert not os.path.exists(trained.HOLES) and not os.path.exists(trained.exams.NEW_FILE)
    assert trained.pages(down, "the manager, 18:10 UTC: go on", trained.conf).startswith("wrote")


def test_the_check_before_the_launch_starts_from_the_newest_last_look(tmp_path):
    """dry_run/changed.sh, in a small repository of its own: LAUNCH.md, part B, point 6, asks it before the money."""
    here, away = tmp_path / "here", tmp_path / "away.git"
    folder = here / "docs/research/runs/next_tree/one_tree/dry_run"
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", **{f"GIT_{w}_{k}": "x@example.com" for w in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")}}

    def git(*words):
        return subprocess.run(["git", *words], cwd=here, env=env, check=True, capture_output=True, text=True).stdout.strip()

    def commit(name, text):
        (here / name).parent.mkdir(parents=True, exist_ok=True)
        (here / name).write_text(text)
        git("add", "-A")
        git("commit", "-q", "-m", name)
        return git("rev-parse", "HEAD")

    def asked(form="five"):
        r = subprocess.run(["bash", str(folder / "changed.sh"), form, "looks"], cwd=tmp_path, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout.strip().splitlines()[-1]
    here.mkdir()
    subprocess.run(["git", "init", "-q", "--bare", str(away)], check=True, env=env)
    git("init", "-q", "-b", "main")
    git("remote", "add", "origin", str(away))
    folder.mkdir(parents=True)
    shutil.copy(os.path.join(FOLDER, "dry_run", "changed.sh"), folder / "changed.sh")
    old = commit("engine/crates/cfr/a.rs", "1")
    steps = "docs/research/runs/next_tree/one_tree/dry_run/reports/steps.txt"
    git("push", "-q", "origin", "main", "main:looks")
    assert asked()[0] == 1 and "NO LAST LOOK YET" in asked()[1]

    def look(text):
        git("switch", "-q", "-C", "looks", "main")
        commit(steps, text)
        git("push", "-q", "-f", "origin", "looks")
        git("switch", "-q", "main")
    look(f"T begin\nT THE LAST LOOK HAS PASSED: five, commit {old}\n")
    assert asked() == (0, f"five: NOTHING HAS CHANGED since the last look on {old}") and asked("wide")[0] == 1
    for name in ("engine/crates/play/a.rs", "engine/crates/py/a.rs", "tools/full_size/tests/a.py", "tools/cloud/README.md", "docs/a.md"):
        commit(name, "not built or run there")
    assert asked()[0] == 0
    new = commit("tools/full_size/job.py", "2")
    assert asked()[0] == 1 and asked()[1].startswith(f"five: CHANGED since the last look on {old}")
    look(f"T THE LAST LOOK HAS PASSED: five, commit {old}\nT THE LAST LOOK HAS PASSED: wide, commit {old}\nT THE LAST LOOK HAS PASSED: five, commit {new}\n")
    assert asked() == (0, f"five: NOTHING HAS CHANGED since the last look on {new}") and asked("wide")[0] == 1
    (here / "engine/crates/cfr/a.rs").write_text("not committed")
    assert asked()[0] == 1
    assert asked("six")[0] == 1
    git("checkout", "-q", "--", ".")
    look(f"T THE LAST LOOK HAS PASSED: five, commit {new}\nT THE LAST LOOK HAS PASSED: finer, commit {new}\n")
    assert asked("finer") == (0, f"finer: NOTHING HAS CHANGED since the last look on {new}")
    commit("tools/full_size/finer.py", "only finer cards load it")
    assert asked()[0] == 0 and asked("finer")[0] == 1


def test_no_git_command_for_the_mac_starts_gits_own_tidying():
    """26 December 2026: two fetches in changed.sh had no switches. Git began to write 3.6 GB of packs anew, twice at once, and filled the Mac's disk
    in a minute. Every command in these pages and scripts that can start it (fetch, pull, merge, commit) carries both switches."""
    root = os.path.join(os.path.dirname(__file__), "..", "..", "..")
    pages = ["docs/PLAY_OUR_BEST_BOT.md", "docs/research/runs/exam/fourth/LAUNCH.md", "docs/research/runs/next_tree/one_tree/LAUNCH.md",
             "docs/research/runs/next_tree/one_tree/dry_run/changed.sh"]
    for page in pages:
        with open(os.path.join(root, page)) as f:
            text = f.read()
        found = [m.group(0) for m in re.finditer(r"\bgit(?: +-[cC] +\S+)* +(?:fetch|pull|merge|commit|rebase|gc)\b", text)]
        assert found, page
        assert all("-c gc.auto=0 -c maintenance.auto=false " in words for words in found), (page, found)


def test_the_check_before_the_launch_runs_in_a_macs_old_bash():
    """A Mac's bash is 3.2: with `set -u` it takes "${NAME[@]}" of an empty list for an unset name and stops. So no list in changed.sh is ever empty."""
    with open(os.path.join(FOLDER, "dry_run", "changed.sh")) as f:
        text = f.read()
    assert "set -uo pipefail" in text and "OWN=()" not in text and text.count("OWN=(':!") == 2

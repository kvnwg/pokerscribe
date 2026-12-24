"""The bigger tree's full-size training (tools/big_tree) on a stand-in program (fake_tools.py): the
config is the plan's; the whole run; a stop and a restart on another machine; the refusals; the
arithmetic; the launch's small steps and settings."""
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.big_tree import job as J
from tools.big_tree import make_config as MC
from tools.cloud import settings as cloud
from tools.s1b_b.job import tree_digest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FOLDER = os.path.join(ROOT, "docs", "research", "runs", "big_tree")
P = J.PREFIX


class Machine:
    def __init__(self, tmp):
        self.tmp, self.dir = tmp, os.path.join(tmp, "D")
        self.log, self.state = os.path.join(tmp, "calls.log"), os.path.join(tmp, "state")
        src = os.path.join(tmp, "src", "engine")
        for d in (self.dir, self.state, os.path.join(tmp, "k200"), src):
            os.makedirs(d)
        self.engine = os.path.join(tmp, "blueprint")
        os.symlink(os.path.join(HERE, "fake_tools.py"), self.engine)
        cfg = MC.plan()
        for c in cfg["matches"].values():
            c.update(deals=4, shard_deals=2)
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        r = cfg["files"]["R"]
        self.write(os.path.join(self.dir, r["file"]), "mark 3\n", r)
        tdir = cfg["tables"]["dir"] = os.path.join(tmp, "k200")
        for name, rec in cfg["tables"]["files"].items():
            self.write(os.path.join(tdir, name), name, rec)
        self.write(os.path.join(src, "Cargo.toml"), "[workspace]\n", {})
        d = tree_digest(src)
        cfg["build"] = "0" * 40
        cfg["sources"] = {"engine": {"path": src, "digest": d["digest"], "files": d["files"]},
                          "python": J.python_sources()}
        self.cfg = cfg

    @staticmethod
    def write(path, text, rec):
        with open(path, "w") as f:
            f.write(text)
        rec.update(bytes=os.path.getsize(path), sha256=J.sha256_of(path))

    def start(self, **kw):
        path = os.path.join(self.tmp, "config.json")
        with open(path, "w") as f:
            json.dump(self.cfg, f)
        env = {k: v for k, v in os.environ.items() if not k.startswith("FAKE_")}
        env.update({k: str(v) for k, v in kw.items()}, PYTHONPATH=ROOT, FAKE_LOG=self.log,
                   FAKE_STATE=self.state)
        return subprocess.Popen(
            [sys.executable, "-m", "tools.big_tree.job", "--config", path, "--checkpoint-dir",
             self.dir, "--engine", self.engine, "--cores", "4", "--tick", "0.02"],
            cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def run(self, **kw):
        p = self.start(**kw)
        _, p.err = p.communicate(timeout=300)
        return p

    def calls(self, kind):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [x[1:] for x in map(str.split, f) if x[0] == kind]

    def read(self, name):
        with open(os.path.join(self.dir, f"{P}{name}.json")) as f:
            return json.load(f)


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


def prepare():
    spec = importlib.util.spec_from_file_location("prepare", os.path.join(FOLDER, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan --------------------------------------------------------------------------------

def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "big-tree.json")) as f:
        cfg = json.load(f)
    assert cfg == MC.plan()
    t = cfg["training"]
    assert t["minutes"] == [45, 90, 180, 360] and t["speeds"] == [16, 24, 32] and t["margin"] == 0.9 and t["round"] == 250000
    spec = t["trainer"]["spec"]
    assert (spec["players"], spec["stack_bb"], spec["menu"], spec["limp"]) == (6, 100, "six-mwi", "merged")
    assert t["trainer"]["streamed_export"] and spec["training"]["every_hand"]


def test_every_seed_is_this_runs_own():
    cfg = MC.plan()
    seeds = [cfg["training"]["trainer"]["spec"]["training"]["seed"]]
    seeds += [c["seed"] for c in cfg["matches"].values()]
    assert sorted(seeds) == list(range(1317230, 1317239))


def test_the_tree_is_the_labs():
    lab = "docs/research/runs/audit_2026_12_23/programs/x21/specs/MWI.json"
    with open(os.path.join(ROOT, lab)) as f:
        assert json.load(f)["limp"] == MC.plan()["training"]["trainer"]["spec"]["limp"]
    # The menu's name and the lab's list are one tree: engine/crates/blueprint/tests/big_tree.rs.


# --- the run ---------------------------------------------------------------------------------

def test_the_whole_run(machine):
    r = machine.run(FAKE_TIES="p1=-3,p2=-1,p3=0,p4=0.5")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    at = s["points"]["at"]
    assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"big-tree-{at[3]}.bps"}
    # Every number of threads after the same warm-up; the fastest trains, not the most.
    assert machine.calls("bench") == [["16", "60", "80"], ["24", "60", "53"], ["32", "60", "40"]]
    assert s["speed"]["threads"] == 24 == s["training"]["threads"]
    with open(os.path.join(machine.dir, P + "trainer.json")) as f:
        assert json.load(f)["spec"]["training"]["threads"] == 24
    # 100,000 a second, a tenth less, for 45, 90, 180 and 360 minutes.
    assert at == [243000000, 486000000, 972000000, 1944000000]
    assert machine.calls("train") == [["0", str(at[3])]]
    assert {tuple(x[:2]) for x in machine.calls("arena")} == {
        (p, "R") for p in J.LABELS} | {("R", p) for p in J.LABELS}
    assert not machine.calls("lbr6") and not machine.calls("respond")
    c = s["curve"]
    assert [x["both"]["bb100"] for x in c] == pytest.approx([-3, -1, 0, 0.5])
    assert "a_doubling" not in c[0]
    assert [x["a_doubling"]["bb100"] for x in c[1:]] == pytest.approx([2, 1, 0.5])
    text = prepare().result(machine.dir)
    assert "+0.50" in text and "highest number is at 30.0%" in text
    assert f"For the exam: big-tree-{at[3]}.bps" in text and s["training"]["files"][3]["sha256"] in text
    # A second start does nothing again.
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n


def test_a_stop_in_training_goes_on_where_it_was(machine):
    p = machine.start(FAKE_TRAIN_SLEEP=0.7)
    first = os.path.join(machine.dir, "checkpoint.ckpt")
    end = time.time() + 60
    while not os.path.exists(first) and time.time() < end:
        time.sleep(0.02)
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=60)
    assert p.returncode == 75
    pts = machine.read("points")
    assert "NOT FINISHED" in prepare().result(machine.dir)
    r = machine.run(FAKE_SPEED=50000)           # another machine's speed changes no length
    assert r.returncode == 0, r.err
    assert machine.read("points") == pts and len(machine.calls("bench")) == 3
    assert machine.read("training")["threads"] == 24
    a, b = machine.calls("train")
    assert a[0] == "0" and int(b[0]) > 0 and a[1] == b[1]


def test_a_stop_between_the_speeds_measures_only_the_rest(machine):
    assert machine.run(FAKE_CROWD=1.2).returncode == 0
    assert machine.read("speed")["threads"] == 32
    # What a machine lost during the last speed leaves behind.
    kept = {machine.cfg["files"]["R"]["file"]} | {
        f"{P}{x}.json" for x in ("job", "sources", "files", "speed-16", "speed-24")}
    for name in set(os.listdir(machine.dir)) - kept:
        full = os.path.join(machine.dir, name)
        shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
    shutil.rmtree(machine.state)
    os.makedirs(machine.state)
    assert machine.run(FAKE_CROWD=0.5).returncode == 0
    assert [x[0] for x in machine.calls("bench")] == ["16", "24", "32", "32"]
    assert machine.read("speed")["threads"] == 24


def test_a_lost_log_is_reported_and_loses_no_file(machine):
    r = machine.run(FAKE_NO_LOG=1)
    assert r.returncode == 0, r.err
    assert machine.read("summary")["training"]["log_misses"]
    assert "the trainer's log has a hole" in prepare().result(machine.dir)


# --- the refusals ----------------------------------------------------------------------------

def test_more_iterations_than_the_number_scale_was_chosen_for_are_refused_before_training(machine):
    r = machine.run(FAKE_SPEED=240000)
    assert r.returncode == 2 and "number scale" in r.err
    assert not machine.calls("train")


def test_illegal_actions_stop_the_reading(machine):
    r = machine.run(FAKE_ILLEGAL_MATCH=1)
    assert r.returncode == 2 and "illegal actions" in r.err
    assert not os.path.exists(os.path.join(machine.dir, J.CURVE))


def test_other_code_or_another_config_is_refused_before_anything_runs(machine):
    good = machine.cfg["sources"]["python"]["tools/big_tree/job.py"]
    machine.cfg["sources"]["python"]["tools/big_tree/job.py"] = "0" * 64
    r = machine.run()
    assert r.returncode == 2 and "tools/big_tree/job.py" in r.err
    machine.cfg["sources"]["python"]["tools/big_tree/job.py"] = good
    r = machine.run()
    assert r.returncode == 2 and "another config" in r.err and not machine.calls("bench")


@pytest.mark.parametrize("change", [
    lambda c: c.update(sources=None),
    lambda c: c["training"]["trainer"].pop("streamed_export"),
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("every_hand"),
    lambda c: c["training"].update(minutes=[30, 60, 240, 120]),
    lambda c: c["training"].update(cores=64),
    lambda c: c["training"].update(speeds=[16, 24]),
    lambda c: c["matches"].pop("p3b"),
])
def test_a_config_that_isnt_the_plans_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


def test_the_lengths_are_rounded_and_the_weighting_ends_before_the_first_file():
    p = J.points(MC.plan(), 61234.5)
    assert all(x % 250000 == 0 for x in p["at"])
    assert p["at"][3] == pytest.approx(61234.5 * 0.9 * 6 * 3600, abs=125000)
    assert p["linear"][1] == 40 * p["linear"][0] == pytest.approx(0.27 * p["at"][0], rel=1e-4)
    with pytest.raises(J.Refused):
        J.points(MC.plan(), 10.0)


# --- the launch's small steps ------------------------------------------------------------------

def test_the_settings_step_fills_in_the_account_and_passes_the_cloud_tools_own_check(tmp_path):
    prep = prepare()
    with open(tmp_path / "cloud-fast64.env", "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)) == "ready"
    s = cloud.load(str(tmp_path / "cloud-big-tree.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT) == ("p", "bucket-b", "s")
    assert s.BUDGET_USD == 10.0 and s.MACHINE_TYPE == "c4a-standard-32" and s.spot
    assert s.TERMINATION_ACTION == "DELETE" and s.DELETE_WHEN_FINISHED is True
    # A new machine gets back the files, and the log with the seconds trained so far.
    assert {"log.jsonl", "stages.jsonl", "big-tree-*.bps", "s1b-bp2-*"} == set(s.artifact_patterns)
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert MC.same_plan(cfg, MC.plan()) and cfg["sources"]["python"] == J.python_sources()
    assert "stop" in prep.settings(str(tmp_path))       # never written over


def test_every_launch_command_stands_alone():
    text = open(os.path.join(FOLDER, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 9
    assert all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)

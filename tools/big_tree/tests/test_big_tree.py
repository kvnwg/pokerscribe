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
    module, plan, python = "tools.big_tree.job", staticmethod(MC.plan), staticmethod(J.python_sources)

    def __init__(self, tmp):
        self.speed = 500000     # well above the slowest speed and below what the most iterations allow
        self.tmp, self.dir = tmp, os.path.join(tmp, "D")
        self.log, self.state = os.path.join(tmp, "calls.log"), os.path.join(tmp, "state")
        src = os.path.join(tmp, "src", "engine")
        for d in (self.dir, self.state, os.path.join(tmp, "k200"), src):
            os.makedirs(d)
        self.engine = os.path.join(tmp, "blueprint")
        os.symlink(os.path.join(HERE, "fake_tools.py"), self.engine)
        cfg = self.plan()
        for c in cfg["matches"].values():
            c.update(deals=4, shard_deals=2)
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        cfg["training"]["calibration"]["after_seconds"] = 0.2
        r = cfg["files"]["R4"]
        self.write(os.path.join(self.dir, r["file"]), "mark 3\n", r)
        tdir = cfg["tables"]["dir"] = os.path.join(tmp, "k200")
        for name, rec in cfg["tables"]["files"].items():
            self.write(os.path.join(tdir, name), name, rec)
        self.write(os.path.join(src, "Cargo.toml"), "[workspace]\n", {})
        d = tree_digest(src)
        cfg["build"] = "0" * 40
        cfg["sources"] = {"engine": {"path": src, "digest": d["digest"], "files": d["files"]},
                          "python": self.python()}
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
        env.update({k: str(v) for k, v in {"FAKE_SPEED": self.speed, **kw}.items()}, PYTHONPATH=ROOT, FAKE_LOG=self.log,
                   FAKE_STATE=self.state)
        return subprocess.Popen(
            [sys.executable, "-m", self.module, "--config", path, "--checkpoint-dir",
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


def test_the_plan():
    t = MC.plan()["training"]
    assert t["cores"] == 64 and t["minutes"] == [37.5, 75, 150, 300]
    assert t["calibration"] == {"after_seconds": 1200} and t["round"] == 250000
    spec = t["trainer"]["spec"]
    assert (spec["players"], spec["stack_bb"], spec["menu"], spec["limp"]) == (6, 100, "six-mwi", "merged")
    assert t["trainer"]["streamed_export"] and "pruning" not in spec["training"]
    assert "every_hand" not in spec["training"]
    # 40 discounts, ending between the second and the third file at the expected speed, which is well inside the limits.
    every, end = spec["training"]["linear"]
    at = J.points(MC.plan(), MC.SPEED)["at"]
    assert at[1] < end == 40 * every < 0.6 * at[2] and 1.5 * at[3] < t["max_iterations"]
    assert 2 * MC.SLOWEST < MC.SPEED


def test_the_discounts_last_as_long_a_share_as_r_pluss_and_the_fallbacks_as_long_a_situation():
    r4 = os.path.join(ROOT, "docs", "research", "runs", "phase8", "trainer.json")
    with open(r4) as f:
        end = json.load(f)["spec"]["training"]["linear"][1]     # R+'s and R4's: one training, R+ at 1,024 million of it
    whole = J.points(MC.plan(), MC.SPEED)["at"][3]
    assert MC.LINEAR == MC.DISCOUNTS["27%"] and MC.LINEAR[1] / whole == pytest.approx(end / 1024e6, rel=0.02)
    assert MC.DISCOUNTS["10%"][1] / 2.81 == pytest.approx(end, rel=0.02)


def test_the_fallback_is_ready_too(monkeypatch):
    monkeypatch.setattr(MC, "LINEAR", MC.DISCOUNTS["10%"])
    cfg = MC.launch()
    assert cfg["training"]["trainer"]["spec"]["training"]["linear"] == [20000000, 800000000]
    assert J.points(cfg, MC.SPEED)["at"][0] > 800000000


def test_a_speed_that_leaves_the_third_file_inside_the_discounts_is_refused():
    assert J.points(MC.plan(), 245000)["at"][2] > MC.LINEAR[1]
    with pytest.raises(J.Refused, match="the third pass 2,200,000,000"):
        J.points(MC.plan(), 244000)


def test_every_seed_is_this_runs_own():
    cfg = MC.plan()
    seeds = [cfg["training"]["trainer"]["spec"]["training"]["seed"]]
    seeds += [c["seed"] for c in cfg["matches"].values()]
    assert sorted(seeds) == list(range(1317230, 1317239))


def test_the_file_to_beat_is_the_exams():
    from tools.exam.make_config import STRONG
    assert all(MC.R4[k] == STRONG["r4"][k] for k in ("file", "bytes", "sha256"))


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
    # The speed is the warm half's of the training's own first stretch, and the training goes on.
    top = str(machine.cfg["training"]["max_iterations"])
    assert machine.calls("stretch") == [["0", top]] and not machine.calls("bench")
    assert s["speed"]["iterations_per_second"] == pytest.approx(machine.speed)
    assert s["speed"]["first_half"] == pytest.approx(0.4 * machine.speed)
    assert s["speed"]["trained"] == 7000000 and s["speed"]["threads"] == 64 and at == [1125000000, 2250000000, 4500000000, 9000000000]
    assert machine.calls("train") == [["7000000", str(at[3])]]
    assert {tuple(x[:2]) for x in machine.calls("arena")} == {
        (p, "R4") for p in J.LABELS} | {("R4", p) for p in J.LABELS}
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


def stop_when(machine, ready, **kw):
    """Starts the job and stops it, as a Spot stop does, once ``ready`` says so."""
    p = machine.start(**kw)
    end = time.time() + 60
    while not ready() and time.time() < end:
        time.sleep(0.02)
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=60)
    assert p.returncode == 75


def test_a_stop_in_training_goes_on_where_it_was(machine):
    points = os.path.join(machine.dir, J.POINTS)
    stop_when(machine, lambda: os.path.exists(points) and machine.calls("train"), FAKE_TRAIN_SLEEP=0.7)
    pts = machine.read("points")
    assert "NOT FINISHED" in prepare().result(machine.dir)
    r = machine.run(FAKE_SPEED=machine.speed // 2)           # another machine's speed changes no length
    assert r.returncode == 0, r.err
    assert machine.read("points") == pts and len(machine.calls("stretch")) == 1
    a, b = machine.calls("train")
    assert a[0] == "7000000" and int(b[0]) >= 7000000 and a[1] == b[1]


def test_a_stop_in_the_first_stretch_reads_the_speed_again_from_there(machine):
    machine.cfg["training"]["calibration"]["after_seconds"] = 30
    stop_when(machine, lambda: machine.calls("stretch"))
    assert not os.path.exists(os.path.join(machine.dir, J.SPEED))
    machine.cfg["training"]["calibration"]["after_seconds"] = 0.2
    os.remove(os.path.join(machine.dir, P + "job.json"))        # the test's shorter stretch
    assert machine.run().returncode == 0
    assert [x[0] for x in machine.calls("stretch")] == ["0", "7000000"]
    s = machine.read("speed")
    assert s["iterations_per_second"] == pytest.approx(machine.speed) and s["trained"] == 14000000


@pytest.mark.parametrize("n", [2, 4])
def test_a_machine_lost_between_a_file_and_its_line_costs_only_the_line(machine, n):
    assert machine.run(FAKE_LOSE_MACHINE=n).returncode == -signal.SIGKILL
    at = machine.read("points")["at"]
    with open(os.path.join(machine.dir, "stages.jsonl")) as f:
        assert [json.loads(x)["iterations"] for x in f] == at[:n - 1]
    assert os.path.exists(os.path.join(machine.dir, f"big-tree-{at[n - 1]}.bps"))
    r = machine.run()
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["complete"] and s["outcome"]["exam"] == f"big-tree-{at[3]}.bps"
    files = s["training"]["files"]
    assert [x["train_seconds"] is None for x in files] == [i == n - 1 for i in range(4)]
    assert files[n - 1]["sha256"] and s["curve"][n - 1]["core_hours"] is None
    text = prepare().result(machine.dir)
    assert text.count("hours unknown (its line was lost with a machine)") == 1 and "NOT FINISHED" not in text


def test_a_file_that_isnt_as_big_as_its_tree_is_refused(machine):
    points = os.path.join(machine.dir, J.POINTS)
    stop_when(machine, lambda: os.path.exists(points) and len(machine.calls("train")) == 1 and os.path.exists(
        os.path.join(machine.dir, "stages.jsonl")), FAKE_TRAIN_SLEEP=0.7)
    with open(os.path.join(machine.dir, f"big-tree-{machine.read('points')['at'][0]}.bps"), "a") as f:
        f.write("x" * 5000)
    r = machine.run()
    assert r.returncode != 0 and "as big as each other" in r.err


def test_a_lost_log_is_reported_and_loses_no_file(machine):
    r = machine.run(FAKE_NO_LOG=1)
    assert r.returncode == 0, r.err
    assert machine.read("summary")["training"]["log_misses"]
    assert "the trainer's log has a hole" in prepare().result(machine.dir)


# --- the refusals ----------------------------------------------------------------------------

def test_more_iterations_than_the_number_scale_was_chosen_for_are_refused_before_training(machine):
    r = machine.run(FAKE_SPEED=1200000)
    assert r.returncode == 2 and "number scale" in r.err
    assert not machine.calls("train")


def test_a_machine_that_is_far_too_slow_is_refused_before_the_rest_is_spent(machine):
    r = machine.run(FAKE_SPEED=149000)
    assert r.returncode == 2 and "look before spending" in r.err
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
    assert r.returncode == 2 and "another config" in r.err and not machine.calls("stretch")


@pytest.mark.parametrize("change", [
    lambda c: c.update(sources=None),
    lambda c: c["training"]["trainer"].pop("streamed_export"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(every_hand=False),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(every_hand=True),
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("dense"),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(pruning={"warmup": 1}),
    lambda c: c["training"].update(minutes=[30, 60, 240, 120]),
    lambda c: c["training"].update(cores=48),
    lambda c: c["training"]["calibration"].update(after_seconds=2700),
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("linear"),
    lambda c: c["matches"].pop("p3b"),
])
def test_a_config_that_isnt_the_plans_is_refused(machine, change):
    J.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


def test_the_lengths_are_rounded_and_past_what_is_trained():
    cfg = MC.plan()
    cfg["training"]["factor"] = 0.9
    p = J.points(cfg, 361234.5, 60000000)
    assert all(x % 250000 == 0 for x in p["at"])
    assert p["at"][3] == pytest.approx(361234.5 * 0.9 * 5 * 3600, abs=125000)
    late = J.points(cfg, 361234.5, 850100000)
    assert late["at"] == [850250000] + p["at"][1:]
    with pytest.raises(J.Refused):
        J.points(cfg, 361234.5, 1500000000)     # past the second file too
    with pytest.raises(J.Refused):
        J.points(cfg, 149000.0)                 # too slow
    cfg["training"]["trainer"]["spec"]["training"]["linear"][1] = 3000000000
    with pytest.raises(J.Refused):
        J.points(cfg, 361234.5)                 # half the training inside the linear weighting


def test_the_speed_is_the_second_halfs():
    lines = [{"event": "resumed", "iterations": 100}, {"iterations": 200, "iterations_per_second": 10},
             {"iterations": 400, "iterations_per_second": 20}, {"event": "saved", "iterations": 400},
             {"iterations": 800, "iterations_per_second": 40}]
    x = J.settled(lines)
    assert (x["iterations_per_second"], x["first_half"], x["seconds"]) == (40, 15, 30)
    with pytest.raises(J.Failed):
        J.settled(lines[:1])


# --- the launch's small steps ------------------------------------------------------------------

def test_the_settings_step_fills_in_the_account_and_passes_the_cloud_tools_own_check(tmp_path):
    prep = prepare()
    with open(tmp_path / "cloud-fast64.env", "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)) == "ready"
    s = cloud.load(str(tmp_path / "cloud-big-tree.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT) == ("p", "bucket-b", "s")
    assert s.BUDGET_USD == 12.0 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot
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

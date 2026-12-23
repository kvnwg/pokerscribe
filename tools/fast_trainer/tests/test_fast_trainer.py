"""The faster trainer's full-size run (tools/fast_trainer) on stand-in commands (fake_tools.py):
the config is the plan's; the whole run through each of its ends; a stop and a restart on another
machine; the refusals; the reading's arithmetic; the launch's small steps."""
import copy
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.fast_trainer import job as J
from tools.fast_trainer import make_config as MC
from tools.fast_trainer import read as F
from tools.s1b_b.job import tree_digest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_tools.py")
FULL = os.path.join(ROOT, "docs", "research", "runs", "fast_trainer", "full_size")
P = J.PREFIX


class Machine:
    def __init__(self, tmp):
        self.tmp, self.dir, self.bin = tmp, os.path.join(tmp, "D"), os.path.join(tmp, "bin")
        self.log, self.state = os.path.join(tmp, "calls.log"), os.path.join(tmp, "state")
        for d in (self.dir, self.bin, self.state, os.path.join(tmp, "k200")):
            os.makedirs(d)
        for name in ("blueprint", "lbr6", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        cfg = MC.plan()
        for c in cfg["ties"].values():
            c.update(deals=4, shard_deals=2)
        for c in cfg["attack"].values():
            c.update(deals=4, shard_deals=2)
        cfg["br6"].update(iterations=[10, 20, 30, 40, 50, 60], hands=100)
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        r = cfg["files"]["R"]
        self.write(os.path.join(self.dir, r["file"]), "mark 3\n", r)
        tdir = cfg["tables"]["dir"] = os.path.join(tmp, "k200")
        for name, rec in cfg["tables"]["files"].items():
            self.write(os.path.join(tdir, name), name, rec)
        src = os.path.join(tmp, "src", "engine")
        os.makedirs(src)
        self.write(os.path.join(src, "Cargo.toml"), "[workspace]\n", {})
        d = tree_digest(src)
        cfg["build"] = "0" * 40
        cfg["sources"] = {"engine": {"path": src, "digest": d["digest"], "files": d["files"]},
                          "python": J.python_sources()}
        cfg["bindings"].update(cargo=os.path.join(self.bin, "cargo"), env={})
        self.cfg = cfg

    @staticmethod
    def write(path, text, rec):
        with open(path, "w") as f:
            f.write(text)
        rec.update(bytes=os.path.getsize(path), sha256=J.sha256_of(path))

    def command(self):
        path = os.path.join(self.tmp, "config.json")
        with open(path, "w") as f:
            json.dump(self.cfg, f)
        return [sys.executable, "-m", "tools.fast_trainer.job", "--config", path,
                "--checkpoint-dir", self.dir, "--engine", os.path.join(self.bin, "blueprint"),
                "--cores", "4", "--tick", "0.02"]

    def env(self, kw):
        env = {k: v for k, v in os.environ.items() if not k.startswith("FAKE_")}
        env.update({k: str(v) for k, v in kw.items()}, PYTHONPATH=ROOT, FAKE_LOG=self.log,
                   FAKE_STATE=self.state, FAKE_LBR6_SD="2")
        return env

    def run(self, **kw):
        return subprocess.run(self.command(), cwd=ROOT, env=self.env(kw), capture_output=True,
                              text=True, timeout=300)

    def start(self, **kw):
        return subprocess.Popen(self.command(), cwd=ROOT, env=self.env(kw), text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)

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
    spec = importlib.util.spec_from_file_location("prepare", os.path.join(FULL, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan --------------------------------------------------------------------------------

def test_the_committed_config_is_the_plan():
    with open(os.path.join(FULL, "fast64.json")) as f:
        cfg = json.load(f)
    assert cfg == MC.plan()
    # The pass marks as the brief of 23 Dec 2026 fixed them.
    assert cfg["rules"] == {"tie_z": 2.0, "build": 4.0, "lab": 2.0, "z95": 1.96,
                            "over": {"fcpa6": 10.0, "wide-t": 20.0, "br6": 5.0}}
    assert [cfg["attack"][k]["deals"] for k in ("fn", "fr", "wn", "wr")] == [100000] * 2 \
        + [22000] * 2
    spec = cfg["training"]["trainer"]["spec"]
    assert (spec["players"], spec["stack_bb"], spec["menu"]) == (6, 100, "six-lean")
    assert cfg["speeds"] == {"new-1": 1, "new-8": 8, "new-32": 32, "new-64": 64, "today-64": 64}
    assert cfg["bench"]["seconds"] == 60


def test_r_pluss_cost_is_its_own_logs():
    log = os.path.join(ROOT, "docs/research/runs/phase8/results/calibration/stages.jsonl")
    with open(log) as f:
        line = next(x for x in map(json.loads, f) if x["iterations"] == 1024000000)
    r = MC.plan()["r_plus"]
    assert r["train_seconds"] == pytest.approx(line["train_seconds"], abs=1e-6)
    with open(os.path.join(os.path.dirname(log), "log.jsonl")) as f:
        saves = sum(x["saves"] * x["longest_save_seconds"] for x in map(json.loads, f)
                    if x["to"] <= 1024000000)
    assert r["save_seconds"] == pytest.approx(saves, abs=1e-3)
    assert F.budget(MC.plan())["core_hours"] == pytest.approx(
        (3724.679 - 59.855) * 64 / 3600 / 1.92, 1e-6)


def test_every_seed_is_this_runs_own():
    cfg = MC.plan()
    seeds = [cfg["training"]["trainer"]["spec"]["training"]["seed"], cfg["br6"]["train_seed"]]
    seeds += [cfg["br6"]["value_seed"] + k for k in range(6)]
    seeds += [c["seed"] for c in cfg["ties"].values()]
    assert len(seeds) == len(set(seeds))
    seeds += [c["seed"] for c in cfg["attack"].values()]
    assert all(1316530 <= s <= 1316559 for s in seeds)
    a = cfg["attack"]
    assert a["fn"]["seed"] == a["fr"]["seed"] != a["wn"]["seed"] == a["wr"]["seed"]


# --- the run through its ends ----------------------------------------------------------------

def test_a_file_that_ties_is_attacked_and_passes(machine):
    r = machine.run(FAKE_TIES="p1=-3,p2=-1,p3=0,p4=1")
    assert r.returncode == 0, r.stderr
    s = machine.read("summary")
    assert s["complete"] and s["outcome"]["end"] == "build" and s["outcome"]["holds"]
    assert [x[:2] for x in machine.calls("bench")] == [["new", "1"], ["new", "8"], ["new", "32"],
                                                       ["new", "64"], ["today", "64"]]
    # One training, its lengths from the measured speed: a quarter of R+'s computing at p3.
    at = s["points"]["at"]
    assert machine.calls("train") == [["0", str(at[3])]]
    assert at == [at[2] // 4, at[2] // 2, at[2], 2 * at[2]]
    v = s["verdict"]
    p3, p4 = v["points"][2:]
    assert 5 < p3["times_less"] < 5.5 and 2.5 < p4["times_less"] < 2.75
    assert v["ties_at_times_less"]["about"] == pytest.approx(p3["times_less"])
    # Both seatings of every file, and both attackers' files on the same deals.
    assert {tuple(x[:2]) for x in machine.calls("arena")} == {
        (p, "R") for p in F.LABELS} | {("R", p) for p in F.LABELS}
    assert len(machine.calls("value")) == 12
    assert s["training"]["peak_resident_bytes"] == 60e9
    assert {x["row_bytes"] for x in s["training"]["log"]} == {33e9}
    # Where the regrets stand, and the fair second comparison: both reported, neither decides.
    assert [x["edges"]["at_floor"] for x in s["training"]["files"]] == [20] * 4
    assert s["training"]["files"][2]["edges"]["highest"] == pytest.approx(0.3)
    assert v["against_today"]["core_hours"] == pytest.approx(1024e6 / 500000 * 64 / 3600)
    assert v["against_today"]["times_less"]["p3"] == pytest.approx(
        1024e6 / 500000 * 64 / 3600 / p3["core_hours"])
    text = prepare().result(machine.dir)
    assert "p3: the highest regret is at 30.0%" in text and "today's trainer with its" in text
    # A second start does nothing again.
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n
    assert "PASSES" in prepare().result(machine.dir)


@pytest.mark.parametrize("ties, end", [
    ("p1=-5,p2=-4,p3=-2,p4=0", "lab"),          # level only at half of R+'s computing
    ("p1=-5,p2=-4,p3=-3,p4=-2", "stop"),
])
def test_a_file_that_falls_behind_ends_the_run_before_the_attackers(machine, ties, end):
    r = machine.run(FAKE_TIES=ties)
    assert r.returncode == 0, r.stderr
    s = machine.read("summary")
    assert s["outcome"] == {"end": end, "attackers": None}
    assert not machine.calls("lbr6") and not machine.calls("respond")
    assert prepare().result(machine.dir)


def test_a_tie_that_cost_more_than_a_quarter_is_for_the_lab(machine):
    # The long run is slower than the one minute said: p3 costs over a quarter of R+.
    r = machine.run(FAKE_TIES="p1=-1", FAKE_SPEED=100000, FAKE_TRAIN_SPEED=70000)
    assert r.returncode == 0, r.stderr
    s = machine.read("summary")
    assert s["verdict"]["points"][2]["holds_up"] and s["outcome"]["end"] == "lab"


@pytest.mark.parametrize("who, env", [
    ("fcpa6", {"FAKE_LBR6": "{p3}:fcpa6=60"}), ("wide-t", {"FAKE_LBR6": "{p3}:wide-t=60"}),
    ("br6", {"FAKE_BR6": "N=9,R=4"})])
def test_an_attacker_that_wins_too_much_fails_it(machine, who, env):
    at = F.points(machine.cfg, 100000)["at"][2]
    r = machine.run(**{k: v.format(p3=f"fast64-{at}") for k, v in env.items()})
    assert r.returncode == 0, r.stderr
    o = machine.read("summary")["outcome"]
    assert o["end"] == "easier-to-attack"
    assert [k for k, x in o["attackers"].items() if not x["holds"]] == [who]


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
    r = machine.run(FAKE_SPEED=50000)           # another machine's speed changes no length
    assert r.returncode == 0, r.stderr
    assert machine.read("points") == pts and len(machine.calls("bench")) == 5
    a, b = machine.calls("train")
    assert a[0] == "0" and int(b[0]) > 0 and a[1] == b[1]
    # What was trained before the stop is still in every file's cost.
    files = machine.read("summary")["training"]["files"]
    ips = [x["iterations"] / x["train_seconds"] for x in files]
    assert ips[0] == pytest.approx(100000) and ips[-1] < 100000 and ips == sorted(ips)[::-1]


@pytest.mark.parametrize("sessions, gap", [
    ([], [0, 9]), ([(0, 4), (4, 9)], None), ([(0, 6), (4, 9)], None), ([(4, 9)], [0, 4]),
    ([(0, 4), (5, 9)], [4, 5]), ([(0, 8)], [8, 9])])
def test_a_hole_in_the_trainers_log_is_found(sessions, gap):
    assert F.hole([{"from": a, "to": b} for a, b in sessions], 9) == gap


def test_a_cost_that_cant_be_counted_is_refused(machine):
    r = machine.run(FAKE_NO_LOG=1)
    assert r.returncode == 2 and "can't be counted" in r.stderr and not machine.calls("arena")


# --- the refusals ----------------------------------------------------------------------------

def test_illegal_actions_stop_the_reading(machine):
    r = machine.run(FAKE_ILLEGAL_MATCH=1)
    assert r.returncode == 2 and "illegal actions" in r.stderr
    assert not os.path.exists(os.path.join(machine.dir, J.VERDICT))


def test_other_code_or_another_r_plus_is_refused_before_anything_runs(machine):
    good = copy.deepcopy(machine.cfg)
    machine.cfg["sources"]["python"]["tools/fast_trainer/read.py"] = "0" * 64
    r = machine.run()
    assert r.returncode == 2 and "tools/fast_trainer/read.py" in r.stderr
    machine.cfg = good
    os.remove(os.path.join(machine.dir, J.J.JOB))
    os.remove(os.path.join(machine.dir, J.J.SOURCES))
    machine.cfg["files"]["R"]["sha256"] = "1" * 64
    r = machine.run()
    assert r.returncode == 2 and "sha256" in r.stderr
    assert not machine.calls("bench")


@pytest.mark.parametrize("change", [
    lambda c: c.update(sources=None),
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("every_hand"),
    lambda c: c["ties"].pop("p3b"),
    lambda c: c["speeds"].pop("new-64"),
    lambda c: c["r_plus"].pop("iterations"),
])
def test_a_config_that_isnt_the_plans_is_refused(machine, change):
    change(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the reading -----------------------------------------------------------------------------

def figs(x, se=0.2):
    out = {}
    for p, v in zip(F.LABELS, x):
        out[p + "a"] = {"bb100": v, "se": se}
        out[p + "b"] = {"bb100": -v, "se": se}
    return out


def trained(costs):
    full = F.budget(MC.plan())["core_hours"]
    return [{"label": p, "iterations": 1, "core_hours": full / c}
            for p, c in zip(F.LABELS, costs)]


@pytest.mark.parametrize("p3, costs, outcome", [
    (0.0, 4.7, "build"), (-0.39, 4.7, "build"), (-0.41, 4.7, "stop"),
    (3.0, 4.7, "build"),                # ahead of R+ also holds up
    (0.0, 3.99, "lab"), (0.0, 1.9, "stop")])
def test_the_pass_mark(p3, costs, outcome):
    got = F.verdict(MC.plan(), trained([4 * costs, 2 * costs, costs, costs / 2]),
                    figs([-3, -2, p3, -1]))
    assert got["outcome"] == outcome and got["file"] == ("p3" if outcome == "build" else None)


def test_the_regrets_edges_add_up_the_streets():
    from tools.fast_trainer.tests import fake_tools as T
    e = F.edges(T.regrets(1.0))
    assert e["highest"] == 1.0 and (e["at_ceiling"], e["at_floor"], e["slots"]) == (7, 20, 4000)
    assert e["above_quarter"] == pytest.approx(0.025) and e["above_half"] == 0.0
    assert F.edges(None) is None and F.edges({"ceiling": None, "streets": {}}) is None


def test_one_seating_behind_is_not_a_tie():
    f = figs([0, 0, 0, -1])
    f["p3b"] = {"bb100": 0.5, "se": 0.2}        # R+ alone among the new file wins 2.5 errors
    got = F.verdict(MC.plan(), trained([19, 9.4, 4.7, 2.35]), f)
    assert not got["points"][2]["holds_up"] and got["outcome"] == "stop"


@pytest.mark.parametrize("gap, bar, inclusive, holds", [
    (8.0, 10.0, False, True), (8.1, 10.0, False, False), (3.04, 5.0, True, True),
    (3.05, 5.0, True, False)])
def test_the_upper_bound_decides(gap, bar, inclusive, holds):
    assert F.limit({"bb100": gap, "se": 1.0}, bar, inclusive, 1.96)["holds"] is holds


# --- the launch's small steps ------------------------------------------------------------------

def test_the_settings_step_fills_in_the_account_and_this_checkouts_code(tmp_path):
    prep = prepare()
    with open(tmp_path / "cloud-s1b-bp2-a0.env", "w") as f:
        f.write("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)).startswith("ready")
    env = dict(x.strip().split("=", 1) for x in open(tmp_path / "cloud-fast64.env")
               if "=" in x and not x.startswith("#"))
    assert (env["PROJECT"], env["BUCKET"], env["SERVICE_ACCOUNT"]) == ("p", "b", "s")
    assert float(env["BUDGET_USD"]) == 5.0 and env["MACHINE_TYPE"] == "c4a-highcpu-64"
    assert "log.jsonl" in env["ARTIFACT_PATTERNS"].split(",")     # a new machine counts on
    assert env["PROVISIONING"] == "SPOT" and env["DELETE_WHEN_FINISHED"] == "true"
    cfg = json.load(open(env["TRAINER_CONFIG"]))
    J.check_config(cfg)
    assert MC.same_plan(cfg, MC.plan()) and cfg["sources"]["python"] == J.python_sources()
    assert "stop" in prep.settings(str(tmp_path))       # never written over


def test_every_launch_command_stands_alone():
    text = open(os.path.join(FULL, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 7
    assert all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)

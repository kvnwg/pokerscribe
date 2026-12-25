"""The speed test of the trainer on many cores (tools/many_cores): its plan, the whole job on a stand-in
engine, a stop and a restart, what it does without perf, with a dying program or a lost update, and
the launch's small steps."""
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.cloud import settings as cloud
from tools.hands_file import make_config as H
from tools.many_cores import job as J
from tools.many_cores import make_config as MC
from tools.s1b_b.job import sha256_of, tree_digest

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "many_cores")
ENGINE, PERF = (os.path.join(HERE, f"fake_{x}.py") for x in ("blueprint", "perf"))


def prepare():
    spec = importlib.util.spec_from_file_location("many_cores_prepare", os.path.join(FOLDER, "prepare.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Machine:
    """One machine's folder, with a small engine tree and card tables of its own."""

    def __init__(self, tmp):
        self.tmp, self.dir = tmp, os.path.join(tmp, "checkpoints")
        for name in ("src/engine", "k200", "checkpoints"):
            os.makedirs(os.path.join(tmp, name))
        with open(os.path.join(tmp, "src", "engine", "lib.rs"), "w") as f:
            f.write("fn main() {}\n")
        self.cfg = MC.plan()
        self.cfg["build"] = "0" * 40
        d = tree_digest(os.path.join(tmp, "src", "engine"))
        self.cfg["sources"] = {"engine": {"path": os.path.join(tmp, "src", "engine"), "digest": d["digest"], "files": d["files"]},
                               "python": J.python_sources()}
        for name in self.cfg["tables"]["files"]:
            full = os.path.join(tmp, "k200", name)
            with open(full, "w") as f:
                f.write(name)
            self.cfg["tables"]["files"][name] = {"bytes": len(name), "sha256": sha256_of(full)}
        self.cfg["tables"]["dir"] = os.path.join(tmp, "k200")
        self.cfg["profile"].update(install=False, after_seconds=0, seconds=0)

    def start(self, perf=PERF, **env):
        path = os.path.join(self.tmp, "config.json")
        with open(path, "w") as f:
            json.dump(self.cfg, f)
        cmd = [sys.executable, "-m", "tools.many_cores.job", "--config", path, "--checkpoint-dir", self.dir, "--resume"]
        return subprocess.Popen(cmd + (["--perf", perf] if perf else []), cwd=J.ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                env=dict(os.environ, PSCLOUD_ENGINE_BIN=ENGINE, FAKE_SLEEP="0.05", **env))

    def run(self, **kw):
        p = self.start(**kw)
        p.out, p.err = p.communicate(timeout=60)
        return p

    def summary(self):
        with open(os.path.join(self.dir, J.SUMMARY)) as f:
            return json.load(f)


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


# --- the plan ----------------------------------------------------------------------------------

def test_the_plan_is_the_full_size_trainings_game():
    cfg, full = MC.plan(), H.plan("bigger", MC.BEFORE)
    spec, was = cfg["plan"]["spec"], full["training"]["trainer"]["spec"]
    assert 1317801 <= spec["training"].pop("seed") <= 1317840
    was["training"].pop("seed"), was["training"].pop("linear")
    # At the training's 100 units a big blind the first run's count reached the end of its 32-bit numbers.
    assert (spec["training"].pop("compact_scale"), was["training"].pop("compact_scale")) == (1.0, 100.0)
    assert spec == was and cfg["tables"] == full["tables"]
    # Under a minute a leg, but for the one that warms up, and all of it in less than half of the time limit.
    seconds = {(s["name"], x["name"]): sum(x["pieces"]) for s in cfg["plan"]["starts"] for x in s["legs"]}
    assert max(v for k, v in seconds.items() if k[1] != "warming") < 60 and sum(seconds.values()) < 0.5 * 60 * cfg["limit_minutes"]
    # A profile ends inside its leg.
    p = cfg["profile"]
    assert all(p["after_seconds"] + p["seconds"] < seconds[tuple(x)] for x in p["legs"])


def test_the_plan_compares_today_and_the_new_way_on_every_number_of_threads():
    legs = {(s["name"], x["name"]): (x["threads"], x["patient"], x["merge_every"]) for s in MC.starts() for x in s["legs"]}
    for n in (64, 62, 48, 32):
        assert legs["new-written", f"today-{n}"] == (n, False, 0) and legs["new-written", f"new-{n}"] == (n, True, 64)
    # And the new way at three lags, one after the other.
    merge = [tuple(x) for x in MC.plan()["read"]["merge"]]
    assert [legs[x] for x in merge] == [(64, True, 16), (64, True, 8), (64, True, 64)] and list(legs)[list(legs).index(merge[0]):][:3] == merge
    first = {s["name"]: (bool(s.get("written_first")), s["legs"][0]) for s in MC.starts()}
    assert first["new"][1]["pieces"] == first["new-written"][1]["pieces"] and first["new-written"][0] and not first["new"][0]


def test_the_committed_config_is_the_plan():
    with open(os.path.join(FOLDER, "many-cores.json")) as f:
        assert json.load(f) == MC.plan()
    # A rule in .gitignore covers the folder's .json files: this one has to be in the checkout the launch uses.
    got = subprocess.run(["git", "ls-files", "docs/research/runs/many_cores/many-cores.json"], cwd=J.ROOT, capture_output=True, text=True)
    assert got.returncode or got.stdout.strip()
    cfg = MC.launch()
    assert MC.same_plan(cfg, MC.plan()) and cfg["sources"]["python"] == J.python_sources()


@pytest.mark.parametrize("break_it", [
    lambda c: c.update(format="other"), lambda c: c.update(build=None), lambda c: c["read"].update(updates="nowhere"),
    lambda c: c["read"]["new"].append(["new-written", "new-7"]), lambda c: c["profile"]["legs"].append(["new", "today-64"]),
    lambda c: c["plan"]["starts"].append(c["plan"]["starts"][0]), lambda c: c["read"].update(ask=200000)])
def test_a_wrong_config_is_refused(machine, break_it):
    J.check_config(machine.cfg)
    break_it(machine.cfg)
    with pytest.raises(J.Refused):
        J.check_config(machine.cfg)


# --- the job -----------------------------------------------------------------------------------

def test_the_whole_job(machine):
    r = machine.run()
    assert r.returncode == 0, r.err
    s = machine.summary()
    assert s["complete"] and s["ended"] == [x["name"] for x in MC.starts()] and s["notes"] == []
    o = s["outcome"]
    assert o["verdict"] == "train" and o["rounds_per_second"] == pytest.approx(170500)
    assert o["threads"] == 62 and o["merge_every"] == 8 and o["written_first"] is True and o["lost"]["regrets"] == 0
    assert o["fresh"] == {"fresh_today": 37000, "fresh_new": 155000, "fresh_written": pytest.approx(170500)}
    for start, leg in machine.cfg["profile"]["legs"]:
        with open(os.path.join(machine.dir, f"many-cores-perf-{start}-{leg}.txt")) as f:
            assert f.read() == "    61.20%  blueprint  [.] cfr::hands::Locks::hold\n     0.40%  [kernel]  [k] clear_page\n"
    assert not [x for x in os.listdir(machine.dir) if x.endswith(".data")]
    # Every line went to the machine's log too, and the result says it in words.
    assert r.out.count('"event": "speed"') == sum(len(x["legs"]) for x in MC.starts())
    text = prepare().result(machine.dir)
    assert text.splitlines()[-1].startswith("TRAIN AS PLANNED") and "62 threads that merge every 8 rounds, memory written first: on" in text


@pytest.mark.parametrize("env,verdict", [({"FAKE_SPEED": "120000"}, "ask"), ({"FAKE_SPEED": "50000"}, "stop"), ({"FAKE_LOST": "1"}, "stop")])
def test_the_rules(machine, env, verdict):
    assert machine.run(**env).returncode == 0
    o = machine.summary()["outcome"]
    assert o["verdict"] == verdict and ("lost" in o["why"]) == ("FAKE_LOST" in env)


@pytest.mark.parametrize("left,every", [("0.98", 8), ("0.95", 64)])
def test_merging_more_often_is_taken_if_it_costs_less_than_3_percent(machine, left, every):
    assert machine.run(FAKE_MERGE=left).returncode == 0
    assert machine.summary()["outcome"]["merge_every"] == every
    # Half a comparison is none.
    lines = [x for x in J.read_lines(os.path.join(machine.dir, J.LINES)) if x.get("leg") != "new16-64"]
    assert J.reading(machine.cfg, lines)["merge_every"] is None


def test_a_start_that_dies_is_given_up_and_the_others_go_on(machine):
    r = machine.run(FAKE_DIE="count")
    assert r.returncode == 0, r.err
    s = machine.summary()
    assert s["ended"] == [x["name"] for x in MC.starts() if x["name"] != "count"]
    assert any("status 9 in the start count" in x for x in s["notes"])
    assert s["outcome"]["verdict"] == "unfinished"      # nobody counted the updates


def test_a_stop_and_another_machine_does_only_the_rest(machine):
    p = machine.start(FAKE_WAIT="count")
    lines = os.path.join(machine.dir, J.LINES)
    t = time.time()
    while not any(x.get("start") == "count" for x in J.read_lines(lines)):
        assert time.time() - t < 30 and p.poll() is None
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=20)
    assert p.returncode == 75 and not machine.summary()["complete"]
    assert os.path.exists(os.path.join(machine.dir, "many-cores-perf-as-it-was-today-64.txt"))
    # What the bucket gives back: the artifacts, and a line cut in half by the stop.
    for name in os.listdir(machine.dir):
        if not name.startswith("many-cores-"):
            os.remove(os.path.join(machine.dir, name))
    with open(lines, "a") as f:
        f.write('{"event": "speed", "sta\n')
    assert machine.run().returncode == 0
    got = [x for x in J.read_lines(lines) if x["event"] == "start"]
    assert [x["start"] for x in got] == ["as-it-was", "new", "new-written", "count", "count", "today-written"]
    assert machine.summary()["outcome"]["verdict"] == "train"


def test_the_time_limit_ends_the_plan(machine):
    machine.cfg["limit_minutes"] = 0.05
    r = machine.run(FAKE_WAIT="new")
    assert r.returncode == 0, r.err
    s = machine.summary()
    assert s["ended"] == ["as-it-was"] and "time limit" in s["notes"][-1] and s["outcome"]["verdict"] == "unfinished"


def test_a_profiles_names_are_readable():
    row = "    14.89%  engine-bin   [.] _RNvMs2_NtCsl4qTAj3Yvwa_3cfr5storeNtB5_7Regrets8matching     -      -  "
    assert J.readable(row) == "    14.89%  engine-bin   [.] cfr::store::Regrets::matching"
    assert J.readable("  0.3%  [kernel]  [k] clear_page_erms") == "  0.3%  [kernel]  [k] clear_page_erms"
    longer = "[.] _RNvMs3_NtCsl4qTAj3Yvwa_3cfr5handsINtB5_9TraversalINtNtCs6Kw7QfdYdd5_13abstract_game10table_game9TableGameE3ownB1_"
    assert J.readable(longer) == "[.] cfr::hands::Traversal::abstract_game::table_game::TableGame::own"


def test_without_perf_the_job_goes_on(machine):
    r = machine.run(perf=shutil.which("false"))
    assert r.returncode == 0 and machine.summary()["outcome"]["verdict"] == "train"
    assert sum("no profile" in x for x in machine.summary()["notes"]) == 2


def test_other_code_tables_or_config_are_refused(machine):
    assert machine.run().returncode == 0
    table = os.path.join(machine.tmp, "k200", "flop.abs")
    with open(table, "a") as f:
        f.write("x")
    r = machine.run()
    assert r.returncode == 2 and "flop.abs" in r.err
    with open(table, "w") as f:
        f.write("flop.abs")
    machine.cfg["limit_minutes"] = 24
    r = machine.run()
    assert r.returncode == 2 and "another config" in r.err
    with open(os.path.join(machine.tmp, "src", "engine", "lib.rs"), "a") as f:
        f.write("// changed\n")
    r = machine.run()
    assert r.returncode == 2 and "engine's source" in r.err


# --- the launch's small steps ------------------------------------------------------------------

def test_the_settings_step_fills_in_the_account_and_passes_the_cloud_tools_own_check(tmp_path):
    prep = prepare()
    with open(tmp_path / "cloud-fast64.env", "w") as f:
        f.write("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)) == "ready"
    s = cloud.load(str(tmp_path / "cloud-many-cores-2.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == []
    assert (s.PROJECT, s.BUCKET, s.SERVICE_ACCOUNT, s.RUN_NAME) == ("p", "bucket-b", "s", "many-cores-2")
    assert s.BUDGET_USD == 1.2 and s.MACHINE_TYPE == "c4a-highcpu-64" and s.spot and s.DISK_SIZE_GB == 50
    assert s.TERMINATION_ACTION == "DELETE" and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_PYTHON_MODULE == "tools.many_cores.job" and s.artifact_patterns == ["many-cores-*"]
    cfg = json.load(open(s.TRAINER_CONFIG))
    J.check_config(cfg)
    assert MC.same_plan(cfg, MC.plan())
    assert "stop" in prep.settings(str(tmp_path))       # never written over


def test_every_launch_command_stands_alone():
    text = open(os.path.join(FOLDER, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 8
    assert all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)

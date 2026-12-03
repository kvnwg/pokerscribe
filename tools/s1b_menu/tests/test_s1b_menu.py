"""The menu job (tools/s1b_menu/job.py) on a stand-in engine (fake_bank.py): the config as
planned, refusals, the pool's order, the merged results equal to one unsharded run (with
failures among the spots), SIGTERM and the restart, a new machine, a part that crashes, the
bucket check reported."""
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_menu import job as J

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_bank.py")
CONFIG = os.path.join(ROOT, "docs", "research", "runs", "s1b", "menu_mark3", "menu.json")


def load_config():
    with open(CONFIG) as f:
        return json.load(f)


# --- the config as planned ---

def test_the_config_is_the_plan():
    cfg = load_config()
    J.check_config(cfg)
    assert cfg["agent"]["sha256"] == \
        "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"
    assert cfg["agent"]["bytes"] == 5881958696
    # MAC.md's harvest: five lineups, seeds 1,302,681 to 685, 200,000 hands, one in 20.
    assert [x["seed"] for x in cfg["harvest"]["lineups"]] == list(range(1302681, 1302686))
    assert [x["bots"] for x in cfg["harvest"]["lineups"]] == [
        "tag,mixed,tag,mixed,random", "mixed,mixed,mixed,mixed,mixed", "tag,mixed,raise,tag,mixed",
        "tag,mixed,minraise,tag,mixed", "tag,tag,tag,tag,tag"]
    assert (cfg["harvest"]["hands"], cfg["harvest"]["sample"]) == (200000, 20)
    assert [(r["deals"], r["seed"]) for r in cfg["lbr6"]["runs"]] == [(200, 1302688),
                                                                       (2000, 1302687)]
    assert cfg["menu"]["seed"] == 1302686
    assert cfg["menu"]["per"] == {"t2": 100, "r3": 100, "r2": 100}
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as f:
        reg = {a["name"]: a for a in json.load(f)["allocations"]}
    assert reg["s1b-menu-error-mark3"]["seeds"] == cfg["seed_range"]


@pytest.mark.parametrize("change", [
    lambda c: c.update(format="s1b-menu/0"),
    lambda c: c["agent"].update(sha256="0" * 63),
    lambda c: c["agent"].update(file="../x.bps"),
    lambda c: c["harvest"]["lineups"].pop(),
    lambda c: c["harvest"]["lineups"][0].update(bots="tag,tag,tag,tag,lag"),
    lambda c: c["harvest"]["lineups"][1].update(seed=1302681),
    lambda c: c["harvest"]["lineups"][1].update(seed=1302701),
    lambda c: c["menu"]["per"].update(f2=10),
    lambda c: c["menu"]["shards"].update(t2=0),
    lambda c: c["lbr6"].update(settings="fcpa6"),
    lambda c: c["menu"].update(seed=1302688),
])
def test_a_malformed_config_is_refused(change):
    cfg = load_config()
    change(cfg)
    with pytest.raises((J.Refused, KeyError)):
        J.check_config(cfg)


def test_the_pools_order_is_turns_largest_first():
    cfg = load_config()
    cfg["menu"].update(per={"t2": 4, "r3": 2, "r2": 4}, shards={"t2": 4, "r3": 2, "r2": 2})
    sample = [{"stratum": "t2", "place": p, "id": f"t{p}", "hands": h}
              for p, h in enumerate([[10, 10], [50, 40], [5, 5], [30, 30]])]
    sample += [{"stratum": "r3", "place": 0, "id": "m0", "hands": [99, 99, 99]}]
    sample += [{"stratum": "r2", "place": p, "id": f"r{p}", "hands": [1, 1]} for p in range(4)]
    parts = J.plan_parts(cfg, sample)
    assert [(p["stratum"], p["shard"]) for p in parts] == [
        ("t2", 1), ("t2", 3), ("t2", 0), ("t2", 2), ("r3", 0), ("r2", 0), ("r2", 1)]
    # r3's shard 1 has no listed place: not run. r2's shards take places 0, 2 and 1, 3.
    assert parts[-2]["ids"] == ["r0", "r2"] and parts[-1]["ids"] == ["r1", "r3"]
    assert parts[0]["work"] == 2000 and parts[0]["threads"] == cfg["menu"]["threads"]["t2"]


# --- the job on the stand-in engine ---

def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class Setup:
    def __init__(self, tmp):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin)
        for name in ("bank", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        os.chmod(FAKE, 0o755)
        self.src = os.path.join(tmp, "src")
        os.makedirs(self.src)
        self.tables = os.path.join(tmp, "k200")
        os.makedirs(self.tables)
        for f in J.TABLE_FILES:
            open(os.path.join(self.tables, f), "w").close()
        self.meminfo = os.path.join(tmp, "meminfo")
        with open(self.meminfo, "w") as f:
            f.write("MemTotal: 134217728 kB\nMemAvailable: 120000000 kB\n")
        self.agent = os.path.join(tmp, "strategy.bps")
        with open(self.agent, "wb") as f:
            f.write(b"mark three stand-in" * 100)
        self.log = os.path.join(tmp, "solves.log")
        cfg = load_config()
        cfg["agent"] = {"file": "strategy.bps", "bytes": os.path.getsize(self.agent),
                        "sha256": sha(self.agent)}
        cfg["tables_dir"] = self.tables
        cfg["build"] = {"source": self.src, "cargo": os.path.join(self.bin, "cargo"), "env": {},
                        "target_dir": None}
        cfg["memory"] = {"meminfo": self.meminfo, "need_gb": 64.0}
        cfg["menu"].update(per={"t2": 7, "r3": 5, "r2": 9}, shards={"t2": 7, "r3": 5, "r2": 3},
                           threads={"t2": 2, "r3": 2, "r2": 1}, cores=4)
        self.cfg = cfg
        self.config = os.path.join(tmp, "menu.json")
        with open(self.config, "w") as f:
            json.dump(cfg, f)

    def folder(self, name="D"):
        d = os.path.join(self.tmp, name)
        os.makedirs(d, exist_ok=True)
        if not os.path.exists(os.path.join(d, "strategy.bps")):
            shutil.copyfile(self.agent, os.path.join(d, "strategy.bps"))
        return d

    def env(self, **kw):
        e = dict(os.environ, FAKE_LOG=self.log, PYTHONPATH=ROOT)
        e.update({k: str(v) for k, v in kw.items()})
        return e

    def run(self, d, **kw):
        out, err = io.StringIO(), io.StringIO()
        old = dict(os.environ)
        os.environ.update(self.env(**kw))
        try:
            with open(self.config) as f:
                text = f.read()
            job = J.Job(json.loads(text), d, engine=os.path.join(self.bin, "bank"),
                        config_text=text, tick_seconds=0.02, out=out, err=err)
            rc = job.run()
        finally:
            os.environ.clear()
            os.environ.update(old)
        return rc, out.getvalue(), err.getvalue()

    def unsharded(self, d, **kw):
        """The fake's one unsharded run over the job's candidates."""
        m = self.cfg["menu"]
        out = os.path.join(self.tmp, "whole.jsonl")
        if os.path.exists(out):
            os.remove(out)
        cands = ",".join(os.path.join(d, J.candidates_name(x["name"]))
                         for x in self.cfg["harvest"]["lineups"])
        per = ",".join(f"{s}={m['per'][s]}" for s in J.STRATA)
        subprocess.run([os.path.join(self.bin, "bank"), "menu", "--candidates", cands, "--per",
                        per, "--seed", str(m["seed"]), "--out", out], check=True,
                       env=self.env(FAKE_LOG=os.devnull, **kw), stderr=subprocess.DEVNULL)
        return {x["id"]: x for x in J.read_lines(out)}


def results(d):
    return {x["id"]: x for x in J.read_lines(os.path.join(d, J.MENU))}


def solves(setup):
    with open(setup.log) as f:
        return [x.strip() for x in f if x.strip()]


@pytest.fixture
def setup(tmp_path):
    return Setup(str(tmp_path))


def test_the_job_gives_the_unsharded_sample(setup):
    d = setup.folder()
    rc, out, err = setup.run(d)
    assert rc == 0, err
    got = results(d)
    want = setup.unsharded(d)
    assert got == want
    assert {J._stratum_of(x) for x in got.values()} == {"t2", "r2", "r3"}
    s = json.load(open(os.path.join(d, J.SUMMARY)))
    assert s["complete"] and s["merge"]["added"] == 0
    assert s["strata"]["t2"]["in_results"] == 7 and s["strata"]["r2"]["in_results"] == 9
    # 12 // 3 = 4 three-way spots a lineup, 20 in all: 5 asked.
    assert s["strata"]["r3"]["in_results"] == 5
    assert s["buckets"]["exit_code"] == 0
    md = open(os.path.join(d, J.SUMMARY_MD)).read()
    assert "The check passed" in md and "Complete: yes" in md and "\u2014" not in md
    for name in (J.TALLY, J.SIZES, J.RESULTS, J.BUCKETS_TXT, J.BUCKETS, J.SAMPLE, J.SOLVED,
                 J.report_name("wide"), J.report_name("wide-200"), J.LBR6_BIN):
        assert os.path.getsize(os.path.join(d, name)) > 0, name
    assert "flop bet 0.33" in open(os.path.join(d, J.SIZES)).read()
    # Every spot solved once; the build once.
    log = solves(setup)
    assert log.count("cargo") == 1
    assert sorted(x for x in log if x != "cargo") == sorted(got)
    last = [json.loads(x) for x in out.splitlines() if '"iterations"' in x][-1]
    assert last["iterations"] == last["target_iterations"]
    # Weighted as S0 did: the fake's harvest keeps 12 t2, 12 r2 and 4 r3 a lineup.
    w = s["weighted"]
    assert w["kept"] == {"t2": 60, "r2": 60, "r3": 20}
    assert (w["hands"], w["sample"]) == (1_000_000, 20)
    assert w["menu"] == J.weigh(w["kept"], 1_000_000, 20, list(got.values()))
    assert w["menu"]["complete"] and w["buckets"]["complete"]
    assert w["menu"]["by_stratum"]["t2"]["per100"] == pytest.approx(20 * 60 / 1e6 * 100)
    assert "ranks on its prior" in w["d_reading"]
    assert "(d)'s reading (fixed before any data): " in md
    # Started again when complete: nothing runs.
    rc, _, _ = setup.run(d)
    assert rc == 0 and len(solves(setup)) == len(log)


def test_failures_are_filled_by_the_merge_as_unsharded(setup):
    d = setup.folder()
    # The harvest is deterministic: list it first to pick failures among the first places.
    rc, _, _ = setup.run(d, FAKE_CRASH="t2:0")
    assert rc == 1
    sample = J.read_lines(os.path.join(d, J.SAMPLE))
    fail = [x["id"] for x in sample if x["place"] in (0, 2)]
    rc, _, err = setup.run(d, FAKE_FAIL=",".join(fail))
    assert rc == 0, err
    got = results(d)
    want = setup.unsharded(d, FAKE_FAIL=",".join(fail))
    assert got == want and not set(fail) & set(got)
    s = json.load(open(os.path.join(d, J.SUMMARY)))
    assert s["merge"]["added"] == len(fail)        # each failed place taken by the next spot
    assert sum(v["failed_in_parts"] for v in s["strata"].values()) == len(fail)


def test_a_part_that_crashes_stops_the_job(setup):
    d = setup.folder()
    rc, _, err = setup.run(d, FAKE_CRASH="r2:1")
    assert rc == 1 and "part-r2-001" in err
    s = json.load(open(os.path.join(d, J.SUMMARY)))
    assert not s["complete"]
    assert not os.path.exists(os.path.join(d, J.part_name("r2", 1, ".json")))
    rc, _, _ = setup.run(d)
    assert rc == 0 and results(d) == setup.unsharded(d)


def test_sigterm_stops_and_the_restart_goes_on(setup):
    d = setup.folder()
    cmd = [sys.executable, "-m", "tools.s1b_menu.job", "--config", setup.config,
           "--checkpoint-dir", d, "--engine", os.path.join(setup.bin, "bank"), "--tick", "0.02"]
    p = subprocess.Popen(cmd, cwd=ROOT, env=setup.env(FAKE_SLEEP=0.3), stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    deadline = time.time() + 60
    while time.time() < deadline:
        if os.path.exists(os.path.join(d, J.part_name("t2", 0, ".json"))) or \
                len([x for x in os.listdir(d) if x.startswith(J.PREFIX + "part-")]) >= 3:
            break
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=60)
    assert p.returncode == J.EXIT_STOPPED, err
    assert "stopped on SIGTERM" in out
    assert not os.path.exists(os.path.join(d, J.SCRATCH))
    done_before = {x for x in os.listdir(d) if x.startswith(J.PREFIX + "part-")
                   and x.endswith(".json")}
    assert done_before and not os.path.exists(os.path.join(d, J.MENU))
    n_before = len(solves(setup))
    p = subprocess.run(cmd, cwd=ROOT, env=setup.env(), capture_output=True, text=True,
                       timeout=120)
    assert p.returncode == 0, p.stderr
    got = results(d)
    assert got == setup.unsharded(d)
    # The parts done before weren't solved again; at most the four in flight were.
    again = solves(setup)[n_before:]
    spots = sum(len(json.load(open(os.path.join(d, x)))["solved"]) for x in done_before)
    assert len([x for x in again if x != "cargo"]) <= len(got) - spots + 4 * 3


def test_a_new_machine_gets_the_binary_back(setup):
    d = setup.folder()
    rc, _, err = setup.run(d, FAKE_CRASH="r2:0")
    assert rc == 1
    # What the bucket holds: the s1b-menu-* artifacts, the agent from REUSE_ARTIFACTS.
    d2 = setup.folder("D2")
    for x in os.listdir(d):
        if x.startswith(J.PREFIX) and os.path.isfile(os.path.join(d, x)):
            shutil.copyfile(os.path.join(d, x), os.path.join(d2, x))
    shutil.rmtree(setup.src)                    # no source to build from: must not be needed
    rc, _, err = setup.run(d2)
    assert rc == 0, err
    assert solves(setup).count("cargo") == 1
    assert results(d2) == setup.unsharded(d2)
    # A binary that isn't the one built is refused.
    with open(os.path.join(d2, J.LBR6_BIN), "a") as f:
        f.write("#")
    os.remove(os.path.join(d2, J.SUMMARY))
    rc, _, err = setup.run(d2)
    assert rc == 2 and "sha256" in err


def test_the_bucket_check_is_reported_not_fatal(setup):
    d = setup.folder()
    rc, _, err = setup.run(d, FAKE_MISMATCH=1)
    assert rc == 0, err
    s = json.load(open(os.path.join(d, J.SUMMARY)))
    assert s["complete"] and s["buckets"]["exit_code"] == 1
    assert "The check FAILED" in open(os.path.join(d, J.SUMMARY_MD)).read()
    assert s["weighted"]["d_reading"].startswith("not read")


# --- the weighting and (d)'s reading, fixed before any data ---
def test_weigh_is_s0s_weighting():
    # S0's kept counts (runs/s0/menu_error/merge.py): 3.38, 1.654 and 0.116 decisions a 100 hands.
    kept = {"t2": 1690, "r2": 827, "r3": 58}
    rows = ([{"street": "turn", "players": 2, "gap_bb": x} for x in (0.01, 0.03)]
            + [{"street": "river", "players": 2, "gap_bb": 0.02}] * 3
            + [{"street": "river", "players": 3, "gap_bb": 0.5}])
    w = J.weigh(kept, 1_000_000, 20, rows)
    assert w["by_stratum"]["t2"]["per100"] == pytest.approx(3.38)
    assert w["by_stratum"]["r3"]["per100"] == pytest.approx(0.116)
    assert w["bb100"] == pytest.approx(3.38 * 0.02 + 1.654 * 0.02 + 0.116 * 0.5)
    # r3 has one spot: no spread to read, so its SE and the sum's are undefined, not 0.
    assert w["by_stratum"]["r3"]["se_bb100"] is None and w["se_bb100"] is None
    assert w["complete"]
    assert "± n/a bb/100" in J.d_reading(w, True)
    # A second r3 spot alike: t2's SE (sd 0.01414 over two spots, 0.01 a decision), r2's and
    # r3's spread 0.
    w2 = J.weigh(kept, 1_000_000, 20, rows + rows[-1:])
    assert w2["se_bb100"] == pytest.approx(3.38 * 0.01)
    # A stratum the agent meets with no solved spot leaves the figure incomplete.
    assert not J.weigh(kept, 1_000_000, 20, rows[:2])["complete"]
    # One it never meets doesn't.
    assert J.weigh({"t2": 5}, 1000, 20, rows[:2])["complete"]


def test_the_d_reading_is_fixed():
    assert J.D_LINE_BB100 == 1.0

    def w(x, complete=True):
        return {"bb100": x, "se_bb100": 0.1, "complete": complete}
    assert "(d) ranks on its prior" in J.d_reading(w(0.999), True)
    assert "goes to Kevin as a build" in J.d_reading(w(1.0), True)
    assert "goes to Kevin as a build" in J.d_reading(w(3.0), True)
    assert J.d_reading(w(0.5, complete=False), True) == "pending"
    assert J.d_reading(None, None) == "pending"
    assert J.d_reading(w(0.1), False).startswith("not read")


@pytest.mark.parametrize("spoil", ["sha", "bytes", "tables", "memory", "missing"])
def test_refusals(setup, spoil):
    d = setup.folder()
    agent = os.path.join(d, "strategy.bps")
    if spoil == "sha":
        with open(agent, "r+b") as f:
            f.write(b"M")
    elif spoil == "bytes":
        with open(agent, "ab") as f:
            f.write(b"x")
    elif spoil == "tables":
        os.remove(os.path.join(setup.tables, "turn.abs"))
    elif spoil == "memory":
        with open(setup.meminfo, "w") as f:
            f.write("MemTotal: 33554432 kB\nMemAvailable: 30000000 kB\n")
    elif spoil == "missing":
        os.remove(agent)
    rc, _, err = setup.run(d)
    assert rc == 2, err
    assert not os.path.exists(os.path.join(d, J.harvest_name("L1")))


def test_another_config_on_the_same_run_is_refused(setup):
    d = setup.folder()
    rc, _, _ = setup.run(d, FAKE_CRASH="t2:0")
    assert rc == 1
    setup.cfg["menu"]["seed"] = 1302690
    with open(setup.config, "w") as f:
        json.dump(setup.cfg, f)
    rc, _, err = setup.run(d)
    assert rc == 2 and "another config" in err

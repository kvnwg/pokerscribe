"""Route L's final run (tools/s1b_bp2/final.py) on stand-in commands (fake_tools.py): the configs
as planned and as committed; the decision on both sides (the leaf tables built only if F
passes); the refusals before any hand (F's or the base's sha256, Route L's records: an M4 stop,
another result, none, two stops); SIGTERM in the reading and in the leaf build, the restart on
the same machine and on a new one from the uploaded parts; the turn starts checked; a build or a
shard that fails once and twice; unreplayable hands reported."""
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import final as FJ
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import make_config as MC
from tools.s1b_bp2 import read as R
from tools.s1b_bp2.tests.test_s1b_bp2 import FAKE, LAUNCH, ROOT, seeds, shrink

F = "route-l-8192000000.bps"
RP = "strategy-1024000000.bps"
PASS = {"FAKE_EDGE": f"{F[:-4]}>{RP[:-4]}=0.05"}       # F ahead of R+ by 5 bb/100
FLAT = {"FAKE_EDGE": f"{F[:-4]}>{RP[:-4]}=0.0"}


def route_l_records(folder, stop="s8192", rule="doubling", result="L8192", f_bytes=None,
                    f_sha=None, extra_stop=None):
    """Route L's records as its job writes them: a reading a stage to the stop, and the stage
    records of the files there."""
    labels = ["s2048", "s4096", "s8192", "s16384", "s32768"]
    for label in labels[:labels.index(stop) + 1]:
        rl = {"s2048": "m2", "s4096": "m4"}.get(label, "doubling")
        o = {"rule": rl, "decision": "continue", "result": None}
        if label == stop:
            o = {"rule": rule, "decision": "stop", "result": result, "br6": rule != "m4"}
        if label == extra_stop:
            o = {"rule": rl, "decision": "stop", "result": f"L{label[1:]}"}
        J.write_json(folder, f"{J.PREFIX}reading-{label}.json",
                     {"format": "s1b-bp2-reading/1", "stage": label, "rule": rl, "outcome": o})
    for label in labels:
        its = int(label[1:]) * 1_000_000
        f = f"route-l-{its}.bps"
        if os.path.exists(os.path.join(folder, f)):
            p = os.path.join(folder, f)
            J.write_json(folder, f"{J.PREFIX}stage-{label}.json", {
                "stage": label, "iterations": its, "file": f,
                "bytes": f_bytes or os.path.getsize(p), "sha256": f_sha or J.sha256_of(p),
                "stages_line": None})


class Final:
    """A machine of stand-ins for the final run: R+, F and Route L's records in D (as
    REUSE_ARTIFACTS puts them), the tables, a small layout."""

    def __init__(self, tmp, agent="L8192", records=True, **rec):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin, exist_ok=True)
        for name in ("blueprint", "lbr6", "compare.py", "cargo", "search"):
            if not os.path.exists(os.path.join(self.bin, name)):
                os.symlink(FAKE, os.path.join(self.bin, name))
        self.log = os.path.join(tmp, "calls-final.log")
        self.state = os.path.join(tmp, "state")
        os.makedirs(self.state, exist_ok=True)
        self.dir = os.path.join(tmp, "D")
        os.makedirs(self.dir)
        cfg = shrink(MC.final_run(agent))
        self.f = cfg["files"]["F"]["file"]
        p = os.path.join(self.dir, RP)
        with open(p, "w") as fh:
            fh.write("mark 3 R\n")
        cfg["files"]["R"].update(bytes=os.path.getsize(p), sha256=J.sha256_of(p))
        with open(os.path.join(self.dir, self.f), "w") as fh:
            fh.write(f"route l {agent}\n")
        if records:
            route_l_records(self.dir, **rec)
        tdir = os.path.join(tmp, "k200")
        os.makedirs(tdir, exist_ok=True)
        for name in J.TABLES:
            p = os.path.join(tdir, name)
            with open(p, "w") as fh:
                fh.write(name)
            cfg["tables"]["files"][name] = {"bytes": os.path.getsize(p), "sha256": J.sha256_of(p)}
        cfg["tables"]["dir"] = tdir
        src = os.path.join(tmp, "src", "engine")
        os.makedirs(src, exist_ok=True)
        with open(os.path.join(src, "Cargo.toml"), "w") as fh:
            fh.write("[workspace]\n")
        d = tree_digest(src)
        cfg["sources"]["engine"] = {"path": src, "digest": d["digest"], "files": d["files"]}
        cfg["bindings"].update(cargo=os.path.join(self.bin, "cargo"), env={},
                               library="libfake.py", module="pokerscribe_engine.py")
        cfg["compare"] = os.path.join(self.bin, "compare.py")
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        cfg["leaf"].update(deals=50, part_nodes=3, turn_starts=10, buckets=2, disk_gb=1)
        cfg["leaf_sample_seconds"] = 0.05
        self.cfg = cfg

    def env(self, **kw):
        env = dict(os.environ, FAKE_LOG=self.log, FAKE_STATE=self.state, FAKE_SD="0.01",
                   FAKE_LBR6_SD="2")
        for k in ("FAKE_FAIL", "FAKE_SLEEP", "FAKE_EDGE", "FAKE_LBR6", "FAKE_ILLEGAL",
                  "FAKE_UNREPLAYABLE", "FAKE_LEAF_STARTS", "FAKE_LEAF_BUCKETS",
                  "FAKE_LEAF_SLEEP") + J.ENV_KEYS:
            env.pop(k, None)
        env.update({k: str(v) for k, v in kw.items()})
        env["PYTHONPATH"] = ROOT
        return env

    def command(self, cfg=None):
        path = os.path.join(self.tmp, "final.json")
        with open(path, "w") as f:
            json.dump(cfg or self.cfg, f)
        return [sys.executable, "-m", "tools.s1b_bp2.final", "--config", path,
                "--checkpoint-dir", self.dir, "--engine", os.path.join(self.bin, "blueprint"),
                "--cores", "4", "--tick", "0.05"]

    def run(self, cfg=None, **env):
        return subprocess.run(self.command(cfg), cwd=ROOT, env=self.env(**env),
                              capture_output=True, text=True, timeout=600)

    def start(self, cfg=None, **env):
        return subprocess.Popen(self.command(cfg), cwd=ROOT, env=self.env(**env),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def calls(self, kind=None):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            got = [line.split() for line in f]
        return [x for x in got if kind is None or x[0] == kind]

    def read(self, name):
        with open(os.path.join(self.dir, name)) as f:
            return json.load(f)

    def mirrors(self):
        return sorted(n for n in os.listdir(self.dir) if FJ.MIRRORED.match(n))

    def new_machine(self):
        """What a new machine's disk holds: what tools/cloud puts back (this run's artifacts,
        ARTIFACT_PATTERNS, and the reused files), each a file of its own."""
        pats = ("s1b-bp2-", "bp2-leafpart-", "bp2-kept-")
        old = self.dir + ".old"
        os.rename(self.dir, old)
        os.makedirs(self.dir)
        for n in os.listdir(old):
            p = os.path.join(old, n)
            if os.path.isfile(p) and not n.startswith(".") and (n.startswith(pats)
                                                               or n in (RP, self.f)):
                shutil.copyfile(p, os.path.join(self.dir, n))
        shutil.rmtree(old)


def end_line(out):
    lines = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
    return [x for x in lines if x.get("event") == "done"][-1]["outcome"]


def wait_for(cond, timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.05)
    return False


# --- the configs --------------------------------------------------------------------------------

def test_the_final_runs_config_is_the_plan():
    cfg = MC.final_run("L8192")
    FJ.check_final(cfg)
    filled = json.loads(json.dumps(cfg))
    filled["files"]["F"].update(bytes=1, sha256="0" * 64)
    J.check_config(filled)
    # The reading is make_config's final(): PLAN.md section 7's seeds and sizes against R+.
    want = MC.final(F, 1, "0" * 64, "R")
    assert cfg["conditions"] == want["conditions"] and cfg["rules"] == want["rules"]
    assert cfg["reference"] == "R" and cfg["play"] == "R" and cfg["candidates"] == ["F"]
    assert cfg["files"] == {"F": {"file": F, "bytes": None, "sha256": None},
                            "R": MC.MARK3["R"]}
    assert cfg["route_l"] == {"run": "s1b-bp2-route-l", "agent": "L8192", "file": F,
                              "prefix": "route-l", "stop_rules": ["doubling", "last"]}
    # The judged run's build (r0_search/judged-build.json) on F, at Route L's turn starts.
    with open(os.path.join(ROOT, "docs", "research", "runs", "s1b", "r0_search",
                           "judged-build.json")) as f:
        judged = json.load(f)["leaf"]
    leaf = cfg["leaf"]
    assert (leaf["deals"], leaf["lanes"]) == (judged["deals"], judged["lanes"])
    assert leaf["part_nodes"] == 256 and leaf["turn_starts"] == 120922 and leaf["buckets"] == 200
    assert leaf["seed"] == 1302957
    lo, hi = seeds("s1b-blueprint2-route-l")
    assert lo <= leaf["seed"] <= hi
    assert all(lo <= c["seed"] + i <= hi for c in cfg["conditions"].values()
               for i in range(7 if c["kind"] == "compare" else 1))
    assert cfg["search"] == {"package": "search", "bin": "search"}
    assert cfg["sources"]["python"] == FJ.python_sources()
    assert FJ.THIS_FILE in cfg["sources"]["python"]
    assert [MC.final_run(a)["route_l"]["file"] for a in MC.FINAL_AGENTS] == [
        f"route-l-{m}000000.bps" for m in (4096, 8192, 16384, 32768)]
    for bad in ("L2048", "L1024", "M4096"):
        with pytest.raises(SystemExit):
            MC.final_run(bad)
    with pytest.raises(SystemExit):
        MC.final_run("L8192", "M4096")          # Mark 3's 4,096M needs its sha256
    m4 = MC.final_run("L8192", "M4096", "b" * 64)
    assert m4["reference"] == "M4096" and m4["files"]["M4096"]["sha256"] == "b" * 64


@pytest.mark.parametrize("agent", MC.FINAL_AGENTS)
def test_the_committed_final_configs_are_make_configs(agent):
    """The launch brief's configs (route_l/final-l<M>.json, LAUNCH_FINAL.md) are make_config's,
    but for the commit and the sources they were written at (LAUNCH_FINAL.md checks those)."""
    path = os.path.join(ROOT, FJ.config_for(agent))
    with open(path, encoding="utf-8") as f:
        got = json.load(f)
    FJ.check_final(got)
    want = MC.final_run(agent)
    for k in ("build", "sources"):
        got.pop(k), want.pop(k)
    assert got == want


@pytest.mark.parametrize("change", [
    lambda c: c.update(rule="a0"),
    lambda c: c["route_l"].update(agent="L8000"),
    lambda c: c["files"]["F"].update(bytes=5),
    lambda c: c["files"]["F"].update(file="route-l-4096000000.bps"),
    lambda c: c["route_l"].update(stop_rules=["m4", "doubling", "last"]),
    lambda c: c["leaf"].update(lanes=8),
    lambda c: c["leaf"].pop("disk_gb"),
    lambda c: c["sources"]["python"].pop(FJ.THIS_FILE),
    lambda c: c.update(search={"package": "blueprint", "bin": "blueprint"}),
])
def test_a_malformed_final_config_is_refused(change):
    cfg = MC.final_run("L8192")
    change(cfg)
    with pytest.raises(J.Refused):
        FJ.check_final(cfg)


# --- the decision, both sides -------------------------------------------------------------------

def test_f_passes_and_the_leaf_tables_are_built(tmp_path):
    s = Final(str(tmp_path))
    # Each part takes a little time, as at full scale (about 90 s a part, and minutes for the
    # assembly), so the monitor links each one before the build removes its work folder.
    r = s.run(FAKE_LEAF_SLEEP="0.3", **PASS)
    assert r.returncode == 0, r.stderr
    end = end_line(r.stdout)
    assert end["end"] == "leaf" and end["result"] == "F" and end["f"] == "L8192"
    assert end["unreplayable"] == {"y": 0, "y2": 0}
    rd = s.read(f"{J.PREFIX}reading-r.json")
    assert rd["outcome"]["base_candidate"] == "F"
    assert all(c["holds"] for c in rd["outcome"]["conditions"])
    # Route L's facts, checked before any hand: F's size and sha256 are its stage record's.
    fin = s.read(FJ.FINAL)
    assert fin["bad"] == [] and fin["facts"]["stop"] == {"stage": "s8192", "rule": "doubling",
                                                         "result": "L8192", "br6": True}
    assert fin["facts"]["f"]["sha256"] == J.sha256_of(os.path.join(s.dir, F))
    # The builds: bindings, lbr6 and search, each kept with its sha256.
    assert sorted(x[1] for x in s.calls("cargo")) == ["bindings", "lbr6", "search"]
    sr = s.read(FJ.SEARCH)
    assert sr["sha256"] == J.sha256_of(os.path.join(s.dir, FJ.SEARCH_BIN))
    # The leaf tables: every part built once, linked into D, the table kept with its sha256.
    assert sorted(int(x[1]) for x in s.calls("leaf")) == [0, 1, 2, 3]
    assert s.mirrors() == [f"bp2-leafpart-{k:05d}.leafpart" for k in range(4)]
    leaf = s.read(FJ.LEAF)
    table = os.path.join(s.dir, F + ".leaf")
    kept = os.path.join(s.dir, "bp2-kept-" + F + ".leaf")
    assert leaf["state"] == "done" and leaf["turn_starts"] == 10
    assert leaf["sha256"] == J.sha256_of(table) and leaf["bytes"] == os.path.getsize(table)
    assert os.path.samefile(table, kept) and leaf["kept"]["name"] == os.path.basename(kept)
    assert leaf["build"] == {"deals": 50, "seed": 1302957, "lanes": 16, "part_nodes": 3}
    assert not os.path.exists(os.path.join(s.dir, FJ.LEAF_WORK))
    a = leaf["attempts"][-1]
    c = a["command"]
    assert c[c.index("--strategy") + 1] == F and c[c.index("--seed") + 1] == "1302957"
    assert c[c.index("--lanes") + 1] == "16" and c[c.index("--part-nodes") + 1] == "3"
    # The measurements: the build's disk (parts and table each counted once) and memory.
    w = a["watch"]
    assert w["started"]["turn_starts"] == 10 and w["samples"] > 0
    assert w["disk_peak_apparent_bytes"] >= leaf["bytes"]
    assert w["mirrored"] == 4 and "memory" in a and a["exit"] == 0
    out = json.load(open(os.path.join(s.dir, J.SUMMARY)))
    assert out["complete"] and out["leaf"]["sha256"] == leaf["sha256"]
    assert out["route_l"]["stop"]["stage"] == "s8192"
    # Progress lines for tools/cloud.
    prog = [json.loads(x) for x in r.stdout.splitlines() if '"event":"leaf"' in x]
    assert prog and prog[-1]["parts_done"] == 4 and prog[-1]["target_iterations"] == 200
    # A start after the end changes nothing and plays nothing again.
    n = len(s.calls())
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    assert len(s.calls()) == n


@pytest.mark.parametrize("why", ["tables", "exploiter"])
def test_f_does_not_pass_and_no_leaf_is_built(tmp_path, why):
    s = Final(str(tmp_path))
    env = dict(FLAT) if why == "tables" else dict(PASS, FAKE_LBR6=f"{F[:-4]}:fcpa6=60")
    r = s.run(**env)
    assert r.returncode == 0, r.stderr
    end = end_line(r.stdout)
    assert end["end"] == "read" and end["result"] is None and end["leaf"] is None
    rd = s.read(f"{J.PREFIX}reading-r.json")
    assert rd["outcome"]["base_candidate"] is None
    assert rd["outcome"]["note"] == "reported; the current base stays"
    assert not s.calls("leaf") and not s.calls("leaf-start")
    assert not os.path.exists(os.path.join(s.dir, FJ.LEAF)) and not s.mirrors()


def test_unreplayable_hands_are_reported(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(FAKE_UNREPLAYABLE="1302922:0=2,1302930:6=1", **FLAT)
    assert r.returncode == 0, r.stderr
    end = end_line(r.stdout)
    assert end["unreplayable"] == {"y": 2, "y2": 1}
    assert "unreplayable hands (reported, not dropped)" in r.stderr


# --- the refusals before any hand ---------------------------------------------------------------

@pytest.mark.parametrize("what", ["F", "R"])
def test_a_wrong_sha256_refuses_before_any_hand(tmp_path, what):
    s = Final(str(tmp_path))
    path = os.path.join(s.dir, F if what == "F" else RP)
    with open(path, "w") as fh:                 # the same size, other bytes
        fh.write("route l L8193\n" if what == "F" else "mark 3 X\n")
    r = s.run(**PASS)
    assert r.returncode == 2
    assert "refused" in r.stderr and "sha256" in r.stderr
    assert not s.calls("compare") and not s.calls("lbr6") and not s.calls("arena")
    # Every later start refuses at once, even with the file put right.
    with open(path, "w") as fh:
        fh.write("route l L8192\n" if what == "F" else "mark 3 R\n")
    r = s.run(**PASS)
    assert r.returncode == 2 and not s.calls("compare")


@pytest.mark.parametrize("rec, says", [
    (dict(stop="s4096", rule="m4", result="L4096"), "an M4 stop has no final run"),
    (dict(stop="s16384", rule="doubling", result="L16384"), "not this config's F"),
    (dict(extra_stop="s4096"), "2 of Route L's readings stopped it"),
    (dict(f_sha="c" * 64), "sha256"),
    (dict(f_bytes=99), "bytes"),
])
def test_route_ls_records_are_checked_before_any_hand(tmp_path, rec, says):
    s = Final(str(tmp_path), **rec)
    r = s.run(**PASS)
    assert r.returncode == 2, r.stderr
    assert says in r.stderr
    assert not s.calls("compare") and not s.calls("cargo")


def test_without_route_ls_records_nothing_runs(tmp_path):
    s = Final(str(tmp_path), records=False)
    r = s.run(**PASS)
    assert r.returncode == 2 and "none of Route L's readings" in r.stderr
    assert not s.calls()


def test_l4096_after_d1s_stop_is_its_own_config(tmp_path):
    """D1 stops with the half (L4096): F is the 4,096M stage file, the config for L4096."""
    s = Final(str(tmp_path), agent="L4096", stop="s8192", rule="doubling", result="L4096")
    assert s.f == "route-l-4096000000.bps"
    r = s.run(FAKE_EDGE=f"{s.f[:-4]}>{RP[:-4]}=0.0")
    assert r.returncode == 0, r.stderr
    fin = s.read(FJ.FINAL)
    assert fin["facts"]["f"]["file"] == s.f and fin["facts"]["stop"]["stage"] == "s8192"


def test_which_names_the_config_to_launch(tmp_path, capsys):
    s = Final(str(tmp_path))
    assert FJ.which(s.dir) == 0
    got = json.loads(capsys.readouterr().out)
    assert got["config"] == FJ.config_for("L8192") and got["problems"] == []
    assert got["f"]["file"] == F and got["stop"]["stage"] == "s8192"
    m4 = Final(str(tmp_path / "m4"), agent="L4096", stop="s4096", rule="m4", result="L4096")
    assert FJ.which(m4.dir) == 2
    assert "an M4 stop has no final run" in capsys.readouterr().out


# --- SIGTERM, restarts and new machines ---------------------------------------------------------

def test_sigterm_in_the_reading_then_the_restart(tmp_path):
    s = Final(str(tmp_path))
    p = s.start(FAKE_SLEEP="0.3", **PASS)
    assert wait_for(lambda: len([n for n in os.listdir(s.dir)
                                 if "-r-y" in n and n.endswith(".done.json")]) >= 2)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=120)
    assert p.returncode == 75, err
    assert '"event":"stopped on SIGTERM"' in out
    done = {}
    for n in os.listdir(s.dir):
        if n.endswith(".done.json") and "-r-y" in n:
            c = s.read(n)["command"]
            done[n] = (c[c.index("--tables") + 1], c[c.index("--seed") + 1],
                       c[c.index("--first-hand") + 1])
    assert done
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    # No finished shard is played again (one cut off by the stop is played again from its
    # start: each shard is fixed by its seed and hands).
    played = [tuple(x[3:6]) for x in s.calls("compare")]
    assert all(played.count(k) == 1 for k in done.values()), (done, played)
    assert set(done) <= {n for n in os.listdir(s.dir) if n.endswith(".done.json")}
    assert end_line(r.stdout)["end"] == "leaf"


def test_sigterm_in_the_leaf_build_then_the_restart(tmp_path):
    s = Final(str(tmp_path))
    p = s.start(FAKE_LEAF_SLEEP="0.4", **PASS)
    assert wait_for(lambda: len(s.mirrors()) >= 1)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=120)
    assert p.returncode == 75, err
    first = [int(x[1]) for x in s.calls("leaf")]
    assert 1 <= len(first) < 4
    leaf = s.read(FJ.LEAF)
    assert leaf["attempts"][-1]["stopped"] and "state" not in leaf
    stopped = leaf["attempts"][-1]["seconds"]
    assert stopped > 0                          # a stopped attempt's time is recorded
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    built = [int(x[1]) for x in s.calls("leaf")]
    assert sorted(built) == [0, 1, 2, 3] and len(built) == 4     # no part built twice
    leaf = s.read(FJ.LEAF)
    assert leaf["state"] == "done" and leaf["stopped_attempts"] == 1
    assert leaf["seconds"] == pytest.approx(stopped + leaf["attempts"][-1]["seconds"])
    summary = json.load(open(os.path.join(s.dir, J.SUMMARY)))["leaf"]
    assert summary["stopped_attempts"] == 1 and summary["header_seconds"] is not None


def test_a_new_machine_goes_on_from_the_uploaded_parts(tmp_path):
    s = Final(str(tmp_path))
    p = s.start(FAKE_LEAF_SLEEP="0.4", **PASS)
    assert wait_for(lambda: len(s.mirrors()) >= 2)
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=120)
    assert p.returncode == 75
    have = s.mirrors()
    s.new_machine()
    assert s.mirrors() == have and not os.path.exists(os.path.join(s.dir, FJ.LEAF_WORK))
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    built = [int(x[1]) for x in s.calls("leaf")]
    assert sorted(built) == [0, 1, 2, 3] and len(built) == 4
    a = s.read(FJ.LEAF)["attempts"][-1]
    assert a["parts_linked_back"] == len(have) and a["resumed"]
    # No shard of the reading is played again on the new machine.
    played = [tuple(x[1:]) for x in s.calls("compare")]
    assert len(played) == len(set(played)) == 2 * 2 * 2


def test_a_new_machine_after_the_table_takes_the_kept_table(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    sha = s.read(FJ.LEAF)["sha256"]
    s.new_machine()
    n = len(s.calls())
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    assert len(s.calls()) == n                  # nothing built or played again
    table = os.path.join(s.dir, F + ".leaf")
    assert J.sha256_of(table) == sha
    assert os.path.samefile(table, os.path.join(s.dir, "bp2-kept-" + F + ".leaf"))


def test_a_new_machine_without_the_uploaded_table_writes_it_from_the_parts(tmp_path):
    """The table recorded, its upload cut off (a preemption, the cap): a new machine has the
    record and every part but no table. The build only puts the parts together again, and the
    table is the recorded one, byte for byte."""
    s = Final(str(tmp_path))
    r = s.run(FAKE_LEAF_SLEEP="0.3", **PASS)    # a part's time, so that each is linked into D
    assert r.returncode == 0, r.stderr
    sha = s.read(FJ.LEAF)["sha256"]
    s.new_machine()
    kept = os.path.join(s.dir, FJ.KEPT + F + ".leaf")
    os.remove(kept)                             # its upload had not ended
    assert len(s.mirrors()) == 4
    n = len(s.calls("leaf"))
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    assert len(s.calls("leaf")) == n            # no part built again
    leaf = s.read(FJ.LEAF)
    assert leaf["state"] == "done" and leaf["sha256"] == sha and "replaced_sha256" not in leaf
    a = leaf["attempts"][-1]
    assert a["resumed"] and a["parts_linked_back"] == 4 and a["removed_unrecorded"] == []
    assert os.path.samefile(os.path.join(s.dir, F + ".leaf"), kept)


def test_a_rebuilt_table_with_another_sha256_is_not_kept_and_refuses(tmp_path):
    """A table built again from the parts must be the recorded one, byte for byte: one whose
    sha256 differs (a defect: the parts or F changed) is not kept or uploaded; the job logs a
    WARNING with both sha256s, records them, writes the summary and refuses (exit 2), and so
    does every later start: Kevin decides."""
    s = Final(str(tmp_path))
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    rec = s.read(FJ.LEAF)
    real = rec["sha256"]
    rec["sha256"] = "0" * 64                    # as if the first build had written another table
    with open(os.path.join(s.dir, FJ.LEAF), "w") as f:
        json.dump(rec, f)
    s.new_machine()
    kept = os.path.join(s.dir, FJ.KEPT + F + ".leaf")
    os.remove(kept)                             # its upload had not ended
    r = s.run(**PASS)
    assert r.returncode == 2
    assert f"WARNING: leaf: the table built again from the parts has sha256 {real}, not the " \
           f"recorded {'0' * 64}" in r.stderr
    leaf = s.read(FJ.LEAF)
    assert leaf["sha256"] == leaf["replaced_sha256"] == "0" * 64
    assert leaf["rebuilt_sha256"] == real and "not kept" in leaf["refused"]
    assert not os.path.lexists(kept)            # nothing for the big lane to upload
    summary = json.load(open(os.path.join(s.dir, J.SUMMARY)))["leaf"]
    assert summary["rebuilt_sha256"] == real and summary["replaced_sha256"] == "0" * 64
    assert summary["refused"] == leaf["refused"]
    n = len(s.calls("leaf"))
    r = s.run(**PASS)
    assert r.returncode == 2 and "not kept" in r.stderr
    assert len(s.calls("leaf")) == n            # the next start refuses without building


def test_a_table_without_its_record_goes_before_the_next_attempt(tmp_path):
    """An attempt that ended after ``search leaf`` wrote the table and before the job recorded
    it: the next attempt removes that table (and a kept copy) first, since the disk holds the
    parts and one table, not two, and writes it again from the parts."""
    s = Final(str(tmp_path))
    p = s.start(FAKE_LEAF_SLEEP="0.4", **PASS)
    assert wait_for(lambda: len(s.mirrors()) >= 1)
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=120)
    assert p.returncode == 75
    names = [F + ".leaf", FJ.KEPT + F + ".leaf"]
    for name in names:
        with open(os.path.join(s.dir, name), "w") as fh:
            fh.write("an attempt's table with no record\n")
    r = s.run(**PASS)
    assert r.returncode == 0, r.stderr
    assert "no record of it" in r.stderr
    leaf = s.read(FJ.LEAF)
    assert leaf["attempts"][-1]["removed_unrecorded"] == names and leaf["state"] == "done"
    table = os.path.join(s.dir, names[0])
    assert J.sha256_of(table) == leaf["sha256"]
    assert os.path.samefile(table, os.path.join(s.dir, names[1]))


def test_another_config_on_a_running_run_is_refused(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(**FLAT)
    assert r.returncode == 0, r.stderr
    cfg = json.loads(json.dumps(s.cfg))
    cfg["leaf"]["deals"] = 51
    r = s.run(cfg, **FLAT)
    assert r.returncode == 2 and "another config" in r.stderr


# --- checks and failures in the build -----------------------------------------------------------

def test_the_turn_starts_are_checked(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(FAKE_LEAF_STARTS="11", FAKE_LEAF_SLEEP="0.3", **PASS)
    assert r.returncode == 2
    assert "11 turn starts" in r.stderr
    assert len(s.calls("leaf")) <= 1
    assert s.read(FJ.LEAF)["refused"]
    r = s.run(**PASS)                           # every later start refuses at once
    assert r.returncode == 2 and len(s.calls("leaf-start")) == 1


def test_a_build_that_fails_once_goes_on_from_its_parts(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(FAKE_FAIL="leaf:1302957:0=1", **PASS)
    assert r.returncode == 0, r.stderr
    leaf = s.read(FJ.LEAF)
    assert [a["exit"] for a in leaf["attempts"]] == [3, 0] and leaf["failures"] == 1
    assert leaf["state"] == "done"


def test_a_build_that_fails_twice_ends_the_run(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(FAKE_FAIL="leaf:1302957:0=2", **PASS)
    assert r.returncode == 2
    leaf = s.read(FJ.LEAF)
    assert [a["exit"] for a in leaf["attempts"]] == [3, 3] and "failed twice" in leaf["refused"]
    r = s.run(**PASS)                           # every later start refuses at once
    assert r.returncode == 2 and "failed twice" in r.stderr
    assert len(s.read(FJ.LEAF)["attempts"]) == 2


def test_a_shard_that_fails_twice_ends_the_run(tmp_path):
    s = Final(str(tmp_path))
    r = s.run(FAKE_FAIL="compare:1302922:0=2", **PASS)
    assert r.returncode == 2
    assert os.path.exists(os.path.join(s.dir, f"{J.PREFIX}r-y-mixed-000.failed.json"))
    assert not s.calls("leaf-start")


def test_not_enough_disk_refuses_the_build(tmp_path):
    s = Final(str(tmp_path))
    s.cfg["leaf"]["disk_gb"] = 10 ** 9
    r = s.run(**PASS)
    assert r.returncode == 2 and "GB free on the disk" in r.stderr
    assert not s.calls("leaf-start")


def test_the_reader_is_the_frozen_one():
    with open(os.path.join(LAUNCH, "LAUNCH.md"), encoding="utf-8") as f:
        text = f.read()
    sha = J.sha256_of(os.path.join(ROOT, "tools", "s1b_bp2", "read.py"))
    assert sha == "41387150a60154f03e7ebf36a2dc6a70df269106355c097bb86f2b3ee5e0724f"
    assert sha in text
    assert R.rule_final.__name__ == "rule_final"


def test_the_settings_example(tmp_path):
    """cloud-s1b-bp2-final.env.example: it loads, names no project, bucket or account, keeps
    Kevin's $30 cap, deletes on preemption and at the end, ships final.py, brings F's stage file
    for its config's F (and R+ and Route L's records), uploads every name the job keeps and none
    it doesn't, and its disk holds the build's measured peak (the config's leaf.disk_gb) with
    what else the machine holds."""
    import fnmatch
    from tools.cloud import settings
    path = os.path.join(LAUNCH, "cloud-s1b-bp2-final.env.example")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = tmp_path / "cloud.env"
    filled.write_text(text.replace("PROJECT=\n", "PROJECT=test-project\n")
                      .replace("BUCKET=\n", "BUCKET=test-bucket\n")
                      .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}"))
    s = settings.load(str(filled), environ={})
    assert s.problems(for_launch=False) == []
    assert s.BUDGET_USD == 30 and s.MACHINE_TYPE == "c4a-highcpu-64"
    assert values["TERMINATION_ACTION"] == "DELETE" and values["DELETE_WHEN_FINISHED"] == "true"
    assert values["TRAINER_PYTHON_MODULE"] == "tools.s1b_bp2.final"
    assert values["RUN_NAME"] == "s1b-bp2-final"
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB
    cfg_path = values["TRAINER_CONFIG"]
    with open(os.path.join(ROOT, cfg_path), encoding="utf-8") as f:
        cfg = json.load(f)
    assert cfg_path == FJ.config_for(cfg["route_l"]["agent"])
    reuse = [x.split(":", 1) for x in values["REUSE_ARTIFACTS"].split(",")]
    assert reuse == [[cfg["route_l"]["run"], f"{J.PREFIX}stage-*.json"],
                     [cfg["route_l"]["run"], f"{J.PREFIX}reading-*.json"],
                     [cfg["route_l"]["run"], cfg["files"]["F"]["file"]],
                     ["six-lean-1", cfg["files"]["R"]["file"]]]
    patterns = values["ARTIFACT_PATTERNS"].split(",")
    kept = lambda n: any(fnmatch.fnmatch(n, p) for p in patterns)       # noqa: E731
    f = cfg["files"]["F"]["file"]
    for name in (FJ.LEAF, FJ.FINAL, FJ.SEARCH, FJ.SEARCH_BIN, J.SUMMARY,
                 f"{FJ.MIRROR}00472.leafpart", f"{FJ.KEPT}{f}.leaf"):
        assert kept(name), name
    for name in (FJ.LEAF_WORK, f, f + ".leaf"):     # the work folder, F, the table itself
        assert not kept(name), name
    # The disk (GiB): the build's measured peak (leaf.disk_gb, checked free before the build)
    # beside F and what the judged build's machine used with Mark 3, which is R+ (29.1 GB of
    # its 320 GiB at the build: 314,512,465,920 bytes free).
    used = 320 * 2 ** 30 - 314512465920 + 14.66e9
    assert s.DISK_SIZE_GB * 2 ** 30 - used >= cfg["leaf"]["disk_gb"] * 1e9

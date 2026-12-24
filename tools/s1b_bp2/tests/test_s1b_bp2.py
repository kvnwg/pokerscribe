"""Route L's job and A0's (tools/s1b_bp2/job.py) on stand-in commands (fake_tools.py): the
configs as planned; A0 end to end; Route L end to end through section 7's branches (the
calibration stop, M4's stop, the doublings, the last stage, BR6); SIGTERM in training and in a
reading and the restarts; a shard failing once and twice; the refusals (another config, a
changed file, a missing reused shard, wrong sources)."""
import copy
import functools
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import make_config as MC
from tools.s1b_bp2 import read as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_tools.py")
SEEDS = os.path.join(ROOT, "docs", "research", "seeds.json")
L = {s: f"route-l-{s}000000" for s in (2048, 4096, 8192, 16384, 32768)}
RP = "strategy-1024000000"
M4 = "strategy-4096000000"


@functools.lru_cache(maxsize=None)
def planned(what):
    return json.dumps({"route-l": MC.route_l, "a0": MC.a0, "a0r": MC.a0r,
                       "m4r": MC.m4r}[what]())


def plan(what):
    return json.loads(planned(what))


def seeds(name):
    with open(SEEDS) as f:
        reg = {a["name"]: a for a in json.load(f)["allocations"]}
    return reg[name]["seeds"]


# --- the configs as planned ---------------------------------------------------------------------

def test_route_ls_config_is_the_plan():
    cfg = plan("route-l")
    J.check_config(cfg)
    tr = cfg["training"]["trainer"]
    # Mark 3's cloud trainer settings (phase8/trainer.json) with the full dense average, merged
    # limps and no pruning; its seed and stages are Route L's.
    with open(os.path.join(ROOT, "docs", "research", "runs", "phase8", "trainer.json")) as f:
        m3 = json.load(f)
    spec, m3spec = tr["spec"], m3["spec"]
    assert {k: v for k, v in spec.items() if k not in ("limp", "training")} \
        == {k: v for k, v in m3spec.items() if k != "training"}
    assert spec["limp"] == "merged" and spec["menu"] == "six-lean" and spec["stack_bb"] == 100
    t, t3 = spec["training"], m3spec["training"]
    assert {k: v for k, v in t.items() if k not in ("seed", "dense")} \
        == {k: v for k, v in t3.items() if k not in ("seed", "pruning")}
    assert t["seed"] == 1302921 and t["dense"] == {} and "pruning" not in t
    assert tr["every_minutes"] == 45 and tr["strategies"] == {"first": 1024000000, "factor": 2}
    assert tr["stage_prefix"] == "route-l" and "until" not in tr and tr["huge_pages"]
    assert cfg["training"]["calibration"] == {"after_seconds": 1800,
                                              "min_iterations_per_second": 141000,
                                              "max_resident_gb": 110,
                                              "max_checkpoint_seconds": 300}
    st = cfg["stages"]
    assert [(s["label"], s["iterations"], s["rule"]) for s in st] == [
        ("s2048", 2048000000, "m2"), ("s4096", 4096000000, "m4"),
        ("s8192", 8192000000, "doubling"), ("s16384", 16384000000, "doubling"),
        ("s32768", 32768000000, "last")]
    for s in st:
        me = cfg["stage_agents"][s["label"]]
        assert cfg["agents"][me] == f"route-l-{s['iterations']}.bps"
        c = s["conditions"]
        assert c["d"] == {"kind": "compare", "other": me, "base": "R", "hands": 60000,
                          "seed": 1302961, "shard_hands": 600}
        if s["rule"] == "m2":
            assert sorted(c) == ["d"]
            continue
        assert c["f"] == {"kind": "lbr6", "settings": "fcpa6", "against": me, "deals": 20000,
                          "seed": 1302968, "shard_deals": 500}
        assert c["w"] == {"kind": "lbr6", "settings": "wide-t", "against": me, "deals": 6000,
                          "seed": 1302969, "shard_deals": 100}
        if s["rule"] == "m4":
            assert c["x"] == {"kind": "compare", "other": me, "base": "M4096", "hands": 120000,
                              "seed": 1302961, "shard_hands": 600}
            # The rows against R+ are A0's, the same conditions as A0 played them.
            a0 = plan("a0")["conditions"]
            for k in ("fr", "wr"):
                assert c[k]["reuse"] == {"label": "r", "cond": k}
                assert {x: v for x, v in c[k].items() if x != "reuse"} == a0[k]
            assert sorted(c) == ["d", "f", "fr", "w", "wr", "x"]
        else:
            assert sorted(c) == ["d", "f", "w"]
    assert cfg["files"]["R"] == {"file": "strategy-1024000000.bps", "bytes": 5881958696,
                                 "sha256": "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f4"
                                           "83fdb75817445"}
    assert cfg["files"]["M4096"] == {"file": "strategy-4096000000.bps", "bytes": 5881958700,
                                     "sha256": None}
    r = cfg["rules"]
    assert r == {"te": {"fcpa6": 10.0, "wide-t": 20.0}, "z": 2.5, "z95": 1.96,
                 "no_worse": -2.0, "ratio": 0.53, "per_dollar": 0.025,
                 "per_dollar_waived": False,
                 "next_cost": {"s4096": 13.0, "s8192": 24.8, "s16384": 48.6},
                 "x4_gain": {"z": 0.0, "above": 0.0}}     # x4 > 0: Kevin, 15 Dec (S3)
    assert cfg["br6"] == {"iterations": [1380000000, 596000000, 761000000, 1446000000,
                                         1411000000, 1378000000],
                          "hands": 1000000, "train_seed": 1302979, "value_seed": 1302980}
    assert MC.route_l(True)["rules"]["per_dollar_waived"] is True
    # The $100 cap's config (PLAN.md section 4): 16,384M is the last stage and always stops;
    # D3's cost is then nobody's next cost.
    c100 = MC.route_l(last=16384)
    assert [(s["label"], s["rule"]) for s in c100["stages"]] == [
        ("s2048", "m2"), ("s4096", "m4"), ("s8192", "doubling"), ("s16384", "last")]
    assert [s["conditions"] for s in c100["stages"]] == [s["conditions"] for s in st[:4]]
    assert c100["rules"]["next_cost"] == {"s4096": 13.0, "s8192": 24.8}
    assert sorted(c100["stage_agents"].values()) == ["L16384", "L2048", "L4096", "L8192"]
    J.check_config(c100)
    with pytest.raises(SystemExit):
        MC.route_l(last=8192)
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(ROOT, "tools"))
    assert tuple(cfg["tables_run"]) == tuple(simulate.TUNING_TABLES)
    assert not set(cfg["tables_run"]) & set(simulate.HELD_OUT_TABLES)
    # Every seed registered: Route L's own and the A0 seeds its curve reuses on purpose.
    lo, hi = seeds("s1b-blueprint2-route-l")
    assert lo <= t["seed"] <= hi
    lo, hi = seeds("s1b-blueprint2")
    used = {c["seed"] + i for s in st for c in s["conditions"].values()
            for i in range(len(cfg["tables_run"]) if c["kind"] == "compare" else 1)}
    used |= {cfg["br6"]["train_seed"]} | {cfg["br6"]["value_seed"] + k for k in range(6)}
    assert all(lo <= x <= hi for x in used), sorted(used)
    assert cfg["sources"]["python"] == J.python_sources()


def test_a0s_config_is_the_plan():
    cfg = plan("a0")
    J.check_config(cfg)
    c = cfg["conditions"]
    assert cfg["rule"] == "a0" and cfg["candidates"] == ["M4096", "M2048"]
    assert cfg["agents"] == {"R": "strategy-1024000000.bps", "M2048": "strategy-2048000000.bps",
                             "M4096": "strategy-4096000000.bps"}
    assert cfg["files"]["M2048"] == {"file": "strategy-2048000000.bps", "bytes": 5881958696,
                                     "sha256": None}
    assert [(k, x["other"], x["base"], x["seed"], x["hands"]) for k, x in c.items()
            if x["kind"] == "compare"] == [("d4", "M4096", "R", 1302961, 60000),
                                           ("d4r", "M4096", "R", 1302971, 60000),
                                           ("d2", "M2048", "R", 1302961, 60000)]
    assert sorted((x["settings"], x["against"], x["seed"], x["deals"]) for x in c.values()
                  if x["kind"] == "lbr6") == sorted(
        [("fcpa6", a, 1302968, 20000) for a in ("M4096", "M2048", "R")]
        + [("wide-t", a, 1302969, 6000) for a in ("M4096", "M2048", "R")])
    assert sorted((x["agent"], x["field"], x["seed"], x["deals"]) for x in c.values()
                  if x["kind"] == "arena") == [("M2048", "R", 1302970, 3000000),
                                               ("M4096", "R", 1302970, 3000000)]
    lo, hi = seeds("s1b-blueprint2")
    assert all(lo <= x["seed"] + i <= hi for x in c.values()
               for i in range(7 if x["kind"] == "compare" else 1))


def test_the_repeats_config_is_a0s_2048_comparison_on_fresh_decks():
    cfg, a0 = plan("a0r"), plan("a0")
    J.check_config(cfg)
    assert cfg["rule"] == "a0r" and cfg["candidates"] == ["M2048"] and cfg["reference"] == "R"
    assert cfg["conditions"] == {"d2r": dict(a0["conditions"]["d2"], hands=150000, seed=1316441)}
    assert cfg["files"] == {k: a0["files"][k] for k in ("R", "M2048")}
    lo, hi = seeds("s1b-a0-2048-repeat")
    assert lo <= 1316441 and 1316441 + len(cfg["tables_run"]) - 1 <= hi
    assert cfg["sources"]["python"].pop(J.REPEAT_FILE) == J.sha256_of(
        os.path.join(ROOT, J.REPEAT_FILE))
    with pytest.raises(J.Refused):
        J.check_config(cfg)
    for k in ("about", "files", "agents", "candidates", "rule", "conditions"):
        cfg.pop(k), a0.pop(k)
    assert cfg == a0          # the tables, read, rules, slots and memory are A0's


def test_the_4096_config_is_rule_final_at_the_formal_sizes_on_fresh_deals():
    cfg, a0 = plan("m4r"), plan("a0")
    J.check_config(cfg)
    assert cfg["rule"] == "final" and cfg["candidates"] == ["M4096"] and cfg["reference"] == "R"
    c, old = cfg["conditions"], a0["conditions"]
    # A0's conditions on 4,096M, at the sizes of 22 Dec 2026 (CLAUDE.md, ground rules).
    assert c == {"y": dict(old["d4"], hands=150000, seed=1316481),
                 "y2": dict(old["d4r"], hands=150000, seed=1316488),
                 "ff": dict(old["f4"], deals=100000, seed=1316495),
                 "fb": dict(old["fr"], deals=100000, seed=1316495),
                 "wf": dict(old["w4"], deals=22000, seed=1316496),
                 "wb": dict(old["wr"], deals=22000, seed=1316496)}
    used = [x["seed"] + i for k, x in c.items() if k not in ("fb", "wb")
            for i in range(len(cfg["tables_run"]) if x["kind"] == "compare" else 1)]
    lo, hi = seeds("s1b-m4096-fresh")
    assert len(used) == len(set(used)) and all(lo <= x <= hi for x in used)
    assert cfg["files"]["R"] == a0["files"]["R"]
    assert cfg["files"]["M4096"] == dict(a0["files"]["M4096"], sha256=MC.M4096_SHA)
    for k in ("about", "files", "agents", "candidates", "rule", "conditions"):
        cfg.pop(k), a0.pop(k)
    assert cfg == a0          # the tables, read, thresholds, slots and memory are A0's


def test_a0_on_a_machine_of_kevins_own_is_a0s_reading(tmp_path):
    """A0 on the Mac (decision 3): a0.json's reading, conditions, seeds and files, with the
    machine's paths, cargo and cores; the job's config check passes."""
    tables = tmp_path / "k200"
    cfg = MC.a0_local(str(tables), str(tmp_path / "cargo"), 6)
    J.check_config(cfg)
    ref = MC.a0()
    assert cfg["tables"]["dir"] == str(tables) and cfg["tables"]["files"] == ref["tables"]["files"]
    assert cfg["sources"]["engine"]["path"] == os.path.join(ROOT, "engine")
    assert cfg["sources"]["engine"]["digest"] == ref["sources"]["engine"]["digest"]
    assert cfg["sources"]["python"] == ref["sources"]["python"]
    assert cfg["bindings"]["cargo"] == str(tmp_path / "cargo") and cfg["bindings"]["env"] == {}
    assert cfg["bindings"]["library"] == ("libpokerscribe_engine.dylib"
                                          if sys.platform == "darwin"
                                          else "libpokerscribe_engine.so")
    assert MC.a0_local(str(tables), "cargo", 6, library="x.dylib")["bindings"]["library"] \
        == "x.dylib"
    assert cfg["slots"] == 6
    for k in ("about", "tables", "sources", "bindings", "slots", "memory"):
        cfg.pop(k), ref.pop(k)
    assert cfg == ref
    with pytest.raises(SystemExit):
        MC.a0_local(str(tables), "cargo", 0)


LAUNCH = os.path.join(ROOT, "docs", "research", "runs", "s1b", "blueprint2", "route_l")


@pytest.mark.parametrize("name, made", [
    ("a0.json", lambda: MC.a0()),
    ("../a0r/a0r.json", lambda: MC.a0r()),
    ("../m4r/m4r.json", lambda: MC.m4r()),
    ("route-l.json", lambda: MC.route_l()),
    ("route-l-waived.json", lambda: MC.route_l(True)),
    ("route-l-to16384.json", lambda: MC.route_l(last=16384)),
    ("route-l-to16384-waived.json", lambda: MC.route_l(True, 16384)),
])
def test_the_committed_launch_configs_are_make_configs(name, made):
    """The launch brief's configs (route_l/, LAUNCH.md step 0) are make_config's, but for the
    commit and the sources they were written at (LAUNCH.md step 1 checks those on the Mac)."""
    with open(os.path.join(LAUNCH, name), encoding="utf-8") as f:
        got = json.load(f)
    J.check_config(got)
    want = made()
    for k in ("build", "sources"):
        got.pop(k), want.pop(k)
    assert got == want


def test_the_final_readings_config_is_the_plan():
    cfg = MC.final("route-l-16384000000.bps", 14660000000, "a" * 64, "M4096")
    J.check_config(cfg)
    c = cfg["conditions"]
    assert cfg["rule"] == "final" and cfg["reference"] == "M4096" and cfg["candidates"] == ["F"]
    assert (c["y"]["seed"], c["y2"]["seed"], c["ff"]["seed"], c["wf"]["seed"],
            c["af"]["seed"]) == (1302922, 1302929, 1302936, 1302937, 1302938)
    assert c["af"]["deals"] == 3000000 and c["y"]["hands"] == 60000
    lo, hi = seeds("s1b-blueprint2-route-l")
    assert all(lo <= x["seed"] + i <= hi for x in c.values()
               for i in range(7 if x["kind"] == "compare" else 1))
    with pytest.raises(SystemExit):
        MC.final("x.bps", 1, "a" * 64, "M2048")


@pytest.mark.parametrize("change", [
    lambda c: c.update(format="s1b-bp2/0"),
    lambda c: c.update(kind="other"),
    lambda c: c["stages"][1].update(rule="doubling"),
    lambda c: c["stages"][0]["conditions"]["d"].update(shard_hands=7),
    lambda c: c["stages"][0]["conditions"]["d"].update(other="nobody"),
    lambda c: c["stages"][1]["conditions"]["fr"]["reuse"].update(label="s2048"),
    lambda c: c["agents"].update(L4096="route-l-4096.bps"),
    lambda c: c["training"]["trainer"].update(until=1),
    lambda c: c["rules"]["next_cost"].pop("s8192"),
    lambda c: c["br6"]["iterations"].pop(),
    lambda c: c["files"]["R"].update(sha256="x"),
    lambda c: c.update(shard_env={"PATH": "1"}),
    lambda c: c["sources"]["python"].pop("tools/s1b_bp2/read.py"),
    lambda c: c["rules"].update(x4_gain={"z": -1.0, "above": 0.0}),
    lambda c: c["rules"].update(x4_gain={"above": 0.0}),
])
def test_a_malformed_config_is_refused(change):
    cfg = plan("route-l")
    change(cfg)
    with pytest.raises(J.Refused):
        J.check_config(cfg)


# --- a machine of stand-ins --------------------------------------------------------------------

def shrink(cfg):
    """The plan's config at a test's size: two tables, a few hands and deals."""
    cfg["tables_run"] = ["mixed", "stations"]
    sizes = {"compare": (12, 6), "fcpa6": (4, 2), "wide-t": (2, 1), "arena": (4, 2)}
    for st in R.stages(cfg):
        for c in st["conditions"].values():
            if c["kind"] == "compare":
                n, k = sizes["compare"]
                c.update(hands=2 * n if c["hands"] >= 120000 else n, shard_hands=k)
            else:
                n, k = sizes[c["settings"] if c["kind"] == "lbr6" else "arena"]
                c.update(deals=n, shard_deals=k)
    return cfg


class Setup:
    """A machine: the stand-in commands, Mark 3's files and the tables, a small layout."""

    def __init__(self, tmp, what="route-l"):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin, exist_ok=True)
        for name in ("blueprint", "lbr6", "compare.py", "cargo"):
            if not os.path.exists(os.path.join(self.bin, name)):
                os.symlink(FAKE, os.path.join(self.bin, name))
        self.log = os.path.join(tmp, f"calls-{what}.log")
        self.state = os.path.join(tmp, "state")
        os.makedirs(self.state, exist_ok=True)
        self.dir = os.path.join(tmp, "D" if what == "route-l" else "A0")
        os.makedirs(self.dir)
        cfg = shrink(plan(what))
        for key, f in cfg["files"].items():
            p = os.path.join(self.dir, f["file"])
            with open(p, "w") as fh:
                fh.write(f"mark 3 {key}\n")
            f["bytes"] = os.path.getsize(p)
            if f["sha256"] is not None:
                f["sha256"] = J.sha256_of(p)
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
        if what == "route-l":
            cfg["training"]["trainer"]["spec"]["abstraction"] = tdir
            cfg["training"]["calibration"]["after_seconds"] = 0.3
            cfg["br6"].update(iterations=[10, 20, 30, 40, 50, 60], hands=100)
        self.cfg = cfg

    def env(self, **kw):
        env = dict(os.environ, FAKE_LOG=self.log, FAKE_STATE=self.state, FAKE_SD="0.01",
                   FAKE_LBR6_SD="2", FAKE_TRAIN="512000000,250000,90,100,0.02")
        for k in ("FAKE_FAIL", "FAKE_SLEEP", "FAKE_EDGE", "FAKE_LBR6", "FAKE_ILLEGAL",
                  "FAKE_FIRST", "FAKE_SIGTERM_FILE") + J.ENV_KEYS:
            env.pop(k, None)
        env.update({k: str(v) for k, v in kw.items()})
        env["PYTHONPATH"] = ROOT
        return env

    def command(self, cfg=None, cores=4, engine=None):
        path = os.path.join(self.tmp, f"job-{os.path.basename(self.dir)}.json")
        with open(path, "w") as f:
            json.dump(cfg or self.cfg, f)
        return [sys.executable, "-m", "tools.s1b_bp2.job", "--config", path,
                "--checkpoint-dir", self.dir,
                "--engine", engine or os.path.join(self.bin, "blueprint"),
                "--cores", str(cores), "--tick", "0.05"]

    def run(self, cfg=None, cores=4, engine=None, **env):
        return subprocess.run(self.command(cfg, cores, engine), cwd=ROOT, env=self.env(**env),
                              capture_output=True, text=True, timeout=600)

    def start(self, cfg=None, cores=4, engine=None, **env):
        return subprocess.Popen(self.command(cfg, cores, engine), cwd=ROOT,
                                env=self.env(**env), stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)

    def calls(self, kind=None):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            got = [line.split() for line in f]
        return [x for x in got if kind is None or x[0] == kind]

    def summary(self):
        with open(os.path.join(self.dir, J.SUMMARY)) as f:
            return json.load(f)

    def reading(self, label):
        with open(os.path.join(self.dir, f"{J.PREFIX}reading-{label}.json")) as f:
            return json.load(f)


def edges(**kw):
    """FAKE_EDGE from bb/100 figures: d2048=2 means L2048 against R+ at +2 bb/100."""
    out = []
    for k, v in kw.items():
        base = M4 if k.startswith("x") else RP
        out.append(f"{L[int(k[1:])]}>{base}={v / 100}")
    return ",".join(out)


@pytest.fixture
def a0_dir(tmp_path_factory):
    """A0 played once (its folder), for the Route L tests that reuse its rows against R+."""
    tmp = str(tmp_path_factory.mktemp("a0"))
    s = Setup(tmp, "a0")
    r = s.run()
    assert r.returncode == 0, r.stderr
    return s


@pytest.fixture
def setup(tmp_path, a0_dir):
    s = Setup(str(tmp_path))
    for n in os.listdir(a0_dir.dir):
        if n.startswith(J.PREFIX + "r-fr-") or n.startswith(J.PREFIX + "r-wr-"):
            shutil.copy(os.path.join(a0_dir.dir, n), os.path.join(s.dir, n))
    return s


def done_names(folder):
    return sorted(n[len(J.PREFIX):-len(".done.json")] for n in os.listdir(folder)
                  if n.startswith(J.PREFIX) and n.endswith(".done.json"))


# --- A0 -----------------------------------------------------------------------------------------

def test_a0_end_to_end(a0_dir):
    s = a0_dir
    cfg = s.cfg
    names = sorted(n for cond, c in cfg["conditions"].items()
                   for n in R.shard_names(cfg, "r", cond, c))
    assert done_names(s.dir) == names
    assert len(names) == 3 * 4 + 6 * 2 + 2 * 2
    out = s.summary()
    assert out["complete"] and out["outcome"]["end"] == "read" and out["kind"] == "readings"
    rd = s.reading("r")
    assert rd["outcome"]["rule"] == "a0" and set(rd["outcome"]["base"]) == {"candidate", "note"}
    assert rd["unreplayable"] == {"d4": 0, "d4r": 0, "d2": 0}
    # The planned agents, seeds and hands; fcpa6 plays R+'s preflop against every target.
    d = json.load(open(os.path.join(s.dir, J.PREFIX + "r-d4r-stations-001.done.json")))
    tdir = cfg["tables"]["dir"]
    agent = f"blueprint:strategy-4096000000.bps?tables={tdir}&read=never-all-in+near-all-in&map=1"
    i = d["command"].index(agent)
    assert d["command"][i + 1] == "6" and d["command"][d["command"].index("--seed") + 1] \
        == "1302972" and d["command"][d["command"].index("--first-hand") + 1] == "6"
    d = json.load(open(os.path.join(s.dir, J.PREFIX + "r-f2-001.done.json")))
    c = d["command"]
    assert c[c.index("--against") + 1] == "blueprint:strategy-2048000000.bps?read=never-all-in" \
                                          "+near-all-in"
    assert c[c.index("--play") + 1] == "blueprint:strategy-1024000000.bps?read=never-all-in" \
                                       "+near-all-in"
    assert c[c.index("--first-deal") + 1] == "2" and c[c.index("--seed") + 1] == "1302968"
    d = json.load(open(os.path.join(s.dir, J.PREFIX + "r-a4-000.done.json")))
    c = d["command"]
    assert c[c.index("--strategies") + 1] == ("strategy-1024000000.bps?read=never-all-in"
                                              "+near-all-in,strategy-4096000000.bps?read="
                                              "never-all-in+near-all-in")
    # The files' sha256s seen at the first start are kept.
    first = json.load(open(os.path.join(s.dir, J.FILES)))
    assert first["M4096"]["sha256"] == J.sha256_of(os.path.join(s.dir, "strategy-4096000000.bps"))
    # A second start reads nothing again.
    n = len(s.calls())
    r = s.run()
    assert r.returncode == 0, r.stderr
    assert len(s.calls()) == n


def test_the_repeat_end_to_end(tmp_path):
    s = Setup(str(tmp_path), "a0r")
    r = s.run(FAKE_EDGE="strategy-2048000000>strategy-1024000000=0.03")
    assert r.returncode == 0, r.stderr
    assert len(done_names(s.dir)) == 2 * 4 and all(n.startswith("r-d2r-")
                                                   for n in done_names(s.dir))
    out = s.summary()
    assert out["complete"] and out["outcome"]["end"] == "read"
    o = s.reading("r")["outcome"]
    assert o["rule"] == "a0r" and o["base"]["candidate"] == "M2048"
    assert not s.calls("lbr6")


def test_the_4096_reading_end_to_end(tmp_path):
    s = Setup(str(tmp_path), "m4r")
    r = s.run(FAKE_EDGE="strategy-4096000000>strategy-1024000000=0.03")
    assert r.returncode == 0, r.stderr
    assert {n.split("-")[1] for n in done_names(s.dir)} == {"y", "y2", "ff", "fb", "wf", "wb"}
    assert s.summary()["complete"]
    o = s.reading("r")["outcome"]
    assert o["rule"] == "final" and len(o["conditions"]) == 4
    assert o["base_candidate"] == ("M4096" if all(c["holds"] for c in o["conditions"]) else None)
    # LAUNCH.md's last step prints every condition and the outcome.
    path = os.path.join(LAUNCH, "..", "m4r", "prepare.py")
    out = subprocess.run([sys.executable, path, "result", s.dir], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert sum(" (bar " in x for x in out.stdout.splitlines()) == 4
    assert out.stdout.splitlines()[-1].startswith("4,096M ")


@pytest.mark.parametrize("bb100, candidate", [(1.3, "M2048"), (1.25, "M2048"), (1.2, None),
                                              (-1.3, None)])
def test_the_repeats_rule(bb100, candidate):
    from tools.s1b_bp2 import repeat
    cfg = plan("a0r")
    st = repeat.R.stage_of(cfg, "r")
    o = repeat.rule_a0r(cfg, st, {"d2r": {"pooled": {"bb100": bb100, "se": 0.5}}})
    assert o["base"]["candidate"] == candidate
    assert [c["holds"] for c in o["conditions_2048"]] == [candidate is not None]


def test_a_changed_candidate_file_is_refused_at_the_next_start(a0_dir):
    s = a0_dir
    p = os.path.join(s.dir, "strategy-2048000000.bps")
    with open(p, "w") as f:
        f.write("mark 3 M2049\n")            # the same size, another file
    r = s.run()
    assert r.returncode == 2 and "not the file the first start saw" in r.stderr


# --- Route L end to end -----------------------------------------------------------------------

def test_route_l_continues_while_the_rules_hold_then_stops_and_runs_br6(setup):
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=1, d8192=9, d16384=10))
    assert r.returncode == 0, r.stderr
    s = setup.summary()
    assert s["complete"]
    assert s["outcome"] == {"end": "stop", "stage": "s16384", "rule": "doubling",
                            "result": "L16384", "br6": True}
    assert [s["readings"][f"s{k}"]["decision"] for k in (2048, 4096, 8192, 16384)] \
        == ["continue"] * 3 + ["stop"]
    assert sorted(s["readings"]) == sorted(["s2048", "s4096", "s8192", "s16384"])
    m4 = setup.reading("s4096")["outcome"]
    assert m4["x4_reading"] == "ahead" and m4["g0"]["bb100"] == pytest.approx(4, abs=0.5)
    d2 = setup.reading("s16384")["outcome"]
    assert d2["g"]["bb100"] == pytest.approx(1, abs=0.5)
    assert [c["holds"] for c in d2["conditions"]] == [True, True, False]
    # Training a stage at a time, the calibration stop's save and resume in the first segment.
    trains = setup.calls("train")
    assert [x[2] for x in trains if x[3] == "fresh"] == ["2048000000"]
    assert [int(x[2]) for x in trains][-3:] == [4096000000, 8192000000, 16384000000]
    cal = json.load(open(os.path.join(setup.dir, J.CALIBRATION)))
    assert cal["passes"] and cal["iterations_per_second"] == pytest.approx(250000)
    for st in (2048, 4096, 8192, 16384):
        rec = json.load(open(os.path.join(setup.dir, f"{J.PREFIX}stage-s{st}.json")))
        assert rec["file"] == f"route-l-{st}000000.bps"
        assert rec["sha256"] == J.sha256_of(os.path.join(setup.dir, rec["file"]))
    assert not os.path.exists(os.path.join(setup.dir, "route-l-32768000000.bps"))
    # The trainer's own config each segment: the plan's with until.
    t = json.load(open(os.path.join(setup.dir, f"{J.PREFIX}trainer-8192000000.json")))
    assert t == dict(setup.cfg["training"]["trainer"], until=8192000000)
    # BR6 on the result, seat by seat, the plan's seeds and budgets.
    resp = setup.calls("respond")
    assert [(int(x[1]), int(x[2]), int(x[3])) for x in resp] \
        == [(k, 1302979, 10 * (k + 1)) for k in range(6)]
    assert [(int(x[1]), int(x[2])) for x in setup.calls("value")] \
        == [(k, 1302980 + k) for k in range(6)]
    assert s["br6"]["bb_per_100"] == pytest.approx(4.25)
    assert not os.path.exists(os.path.join(setup.dir, "bp2-br6"))
    # No reading of A0's rows again: M4 read them from the reused shards.
    assert not [x for x in setup.calls("lbr6") if x[1] == RP]
    # The doublings' paired readings: L8192's exploiter rows minus L4096's.
    d1 = setup.reading("s8192")["outcome"]
    assert set(d1["de_change"]) == {"fcpa6", "wide-t"}
    # Reported beside them, never a rule: De(s) against R+ on M4's rows (review M6). Deal by
    # deal it is De(s) - De(s/2) plus M4's De, so the means add up.
    for lab, prev in (("s8192", m4["de"]), ("s16384", d1["de_against_reference"])):
        o = setup.reading(lab)["outcome"]
        for k in ("fcpa6", "wide-t"):
            got = o["de_against_reference"][k]
            assert got["deals"] == o["de_change"][k]["deals"]
            assert got["bb100"] == pytest.approx(o["de_change"][k]["bb100"] + prev[k]["bb100"])


def test_a_stage_file_with_other_bytes_is_recorded_again(setup):
    # Review M1: a stage trained again after a lost machine is the same size, not the same bytes.
    ed = edges(d2048=2, d4096=6, x4096=-5)
    assert setup.run(FAKE_EDGE=ed).returncode == 0
    f = os.path.join(setup.dir, "route-l-4096000000.bps")
    rec_name = os.path.join(setup.dir, f"{J.PREFIX}stage-s4096.json")
    old = json.load(open(rec_name))
    with open(f, "r+b") as fh:
        b = fh.read(1)
        fh.seek(0)
        fh.write(bytes([b[0] ^ 1]))
    # The stage not read yet: its record is written again with the new sha256.
    os.remove(os.path.join(setup.dir, f"{J.PREFIX}reading-s4096.json"))
    r = setup.run(FAKE_EDGE=ed)
    assert r.returncode == 0, r.stderr
    rec = json.load(open(rec_name))
    assert rec["sha256"] == J.sha256_of(f) != old["sha256"]
    assert rec["replaced_sha256"] == old["sha256"] and rec["bytes"] == old["bytes"]
    assert setup.summary()["stages"]["s4096"]["sha256"] == rec["sha256"]


def test_m4_stops_when_merged_limps_are_shown_worse_than_mark_3(setup):
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=-5))
    assert r.returncode == 0, r.stderr
    s = setup.summary()
    assert s["outcome"] == {"end": "stop", "stage": "s4096", "rule": "m4", "result": "L4096",
                            "br6": False}
    m4 = setup.reading("s4096")["outcome"]
    assert [c["holds"] for c in m4["conditions"]] == [False, False, True, True, True]
    assert m4["x4_reading"] == "no clear difference"
    assert not setup.calls("respond") and s["br6"] is None
    assert max(int(x[2]) for x in setup.calls("train")) == 4096000000


@pytest.mark.parametrize("x4, go", [(-1, False), (1, True)])
def test_m4_stops_when_merged_limps_dont_gain_over_mark_3(setup, x4, go):
    # Kevin's answer to the review's S3 (15 Dec): x4 > 0 as well as the no-worse form. At -1 the
    # no-worse form holds and this one stops the run (A1 is the alternative, Kevin's).
    assert setup.cfg["rules"]["x4_gain"] == {"z": 0.0, "above": 0.0}
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=x4, d8192=9, d16384=10))
    assert r.returncode == 0, r.stderr
    m4 = setup.reading("s4096")["outcome"]
    assert [c["holds"] for c in m4["conditions"]] == [True, go, True, True, True]
    assert m4["conditions"][1]["name"].startswith("x4 > 0.0 (merged limps ahead")
    assert m4["decision"] == ("continue" if go else "stop")
    if not go:
        assert setup.summary()["outcome"] == {"end": "stop", "stage": "s4096", "rule": "m4",
                                              "result": "L4096", "br6": False}
    # Without it (None), M4 is the plan's three conditions.
    cfg = copy.deepcopy(setup.cfg)
    cfg["rules"]["x4_gain"] = None
    J.check_config(cfg)


def test_m4_stops_when_an_exploiter_wins_more(setup):
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=1),
                  FAKE_LBR6=f"{L[4096]}:wide-t=40")
    assert r.returncode == 0, r.stderr
    m4 = setup.reading("s4096")["outcome"]
    assert [c["holds"] for c in m4["conditions"]] == [True, True, True, False, True]
    assert m4["decision"] == "stop" and m4["result"] == "L4096"


def test_an_illegal_action_in_an_exploiters_play_stops_the_reading(setup):
    """The review's S1: the exploiters' reports count illegal actions (LBR6's and its
    opponents'); any above 0 stops the reading and the run (exit 2), with nothing decided."""
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=1), FAKE_ILLEGAL="lbr6:1302969:0=1")
    assert r.returncode == 2
    assert 'the reading: s4096: illegal actions {"w": {"lbr6": 1, "opponents": 0}}' in r.stderr
    assert os.path.exists(os.path.join(setup.dir, f"{J.PREFIX}reading-s2048.json"))
    assert not os.path.exists(os.path.join(setup.dir, f"{J.PREFIX}reading-s4096.json"))


def test_an_illegal_action_in_the_arena_stops_a0(tmp_path):
    s = Setup(str(tmp_path), "a0")
    r = s.run(FAKE_ILLEGAL="arena:1302970:0=2")
    assert r.returncode == 2 and "illegal actions" in r.stderr
    assert not os.path.exists(os.path.join(s.dir, f"{J.PREFIX}reading-r.json"))


def test_the_readings_carry_the_illegal_action_counts(a0_dir):
    found = []

    def walk(x):
        if isinstance(x, dict):
            if "illegal" in x and x.get("kind") in ("lbr6", "arena"):
                found.append((x["kind"], x["illegal"]))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(a0_dir.reading("r"))
    kinds = {k for k, _ in found}
    assert kinds == {"lbr6", "arena"}
    assert all(v == {"lbr6": 0, "opponents": 0} for k, v in found if k == "lbr6")
    assert all(v and not any(v.values()) for k, v in found if k == "arena")


def test_the_last_stage_always_stops_and_the_waiver_keeps_only_g_above_0(setup):
    cfg = copy.deepcopy(setup.cfg)
    cfg["rules"]["per_dollar_waived"] = True
    r = setup.run(cfg, FAKE_EDGE=edges(d2048=2, d4096=3, x4096=1, d8192=3.5, d16384=4,
                                       d32768=3))
    assert r.returncode == 0, r.stderr
    s = setup.summary()
    assert [s["readings"][f"s{k}"]["decision"] for k in (2048, 4096, 8192, 16384, 32768)] \
        == ["continue"] * 4 + ["stop"]
    last = setup.reading("s32768")["outcome"]
    assert last["rule"] == "last" and last["result"] == "L16384"     # g < 0: s/2
    assert s["outcome"]["result"] == "L16384" and s["outcome"]["br6"]
    assert len(setup.calls("respond")) == 6


def test_the_calibrations_speed_leaves_out_the_first_short_session(setup):
    # Review M2: the trainer's first session (1M, ended by a checkpoint) reads slow.
    r = setup.run(FAKE_EDGE=edges(d2048=2, d4096=6, x4096=-5), FAKE_FIRST="1000000,17500")
    assert r.returncode == 0, r.stderr
    cal = json.load(open(os.path.join(setup.dir, J.CALIBRATION)))
    assert cal["sessions_left_out"] == 1
    assert cal["iterations_per_second"] == pytest.approx(250000)
    assert cal["lines"][0]["iterations_per_second"] == 17500


def test_the_calibration_stop(setup):
    r = setup.run(FAKE_TRAIN="512000000,120000,90,100,0.05")
    assert r.returncode == 0, r.stderr
    s = setup.summary()
    assert s["outcome"]["end"] == "calibration" and s["complete"]
    cal = s["calibration"]
    assert not cal["passes"] and not cal["checks"]["speed"]["passes"]
    assert cal["checks"]["resident"]["passes"] and cal["checks"]["checkpoint"]["passes"]
    assert not setup.calls("compare") and not s["readings"]
    r = setup.run(FAKE_TRAIN="512000000,250000,120,100,0.05")
    assert r.returncode == 0                  # the record stands: nothing runs again
    assert setup.summary()["outcome"]["end"] == "calibration"


@pytest.mark.parametrize("train,check", [("512000000,250000,120,100,0.05", "resident"),
                                         ("512000000,250000,90,400,0.05", "checkpoint")])
def test_the_calibration_stop_on_memory_or_checkpoint_time(setup, train, check):
    r = setup.run(FAKE_TRAIN=train)
    assert r.returncode == 0, r.stderr
    cal = setup.summary()["calibration"]
    assert not cal["passes"] and not cal["checks"][check]["passes"]


# --- stops and restarts -----------------------------------------------------------------------

def wait(cond, timeout=60.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        got = cond()
        if got:
            return got
        time.sleep(0.05)
    raise AssertionError("timed out")


def test_sigterm_in_training_saves_and_the_restart_resumes(setup):
    pidfile = os.path.join(setup.tmp, "trainer.pid")
    ed = edges(d2048=2, d4096=6, x4096=-5)
    proc = setup.start(FAKE_EDGE=ed, FAKE_SIGTERM_FILE=pidfile,
                       FAKE_TRAIN="256000000,250000,90,100,0.2")
    # Past the calibration (its own SIGTERM and resume), then stopped while training.
    wait(lambda: os.path.exists(os.path.join(setup.dir, J.CALIBRATION)))
    wait(lambda: len(setup.calls("train")) >= 2)
    time.sleep(0.3)
    proc.send_signal(signal.SIGTERM)
    out, err = proc.communicate(timeout=60)
    assert proc.returncode == 75, err
    lines = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
    saved = [x for x in lines if x.get("event") == "saved on SIGTERM"]
    assert len(saved) == 2 and "during" not in saved[-1]      # the calibration's, then this
    at = saved[-1]["iterations"]
    r = setup.run(FAKE_EDGE=ed)
    assert r.returncode == 0, r.stderr
    resumed = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
    assert [x for x in resumed if x.get("event") == "resumed"][0]["iterations"] == at
    assert setup.summary()["outcome"]["stage"] == "s4096"


def test_sigterm_in_a_reading_and_the_restart_plays_only_what_is_left(setup):
    ed = edges(d2048=2, d4096=6, x4096=-5)
    # One core: the stage's four shards play one after another, so the reading still has about
    # 1.5 s to go when the first is done and the SIGTERM below lands in it. (On four cores they
    # end together, and a busy machine could send it after the reading, into the next training.)
    proc = setup.start(cores=1, FAKE_EDGE=ed, FAKE_SLEEP="0.5")
    wait(lambda: any(n.startswith("s2048-d-") for n in done_names(setup.dir)))
    proc.send_signal(signal.SIGTERM)
    out, err = proc.communicate(timeout=60)
    assert proc.returncode == 75, err
    lines = [json.loads(x) for x in out.splitlines() if x.startswith("{")]
    assert {"event": "saved on SIGTERM", "iterations": 2048000000,
            "during": "the readings"} in lines
    before = set(done_names(setup.dir))
    n_compare = len(setup.calls("compare"))
    r = setup.run(FAKE_EDGE=ed)
    assert r.returncode == 0, r.stderr
    s2048 = [n for n in done_names(setup.dir) if n.startswith("s2048-")]
    assert len(s2048) == 2 * 2
    again = [x for x in setup.calls("compare")[n_compare:] if x[1] == L[2048]]
    assert len(again) == len(s2048) - len(before & set(s2048))
    # Training went on from the stage's checkpoint, never from scratch again.
    assert [x[3] for x in setup.calls("train")].count("fresh") == 1


def test_a_new_machine_without_the_engine_source_goes_on_with_the_kept_builds(setup):
    """tools/cloud builds the engine once a run: a machine after the first downloads that
    build and has neither the engine source nor cargo. It goes on with the builds kept in D, as
    long as its engine is the one an earlier start saw beside the checked source."""
    ed = edges(d2048=2, d4096=6, x4096=-5)
    proc = setup.start(FAKE_EDGE=ed, FAKE_SLEEP="0.3")
    wait(lambda: any(n.startswith("s2048-d-") for n in done_names(setup.dir)))
    proc.send_signal(signal.SIGTERM)
    out, err = proc.communicate(timeout=60)
    assert proc.returncode == 75, err
    assert sorted(x[1] for x in setup.calls("cargo")) == ["bindings", "lbr6"]
    kept = json.load(open(os.path.join(setup.dir, J.ENGINE)))
    assert kept["digest"] == setup.cfg["sources"]["engine"]["digest"]
    assert kept["engine_sha256"] == [J.sha256_of(os.path.join(setup.bin, "blueprint"))]
    shutil.rmtree(setup.cfg["sources"]["engine"]["path"])
    # Another engine on such a machine is refused before anything runs, and stays refused.
    other = os.path.join(setup.tmp, "other-bin")
    os.makedirs(other)
    with open(FAKE) as f, open(os.path.join(other, "blueprint"), "w") as g:
        g.write(f.read() + "\n# another build\n")
    os.chmod(os.path.join(other, "blueprint"), 0o755)
    n_train = len(setup.calls("train"))
    r = setup.run(engine=os.path.join(other, "blueprint"), FAKE_EDGE=ed)
    assert r.returncode == 2 and "not one built from the source" in r.stderr, r.stderr
    assert len(setup.calls("train")) == n_train
    os.remove(os.path.join(setup.dir, J.SOURCES))     # (the refusal is sticky; undo it here)
    r = setup.run(FAKE_EDGE=ed)
    assert r.returncode == 0, r.stderr
    assert len(setup.calls("cargo")) == 2            # the kept builds, nothing built again
    assert setup.summary()["outcome"]["stage"] == "s4096"
    src = json.load(open(os.path.join(setup.dir, J.SOURCES)))
    assert src["engine"] is None and src["bad"] == []


def test_a_first_start_needs_the_engine_source(setup):
    shutil.rmtree(setup.cfg["sources"]["engine"]["path"])
    r = setup.run()
    assert r.returncode == 2 and "no earlier start of this run checked it" in r.stderr
    assert not setup.calls("train") and not setup.calls("cargo")


def test_a_shard_that_fails_once_runs_again_and_twice_ends_the_run(setup):
    ed = edges(d2048=2, d4096=6, x4096=-5)
    r = setup.run(FAKE_EDGE=ed, FAKE_FAIL="compare:1302962:6=1")
    assert r.returncode == 0, r.stderr
    d = json.load(open(os.path.join(setup.dir, J.PREFIX + "s2048-d-stations-001.done.json")))
    assert d["attempt"] == 2
    tmp2 = os.path.join(setup.tmp, "two")
    os.makedirs(tmp2)
    s2 = Setup(tmp2)
    for n in os.listdir(setup.dir):
        if n.startswith(J.PREFIX + "r-"):
            shutil.copy(os.path.join(setup.dir, n), os.path.join(s2.dir, n))
    r = s2.run(FAKE_EDGE=ed, FAKE_FAIL="lbr6:1302969:1=2")
    assert r.returncode == 2
    f = json.load(open(os.path.join(s2.dir, J.PREFIX + "s4096-w-001.failed.json")))
    assert f["attempts"] == 2
    assert not os.path.exists(os.path.join(s2.dir, J.PREFIX + "reading-s4096.json"))
    r = s2.run(FAKE_EDGE=ed)
    assert r.returncode == 2 and "failed twice" in r.stderr


def test_a_missing_reused_shard_is_refused_before_training(tmp_path):
    s = Setup(str(tmp_path))
    r = s.run()
    assert r.returncode == 2 and "the reused shard r-fr-000" in r.stderr
    assert not s.calls("train")


@pytest.mark.parametrize("what", ["mark3", "table", "engine", "python"])
def test_wrong_sources_or_files_are_refused(setup, what):
    cfg = copy.deepcopy(setup.cfg)
    if what == "mark3":
        with open(os.path.join(setup.dir, "strategy-1024000000.bps"), "a") as f:
            f.write("x")
    elif what == "table":
        cfg["tables"]["files"]["river.abs"]["sha256"] = "0" * 64
    elif what == "engine":
        cfg["sources"]["engine"]["digest"] = "0" * 64
    else:
        cfg["sources"]["python"]["tools/compare.py"] = "0" * 64
    r = setup.run(cfg)
    assert r.returncode == 2, r.stderr
    assert not setup.calls("train")
    # The refusal is recorded: every later start refuses at once, even with the right config.
    r = setup.run(cfg)
    assert r.returncode == 2


def test_another_config_on_the_run_is_refused(setup):
    ed = edges(d2048=2, d4096=6, x4096=-5)
    assert setup.run(FAKE_EDGE=ed).returncode == 0
    cfg = copy.deepcopy(setup.cfg)
    cfg["rules"]["per_dollar_waived"] = True
    r = setup.run(cfg)
    assert r.returncode == 2 and "another config" in r.stderr


def test_the_reader_agrees_with_the_jobs_record(setup):
    """A download read again with the reader's own command gives the job's readings."""
    ed = edges(d2048=2, d4096=6, x4096=-5)
    assert setup.run(FAKE_EDGE=ed).returncode == 0
    path = os.path.join(setup.tmp, "job-D.json")
    r = subprocess.run([sys.executable, "-m", "tools.s1b_bp2.read", "--config", path,
                        "--results", setup.dir], cwd=ROOT, capture_output=True, text=True,
                       env=setup.env())
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)["stages"]
    assert sorted(got) == ["s2048", "s4096"]
    for label, rd in got.items():
        assert json.loads(json.dumps(rd, default=str)) == setup.reading(label)

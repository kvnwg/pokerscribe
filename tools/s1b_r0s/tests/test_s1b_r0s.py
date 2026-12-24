"""The (b) full-scale job (tools/s1b_r0s/job.py) on stand-in commands (fake_tools.py): the pilot's
config as planned; a run end to end; the order; SIGTERM and the restart (the leaf from its
parts, the shards left); a shard failing once and twice; Mark 3 or the disk refused; the memory
gate; the memory sampler."""
import copy
import json
import os
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_r0s import job as J
from tools.s1b_r0s import read as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_tools.py")
PILOT = os.path.join(ROOT, "docs", "research", "runs", "s1b", "r0_search", "pilot.json")
# The pilot machine's record of the sources it checked (pilot_results/sha256.txt, taken on the
# Mac when the results were downloaded).
PILOT_SOURCES_SHA256 = "f158c54885258f1240732360c78cbfa754051e7c8a11e3b894805c6878776ff9"
# The judged runs' record of the sources they checked (judged_results/sha256.txt, taken on the
# Mac when the results were downloaded): the build run's and the play run's are the same file.
JUDGED_SOURCES_SHA256 = "1ede44f6c17a116cde3fe3fafb80e1d0e54279c8729ce6c784cd2105fc839349"


def load(path=PILOT):
    with open(path) as f:
        return json.load(f)


# --- the config as planned ---

def test_the_pilot_config_is_the_plan():
    cfg = load()
    J.check_config(cfg)
    assert cfg["phase"] == "pilot"
    f, t = "strategy-1024000000.bps", "/opt/pscloud/bundle/files/k200"
    read = "never-all-in+near-all-in"
    s = (f"search6:{f}?tables={t}&read={read}&iters=400/300/1000&min=32&multi=average"
         f"&miters=6976/33984/4096&mmin=4096&leaf={f}.leaf&map=1")
    assert cfg["agents"] == {"R": f"blueprint:{f}?tables={t}&read={read}&map=1",
                             "RL": f"blueprint:{f}?read={read}", "S": s,
                             "S_pf": s + "&preflop=two"}
    # The lab's S (PREREG_N.md) with Mark 3 and the k200 tables in lab_n's place.
    lab = json.load(open(os.path.join(ROOT, "docs", "research", "runs", "s1b", "b_lab", "cloud",
                                      "job-4.json")))["agents"]["S"]
    assert s.replace(f"?tables={t}&", "?").replace(f, "lab_n.bps") == lab
    # Mark 3 as r0_minus_p.json names it.
    r0p = load(os.path.join(ROOT, "docs", "research", "runs", "roadmap", "r0_minus_p.json"))
    assert cfg["mark3"] == {"file": r0p["base"]["file"], "bytes": r0p["base"]["bytes"],
                            "sha256": r0p["base"]["sha256"]}
    assert cfg["leaf"] == {"deals": 250000, "lanes": 16, "seed": 1301821, "disk_gb": 250}
    assert cfg["pfleaf"] == {"deals": 20000, "seed": 1301822, "disk_gb": 4}
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(ROOT, "tools"))
    tr = cfg["tables_run"]
    assert tuple(tr["names"]) == tuple(simulate.TUNING_TABLES)
    assert not set(tr["names"]) & set(simulate.HELD_OUT_TABLES)
    assert tr["seeds"] == {tb: 1301823 + i for i, tb in enumerate(simulate.TUNING_TABLES)}
    assert tr["hands"] == 1200 and sorted(tr["order"]) == sorted(tr["names"])
    assert [(c["name"], c["other"], c["base"], c["shard_hands"]) for c in cfg["comparisons"]] \
        == [("b", "R", "B0", 600), ("t", "S", "R", 120), ("p", "S_pf", "R", 120)]
    assert cfg["speed"]["seed"] == 1301830 and cfg["speed"]["deals"] == 12
    assert len(J.shard_names(cfg)) == 7 * (2 + 10 + 10) + 1
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as fh:
        reg = {a["name"]: a for a in json.load(fh)["allocations"]}
    lo, hi = reg["s1b0-r0-search"]["seeds"]
    seeds = [cfg["leaf"]["seed"], cfg["pfleaf"]["seed"], cfg["speed"]["seed"]] \
        + list(tr["seeds"].values())
    assert all(lo <= x <= hi for x in seeds) and len(set(seeds)) == len(seeds)
    # The pilot has run (launch commit 0cd5baa8, 9 Dec 2026), so pilot.json is the record of
    # what ran and its sources are never edited to match a later checkout. They are checked
    # against the machine's own record, s1b-r0s-sources.json: the job wrote it after finding
    # the engine tree and the comparison's Python files equal to pilot.json's digests (it
    # refuses to start otherwise). That record is pinned by the sha256 taken on Kevin's Mac at
    # the download, so neither file can be edited to match the other.
    rec = os.path.join(os.path.dirname(PILOT), "pilot_results", "results",
                       J.PREFIX + "sources.json")
    assert J.sha256_of(rec) == PILOT_SOURCES_SHA256
    with open(rec) as fh:
        ran = json.load(fh)
    assert ran["bad"] == []
    assert ran["engine"] == {k: cfg["sources"]["engine"][k] for k in ("digest", "files")}
    assert ran["python"] == cfg["sources"]["python"]
    assert ran["mark3"] == {"bytes": cfg["mark3"]["bytes"], "sha256": cfg["mark3"]["sha256"]}


def judged(name="judged.json"):
    return load(os.path.join(os.path.dirname(PILOT), name))


def clear_answer_n(deck_sd_h: float, tables: int, q: float = 0.99) -> int:
    """Amendment 2's size: the smallest multiple of 600 (from 3,000) with a clear reading at
    probability q or more if f = 1.0 (H = R0-P's -18.3 plus the lab's 13.44)."""
    n = 3000
    while 1 - R.odds(R.R0P + R.LAB_G, R.projected_se(deck_sd_h, n, tables))["can't tell"] < q:
        n += 600
    return n


def test_the_judged_config_is_the_plan():
    """judged.json is the pilot's config with PLAN.md's judged values: only the listed keys
    differ, the seeds are the judged ones, both builds are kept, the [P] values are the pilot's
    read (pilot_results/read.json), and the sources are the ones the judged runs checked
    (their own record, judged_results/: the runs are done, so judged.json is never edited to
    match a later checkout)."""
    pilot = load()
    cfg = judged()
    J.check_config(cfg)
    assert cfg["phase"] == "judged"
    differ = {k for k in set(pilot) | set(cfg) if pilot.get(k) != cfg.get(k)}
    # The [P] values may also drop p (and S_pf) and set memory.shard_gb.
    assert {"phase", "about", "leaf", "pfleaf", "tables_run", "speed"} <= differ \
        <= {"phase", "about", "build", "sources", "leaf", "pfleaf", "tables_run", "speed",
            "memory", "comparisons", "agents"}
    assert [c["name"] for c in cfg["comparisons"]] in (["b", "t", "p"], ["b", "t"])
    assert cfg["comparisons"][:2] == pilot["comparisons"][:2]
    assert {k: v for k, v in cfg["agents"].items() if k != "S_pf"} \
        == {k: v for k, v in pilot["agents"].items() if k != "S_pf"}
    assert cfg["memory"]["reserve_gb"] == pilot["memory"]["reserve_gb"]
    assert cfg["leaf"] == {"deals": 16000000, "lanes": 16, "seed": 1301831, "disk_gb": 250,
                           "keep": True}
    assert cfg["pfleaf"] == {"deals": 20000, "seed": 1301832, "disk_gb": 4, "keep": True}
    tr = cfg["tables_run"]
    assert {k: v for k, v in tr.items() if k not in ("seed", "seeds", "hands")} \
        == {k: v for k, v in pilot["tables_run"].items() if k not in ("seed", "seeds", "hands")}
    assert tr["seed"] == 1301833 and tr["hands"] % 600 == 0 and tr["hands"] >= 3000
    assert cfg["speed"] == dict(pilot["speed"], deals=300, seed=1301840, condition="r0s-judged")
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as fh:
        reg = {a["name"]: a for a in json.load(fh)["allocations"]}
    lo, hi = reg["s1b0-r0-search"]["seeds"]
    seeds = [cfg["leaf"]["seed"], cfg["pfleaf"]["seed"], cfg["speed"]["seed"]] \
        + list(tr["seeds"].values())
    assert sorted(seeds) == list(range(1301831, 1301841)) and lo <= min(seeds) and max(seeds) < hi - 4
    # The [P] values, as the reader set them from the pilot. N_T by the rule as first written
    # stays the reader's record (7,800); Amendment 2 (PLAN.md, 10 Dec) sizes the judged run for
    # a clear answer instead: the smallest multiple of 600 at which, if f = 1.0, the reading is
    # "closes the gap" or "falls short" with probability at least 0.99, by the reader's own
    # odds and projected SE at the pilot's per-deck sd of H (never its G, H or P).
    with open(os.path.join(os.path.dirname(PILOT), "pilot_results", "read.json")) as fh:
        got = json.load(fh)["pilot"]
    assert got["N_T"] == 7800
    assert tr["hands"] == clear_answer_n(got["deck_sd"]["H"], len(tr["names"])) == 30000
    sg = cfg["memory"]["shard_gb"]
    assert sg["b"] == 2 and all(sg[k] == got["shard_gb"] == 5.0 for k in sg if k != "b")
    assert set(sg) == {c["name"] for c in cfg["comparisons"]} | {"speed"}
    assert got["S alone"]["speed_deals"] == cfg["speed"]["deals"]
    assert cfg["leaf"]["keep"] and cfg["pfleaf"]["keep"]    # route B links the build run's
    # The judged runs have run (#247, 13 Dec 2026), so judged.json is the record of what ran,
    # as pilot.json is the pilot's (#234). Its sources are checked against the machines' own
    # record, s1b-r0s-sources.json: the job wrote it after finding the engine tree and the
    # comparison's Python files equal to judged.json's digests (it refuses to start
    # otherwise). The build run's and the play run's records are one file (the same sha256 in
    # sha256.txt), pinned by the sha256 taken on Kevin's Mac at the download, so neither file
    # can be edited to match the other.
    res = os.path.join(os.path.dirname(PILOT), "judged_results")
    with open(os.path.join(res, "sha256.txt")) as fh:
        sums = dict(reversed(line.split()) for line in fh if line.strip())
    for run in ("build", "results"):
        assert sums["s1b-r0s-judged/" + run + "/" + J.PREFIX + "sources.json"] \
            == JUDGED_SOURCES_SHA256
    rec = os.path.join(res, "build", J.PREFIX + "sources.json")
    assert J.sha256_of(rec) == JUDGED_SOURCES_SHA256
    with open(rec) as fh:
        ran = json.load(fh)
    assert ran["bad"] == []
    assert ran["engine"] == {k: cfg["sources"]["engine"][k] for k in ("digest", "files")}
    assert ran["python"] == cfg["sources"]["python"]
    assert ran["mark3"] == {"bytes": cfg["mark3"]["bytes"], "sha256": cfg["mark3"]["sha256"]}
    assert {k: v["bytes"] for k, v in ran["tables"].items()} == cfg["tables"]["bytes"]


def test_the_build_run_is_the_judged_config_without_play():
    """Route B's build run (judged-build.json) is judged.json without the comparisons, the speed
    run and their memory: the same builds, seeds, sources and commit, nothing played."""
    cfg, build = judged(), judged("judged-build.json")
    J.check_config(build)
    assert J.shard_names(build) == []
    same = {k: v for k, v in cfg.items() if k not in ("about", "comparisons", "speed", "memory")}
    assert {k: v for k, v in build.items() if k not in ("about", "comparisons", "memory")} == same
    assert build["comparisons"] == [] and "speed" not in build
    assert build["memory"] == dict(cfg["memory"], shard_gb={})


@pytest.mark.parametrize("change", [
    lambda c: c.update(format="s1b-r0s/0"),
    lambda c: c.update(phase="screen"),
    lambda c: c["agents"].update(R=c["agents"]["R"].replace("+near-all-in", "")),
    lambda c: c["agents"].update(S=c["agents"]["S"].replace("iters=400", "iters=300")),
    lambda c: c["agents"].update(S_pf=c["agents"]["S"]),
    lambda c: c["agents"].update(RL=c["agents"]["R"]),
    lambda c: c.pop("pfleaf"),
    lambda c: c["leaf"].update(lanes=7),
    lambda c: c["leaf"].update(keep="yes"),
    lambda c: c.update(build="TO BE SET"),
    lambda c: c["memory"]["shard_gb"].update(q=4),
    lambda c: c["memory"]["shard_gb"].update(t=-1),
    lambda c: c["mark3"].update(sha256="0" * 63),
    lambda c: c["tables"]["bytes"].pop("turn.abs"),
    lambda c: c["tables_run"]["seeds"].update(tags=1301825),
    lambda c: c["comparisons"][1].update(shard_hands=100),
    lambda c: c["comparisons"][1].update(base="R2"),
    lambda c: c["comparisons"].append(dict(c["comparisons"][0])),
    lambda c: c.update(shard_env={"OMP_NUM_THREADS": "1"}),
    lambda c: c["sources"]["python"].pop("tools/compare.py"),
])
def test_a_malformed_config_is_refused(change):
    cfg = load()
    change(cfg)
    with pytest.raises((J.Refused, KeyError)):
        J.check_config(cfg)


@pytest.mark.parametrize("name", ["pilot.json", "judged.json"])
def test_the_faulty_searcher_plays_only_the_finished_runs(name):
    """S is faulty in pots of three or more (docs/research/runs/s1b/launch/PLAN.md, line 70): the
    finished runs may be replayed, new play with it is refused, and a build that plays nothing
    isn't."""
    def other_seed(c):
        tr = c["tables_run"]
        tr["seed"] += 1000
        tr["seeds"] = {tb: s + 1000 for tb, s in tr["seeds"].items()}

    def other_file(c):
        c.update(json.loads(json.dumps(c).replace("strategy-1024000000", "strategy-4096000000")))

    J.check_config(judged(name))
    for change in (other_seed, other_file, lambda c: c["tables_run"].update(hands=60000),
                   lambda c: c["speed"].update(seed=5)):
        cfg = judged(name)
        change(cfg)
        with pytest.raises(J.Refused, match="launch/PLAN.md, line 70"):
            J.check_config(cfg)
    other_file(cfg)
    cfg.update(comparisons=[], speed=None)
    cfg["memory"]["shard_gb"] = {}
    J.check_config(cfg)


# --- runs on the stand-in ---

class Setup:
    """A machine: the stand-in commands, Mark 3 and the tables, a small layout."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin)
        for name in ("search", "compare.py", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        self.log = os.path.join(tmp, "calls.log")
        self.state = os.path.join(tmp, "state")
        os.makedirs(self.state)
        cfg = load()
        self.dir = os.path.join(tmp, "D")
        os.makedirs(self.dir)
        mark3 = os.path.join(self.dir, cfg["mark3"]["file"])
        with open(mark3, "w") as f:
            f.write("mark 3")
        cfg["mark3"].update(bytes=os.path.getsize(mark3), sha256=J.sha256_of(mark3))
        tdir = os.path.join(tmp, "k200")
        os.makedirs(tdir)
        for name in J.TABLES:
            with open(os.path.join(tdir, name), "w") as f:
                f.write(name)
            cfg["tables"]["bytes"][name] = os.path.getsize(os.path.join(tdir, name))
        old = cfg["tables"]["dir"]
        cfg["tables"]["dir"] = tdir
        cfg["agents"] = {k: v.replace(old, tdir) for k, v in cfg["agents"].items()}
        src = os.path.join(tmp, "src", "engine")
        os.makedirs(src)
        with open(os.path.join(src, "Cargo.toml"), "w") as f:
            f.write("[workspace]\n")
        cfg["sources"]["engine"] = {"path": src, **J.tree_digest(src)}
        # The machine's comparison files are this checkout's, as its engine tree is the stand-in
        # above: pilot.json pins af87857's, which a later change to tools/compare.py or the
        # simulator no longer matches (the pilot's own pins are checked in
        # test_the_pilot_config_is_the_plan; a changed file is refused in
        # test_a_source_or_the_disk_is_refused).
        cfg["sources"]["python"] = J.python_sources()
        cfg["bindings"].update(cargo=os.path.join(self.bin, "cargo"), env={},
                               library="libfake.py", module="pokerscribe_engine.py")
        cfg["compare"] = os.path.join(self.bin, "compare.py")
        cfg["leaf"]["disk_gb"] = 0.001
        cfg["tables_run"].update(hands=12, names=["mixed", "stations"],
                                 seeds={"mixed": 1301823, "stations": 1301824},
                                 order=["stations", "mixed"])
        for c, n in zip(cfg["comparisons"], (12, 6, 6)):
            c["shard_hands"] = n
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        self.cfg = cfg

    def env(self, **kw):
        env = dict(os.environ, FAKE_LOG=self.log, FAKE_STATE=self.state)
        for k in ("FAKE_FAIL", "FAKE_SLEEP", "FAKE_ENV_LOG") + J.ENV_KEYS:
            env.pop(k, None)
        env.update({k: str(v) for k, v in kw.items()})
        env["PYTHONPATH"] = ROOT
        return env

    def command(self, cfg=None, cores=4):
        path = os.path.join(self.tmp, "job.json")
        with open(path, "w") as f:
            json.dump(cfg or self.cfg, f)
        return [sys.executable, "-m", "tools.s1b_r0s.job", "--config", path,
                "--checkpoint-dir", self.dir, "--engine", os.path.join(self.bin, "search"),
                "--cores", str(cores), "--tick", "0.05"]

    def run(self, cfg=None, cores=4, **env):
        return subprocess.run(self.command(cfg, cores), cwd=ROOT, env=self.env(**env),
                              capture_output=True, text=True, timeout=300)

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as f:
            return [line.split() for line in f]


@pytest.fixture
def setup(tmp_path):
    return Setup(str(tmp_path))


def done_names(folder):
    return sorted(n[len(J.PREFIX):-len(".done.json")] for n in os.listdir(folder)
                  if n.startswith(J.PREFIX) and n.endswith(".done.json"))


def test_a_run_end_to_end(setup):
    r = setup.run(FAKE_ENV_LOG=os.path.join(setup.tmp, "env.log"))
    assert r.returncode == 0, r.stderr
    names = J.shard_names(setup.cfg)
    assert done_names(setup.dir) == sorted(names)
    assert len(names) == 2 * (1 + 2 + 2) + 1
    s = json.load(open(os.path.join(setup.dir, J.SUMMARY)))
    assert s["complete"] and s["shards"] == {"planned": 11, "done": 11, "failed": []}
    assert s["builds"]["leaf"]["state"] == "done" and s["builds"]["pfleaf"]["state"] == "done"
    files = os.path.join(setup.dir, "r0s-files")
    f = setup.cfg["mark3"]["file"]
    assert open(os.path.join(files, f + ".leaf")).read() == "leaf 250000 1301821 16\n"
    assert open(os.path.join(files, f + ".pfleaf")).read() == "pfleaf 20000 1301822 7\n"
    assert not os.path.exists(os.path.join(files, "leaf-parts"))
    # Each shard: compare.py with the bindings first, the planned agents, seeds and hands.
    d = json.load(open(os.path.join(setup.dir, J.PREFIX + "t-stations-01.done.json")))
    a = setup.cfg["agents"]
    i = d["command"].index(a["S"])
    assert d["command"][i:i + 4] == [a["S"], "6", "--base", a["R"]]
    assert d["command"][d["command"].index("--first-hand") + 1] == "6"
    assert d["command"][d["command"].index("--seed") + 1] == "1301824"
    saved = json.load(open(os.path.join(setup.dir, J.PREFIX + "t-stations-01.json")))
    assert saved["tables"]["stations"]["engine"] == "pokerscribe_engine.py"
    # Major faults and the shard's start and end are in its done file and the summary; the
    # mapped files were read once before the shards.
    assert isinstance(d["memory"]["major_faults"], int)
    assert d["started_at"] <= d["ended_at"]
    s = json.load(open(os.path.join(setup.dir, J.SUMMARY)))
    assert s["by_comparison_table"]["t-stations"]["max_major_faults"] >= 0
    assert s["pool"]["first_start"] <= s["pool"]["last_end"]
    assert s["warm"]["files"] == [f, f + ".leaf", f + ".pfleaf"]
    assert s["warm"]["bytes"] == sum(os.path.getsize(os.path.join(files, x))
                                     for x in s["warm"]["files"])
    b = json.load(open(os.path.join(setup.dir, J.PREFIX + "b-mixed-00.done.json")))
    assert "--base" not in b["command"] and a["R"] in b["command"]
    # The speed run: the recorded set, then S timed on it with R as the fallback.
    sp = json.load(open(os.path.join(setup.dir, J.PREFIX + "speed.done.json")))
    assert sp["command"][sp["command"].index("--agent") + 1] == a["S"]
    assert sp["command"][sp["command"].index("--fallback") + 1] == a["RL"]
    assert os.path.exists(os.path.join(setup.dir, J.SPEED_SET))
    # shard_env for the shards and the speed run only, never for the builds.
    env = [line.split() for line in open(os.path.join(setup.tmp, "env.log"))]
    assert {k for k, v in env if v == "1"} == {"compare-b", "compare-t", "compare-p", "record",
                                               "latency"}
    assert {k for k, v in env if v == "-"} == {"leaf", "pfleaf"}
    # The order: the builds, the speed set, then speed, the cheap comparison whole, then each
    # shard index across the others' tables (stations first).
    order = [(c[0], c[1], c[2]) for c in setup.calls()]
    assert [o[0] for o in order[:3]] == ["leaf", "pfleaf", "record"]
    # Nothing written outside the prefix but the files and scratch folders and Mark 3.
    extra = {n for n in os.listdir(setup.dir) if not n.startswith(J.PREFIX)}
    assert extra == {"r0s-files", f}


def test_the_pool_order(setup):
    job = J.Job(setup.cfg, setup.dir, engine="x", config_text="{}", cores=4)
    got = job.order(list(reversed(J.shard_names(setup.cfg))))
    # t whole before p (a stop costs the reported-only arm first), each by shard index.
    assert got == ["speed", "b-stations-00", "b-mixed-00",
                   "t-stations-00", "t-mixed-00", "t-stations-01", "t-mixed-01",
                   "p-stations-00", "p-mixed-00", "p-stations-01", "p-mixed-01"]


def test_a_shard_that_fails_once_runs_again_and_twice_ends_the_run(setup):
    r = setup.run(FAKE_FAIL="compare-t:1301823:6=1")
    assert r.returncode == 0, r.stderr
    assert len([c for c in setup.calls() if c[:3] == ["compare", "1301823", "6"]]) == 2  # t, p
    assert "t-mixed-01: attempt 1 exited with status 3" in r.stderr
    s2 = Setup(os.path.join(setup.tmp, "second"))
    r = s2.run(FAKE_FAIL="compare-t:1301823:6=2")
    assert r.returncode == 2
    assert os.path.exists(os.path.join(s2.dir, J.PREFIX + "t-mixed-01.failed.json"))
    assert len(done_names(s2.dir)) == 10
    # A restart (a preemption) goes on with the shards left, never the failed one, and ends
    # with exit 2 again.
    os.remove(os.path.join(s2.dir, J.PREFIX + "p-stations-01.done.json"))
    before = [c for c in s2.calls() if c[0] == "compare"]
    r = s2.run()
    assert r.returncode == 2 and "failed twice: t-mixed-01" in r.stderr
    new = [c for c in s2.calls() if c[0] == "compare"][len(before):]
    assert [c[1:3] for c in new] == [["1301824", "6"]]
    assert len(done_names(s2.dir)) == 10


def test_sigterm_then_the_restart_goes_on(setup):
    proc = subprocess.Popen(setup.command(cores=2), cwd=ROOT, env=setup.env(FAKE_SLEEP=0.6),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    deadline = time.time() + 60
    while time.time() < deadline and len(done_names(setup.dir)) < 2:
        time.sleep(0.05)
    proc.send_signal(signal.SIGTERM)
    out, err = proc.communicate(timeout=60)
    assert proc.returncode == J.EXIT_STOPPED, err
    first = set(done_names(setup.dir))
    assert 2 <= len(first) < 11
    n = len(setup.calls())
    r = setup.run()
    assert r.returncode == 0, r.stderr
    again = setup.calls()[n:]
    # Neither build again, and only the shards without a done file.
    assert not [c for c in again if c[0] in ("leaf", "pfleaf", "record")]
    assert len([c for c in again if c[0] in ("compare", "latency")]) == 11 - len(first)


def test_the_leaf_goes_on_from_its_parts(setup):
    """A stop in the build leaves its parts; the next start runs the same command on them."""
    os.makedirs(os.path.join(setup.dir, "r0s-files", "leaf-parts"))
    with open(os.path.join(setup.dir, "r0s-files", "leaf-parts", "leaf.ckpt"), "w") as f:
        f.write("parts done")
    r = setup.run()
    assert r.returncode == 0, r.stderr
    rec = json.load(open(os.path.join(setup.dir, J.PREFIX + "leaf.json")))
    assert rec["attempts"][0]["resumed"] is True
    assert '"resumed": true' in open(os.path.join(setup.dir, J.PREFIX + "leaf.err")).read()


def test_a_new_machine_builds_the_leaf_again(setup):
    """The record says done but the file is gone (a new machine): built again, both kept."""
    assert setup.run().returncode == 0
    os.remove(os.path.join(setup.dir, "r0s-files", setup.cfg["mark3"]["file"] + ".leaf"))
    assert setup.run().returncode == 0
    rec = json.load(open(os.path.join(setup.dir, J.PREFIX + "leaf.json")))
    assert len(rec["attempts"]) == 2 and rec["state"] == "done"


def test_keep_links_the_tables_into_d_and_a_new_machine_uses_that_copy(setup):
    """With keep, the tables go to D as s1b-r0s-<file> (the same file, uploaded by tools/cloud);
    a new machine with that copy put back uses it, its sha256 checked; a bad copy is built
    again. Without keep, D gets none."""
    f = setup.cfg["mark3"]["file"]
    files = os.path.join(setup.dir, "r0s-files")
    leaf, kept = os.path.join(files, f + ".leaf"), os.path.join(setup.dir, J.KEPT + f + ".leaf")
    assert not J.KEPT.startswith(J.PREFIX)   # no download of the results fetches them
    setup.cfg["leaf"]["keep"] = True
    assert setup.run().returncode == 0
    assert os.path.samefile(leaf, kept)
    assert not os.path.exists(os.path.join(setup.dir, J.KEPT + f + ".pfleaf"))
    rec = json.load(open(os.path.join(setup.dir, J.PREFIX + "leaf.json")))
    assert rec["kept"] == {"name": J.KEPT + f + ".leaf", "sha256": J.sha256_of(leaf),
                           "bytes": os.path.getsize(leaf)}
    assert json.load(open(os.path.join(setup.dir, J.SUMMARY)))["builds"]["leaf"]["kept"] \
        == rec["kept"]
    builds = lambda: [c for c in setup.calls() if c[0] == "leaf"]  # noqa: E731
    assert len(builds()) == 1

    # A new machine: the files folder is gone, D has the run's copy back.
    shutil.rmtree(files)
    for n in os.listdir(setup.dir):
        if n.endswith(".done.json"):
            os.remove(os.path.join(setup.dir, n))
    assert setup.run().returncode == 0
    assert len(builds()) == 1 and os.path.samefile(leaf, kept)

    # A copy that isn't the one recorded: removed and built again, the new one kept.
    shutil.rmtree(files)
    with open(kept, "w") as fh:
        fh.write("leaf 250000 1301821 99\n")
    assert setup.run().returncode == 0
    assert len(builds()) == 2 and os.path.samefile(leaf, kept)
    rec = json.load(open(os.path.join(setup.dir, J.PREFIX + "leaf.json")))
    assert len(rec["attempts"]) == 2 and rec["kept"]["sha256"] == J.sha256_of(leaf)


def test_a_reused_record_of_another_build_is_refused(setup):
    """Route B: the play run reuses the build run's records; one with other deals or another
    seed than the config's is refused, never linked."""
    assert setup.run().returncode == 0
    os.remove(os.path.join(setup.dir, J.PREFIX + "job.json"))    # another run's folder
    setup.cfg["leaf"]["seed"] += 1
    r = setup.run()
    assert r.returncode == 2 and "another build" in r.stderr


def test_route_b_the_play_run_links_the_build_runs_tables(setup):
    """Route B (PLAN.md): the build run (judged-build.json's shape: no comparisons, no speed
    run, both builds kept) builds the leaf and the pfleaf and plays nothing; the play run, on a
    new machine with only what its REUSE_ARTIFACTS put in D (Mark 3, the two kept tables and
    their records), links them, their sha256 checked, builds nothing and plays every shard."""
    f = setup.cfg["mark3"]["file"]
    setup.cfg["leaf"]["keep"] = setup.cfg["pfleaf"]["keep"] = True
    build = copy.deepcopy(setup.cfg)
    build["comparisons"] = []
    build.pop("speed")
    r = setup.run(build)
    assert r.returncode == 0, r.stderr
    assert done_names(setup.dir) == []
    assert json.load(open(os.path.join(setup.dir, J.SUMMARY)))["complete"] is True
    builds = lambda: [c[0] for c in setup.calls() if c[0] in ("leaf", "pfleaf")]  # noqa: E731
    assert sorted(builds()) == ["leaf", "pfleaf"]

    play = os.path.join(setup.tmp, "D2")
    os.makedirs(play)
    for n in (f, J.KEPT + f + ".leaf", J.KEPT + f + ".pfleaf", J.PREFIX + "leaf.json",
              J.PREFIX + "pfleaf.json"):
        shutil.copy2(os.path.join(setup.dir, n), os.path.join(play, n))
    setup.dir = play
    r = setup.run()
    assert r.returncode == 0, r.stderr
    assert sorted(builds()) == ["leaf", "pfleaf"]       # none built again
    for kind in ("leaf", "pfleaf"):
        assert os.path.samefile(os.path.join(play, "r0s-files", f + "." + kind),
                                os.path.join(play, J.KEPT + f + "." + kind))
    assert done_names(play) == sorted(J.shard_names(setup.cfg))

    # A kept table that isn't the one its record names: removed and built again, never played.
    for n in os.listdir(play):
        if n != f and n not in (J.PREFIX + "leaf.json", J.PREFIX + "pfleaf.json"):
            p = os.path.join(play, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    with open(os.path.join(play, J.KEPT + f + ".leaf"), "w") as fh:
        fh.write("not the build run's tables\n")
    shutil.copy2(os.path.join(setup.tmp, "D", J.KEPT + f + ".pfleaf"),
                 os.path.join(play, J.KEPT + f + ".pfleaf"))
    assert setup.run().returncode == 0
    assert sorted(builds()) == ["leaf", "leaf", "pfleaf"]


@pytest.mark.parametrize("what", ["mark3", "table", "engine", "python", "disk"])
def test_a_source_or_the_disk_is_refused(setup, what):
    cfg = copy.deepcopy(setup.cfg)
    if what == "mark3":
        cfg["mark3"]["sha256"] = "1" * 64
    elif what == "python":
        cfg["sources"]["python"]["tools/compare.py"] = "1" * 64
    elif what == "table":
        cfg["tables"]["bytes"]["river.abs"] += 1
    elif what == "engine":
        with open(os.path.join(cfg["sources"]["engine"]["path"], "new.rs"), "w") as f:
            f.write("fn x() {}\n")
    else:
        cfg["leaf"]["disk_gb"] = 10 ** 6
    r = setup.run(cfg)
    assert r.returncode == 2 and "refused" in r.stderr
    if what == "python":
        assert "tools/compare.py is not" in r.stderr
    assert not [c for c in setup.calls() if c[0] in ("compare", "leaf")] or what == "disk"
    if what != "disk":
        src = json.load(open(os.path.join(setup.dir, J.SOURCES)))
        assert src["bad"]
        r = setup.run(cfg)
        assert r.returncode == 2


def test_another_config_on_the_run_is_refused(setup):
    assert setup.run().returncode == 0
    cfg = copy.deepcopy(setup.cfg)
    cfg["speed"]["deals"] = 11
    r = setup.run(cfg)
    assert r.returncode == 2 and "another config" in r.stderr


def test_the_memory_gate_runs_one_at_a_time_when_memory_is_short(setup, monkeypatch):
    """Below memory.reserve_gb available, a shard starts only when nothing else runs."""
    cfg = copy.deepcopy(setup.cfg)
    cfg["memory"]["reserve_gb"] = 1
    job = J.Job(cfg, setup.dir, engine=os.path.join(setup.bin, "search"), config_text="{}",
                cores=4, tick_seconds=0.02)
    monkeypatch.setattr(J, "mem_available", lambda: 0)
    monkeypatch.setenv("FAKE_LOG", setup.log)
    monkeypatch.setenv("FAKE_SLEEP", "0.2")
    os.makedirs(job.scratch)
    job.files = setup.tmp
    tasks = [job.task(f"x{k}", [os.path.join(setup.bin, "search"), "table-latency", "record",
                                "--agents", "a", "--deals", 1, "--seed", k, "--out",
                                "{work}/s.json"], 1, lambda *a: None, True) for k in range(3)]
    job.pool(tasks)
    spans = sorted((float(c[4]), float(c[5])) for c in setup.calls())
    assert len(spans) == 3
    assert all(spans[i][1] <= spans[i + 1][0] + 0.05 for i in range(2))
    # With memory to spare they overlap.
    monkeypatch.setattr(J, "mem_available", lambda: 10 ** 12)
    os.remove(setup.log)
    job.pool([job.task(f"y{k}", t.cmd, 1, lambda *a: None, True)
              for k, t in enumerate(tasks)])
    spans = sorted((float(c[4]), float(c[5])) for c in setup.calls())
    assert spans[1][0] < spans[0][1]


def test_the_gate_reserves_each_shards_expected_peak(setup, monkeypatch):
    """With 10 GB available, a 1 GB reserve and t's peak at 4 GB, two t shards run at once (the
    first's 4 GB still to grow is reserved), never three; a larger peak seen raises the
    estimate to 1.25 times it, and it never falls."""
    cfg = copy.deepcopy(setup.cfg)
    cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 0.05, "shard_gb": {"t": 4}}
    job = J.Job(cfg, setup.dir, engine=os.path.join(setup.bin, "search"), config_text="{}",
                cores=4, tick_seconds=0.02)
    monkeypatch.setattr(J, "mem_available", lambda: 10 * J.GB)
    monkeypatch.setattr(J, "smaps", lambda pid: None)
    monkeypatch.setenv("FAKE_LOG", setup.log)
    monkeypatch.setenv("FAKE_SLEEP", "0.3")
    os.makedirs(job.scratch)
    job.files = setup.tmp
    names = ["t-mixed-00", "t-mixed-01", "t-stations-00", "t-stations-01"]
    tasks = [job.task(n, [os.path.join(setup.bin, "search"), "table-latency", "record",
                          "--agents", "a", "--deals", 1, "--seed", k, "--out", "{work}/s.json"],
                      1, lambda *a: None, True) for k, n in enumerate(names)]
    assert {t.kind for t in tasks} == {"t"}
    job.pool(tasks)
    spans = [(float(c[4]), float(c[5])) for c in setup.calls()]
    assert len(spans) == 4
    most = max(sum(1 for a, b in spans if a <= x < b) for x, _ in spans)
    assert most == 2
    assert job.expected("t") == 4 * J.GB and job.expected("b") == 0
    job.saw("t", 6 * J.GB)
    assert job.expected("t") == 7.5 * J.GB
    job.saw("t", 1 * J.GB)
    assert job.expected("t") == 7.5 * J.GB


def test_the_sampler_reads_private_memory():
    got = J.smaps(os.getpid())
    if os.path.exists(f"/proc/{os.getpid()}/smaps_rollup"):
        assert got["rss"] > 0 and 0 < got["private"] <= got["rss"] and got["pss"] > 0
    else:
        assert got is None
    assert J.smaps(2 ** 31 - 1) is None

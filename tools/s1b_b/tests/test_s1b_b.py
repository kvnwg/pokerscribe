"""The (b) cloud job (tools/s1b_b/job.py) on stand-in commands (fake_tools.py): the config as
planned; the digest and the source walk; a run end to end; the equivalence stopping the run; a
shard failing once and twice; SIGTERM and the restart; a source refused; a new machine."""
import copy
import hashlib
import io
import json
import os
import shutil
import signal
import subprocess
import sys
import tarfile
import time
import gzip

import pytest

from tools.s1b_b import job as J

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_tools.py")
CONFIG = os.path.join(ROOT, "docs", "research", "runs", "s1b", "b_lab", "cloud", "job.json")
TABLES = ("flop.abs", "turn.abs", "river.abs")


def load_config():
    with open(CONFIG) as f:
        return json.load(f)


# --- the config as planned ---

def test_the_config_is_the_plan():
    cfg = load_config()
    J.check_config(cfg)
    assert cfg["build"] == "4add526c6c7aaaa2c07b5cc8a19e6a1412e26f1d"
    read = "never-all-in+near-all-in"
    assert cfg["read"] == read
    # PREREG_N.md's arms, as the container's driver names them.
    assert cfg["agents"] == {
        "R": f"blueprint:lab_n.bps?read={read}&map=1",
        "RL": f"blueprint:lab_n.bps?read={read}",
        "RT": f"lab_n.bps?read={read}",
        "S": f"search6:lab_n.bps?read={read}&iters=400/300/1000&min=32&multi=average"
             f"&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1"}
    assert cfg["files"]["lab_n.bps"] == {
        "bytes": 320796945,
        "sha256": "f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b"}
    assert cfg["files"]["lab_n.bps.leaf"] == {
        "bytes": 294751206,
        "sha256": "3948899e78977ebb292829fbaea3ba2761a79a966a20ab7a6142f659a584675d"}
    # Sizes, seeds and the shard layout: PREREG_N.md and the container's run.sh.
    c = cfg["conditions"]
    assert (c["er"]["deals"], c["er"]["shards"], c["er"]["seed"]) == (6000, 2, 1301536)
    assert (c["es"]["deals"], c["es"]["shards"], c["es"]["seed"]) == (120, 100, 1301536)
    assert (c["a"]["deals"], c["a"]["shards"], c["a"]["seed"]) == (405, 20, 1301537)
    assert (c["t"]["hands"], c["t"]["shards"], c["t"]["seed"]) == (540, 20, 1301526)
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import simulate
    finally:
        sys.path.remove(os.path.join(ROOT, "tools"))
    assert tuple(c["t"]["tables"]) == tuple(simulate.TUNING_TABLES)
    assert c["t"]["seeds"] == {tb: 1301526 + i for i, tb in enumerate(simulate.TUNING_TABLES)}
    # The equivalence: the registered pilot's seeds and threads, and the judged shard er-00.
    eq = {p["name"]: p for p in cfg["equivalence"]["pieces"]}
    assert (eq["tags"]["seed"], eq["tags"]["hands"]) == (1301544, 120)
    assert (eq["arena"]["seed"], eq["arena"]["deals"], eq["arena"]["threads"]) == (1301545, 50, 4)
    assert (eq["lbr6"]["seed"], eq["lbr6"]["deals"], eq["lbr6"]["threads"]) == (1301539, 20, 4)
    assert (eq["er-00"]["seed"], eq["er-00"]["deals"], eq["er-00"]["first"]) == (1301536, 6000, 0)
    # The split: the container keeps er-00, er-01 and es-000 to es-007; the machine the rest.
    here = {"er-00", "er-01"} | {f"es-{k:03d}" for k in range(8)}
    assert cfg["run"] == [n for n in J.shard_names(cfg) if n not in here]
    assert len(cfg["run"]) == 252
    with open(os.path.join(ROOT, "docs", "research", "seeds.json")) as f:
        reg = {a["name"]: a for a in json.load(f)["allocations"]}
    lo, hi = reg["s1b0-b-lab-n-search"]["seeds"]
    seeds = [c[k]["seed"] for k in c] + list(c["t"]["seeds"].values()) + [p["seed"] for p in
                                                                          eq.values()]
    assert all(lo <= s <= hi for s in seeds)


def test_the_tags_reference_is_the_machines_python():
    """tags' planned digest is the digest of its reference files in the repo: the registered
    pilot's command run in the container under Python 3.11, the machine's (CLOUD.md, "The first
    launch"). Under 3.13 one mean differs in its last bit, so the digest is another."""
    tags = next(p for p in load_config()["equivalence"]["pieces"] if p["name"] == "tags")
    assert tags["python"] == "3.11"
    ref = os.path.join(os.path.dirname(CONFIG), "py311", "table-tags")
    got = J.piece_digest({"json": ref + ".json", "out": ref + ".out"}, "tags")
    assert got == {"digest": tags["digest"], "values": {"json": 2076, "out": 2}}
    old = os.path.join(os.path.dirname(CONFIG), "..", "pilot_n", "near_all_in", "table-tags")
    assert J.piece_digest({"json": old + ".json", "out": old + ".out"}, "tags")["digest"] != \
        tags["digest"]


def test_the_fourth_launch_is_job_json_with_the_shards_left_and_the_fix():
    """job-4.json (CLOUD.md, "The fourth launch") is job.json with only the shards neither the
    third launch nor the container had finished, the fix in `env` and the measured memory: the
    same build, agents, files, tables, sources, conditions, equivalence and slots."""
    base = load_config()
    with open(os.path.join(os.path.dirname(CONFIG), "job-4.json")) as f:
        cfg = json.load(f)
    J.check_config(cfg)
    changed = {"plan", "run", "env", "memory", "container", "done_elsewhere"}
    assert "env" not in base and "done_elsewhere" not in base
    assert {k: v for k, v in cfg.items() if k not in changed} == \
        {k: v for k, v in base.items() if k not in changed}
    assert cfg["env"] == {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}
    on3, here = cfg["done_elsewhere"]["s1b-b-lab-n-3"], cfg["done_elsewhere"]["container"]
    # The third launch's done files: es-008 to es-063, es-067 to es-069 and t-maniacs-00.
    assert on3 == sorted({f"es-{k:03d}" for k in [*range(8, 64), 67, 68, 69]} | {"t-maniacs-00"})
    assert not set(on3) & set(here) and set(here) <= set(base["run"])
    assert cfg["run"] == [n for n in base["run"] if n not in set(on3) | set(here)]
    # The job's own memory check (every slot at the largest measured peak, es-009's 3.85 GB)
    # passes on c4a-standard-64: 256 GiB, of which Linux reports about 98% (c4a-highcpu-64's
    # 128 GiB read 134.8 GB). 5% is left for the kernel here.
    m = cfg["memory"]
    assert m["process_gb"] >= 3.85 and m["spare_gb"] == 8
    assert cfg["slots"] * m["process_gb"] * J.GB + m["spare_gb"] * J.GB <= 0.95 * 256 * 2 ** 30


@pytest.mark.parametrize("change", [
    lambda c: c.update(format="s1b-b-cloud/0"),
    lambda c: c["agents"].update(R="blueprint:lab_n.bps?read=never-all-in&map=1"),
    lambda c: c["agents"].update(S=c["agents"]["S"].replace("leaf=lab_n.bps.leaf", "leaf=x")),
    lambda c: c["files"]["lab_n.bps"].update(sha256="0" * 63),
    lambda c: c["tables"]["files"].pop("turn.abs"),
    lambda c: c["conditions"]["t"]["seeds"].update(tags=1301528),
    lambda c: c["conditions"]["es"].update(against="RL"),
    lambda c: c["run"].append("es-100"),
    lambda c: c["run"].append(c["run"][0]),
    lambda c: c["equivalence"]["pieces"].pop(),
    lambda c: c.update(env={"OMP_NUM_THREADS": "1"}),
    lambda c: c.update(env={"RAYON_NUM_THREADS": "0"}),
    lambda c: c.update(env={"MALLOC_ARENA_MAX": 2}),
    lambda c: c.update(env=["RAYON_NUM_THREADS=1"]),
    lambda c: c.update(env={"RAYON_NUM_THREADS": "\u00b2"}),
    lambda c: c.update(env={"MALLOC_ARENA_MAX": "02"}),
])
def test_a_malformed_config_is_refused(change):
    cfg = load_config()
    change(cfg)
    with pytest.raises((J.Refused, KeyError)):
        J.check_config(cfg)


def test_the_faulty_searcher_plays_only_the_finished_run():
    """The lab's S is faulty in pots of three or more (docs/research/runs/s1b/launch/PLAN.md, line
    70): its finished run may be replayed, nothing new."""
    for change in (lambda c: c["conditions"]["es"].update(seed=1),
                   lambda c: c["conditions"]["a"].update(seed=1),
                   lambda c: c["equivalence"]["pieces"][0].update(seed=1)):
        cfg = load_config()
        J.check_config(cfg)
        change(cfg)
        with pytest.raises(J.Refused, match="launch/PLAN.md, line 70"):
            J.check_config(cfg)


def test_the_digest_leaves_out_the_record_of_the_old_cards():
    """compare.py's save says since 23 Dec 2026 whether the tables shared their cards; the pinned
    digests are older."""
    assert not J.compared("args.shared_cards") and J.compared("args.seed")


# --- the digest and the walk ---

def test_the_digest_skips_clock_fields_and_the_output_path_and_nothing_else(tmp_path):
    size = {"count": 7, "value": 1773981.3142875098, "over_fcpa": 0.25}
    a = {"args": {"save": "/x/a.json", "seed": 1}, "timing": {"seconds": 3.0, "threads": 4},
         "bb100": 1.5, "hands_per_second": 9,
         "stats": {"local_ms_by_opponents": [1, 2], "chosen_value": 2.5,
                   "by_size": {"flop bet pot 0.5": dict(size)}}}
    b = copy.deepcopy(a)
    b["args"]["save"] = "/y/b.json"
    b["timing"]["seconds"] = 99.0
    b["stats"]["local_ms_by_opponents"] = [5, 6]
    b["hands_per_second"] = 1
    # LBR6's sums by bet size, added in the order its threads finish: the last bit differs.
    b["stats"]["by_size"]["flop bet pot 0.5"].update(value=1773981.3142875084, over_fcpa=0.75)

    def digest(v):
        with open(tmp_path / "x.json", "w") as f:
            json.dump(v, f)
        return J.piece_digest({"json": str(tmp_path / "x.json")})

    da = digest(a)
    # args.seed, bb100, stats.chosen_value and the size's count.
    assert digest(b) == da and da["values"] == {"json": 4}
    for change in (lambda v: v.update(bb100=1.6),
                   lambda v: v["stats"].update(chosen_value=2.6),
                   lambda v: v["stats"]["by_size"]["flop bet pot 0.5"].update(count=8),
                   lambda v: v["stats"]["by_size"].update({"flop bet min": dict(size)}),
                   lambda v: v.update(value=0.5),
                   lambda v: v["stats"].update(value=0.5)):
        c = copy.deepcopy(b)
        change(c)
        assert digest(c)["digest"] != da["digest"]


def test_the_tree_digest_walks_as_the_bundle_does(tmp_path):
    from tools.cloud.control import engine_tarball
    src = tmp_path / "engine"
    (src / "crates" / "a" / "src").mkdir(parents=True)
    (src / "crates" / "a" / "src" / "lib.rs").write_text("fn x() {}\n")
    (src / "Cargo.lock").write_text("lock\n")
    (src / "target" / "release").mkdir(parents=True)
    (src / "target" / "release" / "junk").write_text("built\n")
    (src / ".DS_Store").write_text("finder\n")
    (src / ".gitignore").write_text("target/\n")
    out = tmp_path / "out"
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(engine_tarball(str(src))))) as tar:
        tar.extractall(out, filter="data")
    # Caches git ignores, in the Mac's checkout but not in the container's: left out.
    (src / "crates" / "a" / "__pycache__").mkdir()
    (src / "crates" / "a" / "__pycache__" / "x.cpython-313.pyc").write_bytes(b"\0")
    (src / ".venv" / "bin").mkdir(parents=True)
    (src / ".venv" / "bin" / "python").write_text("#!\n")
    assert J.tree_digest(str(src)) == J.tree_digest(str(out / "engine"))
    assert J.tree_digest(str(src))["files"] == 3
    (src / "crates" / "a" / "src" / "lib.rs").write_text("fn y() {}\n")
    assert J.tree_digest(str(src)) != J.tree_digest(str(out / "engine"))


# --- runs on the stand-in ---

class Setup:
    """A machine: the stand-in commands, the files and tables, a small layout."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.bin = os.path.join(tmp, "bin")
        os.makedirs(self.bin)
        for name in ("search", "compare.py", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        self.log = os.path.join(tmp, "calls.log")
        self.state = os.path.join(tmp, "state")
        os.makedirs(self.state)
        files = os.path.join(tmp, "files")
        os.makedirs(os.path.join(files, "lab_n"))
        os.makedirs(os.path.join(files, "k10"))
        cfg = load_config()
        for name in ("lab_n.bps", "lab_n.bps.leaf"):
            path = os.path.join(files, "lab_n", name)
            with open(path, "w") as f:
                f.write(name)
            cfg["files"][name] = {"bytes": os.path.getsize(path), "sha256": J.sha256_of(path)}
        cfg["files"]["dir"] = os.path.join(files, "lab_n")
        for name in TABLES:
            path = os.path.join(files, "k10", name)
            with open(path, "w") as f:
                f.write(name)
            cfg["tables"]["files"][name] = J.sha256_of(path)
        cfg["tables"]["dir"] = os.path.join(files, "k10")
        cfg["tables"]["header_path"] = os.path.join(tmp, "root", "abstraction", "k10")
        src = os.path.join(tmp, "src", "engine")
        os.makedirs(src)
        with open(os.path.join(src, "Cargo.toml"), "w") as f:
            f.write("[workspace]\n")
        cfg["sources"]["engine"] = {"path": src, **J.tree_digest(src)}
        cfg["sources"]["python"] = {"tools/compare.py":
                                    J.sha256_of(os.path.join(ROOT, "tools", "compare.py"))}
        cfg["bindings"].update(cargo=os.path.join(self.bin, "cargo"), env={},
                               library="libfake.py", module="pokerscribe_engine.py")
        cfg["compare"] = os.path.join(self.bin, "compare.py")
        c = cfg["conditions"]
        c["er"].update(deals=6, shards=2)
        c["es"].update(deals=3, shards=4)
        c["a"].update(deals=5, shards=2)
        c["t"].update(hands=4, shards=2)
        c["t"]["tables"] = ["mixed", "stations"]
        c["t"]["seeds"] = {"mixed": 1301526, "stations": 1301527}
        for p in cfg["equivalence"]["pieces"]:
            if p["name"] == "er-00":
                p["deals"] = 6
        cfg["run"] = [n for n in J.shard_names(cfg) if n != "er-00"]
        cfg["memory"] = {"process_gb": 0.0, "spare_gb": 0.0}
        self.cfg = cfg
        self.cfg["equivalence"]["pieces"] = self.references()

    def env(self, **kw):
        env = dict(os.environ, FAKE_LOG=self.log, FAKE_STATE=self.state)
        for k in ("FAKE_FAIL", "FAKE_WRONG", "FAKE_ENV_LOG") + J.ENV_KEYS:
            env.pop(k, None)   # nothing from the shell that runs the tests
        env.update({k: str(v) for k, v in kw.items()})
        env["PYTHONPATH"] = ROOT
        return env

    def references(self):
        """The container's results: each piece run once by the stand-in, in a folder of its
        own, and its digest taken."""
        pieces = copy.deepcopy(self.cfg["equivalence"]["pieces"])
        ref = os.path.join(self.tmp, "reference")
        lib = os.path.join(ref, "lib")
        os.makedirs(lib)
        with open(os.path.join(lib, "pokerscribe_engine.py"), "w") as f:
            f.write("def agents():\n    return []\n")
        job = J.Job(self.cfg, os.path.join(ref, "D"), engine=os.path.join(self.bin, "search"),
                    config_text="{}", cores=4)
        job.lib = lib
        for p in pieces:
            t = job.piece_task(p)
            work = os.path.join(ref, p["name"])
            os.makedirs(work)
            cmd = [c.replace("{work}", work) for c in t.cmd]
            files = {k: v.replace("{work}", work) for k, v in t.files.items()}
            env = dict(self.env(), PYTHONPATH=os.pathsep.join([lib, ROOT]))
            with open(os.path.join(work, "stdout"), "w") as so:
                subprocess.run(cmd, stdout=so, check=True, env=env, cwd=work)
            p["digest"] = J.piece_digest(files, p.get("table"))["digest"]
        os.remove(self.log)
        return pieces

    def write_config(self, cfg=None):
        path = os.path.join(self.tmp, "job.json")
        with open(path, "w") as f:
            json.dump(cfg or self.cfg, f)
        return path

    def command(self, folder="D", cfg=None, cores=16):
        """The job on 16 cores: the four pieces (13) start at once, as on the machine."""
        return [sys.executable, "-m", "tools.s1b_b.job", "--config", self.write_config(cfg),
                "--checkpoint-dir", os.path.join(self.tmp, folder), "--engine",
                os.path.join(self.bin, "search"), "--cores", str(cores), "--tick", "0.05"]

    def run(self, folder="D", cfg=None, **env):
        cmd = self.command(folder, cfg)
        return subprocess.run(cmd, cwd=ROOT, env=self.env(**env), capture_output=True,
                              text=True, timeout=300)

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
                  if n.endswith(".done.json"))


def test_a_run_end_to_end(setup):
    r = setup.run()
    assert r.returncode == 0, r.stderr
    d = os.path.join(setup.tmp, "D")
    assert done_names(d) == sorted(setup.cfg["run"])
    eq = J.read_json(d, J.EQUIVALENCE)
    assert eq["equivalent"] and sorted(eq["pieces"]) == ["arena", "er-00", "lbr6", "tags"]
    s = J.read_json(d, J.SUMMARY)
    assert s["complete"] and s["shards"]["done"] == len(setup.cfg["run"])
    # The commands: the shards on one thread from their first deal or hand; the pieces as in
    # the container (four threads, no first deal but er-00's).
    calls = setup.calls()
    lbr6 = [c for c in calls if c[0] == "lbr6"]
    assert ["lbr6", "1301536", "3", "1"] in lbr6          # es-001: deals 3, from deal 3
    assert ["lbr6", "1301536", "6", "1"] in lbr6          # er-01
    assert ["lbr6", "1301536", "0", "4"] in lbr6          # the piece er-00
    assert ["lbr6", "1301539", "0", "4"] in lbr6          # the pilot's LBR6
    assert ["table-match", "1301537", "5", "1"] in calls  # a-01
    assert ["table-match", "1301545", "0", "4"] in calls  # the pilot's arena
    assert ["compare", "1301527", "4", "1"] in calls      # t-stations-01
    assert ["compare", "1301544", "0", "1"] in calls      # the pilot's tags
    assert len([c for c in calls if c[0] in ("lbr6", "table-match", "compare")]) == \
        len(setup.cfg["run"]) + 4
    # A shard's files: its results, its output and its log, with their sha256s.
    es = J.read_json(d, "s1b-b-es-001.done.json")
    assert sorted(es["files"]) == ["s1b-b-es-001.csv", "s1b-b-es-001.err", "s1b-b-es-001.json",
                                   "s1b-b-es-001.out"]
    assert "--first-deal" in es["command"] and es["command"][es["command"].index(
        "--first-deal") + 1] == "3"
    t = J.read_json(d, "s1b-b-t-mixed-01.json")
    assert t["args"]["first_hand"] == 4 and t["tables"]["mixed"]["engine"] == \
        "pokerscribe_engine.py"
    assert not os.path.exists(os.path.join(d, J.SCRATCH))
    assert os.path.islink(setup.cfg["tables"]["header_path"])
    # Done: a start after the end runs nothing again.
    n = len(setup.calls())
    r = setup.run()
    assert r.returncode == 0 and len(setup.calls()) == n


def test_the_config_env_reaches_every_command(setup):
    """The fourth launch's env: every command the job runs (the pieces and the shards) gets it,
    and the done and equivalence files record it. Without one, nothing is set."""
    envlog = os.path.join(setup.tmp, "env.log")
    cfg = copy.deepcopy(setup.cfg)
    cfg["env"] = {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}
    r = setup.run(cfg=cfg, FAKE_ENV_LOG=envlog, RAYON_NUM_THREADS="7")
    assert r.returncode == 0, r.stderr
    with open(envlog) as f:
        lines = [line.split() for line in f]
    runs = [line for line in lines if line[0] in ("lbr6", "table-match", "compare")]
    assert len(runs) == len(cfg["run"]) + 4
    assert all(line[1:] == ["1", "2"] for line in lines), lines     # the bindings' build too
    d = os.path.join(setup.tmp, "D")
    assert J.read_json(d, "s1b-b-es-001.done.json")["env"] == cfg["env"]
    assert all(p["env"] == cfg["env"] for p in J.read_json(d, J.EQUIVALENCE)["pieces"].values())
    os.remove(envlog)
    r = setup.run(folder="D0", FAKE_ENV_LOG=envlog)
    assert r.returncode == 0, r.stderr
    with open(envlog) as f:
        assert {tuple(line.split()[1:]) for line in f} == {("-", "-")}
    assert J.read_json(os.path.join(setup.tmp, "D0"), "s1b-b-es-001.done.json")["env"] == {}


def test_a_difference_stops_the_run_with_no_shard_kept(setup):
    r = setup.run(FAKE_WRONG="table-match", FAKE_SLEEP=0.2)
    assert r.returncode == 2, r.stderr
    assert "arena differs" in r.stderr
    d = os.path.join(setup.tmp, "D")
    assert done_names(d) == []
    assert J.read_json(d, J.EQUIVALENCE)["equivalent"] is False
    assert os.path.exists(os.path.join(d, "s1b-b-eq-arena.json"))
    n = len(setup.calls())
    r = setup.run()
    assert r.returncode == 2 and "differ from the container's" in r.stderr
    assert len(setup.calls()) == n


def test_a_shard_failing_once_is_rerun_and_twice_is_recorded(setup):
    r = setup.run(FAKE_FAIL="lbr6:1301536:3=1,compare:1301526:4=2")
    assert r.returncode == 2, r.stderr
    d = os.path.join(setup.tmp, "D")
    assert "es-001" in done_names(d)
    assert J.read_json(d, "s1b-b-es-001.done.json")["attempt"] == 2
    assert J.read_json(d, "s1b-b-t-mixed-01.failed.json")["attempts"] == 2
    assert done_names(d) == sorted(n for n in setup.cfg["run"] if n != "t-mixed-01")
    assert J.read_json(d, J.SUMMARY)["shards"]["failed"] == ["t-mixed-01"]
    n = len(setup.calls())
    r = setup.run()
    assert r.returncode == 2 and "failed twice" in r.stderr and len(setup.calls()) == n


def test_sigterm_stops_and_the_restart_runs_only_what_is_left(setup):
    # 14 cores: the pieces (13) and one shard first; the rest start when the pieces end.
    p = subprocess.Popen(setup.command(cores=14), cwd=ROOT, env=setup.env(FAKE_SLEEP=1.0), stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    d = os.path.join(setup.tmp, "D")
    deadline = time.time() + 60
    while time.time() < deadline and not (os.path.isdir(d) and done_names(d)):
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=60)
    assert p.returncode == 75, err
    assert "stopped on SIGTERM" in out
    first = done_names(d)
    assert 0 < len(first) < len(setup.cfg["run"])
    assert not os.path.exists(os.path.join(d, J.SCRATCH))
    before = len(setup.calls())
    r = setup.run()
    assert r.returncode == 0, r.stderr
    assert done_names(d) == sorted(setup.cfg["run"])
    again = setup.calls()[before:]
    assert len([c for c in again if c[0] != "cargo"]) == len(setup.cfg["run"]) - len(first)


def test_a_source_that_differs_is_refused(setup):
    cfg = copy.deepcopy(setup.cfg)
    cfg["sources"]["python"]["tools/compare.py"] = "0" * 64
    r = setup.run(cfg=cfg)
    assert r.returncode == 2 and "tools/compare.py is not 4add526's" in r.stderr
    d = os.path.join(setup.tmp, "D")
    assert J.read_json(d, J.SOURCES)["bad"] and setup.calls() == []


def test_a_new_machine_builds_nothing_again(setup):
    r = setup.run()
    assert r.returncode == 0, r.stderr
    new = os.path.join(setup.tmp, "E")
    os.makedirs(new)
    old = os.path.join(setup.tmp, "D")
    for name in os.listdir(old):
        if name.startswith(J.PREFIX):
            shutil.copyfile(os.path.join(old, name), os.path.join(new, name))
    n = len(setup.calls())
    r = setup.run(folder="E")
    assert r.returncode == 0, r.stderr
    assert setup.calls()[n:] == []                        # no cargo, no shard

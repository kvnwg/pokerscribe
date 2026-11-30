"""Tests for the Phase 8 gate's part 2 job (``tools/phase8_gate/g4.py``): the config against the
pre-registration and tools/cloud's machine layout, the plan from the calibration's results,
every refusal, the whole job in order on stand-ins (``fake_g4_tools.py``), passing and failing,
a failed command, SIGTERM with the command's whole process group killed and the restart, the
bindings kept and checked, the pooled figure against tools/compare.py's own, and once the real
thing: the bindings built with cargo, and the real tools/b0_arena.py and tools/compare.py run
from a copy of what tools/cloud ships."""
from __future__ import annotations

import copy
import importlib
import importlib.machinery
import importlib.util
import json
import os
import random
import shutil
import signal
import subprocess
import sys
import time

import pytest

from tools.calibration.job import stage_name
from tools.cloud.supervisor import parse_progress
from tools.phase8_gate import g4
from tools.phase8_gate import job as part1

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_g4_tools.py")
PHASE8 = os.path.join(REPO, "docs", "research", "runs", "phase8")
CAL = os.path.join(PHASE8, "results", "calibration")
M = 1_000_000
FILE = stage_name(1024 * M)
FILE_BYTES = 4096
KB = 1024


def gate2() -> dict:
    with open(os.path.join(PHASE8, "gate2.json")) as f:
        return json.load(f)


def real_stages() -> list:
    with open(os.path.join(CAL, "stages.jsonl")) as f:
        return part1.parse_lines(f.read())


def module_file() -> str:
    """The compiled pokerscribe_engine module installed for the tests (python.yml builds it),
    the file the fake cargo "builds". pip installs it as a package (maturin's layout:
    pokerscribe_engine/__init__.py around the compiled pokerscribe_engine.abi3.so), so the
    file is the package's compiled module, never its __init__.py; a compiled module on its
    own, as the job builds it, is the file itself."""
    spec = importlib.util.find_spec("pokerscribe_engine")
    assert spec is not None and spec.origin, "the Rust bindings are not installed"
    importlib.import_module("pokerscribe_engine")
    compiled = tuple(importlib.machinery.EXTENSION_SUFFIXES)
    for name in ("pokerscribe_engine.pokerscribe_engine", "pokerscribe_engine"):
        path = getattr(sys.modules.get(name), "__file__", None) or ""
        if path.endswith(compiled):
            return path
    raise AssertionError(f"no compiled pokerscribe_engine module under {spec.origin}")


# --- the config ------------------------------------------------------------------------------------

def test_gate2_json_holds_the_pre_registered_g4():
    """README, section 4, "B0 six-max", "Held-out tables" and the G4 row: the seeds, deals,
    sizing rule, processes, hands and tables; the same checkpoint rule as part 1."""
    c = gate2()
    assert c["format"] == g4.FORMAT
    with open(os.path.join(PHASE8, "gate.json")) as f:
        p1 = json.load(f)
    assert {k: v for k, v in p1["checkpoints"].items() if k != "middle"} == c["checkpoints"]
    assert c["checkpoints"]["certified"] == 1024 * M
    assert c["agent"] == "blueprint:{file}"
    assert c["scripts"] == {"b0_arena": "tools/b0_arena.py", "compare": "tools/compare.py"}
    assert c["arena"] == {"players": 6, "processes": 16, "sizing": {"deals": 4000, "seed": 8201},
                          "edge": 10.0, "z": 2.5, "round_to": 1000, "at_least": 10000,
                          "seed": 8301, "repeat_seed": 8351, "one": {"b0_seats": 1, "seed": 8301}}
    t = c["tables"]
    assert (t["hands"], t["jobs"], t["seed"], t["repeat_seed"], t["z"]) == (20000, 64, 8501, 8551,
                                                                            2.5)
    from tools import simulate
    assert tuple(t["judged"]) == simulate.HELD_OUT_TABLES
    assert t["reported"] == ["stations", "mixed"]
    assert set(t["reported"]) <= set(simulate.TUNING_TABLES)
    assert c["inputs"]["stages"] == "/opt/pscloud/bundle/files/stages.jsonl"


def test_the_bindings_are_built_where_tools_clouds_build_leaves_the_source_and_rust():
    """tools/cloud/vm/startup.sh unpacks the engine source to /opt/pscloud/src/engine and
    installs Rust under /opt/pscloud/rust for the blueprint build; gate2.json builds the
    bindings there, as the py crate's own build does (pyproject.toml: the python feature)."""
    b = gate2()["bindings"]
    with open(os.path.join(REPO, "tools", "cloud", "vm", "startup.sh")) as f:
        startup = f.read()
    assert "OPT=/opt/pscloud\n" in startup
    assert 'src="$ROOT$OPT/src"' in startup and '(cd "$src/engine" && cargo' in startup
    assert 'RUSTUP_HOME="$ROOT$OPT/rust/rustup" CARGO_HOME="$ROOT$OPT/rust/cargo"' in startup
    assert 'PATH="$PATH:$CARGO_HOME/bin"' in startup
    assert b["source"] == "/opt/pscloud/src/engine"
    assert b["cargo"] == "/opt/pscloud/rust/cargo/bin/cargo"
    assert b["env"] == {"CARGO_HOME": "/opt/pscloud/rust/cargo",
                        "RUSTUP_HOME": "/opt/pscloud/rust/rustup"}
    assert b["target_dir"] is None
    with open(os.path.join(REPO, "engine", "crates", "py", "Cargo.toml")) as f:
        cargo = f.read()
    with open(os.path.join(REPO, "engine", "crates", "py", "pyproject.toml")) as f:
        pyproject = f.read()
    assert 'name = "py"' in cargo and 'name = "pokerscribe_engine"' in cargo
    assert '"abi3-py310"' in cargo and 'crate-type = ["cdylib"]' in cargo
    assert b["package"] == "py" and b["features"] == "python"
    assert 'features = ["python"]' in pyproject
    assert b["library"] == "libpokerscribe_engine.so"
    assert b["module"] == "pokerscribe_engine.abi3.so"


def test_the_steps_fit_the_planned_machines_memory():
    """16 arena processes, each with its own copy of the file (6.2 GB at the peak, measured),
    and 8 GB for the rest fit a c4a-highcpu-64; the check refuses a machine half its size."""
    from tools.cloud import settings
    c = gate2()
    need = g4.memory_need(c)
    assert need["arena_gb"] == pytest.approx(16 * 6.2 + 8)
    assert need["tables_gb"] == pytest.approx(6.2 + 64 * 0.25 + 8)
    total = settings.KNOWN_MACHINES["c4a-highcpu-64"][1] * 2 ** 30 * 0.97   # what the kernel shows
    got = g4.check_memory(c, {"total": int(total), "available": int(total * 0.98)})
    assert got["need_gb"] == need["arena_gb"] < got["total_gb"]
    with pytest.raises(g4.Refused, match="the arena 107.2"):
        g4.check_memory(c, {"total": int(total / 2), "available": int(total / 2)})
    assert g4.read_meminfo("MemTotal:  131000000 kB\nMemFree: 1 kB\nMemAvailable: 130000000 kB\n"
                           ) == {"total": 131000000 * KB, "available": 130000000 * KB}


def test_the_plan_follows_from_the_calibration_results():
    plan = g4.derive_plan(gate2(), real_stages())
    assert plan["files"] == [16 * M, 64 * M, 256 * M, 1024 * M]
    assert plan["certified"] == 1024 * M and plan["file"] == FILE
    assert plan["file_bytes"] > 5e9


def test_a_plan_the_results_dont_give_is_refused():
    for change, words in ((("files", [16 * M, 64 * M, 256 * M, 512 * M]), "the rules give"),
                          (("certified", 256 * M), "certified"),
                          (("stop_change", 0.06), "2,048M")):
        c = gate2()
        c["checkpoints"][change[0]] = change[1]
        with pytest.raises(g4.Refused, match=words):
            g4.derive_plan(c, real_stages())
    c = gate2()
    c["format"] = "phase8-gate1/1"
    with pytest.raises(g4.Refused, match="format"):
        g4.derive_plan(c, real_stages())


def test_n_is_the_arena_tools_rule():
    """tools/b0_arena.py's gate_deals at 2.5 SE and an edge of 10 bb/100: 1,000s, at least
    10,000; Phase 6's sd of 825 a deal (heads-up) would give 42,600 needed, 43,000 deals."""
    a = gate2()["arena"]
    assert g4.arena_deals(825.0, a) == {"sd_per_deal": 825.0, "deals_needed": 42540,
                                        "deals": 43000}
    assert g4.arena_deals(100.0, a)["deals"] == 10000
    assert g4.lineup(6, None) == [1, 0, 0, 0, 0, 0] and g4.lineup(6, 1) == [0, 1, 1, 1, 1, 1]


def test_the_pooled_figure_is_tools_compares_own():
    """clustered() is compare.summary(values, units), and pooling a table at a time is the ALL
    line of one command over the tables."""
    from tools import compare
    rng = random.Random(5)
    values = [rng.gauss(0.2, 3) for _ in range(600)]
    units = [("heldout" if k < 300 else "regulars", (k % 300) // 6) for k in range(600)]
    mine = g4.clustered(values, units)
    theirs = compare.summary(values, units)
    assert (mine["bb_per_100"], mine["se"]) == pytest.approx(theirs, rel=1e-12)
    rs = [{"table": t, "save": {"resampled": values[i * 300:(i + 1) * 300],
                                "decks": [(k % 300) // 6 for k in range(300)]}}
          for i, t in enumerate(("heldout", "regulars"))]
    p = g4.pooled(rs)
    assert (p["bb_per_100"], p["se"]) == pytest.approx(theirs, rel=1e-12)
    assert g4.pooled(rs + [None]) is None


# --- the job on stand-ins -------------------------------------------------------------------------

def wrapper(path: str, kind: str, executable: bool = False) -> str:
    with open(path, "w") as f:
        if executable:
            f.write(f"#!{sys.executable}\n")
        f.write(f"import runpy, sys\nsys.argv[1:1] = [{kind!r}]\n"
                f"runpy.run_path({FAKE!r}, run_name='__main__')\n")
    if executable:
        os.chmod(path, 0o755)
    return path


def setup(tmp_path, **changes) -> tuple:
    """D with a stand-in certified file, a stages.jsonl copy giving its size, a fake meminfo,
    and gate2.json pointing at the stand-ins: (config, folder, env)."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    folder = tmp_path / "D"
    folder.mkdir()
    (folder / FILE).write_bytes(b"s" * FILE_BYTES)
    lines = []
    with open(os.path.join(CAL, "stages.jsonl")) as f:
        for line in f:
            obj = json.loads(line) if line.strip() else None
            if obj and obj.get("event") == "stage" and obj.get("iterations") == 1024 * M:
                obj["strategy_bytes"] = FILE_BYTES
                line = json.dumps(obj) + "\n"
            lines.append(line)
    stages = tmp_path / "stages.jsonl"
    stages.write_text("".join(lines))
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       131000000 kB\nMemAvailable:   129000000 kB\n")
    tools = tmp_path / "tools"
    tools.mkdir()
    c = gate2()
    c["inputs"]["stages"] = str(stages)
    c["scripts"] = {"b0_arena": wrapper(str(tools / "b0_arena.py"), "b0_arena"),
                    "compare": wrapper(str(tools / "compare.py"), "compare")}
    src = tmp_path / "engine"
    src.mkdir()
    c["bindings"].update(source=str(src), env={},
                         cargo=wrapper(str(tools / "cargo"), "cargo", executable=True))
    c["memory"]["meminfo"] = str(meminfo)
    for key, value in changes.items():
        c[key] = value
    env = {"FAKE_G4_LOG": str(tmp_path / "calls.jsonl"), "FAKE_G4_MODULE": module_file(),
           "FAKE_G4_PIDS": str(tmp_path / "pids.json")}
    return c, str(folder), env


def calls(tmp_path) -> list:
    path = tmp_path / "calls.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def run_job(config, folder, env, monkeypatch=None, tmp_path=None) -> tuple:
    """The job in a subprocess, as tools/cloud runs it: (exit code, stdout, stderr)."""
    cfg = os.path.join(os.path.dirname(folder), "gate2.json")
    with open(cfg, "w") as f:
        json.dump(config, f)
    p = subprocess.run([sys.executable, "-m", "tools.phase8_gate.g4", "--config", cfg,
                        "--checkpoint-dir", folder, "--tick", "0.05"], cwd=REPO,
                       env=dict(os.environ, **env), capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


EXPECTED = ([("cargo", ["--version"]),
             ("cargo", ["build", "--release", "--locked", "-p", "py", "--features", "python"]),
             ("b0_arena", 4000, 8201, None), ("b0_arena", 16000, 8301, None),
             ("b0_arena", 16000, 8351, None)]
            + [("compare", t, 8501) for t in ("heldout", "regulars", "switchers", "wildcards")]
            + [("compare", t, 8551) for t in ("heldout", "regulars", "switchers", "wildcards")]
            + [("b0_arena", 16000, 8301, "1"), ("compare", "stations", 8501),
               ("compare", "mixed", 8501)])


def call_shape(c: dict) -> tuple:
    a = c["argv"]
    if c["tool"] == "cargo":
        return ("cargo", a)
    if c["tool"] == "b0_arena":
        return ("b0_arena", int(a[a.index("--deals") + 1]), int(a[a.index("--seed") + 1]),
                a[a.index("--b0-seats") + 1] if "--b0-seats" in a else None)
    return ("compare", a[a.index("--tables") + 1], int(a[a.index("--seed") + 1]))


# The sizing match's sd (8 x sqrt(4,000) = 506 a deal) makes N 16,000.
SIZED = {"FAKE_G4_ARENA": json.dumps({"8201": [20.0, 8.0]})}


def test_the_whole_job_in_order_and_g4_passes(tmp_path):
    c, folder, env = setup(tmp_path)
    rc, out, err = run_job(c, folder, dict(env, **SIZED))
    assert rc == 0, err
    got = calls(tmp_path)
    assert [call_shape(x) for x in got] == EXPECTED
    agent = f"blueprint:{os.path.join(folder, FILE)}"
    for x in got:
        if x["tool"] == "b0_arena":
            a = x["argv"]
            assert a[0] == agent and a[a.index("--players") + 1] == "6"
            assert a[a.index("--processes") + 1] == "16"
        if x["tool"] == "compare":
            a = x["argv"]
            assert a[:2] == [agent, "20000"] and a[a.index("--jobs") + 1] == "64"
        if x["tool"] == "cargo" and x["argv"][0] == "build":
            assert x["pyo3"] == "1"
        if x["tool"] != "cargo":
            # The bindings built here first on the path, then the shipped code.
            assert x["pythonpath"].split(os.pathsep) == [os.path.join(folder, "g4", "lib"), REPO]
    s = json.load(open(os.path.join(folder, g4.SUMMARY)))
    assert s["complete"] and s["g4"] == "passed"
    assert s["arena"]["state"] == "passed" and s["tables"]["state"] == "passed"
    assert s["arena"]["n"]["deals"] == 16000
    assert s["arena"]["run"]["z"] == pytest.approx(5.0) and s["arena"]["run"]["seed"] == 8301
    pooled = s["tables"]["run"]["pooled"]
    assert pooled["hands"] == 4 * 20004 and pooled["bb_per_100"] > 20 and pooled["z"] > 2.5
    assert set(s["tables"]["run"]["tables"]) == {"heldout", "regulars", "switchers", "wildcards"}
    assert s["reported"]["one_b0_among_five"]["bb_per_100"] == pytest.approx(-15.0)
    assert set(s["reported"]["tuning_tables"]) == {"stations", "mixed"}
    assert s["compare_counts"]["tables-8501-heldout"]["unreplayable"] == 1
    assert s["plan"]["sha256"] == part1.sha256_of(os.path.join(folder, FILE))
    assert s["bindings"]["sha256"] == part1.sha256_of(os.path.join(folder, g4.module_name(c)))
    assert "decides nothing" in s["decides"]
    md = open(os.path.join(folder, g4.SUMMARY_MD)).read()
    assert "**G4: passed.**" in md and "\u2014" not in md
    assert not os.path.exists(os.path.join(folder, "g4"))       # the scratch folder is gone
    # Every result is an artifact name; the progress lines count the 15 steps.
    names = sorted(os.listdir(folder))
    assert all(n.startswith(g4.PREFIX) for n in names if n != FILE), names
    steps = [parse_progress(x) for x in out.splitlines()]
    steps = [x for x in steps if x is not None]
    assert steps[-1]["iterations"] == steps[-1]["target_iterations"] == 15
    assert json.load(open(os.path.join(folder, g4.MEMORY)))["b0-gate"][0]["peak_in_use_gb"] == \
        pytest.approx((131000000 - 129000000) * KB / 1e9)
    # Done: a restart measures nothing again.
    rc, _out, _err = run_job(c, folder, env)
    assert rc == 0 and len(calls(tmp_path)) == len(got)


def test_a_failing_g4_is_measured_to_the_end(tmp_path):
    """The repeat in the arena and one held-out table lose: G4 fails, every step still runs."""
    c, folder, env = setup(tmp_path)
    figures = {"FAKE_G4_ARENA": json.dumps({"8351": [5.0, 4.0]}),
               "FAKE_G4_TABLES": json.dumps({"heldout:8551": -400.0})}
    rc, _out, err = run_job(c, folder, dict(env, **figures))
    assert rc == 0, err
    assert len(calls(tmp_path)) == len(EXPECTED)
    s = json.load(open(os.path.join(folder, g4.SUMMARY)))
    assert s["complete"] and s["g4"] == "failed"
    assert s["arena"]["n"]["deals"] == 10000
    assert s["arena"]["state"] == "failed" and s["arena"]["repeat"]["z"] == pytest.approx(1.25)
    assert s["tables"]["state"] == "failed" and s["tables"]["repeat"]["pooled"]["z"] < 2.5
    assert s["tables"]["run"]["pooled"]["z"] > 2.5


def test_a_failed_command_exits_1_and_the_restart_goes_on(tmp_path):
    c, folder, env = setup(tmp_path)
    env = dict(env, FAKE_G4_FAIL="tables:8501:switchers",
               FAKE_G4_FAIL_ONCE=str(tmp_path / "failed"), **SIZED)
    rc, _out, err = run_job(c, folder, env)
    assert rc == 1 and "tools/compare.py exited with status 3" in err
    assert not os.path.exists(os.path.join(folder, g4.table_name(8501, "switchers")))
    first = len(calls(tmp_path))
    rc, _out, err = run_job(c, folder, env)
    assert rc == 0, err
    again = [call_shape(x) for x in calls(tmp_path)[first:]]
    # Not built again, not measured again: from the table that failed on.
    assert again == EXPECTED[EXPECTED.index(("compare", "switchers", 8501)):]


def alive(pid: int) -> bool:
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] not in ("Z", "X")
    except OSError:
        return False


def test_sigterm_kills_the_commands_group_and_the_restart_runs_what_is_left(tmp_path):
    c, folder, env = setup(tmp_path)
    cfg = os.path.join(os.path.dirname(folder), "gate2.json")
    with open(cfg, "w") as f:
        json.dump(c, f)
    env = dict(env, **SIZED)
    hold = dict(os.environ, **env, FAKE_G4_HOLD="arena:8301")
    p = subprocess.Popen([sys.executable, "-m", "tools.phase8_gate.g4", "--config", cfg,
                          "--checkpoint-dir", folder, "--tick", "0.05"], cwd=REPO, env=hold,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pids = tmp_path / "pids.json"
    deadline = time.time() + 60
    while not pids.exists() and time.time() < deadline:
        time.sleep(0.05)
    assert pids.exists(), p.communicate(timeout=10)
    time.sleep(0.2)
    arena, grandchild = json.loads(pids.read_text())
    assert alive(arena) and alive(grandchild)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=30)
    assert p.returncode == 75, err
    assert "stopped on SIGTERM" in out
    deadline = time.time() + 10
    while (alive(arena) or alive(grandchild)) and time.time() < deadline:
        time.sleep(0.05)
    assert not alive(arena) and not alive(grandchild)
    assert not os.path.exists(os.path.join(folder, g4.GATE))
    assert not os.path.exists(os.path.join(folder, "g4"))
    first = len(calls(tmp_path))
    rc, _out, err = run_job(c, folder, env)
    assert rc == 0, err
    again = [call_shape(x) for x in calls(tmp_path)[first:]]
    assert again == EXPECTED[EXPECTED.index(("b0_arena", 16000, 8301, None)):]


def test_refusals(tmp_path):
    # A file of another size than its stage line's.
    c, folder, env = setup(tmp_path / "size")
    with open(os.path.join(folder, FILE), "ab") as f:
        f.write(b"x")
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "4,097 bytes, its stage line 4,096" in err
    # No file: REUSE_ARTIFACTS didn't put it there.
    c, folder, env = setup(tmp_path / "missing")
    os.unlink(os.path.join(folder, FILE))
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "REUSE_ARTIFACTS" in err
    # Too little memory for 16 arena processes.
    c, folder, env = setup(tmp_path / "memory")
    with open(c["memory"]["meminfo"], "w") as f:
        f.write("MemTotal: 64000000 kB\nMemAvailable: 63000000 kB\n")
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "the steps need 107.2 GB" in err and calls(tmp_path / "memory") == []
    # Another config on the same D.
    c, folder, env = setup(tmp_path / "other")
    rc, _out, _err = run_job(c, folder, dict(env, FAKE_G4_FAIL="arena:8201"))
    assert rc == 1
    other = copy.deepcopy(c)
    other["tables"]["hands"] = 30000
    rc, _out, err = run_job(other, folder, env)
    assert rc == 2 and "another config" in err
    # A file changed since the first start (same size, other bytes).
    with open(os.path.join(folder, FILE), "r+b") as f:
        f.write(b"t")
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "not the file measured at the first start" in err
    # A plan the calibration's results don't give.
    c, folder, env = setup(tmp_path / "plan")
    c["checkpoints"]["certified"] = 256 * M
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "certified" in err


def test_the_bindings_are_built_once_and_checked(tmp_path):
    c, folder, env = setup(tmp_path / "a")
    # The job stops at the sizing match's planted failure, so the bindings passed their check.
    stopped = "b0-size: tools/b0_arena.py exited with status 3"
    rc, _out, err = run_job(c, folder, dict(env, FAKE_G4_FAIL="arena:8201"))
    assert rc == 1 and stopped in err, err
    builds = [x for x in calls(tmp_path / "a") if x["tool"] == "cargo"]
    assert len(builds) == 2
    rec = json.load(open(os.path.join(folder, g4.BINDINGS)))
    assert rec["artifact"] == "g4-pokerscribe_engine.abi3.so"
    # A new machine: the module comes back as an artifact; no source, no cargo, no build.
    shutil.rmtree(c["bindings"]["source"])
    rc, _out, err = run_job(c, folder, dict(env, FAKE_G4_FAIL="arena:8201"))
    assert rc == 1 and stopped in err, err
    assert len([x for x in calls(tmp_path / "a") if x["tool"] == "cargo"]) == 2
    # A module that changed is refused.
    with open(os.path.join(folder, g4.module_name(c)), "ab") as f:
        f.write(b"x")
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "not the module built at the first start" in err
    # No module built yet, and nothing to build it with.
    c, folder, env = setup(tmp_path / "b")
    shutil.rmtree(c["bindings"]["source"])
    rc, _out, err = run_job(c, folder, env)
    assert rc == 2 and "no engine source" in err
    # A build that fails.
    c, folder, env = setup(tmp_path / "c")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_G4_FAIL="cargo"))
    assert rc == 1 and "cargo build exited with status 3" in err
    assert not os.path.exists(os.path.join(folder, g4.BINDINGS))


def test_a_module_that_isnt_the_one_imported_fails(tmp_path):
    """The check that every command imports the module built here: a module that doesn't
    import at all fails the step."""
    c, folder, env = setup(tmp_path)
    junk = tmp_path / "junk.so"
    junk.write_bytes(b"not a module")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_G4_MODULE=str(junk)))
    assert rc == 1 and "the built module doesn't import" in err


# --- the real thing ---------------------------------------------------------------------------------

def test_the_real_build_and_commands_from_what_tools_cloud_ships(tmp_path):
    """The bindings built with cargo as on the machine (PYO3_BUILD_EXTENSION_MODULE, the py
    crate's python feature), and the real tools/b0_arena.py and tools/compare.py, run from a
    copy of the Python files tools/cloud ships for TRAINER_PYTHON_PACKAGES=app,tools (nothing
    else of the repo on the path) in a venv that has only treys, as the machine's has
    (requirements-cloud.txt), against a Rust agent (lbr-call) in the file's place, at a few
    deals and hands. Every step runs, B0 makes no illegal move, and the commands import the
    module built here (the one installed for the tests isn't in that venv)."""
    from tools.cloud import control, settings

    pins, wrong = settings.pinned_requirements(os.path.join(HERE, "..", "requirements-cloud.txt"))
    assert wrong == [] and [(n, v) for n, v, _h in pins] == [("treys", "0.1.8")]
    environ = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    venv = tmp_path / "venv"
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(venv)], check=True)
    python = str(venv / "bin" / "python")
    site = subprocess.run([python, "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"],
                          check=True, capture_output=True, text=True, env=environ).stdout.strip()
    treys = importlib.util.find_spec("treys")
    shutil.copytree(os.path.dirname(treys.origin), os.path.join(site, "treys"))
    assert subprocess.run([python, "-c", "import pokerscribe_engine"], capture_output=True,
                          env=environ).returncode != 0

    class Packages:
        def python_packages(self):
            return ["app", "tools"]

    shipped = tmp_path / "python"
    for name, src in control.python_file_list(Packages()):
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    assert (shipped / "tools" / "b0_arena.py").exists()
    assert not (shipped / "tools" / "phase8_gate" / "tests").exists()
    c, folder, env = setup(tmp_path / "run")
    cargo = shutil.which("cargo")
    assert cargo, "cargo is not installed"
    c["scripts"] = gate2()["scripts"]
    c["agent"] = "lbr-call"
    c["bindings"].update(source=os.path.join(REPO, "engine"), cargo=cargo, env={},
                         target_dir=str(tmp_path / "target"))
    with open(c["memory"]["meminfo"], "w") as f:
        f.write(open("/proc/meminfo").read())
    c["memory"].update(arena_process_gb=0.1, strategy_gb=0.1, table_worker_gb=0.1, reserve_gb=0.1)
    c["arena"].update(processes=2, sizing={"deals": 4, "seed": 8201}, edge=1e9, round_to=2,
                      at_least=4)
    c["tables"].update(hands=12, jobs=2, judged=["heldout", "regulars"], reported=["stations"])
    cfg = tmp_path / "gate2.json"
    cfg.write_text(json.dumps(c))
    work = tmp_path / "work"
    work.mkdir()
    p = subprocess.run([python, "-m", "tools.phase8_gate.g4", "--config", str(cfg),
                        "--checkpoint-dir", folder, "--tick", "0.2"], cwd=str(work),
                       env=dict(environ, PYTHONPATH=str(shipped)), capture_output=True,
                       text=True, timeout=1200)
    assert p.returncode == 0, p.stderr[-3000:]
    s = json.load(open(os.path.join(folder, g4.SUMMARY)))
    assert s["complete"] and s["g4"] in ("passed", "failed")
    assert s["arena"]["n"]["deals"] == 4
    for key in ("run", "repeat"):
        f = s["arena"][key]
        assert f["deals"] == 4 and f["agent"] == "lbr-call" and f["illegal_actions"] == 0
        assert s["tables"][key]["pooled"]["hands"] == 2 * 12
    assert s["reported"]["one_b0_among_five"]["agent"] == "b0"
    assert s["b0"]["instructions"] > 0 and s["b0"]["illegal"] == {}
    assert s["compare_counts"]["tables-8501-heldout"]["unreplayable"] == 0
    gate = json.load(open(os.path.join(folder, g4.GATE)))
    assert [x["seed"] for x in gate["pooled"]["parts"]] == [8301, 8302]
    t = json.load(open(os.path.join(folder, g4.table_name(8551, "regulars"))))
    assert t["hands"] == 12 and len(t["save"]["resampled"]) == 12
    rec = json.load(open(os.path.join(folder, g4.BINDINGS)))
    assert rec["command"][1:] == ["build", "--release", "--locked", "-p", "py", "--features",
                                  "python"]
    assert rec["python"] == python

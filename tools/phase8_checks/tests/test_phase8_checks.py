"""Tests for Phase 8's checks (``tools/phase8_checks/job.py``): the configs against the
pre-registration (``docs/research/runs/phase8/CHECKS.md``) and the repo's own inputs, every
refusal, both jobs in order on stand-ins (``fake_checks_tools.py``): passing, failing early
(the steps after skipped), a sacrifice, the A5 choice and the A5 variants written again on a
new machine, a failed command, and SIGTERM with the restart; and the seed check
(``tools/phase8_checks/seeds.py``)."""
from __future__ import annotations

import copy
import importlib
import importlib.machinery
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.phase8_checks import job, seeds
from tools.phase8_gate.job import Refused, parse_lines

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_checks_tools.py")
PHASE8 = os.path.join(REPO, "docs", "research", "runs", "phase8")
GATE1 = os.path.join(PHASE8, "results", "gate1")
CAL = os.path.join(PHASE8, "results", "calibration")
M = 1_000_000
BASE = "strategy-1024000000.bps"
HELD_OUT = ["heldout", "regulars", "switchers", "wildcards"]


def config(kind: str) -> dict:
    with open(os.path.join(PHASE8, f"checks-{kind}.json")) as f:
        return json.load(f)


def real_inputs() -> tuple:
    with open(os.path.join(CAL, "stages.jsonl")) as f:
        stages = parse_lines(f.read())
    with open(os.path.join(GATE1, "gate-plan.json")) as f:
        plan = json.load(f)
    seats = []
    for k in range(6):
        with open(os.path.join(GATE1, f"gate-g3-1024M-t1-seat{k}.json")) as f:
            seats.append(json.load(f))
    return stages, plan, seats


def module_file() -> str:
    """The compiled pokerscribe_engine module installed for the tests (python.yml builds it),
    the file the fake cargo "builds" (as in tools/phase8_gate/tests/test_g4.py)."""
    spec = importlib.util.find_spec("pokerscribe_engine")
    assert spec is not None and spec.origin, "the Rust bindings are not installed"
    importlib.import_module("pokerscribe_engine")
    compiled = tuple(importlib.machinery.EXTENSION_SUFFIXES)
    for name in ("pokerscribe_engine.pokerscribe_engine", "pokerscribe_engine"):
        path = getattr(sys.modules.get(name), "__file__", None) or ""
        if path.endswith(compiled):
            return path
    raise AssertionError(f"no compiled pokerscribe_engine module under {spec.origin}")


# --- the configs and the plan ---------------------------------------------------------------------

def test_the_configs_hold_the_pre_registered_checks():
    """CHECKS.md: the base, the candidates, the sizes, the held-out tables, BR6's budget and
    every seed."""
    from tools import simulate
    it, a5 = config("iterations"), config("a5")
    for c in (it, a5):
        assert c["format"] == job.FORMAT and c["base"] == 1024 * M
        assert c["agent"] == "blueprint:{file}" and c["scripts"] == {"compare": "tools/compare.py"}
        assert c["arena"]["deals"] == 3_000_000 and c["arena"]["z"] == 2.5
        assert c["arena"]["threads"] is None
        t = c["tables"]
        assert tuple(t["judged"]) == simulate.HELD_OUT_TABLES
        assert (t["hands"], t["jobs"], t["z"]) == (100_000, 8, 2.5)
        b = c["br6"]
        assert (b["divide"], b["round_to"], b["hands"], b["threads"]) == (6, M, M, None)
        assert (b["part1_train_seed"], b["part1_seconds"]) == (1, 600)
        assert c["memory"]["need_gb"] == 26.0
        with open(os.path.join(PHASE8, "gate2.json")) as f:
            assert c["bindings"] == json.load(f)["bindings"]
        files = "/opt/pscloud/bundle/files"
        assert c["inputs"] == {
            "stages": f"{files}/stages.jsonl", "gate_plan": f"{files}/gate1/gate-plan.json",
            "br6": [f"{files}/gate1/gate-g3-1024M-t1-seat{k}.json" for k in range(6)]}
    assert it["kind"] == "iterations" and it["candidates"] == [4096 * M, 2048 * M]
    assert a5["kind"] == "a5"
    assert a5["candidates"] == ["threshold:0.05", "threshold:0.1", "threshold:0.15", "purify"]
    assert a5["selection"] == {"deals": 500_000, "seed": 14501}
    got = {k: [it[k]["seed"], it[k]["repeat_seed"], a5[k]["seed"], a5[k]["repeat_seed"]]
           for k in ("arena", "tables")}
    assert got == {"arena": [14101, 14151, 14601, 14651], "tables": [14201, 14251, 14701, 14751]}
    assert [it["br6"][k] for k in ("train_seed", "repeat_train_seed", "value_seed",
                                   "repeat_value_seed")] == [14301, 14351, 14401, 14451]
    assert [a5["br6"][k] for k in ("train_seed", "repeat_train_seed", "value_seed",
                                   "repeat_value_seed")] == [14801, 14851, 14971, 14961]


def test_no_seed_is_used_twice_across_the_two_checks():
    used = seeds.config_seeds(config("iterations")) + seeds.config_seeds(config("a5"))
    numbers = [s for s, _role in used]
    assert len(numbers) == len(set(numbers)) == 2 * (6 + 12) + 1
    assert all(14101 <= s <= 14999 for s in numbers)


def test_the_plan_follows_from_the_repos_inputs():
    """The base is part 1's certified file with part 1's sha256; BR6 trains a sixth of part
    1's iterations a seat (600 s on 64 threads against 1,024M, training seed 1)."""
    stages, plan, seats = real_inputs()
    for kind in ("iterations", "a5"):
        p = job.derive_plan(config(kind), stages, plan, seats)
        assert p["base"]["file"] == BASE
        assert p["base"]["part1_sha256"] == plan["sha256"][str(1024 * M)]
        assert p["br6"]["iterations"] == [460 * M, 199 * M, 254 * M, 482 * M, 470 * M, 459 * M]
        assert p["br6"]["part1_iterations"] == [s["respond"]["iterations"] for s in seats]
    p = job.derive_plan(config("iterations"), stages, plan, seats)
    assert [(c["id"], c["file"]) for c in p["candidates"]] == [
        ("4096M", "strategy-4096000000.bps"), ("2048M", "strategy-2048000000.bps")]
    assert all(c["bytes"] > 5_000_000_000 for c in p["candidates"])
    p = job.derive_plan(config("a5"), stages, plan, seats)
    assert [c["file"] for c in p["candidates"]] == [
        "a5-threshold-0.05.bps", "a5-threshold-0.1.bps", "a5-threshold-0.15.bps",
        "a5-purify.bps"]


@pytest.mark.parametrize("change, words", [
    (lambda c, p, s: c.update(base=256 * M), "part 1's certified"),
    (lambda c, p, s: c.update(candidates=[512 * M]), "not past the base"),
    (lambda c, p, s: c.update(candidates=[3000 * M]), "no stage"),
    (lambda c, p, s: c.update(candidates=[]), "empty"),
    (lambda c, p, s: c.update(candidates=[4096 * M, 4096 * M]), "repeat"),
    (lambda c, p, s: c["br6"]["iterations"].__setitem__(0, 461 * M), "divided by 6"),
    (lambda c, p, s: c["br6"].update(divide=5), "divided by 5"),
    (lambda c, p, s: s[2].update(seat=3), "seat file 2"),
    (lambda c, p, s: s[0].update(seconds=300), "trained 300"),
    (lambda c, p, s: s.pop(), "5 seat results"),
    (lambda c, p, s: p["sha256"].pop(str(1024 * M)), "no sha256"),
    (lambda c, p, s: c["tables"].update(seed=14101), "repeat one"),
    (lambda c, p, s: c.update(kind="other"), "kind"),
    (lambda c, p, s: c.update(format="phase8-checks/0"), "format"),
])
def test_a_plan_the_inputs_dont_give_is_refused(change, words):
    stages, plan, seats = real_inputs()
    c = config("iterations")
    change(c, plan, seats)
    with pytest.raises(Refused, match=words):
        job.derive_plan(c, stages, plan, seats)


@pytest.mark.parametrize("how", ["threshold:0", "threshold:1", "threshold:x", "pure",
                                 "threshold"])
def test_an_a5_candidate_post_process_would_refuse_is_refused(how):
    stages, plan, seats = real_inputs()
    c = config("a5")
    c["candidates"] = [how]
    with pytest.raises(Refused, match="purify or threshold"):
        job.derive_plan(c, stages, plan, seats)


def test_the_choice_and_the_verdicts():
    def sel(bb):
        return {"seed": 1, "reading": {"main": {"bb_per_100": bb, "se": 1.0, "z": bb},
                                       "deals": 10, "illegal_actions": 0}}
    order = ["a", "b", "c"]
    assert job.choose({"a": sel(0.5), "b": sel(1.5), "c": sel(1.5)}, order)["chosen"] == "b"
    assert job.choose({"a": sel(-0.5), "b": sel(0.0), "c": sel(-2)}, order)["chosen"] is None
    assert job.verdict("passed", "passed", "passed") == "passed"
    assert job.verdict("passed", "passed", "failed") == "sacrifice"
    assert job.verdict("failed", "pending", "pending") == "failed"
    assert job.verdict("passed", "failed", "pending") == "failed"
    assert job.verdict("passed", "pending", "pending") == "pending"
    t = job.br6_compare({"bb_per_100": 6.0, "se": 0.3}, {"bb_per_100": 5.0, "se": 0.4})
    assert t["passes"] and abs(t["base_minus_candidate"] - 1.0) < 1e-12 and abs(t["se"] - 0.5) < 1e-12
    assert not job.br6_compare({"bb_per_100": 5.0, "se": 0.3},
                               {"bb_per_100": 5.0, "se": 0.4})["passes"]


# --- the jobs on stand-ins ------------------------------------------------------------------------

def wrapper(path: str, kind: str, executable: bool = False) -> str:
    if executable:
        with open(path, "w") as f:
            f.write(f"#!/bin/sh\nexec {sys.executable} {FAKE} {kind} \"$@\"\n")
        os.chmod(path, 0o755)
    else:
        with open(path, "w") as f:
            f.write(f"import runpy, sys\nsys.argv = [{FAKE!r}, {kind!r}] + sys.argv[1:]\n"
                    f"runpy.run_path({FAKE!r}, run_name='__main__')\n")
    return path


def setup(tmp_path, kind: str, **changes) -> tuple:
    """D with stand-in strategy files, the inputs (stages.jsonl giving their sizes, part 1's
    plan and BR6 seats), a fake meminfo, and the config pointing at the stand-ins:
    (config, folder, env, engine)."""
    folder = tmp_path / "D"
    folder.mkdir(parents=True)
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    sizes = {}
    for its in (1024 * M, 2048 * M, 4096 * M):
        data = f"strategy {its}\n".encode()
        (folder / f"strategy-{its}.bps").write_bytes(data)
        sizes[its] = len(data)
    import hashlib
    (inputs / "stages.jsonl").write_text("".join(
        json.dumps({"event": "stage", "iterations": its, "strategy_bytes": n}) + "\n"
        for its, n in sizes.items()))
    digest = hashlib.sha256((folder / BASE).read_bytes()).hexdigest()
    (inputs / "gate-plan.json").write_text(json.dumps(
        {"last": 1024 * M, "sha256": {str(1024 * M): digest}}))
    for k in range(6):
        (inputs / f"seat{k}.json").write_text(json.dumps(
            {"file": 1024 * M, "seat": k, "train_seed": 1, "seconds": 600,
             "respond": {"iterations": 6 * M}}))
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       32000000 kB\nMemAvailable:   30000000 kB\n")
    tools = tmp_path / "tools"
    tools.mkdir()
    c = config(kind)
    c["inputs"] = {"stages": str(inputs / "stages.jsonl"),
                   "gate_plan": str(inputs / "gate-plan.json"),
                   "br6": [str(inputs / f"seat{k}.json") for k in range(6)]}
    c["scripts"] = {"compare": wrapper(str(tools / "compare.py"), "compare")}
    src = tmp_path / "engine"
    src.mkdir()
    c["bindings"].update(source=str(src), env={},
                         cargo=wrapper(str(tools / "cargo"), "cargo", executable=True))
    c["memory"]["meminfo"] = str(meminfo)
    c["br6"]["iterations"] = [M] * 6
    # Small seeds the fake reads BR6's run from: value seeds 100 after training seeds.
    c["br6"].update(train_seed=301, repeat_train_seed=351, value_seed=401, repeat_value_seed=451)
    c["tables"]["hands"] = 60
    for key, value in changes.items():
        c[key] = value
    engine = wrapper(str(tools / "blueprint"), "blueprint", executable=True)
    env = {"FAKE_CHECKS_LOG": str(tmp_path / "calls.jsonl"), "FAKE_CHECKS_MODULE": module_file(),
           "FAKE_CHECKS_PIDS": str(tmp_path / "pids.json")}
    return c, str(folder), env, engine


def calls(tmp_path) -> list:
    path = tmp_path / "calls.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def shape(c: dict) -> tuple:
    a = c["argv"]
    if c["tool"] == "cargo":
        return ("cargo", a[0])
    if c["tool"] == "compare":
        return ("compare", os.path.basename(a[0]), a[a.index("--tables") + 1],
                int(a[a.index("--seed") + 1]))
    cmd = a[0]
    if cmd == "table-match":
        files = [os.path.basename(x) for x in a[a.index("--strategies") + 1].split(",")]
        return ("arena", files[1], int(a[a.index("--deals") + 1]), int(a[a.index("--seed") + 1]))
    if cmd == "post-process":
        return ("post", a[a.index("--how") + 1])
    f = os.path.basename(a[a.index("--strategy") + 1])
    if cmd == "respond":
        return ("respond", f, int(a[a.index("--seat") + 1]), int(a[a.index("--seed") + 1]),
                int(a[a.index("--iterations") + 1]))
    return ("value", f, int(a[a.index("--seat") + 1]), int(a[a.index("--seed") + 1]))


def run_job(config_: dict, folder: str, env: dict, engine: str, hold: bool = False):
    cfg = os.path.join(os.path.dirname(folder), "config.json")
    with open(cfg, "w") as f:
        json.dump(config_, f)
    cmd = [sys.executable, "-m", "tools.phase8_checks.job", "--config", cfg, "--checkpoint-dir",
           folder, "--engine", engine, "--tick", "0.05"]
    if hold:
        return subprocess.Popen(cmd, cwd=REPO, env=dict(os.environ, **env),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p = subprocess.run(cmd, cwd=REPO, env=dict(os.environ, **env), capture_output=True,
                       text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


def summary(folder: str) -> dict:
    with open(os.path.join(folder, job.SUMMARY)) as f:
        return json.load(f)


def br6_calls(files, seeds_=((301, 401), (351, 451))) -> list:
    out = []
    for ts, vs in seeds_:
        for f in files:
            for k in range(6):
                out += [("respond", f, k, ts, M), ("value", f, k, vs + k)]
    return out


def tables(cand: str, seed: int) -> list:
    return [("compare", cand, t, seed) for t in HELD_OUT]


def test_the_iterations_job_measures_in_order_and_stops_measuring_a_failed_candidate(tmp_path):
    """4,096M passes everything; 2,048M fails the arena's run: its repeat, its tables and its
    BR6 are never run. The recommendation is 4,096M."""
    c, folder, env, engine = setup(tmp_path, "iterations")
    arena = {"strategy-2048000000.bps:14101": [1.0, 0.5]}
    rc, out, err = run_job(c, folder, dict(env, FAKE_CHECKS_ARENA=json.dumps(arena)), engine)
    assert rc == 0, err
    want = ([("cargo", "--version"), ("cargo", "build"),
             ("arena", "strategy-4096000000.bps", 3 * M, 14101),
             ("arena", "strategy-2048000000.bps", 3 * M, 14101),
             ("arena", "strategy-4096000000.bps", 3 * M, 14151)]
            + tables("strategy-4096000000.bps", 14201) + tables("strategy-4096000000.bps", 14251)
            + br6_calls([BASE, "strategy-4096000000.bps"]))
    assert [shape(x) for x in calls(tmp_path)] == want
    s = summary(folder)
    assert s["complete"] and s["candidates"]["4096M"]["verdict"] == "passed"
    assert s["candidates"]["2048M"]["verdict"] == "failed"
    assert s["candidates"]["2048M"]["arena"]["repeat"] is None
    assert s["recommendation"]["file"] == "4096M" and s["recommendation"]["passed"] == ["4096M"]
    for x in calls(tmp_path):
        if x["tool"] == "compare":
            a = x["argv"]
            assert a[a.index("--base") + 1] == f"blueprint:{os.path.join(folder, BASE)}"
            assert a[1] == "60" and a[a.index("--jobs") + 1] == "8"
    md = open(os.path.join(folder, job.SUMMARY_MD)).read()
    assert "4096M passed" in md and "## 2048M: failed" in md
    progress = [json.loads(x) for x in out.splitlines() if '"target_iterations"' in x]
    assert progress[-1]["iterations"] == progress[-1]["target_iterations"] == 1 + 3 + 8 + 24


def test_no_candidate_left_after_the_tables_runs_no_br6(tmp_path):
    c, folder, env, engine = setup(tmp_path, "iterations")
    figures = {"strategy-4096000000.bps:14201": -1.0, "strategy-2048000000.bps:14201": 0.0}
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_TABLES=json.dumps(figures)), engine)
    assert rc == 0, err
    got = [shape(x) for x in calls(tmp_path)]
    assert not [x for x in got if x[0] in ("respond", "value")]
    assert [x for x in got if x[0] == "compare"] == (tables("strategy-4096000000.bps", 14201)
                                                    + tables("strategy-2048000000.bps", 14201))
    s = summary(folder)
    assert {cid: v["verdict"] for cid, v in s["candidates"].items()} == {"4096M": "failed",
                                                                        "2048M": "failed"}
    assert s["recommendation"]["file"] == "1024M"
    assert "stays on 1024M" in s["recommendation"]["text"]


def test_stronger_but_easier_to_exploit_is_a_sacrifice_measured_to_the_end(tmp_path):
    """BR6 wins more against 4,096M in the run: it is still measured in the repeat, and the
    summary names it a sacrifice for Kevin, never a pass."""
    c, folder, env, engine = setup(tmp_path, "iterations")
    figures = {"strategy-4096000000.bps:301": 7.0}
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_BR6=json.dumps(figures)), engine)
    assert rc == 0, err
    got = [shape(x) for x in calls(tmp_path)]
    assert [x for x in got if x[0] in ("respond", "value")] == br6_calls(
        [BASE, "strategy-4096000000.bps", "strategy-2048000000.bps"])
    s = summary(folder)
    assert s["candidates"]["4096M"]["verdict"] == "sacrifice"
    assert s["candidates"]["2048M"]["verdict"] == "passed"
    r = s["recommendation"]
    assert r["file"] == "2048M" and r["sacrifices"] == ["4096M"]
    assert "Sacrifice for Kevin" in r["text"] and "Manager Fred" in r["text"]


def test_the_a5_job_chooses_on_the_selection_and_judges_only_the_choice(tmp_path):
    c, folder, env, engine = setup(tmp_path, "a5")
    arena = {"a5-threshold-0.05.bps:14501": [0.4, 0.5], "a5-threshold-0.1.bps:14501": [1.2, 0.5],
             "a5-threshold-0.15.bps:14501": [0.9, 0.5], "a5-purify.bps:14501": [-3.0, 0.5]}
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_ARENA=json.dumps(arena)), engine)
    assert rc == 0, err
    hows = c["candidates"]
    files = [f"a5-{h.replace(':', '-')}.bps" for h in hows]
    chosen = "a5-threshold-0.1.bps"
    want = ([("cargo", "--version"), ("cargo", "build")]
            + [("post", h) for h in hows]
            + [("arena", f, 500_000, 14501) for f in files]
            + [("arena", chosen, 3 * M, 14601), ("arena", chosen, 3 * M, 14651)]
            + tables(chosen, 14701) + tables(chosen, 14751) + br6_calls([BASE, chosen]))
    assert [shape(x) for x in calls(tmp_path)] == want
    s = summary(folder)
    assert s["selection"]["chosen"] == "threshold-0.1" and s["judged"] == ["threshold-0.1"]
    assert s["candidates"]["threshold-0.1"]["verdict"] == "passed"
    assert "Mark 4's search (leaf tables, ranges) keeps the file as trained" in \
        s["recommendation"]["text"]
    assert s["post"]["purify"]["changed"] == 400
    for f in files:
        assert os.path.exists(os.path.join(folder, f))


def test_a5_ends_at_the_choice_when_no_variant_is_above_0(tmp_path):
    c, folder, env, engine = setup(tmp_path, "a5")
    arena = {f"a5-{h.replace(':', '-')}.bps:14501": [-0.5, 0.5] for h in c["candidates"]}
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_ARENA=json.dumps(arena)), engine)
    assert rc == 0, err
    got = [shape(x) for x in calls(tmp_path)]
    assert got[-1] == ("arena", "a5-purify.bps", 500_000, 14501) and len(got) == 2 + 4 + 4
    s = summary(folder)
    assert s["complete"] and s["judged"] == [] and s["selection"]["chosen"] is None
    assert "A5 fails" in s["recommendation"]["text"]


def test_a_new_machine_writes_the_variants_again_and_checks_them(tmp_path):
    """The variants are not uploaded: on a new machine the job writes the chosen one again
    when it needs it, and refuses if the bytes are not the same."""
    c, folder, env, engine = setup(tmp_path, "a5")
    marker = tmp_path / "fail"
    marker.write_text("")
    fail = dict(env, FAKE_CHECKS_FAIL=f"compare:{marker}")
    rc, _out, err = run_job(c, folder, fail, engine)
    assert rc == 1, err
    chosen = os.path.join(folder, "a5-threshold-0.05.bps")
    for name in os.listdir(folder):
        if name.startswith("a5-"):
            os.unlink(os.path.join(folder, name))
    first = len(calls(tmp_path))
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_POST_SALT="other"), engine)
    assert rc == 2 and "not the file written at the first start" in err
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    again = [shape(x) for x in calls(tmp_path)[first:]]
    assert again.count(("post", "threshold:0.05")) == 2
    assert ("post", "purify") not in again
    assert os.path.exists(chosen) and summary(folder)["complete"]


def test_a_failed_command_exits_1_and_the_restart_goes_on(tmp_path):
    c, folder, env, engine = setup(tmp_path, "iterations")
    marker = tmp_path / "fail"
    marker.write_text("")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_FAIL=f"respond:{marker}"), engine)
    assert rc == 1 and "respond exited with status 3" in err
    before = [shape(x) for x in calls(tmp_path)]
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    after = [shape(x) for x in calls(tmp_path)][len(before):]
    # The bindings are kept; only BR6 is left, from the seat that failed.
    assert after[0] == ("respond", BASE, 0, 301, M) and after[0] == before[-1]
    assert not [x for x in after if x[0] in ("cargo", "arena", "compare")]


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().split()[2] != "Z"
    except OSError:
        return True


def test_sigterm_kills_the_command_and_the_restart_runs_what_is_left(tmp_path):
    for tool, step in (("respond", "br6"), ("compare", "tables")):
        sub = tmp_path / tool
        sub.mkdir()
        c, folder, env, engine = setup(sub, "iterations")
        marker = sub / "hold"
        marker.write_text("")
        p = run_job(c, folder, dict(env, FAKE_CHECKS_HOLD=f"{tool}:{marker}"), engine, hold=True)
        pids = sub / "pids.json"
        deadline = time.time() + 60
        while not pids.exists() and time.time() < deadline:
            time.sleep(0.05)
        assert pids.exists(), p.communicate(timeout=10)
        time.sleep(0.2)
        (held,) = json.loads(pids.read_text())
        assert alive(held)
        p.send_signal(signal.SIGTERM)
        out, err = p.communicate(timeout=30)
        assert p.returncode == 75, err
        assert "stopped on SIGTERM" in out
        deadline = time.time() + 10
        while alive(held) and time.time() < deadline:
            time.sleep(0.05)
        assert not alive(held)
        assert not os.path.exists(os.path.join(folder, "checks"))
        first = calls(sub)
        rc, _out, err = run_job(c, folder, env, engine)
        assert rc == 0, err
        again = [shape(x) for x in calls(sub)[len(first):]]
        assert again[0] == shape(first[-1])
        assert summary(folder)["complete"]


def test_refusals(tmp_path):
    c, folder, env, engine = setup(tmp_path / "a", "iterations")
    os.unlink(os.path.join(folder, "strategy-4096000000.bps"))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "strategy-4096000000.bps is not in" in err

    c, folder, env, engine = setup(tmp_path / "b", "iterations")
    with open(os.path.join(folder, BASE), "wb") as f:
        f.write(b"strategy 1024000001\n")
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "not the file part 1 measured" in err

    c, folder, env, engine = setup(tmp_path / "c", "iterations")
    c["memory"]["need_gb"] = 40.0
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "needs 40.0 GB" in err

    c, folder, env, engine = setup(tmp_path / "d", "iterations")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_ARENA=json.dumps(
        {"strategy-4096000000.bps:14101": [-1.0, 0.5]})), engine)
    assert rc == 0, err
    changed = copy.deepcopy(c)
    changed["arena"]["deals"] = 4 * M
    rc, _out, err = run_job(changed, folder, env, engine)
    assert rc == 2 and "another config" in err
    with open(os.path.join(folder, "strategy-2048000000.bps"), "wb") as f:
        f.write(b"strategy 2048000001\n")
    os.unlink(os.path.join(folder, job.SUMMARY))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "not the ones measured at the first start" in err


# --- the seed check -------------------------------------------------------------------------------

def test_the_seed_check_finds_a_seed_as_a_whole_number_only(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.md").write_text("seed 14101 here\nnot 141010 or 3.14101 or 14101.5\n")
    (repo / "own.json").write_text('{"seed": 14151}\n')
    (repo / "b.txt").write_text("14,151 hands\n")
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"],
                   cwd=repo, check=True)
    found = seeds.find(str(repo), ["HEAD"], [(14101, "arena"), (14151, "arena repeat"),
                                            (14999, "none")], exclude=("own.json",))
    assert found == {14101: ["HEAD:a.md:1"]}


# --- the tools/cloud settings -----------------------------------------------------------------------

@pytest.mark.parametrize("kind, budget, cap, reused", [
    ("iterations", 4.40, 5.0, [1024 * M, 2048 * M, 4096 * M]),
    ("a5", 2.85, 3.0, [1024 * M]),
])
def test_the_settings_examples(tmp_path, kind, budget, cap, reused):
    """docs/research/runs/phase8/cloud-checks-<kind>.env.example: a run of its own on an 8-vCPU
    machine with 32 GB, its own cap within what Kevin approved (refused without one), part 1's
    prices for the disk, the config's inputs where TRAINER_FILES puts them, exactly the files it
    needs reused, every result and the bindings as artifacts (never a strategy file or a
    variant), BR6's memory on the machine, and a job of the standard library and the gate's and
    the calibration's jobs."""
    import ast
    import fnmatch
    from tools.cloud import control, settings
    from tools.cloud import supervisor as sup
    from tools.calibration.job import stage_name
    with open(os.path.join(PHASE8, f"cloud-checks-{kind}.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(PHASE8, "cloud-gate2.env.example"), encoding="utf-8") as f:
        gate2 = settings.parse_env_file(f.read())
    c = config(kind)
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == values["BUCKET"] == values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text and "\u2014" not in text
    assert float(values["BUDGET_USD"]) == budget <= cap
    assert values["RUN_NAME"] == f"six-lean-1-checks-{kind}"
    assert values["MACHINE_TYPE"] == "c4a-standard-8"
    same = ("REGION", "ZONE", "ZONES", "PROVISIONING", "PREEMPTION_NOTICE_SECONDS",
            "SPOT_IP_PRICE_PER_HOUR", "DISK_PRICE_PER_GB_MONTH", "DISK_IOPS_PRICE_PER_MONTH",
            "DISK_THROUGHPUT_PRICE_PER_MONTH", "DISK_TYPE", "BUDGET_MARGIN_MINUTES",
            "TRAINER_MODE", "TRAINER_CARGO_BIN", "TRAINER_CARGO_PACKAGE",
            "TRAINER_PYTHON_PACKAGES", "TRAINER_PYTHON_REQUIREMENTS", "TRAINER_PYTHON_INDEXES",
            "CHECKPOINT_PATTERN", "KEEP_CHECKPOINTS")
    assert {k: values[k] for k in same} == {k: gate2[k] for k in same}
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200,docs/",
                       f"TRAINER_FILES={tables},{REPO}/docs/")
              .replace(",docs/research/runs/phase8/results/gate1",
                       f",{REPO}/docs/research/runs/phase8/results/gate1")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={REPO}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled.replace(f"BUDGET_USD={values['BUDGET_USD']}\n", "BUDGET_USD=\n"))
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled)
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == []
    assert s.problems(for_launch=True) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.phase8_checks.job"
    shipped = {name for name, _src in control.python_file_list(s)}
    for name in ("python/tools/phase8_checks/job.py", "python/tools/phase8_gate/g4.py",
                 "python/tools/phase8_gate/job.py", "python/tools/calibration/job.py",
                 "python/tools/compare.py", "python/tools/simulate.py",
                 "python/app/poker/advice.py"):
        assert name in shipped, name
    assert not any("/tests/" in n for n in shipped)
    # The config's inputs are where TRAINER_FILES puts them.
    names = {os.path.basename(p.rstrip("/")) for p in s.trainer_files()}
    assert names == {"k200", "stages.jsonl", "gate1"}
    refs = settings.bundle_file_refs(os.path.join(PHASE8, f"checks-{kind}.json"))
    assert refs == sorted([c["inputs"]["stages"], c["inputs"]["gate_plan"]] + c["inputs"]["br6"])
    for ref in refs:
        rest = ref[len(settings.VM_FILES) + 1:]
        local = (os.path.join(CAL, rest) if rest == "stages.jsonl"
                 else os.path.join(PHASE8, "results", rest))
        assert os.path.isfile(local), ref
    assert s.reuse_artifacts == [{"run": "six-lean-1", "pattern": stage_name(its)}
                                 for its in reused]
    results = [job.JOB, job.PLAN, job.PEAKS, job.MEMORY, job.BINDINGS, job.CHOICE, job.SUMMARY,
               job.SUMMARY_MD, job.PREFIX + c["bindings"]["module"], job.post_name("purify"),
               job.select_name("purify"), job.arena_name("4096M", True),
               job.table_name(14201, "4096M", "heldout"), job.br6_name("1024M", 14301, 5)]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for name in [stage_name(its) for its in reused] + [
            job.post_file("purify"), "response.bps", "save.json", "pokerscribe_engine.abi3.so"]:
        assert not any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
    assert sup.is_temporary(f".{job.SUMMARY}.tmp")
    # BR6's peak in part 1, and the job's own check, within TRAINER_MEMORY_GB and the machine.
    with open(os.path.join(GATE1, "gate-peaks.json")) as f:
        peaks = json.load(f)
    br6 = max(max(v) for k, v in peaks.items() if k.startswith("g3-1024M")) / 1e9
    assert br6 < c["memory"]["need_gb"] <= float(s.TRAINER_MEMORY_GB) <= \
        0.9 * s.machine_memory_gb()
    disk = s.disk_needed_gb() + 5.9 * (len(reused) + 1 + (4 if kind == "a5" else 0))
    assert disk <= float(s.DISK_SIZE_GB)
    with open(job.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    ours = {"tools.calibration.job", "tools.phase8_gate", "tools.phase8_gate.job"}
    assert {"tools.calibration.job", "tools.phase8_gate.job"} <= imported
    assert {m.split(".")[0] for m in imported - ours} <= \
        set(sys.stdlib_module_names) | {"__future__"}

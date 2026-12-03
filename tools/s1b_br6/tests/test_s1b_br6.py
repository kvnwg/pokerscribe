"""Tests for BR6 on R0's purification (``tools/s1b_br6/job.py``): the config against the plan
(``docs/research/runs/s1b/br6_mark3/README.md``), R0's record and part 1's BR6; the figures; the
job in order on stand-ins (Phase 8's checks' ``fake_checks_tools.py``); every refusal; a failed
command; SIGTERM with the restart; a new machine writing the purified file again; and the
tools/cloud settings example."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.s1b_br6 import job

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(REPO, "tools", "phase8_checks", "tests", "fake_checks_tools.py")
RUN = os.path.join(REPO, "docs", "research", "runs", "s1b", "br6_mark3")
GATE1 = os.path.join(REPO, "docs", "research", "runs", "phase8", "results", "gate1")
M = 1_000_000
BASE = "strategy-1024000000.bps"
PURIFIED = "purified-strategy-1024000000.bps"


def config() -> dict:
    with open(os.path.join(RUN, "br6.json")) as f:
        return json.load(f)


# --- the config ------------------------------------------------------------------------------------

def test_the_config_holds_the_plan():
    """Mark 3 and R0's purified file by sha256 (runs/roadmap/r0.json), half of part 1's BR6
    training at each seat (training seed 1, 600 s a seat on 64 threads) rounded to a million,
    part 1's valuation size, BR6's memory, and the registered seeds."""
    c = config()
    job.check_config(c)
    with open(os.path.join(REPO, "docs", "research", "runs", "roadmap", "r0.json")) as f:
        r0 = json.load(f)
    assert c["base"] == {"file": BASE, "bytes": r0["base"]["bytes"], "sha256": r0["base"]["sha256"]}
    assert c["purified"] == {"file": PURIFIED, "how": "purify", "sha256": r0["file"]["sha256"]}
    seats = []
    for k in range(6):
        with open(os.path.join(GATE1, f"gate-g3-1024M-t1-seat{k}.json")) as f:
            seats.append(json.load(f))
    part1 = [s["respond"]["iterations"] for s in seats]
    assert all(s["seat"] == k and s["train_seed"] == 1 and s["seconds"] == 600
               for k, s in enumerate(seats))
    assert c["part1"]["iterations"] == part1
    assert c["br6"]["iterations"] == [round(i / 2 / M) * M for i in part1]
    assert c["br6"]["hands"] == seats[0]["hands"] == M and c["br6"]["threads"] is None
    mean = sum(s["value_bb_per_100"] for s in seats) / 6
    assert abs(c["part1"]["bb_per_100"] - mean) < 1e-4
    peak = max(s["respond_peak_resident_bytes"] for s in seats) / 1e9
    assert peak < c["memory"]["need_gb"]
    with open(os.path.join(REPO, "docs", "research", "seeds.json")) as f:
        alloc = {a["name"]: a for a in json.load(f)["allocations"]}["s1b-br6-mark3"]
    assert alloc["seeds"] == c["seed_range"]


@pytest.mark.parametrize("change, words", [
    (lambda c: c.update(format="other"), "format"),
    (lambda c: c["base"].update(sha256="0" * 63), "64 hex"),
    (lambda c: c["purified"].update(sha256=c["base"]["sha256"]), "the same"),
    (lambda c: c["purified"].update(how="threshold:0.1"), "not purify"),
    (lambda c: c["br6"].update(iterations=[M] * 5), "each of 6 seats"),
    (lambda c: c["br6"]["runs"][1].update(train_seed=c["br6"]["runs"][0]["train_seed"]),
     "used twice"),
    (lambda c: c["br6"]["runs"][1].update(value_seed=c["br6"]["runs"][0]["value_seed"] + 3),
     "used twice"),
    (lambda c: c["br6"]["runs"][1].update(value_seed=c["seed_range"][1]), "outside"),
    (lambda c: c["br6"]["runs"].reverse(), "run and repeat"),
])
def test_a_malformed_config_is_refused(change, words):
    c = config()
    change(c)
    with pytest.raises(job.Refused, match=words):
        job.check_config(c)


def test_the_steps_alternate_the_files_seat_by_seat():
    steps = job.steps_of(config())
    assert len(steps) == 24
    assert steps[:4] == [("run", "base", 0), ("run", "purified", 0), ("run", "base", 1),
                         ("run", "purified", 1)]
    assert steps[12] == ("repeat", "base", 0)


# --- the figures -----------------------------------------------------------------------------------

def seat(run, fid, k, x, se=0.5):
    return {"run": run, "file": fid, "seat": k, "value_bb_per_100": x, "value_se": se}


def test_the_figures():
    res = {}
    for k in range(6):
        res[("run", "base", k)] = seat("run", "base", k, 6.0 + k)
        res[("run", "purified", k)] = seat("run", "purified", k, 7.0 + k)
    for k in range(3):
        res[("repeat", "base", k)] = seat("repeat", "base", k, 6.0)
        res[("repeat", "purified", k)] = seat("repeat", "purified", k, 9.0)
    res[("repeat", "base", 3)] = seat("repeat", "base", 3, 6.0)
    f = job.figures(res, ["run", "repeat"])
    run, rep = f["runs"]["run"], f["runs"]["repeat"]
    assert run["base"]["bb_per_100"] == pytest.approx(8.5)
    assert run["base"]["se"] == pytest.approx(0.5 / 6 ** 0.5)
    d = run["difference"]
    assert d["bb_per_100"] == pytest.approx(1.0) and d["complete"]
    assert d["se"] == pytest.approx((0.5 ** 2 * 2) ** 0.5 / 6 ** 0.5)
    # The repeat: four base seats, three purified; only paired seats count, and an incomplete
    # run is neither a BR6 figure nor pooled.
    assert rep["base"] is None and rep["purified"] is None
    assert rep["difference"]["seats"] == [0, 1, 2] and not rep["difference"]["complete"]
    assert f["pooled"]["runs"] == 1 and f["pooled"]["bb_per_100"] == pytest.approx(1.0)
    assert f["pooled"]["se"] == f["pooled"]["se_valuations"] == pytest.approx(d["se"])
    assert f["pooled"]["rises_with_p"] and f["pooled"]["credibly_more_exploitable"]
    assert "agreement_z" not in f


def test_runs_that_disagree_widen_the_reading():
    """Two complete runs whose differences are +1 and +3: the reading's SE is half their gap,
    1.0, not the valuations' 0.08, so +2.0 is z 2.0: credibly above 0 (K5's 1.96), short of
    2.5 SE."""
    res = {}
    for run, gap in (("run", 1.0), ("repeat", 3.0)):
        for k in range(6):
            res[(run, "base", k)] = seat(run, "base", k, 6.0, 0.2)
            res[(run, "purified", k)] = seat(run, "purified", k, 6.0 + gap, 0.2)
    f = job.figures(res, ["run", "repeat"])
    p = f["pooled"]
    assert p["bb_per_100"] == pytest.approx(2.0) and p["se"] == pytest.approx(1.0)
    assert p["se_valuations"] == pytest.approx(0.2 * 2 ** 0.5 / 6 ** 0.5 / 2 ** 0.5)
    assert p["z"] == pytest.approx(2.0)
    assert p["credibly_more_exploitable"] and not p["rises_with_p"]
    assert abs(f["agreement_z"]) > 1.96


# --- the job on stand-ins ----------------------------------------------------------------------------

def wrapper(path: str) -> str:
    with open(path, "w") as f:
        f.write(f"#!/bin/sh\nexec {sys.executable} {FAKE} blueprint \"$@\"\n")
    os.chmod(path, 0o755)
    return path


def fake_purified_sha(base: bytes, salt: str = "") -> str:
    """What fake_checks_tools.py's post-process writes for purify, as a sha256."""
    body = hashlib.sha256(base + b"purify" + salt.encode()).hexdigest()
    return hashlib.sha256(f"purify {body}\n".encode()).hexdigest()


def setup(tmp_path) -> tuple:
    """D with a stand-in Mark 3, a fake meminfo, and the config pointing at them, with the
    seeds the fake reads (value seeds 100 after training seeds): (config, folder, env, engine)."""
    folder = tmp_path / "D"
    folder.mkdir(parents=True)
    data = b"strategy 1024000000\n"
    (folder / BASE).write_bytes(data)
    meminfo = tmp_path / "meminfo"
    meminfo.write_text("MemTotal:       32000000 kB\nMemAvailable:   30000000 kB\n")
    c = config()
    c["base"].update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    c["purified"]["sha256"] = fake_purified_sha(data)
    c["memory"]["meminfo"] = str(meminfo)
    c["br6"]["iterations"] = [M] * 6
    c["br6"]["runs"] = [{"name": "run", "train_seed": 301, "value_seed": 401},
                        {"name": "repeat", "train_seed": 351, "value_seed": 451}]
    c["seed_range"] = [301, 456]
    engine = wrapper(str(tmp_path / "blueprint"))
    env = {"FAKE_CHECKS_LOG": str(tmp_path / "calls.jsonl"),
           "FAKE_CHECKS_PIDS": str(tmp_path / "pids.json")}
    return c, str(folder), env, engine


def run_job(cfg_: dict, folder: str, env: dict, engine: str, hold: bool = False):
    cfg = os.path.join(os.path.dirname(folder), "config.json")
    with open(cfg, "w") as f:
        json.dump(cfg_, f)
    cmd = [sys.executable, "-m", "tools.s1b_br6.job", "--config", cfg, "--checkpoint-dir",
           folder, "--engine", engine, "--tick", "0.05"]
    if hold:
        return subprocess.Popen(cmd, cwd=REPO, env=dict(os.environ, **env),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p = subprocess.run(cmd, cwd=REPO, env=dict(os.environ, **env), capture_output=True,
                       text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


def calls(tmp_path) -> list:
    path = tmp_path / "calls.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def shape(c: dict) -> tuple:
    a = c["argv"]
    if a[0] == "post-process":
        return ("post", os.path.basename(a[a.index("--strategy") + 1]), a[a.index("--how") + 1])
    f = os.path.basename(a[a.index("--strategy") + 1])
    if a[0] == "respond":
        return ("respond", f, int(a[a.index("--seat") + 1]), int(a[a.index("--seed") + 1]),
                int(a[a.index("--iterations") + 1]))
    return ("value", f, int(a[a.index("--seat") + 1]), int(a[a.index("--seed") + 1]),
            int(a[a.index("--hands") + 1]))


def summary(folder: str) -> dict:
    with open(os.path.join(folder, job.SUMMARY)) as f:
        return json.load(f)


def expected_calls() -> list:
    out = [("post", BASE, "purify")]
    for ts, vs in ((301, 401), (351, 451)):
        for k in range(6):
            for f in (BASE, PURIFIED):
                out += [("respond", f, k, ts, M), ("value", f, k, vs + k, M)]
    return out


def test_the_job_measures_in_order_and_summarizes(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    rc, out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    assert [shape(x) for x in calls(tmp_path)] == expected_calls()
    s = summary(folder)
    assert s["complete"] and s["sha256"]["purified"] == c["purified"]["sha256"]
    f = s["figures"]
    # The fake: BR6 wins 6 against strategy-1024000000.bps and 5 against anything else, plus
    # 0.01 a seat, SE 0.5 a seat.
    for run in ("run", "repeat"):
        r = f["runs"][run]
        assert r["base"]["bb_per_100"] == pytest.approx(6.025)
        assert r["purified"]["bb_per_100"] == pytest.approx(5.025)
        assert r["difference"]["bb_per_100"] == pytest.approx(-1.0)
    assert f["pooled"]["runs"] == 2 and not f["pooled"]["rises_with_p"]
    assert f["agreement_z"] == pytest.approx(0.0)
    with open(os.path.join(folder, job.SUMMARY_MD)) as fh:
        md = fh.read()
    assert "Complete: yes" in md and "\u2014" not in md
    progress = [json.loads(x) for x in out.splitlines() if '"target_iterations"' in x]
    assert progress[-1]["iterations"] == progress[-1]["target_iterations"] == 25
    # Done: a start after the end measures nothing.
    n = len(calls(tmp_path))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err and len(calls(tmp_path)) == n
    assert not os.path.exists(os.path.join(folder, job.SCRATCH))


def test_refusals(tmp_path):
    c, folder, env, engine = setup(tmp_path / "a")
    os.unlink(os.path.join(folder, BASE))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and f"{BASE} is not in" in err

    c, folder, env, engine = setup(tmp_path / "b")
    with open(os.path.join(folder, BASE), "wb") as f:
        f.write(b"strategy 1024000001\n")
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "not the config's base file" in err

    c, folder, env, engine = setup(tmp_path / "c")
    c["memory"]["need_gb"] = 40.0
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 2 and "needs 40.0 GB" in err

    # post-process writing another file than R0's: refused before any BR6.
    c, folder, env, engine = setup(tmp_path / "d")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_POST_SALT="x"), engine)
    assert rc == 2 and "not R0's" in err
    assert [shape(x)[0] for x in calls(tmp_path / "d")] == ["post"]
    assert not os.path.exists(os.path.join(folder, PURIFIED))

    # Another config on the same run.
    c, folder, env, engine = setup(tmp_path / "e")
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    changed = copy.deepcopy(c)
    changed["br6"]["hands"] = 2 * M
    rc, _out, err = run_job(changed, folder, env, engine)
    assert rc == 2 and "another config" in err


def test_a_new_machine_writes_the_purified_file_again_and_checks_it(tmp_path):
    c, folder, env, engine = setup(tmp_path)
    marker = tmp_path / "fail"
    marker.write_text("")
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_FAIL=f"respond-value:{marker}"),
                            engine)
    assert rc == 1, err
    os.unlink(os.path.join(folder, PURIFIED))        # a new machine: D without the scratch files
    first = len(calls(tmp_path))
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    again = [shape(x) for x in calls(tmp_path)[first:]]
    assert again[0] == ("post", BASE, "purify")
    assert again[1] == ("respond", BASE, 0, 301, M)  # the failed step, from its start
    assert summary(folder)["complete"]
    # Written again as another file: refused.
    os.unlink(os.path.join(folder, PURIFIED))
    os.unlink(os.path.join(folder, job.SUMMARY))
    rc, _out, err = run_job(c, folder, dict(env, FAKE_CHECKS_POST_SALT="y"), engine)
    assert rc == 2 and "not R0's" in err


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
    c, folder, env, engine = setup(tmp_path)
    marker = tmp_path / "hold"
    marker.write_text("")
    p = run_job(c, folder, dict(env, FAKE_CHECKS_HOLD=f"respond:{marker}"), engine, hold=True)
    pids = tmp_path / "pids.json"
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
    assert not os.path.exists(os.path.join(folder, job.SCRATCH))
    assert not os.path.exists(os.path.join(folder, job.br6_name("run", "base", 0)))
    first = calls(tmp_path)
    rc, _out, err = run_job(c, folder, env, engine)
    assert rc == 0, err
    again = [shape(x) for x in calls(tmp_path)[len(first):]]
    assert again[0] == shape(first[-1]) == ("respond", BASE, 0, 301, M)
    assert [shape(x) for x in first[:-1] + calls(tmp_path)[len(first):]] == expected_calls()
    assert summary(folder)["complete"]


# --- the tools/cloud settings ----------------------------------------------------------------------

def test_the_settings_example(tmp_path):
    """cloud-s1b-br6.env.example: a run of its own on the 64-core machine, a cap under Kevin's
    small-run rule (refused without one), Mark 3 reused, every result as an artifact (never a
    strategy file, the purified file or a response), BR6's memory on the machine, and a job of
    the standard library."""
    import ast
    import fnmatch
    from tools.cloud import settings
    from tools.cloud import supervisor as sup
    with open(os.path.join(RUN, "cloud-s1b-br6.env.example"), encoding="utf-8") as f:
        text = f.read()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == values["BUCKET"] == values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text and "\u2014" not in text
    assert float(values["BUDGET_USD"]) <= 5.0
    assert values["RUN_NAME"] == "six-lean-1-s1b-br6"
    assert values["MACHINE_TYPE"] == "c4a-highcpu-64"
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}")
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
    assert s.TRAINER_PYTHON_MODULE == "tools.s1b_br6.job"
    assert s.reuse_artifacts == [{"run": "six-lean-1", "pattern": BASE}]
    results = [job.JOB, job.PLAN, job.POST, job.PEAKS, job.SUMMARY, job.SUMMARY_MD,
               job.br6_name("run", "base", 0), job.br6_name("repeat", "purified", 5)]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for name in (BASE, PURIFIED, "response.bps", job.SCRATCH):
        assert not any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
    assert sup.is_temporary(f".{job.SUMMARY}.tmp")
    c = config()
    assert c["memory"]["need_gb"] <= float(s.TRAINER_MEMORY_GB) <= 0.9 * s.machine_memory_gb()
    assert s.disk_needed_gb() + 3 * 5.9 <= float(s.DISK_SIZE_GB)
    with open(job.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    ours = {"tools.calibration.job", "tools.phase8_gate.g4", "tools.phase8_gate.job"}
    assert imported - ours <= set(sys.stdlib_module_names) | {"__future__"}

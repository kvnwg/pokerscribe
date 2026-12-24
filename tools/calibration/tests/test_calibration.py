"""Tests for the Phase 8 calibration job (``tools/calibration/job.py``) against a fake
``blueprint`` binary (``fake_blueprint.py``): every step in order, the stops (the stage and the
hours), SIGTERM in the training and in a scratch step, restarts, refusals, and the readings.
No real engine runs here."""
from __future__ import annotations

import copy
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.calibration import job as jobmod
from tools.cloud.supervisor import parse_progress

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = os.path.join(HERE, "fake_blueprint.py")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
M = 1_000_000
# The fake trainer's speed in these tests unless a test sets its own: training to the 4,096M
# stop stage takes about 0.4 s (the CI job has a time limit).
FAST = {"FAKE_IPS": "1e10"}

TRAINER = {"spec": {"players": 6, "stack_bb": 100, "menu": "six-lean",
                    "abstraction": "/opt/pscloud/bundle/files/k200",
                    "training": {"seed": 1, "threads": 64, "compact_scale": 100.0,
                                 "regret_floor": -3100000.0, "linear": [7000000, 280000000],
                                 "pruning": {"warmup": 140000000, "threshold": -3000000.0,
                                             "probability": 0.95}}},
           "until": 32768 * M, "every_minutes": 0.005,
           "strategies": {"first": 16 * M, "factor": 2}, "huge_pages": True}

CAL = {"format": "phase8-calibration/1", "trainer_config": None,
       "train": {"hours": 1.0, "stop_stage": 4096 * M},
       "resume": {"minutes": 0.004},
       "huge_pages": {"order": ["off", "on", "on", "off"], "minutes": 0.004},
       "scratch_every_minutes": 600,
       "arena": {"threads": 0, "identical": {"file": 64 * M, "deals": 5000, "seed": 8901},
                 "sizing": {"file": 64 * M, "against": 16 * M, "deals": 4000, "seed": 8001,
                            "edge": 3.0, "z": 2.5, "round_to": 1000, "at_least": 20000}},
       "br6": {"file": 64 * M, "seat": 0, "seconds": 600, "seed": 1, "value_hands": 1000000,
               "value_seed": 8401},
       "memory_limit_gb": 120, "stop_change": 0.08}

RESULTS = [jobmod.TRAIN, jobmod.RESUME, "calibration-abba-1-off.json",
           "calibration-abba-2-on.json", "calibration-abba-3-on.json",
           "calibration-abba-4-off.json", jobmod.ABBA, jobmod.IDENTICAL, jobmod.SIZING,
           jobmod.BR6, jobmod.SUMMARY, jobmod.SUMMARY_MD]


@pytest.fixture
def engine(tmp_path, monkeypatch):
    path = tmp_path / "blueprint"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
    path.chmod(0o755)
    for k in list(os.environ):
        if k.startswith("FAKE_"):
            monkeypatch.delenv(k)
    return str(path)


def setup(tmp_path, cal=None, trainer=None):
    """The trainer config and the calibration config in tmp_path; (config path, D)."""
    tpath = tmp_path / "trainer.json"
    tpath.write_text(json.dumps(trainer or TRAINER))
    c = copy.deepcopy(cal or CAL)
    c["trainer_config"] = str(tpath)
    cpath = tmp_path / "calibration.json"
    cpath.write_text(json.dumps(c))
    return str(cpath), str(tmp_path / "run")


def start(config, folder, engine, env=None, resume=False):
    cmd = [sys.executable, "-m", "tools.calibration.job", "--config", config,
           "--checkpoint-dir", folder, "--engine", engine, "--tick", "0.02"]
    if resume:
        cmd.append("--resume")
    return subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env={**os.environ, **FAST, **(env or {})})


def objects(text):
    return [json.loads(x) for x in text.splitlines() if x.startswith("{")]


def run(config, folder, engine, env=None, resume=False):
    p = start(config, folder, engine, env, resume)
    out, err = p.communicate(timeout=180)
    return p.returncode, objects(out), err


def wait_for(p, pred, timeout=60.0):
    """Read the job's stdout until a line matches ``pred``; the lines read."""
    seen = []
    end = time.time() + timeout
    while time.time() < end:
        line = p.stdout.readline()
        if not line:
            break
        if line.startswith("{"):
            obj = json.loads(line)
            seen.append(obj)
            if pred(obj):
                return seen
    raise AssertionError(f"not seen in time; last lines {seen[-5:]}")


def stop(p, timeout=30.0):
    """SIGTERM the job: its exit code, the seconds it took, and the rest of its output."""
    t0 = time.time()
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=timeout)
    return p.returncode, time.time() - t0, objects(out), err


def read(folder, name):
    with open(os.path.join(folder, name)) as f:
        return json.load(f)


def jsonl(folder, name):
    return jobmod.read_lines(os.path.join(folder, name))


# --- the whole calibration -----------------------------------------------------------------------

def test_the_calibration_runs_every_step_and_leaves_the_checkpoint_as_training_left_it(
        tmp_path, engine):
    config, d = setup(tmp_path)
    rc, out, err = run(config, d, engine)
    assert rc == 0, err
    for name in RESULTS + [jobmod.JOB, jobmod.PEAKS]:
        assert os.path.exists(os.path.join(d, name)), name
    assert not os.path.exists(os.path.join(d, jobmod.SCRATCH))
    assert sorted(n for n in os.listdir(d) if n.endswith(".ckpt")) == ["checkpoint.ckpt"]
    assert not [n for n in os.listdir(d) if n.endswith(".tmp")]

    # Training stopped right after the stop stage, by the stage; every stage up to it written.
    train = read(d, jobmod.TRAIN)
    assert train["stopped_by"] == "stage" and train["stage"] == 4096 * M
    stages = [16 * M * 2 ** k for k in range(9)]
    assert [s["iterations"] for s in jsonl(d, "stages.jsonl")] == stages
    assert all(os.path.exists(os.path.join(d, jobmod.stage_name(s))) for s in stages)
    assert not os.path.exists(os.path.join(d, jobmod.stage_name(8192 * M)))
    sessions = jsonl(d, "log.jsonl")
    assert sessions[-1]["stopped"] and sessions[-1]["to"] == train["iterations"] >= 4096 * M

    # D's checkpoint is the training's last save: the scratch steps resumed from it (a hard
    # link) and never changed it.
    ck = read(d, jobmod.CHECKPOINT)
    assert ck["iterations"] == train["iterations"]
    assert os.stat(os.path.join(d, jobmod.CHECKPOINT)).st_mtime <= train["finished_at"]
    for name in RESULTS[1:6]:
        part = read(d, name)
        assert part["checkpoint_iterations"] == train["iterations"]
        assert part["session_seconds"] >= 0.004 * 60
        assert part["peak_resident_bytes"] > 0
    assert [read(d, n)["huge_pages"] for n in RESULTS[2:6]] == [False, True, True, False]
    assert read(d, jobmod.RESUME)["huge_pages"] is True

    # Only the training's lines are the run's progress (the supervisor's reading); a scratch
    # step's are wrapped, so `watch` never sees its iterations.
    done_at = next(i for i, x in enumerate(out)
                   if x.get("event") == "step" and x.get("step") == "train"
                   and x.get("state") == "done")
    progress = [i for i, x in enumerate(out) if parse_progress(json.dumps(x)) is not None]
    assert progress and max(progress) < done_at
    wrapped = {x["step"] for x in out if "line" in x}
    assert {"resume", "abba-1-off", "abba-4-off", "arena-identical", "arena-sizing",
            "br6-respond", "br6-value"} <= wrapped
    assert out[-1] == {"event": "done", "summary": jobmod.SUMMARY}

    s = read(d, jobmod.SUMMARY)
    assert s["training"]["stopped_by"] == "stage"
    assert s["training"]["checkpoint_for_the_full_run"] == train["iterations"]
    assert s["training"]["speed"]["iterations_per_second"] > 0
    assert s["training"]["speed"]["states_per_iteration"] == pytest.approx(600.0)
    assert [x["stage"] for x in s["training"]["hours_to_later_stages"]] == \
        [8192 * M, 16384 * M, 32768 * M]
    assert s["huge_pages"]["kept"] is True
    assert [p["gain"] for p in s["huge_pages"]["pairs"]] == [pytest.approx(1.05, rel=0.2)] * 2
    # The fake's change is 0.5 (16M / n)^0.4: 0.0718 at 2,048M, the first at most 0.08.
    assert s["change"]["stop_rule_stops_at"] == 2048 * M
    assert s["change"]["falling_over_last_4"] is True
    assert s["change"]["mean_factor_a_stage"] == pytest.approx(0.5 ** 0.4)
    ident = s["arena"]["identical"]
    assert ident["agent"] == "1:strategy-64000000.bps" and ident["deals"] == 5000
    assert ident["unexplained_decisions"] == 0 and ident["illegal_actions"] == 0
    size = s["arena"]["sizing"]
    assert size["agent"] == "1:strategy-64000000.bps"
    # The fake's sd a deal: 460 bb/100 on the main figure, 285 on AIVAT.
    assert size["main"]["sd_per_deal"] == pytest.approx(460)
    assert size["main"]["gate_deals"] == 147_000        # (2.5 x 460 / 3)^2 = 146,944.4
    assert size["aivat"]["sd_per_deal"] == pytest.approx(285)
    assert size["aivat"]["gate_deals"] == 57_000        # (2.5 x 285 / 3)^2 = 56,406.25
    assert s["br6"]["value_bb_per_100"] == 150.0 and s["br6"]["value_se"] == 4.0
    assert s["br6"]["iterations_per_second"] == pytest.approx(150000)
    assert s["memory"]["over_limit"] is False
    md = open(os.path.join(d, jobmod.SUMMARY_MD), encoding="utf-8").read()
    assert "\u2014" not in md and "says stop at 2,048M" in md and "gate N 57,000" in md
    assert "| 4,096M |" in md and "150.00 ± 4.00 bb/100" in md
    assert "Kept for the full run (only if faster in both pairs): yes." in md


@pytest.mark.alone  # it measures time (pytest.ini)
def test_training_stops_at_the_hours_when_the_stage_is_further(tmp_path, engine):
    cal = copy.deepcopy(CAL)
    cal["train"]["hours"] = 1.5 / 3600
    config, d = setup(tmp_path, cal)
    rc, _, err = run(config, d, engine, env={"FAKE_IPS": "1.5e8"})
    assert rc == 0, err
    train = read(d, jobmod.TRAIN)
    assert train["stopped_by"] == "hours"
    assert 1.5 <= train["train_seconds"] < 3.5
    assert train["iterations"] < 4096 * M
    assert not os.path.exists(os.path.join(d, jobmod.stage_name(4096 * M)))
    assert read(d, jobmod.SUMMARY)["training"]["stopped_by"] == "hours"


def test_a_session_already_in_the_log_is_counted_once(tmp_path):
    """The trainer writes a session to the log, then says so. A look between the two used to
    count its seconds twice, and stopped the training early (seen on 24 Dec 2026)."""
    job = jobmod.Job.__new__(jobmod.Job)
    job.dir, job.cfg = str(tmp_path), {"train": {"stop_stage": 4096 * M, "hours": 10 / 3600}}

    def log(seconds):
        with open(tmp_path / "log.jsonl", "a") as f:
            f.write(json.dumps({"seconds": seconds}) + "\n")
    log(4.0)
    before = job.logged()                                  # its line is heard at 100
    assert job.trained(100.0, 103.0, before) is None       # 4 + 3
    log(3.0)                                               # the next session, its line not heard yet
    assert job.trained(100.0, 103.1, before) is None       # 7.1, not 10.1
    assert job.trained(103.2, 105.9, job.logged()) is None
    done = job.trained(103.2, 106.3, job.logged())
    assert done["stopped_by"] == "hours" and done["train_seconds"] == pytest.approx(10.1)
    log(9.0)                                               # what the log has always counts
    assert job.trained(103.2, 103.3, 7.0)["train_seconds"] == pytest.approx(16.0)


# --- stops and restarts --------------------------------------------------------------------------

@pytest.mark.alone  # the signal has to come within the 4 s the training takes (pytest.ini)
def test_sigterm_in_training_saves_and_the_restart_goes_on(tmp_path, engine):
    config, d = setup(tmp_path)
    env = {"FAKE_IPS": "1e9"}          # about 4 s to the stop stage: SIGTERM comes long before
    p = start(config, d, engine, env)
    wait_for(p, lambda x: isinstance(x.get("iterations"), int) and x["iterations"] >= 256 * M
             and "iterations_per_second" in x)
    rc, _, out, err = stop(p)
    assert rc == jobmod.EXIT_STOPPED, err
    assert {"event": "saved on SIGTERM"} in out
    sessions = jsonl(d, "log.jsonl")
    assert sessions[-1]["stopped"]
    assert read(d, jobmod.CHECKPOINT)["iterations"] == sessions[-1]["to"] < 4096 * M
    assert not os.path.exists(os.path.join(d, jobmod.TRAIN))
    rc, out, err = run(config, d, engine, env, resume=True)
    assert rc == 0, err
    assert any(x.get("event") == "resumed" and x.get("iterations") == sessions[-1]["to"]
               for x in out)
    sessions = jsonl(d, "log.jsonl")
    assert all(b["from"] == a["to"] for a, b in zip(sessions, sessions[1:]))
    assert read(d, jobmod.TRAIN)["stopped_by"] == "stage"


@pytest.mark.alone  # it measures time (pytest.ini)
def test_sigterm_in_a_scratch_step_kills_it_and_the_restart_runs_only_that_step(
        tmp_path, engine):
    config, d = setup(tmp_path)
    # The second ABBA part holds after loading; on SIGTERM it would take 20 s to save.
    env = {"FAKE_HOLD_IN": "abba-2-on", "FAKE_HOLD_SAVE_SECONDS": "20"}
    p = start(config, d, engine, env)
    wait_for(p, lambda x: x.get("step") == "abba-2-on" and x.get("line", {}).get("event")
             == "resumed")
    before = {n: os.stat(os.path.join(d, n)).st_mtime_ns
              for n in (jobmod.TRAIN, jobmod.RESUME, "calibration-abba-1-off.json",
                        jobmod.CHECKPOINT)}
    rc, seconds, _, err = stop(p)
    assert rc == jobmod.EXIT_STOPPED, err
    assert seconds < 10                 # killed, not left to save in its scratch folder
    assert not os.path.exists(os.path.join(d, jobmod.SCRATCH))
    assert not os.path.exists(os.path.join(d, "calibration-abba-2-on.json"))
    rc, out, err = run(config, d, engine, resume=True)
    assert rc == 0, err
    assert {n: os.stat(os.path.join(d, n)).st_mtime_ns for n in before} == before
    ran = {x["step"] for x in out if x.get("event") == "step" and x.get("state") == "running"}
    assert "train" not in ran and "resume" not in ran and "abba-1-off" not in ran
    assert {"abba-2-on", "abba-3-on", "abba-4-off", "br6"} <= ran


def test_a_finished_calibration_ends_at_once(tmp_path, engine):
    config, d = setup(tmp_path)
    assert run(config, d, engine)[0] == 0
    marker = tmp_path / "fail"
    marker.write_text("x")
    rc, out, err = run(config, d, engine, env={"FAKE_FAIL_ONCE": f"train:{marker}"},
                       resume=True)
    assert rc == 0, err
    assert out == [{"event": "done", "summary": jobmod.SUMMARY}]
    assert marker.exists()              # no engine command ran


def test_a_failed_command_exits_1_and_the_restart_runs_it_again(tmp_path, engine):
    config, d = setup(tmp_path)
    marker = tmp_path / "fail"
    marker.write_text("x")
    rc, _, err = run(config, d, engine, env={"FAKE_FAIL_ONCE": f"table-match:{marker}"})
    assert rc == 1
    assert "table-match exited with status 3" in err
    assert os.path.exists(os.path.join(d, jobmod.ABBA))
    assert not os.path.exists(os.path.join(d, jobmod.IDENTICAL))
    rc, _, err = run(config, d, engine, resume=True)
    assert rc == 0, err
    assert os.path.exists(os.path.join(d, jobmod.SUMMARY))


def test_another_config_or_trainer_config_is_refused(tmp_path, engine):
    config, d = setup(tmp_path)
    marker = tmp_path / "fail"
    marker.write_text("x")
    assert run(config, d, engine, env={"FAKE_FAIL_ONCE": f"train:{marker}"})[0] == 1
    assert os.path.exists(os.path.join(d, jobmod.JOB))
    cal = copy.deepcopy(CAL)
    cal["br6"]["seconds"] = 300
    other, _ = setup(tmp_path, cal)
    rc, _, err = run(other, d, engine)
    assert rc == 2 and "another config" in err
    trainer = copy.deepcopy(TRAINER)
    trainer["huge_pages"] = False
    other, _ = setup(tmp_path, trainer=trainer)
    rc, _, err = run(other, d, engine)
    assert rc == 2 and "another config" in err
    config, _ = setup(tmp_path)
    assert run(config, d, engine)[0] == 0


@pytest.mark.parametrize("change, message", [
    (lambda c: c["train"].update(stop_stage=5000 * M), "not one of the trainer config's stages"),
    (lambda c: c["huge_pages"].update(order=["off", "off", "on", "on"]), "ABBA"),
])
def test_a_config_that_cannot_run_as_planned_is_refused(tmp_path, engine, change, message):
    cal = copy.deepcopy(CAL)
    change(cal)
    config, d = setup(tmp_path, cal)
    rc, _, err = run(config, d, engine)
    assert rc == 2 and message in err
    assert not os.path.exists(os.path.join(d, jobmod.JOB))


def test_huge_pages_slower_in_one_pair_are_not_kept(tmp_path, engine):
    config, d = setup(tmp_path)
    rc, _, err = run(config, d, engine, env={"FAKE_SLOW_IN": "abba-3-on:1.3"})
    assert rc == 0, err
    abba = read(d, jobmod.ABBA)
    assert abba["pairs"][0]["gain"] > 1 > abba["pairs"][1]["gain"]
    assert abba["kept"] is False
    md = open(os.path.join(d, jobmod.SUMMARY_MD)).read()
    assert "Kept for the full run (only if faster in both pairs): no." in md


# --- the readings --------------------------------------------------------------------------------

def test_the_sizing_rule_is_b0_arenas_with_g1s_edge_and_minimum():
    from tools import b0_arena
    for sd in (50.0, 285.0, 460.0, 1234.5):
        assert jobmod.deals_needed(sd, 3.0, 2.5) == b0_arena.deals_needed(sd, 3.0, 2.5)
        assert jobmod.deals_needed(sd, 10.0, 2.5) == b0_arena.deals_needed(sd, 10.0, 2.5)
    assert jobmod.gate_deals(56_407, 1000, 20_000) == 57_000
    assert jobmod.gate_deals(57_000, 1000, 20_000) == 57_000
    assert jobmod.gate_deals(3_100, 1000, 20_000) == 20_000
    # Phase 6's B0 rule, as b0_arena has it: at least 10,000.
    for n in (1, 9_999, 10_001, 23_456):
        assert jobmod.gate_deals(n, 1000, 10_000) == b0_arena.gate_deals(n)


def test_the_change_curve_reading():
    rows = [{"event": "stage", "iterations": 16 * M, "change": None},
            {"event": "stage", "iterations": 32 * M, "change": 0.4},
            {"event": "stage", "iterations": 64 * M, "change": 0.2},
            {"event": "stage", "iterations": 64 * M, "change": 0.2},     # a resume wrote it twice
            {"event": "stage", "iterations": 128 * M, "change": 0.1},
            {"event": "stage", "iterations": 256 * M, "change": 0.07}]
    c = jobmod.change_curve(rows, 0.08)
    assert [r["iterations"] for r in c["stages"]] == [16 * M, 32 * M, 64 * M, 128 * M, 256 * M]
    assert c["stages"][2]["factor"] == pytest.approx(0.5)
    assert c["stop_rule_stops_at"] == 256 * M
    assert c["falling_over_last_4"] is True
    rows[-1]["change"] = 0.11
    c = jobmod.change_curve(rows, 0.08)
    assert c["stop_rule_stops_at"] is None and c["falling_over_last_4"] is False
    assert jobmod.change_curve(rows[:3], 0.08)["falling_over_last_4"] is None


def test_abba_and_speed_readings():
    parts = [{"mode": "off", "iterations_per_second": 100.0},
             {"mode": "on", "iterations_per_second": 110.0},
             {"mode": "on", "iterations_per_second": 108.0},
             {"mode": "off", "iterations_per_second": 99.0}]
    r = jobmod.abba_reading(parts)
    assert [p["gain"] for p in r["pairs"]] == [pytest.approx(1.1), pytest.approx(108 / 99)]
    assert r["kept"] is True
    parts[2]["iterations_per_second"] = 98.0
    assert jobmod.abba_reading(parts)["kept"] is False
    # A short session and a long one: the speed over both is iterations over busy time.
    s = jobmod.session_speed([
        {"from": 0, "to": 1000, "iterations_per_second": 100.0, "nodes_per_second": 6e4},
        {"from": 1000, "to": 10000, "iterations_per_second": 300.0, "nodes_per_second": 1.8e5}])
    assert s["iterations_per_second"] == pytest.approx(10000 / (10 + 30))
    assert s["states_per_iteration"] == pytest.approx(600)


def test_the_plans_config():
    """docs/research/runs/phase8/calibration.json is section 5's plan, on the approved
    trainer.json (which TRAINER_FILES puts on the machine)."""
    from tools.cloud import settings
    folder = os.path.join(REPO, "docs", "research", "runs", "phase8")
    with open(os.path.join(folder, "calibration.json")) as f:
        cal = json.load(f)
    with open(os.path.join(folder, "trainer.json")) as f:
        trainer = json.load(f)
    assert cal["trainer_config"] == settings.VM_FILES + "/trainer.json"
    stages = jobmod.stages_of(trainer)
    assert len(stages) == 12 and stages[0] == 16 * M and stages[-1] == 32768 * M
    assert cal["train"] == {"hours": 6, "stop_stage": 4096 * M}
    assert cal["train"]["stop_stage"] in stages
    assert cal["resume"] == {"minutes": 5}
    assert cal["huge_pages"] == {"order": ["off", "on", "on", "off"], "minutes": 10}
    a = cal["arena"]
    assert a["identical"] == {"file": 64 * M, "deals": 5000, "seed": 8901}
    assert a["sizing"] == {"file": 64 * M, "against": 16 * M, "deals": 4000, "seed": 8001,
                           "edge": 3.0, "z": 2.5, "round_to": 1000, "at_least": 20000}
    assert cal["br6"] == {"file": 64 * M, "seat": 0, "seconds": 600, "seed": 1,
                          "value_hands": 1000000, "value_seed": 8401}
    assert cal["stop_change"] == 0.08 and cal["memory_limit_gb"] == 120
    for n in (a["identical"]["file"], a["sizing"]["file"], a["sizing"]["against"],
              cal["br6"]["file"]):
        assert n in stages and n < cal["train"]["stop_stage"]

"""Tests for the Phase 8 gate's part 1 job (``tools/phase8_gate/job.py``) against the fake
``blueprint`` binary of the calibration's tests (``tools/calibration/tests/fake_blueprint.py``):
the plan that the pre-registered rules give from the calibration's results, every refusal, the
whole job in order (passing and failing), restarts after a failure and after SIGTERM, and the
verdicts. No real engine runs here."""
from __future__ import annotations

import copy
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.calibration.job import stage_name
from tools.cloud.supervisor import parse_progress
from tools.phase8_gate import job as g

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(REPO, "tools", "calibration", "tests", "fake_blueprint.py")
PHASE8 = os.path.join(REPO, "docs", "research", "runs", "phase8")
CAL = os.path.join(PHASE8, "results", "calibration")
M = 1_000_000
FILES = [16 * M, 64 * M, 256 * M, 1024 * M]
# BR6 wins less against later files: G3 passes.
VALUES = {"FAKE_VALUES": "16000000:150,256000000:120,1024000000:100"}


def gate_json() -> dict:
    with open(os.path.join(PHASE8, "gate.json")) as f:
        return json.load(f)


def calibration() -> tuple:
    with open(os.path.join(CAL, "stages.jsonl")) as f:
        stages = g.parse_lines(f.read())
    with open(os.path.join(CAL, "calibration-arena-sizing.json")) as f:
        sizing = json.load(f)
    with open(os.path.join(CAL, "calibration-br6.json")) as f:
        br6 = json.load(f)
    return stages, sizing, br6


# --- the plan --------------------------------------------------------------------------------------

def test_the_pre_registered_plan_follows_from_the_calibration_results():
    stages, sizing, br6 = calibration()
    plan = g.derive_plan(gate_json(), stages, sizing, br6)
    assert plan["stop_stage"] == 1024 * M
    assert plan["files"] == FILES
    assert (plan["first"], plan["middle"], plan["last"]) == (16 * M, 256 * M, 1024 * M)
    assert plan["deals"] == {"aivat": 46000, "main": 96000}
    assert plan["sizing"]["sd_per_deal"]["aivat"] == pytest.approx(255.76, abs=0.01)
    assert plan["hands"] == 1000000
    assert plan["br6_calibration"]["calibration_se"] == pytest.approx(1.977, abs=0.001)
    assert all(plan["file_bytes"][str(f)] > 5e9 for f in FILES)


def test_gate_json_holds_the_pre_registered_seeds_deals_and_sizes():
    """README, section 4, "The gate" and "AIVAT on six-max blueprints"; G3's middle file, the
    amendment of 30 Nov 2026."""
    c = gate_json()
    assert c["checkpoints"] == {"first": 16 * M, "every": 4, "stop_change": 0.08,
                                "files": FILES, "certified": 1024 * M, "middle": 256 * M}
    assert c["aivat_check"] == {
        "identical": {"file": 64 * M, "deals": 20000, "seed": 8601},
        "agreement": {"file": 256 * M, "against": 64 * M, "deals": 50000, "seed": 8651},
        "within_se": 2.0}
    assert c["sizing"] == {"file": 64 * M, "against": 16 * M, "deals": 4000, "seed": 8001,
                           "edge": 3.0, "z": 2.5, "round_to": 1000, "at_least": 20000,
                           "deals_on_aivat": 46000, "deals_on_main": 96000}
    assert c["g1"] == {"seed": 8101, "repeat_seed": 8151, "z": 2.5}
    assert c["g2"] == {"seed": 8101, "repeat_seed": 8151, "z": -2.5}
    assert c["g3"]["seats"] == [0, 1, 2, 3, 4, 5] and c["g3"]["seconds"] == 600
    assert (c["g3"]["train_seed"], c["g3"]["value_seed"]) == (1, 8401)
    assert (c["g3"]["repeat_train_seed"], c["g3"]["repeat_value_seed"]) == (2, 8451)
    assert c["g3"]["hands"] == 1000000 and c["g3"]["z"] == 2.5
    assert c["g3"]["hands_rule"] == {"at": 1000000, "target_se": 2.0, "round_to": 1000000}
    for key in g.INPUTS:
        assert c["inputs"][key].startswith("/opt/pscloud/bundle/files/")


def test_g3s_hands_follow_the_rule():
    assert g.hands_a_seat(1.977, M, 2.0, M) == M
    assert g.hands_a_seat(2.0, M, 2.0, M) == M          # "over 2" raises it, 2 doesn't
    assert g.hands_a_seat(2.3, M, 2.0, M) == 2 * M      # 1.3225M, rounded up to the million
    assert g.hands_a_seat(4.0, M, 2.0, M) == 4 * M


def refused(cfg=None, stages=None, sizing=None, br6=None) -> str:
    s, z, b = calibration()
    with pytest.raises(g.Refused) as e:
        g.derive_plan(cfg or gate_json(), stages or s, sizing or z, br6 or b)
    return str(e.value)


def test_a_plan_the_results_dont_give_is_refused():
    c = gate_json()
    c["checkpoints"]["files"] = [16 * M, 64 * M, 256 * M, 512 * M]
    assert "the rules give the gate files" in refused(c)
    c = gate_json()
    c["checkpoints"]["stop_change"] = 0.06        # stops at 2,048M: five files
    assert "2,048M" in refused(c)
    c = gate_json()
    c["checkpoints"]["certified"] = 256 * M
    assert "certified" in refused(c)
    c = gate_json()
    c["checkpoints"]["middle"] = 16 * M
    assert "middle" in refused(c)
    c = gate_json()
    c["sizing"]["deals_on_aivat"] = 45000
    assert "N 46,000 on aivat" in refused(c)
    c = gate_json()
    c["g3"]["hands"] = 2000000
    assert "H 1,000,000" in refused(c)
    c = gate_json()
    c["g3"]["seats"] = [0]
    assert "seats" in refused(c)
    c = gate_json()
    c["format"] = "phase8-gate1/0"
    assert "format" in refused(c)


def test_calibration_results_that_arent_the_pre_registered_ones_are_refused():
    _, sizing, br6 = calibration()
    other = copy.deepcopy(sizing)
    other["line"]["report"]["config"]["seed"] = 8002
    assert "seed" in refused(sizing=other)
    other = copy.deepcopy(sizing)
    other["line"]["strategies"] = list(reversed(other["line"]["strategies"]))
    assert "the sizing match is" in refused(sizing=other)
    other = copy.deepcopy(br6)
    other["value_se"] = 2.3                       # the rule then gives 2M hands
    assert "H 2,000,000" in refused(br6=other)
    other = copy.deepcopy(br6)
    other["value"]["value"]["hands"] = 500000
    assert "measured at 500000 hands" in refused(br6=other)
    stages, _, _ = calibration()
    assert "doesn't say stop" in refused(stages=[s for s in stages
                                                 if (s.get("change") or 1) > 0.08])


# --- verdicts ----------------------------------------------------------------------------------------

def reading(bb, se, minus=0.0, minus_se=1.0):
    return {"aivat": {"bb_per_100": bb, "se": se}, "aivat_minus_main": minus,
            "aivat_minus_main_se": minus_se, "corrected_decisions": 10, "unknown_decisions": 0,
            "unexplained_decisions": 0, "illegal_actions": 0}


def test_the_aivat_check_picks_the_measure():
    ok = g.aivat_verdict(reading(1.9, 1.0), reading(5.0, 2.0, 3.9, 2.0), 2.0)
    assert ok["identical"]["passes"] and ok["agreement"]["passes"]
    assert ok["measure"] == "aivat"
    assert g.aivat_verdict(reading(2.1, 1.0), reading(5.0, 2.0), 2.0)["measure"] == "main"
    v = g.aivat_verdict(reading(0.0, 1.0), reading(5.0, 2.0, -4.1, 2.0), 2.0)
    assert not v["agreement"]["passes"] and v["measure"] == "main"
    no_aivat = {"aivat_minus_main": None, "aivat_minus_main_se": None}
    assert g.aivat_verdict(no_aivat, no_aivat, 2.0)["measure"] == "main"


def test_g1_and_g2_need_their_repeats():
    f = lambda z: {"z": z}
    assert g.g1_verdict(f(3.0), f(2.6), 2.5)["state"] == "passed"
    assert g.g1_verdict(f(3.0), f(2.4), 2.5)["state"] == "failed"
    assert g.g1_verdict(f(3.0), None, 2.5)["state"] == "pending"
    assert g.g1_verdict(f(2.0), None, 2.5)["state"] == "failed"
    pair = lambda run, repeat: {"older": 1, "newer": 2, "run": run, "repeat": repeat}
    assert g.g2_verdict([pair(f(-2.4), f(0.0)), pair(f(1.0), f(-1.0))], -2.5)["state"] == "passed"
    assert g.g2_verdict([pair(f(1.0), f(-2.5)), pair(f(1.0), f(1.0))], -2.5)["state"] == "failed"
    assert g.g2_verdict([pair(f(1.0), None)], -2.5)["state"] == "pending"


def test_br6s_win_and_g3s_test():
    seats = [{"seat": k, "value_bb_per_100": 100.0 + k, "value_se": 2.0} for k in range(6)]
    w = g.br6_win(seats)
    assert w["bb_per_100"] == pytest.approx(102.5)
    assert w["se"] == pytest.approx((6 * 4.0) ** 0.5 / 6)
    assert g.br6_win(seats[:5] + [None]) is None
    first = {"bb_per_100": 110.0, "se": 3.0}
    last = {"bb_per_100": 100.0, "se": 4.0}            # SE of the difference 5
    assert g.g3_test(first, last, 2.0)["passes"]        # 10 >= 2 x 5
    t = g.g3_test(first, last, 2.5)
    assert not t["passes"] and t["needed"] == pytest.approx(12.5)
    assert g.g3_test(None, last, 2.5)["passes"] is None
    assert g.condition([True, None]) == "pending"
    assert g.condition([True, False, None]) == "failed"
    assert g.condition([True, True]) == "passed"


# --- the job, on the fake engine -----------------------------------------------------------------------

@pytest.fixture
def engine(tmp_path, monkeypatch):
    path = tmp_path / "blueprint"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
    path.chmod(0o755)
    for k in list(os.environ):
        if k.startswith("FAKE_"):
            monkeypatch.delenv(k)
    return str(path)


def setup(tmp_path, change=None):
    """The gate files in D as the fake engine reads them, the calibration's results (its
    stages.jsonl with these files' sizes), and gate.json naming them: (config path, D)."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    d = tmp_path / "run"
    d.mkdir()
    sizes = {}
    for its in FILES:
        text = json.dumps({"iterations": its, "players": 6})
        (d / stage_name(its)).write_text(text)
        sizes[its] = len(text)
    stages, sizing, br6 = calibration()
    for s in stages:
        if s.get("iterations") in sizes:
            s["strategy_bytes"] = sizes[s["iterations"]]
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    (inputs / "stages.jsonl").write_text("".join(json.dumps(s) + "\n" for s in stages))
    (inputs / "sizing.json").write_text(json.dumps(sizing))
    (inputs / "br6.json").write_text(json.dumps(br6))
    c = gate_json()
    c["inputs"] = {"stages": str(inputs / "stages.jsonl"), "sizing": str(inputs / "sizing.json"),
                   "br6": str(inputs / "br6.json")}
    if change:
        change(c)
    path = tmp_path / "gate.json"
    path.write_text(json.dumps(c))
    return str(path), str(d)


def start(config, folder, engine, env=None):
    cmd = [sys.executable, "-m", "tools.phase8_gate.job", "--config", config,
           "--checkpoint-dir", folder, "--engine", engine, "--tick", "0.02"]
    return subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env={**os.environ, "FAKE_NOISE": "0", **(env or {})})


def objects(text):
    return [json.loads(x) for x in text.splitlines() if x.startswith("{")]


def run(config, folder, engine, env=None):
    p = start(config, folder, engine, env)
    out, err = p.communicate(timeout=180)
    return p.returncode, objects(out), err


def read(folder, name):
    with open(os.path.join(folder, name)) as f:
        return json.load(f)


def commands(log):
    with open(log) as f:
        return [json.loads(x) for x in f]


def opt(argv, name):
    return argv[argv.index("--" + name) + 1]


def files_of(argv):
    return [int(os.path.basename(p)[len("strategy-"):-len(".bps")])
            for p in opt(argv, "strategies").split(",")]


EXPECTED_MATCHES = (
    [([64 * M, 64 * M], 20000, 8601), ([64 * M, 256 * M], 50000, 8651),
     ([16 * M, 1024 * M], 46000, 8101), ([16 * M, 1024 * M], 46000, 8151)]
    + [([o, n], 46000, 8101) for o, n in zip(FILES, FILES[1:])]
    + [([o, n], 46000, 8151) for o, n in zip(FILES, FILES[1:])]
    + [([1024 * M, 16 * M], 46000, 8101)])
BR6_RUNS = [(16 * M, 1, 8401), (1024 * M, 1, 8401), (16 * M, 2, 8451), (1024 * M, 2, 8451),
            (256 * M, 1, 8401)]


def test_the_gate_runs_every_step_in_order_and_a_failed_command_runs_again(tmp_path, engine):
    config, d = setup(tmp_path)
    log = str(tmp_path / "commands.jsonl")
    marker = tmp_path / "fail-once"
    marker.write_text("")
    env = {**VALUES, "FAKE_LOG": log, "FAKE_FAIL_ONCE": f"table-match:{marker}"}
    rc, _, err = run(config, d, engine, env)
    assert rc == 1, err                         # the first match failed: tools/cloud restarts
    assert os.path.exists(os.path.join(d, g.PLAN)) and not os.path.exists(
        os.path.join(d, g.IDENTICAL))
    rc, out, err = run(config, d, engine, env)
    assert rc == 0, err

    cmds = commands(log)
    matches = [c for c in cmds if c[0] == "table-match"]
    assert matches[0] == matches[1]             # the failed one, then again
    assert [(files_of(c), int(opt(c, "deals")), int(opt(c, "seed"))) for c in matches[1:]] \
        == EXPECTED_MATCHES
    br6 = [c for c in cmds if c[0] in ("respond", "respond-value")]
    want = []
    for its, ts, vs in BR6_RUNS:
        for k in range(6):
            want.append(("respond", stage_name(its), str(k), str(ts), "600"))
            want.append(("respond-value", stage_name(its), str(k), str(vs + k), "1000000"))
    assert [(c[0], os.path.basename(opt(c, "strategy")), opt(c, "seat"), opt(c, "seed"),
             opt(c, "seconds" if c[0] == "respond" else "hands")) for c in br6] == want

    s = read(d, g.SUMMARY)
    assert s["complete"] and s["part1"] == "passed"
    assert s["measure"] == "aivat" and s["deals"] == 46000
    assert (s["g1"]["state"], s["g2"]["state"], s["g3"]["state"]) == ("passed",) * 3
    assert s["g1"]["run"]["bb_per_100"] == pytest.approx(24.0)      # 4 bb/100 a doubling
    assert [p["run"]["bb_per_100"] for p in s["g2"]["pairs"]] == pytest.approx([8.0] * 3)
    assert s["reversed"]["bb_per_100"] == pytest.approx(-24.0)
    run1 = s["g3"]["run"]
    assert (run1["first"]["bb_per_100"], run1["last"]["bb_per_100"],
            run1["middle"]["bb_per_100"]) == (150.0, 100.0, 120.0)
    assert run1["first"]["se"] == pytest.approx((6 * 16.0) ** 0.5 / 6)
    assert s["g3"]["repeat"]["test"]["passes"]
    assert set(s["plan"]["sha256"]) == {str(f) for f in FILES}
    md = open(os.path.join(d, g.SUMMARY_MD)).read()
    assert g.DECIDES in md and "**Part 1: passed.**" in md and "1,024M among five 16M" in md

    assert not os.path.exists(os.path.join(d, g.SCRATCH))
    assert not [n for n in os.listdir(d) if n.endswith((".tmp", "response.bps"))]
    progress = [parse_progress(json.dumps(o)) for o in out]
    progress = [x for x in progress if x]
    assert progress[-1]["iterations"] == progress[-1]["target_iterations"] == 41
    # Step lines carry no top-level iterations: only the progress lines are progress.
    assert all("last_step" in x for x in progress)

    n = len(commands(log))
    rc, out, err = run(config, d, engine, env)  # done: nothing runs again
    assert rc == 0 and len(commands(log)) == n
    assert any(o.get("event") == "done" for o in out)


def test_a_failing_gate_is_measured_to_the_end_on_the_plain_figure(tmp_path, engine):
    config, d = setup(tmp_path)
    log = str(tmp_path / "commands.jsonl")
    # AIVAT biased: its check fails and the gate reads the plain figure (N 96,000). The 256M
    # file plays 60 bb/100 worse than the trend: 256M among five 64M loses. BR6 wins as much
    # against every file: G3 fails.
    env = {"FAKE_LOG": log, "FAKE_AIVAT_BIAS": "50", "FAKE_STRENGTH": "256000000:-60"}
    rc, _, err = run(config, d, engine, env)
    assert rc == 0, err
    a = read(d, g.AIVAT)
    assert not a["identical"]["passes"] and a["measure"] == "main" and a["deals"] == 96000
    matches = [c for c in commands(log) if c[0] == "table-match"]
    assert [int(opt(c, "deals")) for c in matches] == [20000, 50000] + [96000] * 9
    s = read(d, g.SUMMARY)
    assert s["complete"] and s["part1"] == "failed"
    assert s["g1"]["state"] == "passed" and s["g1"]["run"]["bb_per_100"] == pytest.approx(24.0)
    assert "aivat" in s["g1"]["run"]                # the other figure beside it
    assert s["g2"]["state"] == "failed"
    z = {p["newer"]: p["run"]["z"] for p in s["g2"]["pairs"]}
    assert z[256 * M] < -2.5 and z[1024 * M] > 2.5
    assert s["g3"]["state"] == "failed" and s["g3"]["run"]["test"]["difference"] == 0.0
    assert len([c for c in commands(log) if c[0] == "respond"]) == 30   # every seat measured
    assert "**Part 1: failed.**" in open(os.path.join(d, g.SUMMARY_MD)).read()


@pytest.mark.alone  # it measures time (pytest.ini)
def test_sigterm_in_br6_kills_it_and_the_restart_runs_only_what_is_left(tmp_path, engine):
    config, d = setup(tmp_path)
    log = str(tmp_path / "commands.jsonl")
    hold = tmp_path / "hold"
    hold.write_text("2")                         # the first respond --seat 2: 16M, seed 1
    env = {**VALUES, "FAKE_LOG": log, "FAKE_HOLD_RESPOND": str(hold)}
    p = start(config, d, engine, env)
    end = time.time() + 60
    while hold.exists() and time.time() < end:
        time.sleep(0.02)
    assert not hold.exists(), "BR6 at seat 2 never started"
    time.sleep(0.1)
    t0 = time.time()
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=30)
    assert p.returncode == g.EXIT_STOPPED, err
    assert time.time() - t0 < 10                 # killed, not waited for
    assert any(o.get("event") == "stopped on SIGTERM" for o in objects(out))
    assert not os.path.exists(os.path.join(d, g.SCRATCH))
    for k in (0, 1):
        assert os.path.exists(os.path.join(d, g.g3_name(16 * M, 1, k)))
    assert not os.path.exists(os.path.join(d, g.g3_name(16 * M, 1, 2)))
    s = read(d, g.SUMMARY)                       # what was measured, so far
    assert not s["complete"] and s["g1"]["state"] == "passed" and s["g3"]["state"] == "pending"

    rc, _, err = run(config, d, engine, env)
    assert rc == 0, err
    cmds = commands(log)
    assert len([c for c in cmds if c[0] == "table-match"]) == len(EXPECTED_MATCHES)
    seats = [(os.path.basename(opt(c, "strategy")), opt(c, "seed"), opt(c, "seat"))
             for c in cmds if c[0] == "respond"]
    assert seats.count((stage_name(16 * M), "1", "2")) == 2
    assert seats.count((stage_name(16 * M), "1", "0")) == 1
    assert len(seats) == 31
    assert read(d, g.SUMMARY)["part1"] == "passed"


def test_another_config_or_other_gate_files_are_refused(tmp_path, engine):
    config, d = setup(tmp_path)
    marker = tmp_path / "fail-once"
    marker.write_text("")
    assert run(config, d, engine, {"FAKE_FAIL_ONCE": f"table-match:{marker}"})[0] == 1
    # The same D with another config: refused, nothing run.
    other, _ = setup(tmp_path / "other", lambda c: c["g1"].update(seed=8102))
    log = str(tmp_path / "commands.jsonl")
    rc, _, err = run(other, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "another config" in err and not os.path.exists(log)
    # A gate file changed since the first start, the same size: refused.
    path = os.path.join(d, stage_name(256 * M))
    text = open(path).read()
    open(path, "w").write(text.replace('"players": 6', '"players": 7'))
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "256M" in err and "sha256" in err and not os.path.exists(log)
    # One missing: refused.
    os.unlink(path)
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and stage_name(256 * M) in err and not os.path.exists(log)


def test_a_gate_file_of_another_size_is_refused_before_anything_runs(tmp_path, engine):
    config, d = setup(tmp_path)
    with open(os.path.join(d, stage_name(1024 * M)), "a") as f:
        f.write(" ")
    log = str(tmp_path / "commands.jsonl")
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "its stage line" in err and not os.path.exists(log)
    assert not os.path.exists(os.path.join(d, g.PLAN))

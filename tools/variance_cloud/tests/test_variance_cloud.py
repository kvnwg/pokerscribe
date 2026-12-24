"""Tests for the variance validation's cloud job (``tools/variance_cloud/job.py``) against a fake
``blueprint`` (``fake_blueprint.py`` here): the plan as pre-registered, pooling from the reports
(checked against the hands of the local part), every rule, the whole job in order (passing and
failing), a restart after a failure and after SIGTERM, and every refusal. No real engine runs
here."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import signal
import statistics
import subprocess
import sys
import time

import pytest

from tools.calibration.job import stage_name
from tools.cloud.supervisor import parse_progress
from tools.variance_cloud import job as g

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE = os.path.join(HERE, "fake_blueprint.py")
VARIANCE = os.path.join(REPO, "docs", "research", "runs", "variance")
GATE_PLAN = os.path.join(REPO, "docs", "research", "runs", "phase8", "results", "gate1",
                         "gate-plan.json")
M = 1_000_000
ITERATIONS = {"64M": 64 * M, "256M": 256 * M, "1024M": 1024 * M}


def cloud_json() -> dict:
    with open(os.path.join(VARIANCE, "cloud.json")) as f:
        return json.load(f)


# --- the plan --------------------------------------------------------------------------------------

def test_cloud_json_is_the_pre_registered_plan():
    """README.md, section 3, "The cloud part" (commit 3fe7626): the checks, seeds, deals and
    rules; the files are the Phase 8 gate's, by their bytes and sha256."""
    p = cloud_json()
    g.check_plan(p)
    with open(GATE_PLAN) as f:
        gate = json.load(f)
    for key, its in ITERATIONS.items():
        assert p["files"][key] == {"name": stage_name(its), "bytes": gate["file_bytes"][str(its)],
                                   "sha256": gate["sha256"][str(its)]}
    rows = [(c["id"], c["kind"], c["one"], c["five"], c["shared"], c["deals"], c["seeds"])
            for c in p["checks"]]
    ten = lambda s: list(range(s, s + 10))  # noqa: E731
    base = [("identical", "1024M", "1024M", False, 300000), ("agreement", "256M", "64M", False, 600000),
            ("agreement", "1024M", "256M", False, 600000), ("agreement", "256M", "64M", True, 600000)]
    want = [(f"C{i + 1}",) + b + (ten(9601 + 10 * i),) for i, b in enumerate(base)]
    want += [(f"C{i + 1}r",) + b + (ten(9651 + 10 * i),) for i, b in enumerate(base)]
    assert rows == want
    assert sum(len(c["seeds"]) for c in p["checks"]) == 80
    assert sum(len(c["seeds"]) * c["deals"] for c in p["checks"]) == 42 * M
    assert (p["players"], p["stack_bb"], p["lineup"]) == (6, 100, [1, 0, 0, 0, 0, 0])
    assert (p["z_bar"], p["mean_square_band"], p["bias_bound"]) == (3.0, [0.58, 1.56], 0.3)
    assert p["bias_over"] == ["C2", "C3", "C4", "C2r", "C3r", "C4r"]
    assert sum(len(c["seeds"]) * c["deals"] for c in p["checks"]
               if c["id"] in p["bias_over"]) == 36 * M
    assert p["repeats"] == [["C1", "C1r"], ["C2", "C2r"], ["C3", "C3r"], ["C4", "C4r"]]


def test_the_mean_square_band_is_chi_squared_99_8_percent_at_80_degrees():
    """80 times the mean square is chi-squared with 80 degrees of freedom; the band holds its
    0.1% and 99.9% points (Wilson and Hilferty's approximation, good to 3 digits here)."""
    k = 80
    def point(p):
        z = statistics.NormalDist().inv_cdf(p)
        return (1 - 2 / (9 * k) + z * (2 / (9 * k)) ** 0.5) ** 3
    assert [round(point(0.001), 2), round(point(0.999), 2)] == cloud_json()["mean_square_band"]


# --- pooling ---------------------------------------------------------------------------------------

def aivat_of(name: str) -> tuple:
    with open(os.path.join(VARIANCE, "validation", name)) as f:
        r = json.load(f)
    a = next(x for x in r["results"] if x["index"] == r["config"]["lineup"][0])["aivat"]
    return r["deals"], a


@pytest.mark.parametrize("names,key,mean,se", [
    # From the local part's rows (every deal, tools/variance.py) of these matches, concatenated.
    (["L2.json", "L2r.json"], "minus_main", +0.435752143, 0.221672644),
    (["L2.json", "L2r.json"], "minus_actual", +0.590820339, 0.551219765),
    (["L2.json", "L2r.json"], "bb_per_100", +27.408389839, 0.207114687),
    (["H2.json", "H2r.json", "H3.json"], "minus_main", -0.881129223, 0.619131459),
    (["L1.json", "L2.json"], "minus_main", -0.089052656, 0.252086328),   # 500,000 and 1M deals
])
def test_pooling_the_reports_is_pooling_every_deal(names, key, mean, se):
    parts = []
    for name in names:
        n, a = aivat_of(name)
        parts.append((n, a[key], a[key + "_se" if key != "bb_per_100" else "se"]))
    p = g.pool(parts)
    assert p["deals"] == sum(x[0] for x in parts)
    assert p["bb_per_100"] == pytest.approx(mean, abs=1e-8)
    assert p["se"] == pytest.approx(se, abs=1e-8)


# --- the rules -------------------------------------------------------------------------------------

def reading(seed, mm=(0.0, 0.4), ma=(0.0, 0.9), aivat=(5.0, 0.37), main=(5.0, 0.6),
            deals=600000, unexplained=0, unknown=0):
    return {"seed": seed, "deals": deals, "main": list(main), "aivat": list(aivat),
            "minus_main": list(mm), "minus_actual": list(ma), "actual": [None, None],
            "unexplained_decisions": unexplained,
            "unknown_decisions": {"0:five": unknown, "1:one": 0}}


AGREEMENT = {"id": "C2", "kind": "agreement", "five": "64M", "one": "256M", "shared": False,
             "deals": 600000, "seeds": [1, 2]}
IDENTICAL = dict(AGREEMENT, id="C1", kind="identical", five="1024M", one="1024M")


def test_a_check_is_pending_until_its_matches_are_in_then_judged_pooled():
    v = g.check_verdict(AGREEMENT, [reading(1)], 3.0)
    assert v["state"] == "pending" and v["matches"] == 1
    v = g.check_verdict(AGREEMENT, [reading(1), reading(2)], 3.0)
    assert v["state"] == "passed" and v["judged"] == ["minus_main", "minus_actual"]
    assert v["pooled"]["minus_main"]["se"] == pytest.approx(0.4 / 2 ** 0.5, rel=1e-5)
    # 1.0 in each match: z 1.0 / (0.4 / sqrt 2) = 3.5 pooled, though 2.5 in each.
    v = g.check_verdict(AGREEMENT, [reading(1, mm=(1.0, 0.4)), reading(2, mm=(1.0, 0.4))], 3.0)
    assert v["state"] == "failed" and "minus main" in v["failures"][0]
    v = g.check_verdict(AGREEMENT, [reading(1, ma=(2.0, 0.9)), reading(2, ma=(2.0, 0.9))], 3.0)
    assert v["state"] == "failed" and "minus actual" in v["failures"][0]
    # Exactly 3 SE fails, as in the local part.
    p = {"bb_per_100": 3.0, "se": 1.0}
    assert g.within(p, 3.0) is False and g.within(dict(p, bb_per_100=2.999), 3.0) is True


def test_identical_checks_judge_aivat_and_agreement_checks_dont():
    far = [reading(1, aivat=(1.2, 0.37)), reading(2, aivat=(1.2, 0.37))]
    assert g.check_verdict(IDENTICAL, far, 3.0)["state"] == "failed"
    assert g.check_verdict(AGREEMENT, far, 3.0)["state"] == "passed"
    # The real chips are judged on agreement checks only.
    off = [reading(i, ma=(5.0, 0.9), aivat=(0.0, 0.37)) for i in (1, 2)]
    assert g.check_verdict(IDENTICAL, off, 3.0)["state"] == "passed"


def test_a_decision_fails_its_check_at_once():
    v = g.check_verdict(AGREEMENT, [reading(1, unknown=2)], 3.0)
    assert v["state"] == "failed" and "0:five 2 unknown" in v["failures"][0]
    v = g.check_verdict(AGREEMENT, [reading(1), reading(2, unexplained=1)], 3.0)
    assert v["state"] == "failed" and "1 unexplained" in v["failures"][0]


def test_the_se_rule_and_the_bias_bound():
    rs = [reading(i, mm=(z * 0.4, 0.4)) for i, z in enumerate([1.0, -1.0, 1.2, -0.8])]
    ms = g.mean_square(rs, (0.58, 1.56), 4)
    assert ms["mean_square"] == pytest.approx((1 + 1 + 1.44 + 0.64) / 4)
    assert ms["state"] == "passed" and ms["largest_z"] == pytest.approx(1.2)
    assert g.mean_square(rs, (0.58, 1.56), 5)["state"] == "pending"
    assert g.mean_square([reading(1, mm=(0.1, 0.4))], (0.58, 1.56), 1)["state"] == "failed"
    b = g.bias_bound(rs[:2], 0.3, 2)                       # +0.4 and -0.4: d 0, SE 0.28
    assert b["value"] == pytest.approx(3 * b["pooled"]["se"]) and b["state"] == "failed"
    tight = [reading(i, mm=(0.05, 0.04), deals=6 * M) for i in range(6)]
    assert g.bias_bound(tight, 0.3, 6)["state"] == "passed"     # 0.05 + 3 x 0.016
    assert g.bias_bound(tight, 0.3, 7)["state"] == "pending"
    loose = [reading(i, mm=(0.26, 0.04), deals=6 * M) for i in range(6)]
    assert g.bias_bound(loose, 0.3, 6)["state"] == "failed"     # 0.26 + 3 x 0.016


def test_a_report_not_played_as_planned_or_without_the_rules_figures_is_refused():
    plan = cloud_json()
    check = plan["checks"][3]                              # C4: shared randomness on
    names = [plan["files"][check["five"]]["name"], plan["files"][check["one"]]["name"]]
    line = {"command": "table-match", "strategies": ["/d/" + n for n in names],
            "report": {"deals": 600000, "players": 6, "results": [
                {"index": 1, "agent": "1:x", "bb_per_100": 1.0, "se": 0.6,
                 "aivat": {"bb_per_100": 1.0, "se": 0.4, "minus_main": 0.0,
                           "minus_main_se": 0.4, "minus_actual": 0.0, "minus_actual_se": 0.9,
                           "unexplained_decisions": 0, "unknown_decisions": 0}},
                {"index": 0, "agent": "0:y", "bb_per_100": -0.2, "se": 0.1,
                 "aivat": {"unknown_decisions": 0}}],
                "config": {"lineup": [1, 0, 0, 0, 0, 0], "seed": 9631, "stack": 10000,
                           "big_blind": 100, "duplicate": True, "shared_randomness": True}}}
    assert g.played_problems(line, plan, check, 9631) == []
    for path, value, words in ((("config", "seed"), 9632, "seed 9632, planned 9631"),
                               (("config", "shared_randomness"), False, "shared randomness"),
                               (("config", "stack"), 20000, "stack (bb) 200.0"),
                               (("config", "lineup"), [0, 1, 0, 0, 0, 0], "lineup"),
                               (("deals",), 50000, "deals 50000"),
                               (("players",), 2, "players 2")):
        bad = copy.deepcopy(line)
        at = bad["report"]
        for k in path[:-1]:
            at = at[k]
        at[path[-1]] = value
        assert words in g.played_problems(bad, plan, check, 9631)[0]
    bad = copy.deepcopy(line)
    bad["strategies"].reverse()
    assert "files" in g.played_problems(bad, plan, check, 9631)[0]
    old = copy.deepcopy(line)
    for k in ("minus_actual", "minus_actual_se"):
        del old["report"]["results"][0]["aivat"][k]
    assert "older than the variance PR" in g.played_problems(old, plan, check, 9631)[0]


def test_the_real_engines_lines_the_gates_refused_as_old_and_this_prs_read():
    """Real ``table-match`` output: the Phase 8 gate's agreement match (256M among five 64M,
    seed 8651, the engine before this PR) is refused for want of AIVAT minus the real chips
    alone; the local part's L3 report (this PR's arena, shared randomness on), in a
    ``table-match`` line, reads as planned."""
    plan = cloud_json()
    gate = os.path.join(os.path.dirname(GATE_PLAN), "gate-aivat-agreement.json")
    with open(gate) as f:
        line = json.load(f)["line"]
    c2 = dict(plan["checks"][1], deals=50000)
    assert g.played_problems(line, plan, c2, 8651) == [
        "no AIVAT minus actual in the report (an engine older than the variance PR, or AIVAT "
        "off)"]
    with open(os.path.join(VARIANCE, "validation", "L3.json")) as f:
        report = json.load(f)
    names = [plan["files"][k]["name"] for k in ("64M", "256M")]
    line = {"command": "table-match", "strategies": ["/d/" + n for n in names],
            "load_seconds": 1.0, "report": report}
    c4 = dict(plan["checks"][3], deals=1000000)
    assert g.played_problems(line, plan, c4, 9503) == []
    r = g.reading(line)
    a = next(x for x in report["results"] if x["index"] == 1)["aivat"]
    assert r["index"] == 1 and r["deals"] == 1000000
    assert r["minus_actual"] == [a["minus_actual"], a["minus_actual_se"]]
    assert r["unknown_decisions"] == {"0:strategy-4000000.bps": 0, "1:strategy-16000000.bps": 0}


# --- the job, on the fake engine -------------------------------------------------------------------

@pytest.fixture
def engine(tmp_path, monkeypatch):
    path = tmp_path / "blueprint"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE}" "$@"\n')
    path.chmod(0o755)
    for k in list(os.environ):
        if k.startswith("FAKE_"):
            monkeypatch.delenv(k)
    return str(path)


def setup(tmp_path, change=None, seeds=None):
    """The files in D as the fake engine reads them and the plan naming them by their bytes and
    sha256 (``seeds``: each check's first ``seeds`` matches only): (config path, D)."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    d = tmp_path / "run"
    d.mkdir()
    c = cloud_json()
    for key, its in ITERATIONS.items():
        text = json.dumps({"iterations": its, "players": 6})
        (d / stage_name(its)).write_text(text)
        c["files"][key].update(bytes=len(text), sha256=hashlib.sha256(text.encode()).hexdigest())
    if seeds:
        for check in c["checks"]:
            check["seeds"] = check["seeds"][:seeds]
    if change:
        change(c)
    path = tmp_path / "cloud.json"
    path.write_text(json.dumps(c))
    return str(path), str(d)


def start(config, folder, engine, env=None):
    cmd = [sys.executable, "-m", "tools.variance_cloud.job", "--config", config,
           "--checkpoint-dir", folder, "--engine", engine, "--tick", "0.02"]
    return subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, env={**os.environ, **(env or {})})


def objects(text):
    return [json.loads(x) for x in text.splitlines() if x.startswith("{")]


def run(config, folder, engine, env=None):
    p = start(config, folder, engine, env)
    out, err = p.communicate(timeout=300)
    return p.returncode, objects(out), err


def read(folder, name):
    with open(os.path.join(folder, name)) as f:
        return json.load(f)


def commands(log):
    with open(log) as f:
        return [json.loads(x) for x in f]


def opt(argv, name):
    return argv[argv.index("--" + name) + 1]


def test_the_job_plays_every_match_in_order_and_a_failed_match_runs_again(tmp_path, engine):
    config, d = setup(tmp_path)
    log = str(tmp_path / "commands.jsonl")
    marker = tmp_path / "fail-once"
    marker.write_text("")
    env = {"FAKE_LOG": log, "FAKE_FAIL_ONCE": str(marker)}
    rc, _, err = run(config, d, engine, env)
    assert rc == 1 and "exited with status 3" in err
    assert not os.path.exists(os.path.join(d, g.match_name("C1", 9601)))
    rc, out, err = run(config, d, engine, env)
    assert rc == 0, err
    plan = cloud_json()
    want = [(plan["files"][c["five"]]["name"], plan["files"][c["one"]]["name"], str(c["deals"]),
             str(s), "on" if c["shared"] else "off") for c in plan["checks"] for s in c["seeds"]]
    got = [tuple(os.path.basename(p) for p in opt(a, "strategies").split(","))
           + (opt(a, "deals"), opt(a, "seed"), opt(a, "shared-randomness"))
           for a in commands(log)]
    assert got == [want[0]] + want                     # the failed one, then all 80
    assert not any("--threads" in a for a in commands(log))
    s = read(d, g.SUMMARY)
    assert s["complete"] and s["matches"] == 80 and s["validation"] == "passed"
    assert [c["state"] for c in s["checks"]] == ["passed"] * 8
    assert s["mean_square"]["state"] == "passed" and s["mean_square"]["matches"] == 80
    assert s["bias_bound"]["state"] == "passed" and s["bias_bound"]["pooled"]["deals"] == 36 * M
    assert [r["state"] for r in s["repeats"]] == ["passed"] * 4
    cuts = s["shared_randomness_cut"]
    assert [(c["off"], c["on"]) for c in cuts] == [("C2", "C4"), ("C2r", "C4r")]
    assert all(c["aivat"] == pytest.approx((230 / 285) ** 2, rel=0.15) for c in cuts)
    one = read(d, g.match_name("C4", 9631))
    assert one["reading"]["index"] == 1 and one["reading"]["agent"] == "1:" + stage_name(256 * M)
    assert one["line"]["report"]["config"]["shared_randomness"] is True
    md = open(os.path.join(d, g.RESULT_MD)).read()
    assert "**The validation passes.**" in md and "Complete." in md
    progress = [x for x in map(parse_progress, map(json.dumps, out)) if x]
    assert progress[-1]["iterations"] == 80 and progress[-1]["target_iterations"] == 80
    # Done: a start after the end plays nothing.
    rc, out, _ = run(config, d, engine, env)
    assert rc == 0 and any(o.get("event") == "done" for o in out)
    assert len(commands(log)) == 81


def test_a_biased_aivat_fails_and_is_measured_to_the_end(tmp_path, engine):
    config, d = setup(tmp_path, seeds=2)
    rc, _, err = run(config, d, engine, {"FAKE_BIAS": "2.0"})
    assert rc == 0, err
    s = read(d, g.SUMMARY)
    assert s["complete"] and s["matches"] == 16 and s["validation"] == "failed"
    assert [c["state"] for c in s["checks"]] == ["failed"] * 8
    assert s["mean_square"]["state"] == "failed" and s["bias_bound"]["state"] == "failed"
    assert "**The validation fails.**" in open(os.path.join(d, g.RESULT_MD)).read()


def test_an_unknown_decision_fails_its_check_only(tmp_path, engine):
    config, d = setup(tmp_path, seeds=2)
    rc, _, err = run(config, d, engine, {"FAKE_UNKNOWN": "9662:1"})
    assert rc == 0, err
    s = read(d, g.SUMMARY)
    states = {c["id"]: c["state"] for c in s["checks"]}
    assert states.pop("C2r") == "failed" and set(states.values()) == {"passed"}
    assert s["validation"] == "failed"


@pytest.mark.alone  # it measures time (pytest.ini)
def test_sigterm_kills_the_match_and_the_restart_plays_only_what_is_left(tmp_path, engine):
    config, d = setup(tmp_path, seeds=2)
    log = str(tmp_path / "commands.jsonl")
    hold = tmp_path / "hold"
    hold.write_text("9611")                             # C2's first match, the third
    env = {"FAKE_LOG": log, "FAKE_HOLD": str(hold)}
    p = start(config, d, engine, env)
    end = time.time() + 60
    while hold.exists() and time.time() < end:
        time.sleep(0.02)
    assert not hold.exists(), "the match of seed 9611 never started"
    time.sleep(0.1)
    t0 = time.time()
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=30)
    assert p.returncode == g.EXIT_STOPPED, err
    assert time.time() - t0 < 10                        # killed, not waited for
    assert any(o.get("event") == "stopped on SIGTERM" for o in objects(out))
    assert os.path.exists(os.path.join(d, g.match_name("C1", 9602)))
    assert not os.path.exists(os.path.join(d, g.match_name("C2", 9611)))
    s = read(d, g.SUMMARY)                              # what was measured, so far
    assert not s["complete"] and s["matches"] == 2 and s["checks"][0]["state"] == "passed"
    assert s["checks"][1]["state"] == "pending" and s["validation"] == "pending"
    rc, _, err = run(config, d, engine, env)
    assert rc == 0, err
    seeds = [int(opt(a, "seed")) for a in commands(log)]
    assert seeds.count(9611) == 2 and seeds.count(9601) == 1 and len(seeds) == 17
    assert read(d, g.SUMMARY)["complete"]


def test_files_that_arent_the_plans_are_refused_before_anything_is_played(tmp_path, engine):
    config, d = setup(tmp_path, seeds=1)
    log = str(tmp_path / "commands.jsonl")
    path = os.path.join(d, stage_name(256 * M))
    text = open(path).read()
    # Another size: refused on the size, before any file is read.
    open(path, "w").write(text + " ")
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "bytes" in err and not os.path.exists(log)
    assert not os.path.exists(os.path.join(d, g.JOB))
    # The same size, another file: refused on the sha256.
    open(path, "w").write(text.replace("256000000", "256000001"))
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "256M" in err and "sha256" in err and not os.path.exists(log)
    # Missing: refused.
    os.unlink(path)
    rc, _, err = run(config, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and stage_name(256 * M) in err and not os.path.exists(log)


def test_another_config_an_old_engine_and_a_wrong_report_are_refused(tmp_path, engine):
    config, d = setup(tmp_path, seeds=1)
    marker = tmp_path / "fail-once"
    marker.write_text("")
    assert run(config, d, engine, {"FAKE_FAIL_ONCE": str(marker)})[0] == 1
    other, _ = setup(tmp_path / "other", lambda c: c["checks"][0].update(seeds=[9609]), seeds=1)
    log = str(tmp_path / "commands.jsonl")
    rc, _, err = run(other, d, engine, {"FAKE_LOG": log})
    assert rc == 2 and "another config" in err and not os.path.exists(log)
    rc, _, err = run(config, d, engine, {"FAKE_OLD": "1"})
    assert rc == 2 and "older than the variance PR" in err
    assert not os.path.exists(os.path.join(d, g.match_name("C1", 9601)))
    rc, _, err = run(config, d, engine, {"FAKE_PLAYS_SEED": "9601:9602"})
    assert rc == 2 and "seed 9602, planned 9601" in err
    assert not os.path.exists(os.path.join(d, g.match_name("C1", 9601)))
    rc, _, err = run(config, d, engine)
    assert rc == 0, err


# --- the settings example --------------------------------------------------------------------------

def test_the_settings_example(tmp_path):
    """cloud-validation.env.example: a run of its own (its cost and cap count this run only) on
    the Phase 8 gate's machine, prices and disk, with this job as the trainer. It loads, names no
    project, bucket or account, has the proposed $3 cap (refused without a cap), ships the job
    with the calibration's runner, cloud.json and the tables, reuses exactly the plan's three
    files from six-lean-1, keeps every result as an artifact (never a stage file), and the job
    uses only the standard library and the calibration job."""
    import ast
    import fnmatch
    from tools.cloud import control, settings
    from tools.cloud import supervisor as sup
    with open(os.path.join(VARIANCE, "cloud-validation.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(REPO, "docs", "research", "runs", "phase8",
                           "cloud-gate1.env.example"), encoding="utf-8") as f:
        gate = settings.parse_env_file(f.read())
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert values["BUDGET_USD"] == "3" and "@" not in text
    same = ("REGION", "ZONE", "ZONES", "MACHINE_TYPE", "PROVISIONING", "PREEMPTION_NOTICE_SECONDS",
            "SPOT_PRICE_PER_HOUR", "STANDARD_PRICE_PER_HOUR", "SPOT_IP_PRICE_PER_HOUR",
            "DISK_PRICE_PER_GB_MONTH", "DISK_IOPS_PRICE_PER_MONTH",
            "DISK_THROUGHPUT_PRICE_PER_MONTH", "DISK_SIZE_GB", "DISK_TYPE", "DISK_IOPS",
            "DISK_THROUGHPUT_MBPS", "BUDGET_MARGIN_MINUTES", "TRAINER_MODE", "TRAINER_CARGO_BIN",
            "TRAINER_CARGO_PACKAGE", "TRAINER_MEMORY_GB")
    assert {k: values[k] for k in same} == {k: gate[k] for k in same}
    assert values["RUN_NAME"] == "six-lean-1-variance"
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={REPO}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled.replace("BUDGET_USD=3\n", "BUDGET_USD=\n"))
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled)
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == [] and s.problems(for_launch=True) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.variance_cloud.job"
    assert s.python_packages() == ["tools/variance_cloud", "tools/calibration"]
    assert [os.path.basename(p.rstrip("/")) for p in s.trainer_files()] == ["k200"]
    assert settings.bundle_file_refs(os.path.join(VARIANCE, "cloud.json")) == []
    # The brief's figures: $1.5133 an hour, and the cap buys about 2 hours, a run of about 50
    # minutes twice over and a little more.
    assert s.price_per_hour == pytest.approx(1.5133, abs=1e-4)
    assert control.run_seconds_left(0.0, s) == pytest.approx(7136, abs=2)
    # The plan's files, and only they, from the six-lean-1 run.
    plan = cloud_json()
    assert s.reuse_artifacts == [{"run": "six-lean-1", "pattern": f["name"]}
                                 for f in plan["files"].values()]
    assert 1e-9 * sum(f["bytes"] for f in plan["files"].values()) <= s.ARTIFACTS_GB
    results = [g.JOB, g.PEAKS, g.SUMMARY, g.RESULT_MD, g.match_name("C1", 9601),
               g.match_name("C4r", 9690)]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for f in plan["files"].values():
        assert not any(fnmatch.fnmatch(f["name"], p) for p in s.artifact_patterns)
    assert sup.is_temporary(f".{g.SUMMARY}.tmp")
    with open(g.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    assert "tools.calibration.job" in imported
    assert {m.split(".")[0] for m in imported - {"tools.calibration.job"}} <= \
        set(sys.stdlib_module_names) | {"__future__"}

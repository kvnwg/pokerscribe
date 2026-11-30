"""Tests for the GTO Wizard Benchmark run (``tools/gtowizard/job.py``): decision.json's agent as a
fake ``search serve`` (``tools/slumbot/tests/fake_engine.py``) behind SearchBot, against the
local mock server over real HTTP on 127.0.0.1. Nothing here may reach the real API (the same
fixture as test_gtowizard.py fails any other host), and the key is made up.

Covered: the whole run with its AIVAT report and fences, the caps as a pause (waited out on the
machine for the day's, a power-off for a later one), the other pauses (a hand the bot couldn't
play, a 429, a refused key, an outage), the small blind acting first after the flop, and the
key never landing in a file the job writes."""
from __future__ import annotations

import datetime as dt
import io
import json
import os
import socket
import sys
import urllib.parse

import pytest

from tools.gtowizard import client as client_mod
from tools.gtowizard import job as gjob
from tools.gtowizard.client import KEY_ENV, Transport
from tools.gtowizard.mock_server import MockBenchmark, MockServer
from tools.gtowizard.session import NOTICE, SOURCE, USE
from tools.slumbot import job as sjob
from tools.slumbot.bots import SearchBot, draw
from tools.slumbot.protocol import SB_SEAT

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FAKE_ENGINE = os.path.join(REPO, "tools", "slumbot", "tests", "fake_engine.py")
KEY = "made-up-benchmark-key-for-the-mock-9f3c2a7d5e1b4c8a"
UTC = dt.timezone.utc
AGENT = ["--leaf-choice", "both", "--play", "average", "--flop-iterations", "400"]
LEAF = {"deals": 1000, "seed": 7, "lanes": 16, "part_nodes": 256, "parts": 3}


@pytest.fixture(autouse=True)
def no_real_api(monkeypatch, tmp_path):
    monkeypatch.delenv(KEY_ENV, raising=False)
    monkeypatch.setenv("POKERSCRIBE_HOME", str(tmp_path / "home"))
    secrets = tmp_path / "run-secrets"     # as TRAINER_SECRETS leaves it: outside the run folder
    secrets.mkdir()
    (secrets / "gtowizard.key").write_text(KEY + "\n")
    monkeypatch.setenv("PSCLOUD_SECRETS_DIR", str(secrets))
    real_init = Transport.__init__

    def local_only(self, url=client_mod.API_URL, timeout=client_mod.TIMEOUT):
        real_init(self, url, timeout)
        host = urllib.parse.urlsplit(url).hostname
        assert host in ("127.0.0.1", "localhost"), f"a test tried to open {host}"

    monkeypatch.setattr(Transport, "__init__", local_only)


@pytest.fixture
def engine_bin(tmp_path, monkeypatch):
    path = tmp_path / "search"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKE_ENGINE}" "$@"\n')
    path.chmod(0o755)
    for k in ("FAKE_PARTS", "FAKE_GOOD_PARTS", "FAKE_NEUTRAL", "FAKE_SLOW", "FAKE_OLD_ENGINE"):
        monkeypatch.delenv(k, raising=False)
    return str(path)


@pytest.fixture
def serve():
    servers = []

    def start(**kw):
        kw.setdefault("keys", [KEY])
        server = MockServer(MockBenchmark(**kw)).start()
        servers.append(server)
        return server.mock, server.url

    yield start
    for s in servers:
        s.stop()


class Clock:
    """The job's clock and sleep, and the wall clock of the job, its caps and the mock."""

    def __init__(self, *when):
        self.t = 0.0
        self.start = dt.datetime(*when, tzinfo=UTC)

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s

    def now(self):
        return self.start + dt.timedelta(seconds=self.t)


def ready(folder, reproduced=True, agent=None):
    """The leaf parts and the checks run's decision.json, as REUSE_ARTIFACTS brings them."""
    os.makedirs(folder, exist_ok=True)
    for k in range(1, LEAF["parts"] + 1):
        with open(os.path.join(folder, f"part-{k:05d}.leafpart"), "wb") as f:
            f.write(b"part" * 10)
    sjob.write_json(str(folder), "decision.json", {
        "stage": "checks", "fingerprint": "abc", "reproduced": reproduced,
        "slumbot_agent": (agent or AGENT) if reproduced else None, "slumbot_slots": {}})


def config(url, **over):
    gc = {"url": url, "hands": 50, "seed": 9300, "threads": 8, "min_interval": 0.5,
          "segment_hands": 20, "outage": {"waits_minutes": [1, 2], "pause_after_minutes": 10}}
    gc.update(over)
    return {"stage": "gtowizard", "strategy": "/files/strategy-512000000.bps",
            "tables": "/files/k200", "leaf": LEAF, "gtowizard": gc}


def run_job(cfg, folder, engine, clock, resume=False, accept_terms=True, **kw):
    """The job, in this process; (exit code, its progress lines, its log). The log is a file:
    the engine writes its stderr there too."""
    out = io.StringIO()
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}.err.log", "w+", encoding="utf-8") as err:
        j = gjob.BenchmarkJob(cfg, str(folder), resume=resume, engine=engine, out=out, err=err,
                              clock=clock, sleep=clock.sleep, now=clock.now,
                              accept_terms=accept_terms, **kw)
        rc = j.run()
        err.seek(0)
        text = err.read()
    lines = [json.loads(x) for x in out.getvalue().splitlines()]
    return rc, lines, text


def read(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return json.load(f)


def hand_lines(folder):
    out = []
    for n in sorted(os.listdir(folder)):
        if n.startswith("gtowizard-") and n.endswith(".jsonl") and n[10:13].isdigit():
            out += [json.loads(x) for x in open(os.path.join(folder, n)) if x.strip()]
    return out


def no_key_in(folder):
    for dirpath, _d, names in os.walk(folder):
        for n in names:
            path = os.path.join(dirpath, n)
            if os.path.islink(path):          # leaf/<strategy>: a link to the strategy file
                continue
            with open(path, "rb") as f:
                assert KEY.encode() not in f.read(), n


# --- the whole run ------------------------------------------------------------------------------

def test_the_benchmark_plays_decisions_agent_and_reports_aivat(tmp_path, engine_bin, serve):
    clock = Clock(2026, 12, 2, 1, 0)
    mock, url = serve(seed=3, now=clock.now)
    ck = tmp_path / "ck"
    ready(ck)
    rc, lines, err = run_job(config(url), ck, engine_bin, clock)
    assert rc == 0, err
    names = sorted(os.listdir(ck))
    assert [n for n in names if n.startswith("gtowizard-0")] == [
        "gtowizard-001.jsonl", "gtowizard-001.jsonl.results.json", "gtowizard-001.jsonl.state.json",
        "gtowizard-002.jsonl", "gtowizard-002.jsonl.results.json", "gtowizard-002.jsonl.state.json",
        "gtowizard-003.jsonl", "gtowizard-003.jsonl.results.json", "gtowizard-003.jsonl.state.json"]
    result, end = read(ck, gjob.RESULT), read(ck, "end.json")
    assert result["hands"] == 50 and result["segments"] == 3
    # An exam result: marked, and it decides nothing.
    assert result["source"] == SOURCE and result["use"] == USE and result["decides"] is None
    assert end["end"] == "benchmark played" and end["decides"] is None
    assert result["agent_args"] == AGENT
    # AIVAT from GTO Wizard's per-hand scores (the mock's: a quarter of the raw result), with
    # its interval, both seats and the seat-balanced figure; the server's own beside it.
    hands = [h for h in hand_lines(ck) if h["type"] == "hand"]
    a = result["aivat"]
    assert a["hands"] == 50 and a["missing"] == 0
    assert a["bb_per_100"] == pytest.approx(
        100 * sum(h["aivat_score"] for h in hands) / 50 / 100)
    assert a["ci95"][0] < a["bb_per_100"] < a["ci95"][1]
    assert a["by_seat"]["BB"]["hands"] + a["by_seat"]["SB"]["hands"] == 50
    assert a["seat_balanced"]["se"] > 0
    run = result["server"]["this_run"]
    assert run["hands"] == 50 and run["matches_logs"] is True
    assert run["aivat_bb_per_100"] == pytest.approx(a["bb_per_100"])
    assert result["mock"] is True and result["checks"]["mismatch"] == 0
    # decision.json's agent behind SearchBot: every decision has the engine's chances, and
    # hand k of segment s drew with seed + s.
    agent = read(ck, gjob.AGENT_FILE)
    assert agent["agent_args"] == AGENT and agent["use"] == USE
    assert "--leaf-choice" in agent["args"] and "--threads" in agent["args"]
    acted = [h for h in hands if h["decisions"]]
    assert acted and all(len(h["engine"]) == len(h["decisions"]) for h in acted)
    second = [json.loads(x) for x in open(ck / "gtowizard-002.jsonl") if x.strip()]
    h = next(x for x in second if x["type"] == "hand" and x["engine"])
    assert h["engine"][0]["u"] == draw(9301, h["hand"], 0)
    # Every line of every log is marked; every session line has the notice.
    for rec in hand_lines(ck):
        assert rec["source"] == SOURCE and rec["use"] == USE
        if rec["type"] == "session":
            assert rec["notice"] == NOTICE and rec["bot"] == "search"
    assert read(ck, gjob.MARK)["use"] == USE
    # The key: from PSCLOUD_SECRETS_DIR, sent (the mock knows only it), and in no file the job
    # wrote, no progress line and no log line.
    assert mock.requests.count(("POST", "/hands")) == 50
    no_key_in(ck)
    assert KEY not in json.dumps(lines) and KEY not in err
    progress = [x for x in lines if "iterations" in x]
    assert progress[-1]["iterations"] == 50 and progress[-1]["target_iterations"] == 50
    # Paced as the client is: at least half a second between requests.
    assert clock.t >= 0.5 * (len(mock.requests) - 1)


def test_the_days_cap_is_waited_out_on_the_machine(tmp_path, engine_bin, serve):
    clock = Clock(2026, 12, 2, 20, 0)          # a Wednesday, 4 hours before the day's reset
    _mock, url = serve(seed=4, now=clock.now)
    ck = tmp_path / "ck"
    ready(ck)
    rc, lines, err = run_job(config(url, caps={"day": 30}), ck, engine_bin, clock)
    assert rc == 0, err
    assert read(ck, gjob.RESULT)["hands"] == 50
    assert not (ck / gjob.PAUSED).exists()
    waits = [x for x in lines if x.get("event") == "waiting for a cap"]
    assert len(waits) == 1 and waits[0]["window"] == "day" and waits[0]["iterations"] == 30
    assert waits[0]["resumes_at"].startswith("2026-12-03T00:00:00")
    assert clock.now() >= dt.datetime(2026, 12, 3, tzinfo=UTC)
    ledger = [json.loads(x) for x in open(ck / gjob.LEDGER)]
    assert len(ledger) == 50
    assert sum(1 for x in ledger if x["time"] < "2026-12-03") == 30


def test_a_later_reset_pauses_and_powers_off_then_goes_on(tmp_path, engine_bin, serve):
    clock = Clock(2026, 12, 2, 20, 0)
    _mock, url = serve(seed=5, now=clock.now)
    ck = tmp_path / "ck"
    ready(ck)
    cfg = config(url, caps={"week": 30})
    rc, lines, err = run_job(cfg, ck, engine_bin, clock)
    assert rc == 0, err                        # exit 0: the machine powers off
    paused = read(ck, gjob.PAUSED)
    assert paused["reason"] == "cap" and paused["window"] == "week" and paused["hands"] == 30
    assert paused["resumes_at"].startswith("2026-12-07T00:00:00")     # Monday
    assert paused["use"] == USE
    assert not (ck / "end.json").exists()
    assert any(x.get("event") == "paused" for x in lines)
    # launch --force after the reset: it goes on from the hands done.
    clock.t += 5 * 86400
    rc, lines, err = run_job(cfg, ck, engine_bin, clock, resume=True)
    assert rc == 0, err
    assert read(ck, gjob.RESULT)["hands"] == 50 and not (ck / gjob.PAUSED).exists()


# --- the other pauses ---------------------------------------------------------------------------

def test_a_hand_the_bot_cant_play_pauses_after_it(tmp_path, engine_bin, serve, monkeypatch):
    clock = Clock(2026, 12, 2, 1, 0)
    _mock, url = serve(seed=6, now=clock.now)
    ck = tmp_path / "ck"
    ready(ck)
    real = SearchBot.act

    def flaky(self, state):
        if state.hand_number == 4 and not os.environ.get("FIXED"):
            raise RuntimeError("the engine went away")
        return real(self, state)

    monkeypatch.setattr(SearchBot, "act", flaky)
    rc, _lines, err = run_job(config(url), ck, engine_bin, clock)
    assert rc == 0, err
    paused = read(ck, gjob.PAUSED)
    assert paused["reason"] == "fallback" and "the engine went away" in paused["detail"]
    hands = [h for h in hand_lines(ck) if h["type"] == "hand"]
    assert hands[-1]["fallback"] and len(hands) == 4
    monkeypatch.setenv("FIXED", "1")           # fixed between hands, then launch --force
    rc, _lines, err = run_job(config(url), ck, engine_bin, clock, resume=True)
    assert rc == 0, err
    assert read(ck, gjob.RESULT)["hands"] == 50 and read(ck, gjob.RESULT)["fallbacks"] == 1


def test_a_429_and_a_refused_key_pause(tmp_path, engine_bin, serve):
    clock = Clock(2026, 12, 2, 1, 0)
    _mock, url = serve(seed=7, now=clock.now, caps={"day": 10})   # the server's cap is lower
    ck = tmp_path / "ck"
    ready(ck)
    assert run_job(config(url), ck, engine_bin, clock)[0] == 0
    assert read(ck, gjob.PAUSED)["reason"] == "rate_limited"
    assert len([h for h in hand_lines(ck) if h["type"] == "hand"]) == 10
    _mock, url = serve(seed=8, now=clock.now, keys=["another-key-0123456789abcdefghijkl"])
    ck2 = tmp_path / "ck2"
    ready(ck2)
    rc, _lines, err = run_job(config(url), ck2, engine_bin, clock)
    assert rc == 0, err
    assert read(ck2, gjob.PAUSED)["reason"] == "key_refused"
    no_key_in(ck2)


def test_an_outage_is_waited_out_then_paused(tmp_path, engine_bin):
    clock = Clock(2026, 12, 2, 1, 0)
    with socket.socket() as s:               # a port nobody listens on
        s.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{s.getsockname()[1]}"
    ck = tmp_path / "ck"
    ready(ck)
    rc, _lines, err = run_job(config(url), ck, engine_bin, clock)
    assert rc == 0, err
    paused = read(ck, gjob.PAUSED)
    assert paused["reason"] == "outage" and paused["minutes"] >= 10
    assert "trying again in 1 min" in err


def test_the_small_blind_acting_first_after_the_flop_ends_the_run(tmp_path, engine_bin, serve):
    clock = Clock(2026, 12, 2, 1, 0)
    _mock, url = serve(seed=9, now=clock.now, postflop_first=SB_SEAT,
                       policy=lambda h: "k" if h.can_check() else "c")
    ck = tmp_path / "ck"
    ready(ck)
    rc, _lines, err = run_job(config(url), ck, engine_bin, clock)
    assert rc == 0, err
    end = read(ck, "end.json")
    assert end["end"] == "refused" and "small blind act first after the flop" in end["why"]


# --- refusals and fences ------------------------------------------------------------------------

def test_what_the_job_refuses_before_any_request(tmp_path, engine_bin, serve, monkeypatch):
    clock = Clock(2026, 12, 2, 1, 0)
    mock, url = serve(now=clock.now)
    # The terms not accepted, or no key: exit 1 (tools/cloud restarts, then fails the run).
    ck = tmp_path / "terms"
    ready(ck)
    rc, _l, err = run_job(config(url), ck, engine_bin, clock, accept_terms=False)
    assert rc == 1 and "--accept-terms" in err
    monkeypatch.setenv("PSCLOUD_SECRETS_DIR", str(tmp_path / "empty"))
    ck = tmp_path / "nokey"
    ready(ck)
    rc, _l, err = run_job(config(url), ck, engine_bin, clock)
    assert rc == 1 and "no API key" in err
    monkeypatch.delenv("PSCLOUD_SECRETS_DIR")
    ck = tmp_path / "noenv"
    ready(ck)
    assert run_job(config(url), ck, engine_bin, clock)[0] == 1        # nor GTOWIZARD_API_KEY
    # No agent but decision.json's: no decision, a failed reproduction, or an agent or an
    # option in the config end the run (end.json).
    monkeypatch.setenv(KEY_ENV, KEY)
    cases = {"nodecision": (None, config(url), "no decision.json"),
             "notreproduced": (False, config(url), "did not reproduce"),
             "agent": (True, dict(config(url), agent=["--play", "sample"]), "config keys"),
             "option": (True, config(url, agent_args=["--prune", "0"]), "gtowizard settings"),
             "caps": (True, config(url, caps={"day": 20_000}), "can be lowered here")}
    for name, (state, cfg, said) in cases.items():
        ck = tmp_path / name
        if state is None:
            os.makedirs(ck)
        else:
            ready(ck, reproduced=state)
        rc, _l, err = run_job(cfg, ck, engine_bin, clock)
        assert rc == 0, (name, err)
        assert said in read(ck, "end.json")["why"], name
        assert read(ck, gjob.MARK)["use"] == USE                       # marked all the same
    assert mock.requests == []                                         # nothing was sent
    # The CLI: --accept-terms is required.
    cfgfile = tmp_path / "gtowizard.json"
    cfgfile.write_text(json.dumps(config(url)))
    ck = tmp_path / "cli"
    ready(ck)
    assert gjob.main(["--config", str(cfgfile), "--checkpoint-dir", str(ck),
                      "--engine", engine_bin]) == 1
    assert mock.requests == []


def test_benchmark_folders_and_stages_stay_apart(tmp_path, engine_bin):
    """The checks and the Slumbot match never run in a benchmark run's folder; the benchmark
    job plays its own stage only, and the Slumbot job never plays it."""
    ck = tmp_path / "ck"
    ready(ck)
    sjob.write_json(str(ck), gjob.MARK, {"use": USE})
    slumbot_cfg = {"stage": "slumbot", "strategy": "/files/s.bps", "leaf": LEAF,
                   "slumbot": {"seed": 1}}
    err = io.StringIO()     # these never start the engine
    j = sjob.Job(slumbot_cfg, str(ck), resume=False, engine=engine_bin, out=io.StringIO(),
                 err=err)
    assert j.run() == 2 and "benchmark run's folder" in err.getvalue()
    assert not (ck / sjob.CHECKPOINT).exists()
    for job, stage in ((sjob.Job, "gtowizard"), (gjob.BenchmarkJob, "slumbot"),
                       (gjob.BenchmarkJob, "checks")):
        err = io.StringIO()
        j = job(dict(slumbot_cfg, stage=stage), str(tmp_path / f"x-{stage}"), resume=False,
                engine=engine_bin, out=io.StringIO(), err=err)
        assert j.run() == 2 and "unknown stage" in err.getvalue()


def test_the_repos_gtowizard_config_plays_the_plan():
    """docs/research/runs/phase7_gtowizard/gtowizard.json: 20,000 hands at GTO Wizard's own
    address, the published caps, the Slumbot run's leaf table, nothing the job refuses."""
    path = os.path.join(REPO, "docs", "research", "runs", "phase7_gtowizard", "gtowizard.json")
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    with open(os.path.join(REPO, "docs", "research", "runs", "phase7_slumbot", "slumbot.json"),
              encoding="utf-8") as f:
        slumbot = json.load(f)
    assert set(cfg) <= gjob.TOP and set(cfg["gtowizard"]) <= gjob.SETTINGS
    gc = cfg["gtowizard"]
    assert cfg["stage"] == "gtowizard" and gc["url"] == client_mod.API_URL
    assert gc["hands"] == 20_000 and not gc.get("caps")
    assert gc.get("key_file", gjob.KEY_FILE) == gjob.KEY_FILE
    assert gc["min_interval"] >= 0.5 and gc["wait_for_reset_hours"] >= 6.5
    for k in ("strategy", "tables", "leaf"):
        assert cfg[k] == slumbot[k]
    assert gc["seed"] not in (slumbot["slumbot"]["seed"], slumbot["slumbot"]["seed"] + 1)


def test_sigterm_saves_and_a_resume_finishes_the_open_hand(tmp_path, engine_bin, serve):
    """The tools/cloud contract, through the CLI: SIGTERM (a preemption) exits 75 with a hand
    perhaps open on the server; --resume plays it to the end first, and the run ends with the
    hands asked for and nothing left open."""
    import signal
    import subprocess
    import time
    mock, url = serve(seed=10)
    ck = tmp_path / "ck"
    ready(ck)
    cfgfile = tmp_path / "gtowizard.json"
    cfgfile.write_text(json.dumps(config(url, hands=30, min_interval=0.1, segment_hands=200)))
    cmd = [sys.executable, "-m", "tools.gtowizard.job", "--config", str(cfgfile),
           "--checkpoint-dir", str(ck), "--engine", engine_bin, "--accept-terms"]
    p = subprocess.Popen(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True)
    log = ck / "gtowizard-001.jsonl"
    deadline = time.time() + 60
    while time.time() < deadline and (not log.exists() or log.read_text().count(
            '"type":"hand"') < 3):
        time.sleep(0.05)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=60)
    assert p.returncode == sjob.EXIT_STOPPED, err
    assert json.loads(out.splitlines()[-1])["event"] == "saved on SIGTERM"
    p = subprocess.run(cmd + ["--resume"], cwd=REPO, capture_output=True, text=True,
                       timeout=120)
    assert p.returncode == 0, p.stderr
    assert read(ck, gjob.RESULT)["hands"] == 30
    assert len(mock.hands()) == 30 and all(h.finished is not None for h in mock.hands())
    assert all(r.get("type") != "lost" for r in hand_lines(ck))
    assert KEY not in p.stdout + p.stderr + out + err


def test_the_cloud_settings_example_plays_the_plan(tmp_path):
    """docs/research/runs/phase7_gtowizard/cloud-gtowizard.env.example: the Slumbot run's
    machine, disk and parts with this job as the trainer. It loads, names no project, bucket or
    account, has no cap and no --accept-terms until Kevin sets them, reads the key from Secret
    Manager (so the machine gets the cloud-platform scope), ships the two packages without their
    tests, keeps every result the job writes as an artifact and the key file as neither, and the
    job uses only the standard library."""
    import ast
    import fnmatch
    from tools.cloud import control, gce, settings
    from tools.cloud import supervisor as sup
    folder = os.path.join(REPO, "docs", "research", "runs", "phase7_gtowizard")
    with open(os.path.join(folder, "cloud-gtowizard.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(REPO, "docs", "research", "runs", "phase7_slumbot",
                           "cloud-slumbot.env.example"), encoding="utf-8") as f:
        slumbot = settings.parse_env_file(f.read())
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    for k in ("PROJECT", "BUCKET", "SERVICE_ACCOUNT", "BUDGET_USD", "TRAINER_ARGS"):
        assert values[k] == "", k
    assert "@" not in text and "\u2014" not in text
    own = {"RUN_NAME", "BUDGET_USD", "TRAINER_PYTHON_MODULE", "TRAINER_PYTHON_PACKAGES",
           "TRAINER_CONFIG", "REUSE_ARTIFACTS", "TRAINER_SECRETS", "TRAINER_ARGS"}
    assert {k: v for k, v in values.items() if k not in own} == \
        {k: v for k, v in slumbot.items() if k not in own}
    assert values["RUN_NAME"] == "hu-phase7-gtowizard"
    # decision.json and the leaf parts only: no slot, no other run's results.
    assert values["REUSE_ARTIFACTS"] == "hu-phase7-512m:part-*.leafpart,hu-phase7-checks:decision.json"
    strategy = tmp_path / "strategy-512000000.bps"
    strategy.write_bytes(b"b")
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("SERVICE_ACCOUNT=\n",
                       "SERVICE_ACCOUNT=pscloud-trainer@test-project.iam.gserviceaccount.com\n")
              .replace("TRAINER_FILES=~/phase6/run1/strategy-512000000.bps,~/abstraction/k200",
                       f"TRAINER_FILES={strategy},{tables}")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={REPO}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled)
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled.replace("BUDGET_USD=\n", "BUDGET_USD=20\n"))
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.gtowizard.job"
    assert s.python_packages() == ["tools/slumbot", "tools/gtowizard"]
    assert s.trainer_secrets == [{"secret": "gtowizard-benchmark", "file": gjob.KEY_FILE}]
    rc = control.run_config(s)
    assert rc["secrets"] == [{"secret": "gtowizard-benchmark", "file": gjob.KEY_FILE,
                              "project": "test-project"}]
    sup.check_run_config(dict(sup.DEFAULTS, **rc))
    assert "--scopes=cloud-platform" in gce.create_command(s, "us-central1-a", 3600, {}, "s")
    shipped = [name for name, _ in control.python_file_list(s)]
    assert "python/tools/gtowizard/job.py" in shipped
    assert "python/tools/slumbot/job.py" in shipped
    assert not [n for n in shipped if "/tests/" in n]
    # gtowizard.json names the files where TRAINER_FILES puts them.
    refs = settings.bundle_file_refs(os.path.join(folder, "gtowizard.json"))
    assert sorted(refs) == sorted([settings.VM_FILES + "/strategy-512000000.bps",
                                   settings.VM_FILES + "/k200"])
    results = [gjob.RESULT, gjob.AGENT_FILE, gjob.PAUSED, gjob.MARK, gjob.LEDGER,
               "gtowizard-001.jsonl", "gtowizard-100.jsonl", "decision.json", "end.json"]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for p in s.artifact_patterns + [s.CHECKPOINT_PATTERN]:
        assert not fnmatch.fnmatch(gjob.KEY_FILE, p), p
    for path in (gjob.__file__,):
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)
                    for a in n.names}
        imported |= {n.module.split(".")[0] for n in ast.walk(tree)
                     if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
        assert imported <= set(sys.stdlib_module_names) | {"__future__"}, path

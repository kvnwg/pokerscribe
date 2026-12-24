"""The job with a stand-in for our program and for the outside bot: order, restarts, stops, refusals."""
import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest

from tools.cloud import control
from tools.outside_bot import job as J, make_config as MC, read as R
from tools.s1b_b.job import sha256_of, tree_digest

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = os.path.join(J.ROOT, "docs", "research", "runs", "outside_bot", "full_size")
MATCH = os.path.join(HERE, "fake_match.py")


class FakeBot:
    """Starts nothing. ``refuse``: the step whose check from the inside fails."""
    refuse = ""
    up = True

    def __init__(self, folder, run, *, cargo, env, secret):
        self.checks, self.secret, self.did = [{"reached": []}], secret, []
        FakeBot.last = self

    def step(self, name):
        self.did.append(name)
        if name == FakeBot.refuse:
            raise J.Refused("the metadata address can be reached")

    def fetch_source(self):
        self.step("fetch_source")

    def fetch_weights(self):
        self.step("fetch_weights")

    def build(self):
        self.step("build")

    def start(self, ports):
        self.step("start")
        return [f"127.0.0.1:{p}" for p in ports]

    def beside(self, cmd):
        return list(cmd)

    def alive(self):
        return FakeBot.up

    def stop(self):
        self.did.append("stop")


@pytest.fixture
def run(tmp_path, monkeypatch):
    """``run()`` starts the job on a folder that stays the same; its exit code and the matches played."""
    monkeypatch.setattr(FakeBot, "refuse", "")
    monkeypatch.setattr(FakeBot, "up", True)
    monkeypatch.setenv("FAKE_LOG", str(tmp_path / "log"))
    d, engine, cards = tmp_path / "D", tmp_path / "engine", tmp_path / "cards"
    for x in (d, engine, cards):
        x.mkdir()
    (engine / "Cargo.toml").write_text("x")
    (cards / "river.abs").write_text("cards")
    cfg = MC.make()
    for f in cfg["files"].values():
        (d / f["file"]).write_text(f["label"])
        f.update(bytes=len(f["label"]), sha256=sha256_of(str(d / f["file"])))
    cfg.update(engine={"path": str(engine), "digest": tree_digest(str(engine))["digest"]},
               python={p: sha256_of(os.path.join(J.ROOT, p)) for p in J.PYTHON_FILES},
               cards={"dir": str(cards), "files": {"river.abs": sha256_of(str(cards / "river.abs"))}},
               deals=60, part_deals=20, arrangements=[[1, 2], [2, 4], [4, 1]], speed={"seed": 5, "deals": 40})

    def go(change=None, during=None):
        c = json.loads(json.dumps(cfg))
        if change:
            change(c)
        log = tmp_path / "log"
        log.write_text("")
        go.err = io.StringIO()
        job = J.Job(c, str(d), text=json.dumps(c), match=MATCH, bot=FakeBot, tick=0.005, out=io.StringIO(), err=go.err)
        if during:
            threading.Thread(target=during, args=(job,), daemon=True).start()
        code = job.go()
        return code, [x for x in log.read_text().splitlines() if "--seed 5 " not in x]
    go.dir, go.cfg = d, cfg
    return go


def asked(line):
    o = line.split()
    return o[o.index("--strategies") + 1], int(o[o.index("--seed") + 1]), int(o[o.index("--first-deal") + 1])


def test_everything_is_played_once_r4_first_and_read(run):
    code, played = run()
    assert code == 0, run.err.getvalue()
    assert len(played) == len(set(played)) == 24
    # R4's four matches before R+'s. Up to four parts start side by side, so near the change of file
    # a part can only be out of place by the three beside it (one lane: the next test, exact).
    assert all("4096000000" in x for x in played[:9]) and all("1024000000" in x for x in played[15:])
    r4 = [x for x in played if "4096000000" in x]
    r_plus = [x for x in played if "1024000000" in x]
    assert len(r4) == len(r_plus) == 12
    for line in played:
        pair, seed, _ = asked(line)
        assert pair.startswith("outside:") == (seed in (1316913, 1316915))
        assert "?read=never-all-in+near-all-in" in pair and "search" not in pair
    # Both files on the same deals.
    assert sorted(asked(x)[1:] for x in r4) == sorted(asked(x)[1:] for x in r_plus)
    text = (run.dir / "outside-reading.txt").read_text()
    assert text.count("THE WORD") == 2 and "NOT" not in text
    speed = json.loads((run.dir / "outside-speed.json").read_text())["machines"][0]
    assert speed["kept"] == {"servers": 2, "threads_each": 4, "deals_per_second": 160.0}
    assert speed["rates"] == {"ours-alone": 160.0, "theirs-alone": 160.0}
    assert "R4 (4,096M) done in" in run.err.getvalue()
    # What must stay out of sight: our files, the job's folder, the engine, the cards.
    assert {str(run.dir), str(run.dir / run.cfg["files"]["r4"]["file"]), run.cfg["engine"]["path"],
            run.cfg["cards"]["dir"], J.ROOT} <= set(FakeBot.last.secret)
    assert FakeBot.last.did[-1] == "stop"


def test_with_one_lane_the_parts_are_played_in_the_plans_order(run):
    code, played = run(lambda c: c.update(arrangements=[[1, 2]]))
    assert code == 0, run.err.getvalue()
    plan = [("4096000000" if p["file"] == "r4" else "1024000000", p["seed"], p["first"]) for p in R.parts(run.cfg)]
    assert [x[0] for x in plan] == ["4096000000"] * 12 + ["1024000000"] * 12
    assert [("4096000000" if "4096000000" in x else "1024000000", *asked(x)[1:]) for x in played] == plan


def test_a_new_start_plays_only_what_is_missing(run):
    assert run()[0] == 0
    before = (run.dir / "outside-reading.txt").read_text()
    lost = [R.name(p) for p in R.parts(run.cfg)][5:7]
    for x in lost:
        os.remove(run.dir / x)
    code, played = run()
    assert code == 0 and len(played) == 2
    assert (run.dir / "outside-reading.txt").read_text() == before
    code, played = run()
    assert code == 0 and played == [] and FakeBot.last.did[-1] == "stop"


@pytest.mark.alone  # it measures time (pytest.ini)
def test_a_stop_ends_at_once_and_loses_only_what_was_playing(run, monkeypatch):
    monkeypatch.setenv("FAKE_SLEEP", "0.2")

    def stop(job):
        while len([x for x in os.listdir(run.dir) if x.startswith("outside-p-")]) < 2:
            time.sleep(0.01)
        job.on_signal(15, None)
    t0 = time.monotonic()
    assert run(during=stop)[0] == J.EXIT_STOPPED and time.monotonic() - t0 < 10
    kept = len([x for x in os.listdir(run.dir) if x.startswith("outside-p-")])
    assert "NOT FINISHED" in (run.dir / "outside-reading.txt").read_text()
    monkeypatch.setenv("FAKE_SLEEP", "0")
    code, played = run()
    assert code == 0 and len(played) == 24 - kept


def test_a_shutdown_that_kills_the_programs_first_is_a_stop_not_a_failure(run, monkeypatch):
    monkeypatch.setenv("FAKE_SLEEP", "30")

    def shutdown(job):
        while not os.path.exists(os.path.join(job.work, "logs", "speed-1-0.err")):
            time.sleep(0.01)
        time.sleep(0.3)
        for pid in os.popen(f"pgrep -f {MATCH}").read().split():
            with contextlib.suppress(ProcessLookupError):
                os.kill(int(pid), signal.SIGTERM)
        time.sleep(0.3)
        job.on_signal(15, None)
    assert run(during=shutdown)[0] == J.EXIT_STOPPED
    assert not [x for x in os.listdir(run.dir) if "failed" in x or "refused" in x]


@pytest.mark.parametrize("step", ["build", "start"])
def test_a_failed_check_stops_the_job_before_a_hand_and_for_good(run, monkeypatch, step):
    monkeypatch.setattr(FakeBot, "refuse", step)
    code, played = run()
    assert code == 2 and played == [] and "the metadata address can be reached" in run.err.getvalue()
    assert (step == "start") == ("start" in FakeBot.last.did)
    monkeypatch.setattr(FakeBot, "refuse", "")
    FakeBot.last.did.clear()
    code, played = run()        # the next start refuses at once
    assert code == 2 and played == [] and FakeBot.last.did == []


def test_a_wrong_file_or_another_config_is_refused(run):
    (run.dir / run.cfg["files"]["r-plus"]["file"]).write_text("other")
    code, played = run()
    assert code == 2 and played == [] and "strategy-1024000000.bps is not the planned file" in run.err.getvalue()


def test_another_config_on_a_started_run_is_refused(run):
    assert run()[0] == 0
    assert run(lambda c: c["tests"][0].update({"ours-alone": 99}))[0] == 2


def test_a_part_that_fails_twice_is_recorded_and_the_others_go_on(run, monkeypatch):
    monkeypatch.setenv("FAKE_FAILS", "1316914:20")
    code, played = run()
    assert code == 2 and len(played) == 26      # two parts (one a file) twice each
    assert (run.dir / "outside-failed-r4-1-theirs-alone-001.json").exists()
    assert (run.dir / "outside-reading.txt").read_text().count("NOT FINISHED") == 2


def test_a_server_that_died_ends_the_job_so_that_it_is_started_again(run, monkeypatch):
    monkeypatch.setenv("FAKE_FAILS", "1316913:0")
    monkeypatch.setattr(FakeBot, "up", False)
    assert run()[0] == 1
    monkeypatch.setenv("FAKE_FAILS", "")
    monkeypatch.setattr(FakeBot, "up", True)
    assert run()[0] == 0


def test_two_programs_that_disagree_on_the_rules_stop_before_the_matches(run, monkeypatch):
    monkeypatch.setenv("FAKE_REFUSED", "3")
    code, played = run()
    assert code == 2 and played == [] and "3 refused questions" in run.err.getvalue()


@pytest.mark.parametrize("change, why", [
    (lambda c: c["tests"][1].update({"ours-alone": 1316913}), "own seed"),
    (lambda c: c.update(part_deals=7), "whole parts"), (lambda c: c["tests"].pop(), "two tests"),
    (lambda c: c.update(arrangements=[[7, 1]]), "split evenly"),
    (lambda c: c["files"]["r4"].update(sha256="x"), "files.r4")])
def test_a_config_that_makes_no_sense_is_refused(change, why):
    cfg = MC.make()
    J.check_config(cfg)
    change(cfg)
    with pytest.raises(J.Refused, match=why):
        J.check_config(cfg)


# --- the launch kit -----------------------------------------------------------------------------------

def prepare(monkeypatch):
    monkeypatch.syspath_prepend(FULL)
    sys.modules.pop("prepare", None)
    import prepare
    return prepare


def test_the_committed_plan_is_the_config_makers():
    with open(os.path.join(FULL, "outside.json"), encoding="utf-8") as f:
        assert json.load(f) == MC.make()


def test_settings_are_filled_in_outside_the_repo(tmp_path, monkeypatch):
    p = prepare(monkeypatch)
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("# old\nPROJECT=p-1\nBUCKET=b-1\nSERVICE_ACCOUNT=s@x\nBUDGET_USD=99\n")
    assert p.settings(str(tmp_path)) == "ready"
    env = (tmp_path / "cloud-outside.env").read_text()
    assert "PROJECT=p-1\n" in env and "BUDGET_USD=5.00\n" in env and f"TRAINER_CONFIG={tmp_path}/outside-launch.json\n" in env
    monkeypatch.setattr(p.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    assert p.sources(str(tmp_path)) == "sources match"
    launch = json.loads((tmp_path / "outside-launch.json").read_text())
    J.check_config(launch)
    launch["deals"] = 1
    (tmp_path / "outside-launch.json").write_text(json.dumps(launch))
    assert p.sources(str(tmp_path)).startswith("SOURCES DIFFER")
    assert p.settings(str(tmp_path)).endswith("already exists: stop")


def test_the_example_holds_no_names_and_the_bundle_has_all_the_job_imports(tmp_path):
    env = {}
    with open(os.path.join(FULL, "cloud-outside.env.example"), encoding="utf-8") as f:
        env = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    assert all(env[k] == "" for k in ("PROJECT", "BUCKET", "SERVICE_ACCOUNT", "TRAINER_CONFIG"))

    class Settings:
        def python_packages(self):
            return env["TRAINER_PYTHON_PACKAGES"].split(",")
    for name, path in control.python_file_list(Settings()):
        to = tmp_path / name
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(open(path, "rb").read())
    p = subprocess.run([sys.executable, "-m", env["TRAINER_PYTHON_MODULE"], "--help"], cwd=tmp_path, capture_output=True,
                       text=True, env={"PATH": os.environ["PATH"], "PYTHONPATH": str(tmp_path / "python")})
    assert p.returncode == 0 and "--checkpoint-dir" in p.stdout, p.stderr

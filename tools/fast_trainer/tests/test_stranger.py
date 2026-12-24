"""Our own stranger's training (tools/fast_trainer/stranger.py) on stand-in commands
(fake_stranger.py): the config is the plan's; the run through each of its ends; a stop and a restart;
the refusals; the reading's arithmetic; the launch's small steps. The trainer is today's, so nothing
here may ask for ``every_hand``."""
import importlib.util
import json
import math
import os
import signal
import sys
import time

import pytest

from tools.fast_trainer import stranger as S
from tools.fast_trainer import stranger_config as C
from tools.fast_trainer.tests import test_fast_trainer as T
from tools.s1b_b.job import tree_digest

HERE = os.path.dirname(os.path.abspath(__file__))
SECOND = os.path.join(T.ROOT, "docs", "research", "runs", "exam", "strangers", "second")
FAKE = os.path.join(HERE, "fake_stranger.py")
HALF, LAST = 1024000000, 2048000000
FILES = [f"stranger-{x}.bps" for x in (HALF, LAST)]


class Machine(T.Machine):
    def __init__(self, tmp):
        self.tmp, self.dir, self.bin = tmp, os.path.join(tmp, "D"), os.path.join(tmp, "bin")
        self.log, self.state = os.path.join(tmp, "calls.log"), os.path.join(tmp, "state")
        src = os.path.join(tmp, "src", "engine")
        for d in (self.dir, self.bin, self.state, src):
            os.makedirs(d)
        for name in ("blueprint", "exam", "cargo"):
            os.symlink(FAKE, os.path.join(self.bin, name))
        cfg = C.plan()
        for part in ("matches", "half"):
            for c in cfg[part].values():
                c.update(deals=4, shard_deals=2)
        cfg["thinker"]["sessions"] = 1000
        cfg["memory"] = {"reserve_gb": 0, "sample_seconds": 0.05}
        r = cfg["files"]["R"]
        self.write(os.path.join(self.dir, r["file"]), "mark 3\n", r)
        for k in ("tables", "stranger_tables"):
            tdir = cfg[k]["dir"] = os.path.join(tmp, k)
            os.makedirs(tdir)
            for name, rec in cfg[k]["files"].items():
                self.write(os.path.join(tdir, name), k + name, rec)
        cfg["training"]["trainer"]["spec"]["abstraction"] = cfg["stranger_tables"]["dir"]
        self.write(os.path.join(src, "Cargo.toml"), "[workspace]\n", {})
        d = tree_digest(src)
        cfg.update(build="0" * 40, sources={
            "engine": {"path": src, "digest": d["digest"], "files": d["files"]},
            "python": S.python_sources()})
        cfg["bindings"].update(cargo=os.path.join(self.bin, "cargo"), env={})
        self.cfg = cfg

    def command(self):
        cmd = super().command()
        cmd[cmd.index("tools.fast_trainer.job")] = "tools.fast_trainer.stranger"
        return cmd


@pytest.fixture
def machine(tmp_path):
    return Machine(str(tmp_path))


def prepare():
    spec = importlib.util.spec_from_file_location("prepare_second", os.path.join(SECOND, "prepare.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --- the plan --------------------------------------------------------------------------------

def test_the_committed_config_is_the_plan():
    with open(os.path.join(SECOND, "stranger.json")) as f:
        cfg = json.load(f)
    assert cfg == C.plan()
    assert cfg["rules"] == {"within": 2.0, "z95": 1.96, "thinker_below": 2.0, "thinker_z": 2.5}
    assert cfg["thinker"]["sessions"] == 9000
    assert cfg["training"]["iterations"] == [HALF, LAST] and cfg["slots"] == 64
    # Only the last file is judged; the half-way one plays the same matches on the same deals.
    for k in "ab":
        x, y = cfg["matches"][k], cfg["half"][k]
        assert {**x, "agent": 0, "field": 0} == {**y, "agent": 0, "field": 0}
    with pytest.raises(S.Refused, match="LAUNCH.md"):
        S.check_config(cfg)


def test_the_trainer_is_todays_with_r_plus_settings():
    """R+'s own spec but for the seed, the card tables and the dense layout."""
    with open(os.path.join(T.ROOT, "docs", "research", "runs", "phase8", "trainer.json")) as f:
        old = json.load(f)["spec"]
    new = C.plan()["training"]["trainer"]["spec"]
    assert "every_hand" not in new["training"] and new["training"].pop("dense") == {}
    assert new["training"].pop("seed") == 1317262 and old["training"].pop("seed") == 1
    assert new.pop("abstraction") == C.TABLES["dir"] and old.pop("abstraction").endswith("/k200")
    assert new == old
    assert new["training"]["linear"] == [7000000, 280000000] and new["training"]["pruning"]["warmup"] == 140000000


def test_the_seeds_are_the_registered_ones():
    with open(os.path.join(T.ROOT, "docs", "research", "seeds.json")) as f:
        mine = next(x for x in json.load(f)["allocations"] if x["name"] == "exam-strangers")["seeds"]
    cfg = C.plan()
    used = [C.SEEDS["cards"], cfg["training"]["trainer"]["spec"]["training"]["seed"],
            *(c["seed"] for c in cfg["matches"].values())]
    assert len(set(used)) == 4 and all(mine[0] <= s <= mine[1] for s in used)
    assert all(1316640 <= s <= 1316649 for s in cfg["thinker"]["seeds"])       # the exam's tuning range


# --- the run through its ends ----------------------------------------------------------------

def test_a_strong_file_that_the_thinker_loses_to_is_a_stranger(machine):
    r = machine.run(FAKE_TIES="N=-0.5,H=-3")
    assert r.returncode == 0, r.stderr
    s = machine.read("summary")
    assert s["complete"] and s["outcome"] == {"end": "stranger"}
    # One training to the length, no speeds, no attackers, no BR6.
    assert machine.calls("train") == [["0", str(LAST)]]
    assert not any(machine.calls(k) for k in ("bench", "lbr6", "respond", "value"))
    assert [x[0] for x in machine.calls("cargo")] == ["exam"]
    assert [x["file"] for x in s["training"]["files"]] == FILES
    asked = json.load(open(os.path.join(machine.dir, "s1b-bp2-trainer.json")))
    assert asked["until"] == LAST and asked["strategies"] == {"at": [HALF]}
    assert "every_hand" not in asked["spec"]["training"]
    # Both seatings, and the thinker's five tables: R+'s cards for R+, its own for the new file.
    order = [tuple(x[:2]) for x in machine.calls("arena")]
    assert set(order[:4]) == {("N", "R"), ("R", "N")} and set(order[4:]) == {("H", "R"), ("R", "H")}
    tables = machine.calls("exam")
    assert [int(x[0]) for x in tables] == C.SEEDS["thinker"]
    assert all(FILES[1] + f"?tables={machine.tmp}/stranger_tables&" in x[2]
               and x[2].startswith("strong:blueprint:/")
               and f"?tables={machine.tmp}/tables&" in x[3] for x in tables)
    v = s["verdict"]
    assert v["sides"]["r_plus_alone"]["bb100"] == pytest.approx(-0.5)
    assert v["thinker"]["sessions"] == 5000 and v["thinker"]["bb100"] == pytest.approx(-6)
    assert v["thinker"]["se"] == pytest.approx(54 / math.sqrt(5000), rel=1e-3)
    # The half-way file is far behind, and that decides nothing.
    assert s["half"]["both"]["bb100"] == pytest.approx(-3) and not s["half"]["sides"]["r_plus_alone"]["holds"]
    text = prepare().result(machine.dir)
    assert "IT IS A STRANGER" in text and "-3.00 ± 0.07" in text and "FAILS" not in text
    # A second start does nothing again.
    n = len(open(machine.log).readlines())
    assert machine.run().returncode == 0 and len(open(machine.log).readlines()) == n


@pytest.mark.parametrize("env, end", [
    ({"FAKE_TIES": "N=-3,H=3"}, "too-weak"), ({"FAKE_THINK": "2"}, "thinker-gets-through"),
    ({"FAKE_THINK": "1"}, "thinker-gets-through")])        # at best +2.5: it may still win 2
def test_a_file_that_misses_a_mark_is_no_stranger(machine, env, end):
    r = machine.run(**env)
    assert r.returncode == 0, r.stderr
    assert machine.read("summary")["outcome"] == {"end": end}
    assert "NOT A STRANGER" in prepare().result(machine.dir)


def test_a_win_that_is_gone_is_enough_and_the_strict_reading_only_prints(machine):
    r = machine.run(FAKE_THINK="0")
    assert r.returncode == 0, r.stderr
    s, text = machine.read("summary"), prepare().result(machine.dir)
    assert s["outcome"] == {"end": "stranger"} and not s["verdict"]["thinker"]["loses_clearly"]
    assert "at best +1.50 (must be below +2): holds" in text and "IT IS A STRANGER" in text
    assert "reported only, the strict reading: it does not lose by 2.5 standard errors or more" in text


def test_a_stop_goes_on_where_it_was(machine):
    p = machine.start(FAKE_TRAIN_SLEEP=2)
    end = time.time() + 60
    while not os.path.exists(os.path.join(machine.dir, FILES[0])) and time.time() < end:
        time.sleep(0.02)                            # stopped between the two files
    p.send_signal(signal.SIGTERM)
    p.communicate(timeout=60)
    assert p.returncode == 75 and "NOT FINISHED" in prepare().result(machine.dir)
    # The next machine gets ``exam`` back from the bucket, which keeps no permissions.
    os.chmod(os.path.join(machine.dir, S.EXAM_BIN), 0o644)
    seed = C.SEEDS["thinker"][2]                    # the thinker's third table fails once
    assert machine.run(FAKE_FAIL=f"exam:{seed}:0=1").returncode == 1
    assert machine.run().returncode == 0
    assert machine.read("summary")["outcome"] == {"end": "stranger"}
    assert machine.calls("train") == [["0", str(LAST)], [str(HALF), str(LAST)]]
    assert len(machine.calls("arena")) == 8
    assert [int(x[0]) for x in machine.calls("exam")] == C.SEEDS["thinker"][:3] + C.SEEDS["thinker"][2:]


# --- the refusals ----------------------------------------------------------------------------

def test_other_card_tables_are_refused_before_anything_runs(machine):
    with open(os.path.join(machine.tmp, "stranger_tables", "turn.abs"), "a") as f:
        f.write("x")
    r = machine.run()
    assert r.returncode == 2 and "turn.abs is not the planned table" in r.stderr
    assert not machine.calls("train")


@pytest.mark.parametrize("env", [{"FAKE_ILLEGAL_MATCH": 1}, {"FAKE_THINK_ILLEGAL": 1}])
def test_illegal_actions_stop_the_reading(machine, env):
    r = machine.run(**env)
    assert r.returncode == 2 and "illegal actions" in r.stderr
    assert not os.path.exists(os.path.join(machine.dir, S.VERDICT))


@pytest.mark.parametrize("change", [
    lambda c: c.update(sources=None),
    lambda c: c["training"].update(iterations=[LAST]),
    lambda c: c["training"].update(iterations=[LAST, HALF]),
    lambda c: c["training"]["trainer"]["spec"]["training"].update(every_hand=True),
    lambda c: c["training"]["trainer"]["spec"]["training"].pop("dense"),
    lambda c: c.update(stranger_tables=c["tables"]),            # R+'s own cards: no stranger
    lambda c: c["training"]["trainer"]["spec"].update(abstraction=c["tables"]["dir"]),
    lambda c: c["matches"].pop("b"),
    lambda c: c["matches"]["a"].update(agent="H"),              # the half-way file is never judged
    lambda c: c["thinker"].update(seeds=[]),
])
def test_a_config_that_isnt_the_plans_is_refused(machine, change):
    S.check_config(machine.cfg)
    change(machine.cfg)
    with pytest.raises(S.Refused):
        S.check_config(machine.cfg)


# --- the reading -----------------------------------------------------------------------------

@pytest.mark.parametrize("a, b, think, end, loses", [
    (-1.5, 1.5, -0.63, "stranger", True), (-1.7, 0.0, -9.0, "too-weak", True),  # one seating is enough to fail
    (0.0, 1.7, -9.0, "too-weak", True), (4.0, -4.0, -9.0, "stranger", True),    # stronger than R+ passes
    (0.0, 0.0, -0.62, "stranger", False), (0.0, 0.0, 1.5, "stranger", False),   # at best +1.99
    (0.0, 0.0, 1.52, "thinker-gets-through", False), (0.0, 0.0, 9.0, "thinker-gets-through", False)])
def test_the_pass_mark(a, b, think, end, loses):
    figs = {"a": {"bb100": a, "se": 0.23}, "b": {"bb100": b, "se": 0.23}}
    v = S.verdict(C.plan(), figs, {"bb100": think, "se": 0.25})
    assert v["end"] == end and v["thinker"]["loses_clearly"] == loses
    assert v["thinker"]["upper"] == pytest.approx(think + 0.49)


def test_the_thinkers_sessions_add_up_over_the_seeds():
    x = [[1.0, -4.0, 2.0], [0.0, -9.0, 3.0]]
    lines = [{"sessions": 3, "minus": [{"sums": [sum(v), sum(y * y for y in v)]}]} for v in x]
    flat = x[0] + x[1]
    mean = sum(flat) / 6
    got = S.thinker(lines)
    assert got["bb100"] == pytest.approx(mean) and got["sessions"] == 6
    assert got["se"] == pytest.approx(math.sqrt(sum((v - mean) ** 2 for v in flat) / 5 / 6))
    assert got["by_seed"] == pytest.approx([-1 / 3, -2.0])


# --- the launch's small steps ------------------------------------------------------------------

def test_the_settings_step_fills_in_the_account_and_the_commit(tmp_path):
    prep = prepare()
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=s\nBUDGET_USD=9\n")
    assert prep.settings(str(tmp_path)) == "ready: 2,048,000,000 iterations, with a file at 1,024,000,000 too"
    env = dict(x.strip().split("=", 1) for x in open(tmp_path / "cloud-stranger2.env")
               if "=" in x and not x.startswith("#"))
    assert (env["PROJECT"], env["BUCKET"], env["SERVICE_ACCOUNT"]) == ("p", "b", "s")
    assert float(env["BUDGET_USD"]) <= 5.0 and env["MACHINE_TYPE"] == "c4a-highcpu-64"
    assert env["PROVISIONING"] == "SPOT" and env["DELETE_WHEN_FINISHED"] == "true"
    assert {"stranger-*.bps", "log.jsonl", "stages.jsonl"} <= set(env["ARTIFACT_PATTERNS"].split(","))
    # Both sets of card tables go up under the names the config gives them.
    cfg = json.load(open(env["TRAINER_CONFIG"]))
    assert [os.path.basename(x) for x in env["TRAINER_FILES"].split(",")] == [
        os.path.basename(cfg[k]["dir"]) for k in ("tables", "stranger_tables")]
    S.check_config(cfg)
    assert cfg["training"]["trainer"]["spec"]["training"]["threads"] == int(env["MACHINE_TYPE"].split("-")[-1])
    assert C.MC.same_plan(cfg, C.plan()) and cfg["phase"] == "launch"
    assert "stop" in prep.settings(str(tmp_path))       # never written over


def test_the_card_tables_step_checks_every_file(tmp_path, monkeypatch):
    prep = prepare()
    assert "stop" in prep.cards(str(tmp_path))
    want = C.TABLES["files"]
    for name in want:
        (tmp_path / name).write_text(name)
    assert "stop" in prep.cards(str(tmp_path))
    monkeypatch.setattr(C, "TABLES", {"dir": "x", "files": {
        n: {"bytes": len(n), "sha256": S.sha256_of(str(tmp_path / n))} for n in want}})
    assert prep.cards(str(tmp_path)) == "card tables match"


def test_only_a_pass_is_written_for_the_exam(tmp_path):
    prep, out = prepare(), tmp_path / "file.json"
    s = {"phase": "launch", "complete": True, "outcome": {"end": "stranger"}, "tables": C.TABLES,
         "training": {"files": [{"file": n, "bytes": 5, "sha256": x * 64, "iterations": 1}
                                for n, x in zip(FILES, "ba")]}}
    for bad in ({"outcome": {"end": "too-weak"}}, {"outcome": {"end": "thinker-gets-through"}},
                {"complete": False, "outcome": None}, {"phase": "dry-run"}):
        (tmp_path / "s1b-bp2-summary.json").write_text(json.dumps({**s, **bad}))
        assert prep.exam(str(tmp_path), str(out)).startswith("NOTHING WRITTEN") and not out.exists()
    (tmp_path / "s1b-bp2-summary.json").write_text(json.dumps(s))
    assert prep.exam(str(tmp_path), str(out)).startswith("wrote")
    assert json.loads(out.read_text()) == {
        "file": FILES[1], "bytes": 5, "sha256": "a" * 64,
        "cards": {n: x["sha256"] for n, x in C.TABLES["files"].items()}}
    assert "stop" in prep.exam(str(tmp_path), str(out))


def test_the_tables_folder_is_the_one_the_exam_reads():
    assert C.TABLES["dir"] == "/opt/pscloud/bundle/files/k200-second"
    assert os.path.basename(prepare().CARDS) == "k200-second"


def test_every_launch_command_stands_alone():
    text = open(os.path.join(SECOND, "LAUNCH.md")).read()
    blocks = [b.split("```")[0].strip().splitlines() for b in text.split("```bash\n")[1:]]
    assert len(blocks) >= 8
    assert all(len(b) == 1 and b[0].startswith("cd ~/pokerscribe && ") for b in blocks)

"""The small form that the training's own machine makes of its last file once the run is over (tools/full_size/small_form.py): only if every number is
the same, and nothing else of the run changes. When it runs is the supervisor's (tools/cloud/tests/test_supervisor.py, "last_step")."""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from tools.cloud import control
from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import one_tree as MC
from tools.full_size import small_form as S

FOLDER = os.path.dirname(MC.FORM)
LAST, SMALL = "one-tree-300.bps", "small-one-tree-300.bps"
ENGINE = """#!/usr/bin/env python3
import json, os, sys, time
word, what, a, b = sys.argv[1:]
how = os.environ.get("HOW", "")
assert word == "small" and os.path.basename(a) == "one-tree-300.bps"
if how == what + " fails":
    sys.exit("no room for it")
if how == what + " hangs":
    print("here", file=sys.stderr, flush=True); open(a + ".hangs", "w").close(); time.sleep(300)
if what == "make":
    assert not os.path.exists(b)
    open(b, "wb").write(b"small " + open(a, "rb").read()[:10])
    print(json.dumps({"small_bytes": 16}))
else:
    n = int(os.environ.get("NUMBERS", 5))
    print(json.dumps({"numbers": n, "different": int(how == "differs"), "problems": [], "the_same": how != "differs"}))
"""


class Run:
    def __init__(self, tmp):
        self.dir, self.engine, self.config = str(tmp / "run"), str(tmp / "trainer"), str(tmp / "c.json")
        os.mkdir(self.dir)
        with open(self.engine, "w") as f:
            f.write(ENGINE)
        os.chmod(self.engine, 0o755)
        with open(self.config, "w") as f:
            json.dump({"training": {"places": 5}}, f)
        whole = b"every number of the file" * 100
        with open(os.path.join(self.dir, LAST), "wb") as f:
            f.write(whole)
        self.last = {"file": LAST, "bytes": len(whole), "sha256": hashlib.sha256(whole).hexdigest()}
        self.summary({"complete": True, "outcome": {"end": "trained", "exam": LAST}, "training": {"files": [{"file": "one-tree-100.bps"}, self.last]}})

    def summary(self, x):
        with open(os.path.join(self.dir, "s1b-bp2-summary.json"), "w") as f:
            json.dump(x, f)

    def start(self, **env):
        """As the supervisor starts it: the job's own command, its other words included, and the new one behind them."""
        cmd = [sys.executable, "-m", "tools.full_size.job", "--config", self.config, "--checkpoint-dir", self.dir, "--cores", "4", "--small-form"]
        return subprocess.Popen(cmd, cwd=K.ROOT, env={**os.environ, "PSCLOUD_ENGINE_BIN": self.engine, **env}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def run(self, **env):
        p = self.start(**env)
        out, err = p.communicate(timeout=60)
        with open(os.path.join(self.dir, S.RECORD)) as f:
            x = json.load(f)
        assert json.loads(out) == {"event": "small form", **x}, err
        return p.returncode, x

    def files(self):
        return sorted(os.listdir(self.dir))


@pytest.fixture
def run(tmp_path):
    return Run(tmp_path)


BEFORE = [LAST, "s1b-bp2-summary.json"]


def test_it_is_made_checked_and_named(run):
    code, x = run.run()
    with open(os.path.join(run.dir, SMALL), "rb") as f:
        made = f.read()
    assert (code, made) == (0, b"small every numb") and x.pop("seconds") >= 0
    assert x == {"file": SMALL, "bytes": 16, "sha256": hashlib.sha256(made).hexdigest(), "of": LAST, "of_sha256": run.last["sha256"], "numbers": 5, "different": 0}
    assert run.files() == sorted([*BEFORE, SMALL, S.RECORD, "bp2-work"]) and os.listdir(os.path.join(run.dir, "bp2-work")) == []
    # One more start of the machine doesn't make it again.
    at = os.stat(os.path.join(run.dir, SMALL)).st_mtime_ns
    p = run.start(HOW="make fails")
    assert p.communicate(timeout=60)[0] == "" and p.returncode == 0 and os.stat(os.path.join(run.dir, SMALL)).st_mtime_ns == at


@pytest.mark.parametrize("env, why", [
    ({"HOW": "make fails"}, "`small make` failed: no room for it"),
    ({"HOW": "check fails"}, "`small check` failed: no room for it"),
    ({"HOW": "differs"}, 'it isn\'t the same: {"different": 1, "problems": []}'),       # even if the engine didn't call it a fault
    ({"NUMBERS": "4"}, "the check asked 4 numbers, and the tree has 5"),
])
def test_one_number_that_differs_and_nothing_is_kept(run, env, why):
    assert run.run(**env) == (1, {"none": why})
    assert run.files() == sorted([*BEFORE, S.RECORD, "bp2-work"]) and os.listdir(os.path.join(run.dir, "bp2-work")) == []
    assert run.run()[0] == 0 and SMALL in run.files()       # a later start may try again


def test_a_run_without_a_whole_last_file_has_none(run):
    with open(os.path.join(run.dir, LAST), "ab") as f:
        f.write(b"x")
    assert run.run() == (1, {"none": f"{LAST} isn't here with its 2,400 bytes"})
    for x in ({"complete": False, "outcome": None}, {"complete": True, "outcome": {"end": "stopped early", "at": "p1"}}):
        run.summary(x)
        assert run.run() == (1, {"none": "the training has no last file"})


def test_it_ends_at_once_when_it_is_told_to_and_takes_the_program_with_it(run):
    p = run.start(HOW="check hangs")
    end = time.time() + 60
    while not os.path.exists(os.path.join(run.dir, LAST + ".hangs")) and time.time() < end:
        time.sleep(0.02)
    p.send_signal(signal.SIGTERM)
    assert p.wait(timeout=20) == 1
    with open(os.path.join(run.dir, S.RECORD)) as f:
        assert json.load(f) == {"none": "it was stopped before it was done"}
    assert SMALL not in run.files() and not subprocess.run(["pgrep", "-f", run.engine], capture_output=True).stdout


def test_a_disk_without_room_isnt_filled(run, monkeypatch):
    monkeypatch.setattr(S.shutil, "disk_usage", lambda _: type("D", (), {"free": 799}))
    with pytest.raises(S.No, match="0.0 GB are free"):
        S.SmallForm({"training": {}}, run.dir, run.engine).make()


# --- the kit -----------------------------------------------------------------------------------

def test_the_one_trees_machine_makes_it_and_the_job_knows_the_word():
    def of(path):
        s = cloud.load(path, environ={}, require_file=True)
        s.values["TRAINER_CONFIG"] = "c.json"           # prepare.py writes this one
        return s, control.run_config(s)
    s, c = of(os.path.join(FOLDER, "cloud-one-tree-1.env.example"))
    assert (s.trainer_last_args, c["last_args"], c["last_seconds"]) == ([S.FLAG], [S.FLAG], 900.0)
    assert J.small_form.asked(["--config", "x", *c["last_args"]]) and not J.small_form.asked(["--config", "x"])
    assert "small-one-tree-*.bps" in s.artifact_patterns and "tools/full_size/small_form.py" in J.PYTHON_FILES
    # The other kits' machines do what they did.
    assert "last_args" not in of(os.path.join(K.RUNS, "next_tree", "full_size", "cloud-next-tree-1.env.example"))[1]


def test_the_result_says_what_became_of_it(tmp_path, monkeypatch):
    steps, last, bucket = K.Steps(FOLDER, MC, "one-tree-1", "x", lambda f: (1, ""), look=True), {"sha256": "a" * 64}, {SMALL: 16}
    monkeypatch.setattr(K.Steps, "holds", staticmethod(lambda env, run, file, size: run == "one-tree-1" and bucket.get(file) == size))
    env = {"RUN_NAME": "one-tree-1", "TRAINER_LAST_ARGS": "--small-form"}

    def said(x):
        if x is not None:
            (tmp_path / S.RECORD).write_text(json.dumps(x))
        return steps.small(str(tmp_path), last, env)
    x = {"file": SMALL, "bytes": 16, "sha256": "b" * 64, "of": LAST, "of_sha256": "a" * 64, "numbers": 5496955745}
    assert steps.small(str(tmp_path), last, {"RUN_NAME": "one-tree-1"}) == []           # a kit that doesn't ask for one says nothing
    assert said(None)[0].startswith("NO SMALL FORM: the machine left no word about it")
    assert said(x) == [f"SMALL FORM: {SMALL}, 16 bytes, sha256 {'b' * 64}. None of 5,496,955,745 numbers is different"]
    assert said({"none": "why"}) == ["NO SMALL FORM: why. Nothing else is missing"]
    assert "is one-tree-300.bps's" in said({**x, "of_sha256": "c" * 64})[0]
    bucket.clear()
    assert said(x) == [f"NO SMALL FORM: {SMALL} was made, but it isn't in the bucket. Nothing else is missing"]

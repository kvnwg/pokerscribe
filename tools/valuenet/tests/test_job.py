"""Stage 1 as a tools/cloud job (``tools/valuenet/job.py``) with the engine replaced by
``fake_search.py`` (the engine's commands are tested in Rust, and the dry run and
``docs/research/runs/phase9/stage1_rehearsal.py`` run the real ones): the trainer contract, one
folder for everything, the progress lines, SIGTERM in the data job and in training, the
refusals, the settings example, and a run under the real supervisor that moves machine twice,
with a local folder as the bucket."""
from __future__ import annotations

import fnmatch
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytest.importorskip("torch")

from tools.cloud import control, settings  # noqa: E402
from tools.cloud import supervisor as sup  # noqa: E402
from tools.cloud.local_test import run_config, wait_for  # noqa: E402
from tools.valuenet import job, stage1  # noqa: E402
from tools.valuenet.tests import fake_search  # noqa: E402
from tools.valuenet.tests.test_gate import gate, read_gate, small_plan  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
FOLDER = REPO / "docs" / "research" / "runs" / "phase9"
EXAMPLE = FOLDER / "cloud-stage1.env.example"
# What gate.py reads (and Kevin downloads), and what the data job leaves for the later steps.
RESULTS = ["t.json", "f-train.json", "t-test.json", "noise.json", "o1.jsonl", "o1.json",
           "stage1.json", "stage1.md"]
DATA_FILES = ["data.json", "manifest.json", "pool-train.pbs", "pbs-train.pbs", "pbs.json",
              "random-train-5261-000.pbs", "harvest-train-5211-000.pbs",
              "harvest-train-5211-000.json", "shard-00000.vex", "shard-00000.json",
              "tables-test.tab", "noise-00000.vex", "noise-00000.json"]


def engine(tmp: Path) -> Path:
    """The stand-in as an executable file, as ``PSCLOUD_ENGINE_BIN`` is."""
    path = tmp / "engine-bin"
    path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{fake_search.__file__}" "$@"\n')
    path.chmod(0o755)
    return path


def env(tmp: Path, **more) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith("FAKE_SEARCH_")}
    e.update(PYTHONPATH=str(REPO), FAKE_SEARCH_CALLS=str(tmp / "calls.jsonl"),
             FAKE_SEARCH_READY=str(tmp / "ready"), **more)
    return e


def calls(tmp: Path) -> list[dict]:
    path = tmp / "calls.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def start_job(tmp: Path, plan: Path, folder: Path, **more) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, "-m", "tools.valuenet.job", "--config", str(plan),
                             "--checkpoint-dir", str(folder), "--threads", "1",
                             "--engine", str(engine(tmp))], cwd=str(tmp), env=env(tmp, **more),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def lines(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def example_settings(tmp: Path) -> settings.Settings:
    """The example with made-up names and local stand-ins for TRAINER_FILES."""
    tmp.mkdir(parents=True, exist_ok=True)
    strategy = tmp / "strategy-512000000.bps"
    strategy.write_bytes(b"b")
    tables = tmp / "k200"
    tables.mkdir(exist_ok=True)
    (tables / "river.abs").write_bytes(b"r")
    filled = (EXAMPLE.read_text().replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("SERVICE_ACCOUNT=\n",
                       "SERVICE_ACCOUNT=pscloud-trainer@test-project.iam.gserviceaccount.com\n")
              .replace("TRAINER_FILES=~/phase6/run1/strategy-512000000.bps,~/abstraction/k200",
                       f"TRAINER_FILES={strategy},{tables}")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={REPO}/docs/"))
    path = tmp / "cloud.env"
    path.write_text(filled)
    return settings.load(str(path), environ={})


def uploaded(name: str, s: settings.Settings) -> bool:
    return any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns) \
        and not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN)


# --- the job on its own -------------------------------------------------------------------------

def test_the_job_runs_stage1_in_one_folder(tmp_path):
    plan = small_plan(tmp_path)
    folder = tmp_path / "d"
    p = start_job(tmp_path, plan, folder)
    out, err = p.communicate(timeout=600)
    assert p.returncode == 0, err[-3000:] + out[-3000:]
    said = lines(out)
    progress = [x for x in said if sup.parse_progress(json.dumps(x))]
    assert [x["iterations"] for x in progress] == list(range(len(stage1.STEPS) + 1))
    assert {x["target_iterations"] for x in progress} == {len(stage1.STEPS)}
    assert [x["step"] for x in progress[:-1]] == stage1.STEPS
    assert said[-1]["done"].endswith("stage1.json") and said[-1]["next"]["o1"] == "passes"
    # Training's epochs reach the log as they come (F's hours of training are not silent).
    epochs = [x["valuenet"] for x in said if isinstance(x.get("valuenet"), dict) and "epoch" in x["valuenet"]]
    assert epochs and all("validation_loss" in e for e in epochs)
    # Every result, the data job's files among them, at the top of the folder for the
    # supervisor; the arrays and O1's scratch in folders of their own; no half file.
    s = example_settings(tmp_path / "s")
    names = sorted(x.name for x in folder.iterdir() if x.is_file())
    for name in RESULTS + DATA_FILES:
        assert name in names and uploaded(name, s), name
    for net in ("t-S", "t-M", "f-S", "f-M"):
        assert uploaded(f"{net}.psvnet", s) and uploaded(f"{net}.psvnet.json", s)
    assert [n for n in names if not uploaded(n, s)] == ["valuedata.ckpt"]
    assert fnmatch.fnmatch("valuedata.ckpt", s.CHECKPOINT_PATTERN)
    assert sorted(x.name for x in folder.iterdir() if x.is_dir()) == ["arrays", "o1"]
    assert not [n for n in names if n.endswith(".part") or n.startswith(".")]
    assert read_gate(folder, plan)["differences"] == []
    # Again: nothing is done again, not even the data job.
    first = len(calls(tmp_path))
    p = start_job(tmp_path, plan, folder)
    out, err = p.communicate(timeout=600)
    assert p.returncode == 0, err[-3000:]
    assert calls(tmp_path)[first:] == []


@pytest.mark.alone  # it measures time (pytest.ini)
def test_sigterm_in_the_data_job_saves_its_unit_and_the_restart_goes_on(tmp_path):
    plan = small_plan(tmp_path)
    folder = tmp_path / "d"
    p = start_job(tmp_path, plan, folder, FAKE_SEARCH_HOLD="valuedata:shard-00001")
    wait_for(lambda: (tmp_path / "ready").exists() or p.poll() is not None, 120, "the data job")
    assert p.poll() is None, p.communicate()
    t0 = time.time()
    p.send_signal(signal.SIGTERM)               # the job only, as the supervisor sends it
    out, err = p.communicate(timeout=30)
    assert p.returncode == job.EXIT_STOPPED, err[-3000:]
    assert time.time() - t0 < 10
    said = lines(out)
    assert {"event": "saved on SIGTERM", "step": "shard-00001"} in [x.get("engine") for x in said]
    assert "stopped" in said[-1]
    assert (folder / "shard-00000.vex").exists() and not (folder / "shard-00001.vex").exists()
    assert not (folder / "manifest.json").exists() and not (folder / "arrays").exists()
    before = len(calls(tmp_path))
    p = start_job(tmp_path, plan, folder)
    out, err = p.communicate(timeout=600)
    assert p.returncode == 0, err[-3000:]
    units = [(c["unit"], c["kept"]) for c in calls(tmp_path)[before:] if "unit" in c]
    assert units == [("harvest", True), ("pbs", True), ("shard-00000", True),
                     ("shard-00001", False), ("tables", False), ("noise", False)]
    assert {"event": "resumed", "parts": []} in calls(tmp_path)[before:]
    assert read_gate(folder, plan)["differences"] == []


def test_more_sigterms_while_it_stops_change_nothing(tmp_path):
    # A stop comes as two SIGTERMs: the system's to every process, then the supervisor's. The
    # second once reached the job while Python was exiting, after it had put the default
    # action back, and ended it with -15 in place of 75.
    plan = small_plan(tmp_path)
    folder = tmp_path / "d"
    p = start_job(tmp_path, plan, folder, FAKE_SEARCH_HOLD="netvalues")
    wait_for(lambda: (tmp_path / "ready").exists() or p.poll() is not None, 300, "F's labels")
    sent = 0
    while p.poll() is None and sent < 2000:
        p.send_signal(signal.SIGTERM)
        sent += 1
        time.sleep(0.002)
    out, err = p.communicate(timeout=30)
    assert p.returncode == job.EXIT_STOPPED, (sent, err[-3000:])
    assert sent > 1
    assert lines(out)[-1]["stopped"].startswith("on SIGTERM: the step running is given up")


def test_sigterm_while_python_trains_stops_at_once_and_the_restart_trains_it_again(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", str(REPO))
    for k, v in env(tmp_path).items():
        if k.startswith("FAKE_SEARCH_"):
            monkeypatch.setenv(k, v)
    plan = small_plan(tmp_path)
    folder = tmp_path / "d"
    bin_ = engine(tmp_path)
    signalled = []

    def log(line):
        if '"step": "train"' in line and '"net": "t-M"' in line and not signalled:
            signalled.append(line)
            os.kill(os.getpid(), signal.SIGTERM)    # the handler raises here, in the main thread

    old = signal.signal(signal.SIGTERM, job.on_sigterm)
    try:
        assert job.run(plan, folder, bin_, 1, log=log) == job.EXIT_STOPPED
        assert signalled and job.CURRENT.stop_asked and not job.CURRENT.finished
        assert (folder / "t-S.psvnet").exists() and not (folder / "t-M.psvnet").exists()
        assert not list(folder.glob("*.part"))
        before = len(calls(tmp_path))
        assert job.run(plan, folder, bin_, 1, log=lambda line: None) == 0
    finally:
        signal.signal(signal.SIGTERM, old)
    # Only the arrays (kept on this disk) were not made again; T-M was trained now.
    assert [c["cmd"] for c in calls(tmp_path)[before:] if "cmd" in c] == ["netvalues", "o1"]
    assert read_gate(folder, plan)["differences"] == []
    # The same as a run that never stopped: training repeats on one machine.
    other = tmp_path / "other"
    assert job.run(plan, other, bin_, 1, log=lambda line: None) == 0
    a, b = json.loads((folder / "stage1.json").read_text()), json.loads((other / "stage1.json").read_text())
    for key in ("t", "f"):
        assert a[key]["chosen"] == b[key]["chosen"]
        for size, x in a[key]["sizes"].items():
            assert x["best_validation_loss"] == b[key]["sizes"][size]["best_validation_loss"], (key, size)


def test_refusals(tmp_path):
    plan = small_plan(tmp_path)
    folder = tmp_path / "d"
    p = subprocess.run([sys.executable, "-m", "tools.valuenet.job", "--config", str(plan),
                        "--checkpoint-dir", str(folder), "--engine", str(tmp_path / "none")],
                       cwd=str(tmp_path), env=env(tmp_path), capture_output=True, text=True, timeout=120)
    assert p.returncode == job.EXIT_REFUSED and "not an executable file" in p.stdout
    # Without --engine: PSCLOUD_ENGINE_BIN, as on the machine.
    p = subprocess.run([sys.executable, "-m", "tools.valuenet.job", "--config", str(plan),
                        "--checkpoint-dir", str(folder), "--resume"], cwd=str(tmp_path),
                       env=env(tmp_path, PSCLOUD_ENGINE_BIN=str(tmp_path / "missing")),
                       capture_output=True, text=True, timeout=120)
    assert p.returncode == job.EXIT_REFUSED and str(tmp_path / "missing") in p.stdout
    # A folder holding another plan's data job.
    folder.mkdir(exist_ok=True)
    other = json.loads(plan.read_text())["data"]
    other["leaf"]["seed"] = 8
    (folder / "data.json").write_text(json.dumps(other))
    p = start_job(tmp_path, plan, folder)
    out, err = p.communicate(timeout=120)
    assert p.returncode == job.EXIT_REFUSED and "another plan's data job" in out
    assert calls(tmp_path) == []


# --- the settings --------------------------------------------------------------------------------

def test_the_cloud_settings_example(tmp_path):
    """cloud-stage1.env.example: section 6's machine and run name, the approved $30, no names
    until Kevin fills them in, this job with its pinned wheels and only its package (no tests),
    the files phase9.json names, Phase 7's leaf parts (the same leaf settings), and every file
    the job keeps uploaded while the big ones made again on the machine are not."""
    text = EXAMPLE.read_text()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    for k in ("PROJECT", "BUCKET", "SERVICE_ACCOUNT"):
        assert values[k] == "", k
    assert "@" not in text and "\u2014" not in text
    assert values["RUN_NAME"] == "p9-data" and values["BUDGET_USD"] == "30"
    plan = json.loads((FOLDER / "phase9.json").read_text())
    assert float(values["BUDGET_USD"]) == plan["caps_usd"]["stage1"]
    s = example_settings(tmp_path)
    assert s.problems(for_launch=False) == []
    assert (s.MACHINE_TYPE, s.PROVISIONING) == ("c4a-highcpu-64", "SPOT")
    assert s.TRAINER_PYTHON_MODULE == "tools.valuenet.job" and s.python_packages() == ["tools/valuenet"]
    assert s.TRAINER_CARGO_BIN == "search" and s.trainer_args == ["--threads", "64"]
    pins, wrong = settings.pinned_requirements(str(REPO / "tools" / "valuenet" / "requirements-cloud.txt"))
    assert wrong == [] and {"torch", "numpy"} <= {n for n, _v, _h in pins}
    assert 1.48 < s.price_per_hour < 1.49                     # section 6: $1.48 an hour
    shipped = [name for name, _ in control.python_file_list(s)]
    assert "python/tools/valuenet/job.py" in shipped and "python/tools/valuenet/stage1.py" in shipped
    assert not [n for n in shipped if "/tests/" in n]
    rc = control.run_config(s)
    sup.check_run_config(dict(sup.DEFAULTS, **rc))
    assert rc["config"].endswith("/phase9.json")
    refs = settings.bundle_file_refs(str(FOLDER / "phase9.json"))
    assert sorted(refs) == sorted([settings.VM_FILES + "/strategy-512000000.bps",
                                   settings.VM_FILES + "/k200"])
    # Phase 7's parts fit: its plan built them with these leaf settings and the same files.
    p7 = json.loads((REPO / "docs" / "research" / "runs" / "phase7" / "phase7.json").read_text())
    assert p7["leaf"] == plan["data"]["leaf"]
    assert (p7["strategy"], p7["tables"]) == (plan["data"]["strategy"], plan["data"]["tables"])
    assert rc["reuse_artifacts"] == [{"run": "hu-phase7-512m", "pattern": "part-*.leafpart"}]
    # Uploaded: every result and the data job's files, by their real names; not uploaded: the
    # parts (reused), the table file, the leaf build's state, the checkpoint (as one).
    seeds = {h["set"]: h["seed"] for h in plan["data"]["harvest"]}
    real = RESULTS + ["data.json", "manifest.json", "pool-train.pbs", "pool-test.pbs",
                      "pbs-train.pbs", "pbs-test.pbs", "pbs.json", "random-train-5261-089.pbs",
                      f"harvest-train-{seeds['train']}-000.pbs", f"harvest-test-{seeds['test']}-003.json",
                      "shard-00081.vex", "shard-00081.json", "tables-test.tab", "noise-00000.vex",
                      "noise-00000.json", "t-M.psvnet", "t-M.psvnet.json", "t-M-first20000.psvnet",
                      "f-S.psvnet.json"]
    for name in real:
        assert uploaded(name, s), name
    for name in ("part-00033.leafpart", "strategy-512000000.bps.leaf", "leaf.state",
                 "valuedata.ckpt", "t-M.psvnet.part", ".shard-00001.vex.tmp"):
        assert not uploaded(name, s) or sup.is_temporary(name), name
    assert fnmatch.fnmatch("valuedata.ckpt", s.CHECKPOINT_PATTERN)


# --- under the supervisor ------------------------------------------------------------------------

def test_the_run_moves_machine_twice_under_the_supervisor(tmp_path):
    """The real supervisor, the example's patterns, checkpoint and reused parts, a local folder
    as the bucket and the same folder path on each machine (emptied between them):

    1. machine 1 is stopped (SIGTERM to every process) in the data job's solves;
    2. machine 2 gets the checkpoint, the data job's files and the parts back, the data job goes
       on from its unit, T is trained, and the machine is stopped during F's labels;
    3. machine 3 gets everything back, runs no data job, trains no T, makes the arrays again,
       trains F and finishes. The bucket holds every result and gate.py agrees with them."""
    s = example_settings(tmp_path / "s")
    rc = control.run_config(s)
    plan = small_plan(tmp_path)
    store_dir = tmp_path / "bucket" / "runs" / "p9-data"
    store = sup.LocalStore(str(store_dir))
    parts = sup.LocalStore(str(tmp_path / "bucket" / "runs" / "hu-phase7-512m"))
    for k in range(2):
        parts.put_bytes(f"{sup.ARTIFACTS}part-{k:05d}.leafpart", b"part %d" % k)
    disk = tmp_path / "disk"
    over = dict(trainer=[sys.executable, "-m", "tools.valuenet.job", "--engine", str(engine(tmp_path))],
                trainer_args=["--threads", "1"], checkpoint_dir=str(disk),
                artifact_patterns=rc["artifact_patterns"], checkpoint_pattern=rc["checkpoint_pattern"],
                reuse_artifacts=rc["reuse_artifacts"], keep_checkpoints=rc["keep_checkpoints"],
                stop_grace_seconds=60.0, final_upload_seconds=60.0)

    def in_bucket():
        return sorted(n[len(sup.ARTIFACTS):] for n, _ in store.list(sup.ARTIFACTS))

    def machine(name: str, **more) -> subprocess.Popen:
        shutil.rmtree(disk, ignore_errors=True)               # a new machine's empty disk
        (tmp_path / "ready").unlink(missing_ok=True)
        log = open(tmp_path / f"{name}.out", "ab")
        return subprocess.Popen([sys.executable, sup.__file__, "--run-config",
                                 run_config(str(tmp_path), name, str(store_dir), str(plan), **over)],
                                stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                                env=env(tmp_path, **more), cwd=str(tmp_path))

    def stop_machine(p: subprocess.Popen):
        os.killpg(p.pid, signal.SIGTERM)                      # as when Google stops it
        assert p.wait(timeout=120) == 0
        status = sup.read_json(store, sup.STATUS)
        assert status["stop_reason"] == "shutdown" and status["trainer"]["exit_code"] == 75
        assert sup.read_json(store, sup.STATE) is None        # the run goes on

    def guarded(p, f):
        try:
            return f()
        except BaseException:
            os.killpg(p.pid, signal.SIGKILL)
            raise

    # 1. Stopped in the solves, once the first shard is in the bucket.
    p = machine("machine-1", FAKE_SEARCH_HOLD="valuedata:shard-00001")
    guarded(p, lambda: wait_for(lambda: "shard-00000.vex" in in_bucket() and (tmp_path / "ready").exists(),
                                300, "the first shard in the bucket", poll=0.1))
    stop_machine(p)
    assert sup.remote_checkpoints(store), "the data job's checkpoint is in the bucket"
    assert not [n for n in in_bucket() if n.endswith(".leafpart")], "the reused parts are not uploaded"
    n1 = len(calls(tmp_path))

    # 2. The data job goes on; T is trained; stopped in F's labels, once T is in the bucket.
    p = machine("machine-2", FAKE_SEARCH_HOLD="netvalues")
    t_files = ["t-S.psvnet", "t-S.psvnet.json", "t-M.psvnet", "t-M.psvnet.json", "t-test.json", "noise.json"]
    guarded(p, lambda: wait_for(lambda: (tmp_path / "ready").exists()
                                and all(f in in_bucket() for f in t_files), 600, "T in the bucket", poll=0.1))
    stop_machine(p)
    second = calls(tmp_path)[n1:]
    assert {"event": "resumed", "parts": ["part-00000.leafpart", "part-00001.leafpart"]} in second
    assert [(c["unit"], c["kept"]) for c in second if "unit" in c] == [
        ("harvest", True), ("pbs", True), ("shard-00000", True), ("shard-00001", False),
        ("tables", False), ("noise", False)]
    t_bytes = {f: open(store.url(sup.ARTIFACTS + f), "rb").read() for f in t_files}
    n2 = len(calls(tmp_path))

    # 3. Everything back; the rest is run; the run is done.
    p = machine("machine-3")
    guarded(p, lambda: p.wait(timeout=600))
    assert p.returncode == 0
    state = sup.read_json(store, sup.STATE)
    assert state and state["state"] == "done", state
    third = calls(tmp_path)[n2:]
    assert [c["cmd"] for c in third if "cmd" in c] == ["netdata", "netvalues", "o1"]
    names = in_bucket()
    for name in RESULTS + DATA_FILES + ["f-S.psvnet", "f-M.psvnet", "f-M.psvnet.json"]:
        assert name in names, name
    assert not [n for n in names if n.endswith((".leafpart", ".leaf", ".npy", ".part"))]
    for f, data in t_bytes.items():
        assert open(store.url(sup.ARTIFACTS + f), "rb").read() == data, f"{f} was made again"
    assert len(store.list(sup.SESSIONS)) == 3
    # What Kevin downloads is what gate.py reads.
    got = tmp_path / "downloaded"
    got.mkdir()
    for name in names:
        shutil.copyfile(store.url(sup.ARTIFACTS + name), got / name)
    r = read_gate(got, plan)
    assert r["differences"] == [], r["differences"]
    assert r["next"] == "Stage 2"
    assert gate.sha256_file(got / "stage1.json") == gate.sha256_file(disk / "stage1.json")

"""The supervisor with the fake trainer, a local folder as the bucket: crashes, the budget cap,
stop requests, the Spot preemption notice, which checkpoint a start resumes from, and uploads
that are never torn. Also the fake trainer's own contract."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest

from tools.cloud import fake_trainer, local_test
from tools.cloud import supervisor as sup
from tools.cloud.supervisor import (LocalStore, STATE, STATUS, STOP_MARKER, read_json,
                                    remote_checkpoints, write_json)

FAKE = local_test.FAKE


def fake_config(tmp_path, **over):
    cfg = {"iterations": 300, "iteration_seconds": 0.01, "checkpoint_seconds": 0.2,
           "checkpoint_bytes": 8192}
    cfg.update(over)
    path = tmp_path / f"fake-{len(list(tmp_path.glob('fake-*.json')))}.json"
    path.write_text(json.dumps(cfg))
    return str(path)


def make_run(tmp_path, machine="m1", fake=None, **over):
    store_dir = str(tmp_path / "bucket" / "runs" / "r")
    fake = fake or fake_config(tmp_path)
    run_json = local_test.run_config(str(tmp_path), machine, store_dir, fake, **over)
    return run_json, LocalStore(store_dir), tmp_path / machine


def run_supervisor(run_json, timeout=90):
    p = subprocess.run([sys.executable, local_test.SUPERVISOR, "--run-config", run_json],
                       capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stderr


def events(mdir):
    return local_test.trainer_events(str(mdir))


def ckpt_iteration(path):
    with open(path, "rb") as f:
        return fake_trainer.decode(f.read())["iteration"]


# --- the fake trainer ----------------------------------------------------------------------------

def test_fake_trainer_contract(tmp_path):
    cfg = fake_config(tmp_path, iterations=40, iteration_seconds=0.001)
    ck = tmp_path / "ck"

    def run(*extra):
        return subprocess.run([sys.executable, FAKE, "--config", cfg, "--checkpoint-dir",
                               str(ck), *extra], capture_output=True, text=True, timeout=60)

    assert run("--resume").returncode == 2                     # nothing to resume
    p = run()
    assert p.returncode == 0
    done = json.loads(p.stdout.strip().splitlines()[-1])
    assert done["digest"] == fake_trainer.expected_digest(40)
    assert run().returncode == 2                               # a checkpoint, no --resume
    assert run("--resume").returncode == 0                     # already done
    (ck / "fake.ckpt").write_bytes(b"PSFAKE1\n{}\nbad\n")
    assert run("--resume").returncode == 2                     # damaged
    with pytest.raises(ValueError):
        fake_trainer.decode(b"nope")


def test_fake_trainer_saves_on_sigterm(tmp_path):
    cfg = fake_config(tmp_path, iterations=100000, checkpoint_seconds=1000)
    ck = tmp_path / "ck"
    p = subprocess.Popen([sys.executable, FAKE, "--config", cfg, "--checkpoint-dir", str(ck)],
                         stdout=subprocess.PIPE, text=True)
    time.sleep(0.5)
    p.terminate()
    out, _ = p.communicate(timeout=30)
    assert p.returncode == 75
    saved = [json.loads(x) for x in out.splitlines() if "saved on SIGTERM" in x]
    assert saved and ckpt_iteration(ck / "fake.ckpt") == saved[0]["iterations"] > 0


def test_fake_trainer_holds_until_sigterm(tmp_path):
    # While the hold file exists the trainer waits at hold_at, with a checkpoint saved there,
    # until SIGTERM. Resumed from there, or started without the file, it never holds.
    hold = tmp_path / "hold"
    hold.write_text("")
    cfg = fake_config(tmp_path, iterations=40, iteration_seconds=0.001, checkpoint_seconds=1000,
                      hold_at=20, hold_file=str(hold))
    ck = tmp_path / "ck"
    p = subprocess.Popen([sys.executable, FAKE, "--config", cfg, "--checkpoint-dir", str(ck)],
                         stdout=subprocess.PIPE, text=True)
    holding = None
    for line in p.stdout:
        if '"holding"' in line:
            holding = json.loads(line)
            break
    assert holding and holding["iterations"] == 20
    assert ckpt_iteration(ck / "fake.ckpt") == 20
    time.sleep(0.3)
    assert p.poll() is None                                    # still waiting
    p.terminate()
    out, _ = p.communicate(timeout=30)
    assert p.returncode == 75
    saved = [json.loads(x) for x in out.splitlines() if "saved on SIGTERM" in x]
    assert [s["iterations"] for s in saved] == [20] and ckpt_iteration(ck / "fake.ckpt") == 20

    def run(ckdir, *extra):
        return subprocess.run([sys.executable, FAKE, "--config", cfg, "--checkpoint-dir",
                               str(ckdir), *extra], capture_output=True, text=True, timeout=60)

    r = run(ck, "--resume")                                    # the file is still there
    assert r.returncode == 0 and '"holding"' not in r.stdout
    assert json.loads(r.stdout.strip().splitlines()[-1])["digest"] == \
        fake_trainer.expected_digest(40)
    hold.unlink()
    r = run(tmp_path / "ck2")                                  # fresh, no file: no hold
    assert r.returncode == 0 and '"holding"' not in r.stdout


# --- crashes -------------------------------------------------------------------------------------

def test_crash_is_restarted_with_resume(tmp_path):
    fake = fake_config(tmp_path, crash_at=100, checkpoint_seconds=0.1)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "done"
    ev = events(mdir)
    assert [e["event"] for e in ev if e.get("event") in ("started", "resumed", "done")] == \
        ["started", "resumed", "done"]
    st = read_json(store, STATUS)
    assert st["trainer"]["crashes"] == 1 and st["trainer"]["runs"] == 2
    assert [e for e in ev if e.get("event") == "done"][0]["digest"] == \
        fake_trainer.expected_digest(300)


def test_repeated_crashes_end_the_run(tmp_path):
    fake = fake_config(tmp_path, crash_at=0)                   # before any checkpoint
    run_json, store, mdir = make_run(tmp_path, fake=fake, max_trainer_crashes=2)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    state = read_json(store, STATE)
    assert state["state"] == "failed" and "crashed 3 times" in state["detail"]
    assert (mdir / "powered-off").exists()
    assert read_json(store, STATUS)["trainer"]["runs"] == 3


def test_a_missing_trainer_counts_as_a_crash(tmp_path):
    run_json, store, mdir = make_run(tmp_path, trainer=[str(tmp_path / "no-such-trainer")],
                                  max_trainer_crashes=0)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "failed"


# --- the budget ----------------------------------------------------------------------------------

def test_budget_cap_stops_the_trainer(tmp_path):
    # $10 a second, $25 cap, no margin: the cap is reached after about 2.5 seconds.
    fake = fake_config(tmp_path, iterations=10**6)
    run_json, store, mdir = make_run(tmp_path, fake=fake, machine_per_hour=36000.0, ip_per_hour=0,
                                  disk_per_hour=0, budget_usd=25.0, budget_margin_seconds=0)
    t0 = time.time()
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert time.time() - t0 < 30
    state = read_json(store, STATE)
    assert state["state"] == "budget", state
    saved = [e for e in events(mdir) if e.get("event") == "saved on SIGTERM"]
    assert saved, "the trainer was not asked to save"
    newest = remote_checkpoints(store)[-1]
    assert ckpt_iteration(store.url(newest.object)) == saved[-1]["iterations"]
    assert (mdir / "powered-off").exists()
    cost = read_json(store, STATUS)["cost"]
    assert cost["total_usd"] >= 25.0 and cost["budget_usd"] == 25.0


def test_budget_spent_before_the_trainer_starts(tmp_path):
    run_json, store, mdir = make_run(tmp_path, budget_usd=5.0)
    write_json(store, "sessions/old.json", {"session": "old", "started_at": 0.0,
                                            "last_seen_at": 3 * 3600.0, "machine_per_hour": 2.0})
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "budget"
    assert events(mdir) == []                                  # never started
    assert (mdir / "powered-off").exists()


def test_the_trainer_hears_when_the_cap_would_stop_it(tmp_path):
    # $3.6 an hour with everything, $1.80 spent by an earlier machine (half an hour, its last minute without a report), a cap of $5.40: an hour is left, less the margin of 10 minutes.
    trainer = tmp_path / "says.py"
    trainer.write_text("import json, os, time; print(json.dumps({'iterations': 1, 'left': float(os.environ['PSCLOUD_STOP_AT']) - time.time()}), flush=True)")
    run_json, store, mdir = make_run(tmp_path, trainer=[sys.executable, str(trainer)], machine_per_hour=3.0, ip_per_hour=0.6, disk_per_hour=0,
                                     budget_usd=5.4, budget_margin_seconds=600)
    write_json(store, "sessions/old.json", {"session": "old", "started_at": 0.0, "last_seen_at": 1740.0, "machine_per_hour": 3.0, "ip_per_hour": 0.6})
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert abs([e["left"] for e in events(mdir) if "left" in e][0] - 3000) < 15


# --- stop requests -------------------------------------------------------------------------------

def test_stop_marker_during_the_run(tmp_path):
    fake = fake_config(tmp_path, iterations=10**6)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    p = local_test.start_supervisor(run_json, str(tmp_path / "out"))
    local_test.wait_for(lambda: (read_json(store, STATUS) or {}).get("progress", {})
                        .get("iterations"), 30, "progress")
    write_json(store, STOP_MARKER, {"requested_at": time.time()})
    assert p.wait(timeout=60) == 0
    assert read_json(store, STATE)["state"] == "stopped"
    saved = [e for e in events(mdir) if e.get("event") == "saved on SIGTERM"]
    assert saved and ckpt_iteration(store.url(remote_checkpoints(store)[-1].object)) == \
        saved[-1]["iterations"]
    assert (mdir / "powered-off").exists()


def test_stop_marker_at_start(tmp_path):
    run_json, store, mdir = make_run(tmp_path)
    write_json(store, STOP_MARKER, {"requested_at": 1.0})
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "stopped" and events(mdir) == []


# --- Spot preemption with notice -----------------------------------------------------------------

class FakeMetadata:
    """The metadata server: says "preempted" once ``after`` seconds have passed."""

    def __init__(self, after: float):
        self.t0 = time.time()
        self.after = after

    def attributes(self):
        return {"pscloud-budget-usd": "55", "pscloud-machine-per-hour": "1.5"}

    def instance_info(self):
        return {"instance": "ps-hu-test", "zone": "us-central1-a", "machine_type": "c4a-highmem-64"}

    def preempted(self):
        return time.time() - self.t0 > self.after


def test_preemption_notice_saves_uploads_and_powers_off(tmp_path):
    fake = fake_config(tmp_path, iterations=10**6)
    run_json, store, mdir = make_run(tmp_path, fake=fake, instance=None)
    cfg = sup.load_run_config(run_json)
    s = sup.Supervisor(cfg, metadata=FakeMetadata(after=1.5))
    assert s.cfg["budget_usd"] == 55.0 and s.cfg["machine_per_hour"] == 1.5
    assert s.cfg["instance"] == "ps-hu-test"
    assert s.run(install_signals=False) == 0
    assert s.stop_reason == "preempted"
    assert read_json(store, STATE) is None                     # not a final state
    st = read_json(store, STATUS)
    assert st["stop_reason"] == "preempted" and st["instance"] == "ps-hu-test"
    saved = [e for e in events(mdir) if e.get("event") == "saved on SIGTERM"]
    assert saved and ckpt_iteration(store.url(remote_checkpoints(store)[-1].object)) == \
        saved[-1]["iterations"]
    assert (mdir / "powered-off").exists()


def test_sigterm_mid_run_is_not_a_final_state(tmp_path):
    fake = fake_config(tmp_path, iterations=10**6)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    cfg = sup.load_run_config(run_json)
    s = sup.Supervisor(cfg)
    threading.Timer(1.5, lambda: s.request_stop("shutdown")).start()
    assert s.run(install_signals=False) == 0
    assert read_json(store, STATE) is None
    assert read_json(store, STATUS)["stop_reason"] == "shutdown"
    assert not (mdir / "powered-off").exists()                 # the system is going down anyway


# --- which checkpoint a start resumes from -------------------------------------------------------

def put_checkpoint(path, iteration, mtime):
    data = fake_trainer.encode(iteration, fake_trainer.expected_digest(iteration), 150, 1024)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    os.utime(path, (mtime, mtime))


def test_a_newer_checkpoint_on_the_disk_wins_and_is_uploaded(tmp_path):
    # The machine was stopped after its last save but before the upload finished.
    fake = fake_config(tmp_path, iterations=150)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    old = tmp_path / "old.ckpt"
    put_checkpoint(old, 40, time.time() - 3600)
    store.put_file(sup.checkpoint_object(1, time.time() - 3600, "fake.ckpt"), str(old))
    put_checkpoint(mdir / "checkpoints" / "fake.ckpt", 100, time.time() - 60)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    resumed = [e for e in events(mdir) if e.get("event") == "resumed"]
    assert resumed[0]["iterations"] == 100
    assert read_json(store, STATUS)["checkpoints"]["restored_from"] is None
    seqs = [c.seq for c in remote_checkpoints(store)]
    assert seqs[-1] > 1                                         # new uploads after the old one
    assert read_json(store, STATE)["state"] == "done"


def test_a_newer_checkpoint_in_the_bucket_is_downloaded(tmp_path):
    fake = fake_config(tmp_path, iterations=150)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    put_checkpoint(mdir / "checkpoints" / "fake.ckpt", 10, time.time() - 7200)
    newer = tmp_path / "newer.ckpt"
    t = time.time() - 600
    put_checkpoint(newer, 100, t)
    obj = sup.checkpoint_object(7, t, "fake.ckpt")
    store.put_file(obj, str(newer))
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert [e for e in events(mdir) if e.get("event") == "resumed"][0]["iterations"] == 100
    assert read_json(store, STATUS)["checkpoints"]["restored_from"] == obj
    assert remote_checkpoints(store)[-1].seq > 7               # numbering continues


def test_uploads_are_never_torn(tmp_path):
    # Saves every 50 ms, each taking 20 ms half-written: every uploaded object must be whole.
    fake = fake_config(tmp_path, iterations=200, checkpoint_seconds=0.05, save_seconds=0.02,
                       checkpoint_bytes=256 * 1024)
    run_json, store, mdir = make_run(tmp_path, fake=fake, keep_checkpoints=1000,
                                  settle_seconds=0.0)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    objs = remote_checkpoints(store)
    assert len(objs) >= 3
    for c in objs:
        ckpt_iteration(store.url(c.object))                      # raises if torn
    assert [c.seq for c in objs] == list(range(1, len(objs) + 1))


# --- artifacts: the trainer's other results ------------------------------------------------------

def test_artifacts_are_uploaded_kept_and_put_back_on_a_new_machine(tmp_path):
    # Machine 1 writes stage files and a stages log, then Google takes it. Machine 2 starts
    # with an empty disk: the supervisor puts the stage files back before the trainer starts,
    # so the trainer finds the stage before each new one, and every stage stays in the bucket.
    # Trainer 1 holds at iteration 150 until it is stopped, so the stop always comes halfway,
    # however fast the machine (without the hold a fast one could finish first).
    hold = tmp_path / "hold"
    hold.write_text("")
    fake = fake_config(tmp_path, iterations=400, stage_every=50, checkpoint_seconds=0.2,
                       hold_at=150, hold_file=str(hold))
    over = dict(artifact_patterns=["*.bps", "*.jsonl"], keep_checkpoints=2)
    run1, store, m1 = make_run(tmp_path, "m1", fake=fake, **over)
    cfg = sup.load_run_config(run1)
    s1 = sup.Supervisor(cfg)

    def halfway():
        names = [n for n, _ in store.list(sup.ARTIFACTS)]
        return sup.ARTIFACTS + "stage-150.bps" in names and remote_checkpoints(store)

    t = threading.Thread(target=lambda: s1.run(install_signals=False))
    t.start()
    local_test.wait_for(halfway, 60, "three stages in the bucket")
    s1.request_stop("shutdown")
    t.join(60)
    assert not t.is_alive()
    hold.unlink()                                                 # machine 2 runs to the end
    assert read_json(store, STATE) is None
    saved = [e for e in events(m1) if e.get("event") == "saved on SIGTERM"]
    assert [e["iterations"] for e in saved] == [150]
    st1 = read_json(store, STATUS)["artifacts"]
    assert st1["uploads"] >= 4 and st1["upload_failures"] == 0

    run2, _, m2 = make_run(tmp_path, "m2", fake=fake, **over)
    rc, err = run_supervisor(run2)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "done"
    st2 = read_json(store, STATUS)["artifacts"]
    assert st2["restored"] >= 4                                   # stages and the log
    names = sorted(n[len(sup.ARTIFACTS):] for n, _ in store.list(sup.ARTIFACTS))
    assert names == sorted([f"stage-{i}.bps" for i in range(50, 401, 50)] + ["stages.jsonl"])
    assert len(remote_checkpoints(store)) == 2                    # checkpoints are still pruned
    # The log in the bucket is the whole log, both machines' lines, and after the resume each
    # stage found the one before on the disk.
    log = [json.loads(x) for x in (store.get_bytes(sup.ARTIFACTS + "stages.jsonl") or b"")
           .decode().splitlines()]
    assert [x["iterations"] for x in log][-1] == 400
    assert all(x["previous_on_disk"] in (True, None) for x in log), log
    assert (m2 / "checkpoints" / "stages.jsonl").read_bytes() == \
        store.get_bytes(sup.ARTIFACTS + "stages.jsonl")


def test_artifacts_off_by_default_and_never_checkpoints(tmp_path):
    fake = fake_config(tmp_path, iterations=100, stage_every=50)
    run_json, store, mdir = make_run(tmp_path, fake=fake)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert store.list(sup.ARTIFACTS) == []
    assert (mdir / "checkpoints" / "stage-100.bps").exists()
    local = sup.local_artifacts(str(mdir / "checkpoints"), ["*"], "*.ckpt")
    assert "fake.ckpt" not in [n for n, _ in local]


def test_reused_artifacts_come_from_the_other_run_and_are_never_uploaded(tmp_path):
    # Another run of the bucket built the parts: they are put on this run's empty disk before
    # the trainer starts, a part already on the disk is left alone, and none of them goes to
    # this run's artifacts/ (they match its patterns, but they are counted as uploaded).
    other = tmp_path / "bucket" / "runs" / "hu-other" / "artifacts"
    other.mkdir(parents=True)
    (other / "part-00001.leafpart").write_bytes(b"a" * 300)
    (other / "part-00002.leafpart").write_bytes(b"b" * 200)
    (other / "notes.json").write_text("{}")
    (other / ".part-00003.leafpart.tmp").write_bytes(b"x")
    fake = fake_config(tmp_path, iterations=60, stage_every=30)
    over = dict(artifact_patterns=["*.bps", "*.leafpart"],
                reuse_artifacts=[{"run": "hu-other", "pattern": "part-*.leafpart"}])
    run_json, store, mdir = make_run(tmp_path, fake=fake, **over)
    (mdir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (mdir / "checkpoints" / "part-00002.leafpart").write_bytes(b"b" * 200)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    ck = mdir / "checkpoints"
    assert (ck / "part-00001.leafpart").read_bytes() == b"a" * 300
    assert (ck / "part-00002.leafpart").read_bytes() == b"b" * 200
    assert not (ck / "notes.json").exists() and not list(ck.glob(".*download"))
    assert read_json(store, STATUS)["artifacts"]["reused"] == 1
    names = sorted(n[len(sup.ARTIFACTS):] for n, _ in store.list(sup.ARTIFACTS))
    assert names == ["stage-30.bps", "stage-60.bps"]
    assert "reusing part-00001.leafpart (300 bytes) from run hu-other" in err


def test_reuse_from_a_run_without_the_files_is_logged(tmp_path):
    fake = fake_config(tmp_path, iterations=20)
    run_json, store, mdir = make_run(
        tmp_path, fake=fake, reuse_artifacts=[{"run": "hu-none", "pattern": "*.leafpart"}])
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert "reuse: run hu-none has no artifacts matching *.leafpart" in err
    assert not (tmp_path / "bucket" / "runs" / "hu-none").exists()


def test_small_artifacts_go_up_together_and_big_ones_alone(tmp_path, monkeypatch):
    # A job that writes thousands of small results (s1b-r0s-*: four files a shard) must not
    # pay seconds of gcloud a file: the small ones go up in batches, each version pinned in a
    # staging folder first; a big one still goes alone; a file with a secret is refused, logged
    # as before and not tried again; a failed batch counts nothing and is sent again whole.
    monkeypatch.setattr(sup, "ARTIFACT_BATCH", 40)
    monkeypatch.setattr(sup, "SMALL_ARTIFACT_BYTES", 4096)
    run_json, store, mdir = make_run(tmp_path, artifact_patterns=["s1b-*"])
    s = sup.Supervisor(sup.load_run_config(run_json))
    ck = mdir / "checkpoints"
    names = [f"s1b-r0s-t-mixed-{k:03d}.json" for k in range(100)]
    for k, n in enumerate(names):
        (ck / n).write_text(json.dumps({"shard": k}))
    (ck / "s1b-r0s-big.bin").write_bytes(b"x" * 5000)
    (ck / "s1b-r0s-leak.json").write_text('{"key": "the-secret-value"}')
    s.store.secrets.append(b"the-secret-value")
    calls = []
    put_files = s.store.inner.put_files

    def counted(prefix, paths):
        calls.append(len(paths))
        if len(calls) == 1:
            raise sup.StoreError("the network went away")
        return put_files(prefix, paths)

    monkeypatch.setattr(s.store.inner, "put_files", counted)
    rounds = 0
    while s.pending_artifacts(settle=False):
        s.upload_artifacts(s.pending_artifacts(settle=False))
        rounds += 1
        assert rounds < 20
    got = dict(store.list(sup.ARTIFACTS))
    assert sorted(got) == sorted(sup.ARTIFACTS + n for n in names + ["s1b-r0s-big.bin"])
    assert got[sup.ARTIFACTS + "s1b-r0s-big.bin"] == 5000
    # 101 small files in batches of at most 40, the first failing once and sent again whole;
    # the last batch's 21 reach the bucket as 20 (the secret's file is held back).
    assert calls == [40, 40, 40, 20]
    art = s.art
    assert art["uploads"] == 101 and art["upload_failures"] == 2
    assert art["in_bucket"] == 101
    log = open(s.sup_log_path).read()
    assert "upload of 40 artifacts failed: the network went away" in log
    assert ("upload of artifact s1b-r0s-leak.json failed: refused to upload "
            "artifacts/s1b-r0s-leak.json: it holds a secret (TRAINER_SECRETS)") in log
    for n in names:
        assert f"uploaded artifacts/{n} (" in log
    # Nothing is left in the staging folder, and a rewritten file goes up again.
    assert os.listdir(s.staging) == []
    (ck / names[0]).write_text(json.dumps({"shard": 0, "again": True}))
    os.utime(ck / names[0], (time.time() + 5, time.time() + 5))
    assert [n for n, _ in s.pending_artifacts(settle=False)] == [names[0]]
    assert s.upload_artifacts(s.pending_artifacts(settle=False))
    assert json.loads(store.get_bytes(sup.ARTIFACTS + names[0]))["again"] is True


def test_the_bucket_takes_many_files_in_one_gcloud_call(tmp_path):
    # GcsStore.put_files: one `gcloud storage cp` for all of them (gcloud's workers held to one
    # process), one listing that checks each size, and an error if a file can't be sent.
    from tools.cloud.tests.helpers import FAKE_GCLOUD
    root = tmp_path / "gcs"
    root.mkdir()
    os.environ["FAKE_GCS_ROOT"] = str(root)
    try:
        store = sup.GcsStore("gs://b/runs/r", gcloud=[sys.executable, FAKE_GCLOUD])
        src = tmp_path / "src"
        src.mkdir()
        paths = []
        for k in range(5):
            p = src / f"s1b-r0s-b-nits-{k:02d}.json"
            p.write_bytes(b"y" * (10 + k))
            paths.append(str(p))
        listing = dict(store.put_files(sup.ARTIFACTS, paths))
        assert listing == {f"artifacts/s1b-r0s-b-nits-{k:02d}.json": 10 + k for k in range(5)}
        cps = [c for c in (root / "calls.log").read_text().splitlines()
               if c.startswith("storage cp")]
        assert cps == ["storage cp " + " ".join(paths) + " gs://b/runs/r/artifacts/"]
        # One file by itself goes into the folder in the same way.
        (src / "s1b-r0s-one.json").write_bytes(b"z")
        assert dict(store.put_files(sup.ARTIFACTS, [str(src / "s1b-r0s-one.json")])) == {**listing, "artifacts/s1b-r0s-one.json": 1}
        # A size the listing doesn't confirm is an error too (the caller sends them all again).
        real_list = store.list
        store.list = lambda prefix: [(n, s + 1 if n.endswith("-03.json") else s)
                                     for n, s in real_list(prefix)]
        with pytest.raises(sup.StoreError, match=r"1 not right: artifacts/s1b-r0s-b-nits-03"):
            store.put_files(sup.ARTIFACTS, paths)
        store.list = real_list
        (src / "a-folder").mkdir()                    # gcloud can't send it: cp fails
        with pytest.raises(sup.StoreError, match="upload of 2 files to artifacts/"):
            store.put_files(sup.ARTIFACTS, [paths[0], str(src / "a-folder")])
        # And back down: one cp for them all, each under its own name.
        down = tmp_path / "down"
        down.mkdir()
        store.get_files([f"artifacts/s1b-r0s-b-nits-{k:02d}.json" for k in range(5)], str(down))
        assert sorted(os.listdir(down)) == [f"s1b-r0s-b-nits-{k:02d}.json" for k in range(5)]
        assert (down / "s1b-r0s-b-nits-04.json").read_bytes() == b"y" * 14
        cps = [c for c in (root / "calls.log").read_text().splitlines()
               if c.startswith("storage cp gs://")]
        assert len(cps) == 1 and cps[0].endswith(f" {down}/")
        with pytest.raises(sup.StoreError, match="download of 2 objects"):
            store.get_files(["artifacts/s1b-r0s-b-nits-00.json", "artifacts/none.json"],
                            str(down))
    finally:
        del os.environ["FAKE_GCS_ROOT"]


# --- the upload order and each version once: the judged build run (12 Dec 2026) ----------------
# On the machine the job built its 117.8 GB leaf table and linked it into the checkpoint folder;
# the uploader started sending it, the job wrote its last small results and exited 0. The
# uploader was still sending the table when the final flush began: the flush listed the table
# as pending, waited for the lock and sent it again, and the small results waited behind both
# copies until Google stopped the machine at the cap. KeptRun replays that on the real
# supervisor and the fake gcloud, the table's upload held in flight as long as the test likes.

KEEPER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keeper_trainer.py")
LEAF_BYTES = sup.SMALL_ARTIFACT_BYTES + 2 * 1024 * 1024       # both tables are big ones
PFLEAF_BYTES = sup.SMALL_ARTIFACT_BYTES + 1024 * 1024
SMALL_RESULTS = ("s1b-r0s-job.json", "s1b-r0s-leaf.json", "s1b-r0s-pfleaf.json",
                 "s1b-r0s-summary.json")


class KeptRun:
    def __init__(self, tmp_path):
        from tools.cloud.tests.helpers import FAKE_GCLOUD
        self.root = tmp_path / "gcs"
        self.root.mkdir()
        self.go = tmp_path / "go"
        self.release = tmp_path / "release"
        cfg = tmp_path / "keeper.json"
        cfg.write_text(json.dumps({"leaf_bytes": LEAF_BYTES, "pfleaf_bytes": PFLEAF_BYTES,
                                   "go_file": str(self.go)}))
        self.base = "gs://b/runs/r"
        run_json = local_test.run_config(
            str(tmp_path), "m1", self.base, str(cfg), trainer=[sys.executable, KEEPER],
            gcloud=[sys.executable, FAKE_GCLOUD], artifact_patterns=["s1b-r0s-*", "r0s-kept-*"],
            final_upload_seconds=1.0)
        self.mdir = tmp_path / "m1"
        self.bucket = self.root / "b" / "runs" / "r"
        env = dict(os.environ, FAKE_GCS_ROOT=str(self.root),
                   FAKE_GCS_HOLD=f"*r0s-kept-*.leaf.*={self.release}")
        self.out = open(tmp_path / "supervisor.out", "wb")
        self.proc = subprocess.Popen([sys.executable, local_test.SUPERVISOR, "--run-config",
                                      run_json], stdout=self.out, stderr=subprocess.STDOUT,
                                     env=env, start_new_session=True)

    def calls(self) -> list[str]:
        try:
            return (self.root / "calls.log").read_text().splitlines()
        except FileNotFoundError:
            return []

    def uploads(self, name: str) -> int:
        """`gcloud storage cp` calls that sent artifacts/<name> (alone or in a batch)."""
        url = f"{self.base}/{sup.ARTIFACTS}{name}"
        n = 0
        for c in self.calls():
            if not c.startswith("storage cp "):
                continue
            words = c.split()
            if words[-1] == url or (words[-1] == f"{self.base}/{sup.ARTIFACTS}"
                                    and any(os.path.basename(w) == name for w in words[2:-1])):
                n += 1
        return n

    def object(self, name: str):
        p = self.bucket / sup.ARTIFACTS.rstrip("/") / name
        return p.read_bytes() if p.is_file() else None

    def log(self) -> str:
        try:
            return (self.mdir / "logs" / "supervisor.log").read_text()
        except FileNotFoundError:
            return ""

    def status(self) -> dict:
        try:
            return json.loads((self.bucket / STATUS).read_text())
        except (FileNotFoundError, ValueError):
            return {}

    def table_in_flight(self):
        local_test.wait_for(lambda: self.uploads("r0s-kept-x.bps.leaf"), 60,
                            "the leaf table's upload")

    def close(self):
        self.release.write_text("")
        try:
            self.proc.wait(timeout=60)
        finally:
            try:
                os.killpg(self.proc.pid, 9)
            except OSError:
                pass
            self.out.close()


def test_small_results_go_up_while_a_kept_table_is_in_flight(tmp_path):
    # The cap falls while the leaf table is still going up: by then every small result and
    # record is in the bucket, the final ones included. The stop at the cap (SIGTERM to the
    # whole control group, as systemd sends it when Google stops the machine) ends the run
    # without a final state: the table is on the disk, not in the bucket.
    run = KeptRun(tmp_path)
    try:
        run.table_in_flight()
        run.go.write_text("")
        ck = run.mdir / "checkpoints"

        def small_ones_up():
            # The trainer writes the last of them only now: a file that isn't there yet isn't up yet.
            return all((ck / n).is_file() and run.object(n) == (ck / n).read_bytes() for n in SMALL_RESULTS) \
                and "the trainer exited with code 0" in run.log()

        local_test.wait_for(small_ones_up, 30, "the small results, beside the table's upload")
        assert run.object("r0s-kept-x.bps.leaf") is None              # still in flight
        assert json.loads(run.object("s1b-r0s-leaf.json"))["final"] is True
        local_test.wait_for(lambda: ((run.status().get("artifacts") or {}).get("uploading")
                                     or {}).get("name") == "r0s-kept-x.bps.leaf", 10,
                            "the status naming the upload in flight")
        os.killpg(run.proc.pid, signal.SIGTERM)                       # Google's stop
        assert run.proc.wait(timeout=30) == 0
        assert read_json(LocalStore(str(run.bucket)), STATE) is None  # not done: not all up
        st = run.status()
        assert st["outcome"] is None and st["stop_reason"] == "shutdown"
        left = [x for x in run.log().splitlines() if "big artifact(s) not uploaded" in x]
        assert len(left) == 1 and "2 big artifact(s) not uploaded" in left[0]
        assert "r0s-kept-x.bps.leaf" in left[0] and "r0s-kept-x.bps.pfleaf" in left[0]
        assert run.uploads("r0s-kept-x.bps.leaf") == 1
        assert run.uploads("r0s-kept-x.bps.pfleaf") == 0              # behind the leaf
    finally:
        run.close()


def test_a_kept_table_in_flight_when_the_trainer_exits_goes_up_once(tmp_path):
    # The trainer exits while the leaf table is going up, and the final flush begins before
    # that upload ends (FINAL_UPLOAD_SECONDS is 600 s on the machine, the table took most of
    # an hour). The flush waits for it and then sends the rest, the pfleaf too, each once.
    run = KeptRun(tmp_path)
    try:
        run.table_in_flight()
        run.go.write_text("")
        local_test.wait_for(lambda: run.status().get("outcome") == "done", 30,
                            "the trainer's exit and the final flush")
        time.sleep(1.0)               # the flush has listed what is pending and is waiting
        run.release.write_text("")
        assert run.proc.wait(timeout=60) == 0
        assert read_json(LocalStore(str(run.bucket)), STATE)["state"] == "done"
        for name, size in (("r0s-kept-x.bps.leaf", LEAF_BYTES),
                           ("r0s-kept-x.bps.pfleaf", PFLEAF_BYTES)):
            assert run.uploads(name) == 1, (name, run.calls())
            assert (run.bucket / "artifacts" / name).stat().st_size == size
            assert run.log().count(f"uploaded artifacts/{name} (") == 1
        ck = run.mdir / "checkpoints"
        for name in SMALL_RESULTS:
            assert run.object(name) == (ck / name).read_bytes()
        assert os.listdir(run.mdir / ".pscloud-staging") == []
        assert read_json(LocalStore(str(run.bucket)), STATUS)["artifacts"]["uploading"] is None
    finally:
        run.close()


def test_a_new_machine_puts_the_artifacts_back_in_a_few_batched_calls(tmp_path, monkeypatch,
                                                                       capsys):
    # A sharded reading leaves thousands of small results, and a gcloud call costs a second or
    # more: a new machine puts them back RESTORE_BATCH at a time (at most RESTORE_BATCH_BYTES a
    # call), each batch in one get_files call, never one call an object (the review of Route
    # L's final run, 17 Dec 2026). Each file's size is checked against the listing before it is
    # moved into place, the disk's own version stays, restored files count as uploaded, and
    # the hidden folder the batches land in is gone after.
    monkeypatch.setattr(sup, "RESTORE_BATCH", 40)
    monkeypatch.setattr(sup, "RESTORE_BATCH_BYTES", 10_000)
    patterns = ["s1b-*", "bp2-leafpart-*"]
    run_json, store, mdir = make_run(tmp_path, artifact_patterns=patterns)
    small = {f"s1b-bp2-r-y-nits-{k:03d}.json": json.dumps({"shard": k}).encode()
             for k in range(100)}
    parts = {f"bp2-leafpart-{k:05d}.leafpart": bytes([k + 1]) * 4000 for k in range(5)}
    for n, data in {**small, **parts}.items():
        store.put_bytes(sup.ARTIFACTS + n, data)
    store.put_bytes(sup.ARTIFACTS + "other.txt", b"no pattern matches it")
    store.put_bytes(sup.ARTIFACTS + "sub/s1b-x.json", b"{}")
    s = sup.Supervisor(sup.load_run_config(run_json))
    ck = mdir / "checkpoints"
    (ck / "s1b-bp2-r-y-nits-000.json").write_bytes(b"newer")
    calls, direct, inside = [], [], []
    get_files, get_file = s.store.inner.get_files, s.store.inner.get_file

    def counted(names, folder, size=None):
        calls.append((len(names), size))
        inside.append(1)
        try:
            return get_files(names, folder, size=size)
        finally:
            inside.pop()

    def one(name, dest, size=None):
        if not inside:
            direct.append(name)
        return get_file(name, dest, size=size)

    monkeypatch.setattr(s.store.inner, "get_files", counted)
    monkeypatch.setattr(s.store.inner, "get_file", one)
    s._init_artifacts()
    # The parts first (two of 4,000 bytes a call under 10,000), then the 99 small files the
    # disk lacks, 40 a call; no object fetched alone.
    assert [n for n, _size in calls] == [2, 2, 40, 40, 20] and direct == []
    assert calls[0][1] == 8000
    assert s.art["restored"] == 104
    for n, data in {**small, **parts}.items():
        assert (ck / n).read_bytes() == (b"newer" if n.endswith("-000.json") else data)
    assert not (ck / ".restore").exists()
    assert not (ck / "other.txt").exists() and not (ck / "sub").exists()
    assert [n for n, _st in s.pending_artifacts(settle=False)] == ["s1b-bp2-r-y-nits-000.json"]
    err = capsys.readouterr().err
    assert "restoring artifacts/bp2-leafpart-00000.leafpart and 1 more (8000 bytes) " \
           "from the bucket" in err


def test_a_short_file_stops_the_restore_and_the_retry_fetches_the_rest(tmp_path, monkeypatch):
    # A batch whose file has the wrong size stops the restore with a StoreError (the boot
    # retries it): the files moved before it stay, none is left half in place under its own
    # name, and the next try fetches only what is missing.
    monkeypatch.setattr(sup, "RESTORE_BATCH", 2)
    run_json, store, mdir = make_run(tmp_path, artifact_patterns=["bp2-leafpart-*"])
    parts = {f"bp2-leafpart-{k:05d}.leafpart": bytes([k + 1]) * 1000 for k in range(5)}
    for n, data in parts.items():
        store.put_bytes(sup.ARTIFACTS + n, data)
    s = sup.Supervisor(sup.load_run_config(run_json))
    ck = mdir / "checkpoints"
    fetched = []
    get_files = s.store.inner.get_files

    def short_once(names, folder, size=None):
        fetched.append([n.rsplit("/", 1)[-1] for n in names])
        get_files(names, folder, size=size)
        if len(fetched) == 2:
            with open(os.path.join(folder, "bp2-leafpart-00003.leafpart"), "r+b") as f:
                f.truncate(10)

    monkeypatch.setattr(s.store.inner, "get_files", short_once)
    with pytest.raises(sup.StoreError, match="bp2-leafpart-00003.leafpart has the wrong size"):
        s._init_artifacts()
    assert sorted(os.listdir(ck)) == ["bp2-leafpart-00000.leafpart",
                                      "bp2-leafpart-00001.leafpart",
                                      "bp2-leafpart-00002.leafpart"]
    s._init_artifacts()
    assert fetched[2:] == [["bp2-leafpart-00003.leafpart", "bp2-leafpart-00004.leafpart"]]
    assert all((ck / n).read_bytes() == data for n, data in parts.items())
    assert s.art["restored"] == 5 and not (ck / ".restore").exists()


def test_a_version_listed_twice_goes_up_once(tmp_path, monkeypatch):
    # The caller's list of pending files may be out of date by the time it holds the lane's
    # lock (another upload sent the same version meanwhile): checkpoints, small artifacts and
    # big ones alike are then left out, and a newer version still goes up.
    monkeypatch.setattr(sup, "SMALL_ARTIFACT_BYTES", 4096)
    run_json, store, mdir = make_run(tmp_path, artifact_patterns=["s1b-*", "r0s-kept-*"])
    s = sup.Supervisor(sup.load_run_config(run_json))
    ck = mdir / "checkpoints"
    (ck / "fake.ckpt").write_bytes(b"c" * 100)
    (ck / "s1b-r0s-summary.json").write_text('{"shards": 1}')
    (ck / "r0s-kept-x.bps.leaf").write_bytes(b"t" * 5000)
    sent = []                    # every object sent (LocalStore.put_files calls put_file)
    put_file = s.store.inner.put_file
    monkeypatch.setattr(s.store.inner, "put_file",
                        lambda name, path: (sent.append(name), put_file(name, path))[1])
    ckpts = s.pending_checkpoints(settle=False)
    pending = s.pending_artifacts(settle=False)
    small = [(n, st) for n, st in pending if st.st_size < sup.SMALL_ARTIFACT_BYTES]
    big = [(n, st) for n, st in pending if st.st_size >= sup.SMALL_ARTIFACT_BYTES]
    assert [n for n, _ in small] == ["s1b-r0s-summary.json"]
    assert [n for n, _ in big] == ["r0s-kept-x.bps.leaf"]
    for _ in range(2):                                   # the second time, the list is stale
        assert s.upload_one(*ckpts[0])
        assert s.upload_artifact_batch(small)
        assert s.upload_artifacts(big)
    assert [n.split("-", 2)[-1] if n.startswith(sup.CHECKPOINTS) else n for n in sent] == \
        ["fake.ckpt", "artifacts/s1b-r0s-summary.json", "artifacts/r0s-kept-x.bps.leaf"]
    assert len(remote_checkpoints(store)) == 1
    # A name another upload holds is left out too, and nothing is pending once all are up.
    (ck / "s1b-r0s-summary.json").write_text('{"shards": 2}')
    with s.lock:
        s._art_busy.add("s1b-r0s-summary.json")
    assert s.pending_artifacts(settle=False) == []
    assert s.upload_artifact_batch([("s1b-r0s-summary.json", None)])
    assert len(sent) == 3
    s._unclaim(["s1b-r0s-summary.json"])
    assert [n for n, _ in s.pending_artifacts(settle=False)] == ["s1b-r0s-summary.json"]
    assert s.upload_artifacts(s.pending_artifacts(settle=False))
    assert json.loads(store.get_bytes(sup.ARTIFACTS + "s1b-r0s-summary.json")) == {"shards": 2}
    assert s.pending_artifacts(settle=False) == [] and s._art_busy == set()


def test_pending_artifacts_small_ones_first_big_ones_smallest_first(tmp_path, monkeypatch):
    # A hard link keeps the table's old time, so by age the big table came first and the small
    # results written after it waited behind it. The small ones always come first now, and the
    # big ones by size, so the smaller table goes before the bigger.
    monkeypatch.setattr(sup, "SMALL_ARTIFACT_BYTES", 4096)
    run_json, store, mdir = make_run(tmp_path, artifact_patterns=["s1b-*", "r0s-kept-*"])
    s = sup.Supervisor(sup.load_run_config(run_json))
    ck = mdir / "checkpoints"
    now = time.time()
    for name, size, age in (("r0s-kept-x.bps.leaf", 9000, 3600), ("s1b-r0s-leaf.json", 10, 30),
                            ("r0s-kept-x.bps.pfleaf", 5000, 20), ("s1b-r0s-summary.json", 20, 10)):
        (ck / name).write_bytes(b"z" * size)
        os.utime(ck / name, (now - age, now - age))
    assert [n for n, _ in s.pending_artifacts(settle=False)] == \
        ["s1b-r0s-leaf.json", "s1b-r0s-summary.json", "r0s-kept-x.bps.pfleaf",
         "r0s-kept-x.bps.leaf"]
    assert [n for n, _ in s.pending_artifacts(settle=False, big=True)] == \
        ["r0s-kept-x.bps.pfleaf", "r0s-kept-x.bps.leaf"]
    # upload_artifacts takes the small ones first, then the smaller table.
    pending = s.pending_artifacts(settle=False)
    assert s.upload_artifacts(list(reversed(pending)))
    assert sorted(n for n, _ in store.list(sup.ARTIFACTS)) == \
        ["artifacts/s1b-r0s-leaf.json", "artifacts/s1b-r0s-summary.json"]
    assert s.upload_artifacts(s.pending_artifacts(settle=False))
    assert "artifacts/r0s-kept-x.bps.pfleaf" in dict(store.list(sup.ARTIFACTS))
    assert "artifacts/r0s-kept-x.bps.leaf" not in dict(store.list(sup.ARTIFACTS))


def test_big_transfers_get_time_for_their_size(tmp_path, monkeypatch):
    # gcloud's time limit grows with the size: an hour cut off the build run's 117.8 GB table
    # at about 33 MB/s, and the next try would send it again from nothing.
    store = sup.GcsStore("gs://b/runs/r", gcloud=["gcloud"])
    seen = []

    def fake_run(args, data=None, timeout=None, env=None):
        seen.append((args[0], timeout))
        out = b""
        if args[0] == "ls":
            out = f"  117757797624  2026-12-12T03:23:00Z  {store.url('artifacts/t.leaf')}\n" \
                .encode()
        return subprocess.CompletedProcess(args, 0, out, b"")

    store._run = fake_run
    table = tmp_path / "t.leaf"
    table.write_bytes(b"")
    getsize = os.path.getsize
    monkeypatch.setattr(os.path, "getsize",
                        lambda p: 117757797624 if str(p) == str(table) else getsize(p))
    store.put_file("artifacts/t.leaf", str(table))
    floor = 117757797624 / 10e6                          # 10 MB/s: over three hours more
    assert [t for what, t in seen if what == "cp"] == [3600 + floor], seen
    seen.clear()
    store.get_file("artifacts/t.leaf", str(tmp_path / "back"), size=117757797624)
    assert seen == [("cp", 3600 + floor)]
    seen.clear()
    store.get_file("artifacts/small.json", str(tmp_path / "s"))
    assert seen == [("cp", 3600.0)]


def test_a_big_artifact_that_never_goes_up_is_named_in_the_final_state(tmp_path, monkeypatch):
    # Three failed tries at the end, the machine not going down: the run still finishes, and
    # its final state says what the disk kept.
    monkeypatch.setattr(sup, "SMALL_ARTIFACT_BYTES", 4096)
    fake = fake_config(tmp_path, iterations=20)
    run_json, store, mdir = make_run(tmp_path, fake=fake, artifact_patterns=["r0s-kept-*"])
    s = sup.Supervisor(sup.load_run_config(run_json))
    (mdir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (mdir / "checkpoints" / "r0s-kept-x.bps.leaf").write_bytes(b"t" * 5000)
    tries = []
    put_file = s.store.inner.put_file

    def refuse(name, path):
        if not name.startswith(sup.ARTIFACTS):
            return put_file(name, path)                           # checkpoints go up
        tries.append(name)
        raise sup.StoreError("the network went away")

    monkeypatch.setattr(s.store.inner, "put_file", refuse)
    assert s.run(install_signals=False) == 0
    state = read_json(store, STATE)
    assert state["state"] == "done"
    assert state["detail"] == ("the trainer finished; 1 big artifact(s) (0.0 GB) not uploaded: "
                               "the disk keeps them")
    assert tries.count("artifacts/r0s-kept-x.bps.leaf") >= 3      # the lane's, then three more
    assert remote_checkpoints(store)
    assert (mdir / "powered-off").exists()


def bucket_that_refuses(tmp_path, monkeypatch, tries=99, **over):
    """A run whose big file the bucket refuses ``tries`` times, and whose machine deletes itself at the end."""
    monkeypatch.setattr(sup, "SMALL_ARTIFACT_BYTES", 1000)
    gone = tmp_path / "deleted"
    cmd = [sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('gone\\n')", str(gone)]
    run_json, store, mdir = make_run(tmp_path, fake=fake_config(tmp_path, iterations=30), artifact_patterns=["new-*"], delete_when_finished=True,
                                     self_delete=cmd, **over)
    (mdir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (mdir / "checkpoints" / "new-30.bps").write_bytes(b"f" * 5000)
    refused = []

    def boot():
        """One start of the machine, by the real supervisor."""
        (mdir / "powered-off").unlink(missing_ok=True)
        s = sup.Supervisor(sup.load_run_config(run_json))
        put_file = s.store.inner.put_file

        def put(name, path):
            if name == sup.ARTIFACTS + "new-30.bps" and len(refused) < tries:
                refused.append(name)
                raise sup.StoreError("the network went away")
            return put_file(name, path)
        monkeypatch.setattr(s.store.inner, "put_file", put)
        assert s.run(install_signals=False) == 0
        return read_json(store, STATE), read_json(store, STATUS), gone.exists(), (mdir / "powered-off").exists()
    return boot, store, mdir, refused


def test_a_finished_file_that_didnt_go_up_isnt_deleted_with_the_machine(tmp_path, monkeypatch):
    # The one tree's kit, a reader's finding of 26 December 2026: three failed tries, and the machine deleted the disk with the only copy.
    boot, store, mdir, refused = bucket_that_refuses(tmp_path, monkeypatch, tries=5)
    state, status, gone, off = boot()
    assert (state, status["stop_reason"], status["outcome"], gone, off) == (None, "unsent", None, False, True) and len(refused) >= 3
    for _ in range(2):                                              # recover starts the same machine again until it is up
        if state is None:
            state, status, gone, off = boot()
    assert (state["state"], gone, off) == ("done", True, False) and "unsent" not in state
    assert store.get_bytes(sup.ARTIFACTS + "new-30.bps") == b"f" * 5000


@pytest.mark.parametrize("word", ["stopped", "budget"])
def test_no_final_state_deletes_the_only_copy(tmp_path, monkeypatch, word):
    boot, store, mdir, refused = bucket_that_refuses(tmp_path, monkeypatch)
    assert boot()[0] is None
    if word == "stopped":
        store.put_bytes(STOP_MARKER, b"{}")
    else:
        monkeypatch.setattr(sup.Supervisor, "budget_reached", lambda self, now=None: True)
    state, status, gone, off = boot()                               # it ends before it looks at any file
    assert (state["state"], state["unsent"], gone, off) == (word, ["new-30.bps"], False, True)
    assert "NOT deleted, only its disk has new-30.bps (5000 bytes)" in state["detail"]
    # Once the bucket has it at its size, by whatever way, the machine may go.
    store.put_bytes(sup.ARTIFACTS + "new-30.bps", b"f" * 5000)
    state, status, gone, off = boot()
    assert (state["state"], gone) == (word, True) and "unsent" not in state


LAST = """import json, os, subprocess, sys, time
if "--extra" not in sys.argv:
    os.execv(sys.executable, [sys.executable, {fake!r}, *sys.argv[1:]])
folder = sys.argv[sys.argv.index("--checkpoint-dir") + 1]
assert sys.argv[-2:] == ["--extra", "a b"] and "--resume" not in sys.argv
there = set(os.listdir({bucket!r}))         # everything the run needs is in the bucket by now
open(os.path.join(folder, "new-word.json"), "w").write(json.dumps(sorted(there)))
open(os.path.join(folder, "new-extra.bps"), "wb").write(b"e" * 4000)
{then}
"""


def with_a_last_step(tmp_path, monkeypatch, then="", **over):
    """bucket_that_refuses' run with ``last_args``: a program that writes a word and a big file, and ends with ``then``."""
    program = tmp_path / "trainer.py"
    program.write_text(LAST.format(fake=FAKE, bucket=str(tmp_path / "bucket" / "runs" / "r" / "artifacts"), then=then))
    return bucket_that_refuses(tmp_path, monkeypatch, **{"tries": 0, "trainer": [sys.executable, str(program)], "last_args": ["--extra", "a b"], "last_seconds": 20.0, **over})


def test_the_last_step_comes_after_everything_and_its_files_go_up_too(tmp_path, monkeypatch):
    # The one tree's kit: the training's machine makes the small form of its last file before it deletes itself.
    boot, store, mdir, _ = with_a_last_step(tmp_path, monkeypatch)
    state, status, gone, off = boot()
    assert (state["state"], state["detail"], gone, off) == ("done", "the trainer finished; the last step: done", True, False)
    assert "new-30.bps" in json.loads(store.get_bytes(sup.ARTIFACTS + "new-word.json"))         # the run's own file was up before it began
    assert store.get_bytes(sup.ARTIFACTS + "new-extra.bps") == b"e" * 4000 and status["outcome"] == "done"


@pytest.mark.parametrize("then, over, why", [
    ("sys.exit(3)", {}, "it ended with code 3"),
    ("subprocess.Popen(['sleep', '61.75']); time.sleep(60)", {"last_seconds": 1.5}, "it isn't done after 0 minutes"),
    ("", {"trainer_gone": True}, "FileNotFoundError"),
])
def test_a_last_step_that_comes_to_nothing_changes_nothing(tmp_path, monkeypatch, then, over, why):
    boot, store, mdir, _ = with_a_last_step(tmp_path, monkeypatch, then, **{k: v for k, v in over.items() if k != "trainer_gone"})
    if "trainer_gone" in over:
        command = sup.Supervisor.trainer_command
        monkeypatch.setattr(sup.Supervisor, "_last_program", lambda self, _over: subprocess.run([str(tmp_path / "no-such-program")]) and command(self, False))
    state, status, gone, off = boot()
    assert (state["state"], gone, off) == ("done", True, False) and "unsent" not in state
    assert state["detail"].startswith("the trainer finished; the last step: nothing, ") and why in state["detail"]
    kept = {x[len(sup.ARTIFACTS):] for x, _size in store.list(sup.ARTIFACTS)}
    assert "new-30.bps" in kept and "new-extra.bps" not in kept and not (mdir / "checkpoints" / "new-extra.bps").exists()
    assert ("new-word.json" in kept) == ("trainer_gone" not in over)                            # its small record says what became of it
    if "61.75" in then:      # only this one starts a sleeper; the others may run beside it in another worker of the tests and would find its
        assert not subprocess.run(["pgrep", "-f", "sleep 61.75"], capture_output=True).stdout      # what it started went with it


def test_a_last_step_whose_file_the_bucket_refuses_doesnt_keep_the_machine(tmp_path, monkeypatch):
    boot, store, mdir, _ = with_a_last_step(tmp_path, monkeypatch)
    upload = sup.Supervisor.upload_artifact
    monkeypatch.setattr(sup.Supervisor, "upload_artifact", lambda self, name, st=None: name != "new-extra.bps" and upload(self, name, st))
    monkeypatch.setattr(sup.time, "sleep", lambda s, sleep=time.sleep: sleep(min(s, 0.1)))
    state, status, gone, off = boot()
    assert (state["state"], gone, off) == ("done", True, False) and "unsent" not in state
    assert "new-extra.bps didn't get through to the bucket" in state["detail"]


@pytest.mark.parametrize("sign", ["preempted", "stop"])
def test_a_last_step_gives_way_when_the_machine_goes_down_or_a_stop_is_asked_for(tmp_path, monkeypatch, sign):
    # The run is over and safe: a Spot stop here must not cost another start.
    boot, store, mdir, _ = with_a_last_step(tmp_path, monkeypatch, "time.sleep(60)", last_seconds=60.0)
    program = sup.Supervisor._last_program

    def meanwhile(self, over):
        if sign == "stop":
            store.put_bytes(STOP_MARKER, b"{}")
        else:
            self._shutdown.set()
        return program(self, over)
    monkeypatch.setattr(sup.Supervisor, "_last_program", meanwhile)
    t0 = time.time()
    state, status, gone, off = boot()
    assert time.time() - t0 < 40 and (state["state"], gone, off) == ("done", True, False)
    assert ("the machine is going down" if sign == "preempted" else "a stop was asked for") in state["detail"]


def test_no_last_step_without_room_under_the_cap_or_with_a_file_that_isnt_up(tmp_path, monkeypatch):
    # $1.00 an hour and 14 minutes left: less than the ten that stay free and the five it needs at least.
    boot, store, mdir, _ = with_a_last_step(tmp_path, monkeypatch, machine_per_hour=1.0, ip_per_hour=0.0, disk_per_hour=0.0, budget_usd=14 / 60, budget_margin_seconds=0.0,
                                            session_tail_seconds=0.0, last_seconds=900.0)
    state, status, gone, off = boot()
    assert (state["state"], gone) == ("done", True) and "no last step: 4 minutes of room under the cap" in state["detail"]
    assert store.get_bytes(sup.ARTIFACTS + "new-extra.bps") is None and store.get_bytes(sup.ARTIFACTS + "new-30.bps") is not None


def test_a_last_step_waits_for_the_start_that_sends_the_runs_own_file(tmp_path, monkeypatch):
    boot, store, mdir, refused = with_a_last_step(tmp_path, monkeypatch, tries=4)
    state, status, gone, off = boot()
    assert (state, status["stop_reason"], gone, off) == (None, "unsent", False, True) and not (mdir / "checkpoints" / "new-word.json").exists()
    state, status, gone, off = boot()
    assert (state["state"], gone) == ("done", True) and state["detail"].endswith("the last step: done")
    assert store.get_bytes(sup.ARTIFACTS + "new-extra.bps") == b"e" * 4000


def test_a_file_of_another_run_doesnt_keep_the_machine(tmp_path, monkeypatch):
    boot, store, mdir, refused = bucket_that_refuses(tmp_path, monkeypatch, reuse_artifacts=[{"run": "other", "pattern": "new-3*.bps"}])
    store.sibling("other").put_bytes(sup.ARTIFACTS + "new-30.bps", b"f" * 5000)
    state, status, gone, off = boot()
    assert (state["state"], gone, refused) == ("done", True, [])


def test_a_finished_runs_small_results_dont_wait_for_a_checkpoint(tmp_path, monkeypatch):
    # The first checkpoint's upload lasts until the result is in the bucket, as one of 137 GB
    # that the cap would cut off. The run ends meanwhile, and its result goes up beside it.
    fake = fake_config(tmp_path, iterations=60, checkpoint_seconds=0.1)
    run_json, store, mdir = make_run(tmp_path, fake=fake, artifact_patterns=["s1b-*"])
    s = sup.Supervisor(sup.load_run_config(run_json))
    result, trainer, put_file = "s1b-r0s-summary.json", s.run_trainer, s.store.inner.put_file
    waited = []

    def finished(resume):
        rc = trainer(resume)
        (mdir / "checkpoints" / result).write_text('{"complete": true}')
        return rc

    def slow(name, path):
        if name.startswith(sup.CHECKPOINTS) and not waited:
            end = time.time() + 20
            while store.get_bytes(sup.ARTIFACTS + result) is None and time.time() < end:
                time.sleep(0.01)
            waited.append(time.time() < end)
        put_file(name, path)

    monkeypatch.setattr(s, "run_trainer", finished)
    monkeypatch.setattr(s.store.inner, "put_file", slow)
    assert s.run(install_signals=False) == 0
    assert waited == [True] and read_json(store, STATE)["state"] == "done"
    newest = remote_checkpoints(store)[-1]
    assert ckpt_iteration(store.url(newest.object)) == 60           # and the checkpoints after it


@pytest.mark.parametrize("works", [True, False])
def test_a_finished_run_deletes_its_machine_or_powers_off(tmp_path, works):
    # DELETE_WHEN_FINISHED: at a final state the machine deletes itself and its disk; if the
    # delete fails, it powers off as before (and recover deletes it).
    fake = fake_config(tmp_path, iterations=30)
    deleted = tmp_path / "deleted"
    cmd = [sys.executable, "-c", f"import sys; open(sys.argv[1], 'a').write('gone\\n'); "
                                 f"sys.exit({0 if works else 1})", str(deleted)]
    run_json, store, mdir = make_run(tmp_path, fake=fake, delete_when_finished=True,
                                     self_delete=cmd)
    rc, err = run_supervisor(run_json)
    assert rc == 0, err
    assert read_json(store, STATE)["state"] == "done"
    assert deleted.read_text() == "gone\n"
    assert (mdir / "powered-off").exists() != works


def test_the_self_delete_names_the_machine_and_its_zone(tmp_path, monkeypatch):
    run_json, store, mdir = make_run(tmp_path, gcloud=["echo"], delete_when_finished=True)
    s = sup.Supervisor(sup.load_run_config(run_json))
    s.session = {"instance": "ps-route-l", "zone": "us-central1-a"}
    seen = []
    monkeypatch.setattr(sup.subprocess, "run",
                        lambda c, timeout: seen.append(c) or subprocess.CompletedProcess(c, 0))
    assert s.delete_self("run done")
    assert seen == [["echo", "compute", "instances", "delete", "ps-route-l",
                     "--zone=us-central1-a", "--quiet"]]
    s.session = {"instance": None, "zone": None}
    assert not s.delete_self("run done")

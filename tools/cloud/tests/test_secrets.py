"""TRAINER_SECRETS: a key from Google Secret Manager reaches the trainer in an owner-only file
outside its folder, and can't land in anything uploaded: not the bundle, run.json or the
machine's metadata (made on this computer), and not a checkpoint, an artifact, a log, the status
or the state (made on the machine). Secret Manager is the fake gcloud's folder; nothing here
leaves this computer."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys

import pytest

from tools.cloud import control, gce, local_test, settings
from tools.cloud import supervisor as sup
from tools.cloud.supervisor import LocalStore, STATE, STATUS, read_json

from .helpers import FAKE_GCLOUD, make_settings
from .test_flows import check_answers, run_check

HERE = os.path.dirname(os.path.abspath(__file__))
LEAKY = os.path.join(HERE, "leaky_trainer.py")
KEY = "fake-key-not-a-real-one-7c1e5b09a2d44f3e8b6a0d9c"


def files_under(root):
    for dirpath, _dirs, names in os.walk(root):
        for n in names:
            yield os.path.join(dirpath, n)


def holding(root, value: bytes):
    out = []
    for path in files_under(root):
        with open(path, "rb") as f:
            if value in f.read():
                out.append(os.path.relpath(path, root))
    return out


def secret_run(tmp_path, secret_value: bytes | None, **over):
    """A run.json for the leaky trainer with one secret (``key``), Secret Manager as a folder,
    a local folder as the bucket; (run.json, store, store folder, machine folder, secrets dir)."""
    gcs = tmp_path / "gcs"
    if secret_value is not None:
        (gcs / "secrets" / "test-project").mkdir(parents=True)
        (gcs / "secrets" / "test-project" / "gtowizard-benchmark").write_bytes(secret_value)
    else:
        gcs.mkdir()
    store_dir = tmp_path / "bucket" / "runs" / "r"
    secrets_dir = tmp_path / "run-secrets"
    cfg = {"trainer": [sys.executable, LEAKY], "artifact_patterns": ["*.jsonl", "*.json"],
           "gcloud": [sys.executable, FAKE_GCLOUD],
           "secrets": [{"secret": "gtowizard-benchmark", "file": "key",
                        "project": "test-project"}],
           "secrets_dir": str(secrets_dir), "secret_retry_seconds": [0.01]}
    cfg.update(over)
    fake_cfg = tmp_path / "fake.json"
    fake_cfg.write_text("{}")
    run_json = local_test.run_config(str(tmp_path), "m1", str(store_dir), str(fake_cfg), **cfg)
    return run_json, LocalStore(str(store_dir)), store_dir, tmp_path / "m1", secrets_dir


def run_supervisor(run_json, gcs_root):
    env = dict(os.environ, FAKE_GCS_ROOT=str(gcs_root))
    return subprocess.run([sys.executable, local_test.SUPERVISOR, "--run-config", run_json],
                          capture_output=True, timeout=120, env=env)


def test_a_secret_reaches_the_trainer_and_no_upload_holds_it(tmp_path):
    value = KEY.encode() + b"\n"           # as `security ... -w | gcloud secrets create` stores it
    run_json, store, store_dir, mdir, secrets_dir = secret_run(tmp_path, value)
    p = run_supervisor(run_json, tmp_path / "gcs")
    assert p.returncode == 0, p.stderr.decode()
    assert read_json(store, STATE)["state"] == "done"
    found = json.loads((mdir / "checkpoints" / "found.json").read_text())
    # The trainer found it, owner only, in a folder of its own outside the checkpoint folder.
    assert found == {"secrets_dir": str(secrets_dir), "mode": "0o600", "dir_mode": "0o700"}
    # Nothing in the bucket holds it: not an artifact, a checkpoint, a log, the status, the
    # state or the sessions.
    assert holding(store_dir, KEY.encode()) == []
    arts = {n for n, _ in store.list(sup.ARTIFACTS)}
    assert "artifacts/clean.jsonl" in arts and "artifacts/found.json" in arts
    assert "artifacts/leak.jsonl" not in arts
    ckpts = [n for n, _ in store.list(sup.CHECKPOINTS)]
    assert any(n.endswith("-clean.ckpt") for n in ckpts)
    assert not any(n.endswith("-leak.ckpt") for n in ckpts)
    # The logs say a secret was cut out or refused, and never show it.
    logs = b"".join(open(f, "rb").read() for f in files_under(store_dir / "logs"))
    assert b"the key is <secret>" in logs
    assert b"refused to upload artifacts/leak.jsonl: it holds a secret" in logs
    assert b"holds a secret" in logs and KEY.encode() not in logs
    assert KEY.encode() not in p.stderr and KEY.encode() not in p.stdout
    # The machine's own disk has it nowhere but the trainer's own leaks (never uploaded), and
    # the secret file is gone once the run ends.
    assert sorted(holding(mdir, KEY.encode())) == ["checkpoints/leak.ckpt",
                                                   "checkpoints/leak.jsonl"]
    assert not (secrets_dir / "key").exists()
    # The status kept the trainer's progress, with the value cut out of it.
    status = read_json(store, STATUS)
    assert KEY not in json.dumps(status)


def test_a_secret_that_cant_be_read_fails_the_run_before_the_trainer(tmp_path):
    run_json, store, _sd, mdir, _sec = secret_run(tmp_path, None)
    p = run_supervisor(run_json, tmp_path / "gcs")
    assert p.returncode == 0, p.stderr.decode()
    state = read_json(store, STATE)
    assert state["state"] == "failed"
    assert "secret gtowizard-benchmark could not be read from Secret Manager" in state["detail"]
    assert "NOT_FOUND" in state["detail"]
    assert not (mdir / "checkpoints" / "found.json").exists()     # the trainer never ran
    # Too short to be cut out of the logs: refused too.
    run_json, store, *_ = secret_run(tmp_path / "short", b"abc\n")
    run_supervisor(run_json, tmp_path / "short" / "gcs")
    assert "shorter than 8 bytes" in read_json(store, STATE)["detail"]


def test_the_run_config_keeps_the_secrets_apart(tmp_path):
    base = {"run": "r", "store": str(tmp_path / "b"), "trainer": ["t"], "budget_usd": 1,
            "machine_per_hour": 1, "checkpoint_dir": str(tmp_path / "w" / "ck"),
            "work_dir": str(tmp_path / "w"), "checkpoint_pattern": "*.ckpt",
            "keep_checkpoints": 3, "artifact_patterns": ["*.json"],
            "secrets": [{"secret": "s", "file": "gtowizard.key"}],
            "secrets_dir": str(tmp_path / "sec")}
    sup.check_run_config(dict(sup.DEFAULTS, **base))
    for bad in ({"secrets_dir": None}, {"secrets_dir": str(tmp_path / "w" / "ck" / "s")},
                {"secrets_dir": str(tmp_path / "w")}, {"secrets_dir": str(tmp_path / "w" / "x")},
                {"secrets": [{"secret": "s", "file": "key.json"}]},
                {"secrets": [{"secret": "s", "file": "../key"}]},
                {"secrets": [{"secret": "s"}]}):
        with pytest.raises(ValueError):
            sup.check_run_config(dict(sup.DEFAULTS, **dict(base, **bad)))


def test_the_guard_cuts_or_refuses(tmp_path):
    store = LocalStore(str(tmp_path / "b"))
    secrets = []
    g = sup.SecretGuard(store, secrets)
    g.put_bytes("logs/a.log", b"x " + KEY.encode())
    assert store.get_bytes("logs/a.log") == b"x " + KEY.encode()   # no secret known yet
    secrets.append(KEY.encode())
    g.put_bytes("logs/a.log", b"x " + KEY.encode())
    assert store.get_bytes("logs/a.log") == b"x <secret>"
    # A value across the end of a read chunk is found too.
    big = tmp_path / "big.bin"
    with open(big, "wb") as f:
        f.write(b"\0" * (sup.SECRET_SCAN_BYTES - 5) + KEY.encode() + b"\0" * 10)
    with pytest.raises(sup.SecretRefused):
        g.put_file("artifacts/big.bin", str(big))
    assert store.get_bytes("artifacts/big.bin") is None
    ok = tmp_path / "ok.bin"
    ok.write_bytes(b"\0" * 100)
    g.put_file("artifacts/ok.bin", str(ok))
    assert store.get_bytes("artifacts/ok.bin") == b"\0" * 100


def test_settings_scope_and_check_for_trainer_secrets(tmp_path):
    s = make_settings(tmp_path, TRAINER_SECRETS="gtowizard-benchmark:gtowizard.key",
                      SERVICE_ACCOUNT="pscloud-trainer@test-project.iam.gserviceaccount.com")
    assert s.trainer_secrets == [{"secret": "gtowizard-benchmark", "file": "gtowizard.key"}]
    assert s.problems() == []
    rc = control.run_config(s)
    assert rc["secrets"] == [{"secret": "gtowizard-benchmark", "file": "gtowizard.key",
                              "project": "test-project"}]
    assert rc["secrets_dir"] == control.VM_SECRETS
    assert not control.VM_SECRETS.startswith(control.VM_WORK)
    sup.check_run_config(dict(sup.DEFAULTS, **rc))
    cmd = gce.create_command(s, "us-central1-a", 3600, {}, "startup.sh")
    assert "--scopes=cloud-platform" in cmd
    plain = make_settings(tmp_path)
    assert "secrets" not in control.run_config(plain)
    assert "--scopes=storage-rw" in gce.create_command(plain, "us-central1-a", 3600, {}, "s")
    for bad, said in (("gtowizard-benchmark", "each entry is SECRET:FILE"),
                      ("a b:key", "each entry is SECRET:FILE"),
                      ("s:dir/key", "not a plain file name"),
                      ("s:key.jsonl", "matches *.jsonl")):
        p = make_settings(tmp_path, TRAINER_SECRETS=bad, SERVICE_ACCOUNT="x")
        assert any(said in m for m in p.problems()), (bad, p.problems())
    lone = make_settings(tmp_path, TRAINER_SECRETS="s:key")
    assert any("TRAINER_SECRETS needs SERVICE_ACCOUNT" in m for m in lone.problems())
    # check: the Secret Manager API, and the secret's latest version (metadata only).
    answers = check_answers(65536)
    rc_, text = run_check(s, answers)
    assert "FIX   secretmanager.googleapis.com is enabled" in text
    assert "FIX   secret gtowizard-benchmark has an enabled latest version" in text
    answers[("services", "list", "--enabled")] = (0, json.dumps(
        [{"config": {"name": n}} for n in ("compute.googleapis.com", "storage.googleapis.com",
                                           "secretmanager.googleapis.com")]))
    answers[("secrets", "versions", "describe", "latest", "--secret=gtowizard-benchmark")] = (
        0, json.dumps({"name": "projects/1/secrets/gtowizard-benchmark/versions/1",
                       "state": "ENABLED"}))
    rc_, text = run_check(s, answers)
    assert "ok    secretmanager.googleapis.com is enabled" in text
    assert "ok    secret gtowizard-benchmark has an enabled latest version" in text


def test_the_key_on_this_computer_never_reaches_the_bundle_or_the_metadata(tmp_path,
                                                                          monkeypatch):
    """Kevin's harness run leaves the key in GTOWIZARD_API_KEY in his terminal. Nothing launch
    makes from that terminal (the bundle, run.json, the machine's metadata, the create
    command) holds it: the machine reads it from Secret Manager."""
    monkeypatch.setenv("GTOWIZARD_API_KEY", KEY)
    s = make_settings(tmp_path, TRAINER_SECRETS="gtowizard-benchmark:gtowizard.key",
                      SERVICE_ACCOUNT="pscloud-trainer@test-project.iam.gserviceaccount.com")
    folder = tmp_path / "bundle"
    manifest = control.build_bundle(s, str(folder))
    assert manifest["files"] and holding(folder, KEY.encode()) == []
    meta = control.instance_metadata(s, manifest["version"])
    cmd = gce.create_command(s, "us-central1-a", 3600, meta, control.STARTUP_SCRIPT)
    assert KEY not in json.dumps([meta, cmd, control.run_config(s)])


def test_the_example_settings_document_trainer_secrets():
    path = os.path.join(os.path.dirname(settings.__file__), "settings.example.env")
    text = open(path, encoding="utf-8").read()
    assert "TRAINER_SECRETS=" in text and "roles/secretmanager.secretAccessor" in text
    assert stat.S_IMODE(os.stat(LEAKY).st_mode) & 0o100

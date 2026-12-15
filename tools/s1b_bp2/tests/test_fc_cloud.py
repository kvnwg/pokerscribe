"""The free check's training on cloud machines (route_l/free_check/LAUNCH_CLOUD.md, plan.json
amendment 1): the two trainer configs are the pinned specs with only the tables' path changed,
the two tools/cloud settings examples load and carry the planned machine, caps and clean-up, and
the relay (cloud/relay.py) carries files through a git branch encrypted, whole and checked,
refusing what it should."""
import base64
import hashlib
import json
import os
import subprocess
import sys

import pytest

from tools.cloud import settings

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__)))))
FC = os.path.join(ROOT, "docs", "research", "runs", "s1b", "blueprint2", "route_l", "free_check")
CLOUD = os.path.join(FC, "cloud")
RELAY = os.path.join(CLOUD, "relay.py")
ARMS = {"Vlm": ("vlm", 1302939, "4.80"), "C": ("c", 1302940, "3.20")}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@pytest.mark.parametrize("arm", sorted(ARMS))
def test_the_cloud_configs_are_the_pinned_specs_with_the_machines_tables(arm):
    short, seed, _ = ARMS[arm]
    plan = load(os.path.join(FC, "plan.json"))
    spec_path = os.path.join(FC, plan["files"][arm]["spec"])
    with open(spec_path, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == plan["files"][arm]["spec_sha256"]
    spec = load(spec_path)
    cfg = load(os.path.join(CLOUD, f"{short}.json"))
    assert set(cfg) == {"spec", "until", "every_minutes", "strategies", "huge_pages"}
    assert cfg["spec"]["abstraction"] == "/opt/pscloud/bundle/files/k10"
    assert {**cfg["spec"], "abstraction": spec["abstraction"]} == spec
    assert cfg["spec"]["training"]["seed"] == seed
    assert cfg["until"] == 1024000000
    first, factor = cfg["strategies"]["first"], cfg["strategies"]["factor"]
    stages = [first * factor ** k for k in range(8) if first * factor ** k <= cfg["until"]]
    assert stages[0] == 16000000 and stages[-1] == 1024000000 and len(stages) == 7


# The machine sizes (LAUNCH_CLOUD.md's paths; plan.json, amendment 2): the example's suffix, the
# machine, the threads and its Spot price (the c4a-highcpu-64's of 27 Nov 2026, or half of it).
SIZES = {32: ("", "c4a-highcpu-32", "--threads 32", 0.722944),
         64: ("-64", "c4a-highcpu-64", "--threads 64", 1.445888)}


@pytest.mark.parametrize("vcpus", sorted(SIZES))
@pytest.mark.parametrize("arm", sorted(ARMS))
def test_the_cloud_settings_examples(arm, vcpus, tmp_path):
    short, _, cap = ARMS[arm]
    suffix, machine, args, spot = SIZES[vcpus]
    path = os.path.join(CLOUD, f"cloud-s1b-bp2-fc-{short}{suffix}.env.example")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text
    assert values["RUN_NAME"] == f"s1b-bp2-fc-{short}"
    assert values["BUDGET_USD"] == cap
    assert values["TRAINER_CONFIG"] == os.path.relpath(
        os.path.join(CLOUD, f"{short}.json"), ROOT)
    assert values["TRAINER_ARGS"] == args
    tables = tmp_path / "k10"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = tmp_path / "cloud.env"
    filled.write_text(text.replace("PROJECT=\n", "PROJECT=test-project\n")
                      .replace("BUCKET=\n", "BUCKET=test-bucket\n")
                      .replace("TRAINER_FILES=~/abstraction/k10", f"TRAINER_FILES={tables}"))
    s = settings.load(str(filled), environ={})
    assert s.problems(for_launch=False) == []
    assert s.MACHINE_TYPE == machine and s.PROVISIONING == "SPOT"
    assert s.vcpus() == vcpus
    assert s.TERMINATION_ACTION == "DELETE" and s.DELETE_WHEN_FINISHED is True
    assert s.TRAINER_MODE == "build" and s.TRAINER_CARGO_BIN == "blueprint"
    # The machine's Spot price, the IP, and 100 GB at 4,000 IOPS and 1,000 MiB/s (charged above
    # the free 3,000 IOPS and 140 MiB/s).
    disk = (100 * 0.08 + (4000 - 3000) * 0.005 + (1000 - 140) * 0.04) / 730
    assert s.price_per_hour == pytest.approx(spot + 0.0025 + disk)
    # The cap covers the slow case with room (LAUNCH_CLOUD.md, "Cost"): on 32 vCPUs Vlm 3.1
    # hours and C 1.8, on 64 Vlm 1.5 and C 0.9, plus about half an hour to boot and build.
    hours = float(cap) / s.price_per_hour
    assert hours >= {(32, "Vlm"): 5.5, (32, "C"): 3.6, (64, "Vlm"): 2.8, (64, "C"): 1.9}[
        (vcpus, arm)]
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB
    other = "c" if short == "vlm" else "vlm"
    with open(os.path.join(CLOUD, f"cloud-s1b-bp2-fc-{other}{suffix}.env.example"),
              encoding="utf-8") as f:
        twin = settings.parse_env_file(f.read())
    differ = {k for k in set(values) | set(twin) if values.get(k) != twin.get(k)}
    assert differ == {"RUN_NAME", "BUDGET_USD", "TRAINER_CONFIG"}
    # The other size of the same arm differs by the machine, its prices and the threads only;
    # the run's name (its bucket folder) and the cap are the same whichever path runs.
    size = SIZES[96 - vcpus][0]
    with open(os.path.join(CLOUD, f"cloud-s1b-bp2-fc-{short}{size}.env.example"),
              encoding="utf-8") as f:
        twin = settings.parse_env_file(f.read())
    differ = {k for k in set(values) | set(twin) if values.get(k) != twin.get(k)}
    assert differ == {"MACHINE_TYPE", "SPOT_PRICE_PER_HOUR", "STANDARD_PRICE_PER_HOUR",
                      "TRAINER_ARGS"}


# --- the relay --------------------------------------------------------------------------------

FAKE_GCLOUD = r'''#!/usr/bin/env python3
import base64, hashlib, json, os, sys
root = os.environ["FAKE_GCS"]
a = sys.argv[1:]
def path(u):
    assert u.startswith("gs://"), u
    return os.path.join(root, u[5:])
if a[:3] == ["storage", "objects", "describe"]:
    data = open(path(a[3]), "rb").read()
    d = {"size": len(data) + int(os.environ.get("FAKE_GCS_SIZE_OFF", "0"))}
    if not os.environ.get("FAKE_GCS_NO_MD5"):
        d["md5_hash"] = base64.b64encode(hashlib.md5(data).digest()).decode()
    print(json.dumps(d))
elif a[:2] == ["storage", "cat"]:
    sys.stdout.buffer.write(open(path(a[2]), "rb").read())
else:
    sys.exit(f"fake gcloud: {a}")
'''


@pytest.fixture
def relay(tmp_path):
    """A bare repo standing in for GitHub, a sender's and a receiver's checkout, a fake bucket
    behind a fake gcloud, a key pair, and files to send."""
    env = dict(os.environ)
    env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid",
               FAKE_GCS=str(tmp_path / "gcs"))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    g = bin_dir / "gcloud"
    g.write_text(FAKE_GCLOUD)
    g.chmod(0o755)
    env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    for side in ("send", "recv"):
        subprocess.run(["git", "init", "-q", str(tmp_path / side)], check=True)
        subprocess.run(["git", "-C", str(tmp_path / side), "remote", "add", "origin",
                        str(remote)], check=True)
    rng = __import__("random").Random(1302921)
    noise = bytes(rng.getrandbits(8) for _ in range(300_000))
    (tmp_path / "gcs" / "bucket-x" / "runs" / "r1" / "artifacts").mkdir(parents=True)
    (tmp_path / "gcs" / "bucket-x" / "runs" / "r1" / "artifacts" / "strategy-16.bps") \
        .write_bytes(noise + b"\0" * 200_000)
    (tmp_path / "local.bin").write_bytes(noise[:50_000] * 3)
    keys = tmp_path / "keys"
    r = subprocess.run([sys.executable, RELAY, "new-key", "--key", str(keys / "k.pem"),
                        "--public-key", str(keys / "pub.pem")], capture_output=True, env=env)
    assert r.returncode == 0, r.stderr
    assert oct((keys / "k.pem").stat().st_mode & 0o777) == "0o600"

    def call(side, *args, ok=True):
        r = subprocess.run([sys.executable, RELAY, *args], cwd=tmp_path / side, env=env,
                           capture_output=True, text=True)
        if ok:
            assert r.returncode == 0, r.stderr
        return r

    class R:
        pass
    x = R()
    x.root, x.env, x.call, x.keys = tmp_path, env, call, keys
    x.bucket_file = tmp_path / "gcs" / "bucket-x" / "runs" / "r1" / "artifacts" / "strategy-16.bps"
    return x


def lines(out):
    return [json.loads(ln) for ln in out.splitlines() if ln.strip()]


def test_the_relay_carries_files_encrypted_whole_and_checked(relay):
    pub = str(relay.keys / "pub.pem")
    r = relay.call("send", "send", "--branch", "fc-files", "--public-key", pub,
                   "--part-mib", "0.05", "S16=gs://bucket-x/runs/r1/artifacts/strategy-16.bps",
                   f"L={relay.root / 'local.bin'}")
    sent = lines(r.stdout)
    assert sent[0]["label"] == "S16" and sent[0]["checked_against_bucket"] == ["size", "md5"]
    assert sent[0]["parts"] >= 6 and sent[1]["parts"] == 1
    assert sent[-1]["pushed"] == "fc-files" and sent[-1]["encrypted"] is True
    assert sent[-1]["freed_bytes"] > 300_000          # the parts' loose objects are gone
    # What the branch holds: the parts, the sealed key and the manifest; no bucket name and no
    # file's bytes in the clear.
    remote = str(relay.root / "remote.git")
    names = subprocess.run(["git", "-C", remote, "ls-tree", "--name-only", "fc-files"],
                           capture_output=True, text=True, check=True).stdout.split()
    assert "manifest.json" in names and "key.rsa" in names
    assert all(n.startswith(("S16.xz.enc.", "L.xz.enc.")) for n in names
               if n not in ("manifest.json", "key.rsa"))
    manifest = json.loads(subprocess.run(["git", "-C", remote, "show", "fc-files:manifest.json"],
                                         capture_output=True, check=True).stdout)
    assert "bucket-x" not in json.dumps(manifest)
    assert manifest["files"]["S16"]["source"] == "runs/r1/artifacts/strategy-16.bps"
    assert manifest["encryption"]["public_key_sha256"] == hashlib.sha256(
        (relay.keys / "pub.pem").read_bytes()).hexdigest()
    part = subprocess.run(["git", "-C", remote, "show", "fc-files:L.xz.enc.000"],
                          capture_output=True, check=True).stdout
    assert part.startswith(b"Salted__") and b"\xfd7zXZ" not in part[:64]
    # The receiver opens them, and they are the files sent.
    out = relay.root / "out"
    got = lines(relay.call("recv", "receive", "--branch", "fc-files", "--key",
                           str(relay.keys / "k.pem"), "--out", str(out)).stdout)
    assert [g["label"] for g in got] == ["L", "S16"]
    assert (out / "S16").read_bytes() == relay.bucket_file.read_bytes()
    assert (out / "L").read_bytes() == (relay.root / "local.bin").read_bytes()
    assert got[1]["sha256"] == hashlib.sha256(relay.bucket_file.read_bytes()).hexdigest()
    assert not list(out.glob("*.relay-tmp"))
    # Again: the files are kept, not written twice.
    again = lines(relay.call("recv", "receive", "--branch", "fc-files", "--key",
                             str(relay.keys / "k.pem"), "--out", str(out), "S16").stdout)
    assert again[0]["kept"].endswith("S16")


def test_the_relay_refuses(relay, tmp_path):
    pub = str(relay.keys / "pub.pem")
    src = "S16=gs://bucket-x/runs/r1/artifacts/strategy-16.bps"
    relay.call("send", "send", "--branch", "b1", "--public-key", pub, src)
    # A branch already there is never overwritten.
    r = relay.call("send", "send", "--branch", "b1", "--public-key", pub, src, ok=False)
    assert r.returncode != 0 and "already on" in r.stderr
    # The wrong private key opens nothing.
    relay.call("recv", "new-key", "--key", str(tmp_path / "other.pem"), "--public-key",
               str(tmp_path / "other.pub"))
    r = relay.call("recv", "receive", "--branch", "b1", "--key", str(tmp_path / "other.pem"),
                   "--out", str(tmp_path / "o1"), ok=False)
    assert r.returncode != 0 and not (tmp_path / "o1" / "S16").exists()
    # No key at all.
    r = relay.call("recv", "receive", "--branch", "b1", "--out", str(tmp_path / "o2"), ok=False)
    assert r.returncode != 0 and "encrypted" in r.stderr
    # A file already there with other content is refused, and left as it was.
    (tmp_path / "o3").mkdir()
    (tmp_path / "o3" / "S16").write_bytes(b"something else")
    r = relay.call("recv", "receive", "--branch", "b1", "--key", str(relay.keys / "k.pem"),
                   "--out", str(tmp_path / "o3"), ok=False)
    assert r.returncode != 0 and (tmp_path / "o3" / "S16").read_bytes() == b"something else"
    # The bucket's size differs from what was read: nothing is pushed.
    relay.env["FAKE_GCS_SIZE_OFF"] = "1"
    r = relay.call("send", "send", "--branch", "b2", "--public-key", pub, src, ok=False)
    assert r.returncode != 0 and "the bucket says" in r.stderr
    del relay.env["FAKE_GCS_SIZE_OFF"]
    heads = subprocess.run(["git", "-C", str(relay.root / "remote.git"), "branch"],
                           capture_output=True, text=True, check=True).stdout
    assert "b2" not in heads
    # A composite object has no md5: the size alone is checked, and it says so.
    relay.env["FAKE_GCS_NO_MD5"] = "1"
    r = relay.call("send", "send", "--branch", "b3", "--public-key", pub, src)
    assert lines(r.stdout)[0]["checked_against_bucket"] == ["size"]
    # A part changed on the branch: the receiver stops and writes nothing.
    remote = str(relay.root / "remote.git")
    tree = subprocess.run(["git", "-C", remote, "ls-tree", "b3"], capture_output=True,
                          text=True, check=True).stdout.splitlines()
    bad = subprocess.run(["git", "-C", remote, "hash-object", "-w", "--stdin"],
                         input=b"Salted__12345678" + b"\1" * 32, capture_output=True,
                         check=True).stdout.decode().strip()
    rows = [ln if "S16.xz.enc.000" not in ln else ln.split()[0] + " blob " + bad + "\t"
            + ln.split("\t")[1] for ln in tree]
    t = subprocess.run(["git", "-C", remote, "mktree"], input="\n".join(rows) + "\n",
                       capture_output=True, text=True, check=True).stdout.strip()
    c = subprocess.run(["git", "-C", remote, "commit-tree", t, "-m", "tampered"],
                       capture_output=True, text=True, check=True, env=relay.env).stdout.strip()
    subprocess.run(["git", "-C", remote, "update-ref", "refs/heads/b4", c], check=True)
    r = relay.call("recv", "receive", "--branch", "b4", "--key", str(relay.keys / "k.pem"),
                   "--out", str(tmp_path / "o4"), ok=False)
    assert r.returncode != 0 and not (tmp_path / "o4" / "S16").exists()
    assert not list((tmp_path / "o4").glob("*.relay-tmp"))


def test_the_relay_sends_tables_plain(relay):
    r = relay.call("send", "send", "--branch", "tables", "--plain",
                   f"river.abs={relay.root / 'local.bin'}")
    assert lines(r.stdout)[-1]["encrypted"] is False
    got = lines(relay.call("recv", "receive", "--branch", "tables", "--out",
                           str(relay.root / "t")).stdout)
    assert got[0]["label"] == "river.abs"
    assert (relay.root / "t" / "river.abs").read_bytes() == (relay.root / "local.bin").read_bytes()
    # The sender's own checkout keeps no object of the send, so it can receive it whole too.
    got = lines(relay.call("send", "receive", "--branch", "tables", "--out",
                           str(relay.root / "t2")).stdout)
    assert (relay.root / "t2" / "river.abs").read_bytes() == (relay.root / "local.bin").read_bytes()


# --- accept.py ----------------------------------------------------------------------------------

ACCEPT = os.path.join(CLOUD, "accept.py")


def fake_stage(path, n, threads=32, tables="/opt/pscloud/bundle/files/k10", seed=1302939):
    spec = load(os.path.join(FC, "specs", "Vlm.json"))
    spec["abstraction"] = tables
    spec["training"] = {**spec["training"], "threads": threads, "seed": seed, "pruning": None}
    hdr = {"format": 1, "table": spec, "iterations": n, "train_seconds": 1.5,
           "tables": {"checksums": ["2e5a07f7749f10bd", "b472b71710cced64", "dcea9e9f1c2c1500"]}}
    data = b"PSBLUEP\x01\x00\x00\x00\x00\x00\x00\x00\x00" + json.dumps(hdr).encode() + \
        os.urandom(4096) + b"checksum"
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def accept_setup(tmp_path, **kw):
    got = tmp_path / "got"
    got.mkdir()
    log = []
    for n in (16_000_000, 1_024_000_000):
        sha = fake_stage(got / f"Vlm-{n}.bps", n, **kw)
        log.append({"label": f"Vlm-{n}.bps", "written": str(got / f"Vlm-{n}.bps"), "sha256": sha,
                    "source": f"runs/s1b-bp2-fc-vlm/artifacts/strategy-{n}.bps",
                    "commit": "c0ffee"})
    (got / "Vlm-stages.jsonl").write_text("".join(
        json.dumps({"iterations": 16_000_000 * 2 ** k,
                    "strategy": f"/var/pscloud/ckpt/strategy-{16_000_000 * 2 ** k}.bps"}) + "\n"
        for k in range(7)))
    (tmp_path / "receive.log").write_text("".join(json.dumps(x) + "\n" for x in log))
    return got, tmp_path / "receive.log"


def run_accept(tmp_path, got, log):
    return subprocess.run([sys.executable, ACCEPT, "--run", "Vlm", "--got", str(got),
                           "--receive-log", str(log), "--fc", str(tmp_path / "fc"),
                           "--rec", str(tmp_path / "rec")], capture_output=True, text=True)


def test_accept_files_the_stage_files_and_writes_the_records(tmp_path):
    got, log = accept_setup(tmp_path)
    r = run_accept(tmp_path, got, log)
    assert r.returncode == 0, r.stderr
    recs = [json.loads(ln) for ln in (tmp_path / "rec" / "Vlm" / "train.jsonl").read_text()
            .splitlines()]
    assert [x["done"] for x in recs] == [16_000_000, 1_024_000_000]
    for x in recs:
        f = tmp_path / "fc" / "runs" / "Vlm" / f"strategy-{x['done']}.bps"
        assert hashlib.sha256(f.read_bytes()).hexdigest() == x["sha256"]
        assert x["source"] == "cloud" and x["threads"] == 32 and x["relay_commit"] == "c0ffee"
    # readings.sh's own check reads these records the way it reads the container's.
    sh = open(os.path.join(FC, "readings.sh"), encoding="utf-8").read()
    assert "REC=${REC:-$W/results}" in sh and "r='$REC/$run/train.jsonl'" in sh
    # (test_fc_readings.py runs that check on stand-in records.)


def test_accept_takes_a_64_vcpu_machines_files(tmp_path):
    got, log = accept_setup(tmp_path, threads=64)
    r = run_accept(tmp_path, got, log)
    assert r.returncode == 0, r.stderr
    recs = [json.loads(ln) for ln in (tmp_path / "rec" / "Vlm" / "train.jsonl").read_text()
            .splitlines()]
    assert [x["threads"] for x in recs] == [64, 64]


def test_accept_refuses_two_thread_counts_in_one_arm(tmp_path):
    got, log = accept_setup(tmp_path, threads=64)
    sha = fake_stage(got / "Vlm-16000000.bps", 16_000_000, threads=32)
    lines = [json.loads(ln) for ln in log.read_text().splitlines()]
    lines[0]["sha256"] = sha
    log.write_text("".join(json.dumps(x) + "\n" for x in lines))
    r = run_accept(tmp_path, got, log)
    assert r.returncode != 0 and "the other stage" in r.stderr
    assert not (tmp_path / "rec").exists() and not (tmp_path / "fc").exists()


def test_accept_refuses_an_arm_on_other_threads_than_the_other_arm(tmp_path):
    got, log = accept_setup(tmp_path, threads=64)
    (tmp_path / "rec" / "C").mkdir(parents=True)
    (tmp_path / "rec" / "C" / "train.jsonl").write_text(json.dumps(
        {"run": "C", "done": 16_000_000, "source": "cloud", "threads": 32}) + "\n")
    r = run_accept(tmp_path, got, log)
    assert r.returncode != 0 and "amendment 2 wants the same" in r.stderr
    assert not (tmp_path / "fc").exists() and not (tmp_path / "rec" / "Vlm").exists()


@pytest.mark.parametrize("bad", [{"threads": 4}, {"tables": "/root/abstraction/k10"},
                                 {"seed": 1302940}])
def test_accept_refuses_a_file_trained_otherwise(tmp_path, bad):
    got, log = accept_setup(tmp_path, **bad)
    r = run_accept(tmp_path, got, log)
    assert r.returncode != 0 and "pinned spec" in r.stderr
    assert not (tmp_path / "rec").exists() and not (tmp_path / "fc").exists()


def test_accept_refuses_a_file_the_relay_did_not_check(tmp_path):
    got, log = accept_setup(tmp_path)
    (got / "Vlm-16000000.bps").write_bytes(b"other")
    r = run_accept(tmp_path, got, log)
    assert r.returncode != 0 and "the relay's" in r.stderr

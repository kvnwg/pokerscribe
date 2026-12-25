"""Unit tests for tools/cloud: settings, checkpoint names and retention, the restore decision,
the cost estimate, the bucket stores (a folder, and gcloud through a fake), the gcloud
commands, the recovery decision table, the bundle, and the watch output."""
from __future__ import annotations

import json
import os
import shutil
import struct
import subprocess
import sys
import tarfile
import io
import gzip
import time

import pytest

from tools.cloud import control, gce, settings, supervisor as sup
from tools.cloud.supervisor import (GcsStore, LocalStore, RemoteCheckpoint, checkpoint_object,
                                    parse_checkpoint_object, plan_restore, retention, run_cost)

from .helpers import FAKE_GCLOUD, add_crate, cargo_workspace, make_settings


# --- settings ------------------------------------------------------------------------------------

def test_env_file_format():
    text = """
# a comment
PROJECT=my-proj
export BUCKET = "my bucket"
RUN_NAME='hu-1'
BUDGET_USD=40  # inline comment
ZONES=us-central1-a, us-central1-b
"""
    got = settings.parse_env_file(text)
    assert got == {"PROJECT": "my-proj", "BUCKET": "my bucket", "RUN_NAME": "hu-1",
                   "BUDGET_USD": "40", "ZONES": "us-central1-a, us-central1-b"}
    with pytest.raises(settings.SettingsError):
        settings.parse_env_file("no equals sign here")


def test_load_file_then_environment(tmp_path):
    f = tmp_path / "cloud.env"
    f.write_text("PROJECT=from-file\nBUCKET=b-file\nRUN_NAME=hu-1\nBUDGET_USD=12.5\n"
                 "EXTERNAL_IP=no\nZONES=us-central1-b us-central1-c\n")
    s = settings.load(str(f), environ={"PSCLOUD_PROJECT": "from-env"})
    assert s.PROJECT == "from-env" and s.BUCKET == "b-file" and s.BUDGET_USD == 12.5
    assert s.EXTERNAL_IP is False and s.ip_price == 0.0
    assert s.zones == ["us-central1-a", "us-central1-b", "us-central1-c"]
    assert s.instance_name == "ps-hu-1"
    assert s.store_url == "gs://b-file/runs/hu-1"
    assert s.source == str(f)
    # the file is found through PSCLOUD_SETTINGS too
    s2 = settings.load(None, environ={"PSCLOUD_SETTINGS": str(f)})
    assert s2.PROJECT == "from-file"


def test_unknown_and_bad_settings(tmp_path):
    f = tmp_path / "cloud.env"
    f.write_text("PROJCET=typo\n")
    with pytest.raises(settings.SettingsError, match="PROJCET"):
        settings.load(str(f), environ={})
    with pytest.raises(settings.SettingsError, match="BUDGET_USD"):
        settings.load(str(tmp_path / "none"), environ={"PSCLOUD_BUDGET_USD": "lots"})
    with pytest.raises(settings.SettingsError, match="EXTERNAL_IP"):
        settings.load(str(tmp_path / "none"), environ={"PSCLOUD_EXTERNAL_IP": "maybe"})


def test_problems_name_what_is_missing(tmp_path):
    s = settings.load(str(tmp_path / "none"), environ={})
    probs = " | ".join(s.problems())
    for needed in ("PROJECT", "BUCKET", "RUN_NAME", "SPOT_PRICE_PER_HOUR", "BUDGET_USD",
                   "TRAINER_CARGO_BIN", "TRAINER_CONFIG"):
        assert needed in probs
    ok = make_settings(tmp_path)
    assert ok.problems() == []
    assert any("arm64" in p for p in make_settings(tmp_path, IMAGE_FAMILY="debian-12").problems())
    assert any("Persistent Disk" in p
               for p in make_settings(tmp_path, DISK_TYPE="pd-balanced").problems())
    assert any("not in REGION" in p
               for p in make_settings(tmp_path, ZONES="europe-west4-a").problems())
    assert any("gs://" in p for p in make_settings(tmp_path, BUCKET="gs://x").problems())
    assert any("RUN_NAME" in p for p in make_settings(tmp_path, RUN_NAME="Bad_Name").problems())
    assert any("STANDARD_PRICE" in p for p in make_settings(
        tmp_path, PROVISIONING="standard", STANDARD_PRICE_PER_HOUR="").problems())


def test_reuse_artifacts_and_a_python_trainer_are_checked(tmp_path):
    s = make_settings(tmp_path, REUSE_ARTIFACTS="hu-phase7-512m:part-*.leafpart,hu-x:*.json")
    assert s.reuse_artifacts == [{"run": "hu-phase7-512m", "pattern": "part-*.leafpart"},
                                 {"run": "hu-x", "pattern": "*.json"}]
    assert s.problems() == []
    assert control.run_config(s)["reuse_artifacts"] == s.reuse_artifacts
    assert control.run_config(make_settings(tmp_path))["reuse_artifacts"] == []
    for bad, said in (("part-*.leafpart", "RUN:PATTERN"), ("Bad_Run:*.json", "not a run name"),
                      ("hu-test:*.json", "names this run"), ("hu-x:a/*.json", "no folders")):
        probs = " | ".join(make_settings(tmp_path, REUSE_ARTIFACTS=bad).problems())
        assert said in probs, (bad, probs)
    eng = tmp_path / "engine"
    eng.mkdir()
    (eng / "Cargo.toml").write_text("[workspace]\n")
    build = dict(TRAINER_MODE="build", TRAINER_CARGO_BIN="search", ENGINE_DIR=str(eng))
    ok = make_settings(tmp_path, TRAINER_PYTHON_MODULE="tools.slumbot.job",
                       TRAINER_PYTHON_PACKAGES="tools/slumbot", **build)
    assert ok.problems() == []
    names = [n for n, _ in control.python_file_list(ok)]
    assert "python/tools/__init__.py" in names and "python/tools/slumbot/session.py" in names
    assert not [n for n in names if "/tests/" in n or not n.endswith(".py")]
    for over, said in ((dict(TRAINER_PYTHON_MODULE="tools.slumbot.job",
                             TRAINER_PYTHON_PACKAGES="tools/slumbot"), "needs TRAINER_MODE=build"),
                       (dict(build, TRAINER_PYTHON_MODULE="tools.slumbot.job"),
                        "TRAINER_PYTHON_PACKAGES is empty"),
                       (dict(build, TRAINER_PYTHON_PACKAGES="tools/slumbot"),
                        "TRAINER_PYTHON_MODULE is not"),
                       (dict(build, TRAINER_PYTHON_MODULE="tools/slumbot/job.py",
                             TRAINER_PYTHON_PACKAGES="tools/slumbot"), "not a module name"),
                       (dict(build, TRAINER_PYTHON_MODULE="x", TRAINER_PYTHON_PACKAGES="../x"),
                        "not a folder of the repo"),
                       (dict(build, TRAINER_PYTHON_MODULE="x", TRAINER_PYTHON_PACKAGES="docs"),
                        "not a Python package")):
        probs = " | ".join(make_settings(tmp_path, **over).problems())
        assert said in probs, (over, probs)



def test_pinned_python_wheels_are_checked(tmp_path):
    eng = tmp_path / "engine"
    eng.mkdir()
    (eng / "Cargo.toml").write_text("[workspace]\n")
    py = dict(TRAINER_MODE="build", TRAINER_CARGO_BIN="search", ENGINE_DIR=str(eng),
              TRAINER_PYTHON_MODULE="tools.valuenet", TRAINER_PYTHON_PACKAGES="tools/valuenet")
    # The repo's file for the cloud machine: every wheel pinned, torch's CPU build first.
    ok = make_settings(tmp_path, TRAINER_PYTHON_REQUIREMENTS="tools/valuenet/requirements-cloud.txt", **py)
    assert ok.problems() == []
    assert ok.TRAINER_PYTHON_INDEXES == ["https://download.pytorch.org/whl/cpu", "https://pypi.org/simple"]
    wheels, wrong = settings.pinned_requirements(ok.python_requirements())
    assert wrong == [] and wheels[0][:2] == ("torch", "2.15.0+cpu")
    names = {w[0] for w in wheels}
    assert {"numpy", "sympy", "networkx", "jinja2", "fsspec", "filelock", "typing-extensions"} <= names
    assert all(len(w[2]) == 1 and len(w[2][0]) == 64 for w in wheels)
    # Off by default: nothing to install.
    assert make_settings(tmp_path, **py).python_requirements() is None
    h = "a" * 64

    def problems(text, **over):
        f = tmp_path / "req.txt"
        f.write_text(text)
        return " | ".join(make_settings(tmp_path, **{**py, "TRAINER_PYTHON_REQUIREMENTS": str(f), **over})
                          .problems())

    assert problems(f"x==1.0 --hash=sha256:{h}  # a comment\ny==2 \\\n  --hash=sha256:{h}\n") == ""
    for text, said in ((f"x>=1.0 --hash=sha256:{h}\n", "not name==version"),
                       ("x==1.0\n", "not name==version"),
                       ("x==1.0 --hash=sha256:abc\n", "not name==version"),
                       (f"x==1.0 --hash=md5:{h[:32]}\n", "not name==version"),
                       (f"--index-url https://example.org/simple\nx==1 --hash=sha256:{h}\n", "no options"),
                       (f"x==1 --hash=sha256:{h}\nX==2 --hash=sha256:{h}\n", "listed twice"),
                       ("# nothing\n", "lists no wheels")):
        assert said in problems(text), (text, problems(text))
    assert "not an https:// index" in problems(f"x==1 --hash=sha256:{h}\n",
                                               TRAINER_PYTHON_INDEXES="http://example.org/simple")
    assert "does not exist" in " | ".join(make_settings(
        tmp_path, **py, TRAINER_PYTHON_REQUIREMENTS=str(tmp_path / "none.txt")).problems())
    no_module = {k: v for k, v in py.items() if k not in ("TRAINER_PYTHON_MODULE", "TRAINER_PYTHON_PACKAGES")}
    assert "TRAINER_PYTHON_MODULE is not" in " | ".join(make_settings(
        tmp_path, **no_module, TRAINER_PYTHON_REQUIREMENTS="tools/valuenet/requirements-cloud.txt").problems())


def test_prices(tmp_path):
    s = make_settings(tmp_path, DISK_SIZE_GB=365, DISK_PRICE_PER_GB_MONTH=0.10)
    assert s.machine_price == 2.0461
    assert s.disk_price_per_hour == pytest.approx(365 * 0.10 / 730)
    # A Spot machine's external IP costs half an on-demand one's (Google, 27 Nov 2026).
    assert s.ip_price == 0.0025
    assert s.price_per_hour == pytest.approx(2.0461 + 0.0025 + 0.05)
    std = make_settings(tmp_path, PROVISIONING="standard")
    assert std.PROVISIONING == "STANDARD" and std.machine_price == 3.7722
    assert std.ip_price == 0.005
    assert s.vcpus() == 64 and make_settings(tmp_path, MACHINE_TYPE="c4a-highmem-64-lssd").vcpus() == 64


def test_disk_price_counts_iops_and_throughput_above_the_baseline(tmp_path):
    base = make_settings(tmp_path, DISK_SIZE_GB=80)
    assert base.DISK_PRICE_PER_GB_MONTH == 0.08
    assert base.disk_price_per_hour == pytest.approx(80 * 0.08 / 730)
    # 400 MiB/s is 260 above the free 140; 3,000 IOPS is the free baseline.
    fast = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_THROUGHPUT_MBPS=400, DISK_IOPS=3000)
    assert fast.disk_price_per_hour == pytest.approx((80 * 0.08 + 260 * 0.04) / 730)
    more = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_IOPS=6000)
    assert more.disk_price_per_hour == pytest.approx((80 * 0.08 + 3000 * 0.005) / 730)
    # Below the baseline costs nothing extra, and other disk types aren't priced that way.
    low = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_THROUGHPUT_MBPS=100)
    assert low.disk_price_per_hour == pytest.approx(base.disk_price_per_hour)
    pd = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_TYPE="pd-balanced", DISK_IOPS=6000)
    assert pd.disk_price_per_hour == pytest.approx(base.disk_price_per_hour)


def test_any_disk_is_priced_from_its_own_size_and_performance(tmp_path):
    # leftovers prices every disk in the project this way, not from this run's settings: Kevin's
    # stopped Phase 6 disk (80 GB, 3,000 IOPS, 400 MiB/s) is $16.80 a month, not $6.40.
    s = make_settings(tmp_path, DISK_SIZE_GB=10)
    assert s.disk_month_price(80, "hyperdisk-balanced", 3000, 400) == pytest.approx(16.80)
    assert s.disk_month_price(80, "hyperdisk-balanced", None, None) == pytest.approx(6.40)
    assert s.disk_month_price(80, "hyperdisk-balanced", 6000, 140) == pytest.approx(21.40)
    assert s.disk_month_price(80, "pd-balanced", 6000, 400) == pytest.approx(6.40)
    kevin = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_THROUGHPUT_MBPS=400)
    assert kevin.disk_month_price(80, "hyperdisk-balanced", 3000, 400) == \
        pytest.approx(kevin.disk_price_per_hour * 730)


def test_hyperdisk_balanced_always_gets_both_iops_and_throughput(tmp_path):
    # 27 Nov 2026: Google refused a create with throughput but no IOPS ("Size, provisioned
    # iops and throughput must be all provided when desired performance is provisioned").
    def flags(s):
        cmd = gce.create_command(s, "us-central1-a", 8563, {}, "/s.sh")
        return [c for c in cmd if c.startswith("--boot-disk-provisioned")]
    kevin = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_THROUGHPUT_MBPS=400)
    assert flags(kevin) == ["--boot-disk-provisioned-iops=3000",
                            "--boot-disk-provisioned-throughput=400"]
    # The 3,000 IOPS are free: the price is what it was ($0.023014 an hour).
    assert kevin.disk_price_per_hour == pytest.approx((80 * 0.08 + 260 * 0.04) / 730)
    assert kevin.disk_price_per_hour == pytest.approx(0.023014, abs=1e-6)
    # Neither set: the free baseline is sent, not Google's larger size-based default.
    plain = make_settings(tmp_path, DISK_SIZE_GB=80)
    assert flags(plain) == ["--boot-disk-provisioned-iops=3000",
                            "--boot-disk-provisioned-throughput=140"]
    assert plain.disk_price_per_hour == pytest.approx(80 * 0.08 / 730)
    iops_only = make_settings(tmp_path, DISK_SIZE_GB=80, DISK_IOPS=6000)
    assert flags(iops_only) == ["--boot-disk-provisioned-iops=6000",
                                "--boot-disk-provisioned-throughput=140"]
    # Other disk types: only what is set.
    pd = make_settings(tmp_path, DISK_TYPE="pd-balanced", MACHINE_TYPE="n2-standard-8")
    assert flags(pd) == []


def test_hyperdisk_balanced_limits_are_checked(tmp_path):
    def disk_problems(**over):
        s = make_settings(tmp_path, DISK_SIZE_GB=80, **over)
        return [p for p in s.problems(for_launch=False) if p.startswith("DISK_")]
    assert disk_problems(DISK_THROUGHPUT_MBPS=400) == []
    assert disk_problems() == []
    # Throughput is at most IOPS/4: 750 MiB/s with 3,000 IOPS.
    assert disk_problems(DISK_THROUGHPUT_MBPS=750) == []
    assert disk_problems(DISK_THROUGHPUT_MBPS=800) == [
        "DISK_THROUGHPUT_MBPS 800: with 3000 IOPS Hyperdisk Balanced takes 140 to 750 MiB/s"]
    assert disk_problems(DISK_THROUGHPUT_MBPS=100) == [
        "DISK_THROUGHPUT_MBPS 100: with 3000 IOPS Hyperdisk Balanced takes 140 to 750 MiB/s"]
    # IOPS: 3,000 to 500 a GB (40,000 on 80 GB).
    assert disk_problems(DISK_IOPS=40000, DISK_THROUGHPUT_MBPS=400) == []
    assert disk_problems(DISK_IOPS=50000, DISK_THROUGHPUT_MBPS=400) == [
        "DISK_IOPS 50000: Hyperdisk Balanced of 80 GB takes 3000 to 40000"]
    # Throughput is at least IOPS/256: an empty one is sent as 140, too little for 50,000.
    big = make_settings(tmp_path, DISK_SIZE_GB=200, DISK_IOPS=50000)
    assert [p for p in big.problems(for_launch=False) if p.startswith("DISK_")] == [
        "DISK_THROUGHPUT_MBPS 140: with 50000 IOPS Hyperdisk Balanced takes 195.312 to 2400 MiB/s"]
    assert disk_problems(DISK_IOPS=2000) == [
        "DISK_IOPS 2000: Hyperdisk Balanced of 80 GB takes 3000 to 40000"]


def test_the_machine_type_limits_the_disk(tmp_path):
    """A C4A takes only so much from Hyperdisk Balanced (Google's per-machine limits): more
    provisioned than that is refused, as it would be paid for and never reached."""
    def disk_problems(machine, **over):
        s = make_settings(tmp_path, MACHINE_TYPE=machine, DISK_SIZE_GB=350, **over)
        return [p for p in s.problems(for_launch=False) if p.startswith("DISK_")]
    # The Phase 8 disk: 1,000 MiB/s needs 4,000 IOPS (at most IOPS/4), and a c4a-*-8 or
    # bigger takes it.
    for machine in ("c4a-highcpu-64", "c4a-standard-64", "c4a-highmem-8", "c4a-highcpu-8-lssd"):
        assert disk_problems(machine, DISK_IOPS=4000, DISK_THROUGHPUT_MBPS=1000) == [], machine
    assert disk_problems("c4a-highcpu-4", DISK_IOPS=4000, DISK_THROUGHPUT_MBPS=1000) == [
        "DISK_THROUGHPUT_MBPS 1000: c4a-highcpu-4 takes at most 800 MiB/s from Hyperdisk "
        "Balanced (the rest would be paid for and not reached)"]
    assert disk_problems("c4a-highcpu-1", DISK_IOPS=30000, DISK_THROUGHPUT_MBPS=300) == [
        "DISK_IOPS 30000: c4a-highcpu-1 takes at most 25000 IOPS from Hyperdisk Balanced (the "
        "rest would be paid for and not reached)"]
    # On a c4a-*-64 one disk's own limits (160,000 IOPS, 2,400 MiB/s) bind first.
    assert disk_problems("c4a-highcpu-64", DISK_IOPS=160000, DISK_THROUGHPUT_MBPS=2400) == []
    # Machines it doesn't know are left to Google.
    assert make_settings(tmp_path, MACHINE_TYPE="n4-standard-2").machine_disk_limits() is None
    assert make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64").machine_disk_limits() == (
        240_000, 4_400)


def test_vm_family_quota_from_the_cloud_quotas_api():
    # A QuotaInfo as the Cloud Quotas API documents it (and gcloud beta quotas info describe
    # prints it as JSON): int64 values come as strings, and an entry with fewer dimensions is
    # the default for the others.
    info = {
        "name": "projects/123/locations/global/services/compute.googleapis.com/quotaInfos/"
                "CPUS-PER-VM-FAMILY-per-project-region",
        "quotaId": "CPUS-PER-VM-FAMILY-per-project-region",
        "metric": "compute.googleapis.com/cpus_per_vm_family",
        "service": "compute.googleapis.com",
        "isPrecise": True,
        "containerType": "PROJECT",
        "dimensions": ["region", "vm_family"],
        "metricDisplayName": "CPUs per VM family",
        "quotaDisplayName": "CPUs per VM Family per project per region",
        "metricUnit": "1",
        "quotaIncreaseEligibility": {"isEligible": True},
        "dimensionsInfos": [
            {"dimensions": {"region": "us-central1", "vm_family": "C4A"},
             "details": {"value": "64"}, "applicableLocations": ["us-central1"]},
            {"dimensions": {"region": "us-central1"}, "details": {"value": "24"},
             "applicableLocations": ["us-central1"]},
            {"dimensions": {"region": "europe-west4", "vm_family": "C4A"},
             "details": {"value": "8"}, "applicableLocations": ["europe-west4"]},
            {"details": {"value": "0"}},
        ],
    }
    q = gce.parse_vm_family_quota(info, "us-central1", "C4A")
    assert q["limit"] == 64 and q["dimensions"]["vm_family"] == "C4A"
    assert gce.parse_vm_family_quota(info, "europe-west4", "c4a")["limit"] == 8
    # A family with no entry of its own gets the region's default, then the global one.
    assert gce.parse_vm_family_quota(info, "us-central1", "N4")["limit"] == 24
    assert gce.parse_vm_family_quota(info, "asia-east1", "C4A")["limit"] == 0
    # A list (gcloud beta quotas info list) with other quotas in it; -1 is no limit.
    other = {"quotaId": "CPUS-per-project-region", "metric": "compute.googleapis.com/cpus",
             "dimensionsInfos": [{"dimensions": {"region": "us-central1"},
                                  "details": {"value": "500"}}]}
    unlimited = dict(info, dimensionsInfos=[{"dimensions": {"region": "us-central1",
                                                            "vm_family": "C4A"},
                                             "details": {"value": -1}}])
    assert gce.parse_vm_family_quota([other, info], "us-central1", "C4A")["limit"] == 64
    assert gce.parse_vm_family_quota([other, unlimited], "us-central1", "C4A")["limit"] == \
        float("inf")
    # Anything else: None, so check says it couldn't read the quota.
    for bad in (None, [], {}, [other], "text", {"metric": gce.VM_FAMILY_METRIC},
                dict(info, dimensionsInfos=[{"dimensions": {"region": "us-central1",
                                                            "vm_family": "C4A"},
                                             "details": {"value": "many"}}]),
                dict(info, dimensionsInfos="?")):
        assert gce.parse_vm_family_quota(bad, "us-central1", "C4A") is None


def elf_header(machine: int) -> bytes:
    return b"\x7fELF" + bytes([2, 1, 1, 0]) + b"\0" * 8 + struct.pack("<HH", 2, machine) + \
        b"\0" * 40


def test_executable_kind(tmp_path):
    cases = {"arm.bin": (elf_header(183), "elf-aarch64"),
             "x86.bin": (elf_header(62), "elf-x86_64"),
             "script": (b"#!/bin/sh\necho\n", "script"),
             "mac.bin": (b"\xcf\xfa\xed\xfe" + b"\0" * 60, "a macOS (Mach-O) program"),
             "junk": (b"hello", "unknown")}
    for name, (data, kind) in cases.items():
        (tmp_path / name).write_bytes(data)
        assert settings.executable_kind(str(tmp_path / name)) == kind
    s = make_settings(tmp_path, TRAINER_PATH=str(tmp_path / "x86.bin"))
    assert any("aarch64" in p for p in s.problems())
    assert make_settings(tmp_path, TRAINER_PATH=str(tmp_path / "arm.bin")).problems() == []


def test_settings_file_in_repo_is_flagged():
    assert not settings.tracked_by_git("/tmp/somewhere/cloud.env")
    example = os.path.join(settings.REPO, "tools", "cloud", "settings.example.env")
    assert settings.tracked_by_git(example)           # a file git would commit
    ignored = os.path.join(settings.REPO, "tools", "cloud", "settings.env")
    assert not settings.tracked_by_git(ignored)       # .gitignore keeps this name out


def test_example_settings_file_loads_and_has_no_secrets():
    path = os.path.join(os.path.dirname(settings.__file__), "settings.example.env")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    assert set(settings.parse_env_file(text)) <= set(settings.SPEC)
    for key in settings.SPEC:
        assert key in text, f"{key} is not documented in settings.example.env"
    assert "@" not in text.replace("@example", "")    # no email addresses


def test_phase6_settings_example(tmp_path):
    """docs/research/runs/phase6/cloud.env.example: it loads, names no project, bucket or
    account, and with a project and bucket filled in has no problems and the planned price."""
    repo = os.path.dirname(os.path.dirname(os.path.dirname(settings.__file__)))
    path = os.path.join(repo, "docs", "research", "runs", "phase6", "cloud.env.example")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = tmp_path / "cloud.env"
    filled.write_text(text.replace("PROJECT=\n", "PROJECT=test-project\n")
                      .replace("BUCKET=\n", "BUCKET=test-bucket\n")
                      .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}"))
    s = settings.load(str(filled), environ={})
    assert s.problems(for_launch=False) == []
    assert s.MACHINE_TYPE == "c4a-highcpu-64" and s.BUDGET_USD == 10
    # $1.445888 + $0.0025 + 80 GB at $0.08 and 260 MiB/s at $0.04 a month.
    assert s.price_per_hour == pytest.approx(1.445888 + 0.0025 + (80 * 0.08 + 260 * 0.04) / 730)
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB


def test_phase8_settings_example(tmp_path):
    """docs/research/runs/phase8/cloud.env.example (B5): it loads, names no project, bucket or
    account, has no cap until Kevin sets one, and with those filled in has no problems, the
    planned disk and price, and room for every stage file trainer.json writes."""
    repo = os.path.dirname(os.path.dirname(os.path.dirname(settings.__file__)))
    folder = os.path.join(repo, "docs", "research", "runs", "phase8")
    with open(os.path.join(folder, "cloud.env.example"), encoding="utf-8") as f:
        text = f.read()
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert values["BUDGET_USD"] == ""
    assert "@" not in text
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200", f"TRAINER_FILES={tables}"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled)
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled.replace("BUDGET_USD=\n", "BUDGET_USD=20\n"))
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == []
    assert s.MACHINE_TYPE == "c4a-highcpu-64" and s.disk_performance == (4000, 1000)
    # $1.445888 + $0.0025 + 350 GB at $0.08, 1,000 IOPS at $0.005 and 860 MiB/s at $0.04 a month.
    assert s.price_per_hour == pytest.approx(
        1.445888 + 0.0025 + (350 * 0.08 + 1000 * 0.005 + 860 * 0.04) / 730)
    assert s.disk_needed_gb() <= s.DISK_SIZE_GB
    # trainer.json: six-max six-lean, the bucket tables where TRAINER_FILES puts them, and a
    # strategy file of 5.9 GB (the plan's) at every stage up to `until`, all inside ARTIFACTS_GB.
    with open(os.path.join(folder, "trainer.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    assert cfg["spec"]["players"] == 6 and cfg["spec"]["menu"] == "six-lean"
    assert cfg["spec"]["abstraction"] == settings.VM_FILES + "/k200"
    stages, at = [], cfg["strategies"]["first"]
    while at < cfg["until"]:
        stages.append(at)
        at *= cfg["strategies"]["factor"]
    stages.append(cfg["until"])
    assert len(stages) == 12 and 5.9 * len(stages) <= s.ARTIFACTS_GB


def test_phase8_calibration_settings_example(tmp_path):
    """docs/research/runs/phase8/cloud-calibration.env.example: cloud.env.example's run, machine
    and disk (the full run carries on from its checkpoint) with the calibration job as the
    trainer. It loads, names no project, bucket or account, has no cap until Kevin sets one,
    ships the job, calibration.json and trainer.json, keeps every result the job writes as an
    artifact and none as a checkpoint, and the job uses only the standard library."""
    import ast
    import fnmatch
    from tools.calibration import job
    repo = os.path.dirname(os.path.dirname(os.path.dirname(settings.__file__)))
    folder = os.path.join(repo, "docs", "research", "runs", "phase8")
    with open(os.path.join(folder, "cloud-calibration.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(folder, "cloud.env.example"), encoding="utf-8") as f:
        full = settings.parse_env_file(f.read())
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert values["BUDGET_USD"] == ""
    assert "@" not in text
    trainer_keys = {"TRAINER_PYTHON_MODULE", "TRAINER_PYTHON_PACKAGES", "TRAINER_CONFIG",
                    "TRAINER_FILES", "ARTIFACT_PATTERNS"}
    assert {k: v for k, v in values.items() if k not in trainer_keys} == \
        {k: v for k, v in full.items() if k not in trainer_keys}
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    trainer = os.path.join(folder, "trainer.json")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200,docs/research/runs/phase8/trainer.json",
                       f"TRAINER_FILES={tables},{trainer}")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={repo}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled)
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled.replace("BUDGET_USD=\n", "BUDGET_USD=20\n"))
    s = settings.load(str(capped), environ={})
    assert s.problems(for_launch=False) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.calibration.job"
    assert s.python_packages() == ["tools/calibration"]
    # calibration.json names trainer.json where TRAINER_FILES puts it; trainer.json the tables.
    refs = settings.bundle_file_refs(os.path.join(folder, "calibration.json"))
    assert refs == [settings.VM_FILES + "/trainer.json"]
    assert settings.bundle_file_refs(trainer) == [settings.VM_FILES + "/k200"]
    # The job's results are artifacts (a new machine gets them back), never checkpoints; the
    # trainer's checkpoint is the one checkpoint; temporary names are neither.
    results = [job.JOB, job.PEAKS, job.TRAIN, job.RESUME, job.ABBA, job.IDENTICAL, job.SIZING,
               job.BR6, job.SUMMARY, job.SUMMARY_MD, "calibration-abba-1-off.json",
               "calibration-abba-2-on.json", "stages.jsonl", "log.jsonl",
               "strategy-16000000.bps", "strategy-4096000000.bps"]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    assert fnmatch.fnmatch(job.CHECKPOINT, s.CHECKPOINT_PATTERN)
    assert sup.is_temporary(f".{job.TRAIN}.tmp") and sup.is_temporary(job.CHECKPOINT + ".tmp")
    with open(job.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)
                for a in n.names}
    imported |= {n.module.split(".")[0] for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    assert imported and imported <= set(sys.stdlib_module_names) | {"__future__"}


def test_phase8_gate1_settings_example(tmp_path):
    """docs/research/runs/phase8/cloud-gate1.env.example: the gate's part 1 as a run of its own
    (its cost and cap count part 1 only) on the calibration's machine, disk speed and prices,
    with the gate job as the trainer. It loads, names no project, bucket or account, has part
    1's $15 of the $55 Kevin approved (refused without a cap), ships the job with the
    calibration's runner, gate.json, the tables and
    the three calibration results gate.json names, reuses exactly the four gate files from
    six-lean-1, keeps every result as an artifact (never a stage file or a response), and the
    job uses only the standard library and the calibration job."""
    import ast
    import fnmatch
    from tools.calibration import job as cal
    from tools.phase8_gate import job
    repo = os.path.dirname(os.path.dirname(os.path.dirname(settings.__file__)))
    folder = os.path.join(repo, "docs", "research", "runs", "phase8")
    with open(os.path.join(folder, "cloud-gate1.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(folder, "cloud-calibration.env.example"), encoding="utf-8") as f:
        calibration = settings.parse_env_file(f.read())
    with open(os.path.join(folder, "gate.json"), encoding="utf-8") as f:
        gate = json.load(f)
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUDGET_USD"] == "15"
    assert values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text
    same = ("REGION", "ZONE", "ZONES", "MACHINE_TYPE", "PROVISIONING", "PREEMPTION_NOTICE_SECONDS",
            "SPOT_PRICE_PER_HOUR", "STANDARD_PRICE_PER_HOUR", "SPOT_IP_PRICE_PER_HOUR",
            "DISK_PRICE_PER_GB_MONTH", "DISK_IOPS_PRICE_PER_MONTH",
            "DISK_THROUGHPUT_PRICE_PER_MONTH", "DISK_TYPE", "DISK_IOPS", "DISK_THROUGHPUT_MBPS",
            "BUDGET_MARGIN_MINUTES", "TRAINER_MODE", "TRAINER_CARGO_BIN", "TRAINER_CARGO_PACKAGE")
    assert {k: values[k] for k in same} == {k: calibration[k] for k in same}
    assert values["RUN_NAME"] != calibration["RUN_NAME"] == "six-lean-1"
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200,docs/", f"TRAINER_FILES={tables},{repo}/docs/")
              .replace(",docs/research/", f",{repo}/docs/research/")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={repo}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled.replace("BUDGET_USD=15\n", "BUDGET_USD=\n"))
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled)
    s = settings.load(str(capped), environ={})
    assert float(s.BUDGET_USD) == 15.0
    assert s.problems(for_launch=False) == []
    assert s.problems(for_launch=True) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.phase8_gate.job"
    assert s.python_packages() == ["tools/phase8_gate", "tools/calibration"]
    # gate.json names the three calibration results where TRAINER_FILES puts them.
    names = {os.path.basename(p.rstrip("/")) for p in s.trainer_files()}
    refs = settings.bundle_file_refs(os.path.join(folder, "gate.json"))
    assert refs == sorted(gate["inputs"].values())
    assert {r[len(settings.VM_FILES) + 1:] for r in refs} | {"k200"} == names
    # The gate files, and only they, from the calibration's run.
    assert s.reuse_artifacts == [{"run": "six-lean-1", "pattern": cal.stage_name(f)}
                                 for f in gate["checkpoints"]["files"]]
    # The results are artifacts (a new machine gets them back), never checkpoints; the reused
    # stage files and the BR6 responses are not artifacts of this run.
    results = [job.JOB, job.PLAN, job.PEAKS, job.IDENTICAL, job.AGREEMENT, job.AIVAT, job.G1,
               job.G1_REPEAT, job.REVERSED, job.SUMMARY, job.SUMMARY_MD,
               job.g2_name(64_000_000, False), job.g2_name(1_024_000_000, True),
               job.g3_name(16_000_000, 1, 0), job.g3_name(1_024_000_000, 2, 5)]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for name in ("strategy-16000000.bps", "response.bps", "stages.jsonl"):
        assert not any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
    assert sup.is_temporary(f".{job.SUMMARY}.tmp")
    with open(job.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    assert "tools.calibration.job" in imported
    assert {m.split(".")[0] for m in imported - {"tools.calibration.job"}} <= \
        set(sys.stdlib_module_names) | {"__future__"}


def test_phase8_gate2_settings_example(tmp_path):
    """docs/research/runs/phase8/cloud-gate2.env.example: the gate's part 2 (G4) as a run of its
    own on part 1's machine, prices and disk, with part 2's $40 of the $55 (refused without a
    cap). It ships the app and the tools B0 is played with, installs only treys (pinned), the
    tables and the stages.jsonl gate2.json names, reuses exactly the certified file, keeps every
    result and the bindings as artifacts (never the file), its memory fits the machine, and the
    job uses only the standard library and the gate's and calibration's jobs."""
    import ast
    import fnmatch
    from tools.calibration import job as cal
    from tools.phase8_gate import g4
    repo = os.path.dirname(os.path.dirname(os.path.dirname(settings.__file__)))
    folder = os.path.join(repo, "docs", "research", "runs", "phase8")
    with open(os.path.join(folder, "cloud-gate2.env.example"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(folder, "cloud-gate1.env.example"), encoding="utf-8") as f:
        part1 = settings.parse_env_file(f.read())
    with open(os.path.join(folder, "gate2.json"), encoding="utf-8") as f:
        gate2 = json.load(f)
    values = settings.parse_env_file(text)
    assert set(values) <= set(settings.SPEC)
    assert values["PROJECT"] == "" and values["BUDGET_USD"] == "40"
    assert float(values["BUDGET_USD"]) + float(part1["BUDGET_USD"]) == 55.0
    assert values["BUCKET"] == "" and values["SERVICE_ACCOUNT"] == ""
    assert "@" not in text and "\u2014" not in text
    same = ("REGION", "ZONE", "ZONES", "MACHINE_TYPE", "PROVISIONING", "PREEMPTION_NOTICE_SECONDS",
            "SPOT_PRICE_PER_HOUR", "STANDARD_PRICE_PER_HOUR", "SPOT_IP_PRICE_PER_HOUR",
            "DISK_PRICE_PER_GB_MONTH", "DISK_IOPS_PRICE_PER_MONTH",
            "DISK_THROUGHPUT_PRICE_PER_MONTH", "DISK_SIZE_GB", "DISK_TYPE", "DISK_IOPS",
            "DISK_THROUGHPUT_MBPS", "BUDGET_MARGIN_MINUTES", "TRAINER_MODE", "TRAINER_CARGO_BIN",
            "TRAINER_CARGO_PACKAGE", "CHECKPOINT_PATTERN", "KEEP_CHECKPOINTS")
    assert {k: values[k] for k in same} == {k: part1[k] for k in same}
    assert values["RUN_NAME"] == "six-lean-1-gate2" != part1["RUN_NAME"]
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r")
    filled = (text.replace("PROJECT=\n", "PROJECT=test-project\n")
              .replace("BUCKET=\n", "BUCKET=test-bucket\n")
              .replace("TRAINER_FILES=~/abstraction/k200,docs/", f"TRAINER_FILES={tables},{repo}/docs/")
              .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={repo}/docs/"))
    uncapped = tmp_path / "uncapped.env"
    uncapped.write_text(filled.replace("BUDGET_USD=40\n", "BUDGET_USD=\n"))
    assert settings.load(str(uncapped), environ={}).problems(for_launch=False) == [
        "BUDGET_USD is not set (the hard cap is required)"]
    capped = tmp_path / "cloud.env"
    capped.write_text(filled)
    s = settings.load(str(capped), environ={})
    assert float(s.BUDGET_USD) == 40.0
    assert s.problems(for_launch=False) == []
    assert s.problems(for_launch=True) == []
    assert s.TRAINER_PYTHON_MODULE == "tools.phase8_gate.g4"
    assert s.python_packages() == ["app", "tools"]
    pins, wrong = settings.pinned_requirements(s.python_requirements())
    assert wrong == [] and [(n, v) for n, v, _h in pins] == [("treys", "0.1.8")]
    assert list(s.TRAINER_PYTHON_INDEXES) == ["https://pypi.org/simple"]
    # The scripts gate2.json runs, and the job, are in what is shipped.
    shipped = {name for name, _src in control.python_file_list(s)}
    for script in gate2["scripts"].values():
        assert f"python/{script}" in shipped
    for name in ("python/tools/phase8_gate/g4.py", "python/tools/phase8_gate/job.py",
                 "python/tools/calibration/job.py", "python/tools/simulate.py",
                 "python/app/poker/advice.py", "python/app/state/model.py"):
        assert name in shipped, name
    assert not any("/tests/" in n for n in shipped)
    # gate2.json names stages.jsonl where TRAINER_FILES puts it.
    names = {os.path.basename(p.rstrip("/")) for p in s.trainer_files()}
    refs = settings.bundle_file_refs(os.path.join(folder, "gate2.json"))
    assert refs == [gate2["inputs"]["stages"]]
    assert {r[len(settings.VM_FILES) + 1:] for r in refs} | {"k200"} == names
    # The certified file, and only it, from the calibration's run.
    assert s.reuse_artifacts == [{"run": "six-lean-1",
                                  "pattern": cal.stage_name(gate2["checkpoints"]["certified"])}]
    # The results and the bindings are artifacts, never checkpoints; the reused file and the
    # scratch folder's files are not artifacts of this run.
    results = [g4.JOB, g4.PLAN, g4.MEMORY, g4.BINDINGS, g4.module_name(gate2), g4.SIZE, g4.GATE,
               g4.REPEAT, g4.ONE, g4.SUMMARY, g4.SUMMARY_MD, g4.table_name(8501, "heldout"),
               g4.table_name(8551, "wildcards"), g4.table_name(8501, "mixed")]
    for name in results:
        assert any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
        assert not fnmatch.fnmatch(name, s.CHECKPOINT_PATTERN), name
    for name in ("strategy-1024000000.bps", "report.json", "save.json", "stages.jsonl",
                 "pokerscribe_engine.abi3.so"):
        assert not any(fnmatch.fnmatch(name, p) for p in s.artifact_patterns), name
    assert sup.is_temporary(f".{g4.SUMMARY}.tmp")
    # The machine's memory holds what the job needs, as TRAINER_MEMORY_GB says.
    need = g4.memory_need(gate2)
    assert need["need_gb"] <= float(s.TRAINER_MEMORY_GB) <= 0.9 * s.machine_memory_gb()
    with open(g4.__file__, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module and n.level == 0}
    ours = {"tools.calibration.job", "tools.phase8_gate.job"}
    assert ours <= imported
    assert {m.split(".")[0] for m in imported - ours} <= \
        set(sys.stdlib_module_names) | {"__future__"}


# --- checkpoint names, restore, retention --------------------------------------------------------

def test_checkpoint_object_round_trip():
    obj = checkpoint_object(42, 1795738515.9, "blue-print.v2.ckpt")
    assert obj == "checkpoints/00000042-20261127T001515Z-blue-print.v2.ckpt"
    c = parse_checkpoint_object(obj, 7)
    assert c.seq == 42 and c.name == "blue-print.v2.ckpt" and c.size == 7
    assert c.written_at == 1795738515.0
    assert parse_checkpoint_object("checkpoints/junk") is None
    assert parse_checkpoint_object("logs/00000001-20261127T001515Z-x") is None


def rc(seq, t, name="b.ckpt"):
    return RemoteCheckpoint(checkpoint_object(seq, t, name), seq, float(int(t)), name, 10)


def test_plan_restore():
    remote = [rc(1, 1000), rc(2, 2000), rc(3, 3000)]
    assert plan_restore([], []) is None
    assert plan_restore([], remote).seq == 3                     # new machine: newest
    assert plan_restore([("b.ckpt", 2500.7)], remote).seq == 3   # the bucket is newer
    assert plan_restore([("b.ckpt", 3000.9)], remote) is None    # the same save
    assert plan_restore([("b.ckpt", 3600.0)], remote) is None    # the disk is newer: keep it
    assert plan_restore([("b.ckpt", 10.0)], []) is None


def test_retention_keeps_the_newest():
    remote = [rc(i, 1000 * i) for i in (5, 1, 3, 4, 2)]
    assert [c.seq for c in retention(remote, 3)] == [2, 1]
    assert retention(remote[:2], 3) == []
    assert [c.seq for c in retention(remote, 0)] == [4, 3, 2, 1]   # never keeps fewer than 1


def test_local_checkpoints_skip_temporary_files(tmp_path):
    for name in ("a.ckpt", "a.ckpt.tmp", ".hidden.ckpt", "b.ckpt", "notes.txt", "c.ckpt.part"):
        (tmp_path / name).write_text("x")
    os.mkdir(tmp_path / "dir.ckpt")
    assert [n for n, _ in sup.local_checkpoints(str(tmp_path), "*.ckpt")] in (
        ["a.ckpt", "b.ckpt"], ["b.ckpt", "a.ckpt"])
    assert sup.local_checkpoints(str(tmp_path / "missing"), "*") == []


# --- cost ----------------------------------------------------------------------------------------

def test_run_cost():
    sessions = [
        {"session": "a", "started_at": 0.0, "last_seen_at": 3600.0, "machine_per_hour": 2.0,
         "ip_per_hour": 0.01},
        {"session": "b", "started_at": 7200.0, "last_seen_at": 7300.0, "machine_per_hour": 2.0,
         "ip_per_hour": 0.01},
    ]
    # a: closed, 1 h + 120 s tail; b: live, until now = 10800 (1 h)
    c = run_cost(sessions, now=10800.0, live_id="b", tail=120.0, disk_per_hour=0.1)
    assert c["machine_hours"] == pytest.approx(1 + 120 / 3600 + 1)
    assert c["machine_usd"] == pytest.approx(2.0 * c["machine_hours"])
    assert c["disk_usd"] == pytest.approx(0.1 * 3)            # the disk exists from 0 to now
    assert c["total_usd"] == pytest.approx(c["machine_usd"] + c["ip_usd"] + c["disk_usd"])
    assert run_cost([], now=5.0)["total_usd"] == 0.0


def test_estimate_cost_adds_time_since_the_last_report(tmp_path):
    s = make_settings(tmp_path)
    status = {"updated_at": 1000.0, "cost": {"total_usd": 5.0}}
    running = {"status": "RUNNING", "last_start_at": 500.0}
    assert control.estimate_cost(status, running, 1000.0 + 3600, s) == \
        pytest.approx(5.0 + s.price_per_hour)
    # a new boot that has not reported yet: from its start
    rebooted = {"status": "RUNNING", "last_start_at": 2000.0}
    assert control.estimate_cost(status, rebooted, 2000.0 + 1800, s) == \
        pytest.approx(5.0 + s.price_per_hour / 2)
    stopped = {"status": "TERMINATED", "last_start_at": 500.0}
    assert control.estimate_cost(status, stopped, 1000.0 + 3600, s) == \
        pytest.approx(5.0 + s.disk_price_per_hour)
    assert control.estimate_cost(None, None, 99.0, s) == 0.0
    assert control.run_seconds_left(0.0, s) == int(40 / s.price_per_hour * 3600)
    assert control.run_seconds_left(41.0, s) == 0


def test_estimate_cost_counts_a_boot_no_report_covers(tmp_path):
    # Phase 6 calibration, 27 Nov 2026: the setup failed before the supervisor started, the
    # machine ran 51 minutes with no report, and once it was stopped the estimate said $0.
    s = make_settings(tmp_path)
    p, d = s.price_per_hour, s.disk_price_per_hour
    stopped = {"status": "TERMINATED", "last_start_at": 1000.0, "last_stop_at": 4600.0}
    assert control.estimate_cost(None, stopped, 8200.0, s) == pytest.approx(p + d)
    earlier = {"updated_at": 900.0, "cost": {"total_usd": 5.0}}      # an earlier boot's report
    assert control.estimate_cost(earlier, stopped, 8200.0, s) == pytest.approx(5.0 + p + d)
    # recorded in the bucket (record_unreported_boot): counted once, and still after the
    # machine is deleted
    rec = {"started_at": 1000.0, "ended_at": 4600.0, "recorded_at": 5000.0,
           "machine_per_hour": s.machine_price, "ip_per_hour": s.ip_price, "disk_per_hour": d}
    assert control.boot_cost(rec) == pytest.approx(p)
    assert control.estimate_cost(None, stopped, 8200.0, s, [rec]) == pytest.approx(p + d)
    assert control.estimate_cost(None, None, 8200.0, s, [rec]) == pytest.approx(p)
    assert control.estimate_cost(earlier, None, 8200.0, s, [rec]) == pytest.approx(5.0 + p)
    # a later supervisor's report includes it (it reads the whole ledger)
    later = {"updated_at": 6000.0, "cost": {"total_usd": 7.0}}
    assert control.estimate_cost(later, None, 8200.0, s, [rec]) == pytest.approx(7.0)
    # a boot that reported is left as before: the report, then the disk
    reported = {"updated_at": 4500.0, "cost": {"total_usd": 5.0}}
    assert control.estimate_cost(reported, stopped, 4500.0 + 3600, s) == pytest.approx(5.0 + d)


def test_a_session_closed_from_the_laptop_ends_where_it_says():
    rec = {"session": "unreported-1-0", "started_at": 0.0, "last_seen_at": 3600.0,
           "ended_at": 3600.0, "machine_per_hour": 2.0, "ip_per_hour": 0.0}
    c = run_cost([rec], now=7200.0, tail=120.0)
    assert c["machine_hours"] == pytest.approx(1.0)          # no tail added
    assert c["machine_usd"] == pytest.approx(2.0)


def test_lockfile_problem_needs_a_lockfile_and_cargo(tmp_path, monkeypatch):
    eng = cargo_workspace(tmp_path / "a", ["blueprint"], lock=False)
    assert control.lockfile_problem(str(eng)) is None          # no lockfile: built unlocked
    eng = cargo_workspace(tmp_path / "b", ["blueprint"])
    assert control.lockfile_problem(str(eng)) is None          # it matches
    add_crate(eng, "search")
    lock = (eng / "Cargo.lock").read_text()
    problem = control.lockfile_problem(str(eng))
    assert problem and "doesn't match the workspace" in problem and "git pull" in problem
    assert (eng / "Cargo.lock").read_text() == lock            # the check changes nothing
    monkeypatch.setattr(control, "cargo_command", lambda: None)
    assert control.lockfile_problem(str(eng)) is None          # no cargo here: not checked


# --- progress ------------------------------------------------------------------------------------

def test_parse_progress_and_rate():
    assert sup.parse_progress('{"iterations": 5, "x": 1}') == {"iterations": 5, "x": 1}
    for line in ("iterations=5", '{"iterations": "5"}', '{"iterations": true}', "{bad json}",
                 '["iterations"]', ""):
        assert sup.parse_progress(line) is None
    r = sup.Rate(window=100)
    assert r.per_second() is None
    for t in range(0, 300, 10):
        r.add(float(t), t * 50.0)
    assert r.per_second() == pytest.approx(50.0)
    assert r.samples[0][0] >= 190 - 10
    r.add(400.0, 10.0)                       # resumed from an older checkpoint
    assert r.per_second() is None


# --- stores --------------------------------------------------------------------------------------

def test_parse_ls_long():
    text = """      2276224  2026-11-26T19:25:17Z  gs://b/runs/r/checkpoints/00000001-20261126T192517Z-x.ckpt
                                 gs://b/runs/r/checkpoints/sub/
           12  2026-11-26T19:25:18Z  gs://b/runs/r/checkpoints/00000002-20261126T192518Z-x.ckpt
TOTAL: 2 objects, 2276236 bytes (2.17MiB)
"""
    assert sup.parse_ls_long(text, "gs://b/runs/r/") == [
        ("checkpoints/00000001-20261126T192517Z-x.ckpt", 2276224),
        ("checkpoints/00000002-20261126T192518Z-x.ckpt", 12)]
    timed = sup.parse_ls_long_times(text, "gs://b/runs/r/")
    assert [t for _, _, t in timed] == [1795721117.0, 1795721118.0]   # 2026-11-26T19:25:17Z
    assert sup.parse_listed_time("2026-11-27T21:30:01Z") == 1795815001.0
    assert sup.parse_listed_time("2026-11-27T21:30:01.250000+00:00") == 1795815001.25
    assert sup.parse_listed_time("yesterday") is None


def exercise_store(store, tmp_path):
    assert store.get_bytes("status.json") is None
    assert store.stat("status.json") is None
    assert store.list("checkpoints/") == []
    store.put_bytes("status.json", b'{"a": 1}')
    assert sup.read_json(store, "status.json") == {"a": 1}
    size, written = store.stat("status.json")
    assert size == 8 and abs(written - time.time()) < 5
    f = tmp_path / "data.bin"
    f.write_bytes(b"x" * 1000)
    store.put_file("checkpoints/00000001-20261126T192517Z-x.ckpt", str(f))
    store.put_file("checkpoints/00000002-20261126T192518Z-x.ckpt", str(f))
    assert store.list("checkpoints/") == [
        ("checkpoints/00000001-20261126T192517Z-x.ckpt", 1000),
        ("checkpoints/00000002-20261126T192518Z-x.ckpt", 1000)]
    out = tmp_path / "back.bin"
    store.get_file("checkpoints/00000002-20261126T192518Z-x.ckpt", str(out))
    assert out.read_bytes() == b"x" * 1000
    store.delete("checkpoints/00000001-20261126T192517Z-x.ckpt")
    store.delete("checkpoints/never-there")          # no error
    assert [n for n, _ in store.list("checkpoints/")] == [
        "checkpoints/00000002-20261126T192518Z-x.ckpt"]
    with pytest.raises(sup.StoreError):
        store.get_file("checkpoints/missing", str(tmp_path / "nope"))


def test_local_store(tmp_path):
    exercise_store(LocalStore(str(tmp_path / "bucket")), tmp_path)


def test_gcs_store_through_fake_gcloud(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_GCS_ROOT", str(tmp_path / "gcs"))
    os.makedirs(tmp_path / "gcs")
    store = GcsStore("gs://test-bucket/runs/r", gcloud=[sys.executable, FAKE_GCLOUD])
    exercise_store(store, tmp_path)
    assert (tmp_path / "gcs" / "test-bucket" / "runs" / "r" / "status.json").exists()
    calls = (tmp_path / "gcs" / "calls.log").read_text().splitlines()
    assert "storage cp - gs://test-bucket/runs/r/status.json" in calls


def test_gcs_store_reports_real_errors(tmp_path):
    bad = tmp_path / "gcloud"
    bad.write_text("#!/bin/sh\necho 'ERROR: (gcloud.storage) 403 permission denied' >&2\nexit 1\n")
    bad.chmod(0o755)
    store = GcsStore("gs://b/runs/r", gcloud=[str(bad)])
    with pytest.raises(sup.StoreError, match="403"):
        store.get_bytes("status.json")
    with pytest.raises(sup.StoreError, match="403"):
        store.list("checkpoints/")
    with pytest.raises(sup.StoreError, match="403"):
        store.stat("status.json")
    with pytest.raises(ValueError):
        GcsStore("/not/a/bucket")


def fake_gcloud_script(tmp_path, name, cat_err, ls_err):
    """A gcloud whose `storage cat` and `storage ls` fail with these messages."""
    script = tmp_path / name
    script.write_text("#!/bin/sh\n"
                      f"case \"$2\" in cat) echo '{cat_err}' >&2;; ls) echo '{ls_err}' >&2;; esac\n"
                      "exit 1\n")
    script.chmod(0o755)
    return str(script)


def test_gcs_store_stat_trusts_only_matched_no_objects(tmp_path):
    # PR 46 review: stat() checks a read of status.json that found nothing, and it took any
    # answer matching _NOT_FOUND ("not found", "404") as "not listed", the same loose match that
    # made a failed read look like a missing report on 27 Nov 2026.
    for i, err in enumerate(["ERROR: (gcloud.storage.ls) HTTPError 404: Not Found",
                             "ERROR: (gcloud.storage.ls) gs://b not found: 404.",
                             "ERROR: (gcloud.storage.ls) the resource does not exist"]):
        store = GcsStore("gs://b/runs/r",
                         gcloud=[fake_gcloud_script(tmp_path, f"g{i}", "not found", err)])
        with pytest.raises(sup.StoreError, match="list status.json"):
            store.stat("status.json")
        status, how = control.load_status(store)
        assert status is None and how["state"] == "unknown", how
    missing = "ERROR: (gcloud.storage.ls) One or more URLs matched no objects."
    store = GcsStore("gs://b/runs/r",
                     gcloud=[fake_gcloud_script(tmp_path, "g9", missing, missing)])
    assert store.stat("status.json") is None
    assert control.load_status(store)[1]["state"] == "missing"
    # list() and get_bytes() keep their match: a folder or object not there yet is no error
    assert store.list("checkpoints/") == [] and store.get_bytes("status.json") is None


# --- gcloud commands -----------------------------------------------------------------------------

def test_duration_and_times():
    assert gce.duration(0) == "0s"
    assert gce.duration(59) == "59s"
    assert gce.duration(3600 * 26 + 61) == "1d2h1m1s"
    assert gce.parse_time("2026-11-26T15:30:00.123-08:00") == pytest.approx(1795735800.123)
    assert gce.parse_time("2026-11-26T23:30:00Z") == pytest.approx(1795735800.0)
    assert gce.parse_time(None) is None and gce.parse_time("garbage") is None


def test_create_command_spot(tmp_path):
    s = make_settings(tmp_path)
    md = control.instance_metadata(s, "abc123")
    cmd = gce.create_command(s, "us-central1-b", 7200, md, "/x/startup.sh")
    assert cmd[:5] == ["beta", "compute", "instances", "create", "ps-hu-test"]
    for flag in ("--zone=us-central1-b", "--machine-type=c4a-highcpu-64",
                 "--provisioning-model=SPOT", "--instance-termination-action=STOP",
                 "--max-run-duration=2h", "--image-family=debian-12-arm64",
                 "--image-project=debian-cloud", "--boot-disk-size=200GB",
                 "--boot-disk-type=hyperdisk-balanced", "--scopes=storage-rw",
                 "--labels=pscloud-run=hu-test", "--preemption-notice-duration=120s",
                 "--boot-disk-provisioned-iops=3000", "--boot-disk-provisioned-throughput=140",
                 "--metadata-from-file=startup-script=/x/startup.sh"):
        assert flag in cmd, flag
    meta = next(c for c in cmd if c.startswith("--metadata="))
    assert "pscloud-store=gs://test-bucket/runs/hu-test" in meta
    assert "pscloud-bundle-version=abc123" in meta
    assert "pscloud-budget-usd=40.00" in meta
    assert not any(c.startswith("--service-account") for c in cmd)
    assert "--no-address" not in cmd


def test_create_command_standard_and_options(tmp_path):
    s = make_settings(tmp_path, PROVISIONING="STANDARD", SERVICE_ACCOUNT="trainer-sa-name",
                      EXTERNAL_IP="false", DISK_IOPS=6000, DISK_THROUGHPUT_MBPS=600,
                      SUBNET="sub-1")
    cmd = gce.create_command(s, "us-central1-a", 90, {"k": "v"}, "/s.sh")
    assert cmd[0] == "compute"                              # no beta without Spot notice
    assert "--provisioning-model=STANDARD" in cmd
    assert "--max-run-duration=1m30s" in cmd
    assert "--instance-termination-action=STOP" in cmd      # needed by --max-run-duration
    assert not any(c.startswith("--preemption-notice") for c in cmd)
    for flag in ("--service-account=trainer-sa-name", "--no-address",
                 "--boot-disk-provisioned-iops=6000", "--boot-disk-provisioned-throughput=600",
                 "--subnet=sub-1"):
        assert flag in cmd
    s0 = make_settings(tmp_path, PREEMPTION_NOTICE_SECONDS=0)
    assert gce.create_command(s0, "us-central1-a", 90, {}, "/s.sh")[0] == "compute"
    with pytest.raises(ValueError):
        gce.metadata_arg({"k": "a,b"})


def test_gcloud_adds_project_and_dry_run_prints():
    seen = []
    g = gce.Gcloud("p1", runner=lambda args: (seen.append(args) or (0, '{"a": 1}', "")))
    assert g(["compute", "instances", "list"], json_out=True) == {"a": 1}
    assert seen[0] == ["compute", "instances", "list", "--project", "p1", "--format", "json"]
    printed = []
    d = gce.Gcloud("p1", dry_run=True, echo=printed.append,
                   runner=lambda a: pytest.fail("a dry run ran gcloud"))
    assert d(["compute", "instances", "list"], json_out=True, mutating=False) == []
    d(["compute", "instances", "delete", "x", "--quiet"])
    assert printed == ["would run: gcloud compute instances delete x --quiet --project p1"]
    err = gce.Gcloud("p", runner=lambda a: (1, "", "ZONE_RESOURCE_POOL_EXHAUSTED: no room"))
    with pytest.raises(gce.GcloudError) as e:
        err(["compute", "instances", "start", "x"])
    assert e.value.stockout and not e.value.quota


def test_preempted_since():
    ops = [{"operationType": "compute.instances.preempted",
            "targetLink": "https://x/zones/z/instances/ps-hu-test", "insertTime": "2026-11-26T10:00:00Z"},
           {"operationType": "compute.instances.preempted",
            "targetLink": "https://x/zones/z/instances/other", "insertTime": "2026-11-26T12:00:00Z"}]
    g = gce.Gcloud("p", runner=lambda a: (0, json.dumps(ops), ""))
    t = gce.parse_time("2026-11-26T10:00:00Z")
    assert gce.preempted_since(g, "ps-hu-test", "z", t - 3600) == t
    assert gce.preempted_since(g, "ps-hu-test", "z", t + 3600) is None   # before the last start
    assert gce.preempted_since(g, "nobody", "z", None) is None


# --- the recovery decision -----------------------------------------------------------------------

def snap(**over):
    base = {"now": 10000.0, "instance": {"name": "ps-hu-test", "zone": "us-central1-a",
                                         "status": "TERMINATED", "last_start_at": 5000.0},
            "status": None, "state": None, "stop_requested": False,
            "restarts": {"events": []}, "checkpoints": [], "preempted_at": 9000.0, "cost": 1.0}
    base.update(over)
    return base


def test_decide(tmp_path):
    s = make_settings(tmp_path, ZONES="us-central1-a,us-central1-b", MAX_RESTARTS=2)
    running = {"name": "x", "zone": "us-central1-a", "status": "RUNNING"}
    table = [
        (snap(), "start"),
        (snap(instance=running), "wait"),
        (snap(instance=dict(running, status="STOPPING")), "wait"),
        (snap(state={"state": "done", "detail": "finished"}), "finished"),
        (snap(state={"state": "failed", "detail": "x"}, instance=running), "finished"),
        (snap(stop_requested=True), "finished"),
        (snap(cost=39.9), "give-up"),                        # inside the margin
        (snap(restarts={"events": [{"counted": True}, {"counted": True}]}), "give-up"),
        (snap(restarts={"events": [{"counted": False}] * 5}), "start"),   # resumes don't count
        (snap(instance=None), "create"),
        (snap(preempted_at=None), "give-up"),                # stopped by something else
        (snap(instance=dict(running, status="SUSPENDED")), "give-up"),
    ]
    for sn, want in table:
        assert control.decide(sn, s)[0] == want, (sn, control.decide(sn, s))
    assert control.decide(snap(), s, failed_starts=3)[0] == "recreate"
    one_zone = make_settings(tmp_path)
    assert control.decide(snap(), one_zone, failed_starts=9)[0] == "start"
    anystop = make_settings(tmp_path, RESTART_ANY_STOP="true")
    assert control.decide(snap(preempted_at=None), anystop)[0] == "start"


def test_decide_starts_nothing_while_the_report_cant_be_read(tmp_path):
    # PR 46 review: with status.json unread, the cost leaves out everything the reports
    # counted, so a start or a new machine on that poll got --max-run-duration for budget
    # already spent. It waits for a read instead.
    s = make_settings(tmp_path)
    for st in ("unreadable", "unknown"):
        r = read(st, 4000.0 if st == "unreadable" else None)
        for sn in (snap(status_read=r), snap(instance=None, status_read=r),
                   snap(status_read=r, cost=39.9)):
            action, why = control.decide(sn, s)
            assert action == "wait" and "not starting a machine" in why, (st, action, why)
        assert control.decide(snap(status_read=r), s, failed_starts=9)[0] == "wait"
    assert control.decide(snap(status_read=read("missing")), s)[0] == "start"
    assert control.decide(snap(status_read=read("ok")), s)[0] == "start"
    assert control.decide(snap(instance=None, status_read=read("missing")), s)[0] == "create"
    # what comes first is unchanged: a finished run, a stop, a running machine
    running = {"name": "x", "zone": "us-central1-a", "status": "RUNNING"}
    r = read("unknown")
    assert control.decide(snap(status_read=r, stop_requested=True), s)[0] == "finished"
    assert control.decide(snap(status_read=r, state={"state": "done"}), s)[0] == "finished"
    assert control.decide(snap(status_read=r, instance=running), s)[0] == "wait"


# --- the bundle ----------------------------------------------------------------------------------

def test_bundle_copy_mode(tmp_path):
    s = make_settings(tmp_path, TRAINER_ARGS="--threads 64 --name 'a b'")
    a, b = tmp_path / "a", tmp_path / "b"
    m1 = control.build_bundle(s, str(a))
    m2 = control.build_bundle(s, str(b))
    assert m1["version"] == m2["version"] and len(m1["version"]) == 16
    assert sorted(m1["files"]) == ["config/train.json", "run.json", "supervisor.py", "trainer"]
    run = json.loads((a / "run.json").read_text())
    assert run["trainer"] == ["/opt/pscloud/bundle/trainer"]
    assert run["config"] == "/opt/pscloud/bundle/config/train.json"
    assert run["trainer_args"] == ["--threads", "64", "--name", "a b"]
    assert run["store"] == "gs://test-bucket/runs/hu-test"
    assert run["budget_usd"] == 40.0 and run["machine_per_hour"] == 2.0461
    assert run["power_off"] == ["systemctl", "poweroff"] and run["gce_metadata"]
    sup.check_run_config(run)
    assert set(run) - {"format"} <= set(sup.DEFAULTS)
    (tmp_path / "train.json").write_text('{"iterations": 11}\n')
    assert control.build_bundle(s, str(tmp_path / "c"))["version"] != m1["version"]


def test_bundle_build_mode(tmp_path):
    eng = tmp_path / "engine"
    (eng / "crates" / "x" / "src").mkdir(parents=True)
    (eng / "Cargo.toml").write_text("[workspace]\n")
    (eng / "crates" / "x" / "src" / "main.rs").write_text("fn main() {}\n")
    (eng / "target" / "release").mkdir(parents=True)
    (eng / "target" / "release" / "big").write_bytes(b"x" * 1000)
    s = make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="blueprint",
                      ENGINE_DIR=str(eng))
    assert s.problems() == []
    m = control.build_bundle(s, str(tmp_path / "bundle"))
    assert m["mode"] == "build" and m["cargo_bin"] == "blueprint" and m["has_lock"] is False
    data = (tmp_path / "bundle" / "engine-src.tar.gz").read_bytes()
    names = tarfile.open(fileobj=io.BytesIO(gzip.decompress(data))).getnames()
    assert sorted(names) == ["engine/Cargo.toml", "engine/crates/x/src/main.rs"]
    assert control.engine_tarball(str(eng)) == data            # the same bytes every time
    assert m["version"] == control.build_bundle(s, str(tmp_path / "again"))["version"]


# --- watch ---------------------------------------------------------------------------------------

def test_format_watch(tmp_path):
    s = make_settings(tmp_path)
    now = 100000.0
    status = {
        "updated_at": now - 25, "stop_reason": None,
        "trainer": {"state": "running", "started_at": now - 7800, "resumed": True, "crashes": 0},
        "progress": {"iterations": 1_234_567_000, "target_iterations": 10_000_000_000,
                     "iterations_per_second": 152_000.0, "updated_at": now - 30},
        "memory": {"trainer_rss_bytes": 41.2e9, "trainer_peak_bytes": 42e9,
                   "total_bytes": 503.8e9, "available_bytes": 458.8e9},
        "checkpoints": {"last_written_at": now - 240, "last_written_name": "blueprint.ckpt",
                        "last_written_bytes": 5.5e9, "last_uploaded_at": now - 180,
                        "upload_failures": 0},
        "cost": {"total_usd": 8.41, "machine_usd": 8.2, "ip_usd": 0.06, "disk_usd": 0.15},
    }
    inst = {"name": "ps-hu-test", "zone": "us-central1-a", "status": "RUNNING",
            "machine_type": "c4a-highmem-64", "provisioning": "SPOT", "last_start_at": now - 8000}
    sn = {"now": now, "instance": inst, "status": status, "state": None, "stop_requested": False,
          "restarts": {"events": [{"at": now - 9000, "action": "start", "zone": "us-central1-a",
                                   "why": "preempted", "counted": True}]},
          "checkpoints": [rc(1, 1), rc(2, 2), rc(3, 3)], "preempted_at": None,
          "cost": control.estimate_cost(status, inst, now, s)}
    text = "\n".join(control.format_watch(sn, s))
    for want in ("RUNNING for 2 h 13 min", "running (resumed)", "1,234,567,000 iterations",
                 "12.3%", "152,000 per second", "about 16 h", "trainer 41.2 GB (peak 42.0 GB)",
                 "machine 45.0 of 503.8 GB", "written 4 min ago", "uploaded 3 min ago",
                 "3 in the bucket", "cap $40.00", "restarts    1 of 10", "report      25 s ago"):
        assert want in text, (want, text)
    assert "WARNING" not in text
    quiet = dict(sn, status=dict(status, updated_at=now - 3600))
    assert "WARNING" in "\n".join(control.format_watch(quiet, s))
    empty = {"now": now, "instance": None, "status": None, "state": None,
             "stop_requested": False, "restarts": {"events": []}, "checkpoints": [],
             "preempted_at": None, "cost": 0.0}
    assert "none" in "\n".join(control.format_watch(empty, s))


def read(state, listed_at=None):
    return {"state": state, "listed_at": listed_at, "error": None if state == "ok" else "x"}


def test_a_report_that_couldnt_be_read_is_not_a_silent_machine(tmp_path):
    # Phase 6 calibration, 27 Nov 2026, at 78 minutes: one read of status.json found nothing
    # while the bucket listed it written seconds before. watch warned of a silent machine.
    s = make_settings(tmp_path)
    now = 100000.0
    inst = {"name": "ps-hu-test", "zone": "us-central1-a", "status": "RUNNING",
            "machine_type": "c4a-highcpu-64", "provisioning": "SPOT",
            "last_start_at": now - 78 * 60}
    sn = {"now": now, "instance": inst, "status": None, "state": None, "stop_requested": False,
          "restarts": {"events": []}, "checkpoints": [], "preempted_at": None, "cost": 3.2}

    def watch_text(r):
        return "\n".join(control.format_watch(dict(sn, status_read=r), s))

    text = watch_text(read("unreadable", now - 20))
    assert "WARNING" not in text, text
    assert "couldn't be read just now; the bucket lists it written 20 s ago" in text
    text = watch_text(read("unknown"))
    assert "WARNING" not in text and "couldn't read status.json or list it" in text
    assert "no report from the machine for 78 min" in watch_text(read("missing"))
    # listed, but written before this boot: the machine hasn't reported in this one
    assert "WARNING" in watch_text(read("unreadable", now - 80 * 60))
    # the recovery decision reads it the same way
    assert control.silent_seconds(dict(sn, status_read=read("unreadable", now - 20))) is None
    assert control.silent_seconds(dict(sn, status_read=read("unknown"))) is None
    assert control.silent_seconds(dict(sn, status_read=read("missing"))) == 78 * 60
    assert control.decide(dict(sn, status_read=read("unreadable", now - 20)), s)[0] == "wait"
    assert control.decide(dict(sn, status_read=read("unknown")), s)[0] == "wait"
    assert control.decide(dict(sn, status_read=read("missing")), s)[0] == "stop-silent"
    assert control.decide(dict(sn, status_read=read("unreadable", now - 80 * 60)),
                          s)[0] == "stop-silent"
    # a snapshot without status_read (an older caller) takes the status as read
    assert control.decide(sn, s)[0] == "stop-silent"


def test_an_unreadable_report_doesnt_make_a_boot_unreported(tmp_path):
    s = make_settings(tmp_path)
    inst = {"name": "ps-hu-test", "status": "TERMINATED", "last_start_at": 5000.0,
            "last_stop_at": 8000.0}
    assert control.boot_unreported(inst, None)                          # no report at all
    assert control.boot_unreported(inst, None, read("missing"))
    assert not control.boot_unreported(inst, None, read("unknown"))
    assert not control.boot_unreported(inst, None, read("unreadable", 7990.0))
    assert control.boot_unreported(inst, None, read("unreadable", 4000.0))   # an older boot's
    full = 3000 / 3600 * s.price_per_hour
    assert control.estimate_cost(None, inst, 8000.0, s) == pytest.approx(full)
    assert control.estimate_cost(None, inst, 8000.0, s, read=read("unknown")) == 0.0


def test_cli_help_runs():
    p = subprocess.run([sys.executable, "-m", "tools.cloud", "--help"], capture_output=True,
                       text=True, cwd=settings.REPO)
    assert p.returncode == 0 and "local-test" in p.stdout


# --- trainer files, memory and disk --------------------------------------------------------------

def test_known_machines_memory_and_disk_rules(tmp_path):
    s = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64")
    assert s.vcpus() == 64 and s.machine_memory_gb() == 128.0
    assert make_settings(tmp_path).machine_memory_gb() == 128.0        # the default
    assert make_settings(tmp_path, MACHINE_TYPE="c4a-highmem-64").machine_memory_gb() == 512.0
    assert make_settings(tmp_path, MACHINE_TYPE="n2-custom-8-1024").machine_memory_gb() is None
    # The Phase 6 trainer (7.4 GB at its peak) fits; 120 GB does not leave 10% spare.
    assert make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64",
                         TRAINER_MEMORY_GB="7.4").problems() == []
    big = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64", TRAINER_MEMORY_GB="120")
    assert any("does not fit c4a-highcpu-64 (128 GB)" in p for p in big.problems())
    # The disk holds 4 checkpoints, the artifacts and 30 GB for the system.
    disk = make_settings(tmp_path, CHECKPOINT_GB="4.9", ARTIFACTS_GB="7", DISK_SIZE_GB="50")
    assert disk.disk_needed_gb() == pytest.approx(56.6)
    assert any("DISK_SIZE_GB 50 is too small" in p and "56.6 GB" in p for p in disk.problems())
    assert make_settings(tmp_path, CHECKPOINT_GB="4.9", ARTIFACTS_GB="7",
                         DISK_SIZE_GB="80").problems() == []
    assert make_settings(tmp_path).disk_needed_gb() is None
    # A trainer that waits for room needs two.
    two = make_settings(tmp_path, CHECKPOINT_GB="4.9", ARTIFACTS_GB="7", DISK_SIZE_GB="50", CHECKPOINTS_ON_DISK="2")
    assert two.disk_needed_gb() == pytest.approx(46.8) and two.problems() == []
    one = make_settings(tmp_path, CHECKPOINT_GB="4.9", DISK_SIZE_GB="80", CHECKPOINTS_ON_DISK="1")
    assert any("CHECKPOINTS_ON_DISK: at least 2" in p for p in one.problems())


def test_trainer_files_must_exist_and_cover_the_config(tmp_path):
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r" * 100)
    cfg = tmp_path / "phase6.json"
    cfg.write_text(json.dumps({"spec": {"abstraction": "/opt/pscloud/bundle/files/k200",
                                        "stack_bb": 200}}))
    none = make_settings(tmp_path, TRAINER_CONFIG=str(cfg))
    assert any("names /opt/pscloud/bundle/files/k200" in p and "called k200" in p
               for p in none.problems())
    good = make_settings(tmp_path, TRAINER_CONFIG=str(cfg), TRAINER_FILES=str(tables))
    assert good.problems() == [] and good.trainer_files() == [str(tables)]
    missing = make_settings(tmp_path, TRAINER_FILES=str(tmp_path / "nope"))
    assert any("does not exist" in p for p in missing.problems())
    other = tmp_path / "other" / "k200"
    other.mkdir(parents=True)
    twice = make_settings(tmp_path, TRAINER_FILES=f"{tables},{other}")
    assert any("two entries are called k200" in p for p in twice.problems())


def test_bundle_with_trainer_files(tmp_path):
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r" * 1000)
    (tables / "flop.abs").write_bytes(b"f" * 10)
    (tables / ".DS_Store").write_bytes(b"x")
    s = make_settings(tmp_path, TRAINER_FILES=str(tables))
    m = control.build_bundle(s, str(tmp_path / "a"))
    assert m["extra_files"] == ["files/k200/flop.abs", "files/k200/river.abs"]
    assert set(m["extra_files"]) <= set(m["files"])
    assert (tmp_path / "a" / "files" / "k200" / "river.abs").read_bytes() == b"r" * 1000
    assert m["bytes"] >= 1010
    run = json.loads((tmp_path / "a" / "run.json").read_text())
    assert run["artifact_patterns"] == ["*.bps", "*.jsonl"]
    sup.check_run_config(run)
    assert control.build_bundle(s, str(tmp_path / "b"))["version"] == m["version"]
    (tables / "river.abs").write_bytes(b"R" * 1000)           # other tables: another bundle
    assert control.build_bundle(s, str(tmp_path / "c"))["version"] != m["version"]
    plain = control.build_bundle(make_settings(tmp_path), str(tmp_path / "d"))
    assert plain["extra_files"] == []
    off = make_settings(tmp_path, ARTIFACT_PATTERNS="none")
    assert control.run_config(off)["artifact_patterns"] == []


def test_format_watch_artifacts_and_memory_warning(tmp_path):
    s = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64")
    now = 100000.0
    status = {"updated_at": now - 20,
              "memory": {"trainer_rss_bytes": 7.3e9, "trainer_peak_bytes": 7.4e9,
                         "total_bytes": 135e9, "available_bytes": 126e9},
              "artifacts": {"uploads": 3, "in_bucket": 4, "restored": 1,
                            "last_uploaded_name": "strategy-4000000.bps",
                            "last_uploaded_at": now - 60, "upload_failures": 0}}
    inst = {"name": "ps-hu-test", "zone": "us-central1-a", "status": "RUNNING",
            "machine_type": "c4a-highcpu-64", "provisioning": "SPOT", "last_start_at": now - 900}
    sn = {"now": now, "instance": inst, "status": status, "state": None, "stop_requested": False,
          "restarts": {"events": []}, "checkpoints": [], "preempted_at": None, "cost": 1.0}
    text = "\n".join(control.format_watch(sn, s))
    assert "artifacts   4 in the bucket; last strategy-4000000.bps 60 s ago; 1 put back" in text
    assert "uploading" not in text
    assert "WARNING" not in text
    # A big table in flight (the big lane) is named, with its size and time so far.
    going = dict(status, artifacts=dict(status["artifacts"], uploading={
        "name": "r0s-kept-x.bps.leaf", "bytes": 117757797624, "since": now - 1500}))
    text = "\n".join(control.format_watch(dict(sn, status=going), s))
    assert "1 put back on this machine; uploading r0s-kept-x.bps.leaf (117.8 GB) for 25 min" \
        in text
    full = dict(status, memory=dict(status["memory"], trainer_peak_bytes=125e9))
    text = "\n".join(control.format_watch(dict(sn, status=full), s))
    assert "WARNING     memory reached 93% of the machine" in text


def test_the_machine_can_be_set_to_leave_nothing_billing(tmp_path):
    # S1b Route L (PLAN.md section 4, "Clean-up"): the time limit deletes the machine rather than
    # stopping it, the disk goes with the machine, and a machine that deletes itself at the end
    # gets the compute scope for it.
    s = make_settings(tmp_path)
    cmd = gce.create_command(s, "us-central1-a", 90, {}, "/s.sh")
    assert "--instance-termination-action=STOP" in cmd and "--boot-disk-auto-delete" in cmd
    assert "--scopes=storage-rw" in cmd
    d = make_settings(tmp_path, TERMINATION_ACTION="delete", DELETE_WHEN_FINISHED="true")
    assert d.TERMINATION_ACTION == "DELETE" and not d.problems(for_launch=False)
    cmd = gce.create_command(d, "us-central1-a", 90, {}, "/s.sh")
    assert "--instance-termination-action=DELETE" in cmd and "--boot-disk-auto-delete" in cmd
    assert "--instance-termination-action=STOP" not in cmd
    assert "--scopes=storage-rw,compute-rw" in cmd
    assert gce.set_max_run_command("m", "z", 90, gce.termination_action(d))[-1] == \
        "--instance-termination-action=DELETE"
    assert gce.set_max_run_command("m", "z", 90)[-1] == "--instance-termination-action=STOP"
    assert control.run_config(d)["delete_when_finished"] is True
    assert control.run_config(s)["delete_when_finished"] is False
    bad = make_settings(tmp_path, TERMINATION_ACTION="KEEP")
    assert "TERMINATION_ACTION must be STOP or DELETE" in bad.problems(for_launch=False)


@pytest.mark.parametrize("script", ["simulate", "compare", "b0_arena"])
def test_the_shipped_simulator_needs_nothing_else_of_the_repo(tmp_path, script):
    """Paid jobs run these from the Python files alone (TRAINER_PYTHON_PACKAGES=app,tools). A file they read as they
    start that isn't shipped stops a job at its first table. tools/phase8_gate's test plays them; this one is quick."""
    pytest.importorskip("pokerscribe_engine")

    class Packages:
        def python_packages(self):
            return ["app", "tools"]

    for name, src in control.python_file_list(Packages()):
        dest = tmp_path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    shipped = tmp_path / "python"
    run = subprocess.run([sys.executable, "-c", f"import {script}; print({script}.__file__)"], cwd=tmp_path,
                         env=dict(os.environ, PYTHONPATH=f"{shipped}:{shipped / 'tools'}"), capture_output=True, text=True)
    assert run.returncode == 0, run.stderr[-2000:]
    assert run.stdout.strip() == str(shipped / "tools" / f"{script}.py")

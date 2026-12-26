"""The commands run from Kevin's computer, against a fake Compute Engine (tests/helpers.py) and
a local folder as the bucket: launch (and --dry-run), recover, stop, resume, cleanup, check,
leftovers. The last two tests are whole simulated runs: real supervisors and the fake trainer
on folders standing in for machine disks, a Spot preemption halfway, and the recovery loop
restarting the same machine, or making a new one when Google deleted it."""
from __future__ import annotations

import json
import os
import subprocess
import time

import pytest

from tools.cloud import control, fake_trainer, gce, local_test
from tools.cloud.supervisor import (BUNDLE, LAUNCH, RESTARTS, SESSIONS, STATE, STATUS,
                                    STOP_MARKER, LocalStore, StoreError, read_json,
                                    remote_checkpoints, write_json)

from .helpers import FakeCompute, FlakyStore, add_crate, cargo_workspace, iso, make_settings

STOCKOUT = ("ERROR: (gcloud.compute.instances.start) The zone 'us-central1-a' does not have "
            "enough resources available to fulfill the request. ZONE_RESOURCE_POOL_EXHAUSTED")


class Done(Exception):
    pass


def make_ctx(tmp_path, fake=None, sleeps=None, **over):
    s = make_settings(tmp_path, **over)
    fake = fake or FakeCompute()
    out = []
    store = LocalStore(str(tmp_path / "bucket" / "runs" / s.RUN_NAME))

    def sleep(_seconds):
        if sleeps is not None:
            sleeps.append(_seconds)
            if len(sleeps) > 20:
                raise Done()

    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=fake, echo=out.append), store,
                      out=out.append, sleep=sleep)
    return ctx, fake, out


# --- launch --------------------------------------------------------------------------------------

def test_launch_dry_run_runs_nothing(tmp_path):
    s = make_settings(tmp_path)
    out = []

    def no_gcloud(args):
        raise AssertionError(f"a dry run ran gcloud {args}")

    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=no_gcloud, dry_run=True, echo=out.append),
                      control.DryStore(s.store_url, out.append), out=out.append)
    assert control.launch(ctx) == 0
    text = "\n".join(out)
    assert "would run: gcloud storage buckets create gs://test-bucket --location=us-central1" in text
    assert "--soft-delete-duration=0" in text
    assert "would run: gcloud beta compute instances create ps-hu-test" in text
    assert "--provisioning-model=SPOT" in text and "--max-run-duration=" in text
    for f in ("supervisor.py", "run.json", "config/train.json", "trainer", "manifest.json"):
        assert f"to gs://test-bucket/runs/hu-test/bundle/{f}" in text, f
    assert "python -m tools.cloud watch" in text
    assert "GCE stops it after" in text and "--instance-termination-action=STOP" in text
    # With TERMINATION_ACTION=DELETE the time limit deletes the machine, and the line says so.
    d = make_settings(tmp_path / "delete", TERMINATION_ACTION="DELETE")
    out.clear()
    ctx = control.Ctx(d, gce.Gcloud(d.PROJECT, runner=no_gcloud, dry_run=True, echo=out.append),
                      control.DryStore(d.store_url, out.append), out=out.append)
    assert control.launch(ctx) == 0
    text = "\n".join(out)
    assert "GCE deletes it after" in text and "--instance-termination-action=DELETE" in text


def dry_ctx(s, reader):
    out = []

    def no_gcloud(args):
        raise AssertionError(f"a dry run ran gcloud {args}")

    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=no_gcloud, dry_run=True, echo=out.append),
                      control.DryStore(s.store_url, out.append, reader=reader), out=out.append)
    return ctx, out


def files_in(root):
    found = {}
    for dirpath, _dirs, names in os.walk(root):
        for n in names:
            with open(os.path.join(dirpath, n), "rb") as f:
                found[os.path.join(dirpath, n)] = f.read()
    return found


def test_launch_dry_run_counts_what_the_run_has_cost(tmp_path):
    # 27 Nov 2026: the dry run read nothing, so it showed the whole cap as left after the first
    # launch had spent $1.29 of it. It now reads the bucket, and still changes nothing.
    s = make_settings(tmp_path)
    bucket = LocalStore(str(tmp_path / "bucket" / "runs" / s.RUN_NAME))
    now = time.time()
    write_json(bucket, STATUS, {"updated_at": now - 3600, "cost": {"total_usd": 30.0}})
    write_json(bucket, f"{SESSIONS}unreported-1-5000.json", {
        "session": "unreported-1-5000", "unreported": True, "started_at": now - 9000,
        "ended_at": now - 5400, "recorded_at": now - 60, "machine_per_hour": 1.0,
        "ip_per_hour": 0.0, "disk_per_hour": 0.0})
    before = files_in(tmp_path / "bucket")
    ctx, out = dry_ctx(s, bucket)
    assert control.launch(ctx) == 0, out
    text = "\n".join(out)
    spent = control.run_seconds_left(31.0, s) / 3600
    full = control.run_seconds_left(0.0, s) / 3600
    assert f"buys about {spent:.1f} h" in text and f"{spent:.1f}" != f"{full:.1f}"
    assert "would upload" in text and "would run: gcloud beta compute instances create" in text
    assert files_in(tmp_path / "bucket") == before                # nothing written or deleted
    # and it refuses what the real launch would refuse
    write_json(bucket, STATUS, {"updated_at": now, "cost": {"total_usd": 39.95}})
    ctx, out = dry_ctx(s, bucket)
    assert control.launch(ctx) == 2 and "Raise BUDGET_USD" in out[-1]


def test_launch_dry_run_shows_an_empty_bucket_if_it_cant_read_it(tmp_path):
    class Unreadable:
        def get_bytes(self, name):
            raise StoreError(f"read {name}: 403 permission denied")

        def list(self, prefix):
            raise StoreError(f"list {prefix}: 403 permission denied")

        def stat(self, name):
            raise StoreError(f"list {name}: 403 permission denied")

    s = make_settings(tmp_path)
    ctx, out = dry_ctx(s, Unreadable())
    assert control.launch(ctx) == 0, out
    text = "\n".join(out)
    assert text.count("showing it as an empty bucket") == 1 and "403" in text
    assert f"buys about {control.run_seconds_left(0.0, s) / 3600:.1f} h" in text


def test_launch_creates_bucket_bundle_and_machine(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    assert control.launch(ctx) == 0, out
    assert "test-bucket" in str(fake.buckets) or "gs://test-bucket" in fake.buckets
    create = next(c for c in fake.calls if "create" in c and "instances" in c)
    manifest = read_json(ctx.store, BUNDLE + "manifest.json")
    assert f"pscloud-bundle-version={manifest['version']}" in " ".join(create)
    for f in manifest["files"]:
        assert os.path.exists(ctx.store.url(BUNDLE + f)), f
    run = json.loads(open(ctx.store.url(BUNDLE + "run.json")).read())
    assert run["store"] == "gs://test-bucket/runs/hu-test"
    launch = read_json(ctx.store, LAUNCH)
    assert launch["zone"] == "us-central1-a" and launch["bundle"] == manifest["version"]
    hours = control.run_seconds_left(0.0, ctx.s)
    assert f"--max-run-duration={gce.duration(hours)}" in create
    assert fake.instances["ps-hu-test"]["status"] == "RUNNING"


def test_the_bundle_goes_up_a_folder_at_a_time_and_its_manifest_last(tmp_path):
    # A gcloud call a file took 15 minutes for 199 files (24 Dec 2026).
    ctx, _, _ = make_ctx(tmp_path)
    folder = tmp_path / "bundle"
    names = ["run.json", "supervisor.py", "python/tools/a.py", "python/tools/b.py", "python/tools/x/a.py", "files/k200/turn"]
    for i, n in enumerate(names):
        (folder / n).parent.mkdir(parents=True, exist_ok=True)
        (folder / n).write_text("x" * i)
    (folder / "manifest.json").write_text("{}")
    real, calls, fail = ctx.store.put_files, [], {"bundle/python/tools/": 2}

    def put_files(prefix, paths):
        calls.append(prefix)
        if fail.get(prefix, 0) > 0:
            fail[prefix] -= 1
            raise StoreError("the connection broke")
        assert not os.path.exists(ctx.store.url(BUNDLE + "manifest.json"))
        return real(prefix, paths)
    ctx.store.put_files = put_files
    control.upload_bundle(ctx, str(folder), {"files": names})
    for n in [*names, "manifest.json"]:
        assert open(ctx.store.url(BUNDLE + n)).read() == (folder / n).read_text(), n
    assert sorted(calls) == ["bundle/", "bundle/files/k200/", *["bundle/python/tools/"] * 3, "bundle/python/tools/x/"]
    # A folder that never gets through: an error, and no manifest, so no machine can start on half a bundle.
    os.unlink(ctx.store.url(BUNDLE + "manifest.json"))
    fail["bundle/files/k200/"] = 3
    with pytest.raises(StoreError, match="the connection broke"):
        control.upload_bundle(ctx, str(folder), {"files": names})
    assert not os.path.exists(ctx.store.url(BUNDLE + "manifest.json"))


def test_launch_with_throughput_only_sends_the_iops_too(tmp_path):
    # Kevin's first calibration launch (27 Nov 2026): DISK_THROUGHPUT_MBPS=400 with DISK_IOPS
    # empty, and Google refused the create. The fake refuses it the same way.
    ctx, fake, out = make_ctx(tmp_path, DISK_SIZE_GB=80, DISK_THROUGHPUT_MBPS=400)
    assert control.launch(ctx) == 0, out
    create = next(c for c in fake.calls if "create" in c and "instances" in c)
    assert "--boot-disk-provisioned-iops=3000" in create
    assert "--boot-disk-provisioned-throughput=400" in create
    assert fake.instances["ps-hu-test"]["status"] == "RUNNING"
    rc, _, err = fake(["compute", "instances", "create", "other", "--zone=us-central1-a",
                       "--boot-disk-type=hyperdisk-balanced",
                       "--boot-disk-provisioned-throughput=400", "--metadata=k=v"])
    assert rc == 1 and "must be all provided" in err


def test_launch_refusals(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test")
    assert control.launch(ctx) == 2 and "already exists" in out[-1]
    ctx, fake, out = make_ctx(tmp_path / "b")
    write_json(ctx.store, STATE, {"state": "done", "detail": "x"})
    assert control.launch(ctx) == 2 and "already done" in out[-1]
    ctx, fake, out = make_ctx(tmp_path / "c")
    write_json(ctx.store, STATUS, {"updated_at": 1.0, "cost": {"total_usd": 39.95}})
    assert control.launch(ctx) == 2 and "Raise BUDGET_USD" in out[-1]
    ctx, fake, out = make_ctx(tmp_path / "d", BUDGET_USD="")
    assert control.launch(ctx) == 2 and any("BUDGET_USD" in x for x in out)
    assert not any("create" in c for c in fake.calls)


def test_launch_refuses_a_lockfile_that_doesnt_match_the_workspace(tmp_path):
    # Phase 6 calibration, 27 Nov 2026: Kevin's engine/Cargo.lock was written before the pull
    # that added the search crate, and the machine's `cargo build --locked` stopped at once.
    eng = cargo_workspace(tmp_path / "engine", ["blueprint"])
    add_crate(eng, "search")
    over = dict(TRAINER_MODE="build", TRAINER_CARGO_BIN="blueprint", ENGINE_DIR=str(eng))
    ctx, fake, out = make_ctx(tmp_path, **over)
    assert control.launch(ctx) == 2
    assert any("doesn't match the workspace" in x for x in out)
    assert fake.calls == [] and read_json(ctx.store, BUNDLE + "manifest.json") is None
    # the dry run says the same, before anything is created
    s = make_settings(tmp_path, **over)
    dry = []
    dctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=None, dry_run=True, echo=dry.append),
                       control.DryStore(s.store_url, dry.append), out=dry.append)
    assert control.launch(dctx) == 2 and any("doesn't match the workspace" in x for x in dry)
    rc, text = run_check(s, check_answers(524288))
    assert rc == 1 and "FIX   Cargo.lock matches the workspace" in text
    subprocess.run([control.cargo_command(), "update", "--workspace", "--offline"], cwd=eng,
                   check=True, capture_output=True)
    rc, text = run_check(s, check_answers(524288))
    assert "ok    Cargo.lock matches the workspace" in text
    dry.clear()
    assert control.launch(dctx) == 0, dry


def test_launch_clears_an_earlier_failure_and_resumes_from_the_bucket(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    write_json(ctx.store, STATE, {"state": "failed", "detail": "x"})
    write_json(ctx.store, STOP_MARKER, {})
    ck = tmp_path / "x.ckpt"
    ck.write_bytes(b"x")
    ctx.store.put_file("checkpoints/00000003-20261126T120000Z-x.ckpt", str(ck))
    assert control.launch(ctx) == 0
    assert read_json(ctx.store, STATE) is None and read_json(ctx.store, STOP_MARKER) is None
    assert any("resume from checkpoints/00000003" in x for x in out)


def test_launch_moves_on_when_a_zone_is_full(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, ZONES="us-central1-a,us-central1-c")
    fake.fail["create"] = [STOCKOUT]
    assert control.launch(ctx) == 0
    assert read_json(ctx.store, LAUNCH)["zone"] == "us-central1-c"
    assert fake.instances["ps-hu-test"]["zone"].endswith("us-central1-c")


def test_launch_explains_quota(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.fail["create"] = ["ERROR: Quota 'C4A_CPUS' exceeded. Limit: 0.0 in region us-central1."]
    with pytest.raises(RuntimeError, match="Setup step 4"):
        control.launch(ctx)


def test_existing_bucket_with_soft_delete_is_warned_about(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.buckets["gs://test-bucket"] = {"location": "US-CENTRAL1", "soft_delete_policy": {
        "retentionDurationSeconds": "604800"}}
    control.ensure_bucket(ctx)
    assert any("soft delete" in x and "7 days" in x for x in out)
    assert not any(c[:3] == ["storage", "buckets", "create"] for c in fake.calls)


# --- recover -------------------------------------------------------------------------------------

def preempted_machine(fake, name="ps-hu-test", zone="us-central1-a"):
    fake.add(name, zone=zone, status="TERMINATED", started=time.time() - 3600)
    fake.operations.append({"operationType": "compute.instances.preempted",
                            "targetLink": f"https://x/zones/{zone}/instances/{name}",
                            "insertTime": iso(time.time() - 60)})


def test_recover_restarts_a_preempted_machine(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, BUDGET_USD="30")
    preempted_machine(fake)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 120, "stop_reason": "shutdown",
                                   "cost": {"total_usd": 10.0}})
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == ["add-metadata", "set-scheduling", "start"]
    assert fake.metadata["ps-hu-test"]["pscloud-budget-usd"] == "30.00"
    left = control.run_seconds_left(
        control.estimate_cost(read_json(ctx.store, STATUS),
                              {"status": "TERMINATED"}, time.time(), ctx.s), ctx.s)
    got = fake.instances["ps-hu-test"]["scheduling"]["maxRunDuration"]
    assert abs(_seconds(got) - left) < 30
    ev = read_json(ctx.store, RESTARTS)["events"]
    assert len(ev) == 1 and ev[0]["action"] == "start" and ev[0]["counted"]


def _seconds(d):
    total, num = 0, ""
    for ch in d:
        if ch.isdigit():
            num += ch
        else:
            total += int(num) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[ch]
            num = ""
    return total


def test_recover_makes_a_new_machine_after_repeated_stockouts(tmp_path):
    sleeps = []
    ctx, fake, out = make_ctx(tmp_path, sleeps=sleeps, ZONES="us-central1-a,us-central1-b")
    write_json(ctx.store, BUNDLE + "manifest.json", {"version": "v1"})
    preempted_machine(fake)
    fake.fail["start"] = [STOCKOUT] * 3
    with pytest.raises(Done):
        control.recover(ctx)
    verbs = fake.verbs()
    assert verbs.count("start") == 3 and "delete" in verbs and verbs[-1] == "create"
    assert fake.instances["ps-hu-test"]["zone"].endswith("us-central1-b")
    ev = read_json(ctx.store, RESTARTS)["events"]
    assert [e["action"] for e in ev] == ["recreate"] and ev[0]["zone"] == "us-central1-b"


@pytest.mark.parametrize("setup,want_rc,words", [
    (lambda ctx, fake: write_json(ctx.store, STATE, {"state": "done", "detail": "finished"}),
     0, "the run is done"),
    (lambda ctx, fake: write_json(ctx.store, STOP_MARKER, {}), 0, "stop was requested"),
    (lambda ctx, fake: write_json(ctx.store, STATUS, {"updated_at": time.time(),
                                                      "cost": {"total_usd": 39.9}}),
     1, "budget is spent"),
    (lambda ctx, fake: write_json(ctx.store, RESTARTS, {"events": [{"counted": True}] * 10}),
     1, "10 restarts used"),
    (lambda ctx, fake: fake.operations.clear(), 1, "not by a Spot preemption"),
])
def test_recover_knows_when_to_stop(tmp_path, setup, want_rc, words):
    ctx, fake, out = make_ctx(tmp_path)
    preempted_machine(fake)
    setup(ctx, fake)
    assert control.recover(ctx, once=True) == want_rc
    assert words in out[-1], out
    assert "start" not in fake.verbs()


def test_recover_deletes_a_finished_runs_machine_with_delete_when_finished(tmp_path):
    # The machine deletes itself at a final state; one that powered off instead still has a
    # disk billing, so recover deletes it (S1b Route L, PLAN.md section 4, "Clean-up").
    ctx, fake, out = make_ctx(tmp_path, DELETE_WHEN_FINISHED="true")
    fake.add("ps-hu-test", status="TERMINATED")
    write_json(ctx.store, STATE, {"state": "done", "detail": "finished", "session": "s1"})        # as the supervisor writes it
    assert control.recover(ctx, once=True) == 0
    assert "ps-hu-test" not in fake.instances and "start" not in fake.verbs()
    delete = next(c for c in fake.calls if "delete" in c)
    assert "--delete-disks=all" in delete
    assert "DELETE_WHEN_FINISHED" in out[-1]
    # Without the setting, a finished run's machine is left as it was.
    ctx, fake, out = make_ctx(tmp_path / "off")
    fake.add("ps-hu-test", status="TERMINATED")
    write_json(ctx.store, STATE, {"state": "done", "detail": "finished"})
    assert control.recover(ctx, once=True) == 0 and "ps-hu-test" in fake.instances


def test_recover_starts_a_machine_whose_last_uploads_failed(tmp_path):
    # It went off by itself, and only its disk has the file: the same machine again, never a new one in its place.
    ctx, fake, out = make_ctx(tmp_path, DELETE_WHEN_FINISHED="true", ZONES="us-central1-a,us-central1-b", RECREATE_AFTER_FAILED_STARTS="1")
    fake.add("ps-hu-test", status="TERMINATED", started=time.time() - 3600)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 60, "stop_reason": "unsent", "cost": {"total_usd": 10.0}})
    snap = control.snapshot(ctx)
    assert snap["unsent"] and control.decide(snap, ctx.s, failed_starts=5)[0] == "start"
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs()[-1] == "start" and "delete" not in fake.verbs()
    # A later start that never reported leaves that word standing: it is the same disk. A machine made since has a new one.
    fake.instances["ps-hu-test"].update(creationTimestamp=iso(time.time() - 9000), lastStartTimestamp=iso(time.time() - 60), status="TERMINATED")
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 7200, "stop_reason": "unsent", "cost": {"total_usd": 10.0}})
    assert control.snapshot(ctx)["unsent"]
    fake.instances["ps-hu-test"].update(creationTimestamp=iso(time.time() - 60))
    assert not control.snapshot(ctx)["unsent"]


def test_recover_doesnt_delete_the_only_copy(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, DELETE_WHEN_FINISHED="true")
    fake.add("ps-hu-test", status="TERMINATED")
    write_json(ctx.store, STATE, {"state": "budget", "detail": "the cap", "unsent": ["one-tree-817750000.bps"]})
    assert control.recover(ctx, once=True) == 1
    assert "ps-hu-test" in fake.instances and "delete" not in fake.verbs()
    assert "NOT deleted: ps-hu-test" in out[-1] and "one-tree-817750000.bps" in out[-1]
    assert control.cleanup(ctx, ask=lambda q: "n") == 1 and "ONLY copy of one-tree-817750000.bps" in "".join(out[-3:]) and "ps-hu-test" in fake.instances


def test_a_restart_keeps_the_time_limits_delete_action(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, BUDGET_USD="30", TERMINATION_ACTION="DELETE")
    preempted_machine(fake)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 120, "stop_reason": "shutdown",
                                   "cost": {"total_usd": 10.0}})
    assert control.recover(ctx, once=True) == 0
    sched = next(c for c in fake.calls if "set-scheduling" in c)
    assert "--instance-termination-action=DELETE" in sched
    assert any("GCE deletes it after" in line for line in out)

def test_recover_waits_while_running(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test")
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and "wait" in out[-1]


# --- stop, resume, cleanup, leftovers ------------------------------------------------------------

def test_stop_without_a_live_supervisor_falls_back_to_gce(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test")
    assert control.stop(ctx) == 0
    assert read_json(ctx.store, STOP_MARKER) is not None
    assert fake.verbs() == ["stop"]
    assert fake.instances["ps-hu-test"]["status"] == "TERMINATED"
    assert any("Still in project" in x or "Nothing in project" in x for x in out)


@pytest.mark.parametrize("stat_error", [None, "list status.json: 503 backend"])
def test_stop_waits_for_the_save_when_the_report_cant_be_read(tmp_path, stat_error):
    ctx, fake, out = flaky_ctx(tmp_path)
    fake.add("ps-hu-test", started=time.time() - 3600)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 10, "cost": {"total_usd": 2.0}})
    ctx.store.bad[STATUS] = [None] * 10
    ctx.store.stat_error = stat_error
    t = [time.time()]

    def clock():
        t[0] += 60
        return t[0]

    ctx.clock = clock
    assert control.stop(ctx) == 0
    assert any("waiting up to" in x for x in out), out     # not straight to a GCE stop
    assert fake.verbs() == ["stop"]                        # the fallback, once the wait ran out


def test_resume_clears_the_stop_and_starts(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test", status="TERMINATED")
    write_json(ctx.store, STOP_MARKER, {})
    write_json(ctx.store, STATE, {"state": "stopped"})
    assert control.resume(ctx) == 0
    assert read_json(ctx.store, STOP_MARKER) is None and read_json(ctx.store, STATE) is None
    assert fake.verbs()[-1] == "start"
    assert read_json(ctx.store, RESTARTS)["events"][0]["counted"] is False


def test_cleanup_deletes_the_machine_and_keeps_the_bucket(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test", status="TERMINATED")
    write_json(ctx.store, STATUS, {"x": 1})
    assert control.cleanup(ctx, ask=lambda q: "n") == 1
    assert "ps-hu-test" in fake.instances
    assert control.cleanup(ctx, yes=True) == 0
    assert "ps-hu-test" not in fake.instances
    delete = next(c for c in fake.calls if "delete" in c)
    assert "--delete-disks=all" in delete
    assert read_json(ctx.store, STATUS) == {"x": 1}            # the bucket is untouched


def test_a_boot_that_never_reported_counts_after_stop_cleanup_and_launch(tmp_path):
    # Phase 6 calibration, 27 Nov 2026: the setup failed before the supervisor started, the
    # machine ran 51 minutes with no report, and after the stop the tools counted $0.
    ctx, fake, out = make_ctx(tmp_path)
    price = ctx.s.price_per_hour
    fake.add("ps-hu-test", started=time.time() - 51 * 60)
    assert control.snapshot(ctx)["cost"] == pytest.approx(51 / 60 * price, rel=0.02)
    assert control.stop(ctx) == 0
    recs = control.unreported_boots(ctx.store)
    assert len(recs) == 1 and recs[0]["ended_at"] - recs[0]["started_at"] >= 51 * 60 - 2
    assert any("never reported" in x for x in out)
    after = control.snapshot(ctx)["cost"]                       # watch after the stop
    assert after == pytest.approx(51 / 60 * price, rel=0.02)
    assert control.cleanup(ctx, yes=True) == 0 and "ps-hu-test" not in fake.instances
    assert control.unreported_boots(ctx.store) == recs          # once per boot
    # the next launch counts it: the machine gets the budget that is left
    assert control.launch(ctx) == 0, out
    create = next(c for c in fake.calls if "create" in c and "instances" in c)
    left = control.run_seconds_left(control.boot_cost(recs[0]), ctx.s)
    assert left < control.run_seconds_left(0.0, ctx.s)
    assert f"--max-run-duration={gce.duration(left)}" in create


def test_a_boot_that_never_reported_is_recorded_before_a_restart(tmp_path):
    # preempted during its setup, then started again: the new boot replaces GCE's start time
    ctx, fake, out = make_ctx(tmp_path, RESTART_ANY_STOP="true")
    started = time.time() - 1200
    fake.add("ps-hu-test", status="TERMINATED", started=started, stopped=started + 600)
    assert control.recover(ctx, once=True) == 0 and fake.verbs()[-1] == "start"
    recs = control.unreported_boots(ctx.store)
    assert len(recs) == 1 and recs[0]["ended_at"] - recs[0]["started_at"] == pytest.approx(600)
    snap = control.snapshot(ctx)                     # running again: the old boot still counts
    assert snap["cost"] >= control.boot_cost(recs[0])


def test_a_boot_that_reported_is_not_recorded(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    started = time.time() - 600
    fake.add("ps-hu-test", status="TERMINATED", started=started, stopped=started + 300)
    write_json(ctx.store, STATUS, {"updated_at": started + 290, "cost": {"total_usd": 1.0}})
    assert control.stop(ctx) == 0
    assert control.unreported_boots(ctx.store) == []


def test_recover_stops_a_machine_that_never_reports(tmp_path):
    sleeps = []
    ctx, fake, out = make_ctx(tmp_path, sleeps=sleeps)
    fake.add("ps-hu-test", started=time.time() - 31 * 60)
    assert control.recover(ctx, once=True) == 1
    assert fake.verbs() == ["stop"] and "stop-silent" in "\n".join(out)
    # it looked three times, a poll apart, before stopping it
    assert sum("looking again before stopping it" in x for x in out) == 2
    assert sleeps == [60.0, 60.0]
    state = read_json(ctx.store, STATE)
    assert state["state"] == "failed" and "stopped by recover" in state["detail"]
    assert len(control.unreported_boots(ctx.store)) == 1
    assert control.recover(ctx, once=True) == 0 and fake.verbs() == ["stop"]   # finished


@pytest.mark.parametrize("minutes,reported,setting", [
    (20, False, "30"),          # still setting up
    (120, True, "30"),          # reported in this boot, then went quiet: watch warns only
    (120, False, "0"),          # turned off
])
def test_recover_leaves_a_machine_alone(tmp_path, minutes, reported, setting):
    ctx, fake, out = make_ctx(tmp_path, SILENT_STOP_MINUTES=setting)
    started = time.time() - minutes * 60
    fake.add("ps-hu-test", started=started)
    if reported:
        write_json(ctx.store, STATUS, {"updated_at": started + 120, "cost": {"total_usd": 0.1}})
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and "wait" in out[-1]


def test_recover_doesnt_stop_a_machine_whose_report_comes_while_it_looks_again(tmp_path):
    ctx, fake, out = make_ctx(tmp_path)
    fake.add("ps-hu-test", started=time.time() - 31 * 60)
    ctx.sleep = lambda _seconds: write_json(ctx.store, STATUS, {"updated_at": time.time(),
                                                                "cost": {"total_usd": 0.8}})
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and read_json(ctx.store, STATE) is None
    assert any("not stopping it: wait" in x for x in out), out


# --- a report that couldn't be read (Phase 6 calibration, 27 Nov 2026, at 78 minutes) -----------

def flaky_ctx(tmp_path, **over):
    ctx, fake, out = make_ctx(tmp_path, **over)
    ctx.store = FlakyStore(ctx.store)
    return ctx, fake, out


@pytest.mark.parametrize("bad", [None, b'{"updated_at": 17', StoreError("read: 503 backend")])
def test_a_failed_read_of_a_fresh_report_stops_nothing(tmp_path, bad):
    # every read of status.json fails (found nothing, half a file, an error) while the bucket
    # lists it written seconds ago: watch stays calm and recover leaves the machine alone
    ctx, fake, out = flaky_ctx(tmp_path)
    fake.add("ps-hu-test", started=time.time() - 78 * 60)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 20, "cost": {"total_usd": 3.1}})
    ctx.store.bad[STATUS] = [bad] * 50
    snap = control.snapshot(ctx)
    assert snap["status"] is None and snap["status_read"]["state"] == "unreadable"
    text = "\n".join(control.format_watch(snap, ctx.s))
    assert "WARNING" not in text and "couldn't be read just now" in text, text
    for _ in range(4):
        assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and read_json(ctx.store.inner, STATE) is None
    assert control.unreported_boots(ctx.store) == []


def test_a_report_that_cant_be_read_or_listed_stops_nothing(tmp_path):
    ctx, fake, out = flaky_ctx(tmp_path)
    fake.add("ps-hu-test", started=time.time() - 78 * 60)
    ctx.store.bad[STATUS] = [None] * 50
    ctx.store.stat_error = "list status.json: 503 backend"
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and "wait" in out[-1]
    text = "\n".join(control.format_watch(control.snapshot(ctx), ctx.s))
    assert "WARNING" not in text and "couldn't read status.json or list it" in text


@pytest.mark.parametrize("stat_error", [None, "list status.json: 503 backend"])
def test_recover_doesnt_start_a_machine_while_the_report_cant_be_read(tmp_path, stat_error):
    # PR 46 review: Spot took the machine back, and on that poll status.json couldn't be read.
    # The cost then left out the $25 the reports had counted, and the start gave GCE a
    # --max-run-duration worth the whole $40 cap. Now recover waits for a read.
    ctx, fake, out = flaky_ctx(tmp_path, BUDGET_USD="40")
    preempted_machine(fake)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 120, "stop_reason": "shutdown",
                                   "cost": {"total_usd": 25.0}})
    ctx.store.bad[STATUS] = [None] * 6
    ctx.store.stat_error = stat_error
    assert control.snapshot(ctx)["cost"] < 1.0                # what the start would have used
    ctx.store.bad[STATUS] = [None] * 3
    for _ in range(3):
        assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == [] and "not starting a machine until it can be read" in out[-1], out
    assert read_json(ctx.store.inner, RESTARTS) is None
    # the next good read starts it, with the run time the cap has left after the $25
    assert control.recover(ctx, once=True) == 0
    assert fake.verbs() == ["add-metadata", "set-scheduling", "start"]
    got = _seconds(fake.instances["ps-hu-test"]["scheduling"]["maxRunDuration"])
    left = control.run_seconds_left(25.0, ctx.s)
    assert left - 120 < got <= left + 30, (got, left)


@pytest.mark.parametrize("stat_error", [None, "list status.json: 503 backend"])
def test_launch_changes_nothing_while_an_existing_runs_report_cant_be_read(tmp_path, stat_error):
    # PR 46 review, launch: a launch onto a run already in the bucket (after a cleanup) took
    # the cost from status.json, and a failed read left out the $25 the reports had counted.
    ctx, fake, out = flaky_ctx(tmp_path, BUDGET_USD="40")
    fake.buckets["gs://test-bucket"] = {"location": "US-CENTRAL1"}
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 3600, "cost": {"total_usd": 25.0}})
    write_json(ctx.store, STATE, {"state": "stopped"})
    write_json(ctx.store, STOP_MARKER, {})
    before = files_in(tmp_path / "bucket")
    ctx.store.bad[STATUS] = [None]
    ctx.store.stat_error = stat_error
    assert control.launch(ctx) == 2
    assert "Nothing changed; run launch again in a minute" in out[-1], out
    assert files_in(tmp_path / "bucket") == before
    assert fake.verbs() == [] and not any("create" in c for c in fake.calls)
    # the next launch reads it, and GCE gets the run time the cap has left after the $25
    ctx.store.stat_error = None
    assert control.launch(ctx) == 0, out
    create = next(c for c in fake.calls if "create" in c and "instances" in c)
    got = _seconds(next(c for c in create if c.startswith("--max-run-duration="))
                   .split("=", 1)[1])
    assert abs(got - control.run_seconds_left(25.0, ctx.s)) < 30


def test_launch_onto_a_new_bucket_or_run_is_as_before(tmp_path):
    # no bucket yet: reading and listing status.json fail, and launch makes the bucket as before
    ctx, fake, out = flaky_ctx(tmp_path)
    ctx.store.stat_error = "list status.json: gs://test-bucket not found: 404."
    assert control.launch(ctx) == 0, out
    assert any(c[:3] == ["storage", "buckets", "create"] for c in fake.calls)
    assert "create" in fake.verbs()
    # a new run in a bucket that exists: no status.json, so the whole cap
    ctx, fake, out = flaky_ctx(tmp_path / "b")
    fake.buckets["gs://test-bucket"] = {"location": "US-CENTRAL1"}
    assert control.launch(ctx) == 0, out
    assert f"buys about {control.run_seconds_left(0.0, ctx.s) / 3600:.1f} h" in "\n".join(out)
    # a bucket that can't be described for another reason: launch stops, changing nothing
    ctx, fake, out = flaky_ctx(tmp_path / "c")
    ctx.store.stat_error = "list status.json: 503 backend"
    real = fake.__call__

    def describe_fails(args, stdin=None):
        if args[:3] == ["storage", "buckets", "describe"]:
            return 1, "", "ERROR: 503 backend error"
        return real(args, stdin)

    ctx.gcloud.runner = describe_fails
    with pytest.raises(gce.GcloudError):
        control.launch(ctx)
    assert fake.verbs() == [] and not any("create" in c for c in fake.calls)


def test_resume_changes_nothing_while_the_report_cant_be_read(tmp_path):
    ctx, fake, out = flaky_ctx(tmp_path)
    fake.add("ps-hu-test", status="TERMINATED", started=time.time() - 3600)
    write_json(ctx.store, STATUS, {"updated_at": time.time() - 120, "cost": {"total_usd": 25.0}})
    write_json(ctx.store, STOP_MARKER, {})
    write_json(ctx.store, STATE, {"state": "stopped"})
    ctx.store.bad[STATUS] = [None]
    assert control.resume(ctx) == 1
    assert "Nothing changed; run resume again in a minute" in out[-1], out
    assert fake.verbs() == []
    assert read_json(ctx.store.inner, STOP_MARKER) is not None
    assert read_json(ctx.store.inner, STATE) == {"state": "stopped"}
    assert control.resume(ctx) == 0                          # the read works again
    assert fake.verbs()[-1] == "start" and read_json(ctx.store.inner, STOP_MARKER) is None
    got = _seconds(fake.instances["ps-hu-test"]["scheduling"]["maxRunDuration"])
    assert got <= control.run_seconds_left(25.0, ctx.s) + 30


@pytest.mark.parametrize("stat_error", [None, "list status.json: 503 backend"])
def test_stop_and_cleanup_dont_record_a_boot_whose_report_couldnt_be_read(tmp_path, stat_error):
    ctx, fake, out = flaky_ctx(tmp_path)
    started = time.time() - 600
    fake.add("ps-hu-test", status="TERMINATED", started=started, stopped=started + 300)
    write_json(ctx.store, STATUS, {"updated_at": started + 290, "cost": {"total_usd": 1.0}})
    ctx.store.bad[STATUS] = [None] * 10
    ctx.store.stat_error = stat_error
    assert control.stop(ctx) == 0
    assert control.cleanup(ctx, yes=True) == 0 and "ps-hu-test" not in fake.instances
    assert control.unreported_boots(ctx.store) == []


def test_leftovers_lists_what_costs_money(tmp_path):
    s = make_settings(tmp_path)
    rows = {
        ("compute", "instances", "list"): [{"name": "ps-hu-test", "zone": "z/us-central1-a",
                                            "status": "TERMINATED", "labels": {"pscloud-run": "x"},
                                            "machineType": "m/c4a-highmem-64"}],
        ("compute", "disks", "list"): [{"name": "ps-hu-test", "zone": "z/us-central1-a",
                                        "sizeGb": "200", "type": "t/hyperdisk-balanced",
                                        "users": ["u/instances/ps-hu-test"]},
                                       {"name": "old", "zone": "z/us-central1-b", "sizeGb": "10",
                                        "type": "t/pd-standard"},
                                       # Kevin's stopped Phase 6 disk: $16.80 a month, not $6.40
                                       {"name": "ps-hu-blueprint-1", "zone": "z/us-central1-a",
                                        "sizeGb": "80", "type": "t/hyperdisk-balanced",
                                        "provisionedIops": "3000",
                                        "provisionedThroughput": "400",
                                        "users": ["u/instances/ps-hu-blueprint-1"]}],
        ("compute", "addresses", "list"): [{"name": "ip1", "region": "r/us-central1",
                                            "status": "RESERVED"}],
        ("storage", "buckets", "list"): [{"name": "test-bucket", "location": "US-CENTRAL1"}],
    }

    def runner(args):
        if args[:3] == ["storage", "du", "--summarize"]:
            return 0, "5000000000  gs://test-bucket\n", ""
        return 0, json.dumps(rows.get(tuple(args[:3]), [])), ""

    out = []
    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=runner), None, out=out.append)
    control.print_leftovers(ctx)
    text = "\n".join(out)
    assert "stopped: its disks still bill" in text and "attached to nothing" in text
    assert "about $16.00/month" in text                         # 200 GB at $0.08
    assert "80 GB hyperdisk-balanced (3000 IOPS, 400 MiB/s)" in text
    assert "about $16.80/month" in text                         # + 260 MiB/s at $0.04
    assert "static IP" in text and "5.00 GB stored" in text
    assert text.count("(this run)") == 3                        # machine, disk, bucket


def test_check_points_at_what_to_fix(tmp_path):
    s = make_settings(tmp_path)
    answers = {
        ("config", "get-value", "account"): (0, "someone\n"),
        ("projects", "describe", "test-project"): (0, '{"projectId": "test-project"}'),
        ("services", "list", "--enabled"): (0, json.dumps(
            [{"config": {"name": "compute.googleapis.com"}}])),
        ("compute", "machine-types", "describe"): (0, '{"guestCpus": 64, "memoryMb": 524288}'),
        ("compute", "regions", "describe"): (0, json.dumps({"quotas": [
            {"metric": "C4A_CPUS", "limit": 24.0, "usage": 0.0},
            {"metric": "CPUS", "limit": 100.0, "usage": 0.0}]})),
        ("compute", "project-info", "describe"): (0, json.dumps({"quotas": [
            {"metric": "CPUS_ALL_REGIONS", "limit": 32.0, "usage": 0.0}]})),
        ("beta", "compute", "instances"): (0, "... --preemption-notice-duration ..."),
        ("storage", "buckets", "describe"): (0, json.dumps(
            {"location": "US-CENTRAL1", "soft_delete_policy": {"retentionDurationSeconds": "0"}})),
    }

    def runner(args):
        for k, (rc, text) in answers.items():
            if tuple(args[:len(k)]) == k:
                return rc, text, ""
        return 1, "", "not found"

    out = []
    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=runner), None, out=out.append)
    assert control.check(ctx) == 1
    text = "\n".join(out)
    assert "FIX   storage.googleapis.com is enabled" in text
    assert "FIX   C4A CPU quota in us-central1 has room for 64 vCPUs" in text
    assert "FIX   CPUS_ALL_REGIONS has room for 64 vCPUs" in text
    assert "ok    compute.googleapis.com is enabled" in text
    assert "ok    bucket soft delete is off" in text
    assert "3 thing(s) to fix" in text


def check_answers(memory_mb):
    return {
        ("config", "get-value", "account"): (0, "someone\n"),
        ("projects", "describe", "test-project"): (0, '{"projectId": "test-project"}'),
        ("services", "list", "--enabled"): (0, json.dumps(
            [{"config": {"name": "compute.googleapis.com"}},
             {"config": {"name": "storage.googleapis.com"}}])),
        ("compute", "machine-types", "describe"): (
            0, json.dumps({"guestCpus": 64, "memoryMb": memory_mb})),
        ("compute", "regions", "describe"): (0, json.dumps({"quotas": [
            {"metric": "C4A_CPUS", "limit": 72.0, "usage": 0.0},
            {"metric": "CPUS", "limit": 100.0, "usage": 0.0}]})),
        ("compute", "project-info", "describe"): (0, json.dumps({"quotas": [
            {"metric": "CPUS_ALL_REGIONS", "limit": 72.0, "usage": 0.0}]})),
        ("beta", "compute", "instances"): (0, "... --preemption-notice-duration ..."),
        ("storage", "buckets", "describe"): (0, json.dumps(
            {"location": "US-CENTRAL1", "soft_delete_policy": {"retentionDurationSeconds": "0"}})),
    }


def run_check(s, answers):
    def runner(args):
        for k, (rc, text) in answers.items():
            if tuple(args[:len(k)]) == k:
                return rc, text, ""
        return 1, "", "not found"

    out = []
    ctx = control.Ctx(s, gce.Gcloud(s.PROJECT, runner=runner), None, out=out.append)
    return control.check(ctx), "\n".join(out)


def test_check_on_c4a_highcpu_64_with_the_phase6_sizes(tmp_path):
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r" * 2_000_000)
    s = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64", SPOT_PRICE_PER_HOUR="1.3146",
                      STANDARD_PRICE_PER_HOUR="2.4243", TRAINER_MEMORY_GB="7.4",
                      CHECKPOINT_GB="4.9", ARTIFACTS_GB="7", DISK_SIZE_GB="80",
                      TRAINER_FILES=str(tables))
    rc, text = run_check(s, check_answers(131072))
    assert rc == 0, text
    assert "c4a-highcpu-64 exists in us-central1-a (64 vCPUs, 128 GB)" in text
    assert "ok    the trainer's 7.4 GB fits c4a-highcpu-64's 128 GB in us-central1-a" in text
    assert "ok    disk 80 GB holds 4 checkpoints of 4.9 GB, 7 GB of artifacts" in text
    assert "TRAINER_FILES: 1 file(s), 2 MB" in text
    assert "$1.3" in text and "all checks passed" in text
    # A trainer too big for the machine Google describes is a thing to fix.
    big = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64", TRAINER_MEMORY_GB="120")
    rc, text = run_check(big, check_answers(131072))
    assert rc == 1 and "does not fit c4a-highcpu-64 (128 GB)" in text
    assert "FIX   the trainer's 120 GB fits c4a-highcpu-64's 128 GB" in text


def test_check_reads_the_c4a_quota_as_cpus_per_vm_family(tmp_path):
    s = make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64")
    answers = check_answers(131072)
    # As on Kevin's project: no C4A_CPUS in regions describe, only the plain CPU quotas.
    answers[("compute", "regions", "describe")] = (0, json.dumps({"quotas": [
        {"metric": "CPUS", "limit": 100.0, "usage": 0.0}]}))
    quota = {"quotaId": "CPUS-PER-VM-FAMILY-per-project-region",
             "metric": "compute.googleapis.com/cpus_per_vm_family",
             "dimensionsInfos": [{"dimensions": {"region": "us-central1", "vm_family": "C4A"},
                                  "details": {"value": "64"}}]}
    answers[("beta", "quotas", "info", "describe")] = (0, json.dumps(quota))
    rc, text = run_check(s, answers)
    assert rc == 0, text
    assert "ok    C4A CPU quota (CPUs per VM family) in us-central1 is 64, room for 64" in text
    # Too small is a thing to fix.
    quota["dimensionsInfos"][0]["details"]["value"] = "32"
    answers[("beta", "quotas", "info", "describe")] = (0, json.dumps(quota))
    rc, text = run_check(s, answers)
    assert rc == 1 and "FIX   C4A CPU quota (CPUs per VM family) in us-central1 is 32" in text
    # describe fails, list has it.
    del answers[("beta", "quotas", "info", "describe")]
    quota["dimensionsInfos"][0]["details"]["value"] = "72"
    answers[("beta", "quotas", "info", "list")] = (0, json.dumps([quota]))
    rc, text = run_check(s, answers)
    assert rc == 0 and "is 72, room for 64" in text
    # The API off or another format: the "?" line naming the quota, and no failure.
    answers[("beta", "quotas", "info", "list")] = (1, "")
    rc, text = run_check(s, answers)
    assert rc == 0, text
    assert '?     couldn\'t read the C4A CPU quota: on the Quotas page it is "CPUs per VM ' \
           'family", vm_family C4A, region us-central1' in text
    answers[("beta", "quotas", "info", "list")] = (0, "not json")
    rc, text = run_check(s, answers)
    assert rc == 0 and "couldn't read the C4A CPU quota" in text


def test_check_reads_the_disk_quota(tmp_path):
    # As Google answered on 25 Dec 2026, minutes after it had refused a machine with a 520 GB disk.
    quota = {"quotaId": "HDB-TOTAL-GB-per-project-region",
             "metric": "compute.googleapis.com/hyperdisk_balanced_total_storage",
             "dimensionsInfos": [{"dimensions": {"region": "us-central1"},
                                  "details": {"value": "500"}},
                                 {"details": {"value": "500"}}]}
    answers = check_answers(131072)
    answers[("beta", "quotas", "info", "describe", quota["quotaId"])] = (0, json.dumps(quota))
    rc, text = run_check(make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64",
                                       DISK_SIZE_GB="520"), answers)
    assert rc == 1 and "1 thing(s) to fix" in text
    assert "FIX   disk quota (Hyperdisk Balanced) in us-central1 is 500 GB, room for 520 GB" in text
    rc, text = run_check(make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64",
                                       DISK_SIZE_GB="500"), answers)
    assert rc == 0 and "ok    disk quota (Hyperdisk Balanced) in us-central1 is 500 GB" in text
    # Not readable: a "?" line with the quota's name, and no failure.
    del answers[("beta", "quotas", "info", "describe", quota["quotaId"])]
    rc, text = run_check(make_settings(tmp_path, MACHINE_TYPE="c4a-highcpu-64"), answers)
    assert rc == 0 and "?     couldn't read the Hyperdisk Balanced quota in us-central1" in text


def test_artifacts_lists_and_downloads(tmp_path):
    ctx, _fake, out = make_ctx(tmp_path)
    assert control.artifacts(ctx) == 1 and "no artifacts" in out[-1]
    ctx.store.put_bytes("artifacts/strategy-1000000.bps", b"a" * 3000)
    ctx.store.put_bytes("artifacts/strategy-2000000.bps", b"b" * 3000)
    ctx.store.put_bytes("artifacts/stages.jsonl", b'{"iterations": 1000000}\n')
    out.clear()
    assert control.artifacts(ctx) == 0
    assert "3 artifact(s)" in out[0] and any("strategy-2000000.bps" in x for x in out)
    dest = tmp_path / "got"
    assert control.artifacts(ctx, download=str(dest), only="strategy-*") == 0
    assert sorted(os.listdir(dest)) == ["strategy-1000000.bps", "strategy-2000000.bps"]
    assert "downloaded 2" in out[-1]
    ctx.store.put_bytes("artifacts/strategy-4000000.bps", b"c" * 3000)
    ctx.store.put_bytes("artifacts/stages.jsonl", b'{"iterations": 1000000}\n{"x": 1}\n')
    assert control.artifacts(ctx, download=str(dest)) == 0
    assert "downloaded 2" in out[-1] and "(2 were there already)" in out[-1]
    assert (dest / "stages.jsonl").read_text().count("\n") == 2
    assert not [n for n in os.listdir(dest) if n.endswith(".part")]


def test_artifacts_download_skips_other_jsonl_files_already_there(tmp_path):
    """Only stages.jsonl is fetched again whatever its size. Another .jsonl artifact (a job's
    results, 712 files on S1b's menu run) is skipped when it is there at the same size, and
    fetched again when its size differs. Each fetch starts gcloud once, so re-fetching every
    .jsonl made a second download of a large run crawl (4 Dec 2026)."""
    ctx, _fake, out = make_ctx(tmp_path)
    ctx.store.put_bytes("artifacts/stages.jsonl", b'{"iterations": 1}\n')
    ctx.store.put_bytes("artifacts/s1b-menu-part-t2-001.jsonl", b'{"spot": 1}\n')
    ctx.store.put_bytes("artifacts/s1b-menu-part-t2-002.jsonl", b'{"spot": 2}\n')
    ctx.store.put_bytes("artifacts/s1b-menu-summary.json", b"{}")
    dest = tmp_path / "got"
    assert control.artifacts(ctx, download=str(dest)) == 0
    assert "downloaded 4" in out[-1]
    fetched = []
    get_files = ctx.store.get_files
    ctx.store.get_files = lambda names, folder: (fetched.extend(names),
                                                 get_files(names, folder))[1]
    assert control.artifacts(ctx, download=str(dest)) == 0
    assert fetched == ["artifacts/stages.jsonl"]
    assert "downloaded 1" in out[-1] and "(3 were there already)" in out[-1]
    ctx.store.put_bytes("artifacts/s1b-menu-part-t2-002.jsonl", b'{"spot": 2, "more": 1}\n')
    fetched.clear()
    assert control.artifacts(ctx, download=str(dest)) == 0
    assert sorted(fetched) == ["artifacts/s1b-menu-part-t2-002.jsonl", "artifacts/stages.jsonl"]
    assert "more" in (dest / "s1b-menu-part-t2-002.jsonl").read_text()


def test_artifacts_download_many_in_few_gcloud_calls(tmp_path, monkeypatch):
    """Thousands of small results (a sharded job's) come down DOWNLOAD_BATCH at a time, each
    batch in one gcloud call into a folder of its own, then moved into place; a size that
    doesn't match the listing stops the download, and nothing is left half-done."""
    monkeypatch.setattr(control, "DOWNLOAD_BATCH", 4)
    ctx, _fake, out = make_ctx(tmp_path)
    for k in range(10):
        ctx.store.put_bytes(f"artifacts/s1b-r0s-t-nits-{k:02d}.json", b"r" * (k + 1))
    calls = []
    get_files = ctx.store.get_files
    ctx.store.get_files = lambda names, folder: (calls.append(len(names)),
                                                 get_files(names, folder))[1]
    dest = tmp_path / "got"
    assert control.artifacts(ctx, download=str(dest)) == 0
    assert calls == [4, 4, 2] and "downloaded 10" in out[-1]
    assert sorted(os.listdir(dest)) == [f"s1b-r0s-t-nits-{k:02d}.json" for k in range(10)]
    assert all((dest / f"s1b-r0s-t-nits-{k:02d}.json").read_bytes() == b"r" * (k + 1)
               for k in range(10))
    # A short file (the listing says otherwise) stops it, and the batch folder is gone.
    ctx.store.put_bytes("artifacts/s1b-r0s-t-nits-10.json", b"x" * 50)
    real_list = ctx.store.list
    ctx.store.list = lambda prefix: [(n, s + 1 if n.endswith("-10.json") else s)
                                     for n, s in real_list(prefix)]
    with pytest.raises(StoreError, match="s1b-r0s-t-nits-10.json: 50 bytes, the bucket lists 51"):
        control.artifacts(ctx, download=str(dest))
    assert not (dest / "s1b-r0s-t-nits-10.json").exists()
    assert sorted(os.listdir(dest)) == [f"s1b-r0s-t-nits-{k:02d}.json" for k in range(10)]


# --- whole simulated runs ------------------------------------------------------------------------

def simulation(tmp_path, iterations=400):
    """The trainer holds halfway while tmp_path/hold exists (fake_trainer.py, hold_at), so a
    test's preemption always comes halfway, however fast the machine. preempt_halfway()
    removes the file once the first machine has stopped."""
    store_dir = str(tmp_path / "bucket" / "runs" / "hu-test")
    fake_cfg = str(tmp_path / "fake.json")
    hold = tmp_path / "hold"
    hold.write_text("")
    with open(fake_cfg, "w") as f:
        json.dump({"iterations": iterations, "iteration_seconds": 0.01,
                   "checkpoint_seconds": 0.3, "checkpoint_bytes": 16384,
                   "hold_at": iterations // 2, "hold_file": str(hold)}, f)
    fake = FakeCompute(store_dir=store_dir, root=str(tmp_path), fake_cfg=fake_cfg)
    ctx, fake, out = make_ctx(tmp_path, fake=fake, BUDGET_USD="100")
    write_json(ctx.store, BUNDLE + "manifest.json", {"version": "v1"})
    return ctx, fake, out


def preempt_halfway(ctx, fake, tmp_path, iterations, name="ps-hu-test"):
    """Waits until the trainer is halfway with a checkpoint in the bucket, then Google takes
    the machine (preempt waits for its processes to exit) and the hold is lifted."""
    local_test.wait_for(
        lambda: ((read_json(ctx.store, STATUS) or {}).get("progress", {}).get("iterations") or 0)
        >= iterations // 2 and remote_checkpoints(ctx.store), 60, "halfway")
    fake.preempt(name)
    (tmp_path / "hold").unlink()


def check_finished(ctx, disk_dirs, iterations):
    events = []
    for d in disk_dirs:
        events += local_test.trainer_events(d)
    saved = [e for e in events if e.get("event") == "saved on SIGTERM"]
    resumed = [e for e in events if e.get("event") == "resumed"]
    done = [e for e in events if e.get("event") == "done"]
    assert saved and resumed and done
    assert resumed[0]["iterations"] == saved[0]["iterations"]
    assert done[-1]["digest"] == fake_trainer.expected_digest(iterations)
    assert read_json(ctx.store, STATE)["state"] == "done"
    assert len(remote_checkpoints(ctx.store)) == 3


def test_simulated_preemption_restarts_the_same_machine(tmp_path):
    ctx, fake, out = simulation(tmp_path)
    try:
        control.create_machine(ctx, 0.0, "v1")
        preempt_halfway(ctx, fake, tmp_path, 400)
        assert control.recover(ctx, once=True) == 0, out      # sees the preemption, starts
        assert fake.verbs()[-1] == "start"
        fake.wait_stopped("ps-hu-test")                       # the run finishes, powers off
        assert control.recover(ctx, once=True) == 0           # finished: nothing to do
        assert "finished" in out[-1]
        check_finished(ctx, [str(tmp_path / "disk-1")], 400)
        ev = read_json(ctx.store, RESTARTS)["events"]
        assert [e["action"] for e in ev] == ["start"]
    finally:
        fake.kill_all()


def test_simulated_preemption_with_the_machine_deleted_makes_a_new_one(tmp_path):
    ctx, fake, out = simulation(tmp_path)
    try:
        control.create_machine(ctx, 0.0, "v1")
        preempt_halfway(ctx, fake, tmp_path, 400)
        del fake.instances["ps-hu-test"]                      # termination action DELETE
        assert control.recover(ctx, once=True) == 0, out
        assert fake.verbs()[-1] == "create"
        assert fake.disks["ps-hu-test"] == "disk-2"           # an empty disk
        fake.wait_stopped("ps-hu-test")
        check_finished(ctx, [str(tmp_path / "disk-1"), str(tmp_path / "disk-2")], 400)
        st = read_json(ctx.store, STATUS)
        assert st["checkpoints"]["restored_from"]             # it came from the bucket
        assert st["cost"]["sessions"] == 2
    finally:
        fake.kill_all()

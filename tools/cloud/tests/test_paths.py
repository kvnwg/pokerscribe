"""Ways by which the only copy of a finished file could be lost, tried by the reader of the one tree's kit on
26 December 2026 (docs/research/runs/next_tree/one_tree/REVIEW.md, "The second look"). Each is a test now: in doubt
the disk stays."""
import os
import signal
import time

import pytest

from tools.cloud import control
from tools.cloud import supervisor as sup
from tools.cloud.supervisor import BUNDLE, STATE, STATUS, STOP_MARKER, read_json, write_json

from .helpers import iso
from .test_flows import STOCKOUT, Done, make_ctx, preempted_machine
from .test_supervisor import bucket_that_refuses

NAME, FILE = "ps-hu-test", "one-tree-817750000.bps"
SIX = dict(DELETE_WHEN_FINISHED="true", TERMINATION_ACTION="STOP", ZONES="us-central1-a,us-central1-b", RECREATE_AFTER_FAILED_STARTS="30",
           BUDGET_USD="30")


def said(ctx, ago=60, **more):
    write_json(ctx.store, STATUS, {"updated_at": time.time() - ago, "cost": {"total_usd": 10.0}, **more})


def unsent(ctx, fake):
    """The run is done, its last uploads failed, and the machine went off: what the supervisor leaves behind."""
    fake.add(NAME, status="TERMINATED", started=time.time() - 3600)
    said(ctx, stop_reason="unsent", unsent=[FILE])


def kept(fake, out):
    return NAME in fake.instances and "delete" not in fake.verbs() and f"NOT deleted: {NAME}" in out[-1] and "`resume`" in out[-1]


def test_a_stop_and_then_recover_keeps_the_machine(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    unsent(ctx, fake)
    control.stop(ctx)
    assert control.recover(ctx, once=True) == 1 and kept(fake, out) and FILE in out[-1]
    assert control.resume(ctx) == 0 and fake.verbs()[-1] == "start"


def test_a_stop_while_the_machine_still_saves_deletes_nothing(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    fake.add(NAME, started=time.time() - 3600)
    said(ctx, ago=5, stop_reason=None)
    write_json(ctx.store, STOP_MARKER, {})
    assert control.recover(ctx, once=True) == 1 and kept(fake, out) and "hasn't said how it ended" in out[-1]


def test_a_second_start_that_stays_silent(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    unsent(ctx, fake)
    fake.instances[NAME].update(status="RUNNING", creationTimestamp=iso(time.time() - 7200), lastStartTimestamp=iso(time.time() - 31 * 60))
    said(ctx, ago=3500, stop_reason="unsent", unsent=[FILE])
    assert control.recover(ctx, once=True) == 1
    assert read_json(ctx.store, STATE)["state"] == "failed" and fake.instances[NAME]["status"] in ("TERMINATED", "STOPPED"), out
    assert control.recover(ctx, once=True) == 1 and kept(fake, out) and FILE in out[-1]


@pytest.mark.parametrize("known", [True, False])
@pytest.mark.parametrize("who", ["machine setup failed: cargo", "the supervisor kept failing: see logs"])
def test_a_start_whose_setup_or_supervisor_fails(tmp_path, who, known):
    # vm/startup.sh, fail() and on-failure.sh: the state has no session and no list.
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    unsent(ctx, fake)
    if not known:
        said(ctx, stop_reason=None)
    write_json(ctx.store, STATE, {"state": "failed", "at": time.time(), "session": None, "detail": who})
    assert control.recover(ctx, once=True) == 1 and kept(fake, out)
    assert (FILE in out[-1]) == known and ("before anything looked at its disk" in out[-1]) != known


def test_cleanup_reads_the_machines_last_word_too(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    unsent(ctx, fake)
    asked = []
    assert control.cleanup(ctx, ask=lambda q: (asked.append(len(out)), "n")[1]) == 1
    assert f"ONLY copy of {FILE}" in "".join(out[:asked[0]]) and NAME in fake.instances
    said(ctx, stop_reason="unsent")                                 # an older supervisor wrote no names
    assert control.cleanup(ctx, ask=lambda q: "n") == 1 and f"ONLY copy of {control.LAST_FILES}" in "".join(out[-3:])
    ctx.store.put_bytes(STATUS, b"{half a re")
    assert control.cleanup(ctx, ask=lambda q: "n") == 1 and "may have the ONLY copy" in "".join(out[-3:])


@pytest.mark.parametrize("word", [{"outcome": "done"}, {"unsent": [FILE]}])
def test_taken_away_in_the_last_upload_and_no_capacity_after_it(tmp_path, word):
    sleeps = []
    ctx, fake, out = make_ctx(tmp_path, sleeps=sleeps, **{**SIX, "RECREATE_AFTER_FAILED_STARTS": "5"})
    write_json(ctx.store, BUNDLE + "manifest.json", {"version": "v1"})
    preempted_machine(fake)
    said(ctx, stop_reason="preempted", **word)
    assert control.decide(control.snapshot(ctx), ctx.s, failed_starts=30)[0] == "start"
    fake.fail["start"] = [STOCKOUT] * 8
    with pytest.raises(Done):
        control.recover(ctx)
    assert fake.verbs().count("start") == 9 and not {"delete", "create"} & set(fake.verbs())
    # In the middle of the training the bucket's checkpoint is enough: a new machine may take over, as before.
    # (Its word is younger than its last start. A minute old, it would lie on the border of what still counts.)
    said(ctx, ago=0, stop_reason="preempted", unsent=[])
    fake.instances[NAME]["status"] = "TERMINATED"
    assert control.decide(control.snapshot(ctx), ctx.s, failed_starts=30)[0] == "recreate"


def test_a_stop_by_hand_isnt_undone(tmp_path):
    # Somebody stops the machine in the last upload, not Google and not the tools: recover leaves it off, and its disk alone.
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    fake.add(NAME, status="TERMINATED", started=time.time() - 3600)
    said(ctx, stop_reason="shutdown", unsent=[FILE])
    assert control.recover(ctx, once=True) == 1 and fake.verbs() == [] and "not by a Spot preemption" in out[-1]


def test_no_word_got_out(tmp_path):
    # The network is what failed: status.json still says that the run goes on.
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    fake.add(NAME, status="TERMINATED", started=time.time() - 3600)
    said(ctx, ago=300, stop_reason=None)
    assert control.recover(ctx, once=True) == 1 and fake.verbs() == []


@pytest.mark.parametrize("state", ["done", "failed", "stopped"])
def test_after_not_deleted_resume_starts_it_and_recover_never_does(tmp_path, state):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    fake.add(NAME, status="TERMINATED", started=time.time() - 3600)
    said(ctx, stop_reason=None, outcome=state, unsent=[FILE])
    write_json(ctx.store, STATE, {"state": state, "session": "x", "detail": "d", "unsent": [FILE]})
    for _ in range(3):
        assert control.recover(ctx, once=True) == 1 and kept(fake, out) and "start" not in fake.verbs()
    fake.fail["start"] = [STOCKOUT]
    assert control.resume(ctx) == 1 and read_json(ctx.store, STATE) is None
    # The state is gone and the start failed: the machine's own last word still keeps the disk.
    assert control.snapshot(ctx)["unsent"] == [FILE]
    assert control.resume(ctx) == 0 and fake.verbs()[-1] == "start" and "delete" not in fake.verbs()


def test_a_new_disk_has_nothing_of_the_old_one(tmp_path):
    ctx, fake, out = make_ctx(tmp_path, **SIX)
    unsent(ctx, fake)
    said(ctx, ago=7200, stop_reason="unsent", unsent=[FILE])        # written by a machine that is gone
    assert control.snapshot(ctx)["unsent"] == []


# --- what the real supervisor writes -------------------------------------------------------------

def test_a_preempted_finished_run_names_its_files_until_they_are_up(tmp_path, monkeypatch):
    boot, store, mdir, refused = bucket_that_refuses(tmp_path, monkeypatch, tries=2)
    going = {"down": True}
    real = sup.Supervisor.flush_big

    def flush_big(self, lane):                                      # Google's notice comes in the last upload
        if going["down"]:
            self.preempted = True
        return real(self, lane)
    monkeypatch.setattr(sup.Supervisor, "flush_big", flush_big)
    state, status, gone, off = boot()
    assert (state, status["stop_reason"], status["unsent"], gone) == (None, "preempted", ["new-30.bps"], False)
    # The next start says it in its first report, before it has looked at anything, and also if it is taken away at once.
    first, write = [], sup.Supervisor.write_status

    def write_status(self):
        write(self)
        first.append(read_json(store, STATUS)["unsent"])
    monkeypatch.setattr(sup.Supervisor, "write_status", write_status)
    fetch = sup.Supervisor._init_checkpoints
    monkeypatch.setattr(sup.Supervisor, "_init_checkpoints", lambda self: self._on_signal(signal.SIGTERM, None))
    state, status, gone, off = boot()
    assert first[0] == ["new-30.bps"] == status["unsent"] and state is None and not gone
    # The one after it sends the file, takes the name back and deletes the machine.
    monkeypatch.setattr(sup.Supervisor, "_init_checkpoints", fetch)
    going["down"] = False
    refused.extend(["x"] * 5)
    first.clear()
    state, status, gone, off = boot()
    assert first[0] == ["new-30.bps"] and status["unsent"] == [] and (state["state"], gone) == ("done", True) and "unsent" not in state
    assert store.get_bytes(sup.ARTIFACTS + "new-30.bps") == b"f" * 5000 and not os.path.exists(mdir / "unsent.json")

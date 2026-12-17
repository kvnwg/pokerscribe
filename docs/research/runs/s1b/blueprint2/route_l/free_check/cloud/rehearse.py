"""The free check's cloud training rehearsed at $0 (LAUNCH_CLOUD.md, "The dry runs"): the real
supervisor (tools/cloud/supervisor.py) runs the real trainer (the blueprint crate's cloud mode,
built from this checkout as the machine builds it) on a config of vlm.json's shape, with a
local folder for the bucket.

    PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/free_check/cloud/rehearse.py \\
        --trainer engine/target/release/blueprint --tables /root/abstraction/k10 --out FILE

The config is cloud/vlm.json with three changes only, so a run takes minutes: the six-test menu
(3.3 million information sets, not 213 million), stages from 500,000 (not 16 million), and an
end at 4 million (part 1) or 2 million (part 2). The tables' path stays the bundle's
(/opt/pscloud/bundle/files/k10, pointed at --tables as local-test does) and the trainer gets
`--threads 2` as the machines get `--threads 32`. The artifact patterns are the settings'.

1. tools.cloud's dress rehearsal (`local_test.run_trainer`): machine 1 trains, gets SIGTERM
   after two stages and saves; machine 2 starts empty, gets the checkpoint and the stages back,
   resumes at that iteration, and stops at the stop marker after three stages.
2. To the end, with DELETE_WHEN_FINISHED, which this PR added to tools/cloud: one machine trains
   to the config's end, the trainer exits, the supervisor uploads and only then runs the delete
   command (here a stand-in that writes down what the bucket holds at that moment). Checks: the
   run's state is done, every stage file and the logs were in the bucket before the delete, and
   the machine was not powered off instead.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import tempfile
import time

from tools.cloud import local_test as LT
from tools.cloud.supervisor import STATE, LocalStore, read_json

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS = ("strategy-*.bps", "*.jsonl")   # ARTIFACT_PATTERNS in both settings examples


def config(dest: str, until: int) -> str:
    with open(os.path.join(HERE, "vlm.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["spec"]["menu"] = "six-test"
    cfg["until"] = until
    cfg["strategies"] = {"first": 500_000, "factor": 2}
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    return dest


def to_the_end(root: str, trainer: list[str], tables: str, say=print) -> dict:
    store_dir = os.path.join(root, "bucket", "runs", "fc-end")
    store = LocalStore(store_dir)
    cfg, _ = LT.local_config(config(os.path.join(root, "end.json"), 2_000_000), [tables],
                             os.path.join(root, "config", "end.json"))
    marker = os.path.join(root, "deleted.json")
    record = ("import json, os, sys; m, s = sys.argv[1:]; "
              "a = sorted(n for n in os.listdir(os.path.join(s, 'artifacts'))); "
              "st = json.load(open(os.path.join(s, 'state.json'))) "
              "if os.path.exists(os.path.join(s, 'state.json')) else None; "
              "json.dump({'artifacts': a, 'state': st}, open(m, 'w'))")
    run_json = LT.run_config(
        root, "machine-1", store_dir, cfg, trainer=list(trainer), trainer_args=["--threads", "2"],
        artifact_patterns=list(PATTERNS), machine_type="local", status_seconds=5.0,
        control_seconds=2.0, settle_seconds=2.0, scan_seconds=1.0, stop_grace_seconds=900.0,
        final_upload_seconds=900.0, delete_when_finished=True,
        self_delete=[sys.executable, "-c", record, marker, store_dir])
    t0 = time.time()
    p = LT.start_supervisor(run_json, os.path.join(root, "machine-1.supervisor.out"))
    try:
        rc = p.wait(timeout=1800)
    except BaseException:
        os.killpg(p.pid, signal.SIGKILL)
        raise
    assert rc == 0, f"supervisor exited with {rc}"
    state = read_json(store, STATE)
    assert state and state["state"] == "done", state
    assert os.path.exists(marker), "the delete command did not run"
    with open(marker, encoding="utf-8") as f:
        seen = json.load(f)
    lines = LT.stage_lines(store)
    stages = [os.path.basename(ln["strategy"]) for ln in lines if ln.get("strategy")]
    assert [ln["iterations"] for ln in lines] == [500_000, 1_000_000, 2_000_000], lines
    missing = [s for s in stages + ["stages.jsonl"] if s not in seen["artifacts"]]
    assert not missing, f"not in the bucket when the machine was deleted: {missing}"
    assert "strategy.bps" not in seen["artifacts"], "the last stage's second name was uploaded"
    assert (seen["state"] or {}).get("state") == "done", seen["state"]
    assert not os.path.exists(os.path.join(root, "machine-1", "powered-off")), \
        "powered off as well as deleted"
    out = {"seconds": round(time.time() - t0, 1), "state": state["state"],
           "in_bucket_at_delete": seen["artifacts"], "stages": stages}
    say(f"to the end: done in {out['seconds']} s; at the delete the bucket held "
        f"{', '.join(seen['artifacts'])}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--trainer", required=True, help="the blueprint binary built from here")
    ap.add_argument("--tables", required=True, help="the k10 tables' folder")
    ap.add_argument("--out", required=True, help="the report (JSON)")
    a = ap.parse_args(argv)
    trainer = [os.path.abspath(a.trainer)]
    report = {"trainer": trainer[0]}
    with tempfile.TemporaryDirectory(prefix="fc-cloud-rehearsal-") as root:
        cfg = config(os.path.join(root, "rehearsal.json"), 4_000_000)
        print("part 1: tools.cloud's dress rehearsal")
        r1 = LT.run_trainer(os.path.join(root, "p1"), trainer, cfg, files=[a.tables],
                            trainer_args=["--threads", "2"], sigterm_after=2, stop_after=3,
                            timeout_minutes=30, patterns=PATTERNS)
        report["part1"] = {k: r1[k] for k in (
            "rewritten", "trainer_args", "stopped_at", "resumed_at", "stopped_again_at",
            "state", "machine1_stop_seconds", "machine2_resume_seconds",
            "machine2_stop_seconds", "trainer_peak_bytes", "seconds") if k in r1}
        report["part1"]["stages"] = [ln["iterations"] for ln in r1["stages"]]
        print("part 2: to the end, DELETE_WHEN_FINISHED")
        os.makedirs(os.path.join(root, "p2"))
        report["part2"] = to_the_end(os.path.join(root, "p2"), trainer, a.tables)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    print("rehearsal passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

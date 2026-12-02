"""tools/cloud's local test with the real blueprint trainer on a dense table run (S1a).

    python docs/research/runs/phase8b/s1a/cloud_local_dense.py \
        --trainer engine/target/release/blueprint --tables ~/abstraction/k10

As `runs/phase5_gate/cloud_local_test.py`, with a table spec (3 seats, 10bb, `minimal`) on
Pluribus's memory layout (`training.dense`), stages, and the supervisor's default artifact
patterns (`*.bps`, `*.jsonl`), which carry the snapshot files. Machine 1 starts fresh; once
a checkpoint past the third snapshot is in the bucket, every process gets SIGTERM. Machine 2
starts with an empty disk: the supervisor puts back the newest checkpoint and the artifacts,
the snapshots among them, and the run finishes. Checks: the trainer saved on SIGTERM and
exited with 75; machine 2 resumed at exactly that iteration and finished; every snapshot of
the schedule is on machine 2's disk and in the bucket; no stage line reports a missing
snapshot; the final file averages all of them; `blueprint export` from the last checkpoint
gives the same strategy; the run's state is "done".
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.cloud.local_test import run_config, start_supervisor, trainer_events, wait_for  # noqa: E402
from tools.cloud.supervisor import STATE, STATUS, LocalStore, read_json, remote_checkpoints  # noqa: E402


def schedule(first, every, until):
    return list(range(first, until + 1, every))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trainer", required=True)
    ap.add_argument("--tables", required=True)
    ap.add_argument("--until", type=int, default=8_000_000)
    ap.add_argument("--keep", help="keep the run's files in this folder")
    a = ap.parse_args()
    root = a.keep or tempfile.mkdtemp(prefix="blueprint-cloud-dense-")
    os.makedirs(root, exist_ok=True)
    store_dir = os.path.join(root, "bucket", "runs", "local-test")
    store = LocalStore(store_dir)
    config = os.path.join(root, "trainer.json")
    every = a.until // 8
    spec = {"players": 3, "stack_bb": 10, "menu": "minimal",
            "abstraction": os.path.expanduser(a.tables),
            "training": {"seed": 1, "threads": 2, "compact_scale": 100.0, "regret_floor": -3.1e6,
                         "linear": [every // 4, a.until // 2], "pruning": None,
                         "dense": {"first_snapshot": every, "snapshot_every": every}}}
    with open(config, "w") as f:
        json.dump({"spec": spec, "until": a.until, "every_minutes": 0.05,
                   "strategies": {"first": a.until // 4, "factor": 2}}, f)
    points = schedule(every, every, a.until)
    trainer = [os.path.abspath(a.trainer)]
    over = dict(trainer=trainer, machine_type="local", stop_grace_seconds=60.0,
                artifact_patterns=["*.bps", "*.jsonl"])

    print("machine 1: fresh start")
    p1 = start_supervisor(run_config(root, "machine-1", store_dir, config, **over),
                          os.path.join(root, "machine-1.supervisor.out"))

    def snapshots_in_bucket():
        return sorted(int(o.split("snapshot-")[1].split(".")[0])
                      for o, _ in store.list("artifacts/") if "snapshot-" in o)

    def past_third_snapshot():
        st = read_json(store, STATUS)
        it = st and st["progress"].get("iterations")
        return (it and it > 3 * every and remote_checkpoints(store)
                and len(snapshots_in_bucket()) >= 3)

    wait_for(past_third_snapshot, 600, "machine 1 to pass three snapshots", poll=0.2)
    print(f"machine 1: at iteration {read_json(store, STATUS)['progress']['iterations']}, "
          f"snapshots in the bucket {snapshots_in_bucket()}; SIGTERM to every process")
    os.killpg(p1.pid, signal.SIGTERM)
    assert p1.wait(timeout=120) == 0
    assert read_json(store, STATE) is None, "a stopped machine must not end the run"
    saved = [e for e in trainer_events(os.path.join(root, "machine-1"))
             if e.get("event") == "saved on SIGTERM"]
    assert saved, "trainer 1 did not save on SIGTERM"
    saved_at = int(saved[-1]["iterations"])
    print(f"machine 1: saved at iteration {saved_at}")

    print("machine 2: new machine, empty disk")
    p2 = start_supervisor(run_config(root, "machine-2", store_dir, config, **over),
                          os.path.join(root, "machine-2.supervisor.out"))
    assert p2.wait(timeout=1800) == 0
    m2 = os.path.join(root, "machine-2")
    events = trainer_events(m2)
    resumed = [e for e in events if e.get("event") == "resumed"]
    assert resumed and int(resumed[0]["iterations"]) == saved_at, resumed
    done = [e for e in events if e.get("event") == "done"]
    assert done and done[-1]["iterations"] == a.until, done
    stages = [e for e in events if e.get("event") == "stage"]
    assert stages, "no stage on machine 2"
    for s in stages:
        assert s["change_scope"] == "preflop", s
        assert s["dense"]["snapshots_missing"] == [], s["dense"]
        assert s["dense"]["snapshots"] == [p for p in points if p <= s["iterations"]], s["dense"]
    ck = os.path.join(m2, "checkpoints")
    on_disk = sorted(int(n.split("-")[1].split(".")[0]) for n in os.listdir(ck)
                     if n.startswith("snapshot-") and n.endswith(".bps"))
    assert on_disk == points, (on_disk, points)
    assert snapshots_in_bucket() == points, snapshots_in_bucket()
    info = json.loads(subprocess.run([trainer[0], "info", os.path.join(ck, "strategy.bps")],
                                     capture_output=True, text=True, check=True).stdout)
    header = info.get("header", info)
    assert header["snapshots"] == points, header.get("snapshots")
    out = os.path.join(root, "exported.bps")
    line = json.loads(subprocess.run(
        [trainer[0], "export", "--config", config, "--checkpoint",
         os.path.join(ck, "checkpoint.ckpt"), "--out", out],
        capture_output=True, text=True, check=True).stdout)
    assert line["snapshots"] == points and line["snapshots_missing"] == [], line

    def probs(path):
        with open(path, "rb") as f:
            data = f.read()
        h = int.from_bytes(data[12:16], "little")
        return data[16 + h:-8]

    assert probs(out) == probs(os.path.join(ck, "strategy.bps")), "export differs"
    state = read_json(store, STATE)
    assert state and state["state"] == "done", state
    st = read_json(store, STATUS)
    restored = st.get("artifacts", {}).get("restored")
    print(f"machine 2: resumed at {saved_at}, finished at {a.until}; snapshots {points} on "
          f"its disk and in the bucket (artifacts restored at boot: {restored}); the final "
          f"file averages all {len(points)}; export from the checkpoint is the same strategy; "
          f"state {state['state']}")
    print("all checks passed")


if __name__ == "__main__":
    t = time.time()
    main()
    print(f"{time.time() - t:.0f} s")

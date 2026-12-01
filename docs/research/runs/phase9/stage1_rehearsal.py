"""tools/cloud's local test with Stage 1's job (``python3 -m tools.valuenet.job``) as the
trainer and the real engine, on a small blueprint and with phase9.json's sizes cut down.

    python docs/research/runs/phase9/stage1_rehearsal.py --search engine/target/release/search \\
        --strategy <strategy file> --tables ~/abstraction/k200 [--threads 4] [--keep DIR]

The real supervisor (tools/cloud/supervisor.py) runs the job with a local folder as the bucket,
as on the rented machine, with ``cloud-stage1.env.example``'s artifact patterns, checkpoint and
reused parts, and ``phase9.json`` (its paths under /opt/pscloud/bundle/files pointed at the
local copies, and the sizes below). Each machine has the same folder path, emptied before it
starts, as a new machine's disk.

0. The leaf table parts are built for the small blueprint with the plan's leaf settings and put
   in the bucket as another run's artifacts (``hu-phase7-512m``, as the real parts are).
1. Machine 1 starts fresh: the parts are put on its disk, the data job puts the table together
   from them and starts. Once its first shard of solves is in the bucket, every process gets
   SIGTERM (as when Google stops a Spot machine): the job exits 75 at once.
2. Machine 2 starts with an empty disk: the supervisor puts back the checkpoint, the parts and
   the data job's files; the data job goes on from the unit it gave up, T is trained, and once
   ``noise.json`` is written (F's labels are next) every process gets SIGTERM again.
3. Machine 3 starts with an empty disk: everything comes back; it runs no data job and trains
   no T, makes the arrays again, trains F, runs O1 and ends "done".
4. Checks: exit 75 within seconds of each SIGTERM; no part built; the units and the networks
   done before a move not done again; every result in the bucket, and no table file, part or
   array; ``gate.py 1`` on the bucket's files agrees with every decision.
"""
import argparse
import glob
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, ROOT)

from tools.cloud import control, settings  # noqa: E402
from tools.cloud.local_test import local_config, run_config, trainer_events, wait_for  # noqa: E402
from tools.cloud.supervisor import (ARTIFACTS, SESSIONS, STATE, STATUS, LocalStore,  # noqa: E402
                                    read_json, remote_checkpoints)

VM = settings.VM_FILES
# The plan's sizes for the rehearsal; every other setting is phase9.json's.
SMALL_DATA = {
    "leaf": {"deals": 200000, "part_nodes": 32},
    "agent": {"flop_iterations": 60, "turn_iterations": 40, "river_iterations": 100},
    "harvest": [{"set": "train", "seed": 5211, "deals": 8, "chunk": 4},
                {"set": "test", "seed": 5214, "deals": 4, "chunk": 4}],
    "random": [{"set": "train", "seed": 5201, "count": 12},
               {"set": "test", "seed": 5202, "count": 6},
               {"set": "train", "seed": 5261, "count": 400, "solve": False, "chunk": 200}],
    "select": {"train": 24, "test": 8},
    "solve": {"iterations": 300, "shard": 8},
    "noise": {"count": 4, "iterations": 600},
}
SMALL_NETWORKS = {
    "sizes": {"S": [32], "M": [64], "L": [128]},
    "learning_curve_first": 10,
    "training": {"epochs": 20, "patience": 4, "lr_patience": 2, "batch": 64},
}


def small_plan(strategy_name: str) -> dict:
    with open(os.path.join(HERE, "phase9.json"), encoding="utf-8") as f:
        plan = json.load(f)
    d = plan["data"]
    for key, over in SMALL_DATA.items():
        if isinstance(over, dict):
            d[key].update(over)
        else:
            d[key] = over
    d["strategy"] = f"{VM}/{strategy_name}"
    for key, over in SMALL_NETWORKS.items():
        if key == "training":
            plan["networks"]["training"].update(over)
        else:
            plan["networks"][key] = over
    return plan


def example_run_config(tmp: str) -> dict:
    """control.run_config of cloud-stage1.env.example, names and files made up."""
    with open(os.path.join(HERE, "cloud-stage1.env.example"), encoding="utf-8") as f:
        text = f.read()
    os.makedirs(os.path.join(tmp, "k200"), exist_ok=True)
    for name in ("strategy-512000000.bps", os.path.join("k200", "river.abs")):
        with open(os.path.join(tmp, name), "w") as f:
            f.write("x")
    text = (text.replace("PROJECT=\n", "PROJECT=test-project\n").replace("BUCKET=\n", "BUCKET=test-bucket\n")
            .replace("SERVICE_ACCOUNT=\n", "SERVICE_ACCOUNT=pscloud-trainer@test-project.iam.gserviceaccount.com\n")
            .replace("TRAINER_FILES=~/phase6/run1/strategy-512000000.bps,~/abstraction/k200",
                     f"TRAINER_FILES={tmp}/strategy-512000000.bps,{tmp}/k200")
            .replace("TRAINER_CONFIG=docs/", f"TRAINER_CONFIG={ROOT}/docs/"))
    path = os.path.join(tmp, "cloud.env")
    with open(path, "w") as f:
        f.write(text)
    s = settings.load(path, environ={})
    assert s.problems(for_launch=False) == [], s.problems(for_launch=False)
    return control.run_config(s)


def engine_lines(machine_dir: str) -> list:
    return [e["engine"] for e in trainer_events(machine_dir) if isinstance(e.get("engine"), dict)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--search", required=True, help="the search binary")
    ap.add_argument("--strategy", required=True, help="a strategy file (any heads-up blueprint)")
    ap.add_argument("--tables", required=True, help="its bucket tables")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--keep", help="keep the run's files in this folder")
    a = ap.parse_args()
    t0 = time.time()
    root = a.keep or tempfile.mkdtemp(prefix="stage1-rehearsal-")
    os.makedirs(root, exist_ok=True)
    search = os.path.abspath(a.search)
    strategy = os.path.abspath(os.path.expanduser(a.strategy))
    tables = os.path.abspath(os.path.expanduser(a.tables)).rstrip(os.sep)
    rc = example_run_config(os.path.join(root, "settings"))
    plan = small_plan(os.path.basename(strategy))
    plan["data"]["tables"] = f"{VM}/{os.path.basename(tables)}"
    machine_plan = os.path.join(root, "phase9.json")
    with open(machine_plan, "w") as f:
        json.dump(plan, f, indent=1)
    config, changed = local_config(machine_plan, [strategy, tables], os.path.join(root, "config", "phase9.json"))
    for c in changed:
        print(f"config: {c}")
    out = {"threads": a.threads}

    # 0. The parts, as another run's artifacts.
    leaf = {"strategy": strategy, "tables": tables, **{k: plan["data"]["leaf"][k] for k in
                                                        ("deals", "seed", "lanes", "part_nodes")}}
    parts_dir = os.path.join(root, "parts")
    os.makedirs(parts_dir, exist_ok=True)
    with open(os.path.join(root, "leaf.json"), "w") as f:
        json.dump(leaf, f)
    t = time.time()
    subprocess.run([search, "--config", os.path.join(root, "leaf.json"), "--checkpoint-dir", parts_dir,
                    "--threads", str(a.threads)], check=True, stdout=subprocess.DEVNULL)
    phase7 = LocalStore(os.path.join(root, "bucket", "runs", "hu-phase7-512m"))
    parts = sorted(glob.glob(os.path.join(parts_dir, "part-*.leafpart")))
    assert parts, "no parts built"
    for p in parts:
        phase7.put_file(ARTIFACTS + os.path.basename(p), p)
    out["parts"] = len(parts)
    out["parts_seconds"] = round(time.time() - t, 1)
    print(f"0: {len(parts)} leaf table parts in the bucket as hu-phase7-512m's ({out['parts_seconds']} s)")

    store_dir = os.path.join(root, "bucket", "runs", "p9-data")
    store = LocalStore(store_dir)
    disk = os.path.join(root, "disk")
    over = dict(trainer=[sys.executable, "-m", "tools.valuenet.job"],
                trainer_args=["--threads", str(a.threads)], checkpoint_dir=disk,
                artifact_patterns=rc["artifact_patterns"], checkpoint_pattern=rc["checkpoint_pattern"],
                reuse_artifacts=rc["reuse_artifacts"], keep_checkpoints=rc["keep_checkpoints"],
                machine_type="local", status_seconds=2.0, control_seconds=1.0, settle_seconds=1.0,
                scan_seconds=0.5, stop_grace_seconds=120.0, final_upload_seconds=600.0)
    env = dict(os.environ, PYTHONPATH=ROOT, PSCLOUD_ENGINE_BIN=search)

    def in_bucket():
        return sorted(n[len(ARTIFACTS):] for n, _ in store.list(ARTIFACTS))

    def start(name):
        shutil.rmtree(disk, ignore_errors=True)
        log = open(os.path.join(root, f"{name}.supervisor.out"), "ab")
        return subprocess.Popen([sys.executable, os.path.join(ROOT, "tools", "cloud", "supervisor.py"),
                                 "--run-config", run_config(root, name, store_dir, config, **over)],
                                stdout=log, stderr=subprocess.STDOUT, start_new_session=True, env=env)

    def stop(p, name):
        at = time.time()
        os.killpg(p.pid, signal.SIGTERM)
        assert p.wait(timeout=600) == 0
        st = read_json(store, STATUS)
        assert st["stop_reason"] == "shutdown", st["stop_reason"]
        assert (st["trainer"] or {}).get("exit_code") == 75, st["trainer"]
        assert read_json(store, STATE) is None, "a stopped machine must not end the run"
        out[f"{name}_stop_seconds"] = round(time.time() - at, 1)
        return st

    def guarded(p, f):
        try:
            return f()
        except BaseException:
            os.killpg(p.pid, signal.SIGKILL)
            raise

    # 1.
    print("machine 1: fresh start")
    m1 = os.path.join(root, "machine-1")
    t = time.time()
    p = start("machine-1")
    guarded(p, lambda: wait_for(lambda: "shard-00000.vex" in in_bucket(), 3600, "the first shard", poll=0.2))
    out["machine1_first_shard_seconds"] = round(time.time() - t, 1)
    st1 = stop(p, "machine1")
    ev1 = engine_lines(m1)
    assert not [e for e in ev1 if "part_seconds" in e], "machine 1 built a part"
    assert [e for e in ev1 if e.get("event") == "leaf tables built"], "the table was not put together"
    assert [e for e in ev1 if e.get("event") == "saved on SIGTERM"], "the data job did not save"
    assert remote_checkpoints(store), "no checkpoint in the bucket"
    before1 = set(in_bucket())
    assert not [n for n in before1 if n.endswith((".leafpart", ".leaf"))]
    print(f"machine 1: exit 75 in the data job's solves; {len(before1)} files in the bucket; "
          f"supervisor done {out['machine1_stop_seconds']} s after SIGTERM")

    # 2.
    print("machine 2: new machine, empty disk")
    m2 = os.path.join(root, "machine-2")
    t = time.time()
    p = start("machine-2")
    guarded(p, lambda: wait_for(lambda: [e for e in engine_lines(m2) if e.get("event") == "resumed"],
                                600, "the data job to resume", poll=0.2))
    out["machine2_resume_seconds"] = round(time.time() - t, 1)
    guarded(p, lambda: wait_for(lambda: os.path.exists(os.path.join(disk, "noise.json")), 3600,
                                "noise.json", poll=0.02))
    st2 = stop(p, "machine2")
    ev2 = engine_lines(m2)
    assert not [e for e in ev2 if "part_seconds" in e], "machine 2 built a part"
    redone = [e["file"] for e in ev2 if e.get("step") == "harvest" and e.get("file") in before1]
    assert not redone, f"harvest chunks played again: {redone}"
    shards_before = sorted(n for n in before1 if n.startswith("shard-") and n.endswith(".vex"))
    solved = [f"shard-{e['shard']:05d}.vex" for e in ev2 if e.get("step") == "solve" and "shard" in e]
    assert not set(solved) & set(shards_before), (solved, shards_before)
    t_names = sorted(n for n in in_bucket() if n.startswith("t-") and n.endswith(".psvnet")) + ["t-test.json", "noise.json"]
    assert len(t_names) >= 3 and all(n in in_bucket() for n in t_names), t_names
    t_bytes = {n: open(store.url(ARTIFACTS + n), "rb").read() for n in t_names}
    print(f"machine 2: resumed after {out['machine2_resume_seconds']} s; kept {len(shards_before)} shard(s) and "
          f"the harvest; trained T; exit 75 before F")

    # 3.
    print("machine 3: new machine, empty disk")
    m3 = os.path.join(root, "machine-3")
    p = start("machine-3")
    assert guarded(p, lambda: p.wait(timeout=7200)) == 0
    state = read_json(store, STATE)
    assert state and state["state"] == "done", state
    lines3 = trainer_events(m3)
    runs = [e["run"].split()[1] for e in lines3 if "run" in e]
    assert "valuedata" not in runs and "netdata" in runs and "netvalues" in runs and "o1" in runs, runs
    assert not [e for e in lines3 if e.get("step") == "train" and e.get("net", "").startswith("t-")]
    names = in_bucket()
    for f in ["t.json", "f-train.json", "t-test.json", "noise.json", "o1.jsonl", "o1.json", "stage1.json",
              "stage1.md", "manifest.json", "tables-test.tab", "pool-train.pbs", "f-S.psvnet", "f-M.psvnet"]:
        assert f in names, f
    assert not [n for n in names if n.endswith((".leafpart", ".leaf", ".npy", ".part", ".state"))]
    for n, data in t_bytes.items():
        assert open(store.url(ARTIFACTS + n), "rb").read() == data, f"{n} changed"
    assert len(store.list(SESSIONS)) == 3, "three sessions recorded"
    got = os.path.join(root, "downloaded")
    os.makedirs(got, exist_ok=True)
    for n in names:
        shutil.copyfile(store.url(ARTIFACTS + n), os.path.join(got, n))
    spec = importlib.util.spec_from_file_location("phase9_gate", os.path.join(HERE, "gate.py"))
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    with open(config, encoding="utf-8") as f:           # the plan the job read
        p_plan = json.load(f)
    p_plan["_sha256"] = gate.sha256_file(config)
    g = gate.stage1(got, p_plan)
    assert g["differences"] == [], g["differences"]
    st3 = read_json(store, STATUS)
    with open(os.path.join(got, "stage1.json"), encoding="utf-8") as f:
        s1 = json.load(f)
    peaks = [(st.get("memory") or {}).get("session_trainer_peak_bytes") for st in (st1, st2, st3)]
    out.update(results=len(names), bucket_bytes=sum(sz for _, sz in store.list(ARTIFACTS)),
               t_kept=s1["t"]["chosen"], f_kept=s1["f"]["chosen"], o1_z=s1["o1"]["z"], next=g["next"],
               trainer_peak_bytes=max([x for x in peaks if x] or [0]) or None,
               seconds=round(time.time() - t0, 1))
    print(f"machine 3: no data job, no T; F, O1, the report; state done; {len(names)} files in the bucket; "
          f"gate.py agrees")
    print(json.dumps(out))
    print("all checks passed")
    if not a.keep:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()

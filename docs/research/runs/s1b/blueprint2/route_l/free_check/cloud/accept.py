"""Takes one arm's stage files as the relay delivered them (LAUNCH_CLOUD.md, "In the
container"; plan.json, amendment 1) and makes them the readings' files, or refuses them.

    python3 accept.py --run Vlm --got DIR --receive-log FILE [--fc /root/fc-cloud] [--rec DIR]

DIR holds what `relay.py receive` wrote (RUN-16000000.bps, RUN-1024000000.bps, RUN-stages.jsonl)
and FILE its output (one JSON line a file: the sha256 the relay checked, the bucket object it
came from, the relay's commit). Checks, for each of the two stage files: its sha256 is the
relay's; its header says the stage's iterations; its training spec is the pinned spec
(specs/RUN.json, sha256 in plan.json) apart from the two settings amendment 1 names, the tables'
path (the machine's bundle copy) and the thread count (32 on a 32-vCPU machine, 64 on a 64-vCPU
one: amendment 2), the same in both files; its tables' checksums are the k10 tables' (the ones
this container's trainings recorded); and stages.jsonl, the machine's log, names it. The other
arm's cloud files, if already accepted, must have the same thread count (amendment 2: both arms
on the same). Then the file is moved to FC/runs/RUN/strategy-N.bps and a "done" line goes to
REC/RUN/train.jsonl, the record readings.sh checks (REC=... bash readings.sh). Nothing is
written unless every check passes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FC_DIR = os.path.dirname(HERE)
STAGES = (16_000_000, 1_024_000_000)
MACHINE_TABLES = "/opt/pscloud/bundle/files/k10"
# The thread counts amendment 2 allows: 32 (path P32) or 64 (paths S and P), the same for both arms.
THREADS = (32, 64)
# The k10 tables' checksums as the stage files' headers give them (this container's Vlm files).
K10_CHECKSUMS = ["2e5a07f7749f10bd", "b472b71710cced64", "dcea9e9f1c2c1500"]


def header(path: str) -> dict:
    """The JSON header at the start of a stage file."""
    with open(path, "rb") as f:
        head = f.read(1 << 16)
    start = head.index(b"{")
    h, _ = json.JSONDecoder().raw_decode(head[start:].decode("latin-1"))
    return h


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check(run: str, got: str, log: str) -> list:
    """The files to accept, as (stage, path, record), or SystemExit naming the first problem."""
    plan = json.load(open(os.path.join(FC_DIR, "plan.json"), encoding="utf-8"))
    spec_path = os.path.join(FC_DIR, plan["files"][run]["spec"])
    with open(spec_path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != plan["files"][run]["spec_sha256"]:
            raise SystemExit(f"{spec_path} is not plan.json's")
    spec = json.load(open(spec_path, encoding="utf-8"))
    want = json.loads(json.dumps(spec))
    want["abstraction"] = MACHINE_TABLES
    threads = None
    relayed = {}
    with open(log, encoding="utf-8") as f:
        for line in f:
            if line.startswith("{"):
                d = json.loads(line)
                if "label" in d:
                    relayed[d["label"]] = d
    stages_file = os.path.join(got, f"{run}-stages.jsonl")
    named = set()
    if os.path.exists(stages_file):
        for line in open(stages_file, encoding="utf-8"):
            if line.startswith("{"):
                d = json.loads(line)
                if d.get("strategy"):
                    named.add((os.path.basename(d["strategy"]), d.get("iterations")))
    out = []
    for n in STAGES:
        label = f"{run}-{n}.bps"
        path = os.path.join(got, label)
        r = relayed.get(label)
        if r is None or not os.path.exists(path):
            raise SystemExit(f"{label}: not received")
        digest = sha256(path)
        if digest != r["sha256"]:
            raise SystemExit(f"{label}: sha256 {digest}, the relay's {r['sha256']}")
        h = header(path)
        if h.get("iterations") != n:
            raise SystemExit(f"{label}: the header says {h.get('iterations')} iterations")
        table = {k: v for k, v in (h.get("table") or {}).items()}
        tr = dict(table.get("training") or {})
        if tr.get("pruning") is None:
            tr.pop("pruning", None)
        table["training"] = tr
        if tr.get("threads") not in THREADS:
            raise SystemExit(f"{label}: {tr.get('threads')} threads: not the pinned spec with the "
                             f"machine's tables and one of {THREADS} threads")
        if threads is not None and tr["threads"] != threads:
            raise SystemExit(f"{label}: {tr['threads']} threads, the other stage {threads}")
        threads = tr["threads"]
        want["training"]["threads"] = threads
        if table != want:
            raise SystemExit(f"{label}: the header's spec {json.dumps(h.get('table'))} is not the "
                             f"pinned spec with the machine's tables and {threads} threads")
        if (h.get("tables") or {}).get("checksums") != K10_CHECKSUMS:
            raise SystemExit(f"{label}: tables {h.get('tables')}, not k10's")
        if (f"strategy-{n}.bps", n) not in named:
            raise SystemExit(f"{label}: stages.jsonl doesn't name strategy-{n}.bps at {n}")
        out.append((n, path, {
            "run": run, "done": n, "sha256": digest, "source": "cloud",
            "bucket_object": r.get("source"), "relay_commit": r.get("commit"),
            "train_seconds": h.get("train_seconds"), "threads": tr.get("threads")}))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", required=True, choices=("Vlm", "C"))
    ap.add_argument("--got", required=True, help="the folder relay.py receive wrote")
    ap.add_argument("--receive-log", required=True, help="relay.py receive's output")
    ap.add_argument("--fc", default="/root/fc-cloud")
    ap.add_argument("--rec", default=os.path.join(FC_DIR, "results", "cloud"))
    a = ap.parse_args(argv)
    files = check(a.run, a.got, a.receive_log)
    other = "C" if a.run == "Vlm" else "Vlm"
    theirs = os.path.join(a.rec, other, "train.jsonl")
    if os.path.exists(theirs):
        for line in open(theirs, encoding="utf-8"):
            d = json.loads(line) if line.startswith("{") else {}
            if d.get("source") == "cloud" and d.get("threads") != files[0][2]["threads"]:
                raise SystemExit(f"{other}'s cloud files ran on {d.get('threads')} threads, "
                                 f"these on {files[0][2]['threads']}: amendment 2 wants the same")
    dest = os.path.join(a.fc, "runs", a.run)
    os.makedirs(dest, exist_ok=True)
    os.makedirs(os.path.join(a.rec, a.run), exist_ok=True)
    for n, path, rec in files:
        target = os.path.join(dest, f"strategy-{n}.bps")
        if os.path.exists(target) and sha256(target) != rec["sha256"]:
            raise SystemExit(f"{target} is there with other content")
        os.replace(path, target)
        rec["at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(os.path.join(a.rec, a.run, "train.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({"accepted": target, **rec}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

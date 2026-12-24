"""Trains the remedies screen's lab files (PREREG.md, section 3): each run to 32M, then 64M,
keeping both strategy files, one run after the other on all four cores. A copy of the limp
remedies' train.py (../../blueprint2/limp_remedies/) with this folder's runs.

    python train.py --k10 DIR --work DIR [RUN ...]    (default: PREREG.md's queue, section 8)

Idempotent: a stage whose strategy file is there is skipped, and a stopped session resumes from
the run's checkpoint (saved every 20 minutes). Each finished session adds a line to
results/train.jsonl: the run, the stage, wall and CPU seconds, the trainer's own JSON line, and the
strategy file's sha256. The checkpoint is deleted once a run has its 64M file, except for the
seed-1 runs (`_1`), kept for a continuation past 64M (PREREG.md, section 6).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
BLUEPRINT = os.path.join(REPO, "engine", "target", "release", "blueprint")
RUNS = ["S_1", "M_1", "L2_1", "MW_1", "MI_1", "SW_1", "L2W_1",
        "S_2", "M_2", "MW_2", "MI_2", "L2_2", "SW_2", "L2W_2"]
STAGES = [32_000_000, 64_000_000]


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("runs", nargs="*", default=RUNS)
    a = ap.parse_args()
    log = os.path.join(HERE, "results", "train.jsonl")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    for run in a.runs:
        d = os.path.join(a.work, run)
        os.makedirs(d, exist_ok=True)
        spec = json.load(open(os.path.join(HERE, "specs", run + ".json")))
        spec["abstraction"] = os.path.abspath(a.k10)
        spec_path = os.path.join(a.work, run + ".spec.json")
        with open(spec_path, "w") as f:
            json.dump(spec, f, indent=1)
        for until in STAGES:
            out = os.path.join(d, f"strategy-{until}.bps")
            if os.path.exists(out):
                continue
            before = resource.getrusage(resource.RUSAGE_CHILDREN)
            t0 = time.time()
            p = subprocess.run([BLUEPRINT, "train", "--spec", spec_path, "--dir", d, "--until", str(until),
                                "--every-minutes", "20"], capture_output=True, text=True)
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            line = {"run": run, "until": until, "wall": round(time.time() - t0, 1),
                    "cpu_seconds": round((after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime), 1),
                    "exit": p.returncode, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            for text in p.stdout.splitlines():
                try:
                    line["train"] = json.loads(text)
                except ValueError:
                    pass
            if p.returncode != 0:
                line["stderr_tail"] = p.stderr[-2000:]
            elif os.path.exists(out):
                line["strategy_sha256"] = sha256(out)
                line["strategy_bytes"] = os.path.getsize(out)
            with open(log, "a") as f:
                f.write(json.dumps(line) + "\n")
            if p.returncode != 0 or not os.path.exists(out):
                print(f"{run} to {until}: failed (exit {p.returncode})", flush=True)
                return 1
            print(f"{run} to {until}: done in {line['wall']} s", flush=True)
        ckpt = os.path.join(d, "checkpoint.ckpt")
        if run.endswith("_1"):
            continue
        if os.path.exists(ckpt) and os.path.exists(os.path.join(d, f"strategy-{STAGES[-1]}.bps")):
            os.remove(ckpt)
    open(os.path.join(a.work, "train.done"), "w").write(" ".join(a.runs) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

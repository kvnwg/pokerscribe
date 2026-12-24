"""The co-training benchmark (PREREG.md, section 3): S_b and L2_b at k10, dense, trained alone
and at once from the same 16M run folders, timed.

    python bench.py --k10 DIR --work DIR phase1        # both arms 0 -> 8M -> 16M, one at a time
    python bench.py --k10 DIR --work DIR phase2        # Q1 Q2 Q3 Q4 Q4 Q3 Q2 Q1
    python bench.py --k10 DIR --work DIR dry           # seed 1,316,323, 200k + a 2-thread resume

Every trainer session adds a line to results/bench.jsonl (or results/dry.jsonl for the dry run,
deleted afterwards): the step, the arm, threads, from and to, wall and CPU seconds of that
process, and the trainer's own JSON line. Phase 2's increments come from phase 1's 8M-to-16M
speeds, as PREREG fixes. Only the standard library.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
BLUEPRINT = os.path.join(REPO, "engine", "target", "release", "blueprint")

ARMS = {"S_b": (None, 1316321), "L2_b": ("limited:co+btn+sb:2", 1316322)}
ORDER = ["Q1", "Q2", "Q3", "Q4", "Q4", "Q3", "Q2", "Q1"]
WHAT = {"Q1": [("S_b", 4)], "Q2": [("L2_b", 4)], "Q3": [("S_b", 2), ("L2_b", 2)],
        "Q4": [("S_b", 4), ("L2_b", 4)]}


def spec(arm: str, k10: str, threads: int, seed: int | None = None) -> dict:
    limp, s = ARMS[arm]
    out = {"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": os.path.abspath(k10),
           "training": {"seed": seed or s, "threads": threads, "compact_scale": 100.0,
                        "regret_floor": -3100000.0, "linear": [437500, 17500000], "dense": {}}}
    if limp:
        out["limp"] = limp
    return out


def start(arm: str, d: str, k10: str, threads: int, until: int, seed: int | None = None):
    sp = os.path.join(d, f"spec-{threads}.json")
    with open(sp, "w") as f:
        json.dump(spec(arm, k10, threads, seed), f, indent=1)
    p = subprocess.Popen([BLUEPRINT, "train", "--spec", sp, "--dir", d, "--until", str(until),
                          "--every-minutes", "600"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True)
    return p, time.time()


def finish(p, t0: float) -> dict:
    out, err = p.communicate()
    line = {"wall": round(time.time() - t0, 2), "exit": p.returncode}
    for text in out.splitlines():
        try:
            line["train"] = json.loads(text)
        except ValueError:
            pass
    if p.returncode != 0:
        line["stderr_tail"] = err[-2000:]
    return line


def run_set(step: str, jobs, k10: str, log: str, rep: int | None = None) -> list:
    """jobs: (arm, dir, threads, until). All started together; waits for all."""
    procs = []
    t_all = time.time()
    before = os.times()
    for arm, d, threads, until in jobs:
        p, t0 = start(arm, d, k10, threads, until)
        procs.append((arm, d, threads, until, p, t0))
    rows = []
    for arm, d, threads, until, p, t0 in procs:
        line = finish(p, t0)
        line.update({"attempt": 2 if step != "phase1" else 1, "step": step, "rep": rep, "arm": arm, "threads": threads, "to": until,
                     "together": len(jobs), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        rows.append(line)
    after = os.times()
    makespan = round(time.time() - t_all, 2)
    cpu = round((after.children_user + after.children_system) - (before.children_user + before.children_system), 1)
    for r in rows:
        r["makespan"] = makespan
        r["children_cpu_seconds_set"] = cpu
        with open(log, "a") as f:
            f.write(json.dumps(r) + "\n")
        if r["exit"] != 0:
            print(f"{step} {r['arm']}: failed (exit {r['exit']})\n{r.get('stderr_tail', '')}", flush=True)
            sys.exit(1)
    print(step, rep, [(r["arm"], r["threads"], r["wall"], r.get("train", {}).get("session", {}).get("iterations_per_second"))
                      for r in rows], "makespan", makespan, flush=True)
    return rows


def phase1(a) -> None:
    log = os.path.join(HERE, "results", "bench.jsonl")
    for arm in ARMS:
        d = os.path.join(a.work, "base", arm)
        os.makedirs(d, exist_ok=True)
        for until in (8_000_000, 16_000_000):
            if os.path.exists(os.path.join(d, f"strategy-{until}.bps")):
                continue
            run_set("phase1", [(arm, d, 4, until)], a.k10, log)


def increments(log: str) -> dict:
    v = {}
    for text in open(log):
        r = json.loads(text)
        if r["step"] == "phase1" and r["to"] == 16_000_000:
            v[r["arm"]] = r["train"]["session"]["iterations_per_second"]
    l2 = round(8.0 * v["L2_b"] / v["S_b"], 1)
    return {"S_b": 16_000_000 + 8_000_000, "L2_b": 16_000_000 + int(round(l2 * 1_000_000)), "v1": v}


def phase2(a) -> None:
    log = os.path.join(HERE, "results", "bench.jsonl")
    inc = increments(log)
    print("increments", inc, flush=True)
    for rep, q in enumerate(ORDER):
        jobs = []
        for arm, threads in WHAT[q]:
            d = os.path.join(a.work, "q", arm)
            if os.path.exists(d):
                shutil.rmtree(d)
            # The 16M strategy file stays: the trainer measures the change from it at the end.
            # (The first start deleted it and failed after training; see BENCH.md.)
            shutil.copytree(os.path.join(a.work, "base", arm), d)
            jobs.append((arm, d, threads, inc[arm]))
        run_set(q, jobs, a.k10, log, rep)
    shutil.rmtree(os.path.join(a.work, "q"), ignore_errors=True)


def dry(a) -> None:
    log = os.path.join(HERE, "results", "dry.jsonl")
    for arm in ARMS:
        d = os.path.join(a.work, "dry", arm)
        os.makedirs(d, exist_ok=True)
        sp = os.path.join(d, "spec-4.json")
        with open(sp, "w") as f:
            json.dump(spec(arm, a.k10, 4, 1316323), f)
        for threads, until in ((4, 200_000), (2, 400_000)):
            sp = os.path.join(d, f"spec-{threads}.json")
            with open(sp, "w") as f:
                json.dump(spec(arm, a.k10, threads, 1316323), f)
            t0 = time.time()
            p = subprocess.run([BLUEPRINT, "train", "--spec", sp, "--dir", d, "--until", str(until),
                                "--every-minutes", "600"], capture_output=True, text=True)
            print(arm, threads, until, p.returncode, round(time.time() - t0, 1), p.stderr[-600:], flush=True)
            if p.returncode != 0:
                sys.exit(1)
    shutil.rmtree(os.path.join(a.work, "dry"))
    print("dry run ok; its files deleted, never read", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("what", choices=["phase1", "phase2", "dry"])
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    {"phase1": phase1, "phase2": phase2, "dry": dry}[a.what](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())

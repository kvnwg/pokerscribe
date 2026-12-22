"""ABR6's counted runs at $0 (docs/research/runs/s0/abr6/PREREG.md, sections 4 to 6), as one queue
on this machine's cores:

    python -m tools.abr6.campaign --lab LABDIR --root OUT [--workers 4]

- the Leduc check: the five strategies x 3 seeds and the reported strategy (16 training runs);
  the run uniform, seed 1,300,551 stopped on purpose (SIGTERM) after its fourth checkpoint and
  resumed, recorded in its interrupted.json;
- the lab check: ABR6 on the 1M and 16M lab files with the wide-t and menu grids (4 training
  runs), then each final policy's evaluation match (sampled and greedy, with deal rows), LBR6
  fcpa6 and LBR6-wide-T on both files (deal rows), and BR6 on both files.

Every job writes into OUT/<name>/ and is skipped when its result is there, so the queue can be run
again after a stop. The programs are engine/target/release/{abr6,lbr6} and
engine/target/release/examples/six_max_lab (cargo build --release --bin abr6 --bin lbr6;
cargo build --release -p blueprint --example six_max_lab).
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from typing import Callable, Dict, List, Optional

from tools.abr6 import spec

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = os.path.join(REPO, "engine", "target", "release")
STOP_JOB = "leduc-uniform-1300551"
STOP_AFTER_CHECKPOINT = 4


class Job:
    def __init__(self, name: str, cmd: List[str], done: str, after: Optional[List[str]] = None,
                 threads: int = 1):
        self.name, self.cmd, self.done = name, cmd, done
        self.after = after or []
        self.threads = threads


def leduc_jobs(root: str) -> List[Job]:
    jobs = []
    runs = [(n, s) for n in spec.LEDUC_STRATEGIES for s in spec.LEDUC_SEEDS]
    runs += [(n, spec.LEDUC_SEEDS[0]) for n in spec.LEDUC_REPORTED]
    for name, seed in runs:
        out = os.path.join(root, f"leduc-{name}-{seed}")
        cmd = [sys.executable, "-m", "tools.abr6.train", "leduc", "--strategy", name,
               "--seed", str(seed), "--out", out]
        jobs.append(Job(f"leduc-{name}-{seed}", cmd, os.path.join(out, "done.json")))
    return jobs


def lab_name(file: str) -> str:
    return "1M" if file.startswith("strategy-1000000") else "16M"


def lab_jobs(root: str, lab: str, threads: int) -> List[Job]:
    jobs = []
    for f in spec.LAB_FILES:
        target = f"blueprint:{os.path.join(lab, f)}"
        for g in spec.LAB_GRIDS:
            name = f"table-{g}-{lab_name(f)}"
            out = os.path.join(root, name)
            jobs.append(Job(name, [sys.executable, "-m", "tools.abr6.train", "table", "--against",
                                   target, "--grid", g, "--seed", str(spec.TABLE_SEED),
                                   "--every", str(spec.TABLE_EVERY), "--out", out],
                            os.path.join(out, "done.json")))
            for pick in ("sample", "greedy"):
                ev = os.path.join(root, f"eval-{g}-{lab_name(f)}-{pick}")
                policy = os.path.join(out, "policy-16.json")
                jobs.append(Job(f"eval-{g}-{lab_name(f)}-{pick}", [
                    os.path.join(BIN, "abr6"), "eval", "--policy", policy, "--against", target,
                    "--grid", g, "--deals", str(spec.EVAL_DEALS), "--seed", str(spec.EVAL_SEED),
                    "--threads", str(threads), "--pick", pick, "--out", ev + ".json",
                    "--deal-rows", ev + ".csv"], ev + ".json", after=[name], threads=threads))
        for settings, deals in (("fcpa6", spec.LBR6_FCPA6_DEALS), ("wide-t", spec.LBR6_WIDE_T_DEALS)):
            o = os.path.join(root, f"lbr6-{settings}-{lab_name(f)}")
            jobs.append(Job(f"lbr6-{settings}-{lab_name(f)}", [
                os.path.join(BIN, "lbr6"), "--against", target, "--settings", settings,
                "--deals", str(deals), "--seed", str(spec.LBR6_SEED), "--threads", str(threads),
                "--out", o + ".json", "--deal-rows", o + ".csv"], o + ".json", threads=threads))
        o = os.path.join(root, f"br6-{lab_name(f)}.jsonl")
        jobs.append(Job(f"br6-{lab_name(f)}", [
            os.path.join(BIN, "examples", "six_max_lab"), "respond", "--file", os.path.join(lab, f),
            "--stages", str(spec.BR6_ITERATIONS), "--threads", str(threads),
            "--seed", str(spec.BR6_SEED), "--value-hands", str(spec.BR6_VALUE_HANDS),
            "--value-seed", str(spec.BR6_VALUE_SEED)], o, threads=threads))
    return jobs


def read_checkpoints(out: str) -> int:
    path = os.path.join(out, "metrics.jsonl")
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        return sum(1 for ln in f if '"kind": "checkpoint"' in ln)


def run(jobs: List[Job], workers: int, root: str, log: Callable[[str], None]) -> int:
    pending = [j for j in jobs if not os.path.exists(j.done)]
    finished = {j.name for j in jobs if os.path.exists(j.done)}
    running: Dict[str, tuple] = {}
    busy = 0
    stopped_once = os.path.exists(os.path.join(root, STOP_JOB, "interrupted.json"))
    failed = []
    while pending or running:
        for j in list(pending):
            if busy + j.threads > max(workers, j.threads) or any(a not in finished for a in j.after):
                continue
            if any(a in failed for a in j.after):
                pending.remove(j)
                failed.append(j.name)
                continue
            logf = open(os.path.join(root, j.name + ".log"), "a")
            p = subprocess.Popen(j.cmd, cwd=REPO, stdout=logf, stderr=subprocess.STDOUT)
            running[j.name] = (j, p, logf)
            busy += j.threads
            pending.remove(j)
            log(f"start {j.name}")
        time.sleep(2)
        for name, (j, p, logf) in list(running.items()):
            if name == STOP_JOB and not stopped_once and p.poll() is None and \
                    read_checkpoints(os.path.join(root, name)) > STOP_AFTER_CHECKPOINT:
                p.send_signal(signal.SIGTERM)
                code = p.wait()
                rec = {"job": name, "signal": "SIGTERM", "exit": code,
                       "after_checkpoint": STOP_AFTER_CHECKPOINT, "time": time.time()}
                with open(os.path.join(root, name, "interrupted.json"), "w") as f:
                    json.dump(rec, f, indent=1)
                log(f"{name}: SIGTERM on purpose, exit {code}; resuming")
                stopped_once = True
                p2 = subprocess.Popen(j.cmd, cwd=REPO, stdout=logf, stderr=subprocess.STDOUT)
                running[name] = (j, p2, logf)
                continue
            code = p.poll()
            if code is None:
                continue
            logf.close()
            busy -= j.threads
            del running[name]
            if j.done.endswith(".jsonl") and code == 0:
                with open(os.path.join(root, j.name + ".log")) as f:
                    lines = [ln for ln in f if ln.startswith("{")]
                with open(j.done, "w") as f:
                    f.writelines(lines)
            if code == 0 and os.path.exists(j.done):
                finished.add(name)
                log(f"done {name}")
            else:
                failed.append(name)
                log(f"FAILED {name} (exit {code})")
    return 1 if failed else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--lab", required=True, help="the directory of the lab files and lab.json")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", choices=["leduc", "lab"], help="one part only")
    a = ap.parse_args(argv)
    os.makedirs(a.root, exist_ok=True)
    jobs: List[Job] = []
    if a.only in (None, "lab"):
        jobs += [j for j in lab_jobs(a.root, a.lab, a.workers) if j.name.startswith("table-")]
    if a.only in (None, "leduc"):
        jobs += leduc_jobs(a.root)
    if a.only in (None, "lab"):
        jobs += [j for j in lab_jobs(a.root, a.lab, a.workers) if not j.name.startswith("table-")]

    def log(s: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {s}"
        print(line, flush=True)
        with open(os.path.join(a.root, "campaign.log"), "a") as f:
            f.write(line + "\n")
    return run(jobs, a.workers, a.root, log)


if __name__ == "__main__":
    sys.exit(main())

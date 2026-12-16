"""N0's job queue (docs/research/runs/n0/PREREG.md): runs a game's screen, gate or resume check as
tools/n0/train.py processes, several at a time, one PyTorch thread each. Start it again after a
container restart: finished runs are skipped and the rest resume from their saved state.

    python -m tools.n0.queue screen --game kuhn2 --workers 4
    python -m tools.n0.queue gate --game kuhn2 --config M2 --workers 3
    python -m tools.n0.queue gate --game kuhn2 --config M2 --length 33554432   # 2.8's doubling
    python -m tools.n0.queue check --game kuhn2 --config P1                     # the resume check

- screen: the 12 configurations of section 4, 2 seeds each (section 9), length L/4, cap a
  quarter of the gate cap; the first job (P1's first seed) is stopped by SIGTERM once on purpose
  after --interrupt-after seconds and resumed (section 6).
- gate: the configuration's 3 gate seeds at L (or --length for an extension), the game's cap;
  the first seed is stopped once on purpose and resumed.
- check: the screen's first run again, uninterrupted, under results/check/ (a development
  check that the resumed run ends where an uninterrupted one does).

Each run writes into docs/research/runs/n0/results/<kind>/<game>/<config>-<seed>/ (log.txt
beside its files). One line a job start, stop and end goes to stdout.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from typing import List, Optional

from tools.n0.spec import CONFIGS, GAMES, ORDER, screen_seeds

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULTS = os.path.join(REPO, "docs", "research", "runs", "n0", "results")


def job(kind: str, game: str, config: str, seed: int, length: int, cap: float,
        interrupt_after: Optional[float] = None, anchor: Optional[int] = None,
        root: str = RESULTS) -> dict:
    out = os.path.join(root, kind, game, f"{config}-{seed}")
    return {"kind": kind, "game": game, "config": config, "seed": seed, "length": length,
            "anchor": anchor or length, "cap_hours": cap, "out": out,
            "interrupt_after": interrupt_after}


def screen_jobs(game: str, interrupt_after: float, root: str = RESULTS) -> List[dict]:
    spec = GAMES[game]
    jobs = []
    for name in ORDER:
        for s in screen_seeds(game, name):
            jobs.append(job("screen", game, name, s, spec.length // 4, spec.cap_hours / 4, root=root))
    jobs[0]["interrupt_after"] = interrupt_after
    return jobs


def gate_jobs(game: str, config: str, length: Optional[int], interrupt_after: float,
              root: str = RESULTS) -> List[dict]:
    spec = GAMES[game]
    jobs = [job("gate", game, config, s, length or spec.length, spec.cap_hours, anchor=spec.length,
                root=root) for s in spec.gate_seeds]
    if length is None or length == spec.length:
        jobs[0]["interrupt_after"] = interrupt_after
    return jobs


def check_jobs(game: str, root: str = RESULTS) -> List[dict]:
    spec = GAMES[game]
    first = ORDER[0]
    s = screen_seeds(game, first)[0]
    return [job("check", game, first, s, spec.length // 4, spec.cap_hours / 4, root=root)]


def finished(j: dict) -> bool:
    path = os.path.join(j["out"], "done.json")
    if not os.path.exists(path):
        return False
    with open(path) as f:
        done = json.load(f)
    return done["status"] != "done" or done["length"] >= j["length"]


def command(j: dict) -> List[str]:
    every = max(j["anchor"] // 16, 1)
    return [sys.executable, "-W", "ignore", "-m", "tools.n0.train", "--game", j["game"],
            "--config", j["config"], "--seed", str(j["seed"]), "--length", str(j["length"]),
            "--anchor", str(j["anchor"]), "--every", str(every), "--cap-hours", str(j["cap_hours"]),
            "--out", j["out"]]


def say(msg: str) -> None:
    print(time.strftime("%H:%M:%S ") + msg, flush=True)


class Queue:
    def __init__(self, jobs: List[dict], workers: int):
        self.todo = [j for j in jobs if not finished(j)]
        self.workers = workers
        self.running = {}   # pid -> (job, process, started, log file)
        self.stopping = False
        self.failed = []

    def interrupted_marker(self, j: dict) -> str:
        return os.path.join(j["out"], "interrupted.json")

    def start(self, j: dict) -> None:
        os.makedirs(j["out"], exist_ok=True)
        log = open(os.path.join(j["out"], "log.txt"), "a")
        p = subprocess.Popen(command(j), cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
        self.running[p.pid] = (j, p, time.time(), log)
        say(f"start {j['kind']} {j['game']} {j['config']} seed {j['seed']} (pid {p.pid})")

    def poll(self) -> None:
        for pid, (j, p, started, log) in list(self.running.items()):
            code = p.poll()
            if code is None:
                ia = j.get("interrupt_after")
                if ia and not os.path.exists(self.interrupted_marker(j)) and time.time() - started > ia \
                        and not getattr(p, "_n0_term", False):
                    p.send_signal(signal.SIGTERM)
                    p._n0_term = time.time()
                    say(f"SIGTERM on purpose to {j['config']} seed {j['seed']} (section 6)")
                continue
            log.close()
            del self.running[pid]
            sent = getattr(p, "_n0_term", False)
            if code == 75 and sent:
                with open(self.interrupted_marker(j), "w") as f:
                    json.dump({"sigterm_at": sent, "exited_at": time.time(), "exit": code}, f)
                say(f"stopped on purpose {j['config']} seed {j['seed']}: exit 75, state saved; resuming")
                self.todo.insert(0, j)
            elif code == 75:
                say(f"stopped {j['config']} seed {j['seed']} (exit 75); requeued")
                if not self.stopping:
                    self.todo.insert(0, j)
            elif code == 0:
                with open(os.path.join(j["out"], "done.json")) as f:
                    done = json.load(f)
                fin = done.get("final") or {}
                say(f"end {j['kind']} {j['game']} {j['config']} seed {j['seed']}: {done['status']}, "
                    f"exploitability {fin.get('exploitability')}, {done['cpu_hours']:.3f} CPU h")
            else:
                say(f"FAILED {j['config']} seed {j['seed']}: exit {code} (see {j['out']}/log.txt)")
                self.failed.append(j)

    def run(self) -> int:
        def stop(signum, frame):
            self.stopping = True
            for _, (j, p, _, _) in self.running.items():
                p.send_signal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        say(f"{len(self.todo)} jobs to run, {self.workers} at a time")
        while (self.todo and not self.stopping) or self.running:
            while self.todo and not self.stopping and len(self.running) < self.workers:
                self.start(self.todo.pop(0))
            time.sleep(1.0)
            self.poll()
        say(f"queue finished: {len(self.failed)} failed" + (" (stopped)" if self.stopping else ""))
        return 1 if self.failed else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=["screen", "gate", "check"])
    ap.add_argument("--game", required=True, choices=sorted(GAMES))
    ap.add_argument("--config", choices=sorted(CONFIGS))
    ap.add_argument("--length", type=int, help="gate only: a doubling of L (2.8's extension)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--interrupt-after", type=float, default=60.0,
                    help="seconds before the deliberate SIGTERM of the first job (section 6)")
    ap.add_argument("--root", default=RESULTS)
    a = ap.parse_args(argv)
    if a.kind == "screen":
        jobs = screen_jobs(a.game, a.interrupt_after, a.root)
    elif a.kind == "gate":
        if not a.config:
            ap.error("gate needs --config (the screen's first-ranked configuration)")
        jobs = gate_jobs(a.game, a.config, a.length, a.interrupt_after, a.root)
    else:
        jobs = check_jobs(a.game, a.root)
    return Queue(jobs, a.workers).run()


if __name__ == "__main__":
    sys.exit(main())

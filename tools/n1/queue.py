"""N1's job queue (docs/research/runs/n1/PREREG.md, sections 10, 11, 13, 14): runs a gate's or
the screen's training runs as tools/n1/train.py processes, several at a time, one PyTorch thread
each. Start it again after a container restart: ended runs are skipped and the rest resume from
their saved state.

    python -m tools.n1.queue pf-gate --games pf20 pf10 --workers 4
    python -m tools.n1.queue screen --workers 4
    python -m tools.n1.queue gate --game hu20 --form ff --workers 3

Every length, alpha_end and budget comes from the plan Addendum 1 fixes
(docs/research/runs/n1/plan.json); a run's cap is 1.25 times its budget (section 13).

- pf-gate: each push-or-fold game's 3 gate seeds, the FF form, arm D1.
- screen: HU20, FF on 1,305,201 and 1,305,202, TF on 1,305,203 and 1,305,204, budget C_s.
- gate: a full game's 3 gate seeds, the screen's winning form (Addendum 2), budget C_g.

Each game's first gate run, and the first screen run, is stopped by SIGTERM --interrupt-after
seconds in (60) and resumed once on purpose (section 14); interrupted.json records it.

Each run writes into docs/research/runs/n1/results/<kind>/<game>/<form>-<seed>/ (log.txt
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

from tools.n1.spec import GAMES, SCREEN_SEEDS, game_arm

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N1 = os.path.join(REPO, "docs", "research", "runs", "n1")
RESULTS = os.path.join(N1, "results")
PLAN = os.path.join(N1, "plan.json")
CAP = 1.25


def load_plan(path: str = PLAN) -> dict:
    with open(path) as f:
        return json.load(f)


def job(kind: str, game: str, form: str, seed: int, length: int, budget_hours: float,
        alpha_end: float, blueprint: Optional[str] = None, interrupt_after: Optional[float] = None,
        root: str = RESULTS, checkpoint_deals: Optional[int] = None) -> dict:
    return {"kind": kind, "game": game, "form": form, "seed": seed, "length": length,
            "budget_hours": budget_hours, "cap_hours": CAP * budget_hours, "alpha_end": alpha_end,
            "arm": game_arm(game), "blueprint": blueprint, "interrupt_after": interrupt_after,
            "checkpoint_deals": checkpoint_deals,
            "out": os.path.join(root, kind, game, f"{form}-{seed}")}


def pf_gate_jobs(plan: dict, games: List[str], interrupt_after: float, root: str = RESULTS) -> List[dict]:
    jobs = []
    for game in games:
        p = plan[game]
        for i, s in enumerate(GAMES[game].gate_seeds):
            jobs.append(job("gate", game, "ff", s, p["length"], p["budget_hours"], p["alpha_end"],
                            interrupt_after=interrupt_after if i == 0 else None, root=root))
    return jobs


def screen_jobs(plan: dict, interrupt_after: float, blueprint: str, game: str = "hu20",
                root: str = RESULTS) -> List[dict]:
    p = plan[game]
    jobs = []
    for form in ("ff", "tf"):
        for s in SCREEN_SEEDS[form]:
            jobs.append(job("screen", game, form, s, p["screen"][form]["length"], p["screen"]["budget_hours"],
                            p["alpha_end"], blueprint=blueprint, root=root))
    jobs[0]["interrupt_after"] = interrupt_after
    return jobs


def gate_jobs(plan: dict, game: str, form: str, interrupt_after: float, blueprint: str,
              root: str = RESULTS) -> List[dict]:
    p = plan[game]
    return [job("gate", game, form, s, p["gate"][form]["length"], p["gate"]["budget_hours"], p["alpha_end"],
                blueprint=blueprint, interrupt_after=interrupt_after if i == 0 else None, root=root)
            for i, s in enumerate(GAMES[game].gate_seeds)]


def finished(j: dict) -> bool:
    path = os.path.join(j["out"], "done.json")
    if not os.path.exists(path):
        return False
    with open(path) as f:
        done = json.load(f)
    return done["status"] != "done" or done["length"] >= j["length"]


def command(j: dict) -> List[str]:
    cmd = [sys.executable, "-W", "ignore", "-m", "tools.n1.train", "--game", j["game"], "--form", j["form"],
           "--alpha-end", repr(j["alpha_end"]), "--arm", j["arm"], "--seed", str(j["seed"]),
           "--length", str(j["length"]), "--cap-hours", repr(j["cap_hours"]), "--out", j["out"]]
    if j.get("blueprint"):
        cmd += ["--blueprint", j["blueprint"]]
    if j.get("checkpoint_deals"):
        cmd += ["--checkpoint-deals", str(j["checkpoint_deals"])]
    return cmd


def say(msg: str) -> None:
    print(time.strftime("%H:%M:%S ") + msg, flush=True)


class Queue:
    def __init__(self, jobs: List[dict], workers: int):
        self.todo = [j for j in jobs if not finished(j)]
        self.workers = workers
        self.running = {}   # pid -> (job, process, started, log file)
        self.stopping = False
        self.failed = []

    @staticmethod
    def marker(j: dict) -> str:
        return os.path.join(j["out"], "interrupted.json")

    def name(self, j: dict) -> str:
        return f"{j['kind']} {j['game']} {j['form']} seed {j['seed']}"

    def start(self, j: dict) -> None:
        os.makedirs(j["out"], exist_ok=True)
        log = open(os.path.join(j["out"], "log.txt"), "a")
        p = subprocess.Popen(command(j), cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
        self.running[p.pid] = (j, p, time.time(), log)
        say(f"start {self.name(j)} (pid {p.pid})")

    def poll(self) -> None:
        for pid, (j, p, started, log) in list(self.running.items()):
            code = p.poll()
            if code is None:
                ia = j.get("interrupt_after")
                if ia and not os.path.exists(self.marker(j)) and time.time() - started > ia \
                        and not getattr(p, "_n1_term", False):
                    p.send_signal(signal.SIGTERM)
                    p._n1_term = time.time()
                    say(f"SIGTERM on purpose to {self.name(j)} (section 14)")
                continue
            log.close()
            del self.running[pid]
            sent = getattr(p, "_n1_term", False)
            if code == 75 and sent:
                with open(self.marker(j), "w") as f:
                    json.dump({"sigterm_at": sent, "exited_at": time.time(), "exit": code}, f)
                say(f"stopped on purpose {self.name(j)}: exit 75, state saved; resuming")
                self.todo.insert(0, j)
            elif code == 75:
                say(f"stopped {self.name(j)} (exit 75); requeued")
                if not self.stopping:
                    self.todo.insert(0, j)
            elif code == 0:
                with open(os.path.join(j["out"], "done.json")) as f:
                    done = json.load(f)
                fin = done.get("final") or {}
                say(f"end {self.name(j)}: {done['status']}, E {fin.get('E')}, {done['cpu_hours']:.3f} CPU h")
            else:
                say(f"FAILED {self.name(j)}: exit {code} (see {j['out']}/log.txt)")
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
    ap.add_argument("kind", choices=["pf-gate", "screen", "gate"])
    ap.add_argument("--games", nargs="+", choices=["pf20", "pf10"], default=["pf20", "pf10"])
    ap.add_argument("--game", choices=["hu20", "hu10"], default="hu20")
    ap.add_argument("--form", choices=["ff", "tf"])
    ap.add_argument("--blueprint", help="the game's tabular blueprint (default: the plan's)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--interrupt-after", type=float, default=60.0)
    ap.add_argument("--plan", default=PLAN)
    ap.add_argument("--root", default=RESULTS)
    a = ap.parse_args(argv)
    plan = load_plan(a.plan)
    if a.kind == "pf-gate":
        jobs = pf_gate_jobs(plan, a.games, a.interrupt_after, a.root)
    else:
        bp = a.blueprint or plan[a.game]["blueprint"]
        if a.kind == "screen":
            jobs = screen_jobs(plan, a.interrupt_after, bp, a.game, a.root)
        else:
            if not a.form:
                ap.error("gate needs --form (Addendum 2's winning form)")
            jobs = gate_jobs(plan, a.game, a.form, a.interrupt_after, bp, a.root)
    return Queue(jobs, a.workers).run()


if __name__ == "__main__":
    sys.exit(main())

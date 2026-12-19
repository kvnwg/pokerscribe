"""ABR6's fix (docs/research/runs/s0/abr6/PREREG_FIX.md): the screen of candidate arms on
development seeds (never counted), the counted Leduc runs, and their reading.

    python -m tools.abr6.fix screen --root OUT --stage 1 [--workers 4]
    python -m tools.abr6.fix leduc --root OUT [--workers 4]
    python -m tools.abr6.fix report --root OUT [--json results.json] [--md results.md]

Every run is tools/abr6/train.py with a configuration file written into OUT; the queue is
tools/abr6/campaign.py's (a job is skipped when its done.json is there).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from dataclasses import replace
from typing import Dict, List

from tools.abr6 import spec
from tools.abr6.campaign import Job, run

# ------------------------------------------------------------------------- the arms

# The candidate arms (PREREG_FIX section 3), each a change to L2 (spec.LEDUC).
ARMS: Dict[str, spec.Config] = {
    # the registered learner, the control
    "base": replace(spec.LEDUC, name="base"),
    # arm 1: the exploring decision learned from, weight w = clip(pi_old / mu, floor, 1)
    "learn-w1": replace(spec.LEDUC, name="learn-w1", explore_learn=True, explore_floor=1.0),
    "learn-is": replace(spec.LEDUC, name="learn-is", explore_learn=True, explore_floor=0.0),
    # arm 1, asymmetric: the floor only where the explored action did better than the policy's
    # value (stage 1: a floor on worse actions drives abandoned logits down without end)
    "learn-up": replace(spec.LEDUC, name="learn-up", explore_learn=True, explore_floor=1.0,
                        explore_floor_down=0.0),
    "learn-up-0.25": replace(spec.LEDUC, name="learn-up-0.25", explore_learn=True,
                             explore_floor=0.25, explore_floor_down=0.0),
    # the floor annealed (stage 2: a constant floor of 1 learns more but keeps mass on worse
    # actions): to 0 at the run's end, or at its middle
    "learn-up-anneal": replace(spec.LEDUC, name="learn-up-anneal", explore_learn=True,
                               explore_floor=1.0, explore_floor_down=0.0, explore_floor_end=1.0),
    "learn-up-anneal-half": replace(spec.LEDUC, name="learn-up-anneal-half", explore_learn=True,
                                    explore_floor=1.0, explore_floor_down=0.0,
                                    explore_floor_end=0.5),
    # arm 2: an entropy floor
    "floor-0.01": replace(spec.LEDUC, name="floor-0.01", entropy_floor=0.01),
    "floor-0.03": replace(spec.LEDUC, name="floor-0.03", entropy_floor=0.03),
}

# The screen's development seeds (PREREG_FIX section 3; never counted).
DEV_SEEDS = (1300562, 1300563, 1300564, 1300565, 1300566, 1300567, 1300568, 1300569, 1300570,
             1300575, 1300576, 1300577, 1300578, 1300579, 1300580)

# The screen's stages: (arms, strategies, seeds, length).
STAGES = {
    1: (("base", "learn-w1", "learn-is", "floor-0.01", "floor-0.03"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    2: (("learn-up", "learn-up-0.25"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    3: (("learn-up-anneal", "learn-up-anneal-half"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    # arm 3 (length): the registered length and four times it against pilot ES-MCCFR 10^4
    4: (("base", "learn-up-anneal"), ("pilot-es-mccfr-1e4",), DEV_SEEDS[1:2], 2 ** 24),
}


def config_file(root: str, cfg: spec.Config) -> str:
    path = os.path.join(root, "configs", f"{cfg.name}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(cfg.to_dict(), f, indent=1, sort_keys=True)
        f.write("\n")
    return path


def leduc_job(root: str, cfg: spec.Config, strategy: str, seed: int, length: int) -> Job:
    name = f"{cfg.name}-{strategy}-{seed}-{length}"
    out = os.path.join(root, name)
    cmd = [sys.executable, "-m", "tools.abr6.train", "leduc", "--strategy", strategy,
           "--seed", str(seed), "--length", str(length), "--every", str(max(length // 16, 1)),
           "--config", config_file(root, cfg), "--out", out]
    return Job(name, cmd, os.path.join(out, "done.json"))


def stage_jobs(root: str, stage: int) -> List[Job]:
    arms, strategies, seeds, length = STAGES[stage]
    return [leduc_job(root, ARMS[a], s, seed, length)
            for a in arms for s in strategies for seed in seeds]


# ------------------------------------------------------------------------- reading

def read_run(out: str) -> dict:
    with open(os.path.join(out, "metrics.jsonl")) as f:
        rows = [json.loads(ln) for ln in f if ln.strip()]
    cps = [r for r in rows if r["kind"] == "checkpoint"]
    with open(os.path.join(out, "manifest.json")) as f:
        man = json.load(f)
    last = cps[-1]
    ref = man["target"]["reference"]
    a, v, b = last["values"], ref["values"], ref["br_values"]
    return {"run": os.path.basename(out), "config": man["config"]["name"],
            "strategy": man["target"]["strategy"], "seed": man["seed"], "t": last["t"],
            "ratio": last["ratio"], "greedy_ratio": last["greedy_ratio"],
            "shortfall": sum(bp - ap for bp, ap in zip(b, a)),
            "curve": [round(c["ratio"], 4) for c in cps], "cpu_hours": last["cpu_s"] / 3600.0}


def summarize(root: str) -> List[dict]:
    out = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if os.path.exists(os.path.join(d, "done.json")):
            out.append(read_run(d))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("screen")
    s.add_argument("--root", required=True)
    s.add_argument("--stage", type=int, required=True, choices=sorted(STAGES))
    s.add_argument("--workers", type=int, default=4)
    r = sub.add_parser("summary")
    r.add_argument("--root", required=True)
    r.add_argument("--json")
    a = ap.parse_args(argv)
    os.makedirs(a.root, exist_ok=True)
    if a.cmd == "summary":
        rows = summarize(a.root)
        for x in rows:
            print(f"{x['run']:50s} ratio {x['ratio']:.4f} greedy {x['greedy_ratio']:.4f} "
                  f"short {x['shortfall']:.3f} curve {x['curve'][1::3]} cpu {x['cpu_hours']:.2f}")
        if a.json:
            with open(a.json, "w") as f:
                json.dump(rows, f, indent=1)
                f.write("\n")
        return 0

    def log(line: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {line}"
        print(line, flush=True)
        with open(os.path.join(a.root, "campaign.log"), "a") as f:
            f.write(line + "\n")
    return run(stage_jobs(a.root, a.stage), a.workers, a.root, log)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/going_on/job.py runs: tools/big_tree's (its docstring has the switches), which also takes the
first run's checkpoint only as the engine does, and only with ``goes_on_from``. FAKE_TRAIN_SLEEP (seconds) comes before every file.
FAKE_SLOW ``N``: the N-th file is never reached: the trainer trains until it is told to save and stop, a tenth of the way there."""
import json
import os
import re
import signal
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.big_tree.tests import fake_tools as B  # noqa: E402

F, T = B.F, B.F.T
STAGE = B.STAGE = re.compile(r"longer-(\d+)\.bps$")       # this job's files


def label(agent):
    """R4, start, or the point (p1 to p3) whose file it is."""
    name = os.path.basename(agent.split("?")[0])
    mine = STAGE.match(name)
    if mine:
        return f"p{json.load(open('s1b-bp2-points.json'))['at'].index(int(mine[1])) + 1}"
    return "start" if name.startswith("hands-file-") else "R4"


def train(argv):
    o, _ = T.opts(argv)
    cfg, ck = json.load(open(o["config"])), os.path.join(o["checkpoint-dir"], "checkpoint.ckpt")
    old, spec = cfg["goes_on_from"], cfg["spec"]["training"]
    if not o.get("resume"):
        sys.exit("blueprint: --config: goes_on_from: checkpoint.ckpt is not there")
    c = {"scale": spec["compact_scale"], **json.load(open(ck))}         # FAKE_LOSE_MACHINE writes one without it
    if c["scale"] != spec["compact_scale"] and [c["scale"], c["iterations"]] != [old["compact_scale"], old["iterations"]]:
        sys.exit("blueprint: the checkpoint is not the one to go on from")
    at, slow = c["iterations"], int(os.environ.get("FAKE_SLOW", "0"))
    stages = cfg["strategies"].get("at", []) + [cfg["until"]]
    if slow and not o["config"].endswith("trainer-start.json") and len(stages) == slow and not os.path.exists("slowed"):
        # Too slow for its time: a tenth of the way, at a tenth of the speed, until somebody stops it.
        open("slowed", "w").close()
        signal.signal(signal.SIGTERM, lambda *a: T.STOP.append(1))
        T.log("train", f"{at} {cfg['until']}")
        print(json.dumps({"event": "resumed", "iterations": at}), flush=True)
        while not T.STOP:
            time.sleep(0.01)
        to = at + (cfg["until"] - at) // 10 + 7
        open("log.jsonl", "a").write(json.dumps({"from": at, "to": to, "seconds": 10 * (to - at) / float(os.environ["FAKE_SPEED"])}) + "\n")
        json.dump({"iterations": to, "scale": spec["compact_scale"]}, open(ck, "w"))
        print(json.dumps({"event": "saved on SIGTERM", "iterations": to}), flush=True)
        return 75
    rc = plain(argv)
    json.dump({**json.load(open(ck)), "scale": spec["compact_scale"]}, open(ck, "w"))
    return rc


plain, F.train, F.label = F.train, train, label

if __name__ == "__main__":
    sys.exit(F.blueprint(sys.argv[1:]) or 0)

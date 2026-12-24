#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/big_tree/job.py runs: tools/fast_trainer's (its docstring
has the switches), which also refuses a training whose files would be made in memory, and plays the
first stretch of a training: reports at 0.4 of FAKE_SPEED, then as many at FAKE_SPEED, and a save
when it is told to stop. FAKE_STRETCH (1000000 unless set): the iterations between two reports."""
import json
import os
import signal
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.fast_trainer.tests import fake_tools as F  # noqa: E402


def label(agent):
    """R4, or the point (p1 to p4) whose file it is."""
    name = os.path.basename(agent.split("?")[0])
    if not name.startswith("big-tree-"):
        return "R4"
    at = json.load(open("s1b-bp2-points.json"))["at"]
    return f"p{at.index(int(name[len('big-tree-'):-len('.bps')])) + 1}"


def first_stretch(o, cfg):
    T, d = F.T, o["checkpoint-dir"]
    signal.signal(signal.SIGTERM, lambda *a: T.STOP.append(1))
    ck = os.path.join(d, "checkpoint.ckpt")
    at = start = json.load(open(ck))["iterations"] if o.get("resume") else 0
    T.log("stretch", f"{at} {cfg['until']}")
    print(json.dumps({"event": "started", "iterations": at}), flush=True)
    ips = float(os.environ.get("FAKE_SPEED", "100000"))
    seconds = 0.0
    # The slow half takes 2.5 times as long for its iterations, so the fast one gets 5 for 2.
    for share in [0.4] * 2 + [1.0] * 5:
        at += int(os.environ.get("FAKE_STRETCH", "1000000"))
        seconds += int(os.environ.get("FAKE_STRETCH", "1000000")) / (ips * share)
        print(json.dumps({"iterations": at, "iterations_per_second": ips * share}), flush=True)
    while not T.STOP:
        time.sleep(0.01)
    json.dump({"iterations": at}, open(ck, "w"))
    if start or not os.environ.get("FAKE_NO_LOG"):
        open(os.path.join(d, "log.jsonl"), "a").write(json.dumps(
            {"from": start, "to": at, "seconds": seconds}) + "\n")
    print(json.dumps({"event": "saved on SIGTERM", "iterations": at}), flush=True)
    return 75


def train(argv):
    o, _ = F.T.opts(argv)
    cfg = json.load(open(o["config"]))
    assert cfg["streamed_export"] is True and cfg["spec"]["training"]["linear"]
    return first_stretch(o, cfg) if len(cfg["strategies"]["at"]) == 1 else plain(argv)


plain, F.train, F.label = F.train, train, label

if __name__ == "__main__":
    sys.exit(F.blueprint(sys.argv[1:]) or 0)

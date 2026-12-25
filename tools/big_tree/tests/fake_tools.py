#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/big_tree/job.py runs: tools/fast_trainer's (its docstring
has the switches), which also refuses a training whose files would be made in memory, and plays the
first stretch of a training: reports at 0.4 of FAKE_SPEED, then as many at FAKE_SPEED, and a save
when it is told to stop. FAKE_STRETCH (1000000 unless set): the iterations between two reports.
FAKE_LOSE_MACHINE (a number): the machine is gone once that many strategy files are written, between
the last one and its line in stages.jsonl."""
import json
import os
import re
import signal
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.fast_trainer.tests import fake_tools as F  # noqa: E402

STAGE = re.compile(r"(?:big-tree|hands-file)-(\d+)\.bps$")       # this job's files and tools/hands_file's


def label(agent):
    """R4, or the point (p1 to p4) whose file it is."""
    file = STAGE.match(os.path.basename(agent.split("?")[0]))
    if not file:
        return "R4"
    at = json.load(open("s1b-bp2-points.json"))["at"]
    return f"p{at.index(int(file[1])) + 1}"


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
    s = cfg["strategies"]       # as the engine: a list of stages below the end, or a first stage and a factor
    if not s.get("at") and not (s.get("first", 0) > 0 and s.get("factor", 0) >= 2):
        sys.exit("blueprint: --config: strategies needs a first stage above 0 and a factor of 2 or more")
    assert not s.get("at") or s["at"][-1] < cfg["until"]
    return first_stretch(o, cfg) if o["config"].endswith("trainer-start.json") else plain(argv)


def lose_machine(path, mode="r"):
    """open(), but for the line of file FAKE_LOSE_MACHINE: its checkpoint is saved before a strategy file
    (as the engine does it), the file is there, and then the job and the trainer die at once."""
    if os.path.basename(path) == "stages.jsonl" and mode == "a":
        d = os.path.dirname(path)
        files = [int(m[1]) for m in map(STAGE.match, os.listdir(d)) if m]
        if len(files) == int(os.environ["FAKE_LOSE_MACHINE"]):
            with open(os.path.join(d, "checkpoint.ckpt"), "w") as f:
                json.dump({"iterations": max(files)}, f)
            os.kill(os.getppid(), signal.SIGKILL)
            os.kill(os.getpid(), signal.SIGKILL)
    return open(path, mode)


plain, F.train, F.label = F.train, train, label
if os.environ.get("FAKE_LOSE_MACHINE"):
    F.open = lose_machine

if __name__ == "__main__":
    sys.exit(F.blueprint(sys.argv[1:]) or 0)

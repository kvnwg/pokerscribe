#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/trembling/job.py runs: tools/big_tree's (its docstring has the switches), whose first line names
the trembling hand as the engine's does. FAKE_FORGETS: it doesn't know the word. FAKE_SLOW ``N``: the N-th file is never reached: the trainer
trains until it is told to save and stop, a tenth of the way there."""
import builtins
import json
import os
import re
import signal
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.big_tree.tests import fake_tools as B  # noqa: E402

F, T = B.F, B.F.T
STAGE = B.STAGE = re.compile(r"trembling-(\d+)\.bps$")       # this job's files
HAND = {}


def label(agent):
    """R4, plain, or the point (p1 to p3) whose file it is."""
    name = os.path.basename(agent.split("?")[0])
    mine = STAGE.match(name)
    if mine:
        return f"p{json.load(open('s1b-bp2-points.json'))['at'].index(int(mine[1])) + 1}"
    return "plain" if name.startswith("hands-file-") else "R4"


def say(text, **kw):
    x = json.loads(text) if text.startswith("{") else {}
    if x.get("event") in ("started", "resumed") and not os.environ.get("FAKE_FORGETS"):
        text = json.dumps({**x, **HAND})
    builtins.print(text, **kw)


def train(argv):
    o, _ = T.opts(argv)
    cfg, ck = json.load(open(o["config"])), os.path.join(o["checkpoint-dir"], "checkpoint.ckpt")
    HAND["tremble"] = cfg["spec"]["training"]["tremble"]
    assert "goes_on_from" not in cfg
    slow = int(os.environ.get("FAKE_SLOW", "0"))
    stages = cfg["strategies"].get("at", []) + [cfg["until"]]
    if slow and not o["config"].endswith("trainer-start.json") and len(stages) == slow and not os.path.exists("slowed"):
        # Too slow for its time: a tenth of the way, until somebody stops it.
        open("slowed", "w").close()
        signal.signal(signal.SIGTERM, lambda *a: T.STOP.append(1))
        at = json.load(open(ck))["iterations"]
        T.log("train", f"{at} {cfg['until']}")
        say(json.dumps({"event": "resumed", "iterations": at}), flush=True)
        while not T.STOP:
            time.sleep(0.01)
        to = at + (cfg["until"] - at) // 10 + 7
        open("log.jsonl", "a").write(json.dumps({"from": at, "to": to, "seconds": (to - at) / float(os.environ["FAKE_SPEED"])}) + "\n")
        json.dump({"iterations": to}, open(ck, "w"))
        say(json.dumps({"event": "saved on SIGTERM", "iterations": to}), flush=True)
        return 75
    return plain(argv)


B.print = F.print = say
plain, F.train, F.label = F.train, train, label

if __name__ == "__main__":
    sys.exit(F.blueprint(sys.argv[1:]) or 0)

#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/big_tree/job.py runs: tools/fast_trainer's (its docstring
has the switches), which also refuses a training whose files would be made in memory. FAKE_CROWD (0.6
unless set): the speed of 32 threads as a share of 24's."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.fast_trainer.tests import fake_tools as F  # noqa: E402


def label(agent):
    """R, or the point (p1 to p4) whose file it is."""
    name = os.path.basename(agent.split("?")[0])
    if not name.startswith("big-tree-"):
        return "R"
    at = json.load(open("s1b-bp2-points.json"))["at"]
    return f"p{at.index(int(name[len('big-tree-'):-len('.bps')])) + 1}"


def bench(argv):
    o, _ = F.T.opts(argv)
    assert json.load(open(o["spec"]))["training"]["every_hand"] is True
    n = int(o["threads"])
    F.T.log("bench", f"{n} {o['seconds']} {float(o['warmup']):.0f}")
    ips = float(os.environ.get("FAKE_SPEED", "100000")) * n / 24
    if n > 24:
        ips = float(os.environ.get("FAKE_SPEED", "100000")) * float(os.environ.get("FAKE_CROWD", "0.6"))
    print(json.dumps({"command": "bench", "threads": n, "iterations_per_second": ips,
                      "nodes_per_second": ips * 500, "seconds": 60.0, "resident_bytes": 99e9,
                      "lock_waits": n}))
    return 0


F.label, F.bench = label, bench

if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--config" in argv:
        assert json.load(open(argv[argv.index("--config") + 1]))["streamed_export"] is True
    sys.exit(F.blueprint(argv) or 0)

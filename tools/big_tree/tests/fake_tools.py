#!/usr/bin/env python3
"""Stand-in for the ``blueprint`` that tools/big_tree/job.py runs: tools/fast_trainer's (its docstring
has the switches), which also refuses a training whose files would be made in memory."""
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


F.label = label

if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--config" in argv:
        assert json.load(open(argv[argv.index("--config") + 1]))["streamed_export"] is True
    sys.exit(F.blueprint(argv) or 0)

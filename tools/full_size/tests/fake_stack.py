#!/usr/bin/env python3
"""Stand-in for the ``trainer`` that stack_job.py runs: tools/full_size/tests/fake_tools.py, which knows this
kit's files, and plays the exam's tables with ``--stacks`` and says so. FAKE_CHAIR ``plain=1,p1=5``: what each file wins in the
chair among five of `five`. FAKE_DEAF: the program doesn't know ``--stacks`` and plays with 100 blinds."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * int(os.environ.get("FAKE_UP", "3"))))
sys.path.insert(0, os.environ["PYTHONPATH"])

from tools.full_size.tests import fake_tools as W  # noqa: E402

W.STAGE = W.B.STAGE = re.compile(r"stack-\d+-(\d+)\.bps$")


def label(agent):
    name = os.path.basename(agent.split("?")[0])
    mine = W.STAGE.match(name)
    if mine:
        return f"p{json.load(open('s1b-bp2-points.json'))['at'].index(int(mine[1])) + 1}"
    return "plain" if name.startswith("one-tree-") else "R4"


W.label = W.F.label = label


def exam(argv):
    o, _ = W.T.opts(argv)
    arms, n, table = [label(x[len("blueprint:"):]) for x in o["arms"].split(",")], int(o["sessions"]), o["table"]
    strong = table.startswith("strong:")
    table = "strong:" + label(table[len("strong:blueprint:"):]) if strong else table
    W.T.log("exam", f"{table} {o['seed']} {o['stream']} {n} {o['stacks']} {','.join(arms)}")
    if not 1316601 <= int(o["seed"]) <= 1316900:          # as the real one
        print(f"seed {o['seed']} is not one of the exam's (1316601 to 1316900)", file=sys.stderr)
        return 1
    if table == os.environ.get("FAKE_WEAK_FAILS"):
        print("no such file", file=sys.stderr)
        return 1
    wins = [W.F.steer("FAKE_CHAIR" if strong else "FAKE_WEAK").get(a, 0.0) for a in arms]

    def sums(m, sd):
        return [m * n, (m * m + sd * sd) * n]
    said = {} if os.environ.get("FAKE_DEAF") else {"stacks": o["stacks"]}
    print(json.dumps({"sessions": n, "arms": [sums(x, n ** 0.5) for x in wins], "minus": [{"a": 0, "b": 1, "sums": sums(wins[0] - wins[1], n ** 0.5)}],
                      "illegal": [0, 0], "seconds": 1.0, **said}))
    return 0


if __name__ == "__main__":
    words = {"exam": lambda: exam(sys.argv[3:])}
    sys.exit(words.get(sys.argv[1], lambda: W.F.blueprint(sys.argv[1:]))() or 0)

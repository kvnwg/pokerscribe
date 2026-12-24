#!/usr/bin/env python3
"""Stand-ins for the commands tools/fast_trainer/stranger.py runs: fake_tools.py's, and ``exam``.
- FAKE_TIES ``N=x,H=y``: how much better than R+ the last file and the half-way one are, bb/100
  (default 0).
- FAKE_THINK (default -6): the thinking step minus R+ among five of the new file, bb/100;
  FAKE_THINK_SD (default 54): a session's spread. FAKE_THINK_ILLEGAL: an illegal action there.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.fast_trainer.tests import fake_tools as F  # noqa: E402

LAST = 2048000000


def label(agent):
    """N, the last file, H, the half-way one, or R."""
    name = os.path.basename(agent.split("?")[0])
    return "R" if not name.startswith("stranger-") else "N" if name == f"stranger-{LAST}.bps" else "H"


F.label = label


def exam(argv):
    o, pos = F.T.opts(argv)
    assert pos == ["play"]
    n, x, sd = int(o["sessions"]), *(float(os.environ.get(k, v)) for k, v in
                                     (("FAKE_THINK", "-6"), ("FAKE_THINK_SD", "54")))
    think, base = o["arms"].split(",")
    assert think == "think:" + base[len("blueprint:"):]
    F.T.log("exam", f"{o['seed']} {n} {o['table']} {base}")
    F.T.fail("exam", o["seed"], 0)
    print(json.dumps({"sessions": n, "arms": [[x * n, 0], [0, 0]], "minus": [
        {"a": 0, "b": 1, "sums": [x * n, n * x * x + (n - 1) * sd * sd]}],
        "illegal": [int(bool(os.environ.get("FAKE_THINK_ILLEGAL"))), 0]}))
    return 0


def cargo(argv):
    """``exam``: a script that runs the stand-in linked under its name beside this cargo."""
    if argv[:1] == ["--version"]:
        return F.T.cargo(argv)
    F.T.log("cargo", argv[argv.index("--bin") + 1])
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    dest = os.path.join("target", "release", "exam")
    with open(dest, "w") as f:
        f.write(f"#!/bin/sh\nexec {sys.executable} "
                f"{os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'exam')} \"$@\"\n")
    os.chmod(dest, 0o755)
    return 0


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    sys.exit({"blueprint": F.blueprint, "exam": exam, "cargo": cargo}[name](sys.argv[1:]) or 0)

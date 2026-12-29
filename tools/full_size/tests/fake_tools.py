#!/usr/bin/env python3
"""Stand-in for the ``trainer`` that tools/full_size/job.py runs: tools/big_tree's ``blueprint`` (its docstring has the switches), whose first line
names what is new as the engine's does, and tools/s1b_bp2's ``lbr6`` as a word of the same program. FAKE_FORGETS: it doesn't know the word.
FAKE_SLOW ``N``: the N-th file is never reached: the trainer trains until it is told to save and stop, a tenth of the way there. FAKE_ATTACK
``plain=x,p1=y``: what the attacker wins from each file. FAKE_PLACES: the numbers in the tree that it trains, if not `wide`'s. FAKE_LAST: the same for the ones with other bets. FAKE_WEAK ``plain=x,p1=y``: what each
file wins from weak players (``exam play``), with an error of about 1. FAKE_HANG ``saves`` or ``deaf``: once, on its way to the first file, the trainer
says nothing any more, and then saves when it is told to, or doesn't hear. ``waits``: each start waits 2.4 seconds for room on the disk and says so, as
the engine does. FAKE_WEAK_FAILS: the kind of weak player whose table can't be played."""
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
STAGE = B.STAGE = re.compile(r"(?:weak-seats|next-tree|second-file)-(\d+)\.bps$")       # this job's files
NEW = {}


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
        text = json.dumps({**x, **NEW})
    builtins.print(text, **kw)


def train(argv):
    o, _ = T.opts(argv)
    cfg, ck = json.load(open(o["config"])), os.path.join(o["checkpoint-dir"], "checkpoint.ckpt")
    if "weak_seats" in cfg["spec"]["training"]:
        NEW["weak_seats"] = cfg["spec"]["training"]["weak_seats"]
    assert "goes_on_from" not in cfg and cfg["written_first"] is True
    NEW["written_first"] = {"bytes": 12 * int(os.environ.get("FAKE_PLACES", "11379723991")) - (5 << 21), "seconds": 40.0}
    hang = os.environ.get("FAKE_HANG")
    if hang == "waits":
        for n in range(1, 7):
            time.sleep(0.4)
            say(json.dumps({"event": "waiting for room", "what": "the save", "bytes": 1, "seconds": n}), flush=True)
    elif hang and not o["config"].endswith("trainer-start.json") and not os.path.exists("hung"):
        open("hung", "w").close()
        signal.signal(signal.SIGTERM, (lambda *a: T.STOP.append(1)) if hang == "saves" else signal.SIG_IGN)
        say(json.dumps({"event": "resumed", "iterations": json.load(open(ck))["iterations"]}), flush=True)
        while not T.STOP:
            time.sleep(0.01)
        say(json.dumps({"event": "saved on SIGTERM", "iterations": json.load(open(ck))["iterations"]}), flush=True)
        return 75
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


def attack(argv):
    """tools/s1b_bp2's ``lbr6``. That one is told by file name what it wins, and here by point."""
    against, settings = argv[argv.index("--against") + 1], argv[argv.index("--settings") + 1]
    wins = F.steer("FAKE_ATTACK" if settings == "fcpa6" else "FAKE_LAST").get(label(against[len("blueprint:"):]), 0.0)
    os.environ["FAKE_LBR6"] = f"{T.file_of(against)}:{settings}={wins}"
    return T.lbr6(argv)


def exam(argv):
    """One line, as the engine's: sums and sums of squares over the sessions. The two arms sit the same sessions."""
    o, _ = T.opts(argv)
    arms, n = [x[len("blueprint:"):] for x in o["arms"].split(",")], int(o["sessions"])
    T.log("exam", f"{o['table']} {o['seed']} {o['stream']} {n} {o['threads']} {','.join(map(label, arms))}")
    if o["table"] == os.environ.get("FAKE_WEAK_FAILS"):
        builtins.print("no such file", file=sys.stderr)
        return 1
    wins = [F.steer("FAKE_WEAK").get(label(a), 0.0) for a in arms]

    def sums(m, sd):
        return [m * n, (m * m + sd * sd) * n]
    builtins.print(json.dumps({"sessions": n, "arms": [sums(x, n ** 0.5) for x in wins], "minus": [{"a": 0, "b": 1, "sums": sums(wins[0] - wins[1], n ** 0.5)}],
                               "illegal": [0, 0], "seconds": 1.0}))
    return 0


B.print = F.print = say
plain, F.train, F.label = F.train, train, label

if __name__ == "__main__":
    words = {"lbr6": lambda: attack(sys.argv[2:]), "exam": lambda: exam(sys.argv[3:])}
    sys.exit(words.get(sys.argv[1], lambda: F.blueprint(sys.argv[1:]))() or 0)

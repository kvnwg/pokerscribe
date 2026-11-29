"""A stand-in for the ``search`` binary in the job's tests: the commands ``tools/slumbot/job.py``
runs, with made-up but repeatable results.

- ``--config F --checkpoint-dir D [--resume]``: the leaf table job. FAKE_PARTS parts are
  expected (default 3); FAKE_GOOD_PARTS of the ones on the disk match (default all). With all
  of them there and good it writes the table file; otherwise it starts building (it sleeps).
- ``match``: a match report on --out, its numbers drawn from the seed, the deals, the opponent
  and the agent's options. Options named in FAKE_NEUTRAL (comma-separated flags, each with its
  value) don't change the play; any other changes it. ``--b-f16 on`` makes side B a little
  worse. The AIVAT figures move in the 13th digit from one run to the next, as a re-solve's do.
  FAKE_SLOW seconds of sleep first.
- ``lbr``: a summary line on stdout and a deals file on --out. ``--preflop-search on`` makes
  LBR win 250 bb/100 less.
- ``compare A B``: the paired difference of two LBR deals files.
- ``serve``: ``search serve``'s protocol with a simple policy that can go all in.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))

from tools.slumbot.protocol import parse_action  # noqa: E402

PLAY_NEUTRAL_ALWAYS = {"--out", "--threads", "--leaf", "--strategy", "--tables"}


def opts(args):
    out, i = {}, 0
    while i < len(args):
        if args[i].startswith("--"):
            out[args[i]] = args[i + 1] if i + 1 < len(args) else ""
            i += 2
        else:
            i += 1
    return out


def rng_for(*parts) -> random.Random:
    return random.Random(hashlib.sha256(repr(parts).encode()).hexdigest())


def leaf(args) -> int:
    o = opts(args)
    with open(o["--config"], encoding="utf-8") as f:
        cfg = json.load(f)
    d = o["--checkpoint-dir"]
    parts = int(os.environ.get("FAKE_PARTS", "3"))
    have = len([n for n in os.listdir(d) if n.startswith("part-") and n.endswith(".leafpart")])
    good = min(have, int(os.environ.get("FAKE_GOOD_PARTS", str(have))))
    with open(os.path.join(d, "leaf.ckpt"), "w") as f:
        f.write("{}")
    print(json.dumps({"event": "resumed" if "--resume" in args else "started",
                      "parts": parts, "parts_done": good, "iterations": 0}), flush=True)
    if good < parts:
        time.sleep(60)
        return 0
    with open(os.path.join(d, cfg["out"]), "w") as f:
        f.write("fake leaf table\n")
    print(json.dumps({"event": "done", "iterations": 1}), flush=True)
    return 0


def play_key(args):
    neutral = set(PLAY_NEUTRAL_ALWAYS)
    neutral |= {f for f in os.environ.get("FAKE_NEUTRAL", "").split(",") if f}
    neutral |= {"--b-" + f[2:] for f in list(neutral) if f.startswith("--")}
    o = opts(args)
    return sorted((k, v) for k, v in o.items() if k not in neutral)


def match(args) -> int:
    time.sleep(float(os.environ.get("FAKE_SLOW", "0")))
    o = opts(args)
    deals, seed = int(o["--deals"]), int(o["--seed"])
    against = o.get("--against", "blueprint")
    r = rng_for("match", play_key(args))
    jitter = (time.time_ns() % 1000) * 1e-13

    def result(name, sign):
        m = r.uniform(-20, 40) * sign
        if o.get("--b-f16") == "on":
            m = 0.5 * sign
        return {"agent": name, "hands": 2 * deals, "illegal_actions": 0,
                "actual_bb_per_100": m + 1.5, "actual_se": 24.0, "bb_per_100": m,
                "se": 23.5, "plain_se": 27.9,
                "by_seat": [{"seat": 0, "position": "BTN/SB", "hands": deals,
                             "bb_per_100": m + 10, "se": 36.0},
                            {"seat": 1, "position": "BB", "hands": deals,
                             "bb_per_100": m - 10, "se": 41.0}],
                "aivat": {"bb_per_100": m * 0.9 + jitter, "se": 1.0 if o.get("--b-f16") else 13.6,
                          "minus_main": 1.0, "minus_main_se": 18.0,
                          "corrected_decisions": 9917, "unknown_decisions": 0,
                          "unexplained_decisions": 0}}

    b = "search-b" if against == "search" else "blueprint"
    rep = {"format": "pokerscribe-arena/1", "agents": ["search", b], "deals": deals,
           "hands": 2 * deals,
           "config": {"seed": seed, "deals": deals, "stack": 20000, "small_blind": 50,
                      "big_blind": 100, "duplicate": True, "all_in_equity": True,
                      "max_runouts": 10000, "threads": int(o.get("--threads", "4"))},
           "results": [result("search", 1), result(b, -1)],
           "timing": {"seconds": 10.0 if "--leaf-layout" in o else 20.0, "threads": 64}}
    with open(o["--out"], "w", encoding="utf-8") as f:
        json.dump(rep, f)
    print("search +x bb/100")
    return 0


def lbr(args) -> int:
    time.sleep(float(os.environ.get("FAKE_SLOW", "0")))
    o = opts(args)
    seed = int(o["--seed"])
    x = rng_for("lbr", seed).uniform(400, 500)
    if o.get("--preflop-search") == "on":
        x -= 250
    with open(o["--out"], "w", encoding="utf-8") as f:
        json.dump({"x": x, "se": 90.0}, f)
    print(json.dumps({"agent": "search", "hands": int(o["--hands"]), "lbr_bb_per_100": x,
                      "se": 90.0, "seed": seed, "setting": o["--setting"]}))
    return 0


def compare(args) -> int:
    a, b = (json.load(open(p, encoding="utf-8")) for p in args[:2])
    d = a["x"] - b["x"]
    print(json.dumps({"a_bb_per_100": a["x"], "b_bb_per_100": b["x"], "a_minus_b": d,
                      "se": 60.0, "z": d / 60.0, "a_se": 90.0, "b_se": 90.0}))
    return 0


def slumbot_string(codes):
    s = ""
    for code in codes:
        before = parse_action(s)
        s += "b" + code[1:] if code.startswith("r") else code
        h = parse_action(s)
        if h.over and h.all_in:
            s += "/" * (3 - before.street)
        elif not h.over and h.street > before.street:
            s += "/"
    return s


def serve(args) -> int:
    o = opts(args)
    print("fake serve: ready", file=sys.stderr, flush=True)
    for line in sys.stdin:
        try:
            req = json.loads(line)
        except ValueError:
            print(json.dumps({"error": "not JSON"}), flush=True)
            continue
        cmd = req.get("cmd")
        if cmd == "info":
            ans = {"agent": "search", "stack": 20000, "args": args,
                   "settings": {"threads": int(o.get("--threads", "4"))}}
        elif cmd == "new_hand":
            ans = {"ok": True}
        elif cmd == "act":
            h = parse_action(slumbot_string(req["actions"]))
            if h.over or h.to_act != req["seat"]:
                ans = {"error": f"not seat {req['seat']}'s turn"}
            else:
                b = h.raise_bounds()
                if h.can_check():
                    probs = [["k", 0.7]] + ([[f"r{b[0]}", 0.3]] if b else [])
                elif h.street == 0 and b:
                    probs = [["c", 0.55], ["f", 0.1], [f"r{b[0]}", 0.2], [f"r{b[1]}", 0.15]]
                else:
                    probs = [["c", 0.8], ["f", 0.2]]
                ans = {"probs": probs, "ms": 1.0, "street": h.street}
        elif cmd == "equity":
            h = parse_action(slumbot_string(req["actions"]))
            if h.over and h.all_in and h.streets and len(req["board"]) == 5:
                x = float(int(req.get("seed", 0)) % 7 - 3) * 1000.0
                ans = {"equity": [x, -x]}
            else:
                ans = {"equity": None}
        else:
            ans = {"error": f"unknown cmd {cmd!r}"}
        print(json.dumps(ans), flush=True)
    return 0


def main(argv) -> int:
    if argv and argv[0] == "--config":
        return leaf(argv)
    cmd, rest = argv[0], argv[1:]
    return {"match": match, "lbr": lbr, "compare": compare, "serve": serve}[cmd](rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

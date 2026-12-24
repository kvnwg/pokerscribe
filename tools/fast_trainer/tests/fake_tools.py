#!/usr/bin/env python3
"""Stand-ins for the commands tools/fast_trainer/job.py runs: tools/s1b_bp2's (its docstring has
the trainer's, lbr6's and cargo's), with a ``blueprint`` that also has ``bench``, listed stages
(``strategies.at``), and matches and best responses the tests can steer:
- FAKE_SPEED (default 100000): the new trainer's iterations a second on 64 threads.
- FAKE_TIES ``p1=x,...``: how much better than R+ each file is, bb/100 (default 0); FAKE_SE: a
  shard's standard error (default 0.1).
- FAKE_BR6 ``N=x,R=y``: what the best response wins from each file (default 4 and 4).
- FAKE_ILLEGAL_MATCH: an illegal action in every match.
- FAKE_HIGH (default 0.3): the highest regret, as a share of the largest it can hold.
- FAKE_NO_LOG: the trainer's log.jsonl loses its first session.
"""
import json
import os
import signal
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), *[".."] * 3))

from tools.s1b_bp2.tests import fake_tools as T  # noqa: E402


def steer(name, default=""):
    return {k: float(v) for k, v in (x.split("=") for x in
                                     filter(None, os.environ.get(name, default).split(",")))}


def label(agent):
    """R, or the point (p1 to p4) whose file it is: the job runs every command in its folder."""
    name = os.path.basename(agent.split("?")[0])
    if not name.startswith("fast64-"):
        return "R"
    at = json.load(open("s1b-bp2-points.json"))["at"]
    return f"p{at.index(int(name[len('fast64-'):-len('.bps')])) + 1}"


def regrets(high):
    """A stage line's regrets: the highest preflop, at ``high`` of the ceiling."""
    st = {"slots": 1000, "highest": 0.0, "above_quarter": 0.0, "above_half": 0.0,
          "at_floor_count": 5, "at_ceiling_count": 0}
    return {"ceiling": 21474836.47, "floor": -3100000.0, "streets": {
        "preflop": {**st, "highest": 21474836.47 * high, "above_quarter": 0.1,
                    "at_ceiling_count": 7 if high >= 1 else 0},
        **{x: dict(st) for x in ("flop", "turn", "river")}}}


def bench(argv):
    o, _ = T.opts(argv)
    spec = json.load(open(o["spec"]))
    new, th = bool(spec["training"].get("every_hand")), int(o["threads"])
    T.log("bench", f"{'new' if new else 'today'} {th} {o['seconds']}")
    ips = float(os.environ.get("FAKE_SPEED", "100000")) * th / 64 * (1 if new else 5)
    print(json.dumps({"command": "bench", "threads": th, "iterations_per_second": ips,
                      "nodes_per_second": ips * 500, "seconds": 60.0, "resident_bytes": 40e9,
                      "lock_waits": th}))
    return 0


def train(argv):
    o, _ = T.opts(argv)
    cfg = json.load(open(o["config"]))
    d, ck = o["checkpoint-dir"], os.path.join(o["checkpoint-dir"], "checkpoint.ckpt")
    signal.signal(signal.SIGTERM, lambda *a: T.STOP.append(1))
    at = json.load(open(ck))["iterations"] if o.get("resume") else 0
    ips = float(os.environ.get("FAKE_TRAIN_SPEED", os.environ.get("FAKE_SPEED", "100000")))
    T.log("train", f"{at} {cfg['until']}")
    print(json.dumps({"event": "started", "iterations": at}), flush=True)
    T.fail("train", cfg["spec"]["training"]["seed"], at)
    log = os.path.join(d, "log.jsonl")
    before = [json.loads(x) for x in open(log)] if os.path.exists(log) else []

    def session(first, to):
        if first or not os.environ.get("FAKE_NO_LOG"):
            open(log, "a").write(json.dumps({"from": first, "to": to,
                                             "seconds": (to - first) / ips}) + "\n")
    start = at
    spent = sum(x["seconds"] for x in before)       # as the engine: its log's sessions, added up
    for stage in cfg["strategies"].get("at", []) + [cfg["until"]]:
        if stage <= at:
            continue
        time.sleep(float(os.environ.get("FAKE_TRAIN_SLEEP", "0")))
        if T.STOP:
            json.dump({"iterations": at}, open(ck, "w"))
            session(start, at)
            print(json.dumps({"event": "saved on SIGTERM", "iterations": at}), flush=True)
            return 75
        at = stage
        print(json.dumps({"iterations": at, "iterations_per_second": ips, "row_bytes": 33e9,
                          "resident_bytes": 41e9, "peak_resident_bytes": 42e9,
                          "visited": at}), flush=True)
        name = f"{cfg['stage_prefix']}-{at}.bps"
        open(os.path.join(d, name), "w").write(f"fake strategy {at}\n")
        open(os.path.join(d, "stages.jsonl"), "a").write(json.dumps(
            {"event": "stage", "iterations": at, "strategy": name,
             "train_seconds": spent + (at - start) / ips,
             "fingerprint": f"{at:016x}", "visited": at,
             "regrets": regrets(float(os.environ.get("FAKE_HIGH", "0.3"))), "peak_resident_bytes": 60e9}) + "\n")
        json.dump({"iterations": at}, open(ck, "w"))
    session(start, at)
    return 0


def match(argv):
    o, _ = T.opts(argv)
    field, agent = (label(x) for x in o["strategies"].split(","))
    deals, first, seed = int(o["deals"]), int(o["first-deal"]), int(o["seed"])
    T.fail("arena", seed, first)
    T.log("arena", f"{agent} {field} {seed} {first}")
    assert "rows" not in o
    x = steer("FAKE_TIES")
    mean = x.get(agent, 0.0) - x.get(field, 0.0)
    bad = 1 if os.environ.get("FAKE_ILLEGAL_MATCH") else 0
    rows = [{"agent": a, "seats": s, "hands": 6 * deals * s, "bb_per_100": m,
             "se": float(os.environ.get("FAKE_SE", "0.1")), "illegal_actions": bad}
            for a, s, m in ((field, 5, -mean / 5), (agent, 1, mean))]
    json.dump({"config": {"seed": seed, "deals": deals, "first_deal": first}, "results": rows},
              open(o["out"], "w"))
    return 0


def value(argv):
    o, _ = T.opts(argv)
    who = "R" if label(o["strategy"]) == "R" else "N"
    T.log("value", f"{who} {o['seat']} {o['seed']} {o['hands']}")
    print(json.dumps({"command": "respond-value", "seat": int(o["seat"]), "value": {
        "hands": int(o["hands"]), "std_err": 0.5,
        "bb_per_100": steer("FAKE_BR6", "N=4,R=4").get(who, 4.0)}}))
    return 0


def blueprint(argv):
    return {"bench": bench, "table-match": match, "respond-value": value,
            "respond": lambda a: T.respond(a, False)}.get(argv[0], lambda _: train(argv))(argv[1:])


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    sys.exit({"blueprint": blueprint, "lbr6": T.lbr6, "cargo": T.cargo}[name](sys.argv[1:]) or 0)

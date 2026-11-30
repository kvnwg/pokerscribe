"""A stand-in for the ``blueprint`` binary in the calibration job's tests: the commands
``tools/calibration/job.py`` runs, fast, with made-up but repeatable results.

- ``--config F --checkpoint-dir D [--resume]``: the cloud trainer, as the blueprint's. It
  prints ``started`` or ``resumed``, trains in sessions (the first of 1M iterations, then
  ``every_minutes`` long, never past the next stage), saves ``checkpoint.ckpt`` after each (to
  ``checkpoint.ckpt.tmp``, then a rename), appends the session to ``log.jsonl`` and prints a
  progress line. At a stage it writes ``strategy-<iterations>.bps`` (a ``.tmp`` first) and a
  line in ``stages.jsonl`` (printed too), whose change falls with the iterations. On SIGTERM it
  saves, prints ``saved on SIGTERM`` and exits 75. ``--resume`` without a checkpoint: exit 2; a
  checkpoint or ``spec.json`` of another spec: exit 1. Speed: FAKE_IPS iterations a second
  (default 2e9), times FAKE_HUGE_GAIN with huge pages on (default 1.05);
  FAKE_SLOW_IN=FOLDER:FACTOR divides it by FACTOR in the checkpoint folder named FOLDER (an ABBA
  part, for a pair that disagrees). A save takes FAKE_SAVE_SECONDS (default 0.02).
- ``table-match --strategies A,B --deals N --seed S``: a report as the binary's, agent 1 (the
  one seat) winning 4 bb/100 a doubling of iterations over agent 0, the main figure's sd a deal
  460 bb/100 and AIVAT's 285, every decision corrected. A file not there: exit 1.
  FAKE_NOISE scales the luck in both figures (default 1; 0 gives the edge exactly),
  FAKE_AIVAT_BIAS is added to agent 1's AIVAT figure (default 0), and FAKE_STRENGTH=ITS:X,...
  adds X bb/100 to the file of ITS iterations (a checkpoint that plays worse than the trend).
- ``respond`` and ``respond-value``: BR6's lines; the response file is written, then read.
  ``respond-value`` wins 150 bb/100 with an SE of 4, or FAKE_VALUES=ITS:BB,... against the file
  of ITS iterations, with an SE of FAKE_VALUE_SE. FAKE_HOLD_RESPOND=MARKER: while the file
  MARKER exists, ``respond --seat K`` for the K it holds deletes it and waits a minute (for a
  SIGTERM while BR6 trains: the job must kill it).
- FAKE_LOG=FILE: every command's arguments, appended to FILE as a JSON line.
- FAKE_FAIL_ONCE=COMMAND:MARKER: COMMAND (``train``, ``table-match``, ``respond``,
  ``respond-value``) exits 3 while the file MARKER exists, which it deletes (so it fails once).
- FAKE_HOLD_IN=FOLDER: the trainer in the checkpoint folder named FOLDER waits after loading
  until SIGTERM, then takes FAKE_HOLD_SAVE_SECONDS (default 0) to save (for a SIGTERM in a
  scratch step: the job must kill it, not wait for that save).
"""
from __future__ import annotations

import json
import math
import os
import random
import signal
import sys
import time

M = 1_000_000


def opts(args):
    out, i = {}, 0
    while i < len(args):
        if args[i].startswith("--"):
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                out[args[i][2:]] = args[i + 1]
                i += 2
            else:
                out[args[i][2:]] = ""
                i += 1
        else:
            i += 1
    return out


def say(obj):
    print(json.dumps(obj), flush=True)


def maybe_fail(command):
    spec = os.environ.get("FAKE_FAIL_ONCE", "")
    if spec:
        name, marker = spec.split(":", 1)
        if name == command and os.path.exists(marker):
            os.unlink(marker)
            print(f"fake: {command} fails (FAKE_FAIL_ONCE)", file=sys.stderr)
            sys.exit(3)


def write_whole(path, text, tmp):
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, path)


def stages_upto(s, until):
    if not s:
        return []
    out, at = [], s["first"]
    while at < until:
        out.append(at)
        at *= s["factor"]
    return out + [until]


def no_threads(spec):
    spec = json.loads(json.dumps(spec))
    spec.get("training", {}).pop("threads", None)
    return spec


def trainer(args):
    o = opts(args)
    with open(o["config"]) as f:
        cfg = json.load(f)
    d = o["checkpoint-dir"]
    os.makedirs(d, exist_ok=True)
    ck = os.path.join(d, "checkpoint.ckpt")
    stop = {"asked": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(asked=True))
    if "resume" in o and not os.path.exists(ck):
        print(f"--resume, but {ck} is not there", file=sys.stderr)
        return 2
    maybe_fail("train")
    spec = cfg["spec"]
    spec_path = os.path.join(d, "spec.json")
    if os.path.exists(spec_path):
        with open(spec_path) as f:
            if no_threads(json.load(f)) != no_threads(spec):
                print(f"{d} holds another run", file=sys.stderr)
                return 1
    with open(spec_path, "w") as f:
        json.dump(spec, f)
    at = 0
    if os.path.exists(ck):
        with open(ck) as f:
            saved = json.load(f)
        if no_threads(saved["spec"]) != no_threads(spec):
            print("the checkpoint is of another spec", file=sys.stderr)
            return 1
        at = saved["iterations"]
    huge = bool(cfg.get("huge_pages", True))
    ips = float(os.environ.get("FAKE_IPS", 2e9))
    if huge:
        ips *= float(os.environ.get("FAKE_HUGE_GAIN", 1.05))
    slow = os.environ.get("FAKE_SLOW_IN")
    if slow:
        part, factor = slow.split(":")
        if os.path.basename(os.path.normpath(d)) == part:
            ips /= float(factor)
    save_seconds = float(os.environ.get("FAKE_SAVE_SECONDS", 0.02))
    until = cfg["until"]
    stages = stages_upto(cfg.get("strategies"), until)
    time.sleep(0.02)        # loading
    say({"event": "resumed" if at else "started", "iterations": at, "target_iterations": until,
         "threads": spec["training"]["threads"], "stages": stages, "players": spec["players"],
         "huge_pages": {"marked": huge, "advised_bytes": 1000 if huge else 0,
                        "anon_huge_bytes": 900 if huge else 0}})

    def save():
        time.sleep(save_seconds)
        write_whole(ck, json.dumps({"iterations": at, "spec": spec}), ck + ".tmp")

    def stage():
        name = f"strategy-{at}.bps"
        path = os.path.join(d, name)
        write_whole(path, json.dumps({"iterations": at, "players": spec["players"]}),
                    os.path.join(d, f"strategy-{at}.tmp"))
        before = [s for s in stages if s < at and os.path.exists(os.path.join(d, f"strategy-{s}.bps"))]
        change = 0.5 * (stages[0] / at) ** 0.4 if before else None
        line = {"event": "stage", "iterations": at, "target_iterations": until, "strategy": name,
                "strategy_bytes": 100, "export_seconds": 0.01, "change": change,
                "change_from": f"strategy-{before[-1]}.bps" if before else None,
                "info_sets": at // 1000, "visited": at // 2000, "train_seconds": 1.0,
                "measure_seconds": 0.01, "resident_bytes": 2 * 10 ** 9,
                "peak_resident_bytes": 3 * 10 ** 9}
        say(line)
        with open(os.path.join(d, "stages.jsonl"), "a") as f:
            f.write(json.dumps(line) + "\n")

    if os.environ.get("FAKE_HOLD_IN") == os.path.basename(os.path.normpath(d)):
        while not stop["asked"]:
            time.sleep(0.01)
        time.sleep(float(os.environ.get("FAKE_HOLD_SAVE_SECONDS", 0)))
        save()
        say({"event": "saved on SIGTERM", "iterations": at, "target_iterations": until})
        return 75
    if at < until and at in stages and not os.path.exists(os.path.join(d, f"strategy-{at}.bps")):
        stage()
    chunk = M
    while at < until:
        nxt = next((s for s in stages if s > at), until)
        target = min(until, at + chunk, nxt)
        start = time.monotonic()
        frm = at
        last = start
        while at < target and not stop["asked"]:
            time.sleep(0.002)
            now = time.monotonic()
            at = min(target, at + max(1, int(ips * (now - last))))
            last = now
        t0 = time.monotonic()
        save()
        saved_for = time.monotonic() - t0
        seconds = time.monotonic() - start
        busy = max(seconds - saved_for, 1e-9)
        session = {"from": frm, "to": at, "seconds": seconds, "threads": 64,
                   "iterations_per_second": (at - frm) / busy,
                   "nodes_per_second": 600.0 * (at - frm) / busy, "info_sets": at // 1000,
                   "slots": at // 400, "bytes_per_info_set": 60.0, "table_bytes": 10 ** 9 + at,
                   "resident_bytes": 2 * 10 ** 9 + at, "saves": 1,
                   "longest_save_seconds": saved_for, "stopped": stop["asked"]}
        with open(os.path.join(d, "log.jsonl"), "a") as f:
            f.write(json.dumps(session) + "\n")
        say({"iterations": at, "target_iterations": until,
             "iterations_per_second": session["iterations_per_second"],
             "nodes_per_second": session["nodes_per_second"], "info_sets": session["info_sets"],
             "table_bytes": session["table_bytes"], "resident_bytes": session["resident_bytes"],
             "anon_huge_bytes": 900 if huge else 0, "save_seconds": saved_for,
             "stopped": stop["asked"]})
        if stop["asked"]:
            say({"event": "saved on SIGTERM", "iterations": at, "target_iterations": until})
            return 75
        if at == nxt and at < until:
            stage()
        chunk = max(1000, int(ips * float(cfg["every_minutes"]) * 60))
    say({"event": "done", "iterations": at})
    return 0


def iterations_of(path):
    with open(path) as f:
        return json.load(f)["iterations"]


def table_match(args):
    o = opts(args)
    maybe_fail("table-match")
    paths = o["strategies"].split(",")
    for p in paths:
        if not os.path.exists(p):
            print(f"{p}: not there", file=sys.stderr)
            return 1
    deals, seed = int(o.get("deals", 10000)), int(o.get("seed", 1))
    lineup = [1, 0, 0, 0, 0, 0]
    its = [iterations_of(p) for p in paths]
    rng = random.Random(f"{seed}-{deals}-{its}")
    strength = by_iterations("FAKE_STRENGTH", 0.0)
    edge = 4.0 * math.log2(its[1] / its[0]) + strength(its[1]) - strength(its[0])
    se, ase = 460 / math.sqrt(deals), 285 / math.sqrt(deals)
    noise = float(os.environ.get("FAKE_NOISE", 1))
    main = edge + noise * rng.gauss(0, se)
    aivat = edge + noise * rng.gauss(0, ase) + float(os.environ.get("FAKE_AIVAT_BIAS", 0))
    names = [f"{i}:{os.path.basename(p)}" for i, p in enumerate(paths)]
    results = []
    for i in (0, 1):
        sign = 1 if i == 1 else -0.2
        results.append({
            "index": i, "agent": names[i], "seats": 1 if i == 1 else 5, "hands": deals * (1 if i else 5),
            "bb_per_100": sign * main, "se": se, "plain_se": se * 1.4, "illegal_actions": 0,
            "actual_bb_per_100": sign * main * 1.1, "actual_se": se * 1.3,
            "aivat": {"bb_per_100": sign * aivat, "se": ase, "minus_main": sign * (aivat - main),
                      "minus_main_se": se * 0.7, "se_ratio": ase / se,
                      "corrected_decisions": deals * 8, "unknown_decisions": 0,
                      "unexplained_decisions": 0},
            "by_seat": []})
    hands = deals * 6
    report = {"format": "arena-match/1", "agents": names, "players": 6, "deals": deals,
              "hands": hands, "replays_per_deal": 6,
              "config": {"lineup": lineup, "deals": deals, "seed": seed, "duplicate": True},
              "results": results,
              "timing": {"seconds": hands / 60000, "hands_per_second": 60000.0, "threads": 64}}
    say({"command": "table-match", "strategies": paths, "lineup": lineup, "deals": deals,
         "seed": seed, "load_seconds": 0.01, "seconds": 0.02, "peak_resident_bytes": 12 * 10 ** 9,
         "report": report})
    return 0


def respond(args):
    o = opts(args)
    maybe_fail("respond")
    if not os.path.exists(o["strategy"]):
        return 1
    seconds = float(o["seconds"])
    hold = os.environ.get("FAKE_HOLD_RESPOND")
    if hold and os.path.exists(hold):
        with open(hold) as f:
            held = f.read().strip()
        if held == o.get("seat"):
            os.unlink(hold)
            time.sleep(60)
    time.sleep(0.05)
    with open(o["out"], "w") as f:
        json.dump({"response_to": o["strategy"], "seat": o.get("seat")}, f)
    say({"command": "respond", "strategy": o["strategy"], "response": o["out"],
         "response_bytes": 100, "seat": int(o["seat"]) if o.get("seat") else None, "threads": 64,
         "seed": int(o.get("seed", 1)), "linear": None, "iterations": int(seconds * 150000),
         "train_seconds": seconds, "prepare_seconds": 0.01, "nodes_per_second": 9e7,
         "info_sets": 10 ** 9, "visited": 10 ** 7, "value": None,
         "peak_resident_bytes": 30 * 10 ** 9})
    return 0


def respond_value(args):
    o = opts(args)
    maybe_fail("respond-value")
    with open(o["response"]) as f:
        json.load(f)
    hands = int(o.get("hands", 1_000_000))
    seat = int(o["seat"]) if o.get("seat") else None
    bb = by_iterations("FAKE_VALUES", 150.0)(iterations_of(o["strategy"]))
    se = float(os.environ.get("FAKE_VALUE_SE", 4.0))
    by_seat = [[0.0, None, 0]] * 6
    by_seat[seat or 0] = [bb, se, hands]
    say({"command": "respond-value", "strategy": o["strategy"], "response": o["response"],
         "seat": seat, "seed": int(o.get("seed", 8401)),
         "value": {"bb_per_100": bb, "std_err": se, "hands": hands, "by_seat": by_seat},
         "seconds": 0.03})
    return 0


def by_iterations(name, default):
    """FAKE_<name>=ITS:X,...: X for the file of ITS iterations, else ``default``."""
    out = {}
    for part in filter(None, os.environ.get(name, "").split(",")):
        its, x = part.split(":")
        out[int(its)] = float(x)
    return lambda its: out.get(its, default)


def main(argv):
    if os.environ.get("FAKE_LOG"):
        with open(os.environ["FAKE_LOG"], "a") as f:
            f.write(json.dumps(argv) + "\n")
    if argv and argv[0].startswith("--"):
        return trainer(argv)
    cmd = {"table-match": table_match, "respond": respond, "respond-value": respond_value}
    if not argv or argv[0] not in cmd:
        print(f"fake blueprint: unknown command {argv[:1]}", file=sys.stderr)
        return 2
    return cmd[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

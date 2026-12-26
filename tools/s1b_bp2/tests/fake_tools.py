#!/usr/bin/env python3
"""Stand-ins for the commands tools/s1b_bp2/job.py runs, for its tests. Which one it is comes
from its file name, as the tests link it: ``blueprint`` (the cloud trainer, ``table-match``,
``respond`` and ``respond-value``), ``lbr6``, ``compare.py`` and ``cargo``. Each writes what the
real one writes, in brief.

The tests steer them through the environment:
- FAKE_LOG: one line per command, ``<kind> <detail>``.
- FAKE_EDGE: ``OTHER>BASE=x,...``: compare.py's mean replayed value a hand, in big blinds, of
  file OTHER against file BASE (names without ``.bps``); 0 if not listed. FAKE_SD (default
  0.5): the hands' spread. Values are deterministic in the seed and the hand.
- FAKE_LBR6: ``FILE:SETTINGS=x,...``: what LBR6 wins against FILE, chips a hand (= bb/100);
  0 if not listed. FAKE_LBR6_SD (default 20): the deals' spread.
- FAKE_FAIL: ``<kind>:<seed>:<first>=<n>,...``: that command exits 3 its first n times (counts
  in FAKE_STATE). Kinds: compare, lbr6, arena, respond, value, train.
- FAKE_TRAIN: ``chunk,ips,resident_gb,save_seconds,sleep``: the trainer's chunk (iterations),
  its reported speed, resident bytes and checkpoint seconds, and the seconds each chunk sleeps
  (default ``1000000,250000,90,100,0``).
- FAKE_FIRST: ``iterations,ips``: a fresh start's first chunk, with its own reported speed (the
  real trainer's first session: 1M iterations ended by a checkpoint, reported slow).
- FAKE_SIGTERM_FILE: the trainer writes its pid there when it starts (for tests that stop it).
- FAKE_SLEEP: seconds each compare.py, lbr6 and table-match command sleeps.
- FAKE_UNREPLAYABLE: ``<seed>:<first>=n,...``: that compare.py shard counts n unreplayable hands.
- ``search leaf`` (tools/s1b_bp2/final.py's leaf build): FAKE_LEAF_STARTS (default 10) turn
  starts at FAKE_LEAF_BUCKETS (default 2) buckets, each part and the assembly sleeping
  FAKE_LEAF_SLEEP seconds;
  FAKE_FAIL ``leaf:<seed>:0=n`` makes it exit 3 its first n times, after its first line.
"""
import csv
import json
import math
import os
import shutil
import signal
import struct
import sys
import time


def opts(argv):
    out, pos = {}, []
    i = 0
    while i < len(argv):
        if argv[i].startswith("--"):
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                out[argv[i][2:]] = argv[i + 1]
                i += 2
            else:
                out[argv[i][2:]] = True
                i += 1
        else:
            pos.append(argv[i])
            i += 1
    return out, pos


def log(kind, detail=""):
    path = os.environ.get("FAKE_LOG")
    if path:
        with open(path, "a") as f:
            f.write(f"{kind} {detail}\n")


def pause():
    time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))


def fail(kind, seed, first):
    for item in filter(None, os.environ.get("FAKE_FAIL", "").split(",")):
        key, n = item.rsplit("=", 1)
        if key == f"{kind}:{seed}:{first}":
            state = os.path.join(os.environ["FAKE_STATE"], key.replace(":", "_"))
            done = int(open(state).read()) if os.path.exists(state) else 0
            if done < int(n):
                with open(state, "w") as f:
                    f.write(str(done + 1))
                print(f"fake failure {done + 1} of {n}", file=sys.stderr)
                sys.exit(3)


def illegal(kind, seed, first):
    """FAKE_ILLEGAL=kind:seed:first=n: that shard's report counts n illegal actions."""
    for item in filter(None, os.environ.get("FAKE_ILLEGAL", "").split(",")):
        key, n = item.rsplit("=", 1)
        if key == f"{kind}:{seed}:{first}":
            return int(n)
    return 0


def unit(*key):
    """A deterministic draw in [-1, 1) from the key."""
    h = 1469598103934665603
    for part in key:
        for ch in str(part):
            h = ((h ^ ord(ch)) * 1099511628211) % (1 << 64)
        h = ((h ^ 0x9E) * 1099511628211) % (1 << 64)
    return (h % 2000001) / 1000000.0 - 1.0


def table(spec, name):
    """FAKE_EDGE / FAKE_LBR6 as a dict."""
    out = {}
    for item in filter(None, os.environ.get(name, "").split(",")):
        k, v = item.rsplit("=", 1)
        out[k] = float(v)
    return out


def file_of(agent):
    """The strategy file an agent string names, without .bps."""
    s = agent.split(":", 1)[1] if agent.startswith("blueprint:") else agent
    return os.path.basename(s.split("?", 1)[0])[:-len(".bps")]


# --- blueprint ---------------------------------------------------------------------------------

STOP = []


def trainer(argv):
    o, _ = opts(argv)
    cfg = json.load(open(o["config"]))
    d = o["checkpoint-dir"]
    ck = os.path.join(d, "checkpoint.ckpt")
    if o.get("resume") and not os.path.exists(ck):
        print("--resume, but the checkpoint is not there", file=sys.stderr)
        return 2
    chunk, ips, res_gb, save_s, sleep = [float(x) for x in os.environ.get(
        "FAKE_TRAIN", "1000000,250000,90,100,0").split(",")]
    pidfile = os.environ.get("FAKE_SIGTERM_FILE")
    if pidfile:
        with open(pidfile, "w") as f:
            f.write(str(os.getpid()))
    signal.signal(signal.SIGTERM, lambda *a: STOP.append(1))
    at = json.load(open(ck))["iterations"] if os.path.exists(ck) else 0
    until = cfg["until"]
    s = cfg.get("strategies")
    prefix = cfg.get("stage_prefix", "strategy")
    stages = []
    if s:
        x = s["first"]
        while x < until:
            stages.append(x)
            x *= s["factor"]
        stages.append(until)
    seed = cfg["spec"]["training"]["seed"]
    log("train", f"{at} {until} {'resume' if o.get('resume') else 'fresh'}")
    print(json.dumps({"event": "resumed" if at else "started", "iterations": at,
                      "target_iterations": until, "stages": stages}), flush=True)
    fail("train", seed, at)

    def stage(it):
        name = f"{prefix}-{it}.bps"
        tmp = os.path.join(d, f".{name}.tmp")
        with open(tmp, "w") as f:
            f.write(f"fake strategy {seed} {it}\n")
        os.replace(tmp, os.path.join(d, name))
        with open(os.path.join(d, "stages.jsonl"), "a") as f:
            f.write(json.dumps({"event": "stage", "iterations": it, "strategy": name,
                                "strategy_bytes": os.path.getsize(os.path.join(d, name))})
                    + "\n")

    if at in stages and at < until and not os.path.exists(os.path.join(d, f"{prefix}-{at}.bps")):
        stage(at)
    first = [float(x) for x in os.environ["FAKE_FIRST"].split(",")] \
        if os.environ.get("FAKE_FIRST") and not at else None
    while at < until:
        nxt = min([x for x in stages if x > at] + [until])
        to = min(at + int(first[0] if first else chunk), nxt, until)
        rate = first[1] if first else ips
        first = None
        time.sleep(sleep)
        at = to
        with open(ck + ".tmp", "w") as f:
            json.dump({"iterations": at}, f)
        os.replace(ck + ".tmp", ck)
        stopped = bool(STOP)
        print(json.dumps({"iterations": at, "target_iterations": until,
                          "iterations_per_second": rate, "resident_bytes": int(res_gb * 1e9),
                          "save_seconds": save_s, "stopped": stopped}), flush=True)
        if stopped and at < until:
            print(json.dumps({"event": "saved on SIGTERM", "iterations": at,
                              "target_iterations": until}), flush=True)
            return 75
        if at == nxt and at < until and stages:
            stage(at)
    if stages and not os.path.exists(os.path.join(d, f"{prefix}-{until}.bps")):
        stage(until)
    path = os.path.join(d, "strategy.bps")
    if os.path.exists(path):
        os.remove(path)
    os.link(os.path.join(d, f"{prefix}-{until}.bps"), path)
    print(json.dumps({"event": "done", "iterations": at, "target_iterations": until}),
          flush=True)
    return 0


def table_match(argv):
    o, _ = opts(argv)
    field, agent = o["strategies"].split(",")
    deals, first, seed = int(o["deals"]), int(o.get("first-deal", 0)), int(o["seed"])
    fail("arena", seed, first)
    pause()
    log("arena", f"{file_of(agent)} {seed} {first}")
    fields = ["deal", "rotation", "main", "actual", "aivat"]
    rows = []
    for dl in range(first, first + deals):
        for r in range(6):
            v = 100.0 * unit("arena", seed, dl, r, file_of(agent))
            rows.append([float(dl), float(r), v, v * 1.5, v])
    header = {"fields": fields, "rows": len(rows), "agent": 1,
              "agents": [file_of(field), file_of(agent)],
              "config": {"lineup": [1, 0, 0, 0, 0, 0], "seed": seed, "duplicate": True,
                         "deals": deals, "first_deal": first, "big_blind": 100, "block": 32}}
    with open(o["rows"], "wb") as f:
        f.write((json.dumps(header) + "\n").encode())
        for row in rows:
            f.write(struct.pack("<5d", *row))
    with open(o["out"], "w") as f:
        json.dump({"deals": deals, "first_deal": first, "seed": seed,
                   "results": [{"agent": file_of(field), "illegal_actions": 0},
                               {"agent": file_of(agent),
                                "illegal_actions": illegal("arena", seed, first)}]}, f)
    return 0


def respond(argv, value):
    o, _ = opts(argv)
    seat = int(o["seat"])
    if value:
        fail("value", o["seed"], seat)
        log("value", f"{seat} {o['seed']} {o['hands']}")
        print(json.dumps({"command": "respond-value", "seat": seat,
                          "value": {"hands": int(o["hands"]), "bb_per_100": 4.0 + seat / 10,
                                    "std_err": 0.5, "by_seat": []}}))
        return 0
    fail("respond", o["seed"], seat)
    log("respond", f"{seat} {o['seed']} {o['iterations']} {o.get('threads')}")
    with open(o["out"], "w") as f:
        f.write("response\n")
    print(json.dumps({"command": "respond", "seat": seat, "iterations": int(o["iterations"]),
                      "train_seconds": 1.0}))
    return 0


def blueprint(argv):
    if argv and argv[0] == "table-match":
        return table_match(argv[1:])
    if argv and argv[0] == "respond":
        return respond(argv[1:], False)
    if argv and argv[0] == "respond-value":
        return respond(argv[1:], True)
    return trainer(argv)


# --- lbr6 --------------------------------------------------------------------------------------

def lbr6(argv):
    o, _ = opts(argv)
    deals, first, seed = int(o["deals"]), int(o.get("first-deal", 0)), int(o["seed"])
    target, settings = file_of(o["against"]), o["settings"]
    fail("lbr6", seed, first)
    pause()
    log("lbr6", f"{target} {settings} {seed} {first}")
    edge = table(None, "FAKE_LBR6").get(f"{target}:{settings}", 0.0)
    sd = float(os.environ.get("FAKE_LBR6_SD", "20"))
    with open(o["deal-rows"], "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["deal", "hands", "actual", "all_in_equity", "a6", "averaged"])
        for dl in range(first, first + deals):
            # A common part a deal (the same for every target: the deals are the same) and a
            # part of the target's own.
            per = edge + sd * (unit("deal", seed, dl, settings)
                               + 0.5 * unit("own", seed, dl, settings, target))
            w.writerow([dl, 6, 6 * per, 6 * per, 6 * per, 3])
    report = {"settings": {"name": settings, "streets": [], "equity": "all-in"},
              "against": [o["against"]], "plays": o.get("play", None if settings == "wide-t" else o["against"]), "players": int(o["players"]),
              "deals": deals, "hands": 6 * deals, "replays_per_deal": 6, "stack_bb": 100.0,
              "rake": None, "seed": seed, "threads": int(o["threads"]),
              "illegal_lbr6": illegal("lbr6", seed, first), "illegal_opponents": 0}
    if first:
        report["first_deal"] = first
    with open(o["out"], "w") as f:
        json.dump(report, f)
    return 0


# --- compare.py --------------------------------------------------------------------------------

def compare(argv):
    o, pos = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    other, hands = pos[0], int(pos[1])
    seed, first, tb = int(o["seed"]), int(o.get("first-hand", 0)), o["tables"]
    fail("compare", seed, first)
    pause()
    import pokerscribe_engine  # noqa: F401  the bindings must be first on the path
    a, b = file_of(other), file_of(o["base"])
    log("compare", f"{a} {b} {tb} {seed} {first}")
    edge = table(None, "FAKE_EDGE").get(f"{a}>{b}", 0.0)
    sd = float(os.environ.get("FAKE_SD", "0.5"))
    # A common part a hand (the same decks: the same for every pair) and a part of the pair's.
    resampled = [edge + sd * (unit("hand", seed, tb, first + i)
                              + 0.5 * unit("pair", seed, tb, first + i, a, b))
                 for i in range(hands)]
    decks = [(first + i) // 6 for i in range(hands)]
    unrep = int(table(None, "FAKE_UNREPLAYABLE").get(f"{seed}:{first}", 0))
    off = {"preflop": [hands * 2, 0], "flop": [hands, 1], "turn": [hands, 0],
           "river": [hands, 0]}
    saved = {"args": {"other": other, "base": o["base"], "hands": hands, "seed": seed,
                      "first_hand": first, "tables": tb, "save": o["save"]},
             "tables": {tb: {"diffs": resampled, "resampled": resampled, "decks": decks,
                             "agent": {"decisions": hands, "unreplayable": unrep},
                             "problems": {}, "other_problems": {},
                             "off_tree": {other: off, o["base"]: off},
                             "engine": os.path.basename(pokerscribe_engine.__file__)}}}
    with open(o["save"], "w") as f:
        json.dump(saved, f)
    print(f"{tb}      difference {sum(resampled) / max(hands, 1) * 100:+.1f} bb/100")
    return 0


# --- search leaf --------------------------------------------------------------------------------

def file_hash(path):
    h = 1469598103934665603
    with open(path, "rb") as f:
        for b in f.read():
            h = ((h ^ b) * 1099511628211) % (1 << 64)
    return f"{h:016x}"


def leaf_part_good(path, fp, k, size):
    try:
        with open(path, "rb") as f:
            head = json.loads(f.readline())
            body = f.read()
    except (OSError, ValueError):
        return False
    return head.get("fingerprint") == fp and head.get("part") == k and len(body) == size


def search(argv):
    if argv[:1] != ["leaf"]:
        print("fake search: leaf only", file=sys.stderr)
        return 2
    o, _ = opts(argv[1:])
    strategy, work = o["strategy"], o["work"]
    deals, seed, lanes = int(o["deals"]), int(o["seed"]), int(o["lanes"])
    pn = int(o.get("part-nodes", 256))
    starts = int(os.environ.get("FAKE_LEAF_STARTS", "10"))
    nb = int(os.environ.get("FAKE_LEAF_BUCKETS", "2"))
    sleep = float(os.environ.get("FAKE_LEAF_SLEEP", "0"))
    stop = []
    signal.signal(signal.SIGTERM, lambda *a: stop.append(1))
    shash = file_hash(strategy)
    fp = f"{shash}-{deals}-{seed}-{lanes}-{pn}-{nb}"
    os.makedirs(work, exist_ok=True)
    ck = os.path.join(work, "leaf.ckpt")
    resume = os.path.exists(ck)
    parts = math.ceil(starts / pn)
    sizes = [min(pn, starts - k * pn) * nb * nb * lanes * 4 for k in range(parts)]
    name = lambda k: os.path.join(work, f"part-{k:05d}.leafpart")  # noqa: E731
    done = [leaf_part_good(name(k), fp, k, sizes[k]) for k in range(parts)]
    say = lambda x: print(json.dumps(x), file=sys.stderr, flush=True)  # noqa: E731
    say({"event": "table leaves", "leaves": starts, "players": 6})
    say({"event": "resumed" if resume else "started", "turn_starts": starts, "buckets": nb,
         "parts": parts, "parts_done": sum(done), "iterations": sum(done) * deals,
         "target_iterations": parts * deals, "deals": deals, "seed": seed, "part_nodes": pn})
    fail("leaf", seed, 0)
    log("leaf-start", f"{sum(done)} {parts}")

    def save():
        with open(ck + ".tmp", "w") as f:
            json.dump({"fingerprint": fp, "done": [k for k in range(parts) if done[k]]}, f)
        os.replace(ck + ".tmp", ck)

    save()
    for k in range(parts):
        if done[k]:
            continue
        time.sleep(sleep)
        if stop:
            save()
            say({"event": "saved on SIGTERM", "parts_done": sum(done), "parts": parts})
            return 75
        body = bytes((seed + k * 7 + i) % 251 for i in range(sizes[k]))
        tmp = os.path.join(work, f".part-{k:05d}.leafpart.tmp")
        with open(tmp, "wb") as f:
            f.write((json.dumps({"fingerprint": fp, "part": k}) + "\n").encode())
            f.write(body)
        os.replace(tmp, name(k))
        done[k] = True
        save()
        log("leaf", str(k))
        say({"iterations": sum(done) * deals, "target_iterations": parts * deals, "part": k,
             "parts_done": sum(done), "parts": parts, "peak_resident_bytes": 1000000})
    time.sleep(sleep)               # the assembly's time
    out = os.path.join(work, os.path.basename(strategy) + ".leaf")
    with open(out, "wb") as f:
        f.write((json.dumps({"buckets": nb, "lanes": lanes, "deals": deals, "seed": seed})
                 + "\n").encode())
        for k in range(parts):
            with open(name(k), "rb") as g:
                g.readline()
                f.write(g.read())
    os.replace(out, strategy + ".leaf")
    shutil.rmtree(work)
    # As the real header, with the parts' summed build seconds (fixed here, so the table and
    # its sha256 stay the same from one build to the next).
    print(json.dumps({"nodes": list(range(starts)), "buckets": nb, "lanes": lanes,
                      "deals": deals, "seed": seed, "strategy_hash": shash,
                      "seconds": 0.1 * parts}))
    say({"event": "done", "tables_bytes": os.path.getsize(strategy + ".leaf")})
    return 0


def cargo(argv):
    if argv[:1] == ["--version"]:
        print("cargo 1.0.0 (fake)")
        return 0
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    built = "lbr6" if "lbr6" in argv else "search" if "search" in argv else "bindings"
    log("cargo", built)
    if built in ("lbr6", "search"):
        # The program: a script that runs the stand-in linked under its name beside this cargo.
        dest = os.path.join("target", "release", built)
        me = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), built)
        with open(dest, "w") as f:
            f.write(f"#!/bin/sh\nexec {sys.executable} {me} \"$@\"\n")
        os.chmod(dest, 0o755)
    else:
        with open(os.path.join("target", "release", "libfake.py"), "w") as f:
            f.write("def agents():\n    return []\n")
    return 0


def leave(status):
    """Ends the program at once. The real trainer hears a stop to its last moment. Python lets go of SIGTERM while it shuts
    down, and a stop that came just then ended a stand-in with -15 instead of its status."""
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(status or 0)


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    leave({"blueprint": blueprint, "lbr6": lbr6, "compare.py": compare, "search": search,
           "cargo": cargo}[name](sys.argv[1:]))

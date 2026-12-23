#!/usr/bin/env python3
"""A stand-in for the commands tools/s1b_r0s/job.py runs, for its tests. Which one it is comes
from its file name, as the tests link it: ``search`` (``leaf`` and ``table-latency``),
``compare.py`` and ``cargo``. Each writes what the real one writes, in brief.

The tests steer it through the environment:
- FAKE_LOG: a file that gets one line per command: ``<kind> <seed> <first> <threads> <start>
  <end>`` (the clock at its start and end, for counting what ran at once).
- FAKE_FAIL: ``<kind>:<seed>:<first>=<n>,...``: that command exits 3 its first n times (the
  counts in the folder FAKE_STATE). A comparison's kind is ``compare-<b|t|p>``.
- FAKE_SLEEP: seconds each command sleeps.
- FAKE_ENV_LOG: one line per command, ``<kind> <RAYON_NUM_THREADS>`` (``-`` if not set).
"""
import json
import os
import shutil
import sys
import time


def opts(argv):
    out, pos = {}, []
    i = 0
    while i < len(argv):
        if argv[i] == "--shared-cards":   # a flag, without a value
            out["shared-cards"] = True
            i += 1
        elif argv[i].startswith("--"):
            out[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            pos.append(argv[i])
            i += 1
    return out, pos


def begin(kind, seed, first):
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
    envlog = os.environ.get("FAKE_ENV_LOG")
    if envlog:
        with open(envlog, "a") as f:
            f.write(f"{kind} {os.environ.get('RAYON_NUM_THREADS', '-')}\n")
    t0 = time.time()
    time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
    return t0


def note(kind, seed, first, threads, t0):
    log = os.environ.get("FAKE_LOG")
    if log:
        with open(log, "a") as f:
            f.write(f"{kind} {seed} {first} {threads} {t0} {time.time()}\n")


def search(argv):
    cmd, rest = argv[0], argv[1:]
    if cmd == "leaf":
        o, _ = opts(rest)
        kind = "pfleaf" if o.get("start") == "flop" else "leaf"
        t0 = begin(kind, o["seed"], 0)
        resumed = os.path.isdir(o["work"])
        os.makedirs(o["work"], exist_ok=True)
        print(json.dumps({"event": "started", "resumed": resumed}), file=sys.stderr)
        with open(o["strategy"] + "." + kind, "w") as f:
            f.write(f"{kind} {o['deals']} {o['seed']} {o.get('lanes', 7)}\n")
        shutil.rmtree(o["work"])
        print(json.dumps({"lanes": int(o.get("lanes", 7)), "deals": int(o["deals"])}))
        note(kind, o["seed"], 0, o["threads"], t0)
        return
    sub, rest = rest[0], rest[1:]
    o, _ = opts(rest)
    if sub == "record":
        t0 = begin("record", o["seed"], 0)
        with open(o["out"], "w") as f:
            json.dump({"deals": int(o["deals"]), "agents": o["agents"].split(",")}, f)
        note("record", o["seed"], 0, 1, t0)
    else:
        t0 = begin("latency", 0, 0)
        with open(o["sets"]) as f:
            sets = json.load(f)
        with open(o["out"], "w") as f:
            json.dump({"agent": o["agent"], "deals": sets["deals"], "p50_ms": 1.0}, f)
        with open(o["ms-out"], "w") as f:
            json.dump([1.0, 2.0], f)
        note("latency", 0, 0, o["threads"], t0)


def compare(argv):
    o, pos = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    other, hands = pos[0], int(pos[1])
    seed, first, table = int(o["seed"]), int(o.get("first-hand", 0)), o["tables"]
    tag = "p" if "preflop=two" in other else ("t" if other.startswith("search6") else "b")
    t0 = begin(f"compare-{tag}", seed, first)
    import pokerscribe_engine  # noqa: F401  the bindings must be first on the path
    diff = (seed * 7 + first * 3 + hands) % 1000 / 10.0
    # compare.py's per-hand lists, as --save keeps them: the replayed values and absolute decks.
    resampled = [((seed + first + i) * 37 % 101 - 50) / 10.0 for i in range(hands)]
    decks = [(first + i) // 6 for i in range(hands)]
    saved = {"args": {"other": other, "base": o.get("base", "{}"), "hands": hands, "seed": seed,
                      "first_hand": first, "tables": table, "save": o["save"]},
             "tables": {table: {"diffs": [diff] * hands, "resampled": resampled,
                                "decks": decks, "agent": {"decisions": hands},
                                "engine": os.path.basename(pokerscribe_engine.__file__)}}}
    with open(o["save"], "w") as f:
        json.dump(saved, f)
    print(f"{table}      base   +0.0  other  +{diff:.1f} bb/100")
    note("compare", seed, first, o["jobs"], t0)


def cargo(argv):
    if argv[:1] == ["--version"]:
        print("cargo 1.0.0 (fake)")
        return
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    with open(os.path.join("target", "release", "libfake.py"), "w") as f:
        f.write("def agents():\n    return []\n")


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    {"search": search, "compare.py": compare, "cargo": cargo}[name](sys.argv[1:])

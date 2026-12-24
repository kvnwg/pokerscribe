#!/usr/bin/env python3
"""A stand-in for the commands the (b) cloud job runs (``tools/s1b_b/job.py``), for its tests.
Which one it is comes from its file name, as the tests link it: ``search`` (``lbr6`` and
``table-match``), ``compare.py`` and ``cargo``.

Each writes what the real one writes, in brief, decided by its arguments alone, except a
``seconds`` field (clock time, never compared).

The tests steer it through the environment:
- FAKE_LOG: a file that gets one line per command, ``<kind> <seed> <first> <threads>``.
- FAKE_FAIL: ``<kind>:<seed>:<first>=<n>,...``, and that command exits 3 its first n times.
  The counts are kept in FAKE_STATE, a folder.
- FAKE_SLEEP: seconds each command sleeps.
- FAKE_WRONG: ``<kind>``, and that kind's results change a value.
- FAKE_ENV_LOG: a file that gets one line per command, ``<kind> <RAYON_NUM_THREADS>
  <MALLOC_ARENA_MAX>`` (``-`` for one not set).
"""
import json
import os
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


def note(kind, seed, first, threads):
    log = os.environ.get("FAKE_LOG")
    if log:
        with open(log, "a") as f:
            f.write(f"{kind} {seed} {first} {threads}\n")
    envlog = os.environ.get("FAKE_ENV_LOG")
    if envlog:
        with open(envlog, "a") as f:
            f.write(f"{kind} {os.environ.get('RAYON_NUM_THREADS', '-')} "
                    f"{os.environ.get('MALLOC_ARENA_MAX', '-')}\n")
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
    time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))


def value(kind, *xs):
    v = sum((i + 1) * int(x) for i, x in enumerate(xs)) % 1000 / 10.0
    return v + (1.0 if os.environ.get("FAKE_WRONG") == kind else 0.0)


def search(argv):
    cmd, rest = argv[0], argv[1:]
    o, _ = opts(rest)
    seed, first, deals = int(o["seed"]), int(o.get("first-deal", 0)), int(o["deals"])
    note(cmd, seed, first, o["threads"])
    if cmd == "lbr6":
        report = {"against": [o["against"]], "settings": {"name": o["settings"]},
                  "deals": deals, "threads": int(o["threads"]),
                  "bb100": value("lbr6", seed, first, deals), "seconds": time.time(),
                  "stats": {"local_ms_by_opponents": [time.time()]}}
        if "deal-rows" in o:
            with open(o["deal-rows"], "w") as f:
                f.write("deal,hands,actual\n")
                for d in range(first, first + deals):
                    f.write(f"{d},6,{int(value('lbr6', seed, d) * 10)}\n")
    else:
        report = {"agents": o["strategies"].split(","), "deals": deals,
                  "results": [{"bb100": value("table-match", seed, first, deals)}],
                  "timing": {"seconds": time.time(), "threads": int(o["threads"])}}
        if "rows" in o:
            with open(o["rows"], "w") as f:
                for d in range(first, first + deals):
                    f.write(f"{d} {value('table-match', seed, d)}\n")
    with open(o["out"], "w") as f:
        json.dump(report, f)


def compare(argv):
    o, pos = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    other, hands = pos[0], int(pos[1])
    seed, first, table = int(o["seed"]), int(o.get("first-hand", 0)), o["tables"]
    note("compare", seed, first, o["jobs"])
    import pokerscribe_engine  # noqa: F401  the bindings must be first on the path
    diff = value("compare", seed, first, hands)
    saved = {"args": {"other": other, "base": o["base"], "hands": hands, "seed": seed,
                      "first_hand": first, "tables": table, "save": o["save"]},
             "tables": {table: {"diffs": [diff], "seconds": time.time(),
                                "engine": os.path.basename(pokerscribe_engine.__file__)}}}
    with open(o["save"], "w") as f:
        json.dump(saved, f)
    print("comparing ...")
    print(f"{table}      base   +0.0  other  +{diff:.1f} bb/100")
    print("             the Rust strategy: asked 3 times, 0 the engine could not replay")
    print(f"took {time.time()} seconds")


def cargo(argv):
    note("cargo", 0, 0, 0)
    if argv[:1] == ["--version"]:
        print("cargo 1.0.0 (fake)")
        return
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    with open(os.path.join("target", "release", "libfake.py"), "w") as f:
        f.write("def agents():\n    return []\n")


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    {"search": search, "compare.py": compare, "cargo": cargo}[name](sys.argv[1:])

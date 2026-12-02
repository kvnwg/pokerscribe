"""A stand-in for the ``blueprint`` binary in the variance cloud job's tests: ``table-match`` as
``tools/variance_cloud/job.py`` runs it, fast, with made-up but repeatable reports.

``table-match --strategies FIVE,ONE --deals N --seed S [--shared-randomness on|off]`` reads each
file (a small JSON with its ``iterations``; a file not there: exit 1) and prints the binary's
line: the default lineup (ONE at the first place), six players at 100 bb, duplicate, and the
measured agent's figures: an edge of 4 bb/100 a doubling of iterations (0 for the same file
twice), sd a deal 285 bb/100 on AIVAT (230 with shared randomness on), 300 for AIVAT minus main
and 700 for AIVAT minus the real chips, each drawn from a generator seeded by the seed and the
files; the plain figure is AIVAT minus the difference (its SE reported as 460).

- FAKE_BIAS: added to AIVAT and to both of its differences (default 0).
- FAKE_OLD=1: a report without ``minus_actual`` (an engine older than the variance PR).
- FAKE_UNKNOWN=SEED:N: N unknown decisions for agent 0 in the match of that seed.
- FAKE_PLAYS_SEED=SEED:OTHER: the match asked for SEED reports OTHER (a wrong report).
- FAKE_HOLD=MARKER: while the file MARKER exists, the match whose seed it holds deletes it and
  waits a minute (for a SIGTERM while a match runs: the job must kill it).
- FAKE_FAIL_ONCE=MARKER: the next match exits 3 while MARKER exists, which it deletes.
- FAKE_LOG=FILE: every command's arguments, appended to FILE as a JSON line.
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
import time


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


def by_seed(name):
    out = {}
    for part in filter(None, os.environ.get(name, "").split(",")):
        seed, x = part.split(":")
        out[int(seed)] = x
    return out


def table_match(args):
    o = opts(args)
    marker = os.environ.get("FAKE_FAIL_ONCE")
    if marker and os.path.exists(marker):
        os.unlink(marker)
        print("fake: table-match fails (FAKE_FAIL_ONCE)", file=sys.stderr)
        return 3
    paths = o["strategies"].split(",")
    its = []
    for p in paths:
        if not os.path.exists(p):
            print(f"{p}: not there", file=sys.stderr)
            return 1
        with open(p) as f:
            its.append(json.load(f)["iterations"])
    deals, seed = int(o.get("deals", 10000)), int(o.get("seed", 1))
    shared = o.get("shared-randomness", "off") == "on"
    hold = os.environ.get("FAKE_HOLD")
    if hold and os.path.exists(hold):
        with open(hold) as f:
            held = int(f.read().strip())
        if held == seed:
            os.unlink(hold)
            time.sleep(60)
    played = int(by_seed("FAKE_PLAYS_SEED").get(seed, seed))
    rng = random.Random(f"{seed}-{deals}-{its}-{shared}")
    edge = 4.0 * math.log2(its[1] / its[0])
    root = math.sqrt(deals)
    se, ase, mse, ase_actual = 460 / root, (230 if shared else 285) / root, 300 / root, 700 / root
    bias = float(os.environ.get("FAKE_BIAS", 0))
    # AIVAT first, then the plain figure from it, so that each is spread as its SE says (the
    # plain figure a little less: sqrt(285^2 + 300^2) = 414 a deal, not 460).
    aivat = edge + rng.gauss(0, ase)
    minus_main = rng.gauss(0, mse)
    main = aivat - minus_main
    minus_actual = bias + rng.gauss(0, ase_actual)
    aivat += bias
    minus_main += bias
    unknown = int(by_seed("FAKE_UNKNOWN").get(seed, 0))
    names = [f"{i}:{os.path.basename(p)}" for i, p in enumerate(paths)]
    results = []
    for i in (0, 1):
        sign = 1 if i == 1 else -0.2
        a = {"bb_per_100": sign * aivat, "se": ase, "minus_main": sign * minus_main,
             "minus_main_se": mse, "se_ratio": ase / se, "corrected_decisions": deals * 8,
             "unknown_decisions": unknown if i == 0 else 0, "unexplained_decisions": 0}
        if os.environ.get("FAKE_OLD") != "1":
            a.update(minus_actual=sign * minus_actual, minus_actual_se=ase_actual)
        results.append({"index": i, "agent": names[i], "seats": 1 if i == 1 else 5,
                        "hands": deals * 6, "bb_per_100": sign * main, "se": se,
                        "plain_se": se * 1.4, "actual_bb_per_100": sign * (aivat - minus_actual),
                        "actual_se": se * 1.3, "illegal_actions": 0, "aivat": a, "by_seat": []})
    report = {"format": "pokerscribe-arena/1", "agents": names, "players": 6, "deals": deals,
              "replays_per_deal": 6, "hands": deals * 6,
              "config": {"lineup": [1, 0, 0, 0, 0, 0], "stack": 10000, "small_blind": 50,
                         "big_blind": 100, "ante": 0, "deals": deals, "seed": played,
                         "duplicate": True, "all_in_equity": True, "shared_randomness": shared,
                         "threads": 0},
              "results": results,
              "timing": {"seconds": deals / 40000, "hands_per_second": 240000.0, "threads": 64}}
    print(json.dumps({"command": "table-match", "strategies": paths, "lineup": [1, 0, 0, 0, 0, 0],
                      "deals": deals, "seed": seed, "load_seconds": 7.0, "seconds": 9.0,
                      "peak_resident_bytes": 12 * 10 ** 9, "report": report}), flush=True)
    return 0


def main(argv):
    if os.environ.get("FAKE_LOG"):
        with open(os.environ["FAKE_LOG"], "a") as f:
            f.write(json.dumps(argv) + "\n")
    if not argv or argv[0] != "table-match":
        print(f"fake blueprint: unknown command {argv[:1]}", file=sys.stderr)
        return 2
    return table_match(argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

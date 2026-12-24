#!/usr/bin/env python3
"""Stand-ins for the commands tools/s1b_sc/job.py runs, chosen by the file name the tests link:
``search`` (table-match, lbr6, table-latency), ``compare.py`` and ``cargo``. Each writes files of
the real shapes. An agent's level (LEVEL, bb/100 over R4) plus a zero-mean pattern of the unit
makes its figures known. FAKE_FAIL holds commands' texts that always fail."""
import json
import os
import struct
import sys

LEVEL = {"R4": 0.0, "R": -2.0, "B0": -3.0, "S_off": 8.0, "S_fix": 9.0, "S": -20.0}
SWING = {"R4": 2, "R": 3, "S_off": 6, "S_fix": 9, "S": 5}
FIELDS = ["deal", "rotation", "main", "actual", "aivat"]


def who(name):
    if name == "{}":
        return "B0"
    if not name.startswith("search6:"):
        return "R" if "m3.bps" in name else "R4"
    return "S_off" if "multi=off" in name else "S_fix" if "mfocus=on" in name else "S"


def opts(argv):
    out, pos, i = {}, [], 0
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


def noise(unit, agent):
    """Zero over every four units, and another pattern for each agent."""
    return (1, -1, 1, -1)[unit % 4] * SWING[agent] + (2, 2, -2, -2)[unit % 4]


def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f)


def search(argv):
    if os.path.basename(os.getcwd()) and any(
            x in " ".join(argv) for x in filter(None, os.environ.get("FAKE_FAIL", "").split(","))):
        sys.exit(3)
    cmd = argv[0]
    o, _ = opts(argv[1:] if cmd != "table-latency" else argv[2:])
    if cmd == "table-latency":
        if argv[1] == "record":
            dump(o["out"], {"deals": int(o["deals"])})
            return
        groups = {"all": {"n": 3, "median_ms": 1.0, "p95_ms": 2.0, "p99_ms": 2.0, "max_ms": 2.0,
                          "fallbacks": 0, "deadline_violations": 0}}
        dump(o["out"], {"groups": groups})
        dump(o["ms-out"], [1.0])
        return
    n, first, seed = int(o["deals"]), int(o["first-deal"]), int(o["seed"])
    if cmd == "table-match":
        field, agent = o["strategies"].split(",")
        assert o["aivat"] == "off" and who(field) in ("R4", "R")
        level = LEVEL[who(agent)]
        rows = [(d, r, 2 * (level + noise(d, who(agent))) / 100, 0.0, 0.0)
                for d in range(first, first + n) for r in range(6)]
        head = {"fields": FIELDS, "rows": len(rows), "agent": 1, "agents": [field, agent],
                "config": {"first_deal": first, "deals": n, "seed": seed, "big_blind": 2,
                           "lineup": [1, 0, 0, 0, 0, 0]}}
        with open(o["rows"], "wb") as f:
            f.write(json.dumps(head).encode() + b"\n")
            for r in rows:
                f.write(struct.pack("<5d", *r))
        dump(o["out"], {"results": [{"agent": x, "illegal_actions": 0} for x in (field, agent)]})
        print(json.dumps({"other_seats": [{"name": agent, "report": {"searched": n,
                                                                      "multiway": 3}}]
                          if who(agent) not in ("R4", "R") else []}))
        return
    agent = who(o["against"])
    assert ("play" in o) == (o["settings"] == "fcpa6")
    assert "play" not in o or who(o["play"]) == "R"        # the anchor's preflop, always
    dump(o["out"], {"first_deal": first, "deals": n, "seed": seed, "players": 6,
                    "settings": {"name": o["settings"]}, "illegal_lbr6": 0,
                    "illegal_opponents": 0})
    with open(o["deal-rows"], "w") as f:
        f.write("deal,hands,averaged,actual,all_in_equity,a6\n")
        for d in range(first, first + n):
            x = 300 - 10 * LEVEL[agent] + noise(d, agent)      # chips a hand, 100 to a bb
            f.write(f"{d},6,6,0,{6 * x},0\n")


def compare(argv):
    import pokerscribe_engine  # noqa: F401  the bindings must be on the path
    o, pos = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    hands, first, agent = int(pos[1]), int(o["first-hand"]), who(pos[0])
    decks = [(first + i) // 6 for i in range(hands)]
    level = LEVEL[agent] - LEVEL[who(o["base"])]
    vals = [(level + noise(d, agent)) / 100 for d in decks]
    dump(o["save"], {"args": {"other": pos[0], "base": o["base"], "hands": hands,
                              "seed": int(o["seed"]), "first_hand": first,
                              "tables": o["tables"]},
                     "tables": {o["tables"]: {"resampled": vals, "diffs": vals, "decks": decks,
                                              "agent": {"decisions": hands, "unreplayable": 0}}}})


def cargo(argv):
    if argv[:1] == ["--version"]:
        print("cargo 1.0.0 (fake)")
        return
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    with open(os.path.join("target", "release", "libfake.py"), "w") as f:
        f.write("def agents():\n    return []\n")


if __name__ == "__main__":
    {"search": search, "compare.py": compare,
     "cargo": cargo}[os.path.basename(sys.argv[0])](sys.argv[1:])

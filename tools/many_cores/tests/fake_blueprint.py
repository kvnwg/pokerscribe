#!/usr/bin/env python3
"""Stand-in for ``blueprint speeds``: the lines of a plan at once, made-up figures. FAKE_SPEED: the new
way's rounds a second at 64 threads (155,000 unless set). FAKE_MERGE: the share of it
that is left when the threads merge every 16 or 8 rounds (1 unless set). FAKE_LOST: updates it says were lost.
FAKE_DIE=START: it dies in that start, every time. FAKE_WAIT=START: it hangs there. FAKE_SLEEP: seconds a leg."""
import json
import os
import sys
import time

assert sys.argv[1:3] == ["speeds", "--plan"], sys.argv
plan = json.load(open(sys.argv[3]))
speed, lost = float(os.environ.get("FAKE_SPEED", "155000")), int(os.environ.get("FAKE_LOST", "0"))
merging = {n: float(os.environ.get("FAKE_MERGE", "1")) for n in (16, 8)}


def say(**x):
    print(json.dumps(x), flush=True)


say(event="game", seconds=1.0, resident_bytes=10**9, cores=64)
for s in plan["starts"]:
    first = bool(s.get("written_first"))
    say(event="start", start=s["name"], written_first_bytes=99 * 10**9 * first, written_first_seconds=8.0 * first)
    for x in s["legs"]:
        say(event="leg", start=s["name"], leg=x["name"], pid=os.getpid())
        if os.environ.get("FAKE_DIE") == s["name"]:
            os._exit(9)
        if os.environ.get("FAKE_WAIT") == s["name"]:
            time.sleep(600)
        time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
        rate = {64: 1.0, 62: 0.99, 48: 0.8, 32: 0.6}[x["threads"]] * (speed if x["merge_every"] else 37000) * (1.1 if first else 1)
        rate *= merging.get(x["merge_every"], 1)
        say(event="speed", start=s["name"], leg=x["name"], threads=x["threads"], merge_every=x["merge_every"], rounds_per_second=rate,
            nodes_per_second=rate * 1000, waits_per_round=0.1, anon_huge_bytes=10**9, resident_bytes=2 * 10**10,
            usage={"involuntary_switches": 5, "minor_faults": 6})
    if s.get("count_updates"):
        say(event="updates", start=s["name"], added={"regrets": -7, "strategies": 10**7}, held={"regrets": -7 - lost, "strategies": 1e7},
            lost={"regrets": lost, "strategies": 0.9})

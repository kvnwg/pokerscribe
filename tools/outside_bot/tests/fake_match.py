#!/usr/bin/env python3
"""Stands in for our ``outside-match`` in the job's tests: the same options, a line of made-up numbers
in the same form, no poker. What it does wrong comes from the environment."""
import json
import os
import random
import sys
import time


def line(o: dict) -> dict:
    deals, seed, first = int(o["deals"]), int(o["seed"]), int(o.get("first-deal", 0))
    names = o["strategies"].split(",")
    rng = random.Random(seed * 1000003 + first)
    edge = float(os.environ.get("FAKE_EDGE", "0")) * (1 if names[0].startswith("outside:") else -1)
    lone = [rng.gauss(edge, 30.0) for _ in range(deals)]           # a deal's result, bb/100, for agent 1

    def fig(xs):
        m = sum(xs) / len(xs)
        return m, (sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)) ** 0.5

    results, by_street = [], {}
    for index, share in ((0, -0.2), (1, 1.0)):
        m, se = fig([x * share for x in lone])
        seats, hands = (5, 1)[index], 6 * deals * (5, 1)[index]
        results.append({
            "index": index, "agent": f"{index}:x", "seats": seats, "hands": hands, "bb_per_100": m, "se": se,
            "aivat": {"bb_per_100": m * 0.9, "se": se * 0.7}, "illegal_actions": 0,
            "by_seat": [{"seat": i, "position": p, "hands": hands // 6, "bb_per_100": m + 10 * (i - 2.5) , "se": se}
                        for i, p in enumerate(("BTN", "SB", "BB", "UTG", "HJ", "CO"))]})
        by_street[str(index)] = {s: {"hands": 1, "chips": m * hands * w} for s, w in (
            ("preflop", 0.5), ("flop", 0.2), ("turn", 0.2), ("river", 0.1), ("no-decision", 0.0))}
    return {"command": "table-match", "strategies": names, "lineup": [1, 0, 0, 0, 0, 0], "deals": deals, "seed": seed,
            **({"first_deal": first} if first else {}), "by_street": by_street,
            "report": {"deals": deals, "hands": 6 * deals, "results": results,
                       "timing": {"seconds": 1.0 / int(o["threads"])}},
            "off_tree": [{"off_tree_share": 0.02}],
            "other_seats": [{"decisions": 10 * deals, "refused": int(os.environ.get("FAKE_REFUSED", "0")), "bad_answers": 0,
                             "examples": [], "sources": {"blueprint": 9 * deals, "fallback: no node": deals}}]}


if __name__ == "__main__":
    opts = dict(zip((a[2:] for a in sys.argv[1::2]), sys.argv[2::2]))
    time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
    with open(os.environ["FAKE_LOG"], "a") as f:
        f.write(" ".join(sys.argv[1:]) + "\n")
    bad = os.environ.get("FAKE_FAILS", "")
    if bad and f"{opts['seed']}:{opts['first-deal']}" == bad:
        sys.exit("made to fail")
    print(json.dumps(line(opts)))

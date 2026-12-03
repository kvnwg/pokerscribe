"""E3 of the limp alternatives (experiments.md, pre-registered): each agent against the
arena's mixed, mixed-loose, call, tag and tag-loose, duplicate deals, all-in equity, AIVAT off
(L, F and M have limps in their menus, outside its approval).

    python arena.py --deals 20000 --seed 1301731 --out arena.json NAME=blueprint:FILE ...
"""
import argparse
import json
import math
import time

import pokerscribe_engine as pe

BOTS = ["mixed", "mixed-loose", "call", "tag", "tag-loose"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agents", nargs="+", help="NAME=SPEC, the first the reference (S)")
    ap.add_argument("--deals", type=int, default=20000)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = {"bots": BOTS, "deals": a.deals, "seed": a.seed, "agents": {}}
    for item in a.agents:
        name, spec = item.split("=", 1)
        t0 = time.time()
        report = pe.run_match([spec] + BOTS, a.deals, a.seed, players=6, lineup=[0, 1, 2, 3, 4, 5],
                              stack=10000, small_blind=50, big_blind=100, duplicate=True, all_in_equity=True,
                              threads=a.threads, aivat=False)
        r = report.result(0)
        out["agents"][name] = {"spec": spec, "seconds": time.time() - t0, "result": r,
                               "bots": {b: report.result(i + 1) for i, b in enumerate(BOTS)}}
        print(name, json.dumps(r)[:400], f"{time.time() - t0:.0f}s", flush=True)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

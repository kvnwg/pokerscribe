"""What each play run of the searcher check costs (PLAN.md, "Cost"): its real shards, in the order the
job starts them, on 64 cores, one shard a core.

    python3 docs/research/runs/s1b/searcher_check/run_cost.py CONFIG ...

CONFIG is a phase's config as make_config.py writes it. Rates are CPU seconds a hand or a deal: the
tables' from the judged play run (13 Dec), the rest from the free check times 0.80 (a hand of S took
that much less CPU on the cloud machine than here); high: 1.2 instead, and 1.2 times the tables'.
Every arena and LBR6 shard loads its files first (45 s, an estimate; high, twice that). Two
packings of the 64 cores: the 96.6% measured over the whole judged run (REVIEW_2.md, finding 7),
used for the central case, and the 85% planned before it, kept for the high case. A shorter run has a
longer tail for its size, so where a run's own schedule packs worse than that, its own is used.
Standard library only."""
import heapq
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                *[".."] * 5)))
from tools.s1b_sc import job as J  # noqa: E402

CORES, HOUR = 64, 2.3423                      # $ an hour: machine, address and disk
PACKED, BOOT = {"central": 0.966, "high": 0.85}, {"central": 0.35, "high": 0.50}
LAB, LOAD = {"central": 0.80, "high": 1.2}, {"central": 45, "high": 90}
TABLES = {"S_off": 2.25 * 0.70, "S": 2.25, "B0": 0.145}            # the judged run's machine
OTHERS = {("arena", "S_off"): 8.16, ("arena", "S_fix"): 8.47, ("arena", None): 0.007,
          ("wide-t", "S_off"): 43.38, ("wide-t", None): 0.57, ("fcpa6", "S_off"): 34.70,
          ("fcpa6", None): 0.075, ("speed", "S_off"): 12.86, ("speed", "S_fix"): 13.02}


def seconds(c: dict, case: str) -> float:
    """A shard's wall clock on its core."""
    n = J.size_of(c)[1]
    if c["kind"] == "compare":
        return n * TABLES["B0" if c["base"] == J.B0 else c["agent"]] * (1.2 if case == "high" else 1)
    who = c["agent"] if c["agent"] in ("S_off", "S_fix") else None
    return n * OTHERS[(c.get("settings") or c["kind"], who)] * LAB[case] \
        + (LOAD[case] if c["kind"] != "speed" else 0)


def run(cfg: dict, case: str) -> dict:
    slots, total, by = [0.0] * CORES, 0.0, {}
    for name in J.order(cfg):
        cond = name.split("-", 1)[0]
        s = seconds(cfg["conditions"][cond], case)
        heapq.heappush(slots, heapq.heappop(slots) + s)
        total += s
        by[cond] = by.get(cond, 0.0) + s / 3600
    own = total / CORES / max(slots)
    hours = total / 3600 / CORES / min(PACKED[case], own) + BOOT[case]
    return {"core_hours": total / 3600, "by_condition": {k: round(v, 1) for k, v in by.items()},
            "own_packing": own, "hours": hours, "usd": hours * HOUR}


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        for case in ("central", "high"):
            r = run(cfg, case)
            print(f"{cfg['phase']}, {case}: {r['core_hours']:.0f} core-hours, {r['hours']:.2f} h, "
                  f"${r['usd']:.2f} (its own schedule fills {r['own_packing']:.1%} of 64 cores)")
        print("  ", run(cfg, "central")["by_condition"])

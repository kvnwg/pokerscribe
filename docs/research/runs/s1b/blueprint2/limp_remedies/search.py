"""The search arm, Ms (PREREG.md, sections 3 and 4.5): LBR6-fcpa6 by line against M_1's file
searched with the multiway fix (S_fix's options), through `search lbr6`.

    python search.py --k10 DIR --lab DIR --raw DIR leaf     # M_1's leaf tables, seed 1,316,077
    python search.py --k10 DIR --lab DIR --raw DIR pilot    # 10 deals on 1,316,074, timed, never read
    python search.py --k10 DIR --lab DIR --raw DIR run      # N deals on 1,316,047 (N from the pilot)

N is the largest multiple of 100, at most 2,000, whose projected wall time fits in 6 hours from
the pilot's time a deal. Below 200 the arm is not run, and results/search/run.json says so.
Each step's start and end go to results/steps.jsonl; the rows go to --raw.

Two changes after the first pilot (README, section 6), neither touching what is read:
- The pilot passes --block 3. `search lbr6` gives each thread 32 deals in a row by default, so
  10 deals ran on one core, not on the four that PREREG 4.5 times. Pilot rows are never read.
- The run plays its N deals in shards of 500 with --first-deal (each deal the hand the whole run
  plays), so a container restart loses one shard, not the run. The rows are joined in deal order.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import shutil
import sys
import time

import readings as r

SEARCH = os.path.join(r.RELEASE, "search")
LEAF_SEED, PILOT_SEED, PILOT_DEALS = 1316077, 1316074, 10
BUDGET_SECONDS, MOST, LEAST = 6 * 3600, 2_000, 200
PILOT_BLOCK, SHARD = 3, 500
OUT = os.path.join(r.RESULTS, "search")


def name(m1: str, k10: str) -> str:
    return (f"search6:{m1}?tables={k10}&read={r.READ}&iters=400/300/1000&min=32&multi=average"
            f"&miters=6976/33984/4096&mmin=4096&mcache=32&leaf={m1}.leaf&map=1&mfocus=on&mkeys=bucket")


def lbr6(a, m1: str, s1: str, deals: int, seed: int, label: str, raw: str, extra: list = ()) -> float:
    rows, lines = os.path.join(raw, label + ".deals.csv"), os.path.join(raw, label + ".lines.csv")
    report = os.path.join(raw if label.startswith("pilot") else OUT, label + ".json")
    t0 = time.time()
    r.step(f"search {label}",
           [SEARCH, "lbr6", "--against", name(m1, a.k10), "--settings", "fcpa6", "--play", r.blueprint(s1),
            "--deals", deals, "--seed", seed, "--players", 6, "--threads", a.threads, "--tables", a.k10,
            "--by-line", "on", "--out", report + ".part", "--deal-rows", rows, "--line-rows", lines, *extra],
           report)
    seconds = time.time() - t0
    if os.path.exists(report + ".part"):
        r.gzip_to(rows, rows + ".gz")
        r.gzip_to(lines, lines + ".gz")
        os.replace(report + ".part", report)
    return seconds


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--lab", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--threads", default="4")
    ap.add_argument("what", choices=("leaf", "pilot", "run"))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    raw = os.path.join(a.raw, "search")
    os.makedirs(raw, exist_ok=True)
    files = r.Files(a.lab, a.lab)
    m1, s1 = files.path("M", 1), files.path("S", 1)
    if a.what == "leaf":
        record = os.path.join(OUT, "leaf.json")
        if not os.path.exists(m1 + ".leaf"):
            t0 = time.time()
            r.step("search leaf M_1-64M",
                   [SEARCH, "leaf", "--strategy", m1, "--tables", a.k10, "--deals", 20000, "--lanes", 16,
                    "--threads", a.threads, "--seed", LEAF_SEED], m1 + ".leaf")
            json.dump({"seconds": round(time.time() - t0, 1), "leaf_sha256": r.sha256(m1 + ".leaf"),
                       "leaf_bytes": os.path.getsize(m1 + ".leaf"), "search_sha256": r.sha256(SEARCH)},
                      open(record, "w"), indent=1)
        return 0
    if not os.path.exists(m1 + ".leaf"):
        raise SystemExit("M_1's leaf tables first (leaf)")
    pilot = os.path.join(OUT, "pilot.json")
    if a.what == "pilot":
        if not os.path.exists(pilot):
            seconds = lbr6(a, m1, s1, PILOT_DEALS, PILOT_SEED, "pilot", raw, ["--block", PILOT_BLOCK])
            per = seconds / PILOT_DEALS
            n = min(MOST, int(BUDGET_SECONDS / per) // 100 * 100)
            json.dump({"deals": PILOT_DEALS, "seed": PILOT_SEED, "block": PILOT_BLOCK, "seconds": round(seconds, 1),
                       "seconds_a_deal": round(per, 2), "planned_deals": n, "run": n >= LEAST},
                      open(pilot, "w"), indent=1)
        print(open(pilot).read())
        return 0
    plan = json.load(open(pilot))
    run = os.path.join(OUT, "run.json")
    if not plan["run"]:
        json.dump({"run": False, "why": f"the pilot took {plan['seconds_a_deal']} s a deal: "
                   f"{plan['planned_deals']} deals fit in 6 hours, under {LEAST}"}, open(run, "w"), indent=1)
        return 0
    n = plan["planned_deals"]
    shards = []
    for first in range(0, n, SHARD):
        label = f"Ms_1-64M.from{first}"
        timing = os.path.join(OUT, label + ".seconds.json")
        if not os.path.exists(timing):
            seconds = lbr6(a, m1, s1, min(SHARD, n - first), r.FCPA6_SEED, label, raw, ["--first-deal", first])
            json.dump({"seconds": round(seconds, 1)}, open(timing, "w"))
        shards.append({"first_deal": first, "deals": min(SHARD, n - first), "report": label + ".json",
                       "seconds": json.load(open(timing))["seconds"]})
    for kind in ("deals", "lines"):
        joined = os.path.join(raw, f"Ms_1-64M.{kind}.csv.gz")
        with gzip.open(joined + ".part", "wt") as out:
            for i, sh in enumerate(shards):
                with gzip.open(os.path.join(raw, f"Ms_1-64M.from{sh['first_deal']}.{kind}.csv.gz"), "rt") as f:
                    header = f.readline()
                    if i == 0:
                        out.write(header)
                    shutil.copyfileobj(f, out)
        os.replace(joined + ".part", joined)
    json.dump({"run": True, "deals": n, "shards": shards}, open(run, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""RUNG.md: wide-T on seed 2, both fixes together (MWI) if that reading repeats, then seed 1's S, M,
MW, MWI, L2W and SW continued to 256M and read.

    python rung.py --k10 DIR --work DIR --raw DIR

Every step is skipped when its report or strategy file is there, so a stopped run resumes by
running the same command. Steps go to results/steps.jsonl, trainings to results/train.jsonl.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import readings as r  # noqa: E402
import train as t  # noqa: E402

UNTIL = 256_000_000
WIDET2_DEALS, WIDET2_SEED = 12_000, 1316284
HANDS, SEED = 60_030, 1316276
W2_ARMS = ("S", "M", "MW", "SW", "L2W", "MI")


def train_runs(a, runs: list, stages: tuple) -> None:
    t.STAGES = stages
    sys.argv = ["train.py", "--k10", a.k10, "--work", a.work, *runs]
    if t.main() != 0:
        raise SystemExit("rung failed: training")


def table(a, files, arm: str) -> None:
    summary = os.path.join(r.RESULTS, "tables256", f"{arm}_1.json")
    full = os.path.join(a.raw, "tables256", f"{arm}_1.json")
    if os.path.exists(summary):
        return
    script = r.ROUTE_TABLES if arm == "R" else r.TABLES
    cmd = [sys.executable, script, r.agent(files, arm, 1, a.k10, True),
           r.blueprint(files.path("S", 1), a.k10), "--hands", HANDS, "--seed", SEED,
           "--jobs", a.threads, "--out", full + ".part"]
    r.step(f"tables256 {arm}_1", cmd, full)
    if os.path.exists(full + ".part"):
        os.replace(full + ".part", full)
    d = json.load(open(full))
    for row in d["tables"].values():
        row.pop("per_hand", None)
    d["arm"], d["seed"] = arm, 1
    json.dump(d, open(summary, "w"), indent=1)


def fcpa6(a, files, arm: str) -> None:
    name = f"{arm}_1-256M"
    r.lbr6(name, "fcpa6", r.agent(files, arm, 1, a.k10, False), r.blueprint(files.path("S", 1)),
           r.FCPA6_DEALS, r.FCPA6_SEED, a.k10, os.path.join(a.raw, "fcpa6"),
           os.path.join(r.RESULTS, "fcpa6", name + ".json"), a.threads, "fcpa6 256M")


def isolation_repeats(a) -> bool:
    """W2-b: MI minus M in wide-T's limp-raised pots on seed 2, z <= -2.5. Kept in results/w2b.json."""
    out = os.path.join(r.RESULTS, "w2b.json")
    if not os.path.exists(out):
        import analyze as an
        per = {}
        for cell in ("line limp-raised", "line limp-raised & players 3+"):
            per[cell] = an.diff(an.Deals(a.raw), "widet", "MI", "M", 2, cell)
        json.dump({"MI minus M, seed 2": per, "repeats": an.z(per["line limp-raised"]) <= -2.5},
                  open(out, "w"), indent=1)
    return json.load(open(out))["repeats"]


def mwi_64(a) -> None:
    train_runs(a, ["MWI_1", "MWI_2"], (32_000_000, 64_000_000))
    files = r.Files(a.work)
    for s in (1, 2):
        name = f"MWI_{s}-64M"
        r.lbr6(name, "fcpa6", r.agent(files, "MWI", s, a.k10, False), r.blueprint(files.path("S", s)),
               r.FCPA6_DEALS, r.FCPA6_SEED, a.k10, os.path.join(a.raw, "fcpa6"),
               os.path.join(r.RESULTS, "fcpa6", name + ".json"), a.threads)
    for s, deals, seed in ((1, r.WIDET_DEALS, r.WIDET_SEED), (2, WIDET2_DEALS, WIDET2_SEED)):
        name = f"MWI_{s}-64M"
        r.lbr6(name, "wide-t", r.agent(files, "MWI", s, a.k10, False), None, deals, seed, a.k10,
               os.path.join(a.raw, "widet"), os.path.join(r.RESULTS, "widet", name + ".json"), a.threads)
    for s in (1, 2):
        r.tables(a, files, "MWI", s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--threads", default="4")
    a = ap.parse_args()
    a.k10 = os.path.abspath(a.k10)
    for d in ("widet", "tables256", "fcpa6"):
        os.makedirs(os.path.join(r.RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    files = r.Files(a.work)
    for arm in W2_ARMS:
        name = f"{arm}_2-64M"
        r.lbr6(name, "wide-t", r.agent(files, arm, 2, a.k10, False), None, WIDET2_DEALS,
               WIDET2_SEED, a.k10, os.path.join(a.raw, "widet"),
               os.path.join(r.RESULTS, "widet", name + ".json"), a.threads)
    both = isolation_repeats(a)
    if both:
        mwi_64(a)
    r.STAGE = UNTIL
    files = r.Files(a.work)
    groups = [(["S_1", "M_1", "MW_1"], ("S", "M", "MW"), ("M", "MW", "R"))]
    if both:
        groups.append((["MWI_1"], ("MWI",), ("MWI",)))
    groups.append((["L2W_1", "SW_1"], ("L2W", "SW"), ("L2W", "SW")))
    for runs, read, played in groups:
        train_runs(a, runs, (UNTIL,))
        for arm in read:
            fcpa6(a, files, arm)
        for arm in played:
            table(a, files, arm)
    r.log({"step": "rung", "done": True})
    return 0


if __name__ == "__main__":
    sys.exit(main())

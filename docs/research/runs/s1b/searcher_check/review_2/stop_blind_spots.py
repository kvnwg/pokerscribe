"""Which damaged leaf tables pass the check between the two runs (REVIEW_2.md, finding 3).

    python3 docs/research/runs/s1b/searcher_check/review_2/stop_blind_spots.py

Uses the plan's own code: ``leaf_build.values`` on stand-in table files with Mark 3's 45,999 turn
starts and 16 lanes (8 buckets, not 200, so that a file is 188 MB), then ``prepare.table_checks``
with the judged build's record made over for R4. A sound table is share = 0.5 + slope x (own bucket
minus the other's). About a minute, $0. Standard library only."""
import copy
import importlib.util
import json
import os
import random
import struct
import sys
import tempfile
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))
from tools.s1b_sc import leaf_build as B  # noqa: E402

spec = importlib.util.spec_from_file_location("prepare", os.path.join(HERE, "..", "prepare.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

STARTS, LANES, NB, PART = 45_999, 16, 8, 256       # search leaf's part: 256 turn starts
rng = random.Random(1316480)                        # noise only; no hand is dealt


def lane(sign: float) -> bytes:
    return array("f", [0.5 + sign * 0.05 * (i - j) + rng.gauss(0, 0.05)
                       for i in range(NB) for j in range(NB)]).tobytes()


GOOD, SWAPPED, ZERO = [lane(1) for _ in range(64)], [lane(-1) for _ in range(64)], bytes(4 * NB * NB)


def write(path: str, bad_starts=range(0), bad_lanes=False) -> None:
    head = json.dumps({"nodes": list(range(STARTS)), "buckets": NB, "lanes": LANES}).encode()
    with open(path, "wb") as f:
        f.write(b"PSLEAF1\n" + struct.pack("<Q", len(head)) + head)
        for k in range(STARTS):
            pool = SWAPPED if k in bad_starts else GOOD
            f.write(pool[k % 64])
            f.write(ZERO * (LANES - 1) if bad_lanes
                    else b"".join(pool[(k + n) % 64] for n in range(1, LANES)))


def verdict(look: dict, src_tables: dict) -> str:
    old, cfg = P.judged_leaf(), P.load(P.CONFIG)
    rec, m = copy.deepcopy(old), cfg["mark3"]
    rec.update(seed=cfg["leaf"]["seed"])
    rec["header"].update(strategy=m["file"], strategy_hash="0" * 16)
    src = {"mark3": {k: m[k] for k in ("bytes", "sha256")}, "tables": src_tables}
    bad = [w for w, ok, _ in P.table_checks(rec, src, look, cfg, old) if not ok]
    return "STOP" if bad else "table ready"


JUDGED = P.load(os.path.join(P.ROOT, "docs/research/runs/s1b/r0_search/judged_results/build",
                             "s1b-r0s-sources.json"))["tables"]
OTHER = {k: dict(v, sha256="0" * 64) for k, v in JUDGED.items()}
CASES = [
    ("sound", {}, JUDGED),
    ("sound, but built with other bucket tables of the same sizes", {}, OTHER),
    ("lanes 1 to 15 of every start all zero (the look reads lane 0)", {"bad_lanes": True}, JUDGED),
    ("one part of the build (256 starts) with the seats swapped",
     {"bad_starts": range(5120, 5120 + PART)}, JUDGED),
    ("two parts with the seats swapped", {"bad_starts": range(5120, 5120 + 2 * PART)}, JUDGED),
    ("every start with the seats swapped", {"bad_starts": range(STARTS)}, JUDGED),
]
if __name__ == "__main__":
    print("| Table | median | share above 0 | prepare.py table says |\n| --- | --- | --- | --- |")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "x.leaf")
        for name, how, tables in CASES:
            write(path, **how)
            look = B.values(path)
            print(f"| {name} | {look['median']:+.2f} | {look['share_above_0']:.3f} | "
                  f"{verdict(look, tables)} |", flush=True)

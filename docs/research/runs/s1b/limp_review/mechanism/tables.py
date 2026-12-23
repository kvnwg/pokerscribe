"""The mechanism review's tuning-table runs (PREREG.md, I9 and I10): every hand tagged with its
whole preflop sequence, so each limp line can be counted and compared.

    python tables.py count VARIANT NAME --hands N --seed S --out FILE.json
    python tables.py paired OTHER BASE --hands N --seed S --out FILE.json [--jobs 4]

`count` plays VARIANT (a compare.py variant: `blueprint:FILE`, or `{}` for B0) at each of the
seven tuning tables, table i of TUNING_TABLES on seed S + i, N hands a table (no pairing, no
replays), and saves each hand's table, the agent's position, its result and the preflop
sequence. `paired` is limp_tables.py's paired duplicate comparison (replayed 6 times), with the
base variant's preflop sequence added to each hand's tag.

The preflop sequence is written as lbr6's `--row-detail` writes it (`lines::preflop_moves`):
`POS:ACT` joined by `/`, ACT `f`, `x`, `c` or `r` and the amount raised to in big blinds. The
held-out tables are refused.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import simulate as sim  # noqa: E402

LIMP_TABLES = os.path.join(ROOT, "docs", "research", "runs", "phase8b", "s1a", "limp_alternatives",
                           "limp_tables.py")


def preflop(rec) -> str:
    """The hand's moves before the flop (module notes), from simulate's record."""
    seats = len(rec["seats"])
    names = sim.POSITIONS if seats == 6 else sim.position_names(seats)
    button = (rec["me"] - names.index(rec["pos"])) % seats
    out = []
    for kind, idx in rec["events"]:
        if kind == "card":
            break
        if kind == "bot":
            snap = rec["bot_decisions"][idx]
            if snap["board"]:
                break
            seat, (act, amount) = snap["i"], snap["action"]
            to = amount / sim.BB
        else:
            sp = rec["spots"][idx]
            if sp["street"] != "preflop":
                break
            seat, act, to = rec["me"], sp["move"], sp.get("to_bb", 0.0)
        pos = names[(seat - button) % seats]
        if act == "fold":
            code = "f"
        elif act == "check":
            code = "x"
        elif act == "call":
            code = "c"
        else:
            code = f"r{round(to, 2):g}"
        out.append(f"{pos}:{code}")
    return "/".join(out)


def count(a) -> dict:
    variant = sim.parse_variant(a.variant)
    result = {"args": vars(a), "tables": {}}
    for table in sim.TUNING_TABLES:
        seed = a.seed + sim.TUNING_TABLES.index(table)
        stats = {"hands": [], "by_pos": defaultdict(list), "by_street": defaultdict(list), "all_in": [],
                 "preflop_first": defaultdict(int), "advice": defaultdict(int), "problems": defaultdict(int),
                 "examples": [], "profiles": None, "variant": variant}
        rows = []
        t0 = time.time()
        for k in range(a.hands):
            styles, names = sim.seating(table, seed, k, 6)
            sim.play_hand(styles, button=k % 6, seed=seed * 100003 + k, budget_ms=25, depth_bb=100.0,
                          stats=stats, names=names, number=k + 1, keyed=True)
            rec = stats["last"]
            rows.append([rec["pos"], round(rec["net"], 4), preflop(rec)])
        result["tables"][table] = {"seed": seed, "hands": a.hands, "seconds": round(time.time() - t0, 1),
                                   "rows": rows}
        print(f"{a.name} {table}: {a.hands} hands, {time.time() - t0:.0f}s", flush=True)
    result["name"] = a.name
    return result


def paired(a) -> None:
    spec = importlib.util.spec_from_file_location("limp_tables", LIMP_TABLES)
    lt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lt)
    inner = lt.tag

    def tag(rec):
        t = inner(rec)
        t["preflop"] = preflop(rec)
        return t

    lt.tag = tag
    sys.argv = [LIMP_TABLES, a.other, a.base, "--hands", str(a.hands), "--seed", str(a.seed), "--jobs",
                str(a.jobs), "--out", a.out]
    lt.main()


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    c = sub.add_parser("count")
    c.add_argument("variant")
    c.add_argument("name")
    c.add_argument("--hands", type=int, required=True)
    c.add_argument("--seed", type=int, required=True)
    c.add_argument("--out", required=True)
    p = sub.add_parser("paired")
    p.add_argument("other")
    p.add_argument("base")
    p.add_argument("--hands", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.mode == "count":
        r = count(a)
        with open(a.out, "w") as f:
            json.dump(r, f)
    else:
        paired(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())

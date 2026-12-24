"""Why an agent wins or loses in class A (LIMP_ALTERNATIVES.md, section 3): the agent's first
move in the hands where a bot limped before it, for BASE and OTHER on the same deals.

    python first_moves.py OTHER BASE --table stations --hands 20004 --seed 1301702 [--jobs 4] [--no-own-limp]

The same deals as limp_tables.py's run with that table and seed (pass E1's seed for the table:
1,301,701 plus its place in TUNING_TABLES), without replays: a description of the play, not a
measurement (the measurement is E1's). For each agent: the first move's share (fold, call: an
over-limp or the big blind's check, raise: by the size it raises to) and the mean raw result in
bb a hand of each, over class-A hands; and the table of first moves, BASE's against OTHER's.
`--no-own-limp`: OTHER plays with limp_tables.py's switch of that name (never calls the big blind
before a raise from outside the blinds).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import limp_tables  # noqa: E402  (wraps simulate.play_hand to tag each hand)

sim = limp_tables.sim
compare = limp_tables.compare
_tagged = sim.play_hand


def play_hand(*args, **kwargs):
    net = _tagged(*args, **kwargs)
    if kwargs.get("split_at") is None:
        stats = args[5] if len(args) > 5 else kwargs["stats"]
        rec = stats["last"]
        first = next((sp for sp in rec["spots"] if sp["street"] == "preflop"), None)
        move = None
        if first is not None:
            move = first["move"]
            if move == "raise":
                to = first["to_bb"]
                move = "raise to " + ("< 5" if to < 5 else "5 to 8" if to < 8 else "8 to 12" if to < 12 else "12+")
        stats.setdefault("first_moves", []).append(
            {"key": rec["key"], "move": move, "net": rec["net"], "tag": stats["limp_tags"][-1]})
    return net


sim.play_hand = play_hand


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("other")
    ap.add_argument("base")
    ap.add_argument("--table", required=True)
    ap.add_argument("--hands", type=int, default=20004)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--json")
    ap.add_argument("--no-own-limp", action="store_true")
    a = ap.parse_args()
    if a.table not in sim.TUNING_TABLES:
        sys.exit("only the training tables")
    other, base = sim.parse_variant(a.other), sim.parse_variant(a.base)
    if a.no_own_limp:
        limp_tables.NO_LIMP_NAME = sim.agent_name(other)
        if limp_tables.NO_LIMP_NAME is None or limp_tables.NO_LIMP_NAME == sim.agent_name(base):
            sys.exit("--no-own-limp needs OTHER to be a strategy file apart from BASE's")
    sa, sb, diffs, replayed, extra = compare.run_paired(base, other, a.hands, a.table, a.seed, 100.0, "even", False,
                                                        "duplicate", False, False, a.jobs, 1, False, False, False,
                                                        False, 6, shared_cards=True)
    b = {r["key"]: r for r in sa["first_moves"]}
    o = dict(b)
    o.update({r["key"]: r for r in sb.get("first_moves", [])})
    keys = [k for k, r in b.items() if r["tag"]["limpers"] >= 1]
    out = {"table": a.table, "seed": a.seed, "hands": a.hands, "class_a": len(keys), "agents": {}}
    for name, recs in (("base", b), ("other", o)):
        moves = Counter(recs[k]["move"] for k in keys)
        nets = defaultdict(float)
        for k in keys:
            nets[recs[k]["move"]] += recs[k]["net"]
        out["agents"][name] = {m: {"share": c / len(keys), "mean_bb": nets[m] / c} for m, c in moves.most_common()}
        total = sum(recs[k]["net"] for k in keys) / len(keys)
        print(f"{name} ({a.base if name == 'base' else a.other}): class A {len(keys)} hands, mean {total:+.2f} bb a hand")
        for m, c in moves.most_common():
            print(f"    {str(m):16s} {100 * c / len(keys):5.1f}%   mean {nets[m] / c:+7.2f} bb")
    pairs = Counter((b[k]["move"], o[k]["move"]) for k in keys)
    gap = defaultdict(float)
    for k in keys:
        gap[(b[k]["move"], o[k]["move"])] += o[k]["net"] - b[k]["net"]
    out["pairs"] = [[str(x), str(y), c, gap[(x, y)] / c, 100 * gap[(x, y)] / a.hands]
                    for (x, y), c in pairs.most_common()]
    print("base's first move -> other's (class A), the most common: hands, other minus base in bb a hand, "
          "and in bb/100 over all hands (raw, no replays: noisy)")
    for (x, y), c in pairs.most_common(12):
        print(f"    {str(x):16s} -> {str(y):16s} {c:6d}  {gap[(x, y)] / c:+7.2f}  {100 * gap[(x, y)] / a.hands:+7.2f}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

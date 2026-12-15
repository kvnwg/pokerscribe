"""Keep what the free check's readings need from a `tools/compare.py --save` file (items (i) and
(v), PLAN.md section 8): its arguments and, for each table, each deck's sum of the "replayed 6
times" luck-adjusted differences (other minus base, in big blinds; the deck is compare.py's unit
for standard errors, six hands a deck), with the counts (the strategies' decisions, those the
engine could not replay and those with the hand over, in all and by strategy), the first
decisions the engine could not replay, the problems on each side, the off-tree counts by
strategy and street, and the time. `../../../p_lab/reduce_tables.py` plus the counts.

    python3 reduce.py SAVED.json OUT.json
"""
import json
import math
import sys
from collections import defaultdict


def reduce(saved: dict) -> dict:
    out = {"args": saved["args"], "tables": {}}
    for table, t in saved["tables"].items():
        values, decks = t["resampled"], t["decks"]
        if len(values) != len(decks) or any(math.isnan(v) for v in values):
            raise SystemExit(f"{table}: {len(values)} values, {len(decks)} decks, or a NaN")
        sums, sizes = defaultdict(float), defaultdict(int)
        for v, d in zip(values, decks):
            sums[d] += v
            sizes[d] += 1
        order = sorted(sums)
        out["tables"][table] = {
            "hands": len(values),
            "hands_per_deck": sorted(set(sizes.values())),
            "decks": order,
            "deck_sums": [round(sums[d], 6) for d in order],
            "replayed": t["replayed"],
            "seconds": t["seconds"],
            "agent": t["agent"],
            "agent_by_name": t["agent_by_name"],
            "agent_examples": t["agent_examples"],
            "hand_over": len(t["hand_over"]),
            "problems": t["problems"],
            "other_problems": t["other_problems"],
            "off_tree": t["off_tree"],
        }
    return out


def main(src: str, dst: str) -> None:
    with open(src) as f:
        saved = json.load(f)
    with open(dst, "w") as f:
        json.dump(reduce(saved), f)


if __name__ == "__main__":
    main(*sys.argv[1:])

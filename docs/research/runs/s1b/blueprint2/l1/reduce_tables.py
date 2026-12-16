"""Keep what L1 needs from a `tools/compare.py --save` file (copied from
`../../p_lab/reduce_tables.py`; only this docstring differs): its arguments and, for each table,
each deck's sum of the "replayed 6 times" luck-adjusted differences (in big blinds; the deck is
compare.py's unit for standard errors, six hands a deck), with the hands that differed and the
time taken. `summarize.py` rebuilds compare.py's figure and SE from the sums.

    python reduce_tables.py SAVED.json OUT.json
"""
import json
import math
import sys
from collections import defaultdict


def main(src: str, dst: str) -> None:
    saved = json.load(open(src))
    out = {"args": saved["args"], "tables": {}}
    for table, t in saved["tables"].items():
        values, decks = t["resampled"], t["decks"]
        if len(values) != len(decks) or any(math.isnan(v) for v in values):
            raise SystemExit(f"{src}: {table}: {len(values)} values, {len(decks)} decks, or a NaN")
        sums, sizes = defaultdict(float), defaultdict(int)
        for v, d in zip(values, decks):
            sums[d] += v
            sizes[d] += 1
        order = sorted(sums)
        out["tables"][table] = {
            "hands": len(values),
            "hands_per_deck": sorted(set(sizes.values())),
            "replayed": t["replayed"],
            "seconds": t["seconds"],
            "deck_sums": [round(sums[d], 6) for d in order],
        }
    json.dump(out, open(dst, "w"))


if __name__ == "__main__":
    main(*sys.argv[1:])

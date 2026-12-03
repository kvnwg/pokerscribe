"""Tables of the range floors' lab count (lab.json, `search table-ranges`)."""
import json
import statistics as st
import sys
from pathlib import Path

d = json.loads((Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("lab.json")).read_text())
SETS = ["none", "0.005", "0.02", "0.05"]
STREETS = ["flop", "turn", "river"]

print("The real hand, no floor: looks, at weight 0, out of the solve; mean weight below, none -> 0.02")
for b in d["bots"]:
    for kind in ["bot_seat", "blueprint_seats"]:
        v = b["seats"][kind]
        cells = []
        for s in STREETS:
            n, f = v[s]["none"], v[s]["0.02"]
            cells.append(f"{s} {n['looks']} {100 * n['zero']:.1f}% {100 * n['out_of_solve']:.1f}% "
                         f"{n['mean_weight_below']:.3f}->{f['mean_weight_below']:.3f}")
        print(f"{b['bot']:9s} {kind:15s} " + " | ".join(cells))

print("\nTiming solves, pots of two, distinct spots (the same deal recurs across bots)")
for street in ["turn", "river"]:
    spots = {}
    for b in d["bots"]:
        for r in b["timings"][street]:
            n = r["none"]
            spots.setdefault((r["hand"], n["opponent_combos"], n["searcher_combos"]), r)
    rows = list(spots.values())
    print(f"{street}: {len(rows)} spots")
    for k in SETS:
        ms = [r[k]["ms"] for r in rows]
        combos = st.median([r[k]["opponent_combos"] for r in rows])
        print(f"  {k:6s} ms median {st.median(ms):7.0f} max {max(ms):7.0f} total {sum(ms):8.0f}, "
              f"opponent combos median {combos}")
    for k in SETS[1:]:
        ratio = [r[k]["ms"] / max(r["none"]["ms"], 0.5) for r in rows]
        total = sum(r[k]["ms"] for r in rows) / sum(r["none"]["ms"] for r in rows)
        print(f"  {k} over none: median {st.median(ratio):.2f} (from {min(ratio):.2f} to "
              f"{max(ratio):.2f}), total time {total:.2f}")

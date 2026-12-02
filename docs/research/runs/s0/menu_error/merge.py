"""The menu error's two processes merged (menu_error.md, "The runs"), and the figures the
write-up quotes that `bank menu --summary` doesn't print.

    python merge.py FIRST.jsonl SECOND.jsonl OUT.jsonl

FIRST ran on one thread, SECOND on three; a spot in both is kept from FIRST. Prints the spots
by kind, their solve times (seconds and core-seconds), the core-hours of 100 spots a kind at
those times, and the menu error weighted by how often the blueprint meets each kind: per 100
of its hands, the harvest's on-tree decisions with a reference (one in 20 kept, harvest.log)
times 20 over its 1,000,000 hands.
"""
import collections
import json
import sys

first_path, second_path, out_path = sys.argv[1:4]
first, rows = set(), {}
for path in (first_path, second_path):
    for line in open(path):
        v = json.loads(line)
        if path == first_path:
            first.add(v["id"])
        rows.setdefault(v["id"], (line, v))
with open(out_path, "w") as f:
    f.writelines(line for line, _ in rows.values())
rows = [v for _, v in rows.values()]
kind = lambda v: ("r" if v["street"] == "river" else "t") + str(v["players"])
print("spots", len(rows), dict(collections.Counter(kind(v) for v in rows)))
# On-tree decisions with a reference kept by the harvest (harvest.log), by kind, over 1M hands.
KEPT = {"t2": 1690, "r2": 827, "r3": 58}
per100 = {k: 20 * n / 1_000_000 * 100 for k, n in KEPT.items()}
total_bb, total_hours = 0.0, 0.0
for k in ("t2", "r2", "r3"):
    g = [v for v in rows if kind(v) == k]
    wall = sorted(v["seconds"] for v in g)
    core = [v["seconds"] * (1 if v["id"] in first else 3) for v in g]
    gap_bb = sum(v["gap_bb"] for v in g) / len(g)
    hours = 100 * sum(core) / len(core) / 3600
    total_bb += per100[k] * gap_bb
    total_hours += hours
    print(f"{k}: {len(g)} spots ({sum(v['id'] in first for v in g)} from the first process); "
          f"{wall[0]:.0f} to {wall[-1]:.0f} s, median {wall[len(wall) // 2]:.0f}; "
          f"core-seconds mean {sum(core) / len(core):.0f}; 100 spots {hours:.1f} core-hours; "
          f"{per100[k]:.3f} decisions a 100 hands x {gap_bb:.4f} bb = {per100[k] * gap_bb:.4f} bb/100")
print(f"together: {total_bb:.3f} bb/100; 300 spots, 100 a kind: {total_hours:.0f} core-hours")

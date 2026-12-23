"""Puts the lines of several JSON-lines files into one, each id once (the first), in order.

    python3 dedup.py OUT IN [IN ...]

Shards started from a run's earlier output share its spots; the merge keeps one of each.
"""
import json
import sys

out, ins = sys.argv[1], sys.argv[2:]
seen = set()
lines = []
for path in [out] + ins:
    try:
        f = open(path)
    except FileNotFoundError:
        continue
    for line in f:
        if not line.strip():
            continue
        i = json.loads(line)["id"]
        if i not in seen:
            seen.add(i)
            lines.append(line if line.endswith("\n") else line + "\n")
with open(out, "w") as f:
    f.writelines(lines)

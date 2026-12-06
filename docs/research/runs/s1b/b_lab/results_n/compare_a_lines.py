"""The arena shards' JSON lines (.out), container against the fourth cloud run: every field but
clock, memory, load and path ones. Prints the differing field names only, never a value."""
import json, sys, os
box, cloud = sys.argv[1], sys.argv[2]
def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, f"{p}.{k}" if p else k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from flat(v, f"{p}[{i}]")
    else: yield p, x
CLOCK = ("seconds", "resident", "timing", "command", "load", "hands_per_second")
def line(p): return dict(flat(json.loads(open(p).read().strip().splitlines()[-1])))
res = []
for i in range(20):
    n = f"a-{i:02d}"
    a, b = line(os.path.join(box, n + ".out")), line(os.path.join(cloud, f"s1b-b-{n}.out"))
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    res.append({"shard": n, "same_but_clock": all(any(c in k for c in CLOCK) for k in diff),
                "differing": diff, "fields": len(a)})
print(json.dumps({"compared": len(res), "same_but_clock": sum(r["same_but_clock"] for r in res),
                  "differing": sorted({k for r in res for k in r["differing"]})}))

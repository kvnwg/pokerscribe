import json, sys
name, tables, trees, threads = sys.argv[1:5]
line = next(l.strip().split(" ", 2) for l in open(trees) if l.split(" ", 1)[0] == name)
share, text = line[1], line[2]
spec = {"players": 6, "stack_bb": 100, "menu": text if text.startswith("six-") else "spec:" + text, "abstraction": tables,
        "training": {"seed": 1, "threads": int(threads), "compact_scale": 100.0, "regret_floor": -3100000.0, "dense": {}, "linear": [500, 20000]}}
if text == "six-mwi": spec["limp"] = "merged"
if share != "own": spec["share"] = share
print(json.dumps(spec))

import json, sys
name, tree, tables, trees, threads = sys.argv[1:6]
text = next(l.strip().split(" ", 1)[1] for l in open(trees) if l.split(" ", 1)[0] == tree)
spec = {"players": 6, "stack_bb": 100, "menu": text if text.startswith("six-") else "spec:" + text, "abstraction": tables,
        "training": {"seed": 1, "threads": int(threads), "compact_scale": 100.0, "regret_floor": -3100000.0, "dense": {}, "linear": [500, 20000]}}
if text == "six-mwi": spec["limp"] = "merged"
print(json.dumps(spec))

"""Writes the lab specs of S1a's measurements: six-lean, six players, 100bb, the k10 tables,
the cloud trainer's training settings (runs/phase8/trainer.json) on 4 threads, with the index
(index.json) and with Pluribus's memory layout (dense.json).

    python docs/research/runs/phase8b/s1a/specs.py TABLES N OUT_DIR
"""
import json
import os
import sys

tables, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
trainer = json.load(open(os.path.join(here, "..", "..", "phase8", "trainer.json")))
spec = trainer["spec"]
spec["abstraction"] = os.path.abspath(tables)
spec["training"]["threads"] = 4
os.makedirs(out, exist_ok=True)
json.dump(spec, open(os.path.join(out, "index.json"), "w"), indent=1)
spec["training"]["dense"] = {"first_snapshot": n // 4, "snapshot_every": n // 4}
json.dump(spec, open(os.path.join(out, "dense.json"), "w"), indent=1)
print(json.dumps(spec))

"""Write a run's current policy as a table of logits (log probabilities, 0 on illegal actions)
for flow.py --init, and print the run's position and temperature.

    python dump.py RUN_FOLDER OUT.npy
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visits import table  # noqa: E402

path, out = sys.argv[1], sys.argv[2]
man = json.load(open(os.path.join(path, "manifest.json")))
p, at = table(path, None)
z = np.where(p > 0, np.log(np.maximum(p, 1e-300)), 0.0)
np.save(out, z.ravel())
rows = [json.loads(l) for l in open(os.path.join(path, "metrics.jsonl")) if l.strip()]
win = [r for r in rows if r["kind"] == "window"][-1]
tau = win["alpha"] * win["adv_std"] * (26 if man["game"] == "leduc3" else 1)
print(json.dumps({"run": path, "at_A": round(at, 4), "tau_last_window": round(tau, 4)}))

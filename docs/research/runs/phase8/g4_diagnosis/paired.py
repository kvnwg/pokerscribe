"""The counterfactual against the agent as built, hand by hand: python paired.py R_DIR N_DIR."""
import json
import os
import sys

a = json.load(open(os.path.join(sys.argv[1], "run.json")))["resampled"]
b = json.load(open(os.path.join(sys.argv[2], "run.json")))["resampled"]
assert len(a) == len(b)
d = [y - x for x, y in zip(a, b)]
n = len(d)
m = sum(d) / n
se = (sum((x - m) ** 2 for x in d) / n) ** 0.5 / n ** 0.5
ma, mb = sum(a) / n, sum(b) / n
print(json.dumps({"hands": n, "as_built": round(100 * ma, 1), "no_all_in_reads": round(100 * mb, 1),
                  "gained": round(100 * m, 1), "se": round(100 * se, 1), "z": round(m / se, 2) if se else None,
                  "hands_changed": sum(1 for x in d if abs(x) > 1e-9)}))

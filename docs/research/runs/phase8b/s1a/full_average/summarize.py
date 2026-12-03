"""D's readings against declared.md's tolerances (conditions (b) and (c)), and what is reported.

Usage: python summarize.py RUN_DIR FREE_CHECK_DIR
RUN_DIR holds D's run (train.jsonl, mem.jsonl, dense/, eval/); FREE_CHECK_DIR the free check's
(its eval/ with br6-I.json, br6-A.json and lbr6-widet-I-1301909.csv, and train.jsonl). Prints a
JSON summary. The paired LBR6 difference is computed as the free check's summarize_free.py does:
per deal, A6 over hands, D minus I, its mean and standard error.
"""

import csv
import json
import math
import os
import sys

run, free = sys.argv[1], sys.argv[2]
Z = 2.5


def lines(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def rows(path):
    with open(path) as f:
        return {int(r["deal"]): r for r in csv.DictReader(f)}


def stat(values):
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    return {"bb_per_100": m, "se": sd / math.sqrt(n), "deals": n}


out = {}

# (b) BR6: D against I and against A, each SE the reading's own std_err.
br = {k: json.load(open(p))["value"] for k, p in (
    ("D", f"{run}/eval/br6-D.json"), ("I", f"{free}/eval/br6-I.json"),
    ("A", f"{free}/eval/br6-A.json"))}
out["br6"] = {k: {"bb_per_100": v["bb_per_100"], "se": v["std_err"]} for k, v in br.items()}
for base in ("I", "A"):
    d = br["D"]["bb_per_100"] - br[base]["bb_per_100"]
    bar = Z * math.hypot(br["D"]["std_err"], br[base]["std_err"])
    out["br6"][f"D minus {base}"] = {"difference": d, "bar": bar, "passes": abs(d) <= bar}
out["br6_passes"] = all(out["br6"][f"D minus {b}"]["passes"] for b in ("I", "A"))

# (b) LBR6-wide-T: paired by deal with I's rows.
dr = rows(f"{run}/eval/lbr6-widet-D-1301909.csv")
ir = rows(f"{free}/eval/lbr6-widet-I-1301909.csv")
assert sorted(dr) == sorted(ir), "the same deals"
per = {k: [float(r["a6"]) / int(r["hands"]) for _, r in sorted(rs.items())]
       for k, rs in (("D", dr), ("I", ir))}
assert all(int(dr[i]["hands"]) == int(ir[i]["hands"]) for i in dr), "the same hands a deal"
out["lbr6_widet"] = {k: stat(v) for k, v in per.items()}
pair = stat([x - y for x, y in zip(per["D"], per["I"])])
pair["z"] = pair["bb_per_100"] / pair["se"]
pair["passes"] = abs(pair["bb_per_100"]) <= Z * pair["se"]
out["lbr6_widet"]["D minus I"] = pair
out["condition_b_passes"] = out["br6_passes"] and pair["passes"]

# (c) Memory: D's resident at the end of training against the model's arrays plus I's base, plus
# 10%; the peaks beside I's.
GB = 1e9
size = json.load(open(f"{run}/size_k10.json"))
arrays = size["memory_gb"]["dense"]
tr = {l["run"]: l for l in lines(f"{run}/train.jsonl") if "run" in l}
ti = {l["run"]: l for l in lines(f"{free}/train.jsonl") if "run" in l}
d, i = tr["dense"], ti["index"]
base = (i["session"]["resident_bytes"] - i["session"]["table_bytes"]) / GB
limit = (arrays + base) * 1.10
mem = lines(f"{run}/mem.jsonl")
out["memory"] = {
    "model_arrays_gb": arrays,
    "i_base_gb": base,
    "limit_gb": limit,
    "d_resident_end_gb": d["session"]["resident_bytes"] / GB,
    "d_resident_share_of_model": (d["session"]["resident_bytes"] / GB - base) / arrays,
    "d_peak_with_export_gb": d["peak_resident_bytes"] / GB,
    "d_peak_in_training_gb": max(m["hwm_kib"] for m in mem) * 1024 / GB,
    "i_resident_end_gb": i["session"]["resident_bytes"] / GB,
    "i_peak_with_export_gb": i["peak_resident_bytes"] / GB,
    "passes": d["session"]["resident_bytes"] / GB <= limit,
}

# Reported, not judged: speed and the checkpoint.
a = ti.get("index_aa")
out["speed"] = {"D": d["session"]["iterations_per_second"],
                "I": i["session"]["iterations_per_second"],
                "A": a["session"]["iterations_per_second"] if a else None}
out["speed"]["D over I"] = out["speed"]["D"] / out["speed"]["I"]
out["checkpoint_gb"] = os.path.getsize(f"{run}/dense/checkpoint.ckpt") / GB
out["export_seconds"] = d.get("export_seconds")
out["train_seconds"] = d["session"]["seconds"]
print(json.dumps(out, indent=1))

#!/usr/bin/env python3
"""Looked at AFTER part 1: where the 14 spots' loss sits. The best answer with fold and call, and with all in beside them; the hand's values are known, so these are floors."""
import json, lzma, importlib.util
from collections import Counter
from pathlib import Path
S03 = Path(__file__).resolve().parent.parent / "s0_3"
spec = importlib.util.spec_from_file_location("remarks", S03 / "remarks.py"); remarks = importlib.util.module_from_spec(spec); spec.loader.exec_module(remarks)
rows = [json.loads(x) for x in open(S03 / "results-stage1.jsonl")]
want = {r["id"]: r for r in rows if r["attributes"]["status"] == "off" and remarks.only_all_in(r)}
weight, sizes, total = remarks.per_100(), Counter(r["attributes"]["stratum"] for r in rows if r["translation"]), Counter()
for s in map(json.loads, lzma.open(S03 / "parked" / "solved.jsonl.xz", "rt")):
    if s["id"] not in want: continue
    ref, r = s["reference"], want[s["id"]]
    a = ref["actions"]; raises = [i for i, x in enumerate(a) if x[0] == "r"]; few = [a.index("f"), a.index("c")]
    top = raises[-1:]                              # the largest raise of the menu: all in
    lost = lambda some: sum(h["p"] * (max(h["q"]) - max(h["q"][i] for i in some)) for h in ref["hands"])
    got = {"today": r["translation"]["rules"]["route-l"]["loss_bb"], "fold or call": lost(few), "and all in": lost(few + top), "and every raise": lost(few + raises)}
    share = sum(h["p"] for h in ref["hands"] if max(h["q"]) > max(h["q"][i] for i in few) + 1e-9) / sum(h["p"] for h in ref["hands"])
    one = weight[r["attributes"]["stratum"]] / sizes[r["attributes"]["stratum"]]
    for k, x in got.items(): total[k] += one * x
    print(f"{s['id']}: raises {[a[i] for i in raises]}; a raise is best with {share:.0%} of the hands; loss " + ", ".join(f"{k} {x:.2f}" for k, x in got.items()))
print("bb/100: " + ", ".join(f"{k} {x:.3f} ({1 - x / total['today']:.0%} less)" for k, x in total.items()))

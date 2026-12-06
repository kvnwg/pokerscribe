"""Kevin's list for every comparison of S1a's cheap limp handling (the manager's point 1, 3 Dec
2026): overall strength, hands with a limp, hands without, the weak simulated opponents (each
training table; the arena's bots), the exploiter (LBR6-wide-T; BR6 where it applies), training
noise, memory, CPU-hours and strength per dollar. A figure that this stage can't measure is
written as such, never left out.

    python report.py OUT_DIR --lab LAB_DIR > tables.md

OUT_DIR is run_stage1.sh's output folder (c/, d/, f/, rep/, e/; Stage 2's c2/ and b2/); LAB_DIR holds the trained
files and train.jsonl. Every figure is pooled over the training tables as the mean of the
tables, deck-clustered SEs (analyze.py), bb/100.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import analyze  # noqa: E402

TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
COST_LOW = 64 / 2.941  # core-hours a billion slots at k200 (six-lean's 64 core-hours, ROADMAP 13)
DOLLARS = 0.024  # a core-hour on the 128 GB machine
SLOTS_K200 = {"S": 2.941, "M": 7.332, "patch": 7.332 - 2.941}  # "S": S's tree, more iterations
M_K20 = 9.9 / 12  # billion slots of a whole M at k20, the full-scale stand-in for the lab's k5 patch (section 8)
LABELS = {"S": "S", "M": "M", "S2": "S'", "M2": "M'", "M5": "M5 to "}  # Stage 2's files (S', M', M5)

# Each comparison: its run (OUT_DIR-relative), the arena and LBR6 names (F; None where F
# doesn't read it), the training CPU of the files beyond the base, the memory and the
# full-scale cost of what it adds.
COMPARISONS = [
    {"name": "M45 against S64 (#153's equal compute)", "run": "c/M45.json", "twin": "c/M45_twin.json",
     "arena": None, "lbr": None, "files": ["M45"], "adds": "M"},
    {"name": "M64 against S64 (equal iterations)", "run": "c/M64.json", "twin": None,
     "arena": None, "lbr": None, "files": ["M64"], "adds": "M"},
    {"name": "M180 against S64 (P1: the patch with 4 times the compute)", "run": "c/M180.json",
     "twin": "c/M180_twin.json", "repeat": "rep/M180.json", "arena": "M180", "lbr": "M180", "files": ["M180"],
     "adds": "M"},
    {"name": "M180 against S180 (P2: equal iterations)", "run": "c/M180_S180.json", "twin": "c/M180_S180_twin.json",
     "arena": None, "lbr": None, "files": ["M180", "S180"], "adds": "M"},
    {"name": "S180 against S64 (the extra: more training of S's tree; descriptive)", "run": "x/S180_S64.json",
     "twin": "x/S180_S64_twin.json", "arena": "S180", "lbr": "S180", "files": ["S180"], "adds": "S"},
    {"name": "route:S64;M180;pre against S64", "run": "d/route_pre.json", "arena": None, "lbr": None,
     "files": ["M180"], "adds": "patch"},
    {"name": "route:S64;M180;post against S64", "run": "d/route_post.json", "repeat": "rep/route_post.json",
     "arena": None, "lbr": None,
     "files": ["M180"], "adds": "patch"},
    {"name": "route:S64;M180;one against S64", "run": "d/route_one.json", "arena": None, "lbr": None,
     "files": ["M180"], "adds": "patch"},
    {"name": "route:S64;M180;hupost against S64", "run": "d/route_hupost.json", "arena": None, "lbr": None,
     "files": ["M180"], "adds": "patch"},
    {"name": "route:S64;M180;all against S64 (= M180's class A)", "run": "c/M180.json", "repeat": "rep/M180.json",
     "router": True,
     "arena": "route_all", "lbr": "route_all", "files": ["M180"], "adds": "patch"},
    {"name": "S64?read=limp-hu against S64 (translation)", "run": "d/limp_hu.json", "repeat": "rep/limp_hu.json",
     "arena": "limp_hu", "lbr": "limp_hu", "files": [], "adds": None},
    # Stage 2(c): the second trainings (S', M'), on P2's deals (1,301,311)
    {"name": "S'180 against S64 (arm S's second training)", "run": "c2/S2_180_S64.json", "arena": "c2:S2_180",
     "lbr": "c2/lbr6_S2_180", "files": ["S'180"], "adds": "S", "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    {"name": "M'180 against S64 (arm M's second training)", "run": "c2/M2_180_S64.json", "arena": "c2:M2_180",
     "lbr": "c2/lbr6_M2_180", "files": ["M'180"], "adds": "M", "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    {"name": "M'180 against S'180 (P2': equal iterations, second training)", "run": "c2/M2_S2.json",
     "twin": "c2/M2_S2_twin.json", "arena": None, "lbr": None, "files": ["M'180", "S'180"], "adds": "M",
     "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    {"name": "S'180 against S'64 (X': more training of S's tree; descriptive)", "run": "c2/S2_180_S2_64.json",
     "twin": "c2/S2_180_S2_64_twin.json", "arena": None, "lbr": None, "files": ["S'180"], "adds": "S",
     "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    {"name": "M'180 against S'64 (P1')", "run": "c2/M2_180_S2_64.json", "arena": None, "lbr": None,
     "files": ["M'180"], "adds": "M", "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    {"name": "route:S'64;M'180;all against S'64 (= M'180's class A)", "run": "c2/M2_180_S2_64.json", "router": True,
     "arena": "c2:route_all2", "lbr": None, "files": ["M'180"], "adds": "patch", "noise": "Stage 2(c), paired by deal at 180M: S180 minus S'180 class A +1.38 ± 0.86, M180 minus M'180 +0.74 ± 0.85; P2' minus P2 +1.53 ± 1.11"},
    # Stage 2(b): the coarse (k5) patch, against S64 on P2's deals, repeated on 1,301,361
    {"name": "M5 against S64 (the k5 patch file)", "run": "b2/M5_S64.json", "repeat": "b2/M5_S64_rep.json",
     "arena": None, "lbr": None, "files": ["M5 to 180"], "adds": "patch_k5", "noise": "one training; not measured at k5"},
    {"name": "route:S64;M5;all against S64 (= M5's class A)", "run": "b2/M5_S64.json", "repeat": "b2/M5_S64_rep.json",
     "router": True, "arena": "b2:route_all_k5", "lbr": None, "files": ["M5 to 180"], "adds": "patch_k5",
     "noise": "one training; not measured at k5"},
]


def load(path):
    with open(path) as f:
        return json.load(f)


def fmt(x, nd=2):
    if x is None:
        return "not measured"
    return f"{x[0]:+.{nd}f} ± {x[1]:.{nd}f}"


def cpu_hours(lab):
    """CPU hours to each file, summed over its sessions (train.jsonl), plus the estimated CPU of
    sessions a container restart cut short (results/unlogged_training.json): {file: (hours, the
    estimated part)}."""
    rows = [json.loads(line) for line in open(os.path.join(lab, "train.jsonl"))]
    unlogged = load(os.path.join(HERE, "results", "unlogged_training.json"))
    out = {}
    for run in LABELS:
        total = est = 0.0
        extra = sorted(unlogged.get(run, []), key=lambda u: u["to"])
        for r in sorted((r for r in rows if r.get("run") == run and r.get("exit") == 0), key=lambda r: r["until"]):
            while extra and extra[0]["to"] <= r["until"]:
                est += extra.pop(0)["cpu_seconds_estimate"]
            total += r["cpu_seconds"]
            out[f"{LABELS[run]}{r['until'] // 1_000_000}"] = ((total + est) / 3600, est / 3600)
    return out


def lbr_rows(path):
    rep = load(path)
    rows = list(csv.DictReader(open(path[:-5] + ".csv")))
    return rep, rows


def lbr_figures(out, name):
    """LBR6-wide-T's win against `name` and De against S64, paired by deal (e2.py)."""
    import subprocess
    base = os.path.join(out, "f", "lbr6_S64")
    other = os.path.join(out, name) if "/" in name else os.path.join(out, "f", f"lbr6_{name}")
    if not os.path.exists(other + ".json"):
        return None
    e2 = os.path.join(HERE, "..", "limp_alternatives", "e2.py")
    tmp = other + ".e2.json"
    subprocess.run([sys.executable, e2, "--base", f"{base}.json:{base}.csv", "--other", f"{other}.json:{other}.csv",
                    "--json", tmp], check=True, capture_output=True)
    d = load(tmp)["agents"]
    a = d[os.path.basename(other)]

    def limps(path):  # LBR6's own limps: its preflop check-calls, as #153 counted them
        return load(path)["stats"]["by_size"].get("preflop check-call", {}).get("count", 0)

    return {"win": a["equity"], "a6": a["a6"], "de": a["delta_e"], "de_a6": a["delta_a6"],
            "flag": a["delta_e"][0] + 1.96 * a["delta_e"][1] > 20, "limps": limps(other + ".json"),
            "base_limps": limps(base + ".json")}


def arena_figure(out, name):
    if name is None:
        return None
    where, name = name.split(":") if ":" in name else ("f", name)  # Stage 2: "c2:S2_180", the same deals
    path, base = os.path.join(out, where, "arena.json"), os.path.join(out, "f", "arena.json")
    if not os.path.exists(path):
        return None
    d = load(path)["agents"]
    if name not in d:
        return None
    a, s = d[name]["result"], load(base)["agents"]["S64"]["result"]
    return [a["bb_per_100"] - s["bb_per_100"], math.sqrt(a["se"] ** 2 + s["se"] ** 2)]


def coverage(run, scope):
    """The share of all hands and of class A that a routing scope acts in."""
    keep = analyze.SCOPES[scope]
    n = tot = na = 0
    for row in run["tables"].values():
        tags = row["per_hand"]["tags"]
        tot += len(tags)
        na += sum(1 for t in tags if analyze.limps(t) >= 1)
        n += sum(1 for t in tags if keep(t))
    return f"{100 * n / tot:.1f}% of hands, {100 * n / na:.0f}% of A"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--lab", required=True)
    a = ap.parse_args()
    cpu = cpu_hours(a.lab)
    noise = os.path.join(a.out, "e", "G_M45.json")
    print("| Comparison | Overall (T) | Limped hands (A) | Unlimped (B) | Repeat (T) | Training tables, T by table "
          "| Arena vs S64 | LBR6-wide-T: De (A6); its limps | Training noise | Memory, k200 | CPU-hours (lab) | Per dollar "
          "| Coverage |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in COMPARISONS:
        path = os.path.join(a.out, c["run"])
        if not os.path.exists(path):
            print(f"| {c['name']} | not run yet | | | | | | | | | | | |")
            continue
        run = load(path)
        if c.get("router"):  # the router's total is the full file's class A; its class B is 0
            a_ = analyze.combine([run], [1.0], analyze.CLASSES["A"])
            t, aa, b = a_["pooled"], a_["pooled"], [0.0, 0.0]
            by_table = [a_[x] for x in TABLES if x in a_]
        else:
            t = analyze.combine([run], [1.0], analyze.CLASSES["T"])
            aa = analyze.combine([run], [1.0], analyze.CLASSES["A"])["pooled"]
            b = analyze.combine([run], [1.0], analyze.CLASSES["B"])["pooled"]
            by_table = [t[x] for x in TABLES if x in t]
            t = t["pooled"]
        rep = c.get("repeat")
        rep_fig = None
        if rep and os.path.exists(os.path.join(a.out, rep)):
            rr = load(os.path.join(a.out, rep))
            keep = analyze.CLASSES["A"] if c.get("router") else analyze.CLASSES["T"]
            rep_fig = analyze.combine([rr], [1.0], keep)["pooled"]
        tables = ", ".join(f"{x[0]:+.1f}" for x in by_table)
        arena = arena_figure(a.out, c.get("arena"))
        lbr = lbr_figures(a.out, c["lbr"]) if c.get("lbr") else None
        lbr_txt = (f"{fmt(lbr['de'], 1)} ({fmt(lbr['de_a6'], 1)}){' FLAG' if lbr['flag'] else ''}; "
                   f"{lbr['limps']} (S64 {lbr['base_limps']})" if lbr
                   else "not read (LBR6 read S64, S180, M180, the router `all`, `limp-hu`, S'64, S'180 and M'180; "
                   "it never reaches a spot a router changes)")
        noise_txt = c.get("noise") or ("first reading (E): G moved +2.86 ± 1.59, class A +3.16 ± 1.45 between two trainings"
                                       if os.path.exists(noise) else "not measured")
        adds = c["adds"]
        if adds is None:
            mem, per = "0 (a read rule)", "no training cost"
        else:
            if adds == "patch_k5":  # at full scale a k20 patch, trained as a whole M at k20
                mem, lo = "1.0 GB file (a k20 patch); trained as a whole M at k20: 9.9 GB", COST_LOW * M_K20
            else:
                slots = SLOTS_K200[adds]
                mem = f"{slots * 12:.1f} GB full average; {slots * 2:.1f} GB file" + (
                    " (patch; trained as a whole M: 88.0 GB)" if adds == "patch" else "")
                lo = COST_LOW * SLOTS_K200["M"]  # the patch is trained as a whole M
            per = (f"{t[0] / (lo * DOLLARS):+.2f} to {t[0] / (lo * 4.4 * DOLLARS):+.2f} bb/100 a dollar"
                   if adds != "S" else "not applicable: the same tree, more iterations (CPU-hours beside it)")
        hours = ", ".join(
            f"{f} {cpu[f][0]:.1f}" + (f" ({cpu[f][1]:.1f} of it estimated)" if cpu[f][1] else "")
            if f in cpu else f"{f} not trained yet" for f in c["files"]) or "0"
        scope = c["name"].split(";")[2].split()[0] if c["name"].startswith("route:") else None
        cover = coverage(run, scope) if scope else ("100% of hands" if not c.get("router") else "")
        if c.get("adds") is None:
            cover = coverage(run, "hupost") + " (where it can act)"
        print(f"| {c['name']} | {fmt(t)} | {fmt(aa)} | {fmt(b)} | {fmt(rep_fig)} | {tables} | "
              f"{fmt(arena, 1) if arena else 'not read at this stage'} | {lbr_txt} | {noise_txt} | {mem} | {hours} "
              f"| {per} | {cover} |")


if __name__ == "__main__":
    main()

"""Read ABR6's counted runs (tools/abr6/campaign.py) against the pre-registered rules
(docs/research/runs/s0/abr6/PREREG.md, sections 5 and 6):

    python -m tools.abr6.report --root OUT [--json results.json] [--md results.md]

The Leduc check: for each of the five strategies, the median over its 3 seeds of the ratio at the
final checkpoint; the check passes if every median is at least spec.LEDUC_PASS_RATIO. The lab
check: for each exploiter X, D_X = X(1M) - X(16M) in bb/100, paired by deal for ABR6 and LBR6
(the deal rows; the same evaluation seed on both files gives the same deals) and in quadrature
for BR6; X ranks the files as BR6 does when D_X has BR6's sign at spec.RANK_Z SEs or more.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import statistics
import sys
from typing import Dict, List, Optional, Tuple

from tools.abr6 import spec

FILES = ("1M", "16M")


def read_jsonl(path: str) -> List[dict]:
    with open(path) as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def checkpoints(run: str) -> List[dict]:
    return [r for r in read_jsonl(os.path.join(run, "metrics.jsonl")) if r["kind"] == "checkpoint"]


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- Leduc

def leduc_run(root: str, name: str, seed: int) -> Optional[dict]:
    run = os.path.join(root, f"leduc-{name}-{seed}")
    done = os.path.join(run, "done.json")
    if not os.path.exists(done):
        return None
    with open(done) as f:
        d = json.load(f)
    with open(os.path.join(run, "manifest.json")) as f:
        man = json.load(f)
    ref = man["target"]["reference"]
    cps = checkpoints(run)
    last = cps[-1]
    a, v, b = last["values"], ref["values"], ref["br_values"]
    out = {
        "strategy": name, "seed": seed, "ratio": last["ratio"], "greedy_ratio": last["greedy_ratio"],
        "t": last["t"], "hands": last["hands"], "cpu_hours": d["cpu_hours"],
        "values": a, "target_values": v, "br_values": b,
        "gain": sum(bp - vp for bp, vp in zip(b, v)),
        "learner_gain": sum(ap - vp for ap, vp in zip(a, v)),
        "shortfall": sum(bp - ap for bp, ap in zip(b, a)),
        "shortfall_by_seat": [bp - ap for bp, ap in zip(b, a)],
        "exploitability": ref["exploitability"],
        "curve": [(c["k"], c["t"], c["ratio"], c["greedy_ratio"]) for c in cps],
        "git": man.get("git"),
    }
    stop = os.path.join(run, "interrupted.json")
    if os.path.exists(stop):
        with open(stop) as f:
            out["interrupted"] = json.load(f)
    return out


def leduc(root: str, seeds=spec.LEDUC_SEEDS) -> dict:
    """The Leduc check's reading over the training seeds (the original check's by default; the
    fix's are spec.FIX_LEDUC_SEEDS)."""
    runs = {}
    verdicts = {}
    for name in spec.LEDUC_STRATEGIES:
        rs = [leduc_run(root, name, s) for s in seeds]
        runs[name] = [r for r in rs if r]
        if len(runs[name]) == len(seeds):
            med = statistics.median(r["ratio"] for r in runs[name])
            verdicts[name] = {"median_ratio": med, "pass": med >= spec.LEDUC_PASS_RATIO,
                              "median_greedy_ratio": statistics.median(
                                  r["greedy_ratio"] for r in runs[name])}
    reported = {}
    for name in spec.LEDUC_REPORTED:
        r = leduc_run(root, name, seeds[0])
        if r:
            reported[name] = r
    complete = len(verdicts) == len(spec.LEDUC_STRATEGIES)
    return {
        "runs": runs, "verdicts": verdicts, "reported": reported, "complete": complete,
        "pass": complete and all(v["pass"] for v in verdicts.values()),
        "threshold": spec.LEDUC_PASS_RATIO,
        "cpu_hours": sum(r["cpu_hours"] for rs in runs.values() for r in rs)
        + sum(r["cpu_hours"] for r in reported.values()),
    }


# ----------------------------------------------------------------------------- the lab

def deal_rows(path: str, column: str) -> Dict[int, float]:
    """bb/100 of each deal: the deal's chips over its hands (a big blind is 100 chips)."""
    out = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            out[int(r["deal"])] = float(r[column]) / float(r["hands"])
    return out


def mean_se(xs: List[float]) -> Tuple[float, float]:
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float("nan")
    return m, sd / math.sqrt(n)


def paired(csv1: str, csv16: str, column: str) -> dict:
    a, b = deal_rows(csv1, column), deal_rows(csv16, column)
    if set(a) != set(b):
        raise SystemExit(f"{csv1} and {csv16} don't hold the same deals")
    keys = sorted(a)
    m1, s1 = mean_se([a[k] for k in keys])
    m16, s16 = mean_se([b[k] for k in keys])
    d, sd = mean_se([a[k] - b[k] for k in keys])
    corr = None
    if len(keys) > 2:
        xa, xb = [a[k] for k in keys], [b[k] for k in keys]
        ma, mb = m1, m16
        cov = sum((x - ma) * (y - mb) for x, y in zip(xa, xb)) / (len(keys) - 1)
        va = sum((x - ma) ** 2 for x in xa) / (len(keys) - 1)
        vb = sum((y - mb) ** 2 for y in xb) / (len(keys) - 1)
        corr = cov / math.sqrt(va * vb) if va > 0 and vb > 0 else None
    return {"1M": [m1, s1], "16M": [m16, s16], "D": [d, sd], "deals": len(keys),
            "correlation": corr}


def verdict(d: float, se: float, ref_sign: Optional[int]) -> str:
    if se == 0 or math.isnan(se):
        z = math.copysign(math.inf, d) if d else 0.0
    else:
        z = d / se
    if abs(z) < spec.RANK_Z:
        return "does not separate"
    if ref_sign is None:
        return "separates (no reference)"
    return "ranks as BR6" if (z > 0) == (ref_sign > 0) else "reverses"


def br6(root: str) -> Optional[dict]:
    out = {}
    for f in FILES:
        p = os.path.join(root, f"br6-{f}.jsonl")
        if not os.path.exists(p):
            return None
        rows = read_jsonl(p)
        last = rows[-1]
        out[f] = {"bb_per_100": last["value"]["bb_per_100"], "se": last["value"]["std_err"],
                  "stage": last["stage"], "train_seconds": last["train_seconds"],
                  "value_seconds": last["value_seconds"],
                  "peak_resident_bytes": last["peak_resident_bytes"],
                  "info_sets": last["info_sets"]}
    d = out["1M"]["bb_per_100"] - out["16M"]["bb_per_100"]
    se = math.hypot(out["1M"]["se"], out["16M"]["se"])
    out["D"] = [d, se]
    out["z"] = d / se
    out["separates"] = abs(d / se) >= spec.RANK_Z
    return out


def table_run(root: str, grid: str, f: str) -> Optional[dict]:
    run = os.path.join(root, f"table-{grid}-{f}")
    done = os.path.join(run, "done.json")
    if not os.path.exists(done):
        return None
    with open(done) as fh:
        d = json.load(fh)
    cps = checkpoints(run)
    pol = os.path.join(run, f"policy-{cps[-1]['k']}.json")
    # A table checkpoint's "hands" are the hands scored for its training bb/100 since the
    # checkpoint before (the hands without an exploring decision); the run's hands are its updates
    # times the hands an update.
    return {"cpu_hours": d["cpu_hours"], "t": cps[-1]["t"],
            "hands": cps[-1]["updates"] * spec.TABLE.episodes,
            "decisions_per_cpu_second": cps[-1]["t"] / cps[-1]["cpu_s"],
            "curve": [(c["k"], c["t"], c.get("train_bb_per_100")) for c in cps],
            "policy": os.path.basename(pol), "policy_sha256": sha256(pol)}


def summary_json(path: str) -> Optional[dict]:
    if not os.path.exists(path):
        return None
    with open(path) as f:
        d = json.load(f)
    keep = ("deals", "hands", "seed", "actual", "all_in_equity", "a6", "a6_minus_all_in_equity",
            "by_seat", "illegal_abr6", "illegal_target", "illegal_lbr6", "illegal_opponents",
            "seconds", "threads", "hands_per_second", "hands_per_second_per_thread",
            "by_players_at_flop", "pick", "grid")
    return {k: d[k] for k in keep if k in d}


def lab(root: str) -> dict:
    ref = br6(root)
    ref_sign = None
    if ref and ref["separates"]:
        ref_sign = 1 if ref["D"][0] > 0 else -1
    exploiters = {}
    match_files = {}
    for g in spec.LAB_GRIDS:
        for pick in ("sample", "greedy"):
            key = f"ABR6-{g}" + ("" if pick == "sample" else " (greedy)")
            c = [os.path.join(root, f"eval-{g}-{f}-{pick}.csv") for f in FILES]
            if all(os.path.exists(p) for p in c):
                exploiters[key] = {"all_in_equity": paired(c[0], c[1], "all_in_equity"),
                                   "a6": paired(c[0], c[1], "a6"),
                                   "actual": paired(c[0], c[1], "actual")}
                match_files[key] = {f: summary_json(os.path.join(root, f"eval-{g}-{f}-{pick}.json"))
                                    for f in FILES}
    for s, label in (("fcpa6", "LBR6 fcpa6"), ("wide-t", "LBR6-wide-T")):
        c = [os.path.join(root, f"lbr6-{s}-{f}.csv") for f in FILES]
        if all(os.path.exists(p) for p in c):
            exploiters[label] = {"all_in_equity": paired(c[0], c[1], "all_in_equity"),
                                 "a6": paired(c[0], c[1], "a6"),
                                 "actual": paired(c[0], c[1], "actual")}
            match_files[label] = {f: summary_json(os.path.join(root, f"lbr6-{s}-{f}.json"))
                                  for f in FILES}
    for x in exploiters.values():
        d, se = x["all_in_equity"]["D"]
        x["z"] = d / se if se else math.nan
        x["verdict"] = verdict(d, se, ref_sign)
        x["verdict_a6"] = verdict(*x["a6"]["D"], ref_sign)
    training = {f"{g}-{f}": table_run(root, g, f) for g in spec.LAB_GRIDS for f in FILES}
    decides = exploiters.get("ABR6-wide-t")
    if ref is None or decides is None:
        status = "incomplete"
    elif ref_sign is None:
        status = "no reference (BR6 does not separate the files)"
    else:
        status = "pass" if decides["verdict"] == "ranks as BR6" else "fail"
    return {"br6": ref, "exploiters": exploiters, "matches": match_files, "training": training,
            "status": status, "rank_z": spec.RANK_Z}


# ----------------------------------------------------------------------------- output

def fmt(x: float, se: Optional[float] = None, d: int = 1) -> str:
    s = f"{x:+.{d}f}" if x < 0 else f"{x:.{d}f}"
    return s if se is None else f"{s} ± {se:.{d}f}"


def markdown(res: dict) -> str:
    out = []
    L = res["leduc"]
    out.append("## Leduc check\n")
    out.append("| Strategy | ratio by seed (final) | median | greedy median | pass |")
    out.append("| --- | --- | ---: | ---: | --- |")
    for name in spec.LEDUC_STRATEGIES:
        rs = L["runs"].get(name, [])
        v = L["verdicts"].get(name)
        by = ", ".join(f"{r['ratio']:.3f}" for r in rs)
        if v:
            out.append(f"| {name} | {by} | {v['median_ratio']:.3f} | "
                       f"{v['median_greedy_ratio']:.3f} | {'yes' if v['pass'] else 'no'} |")
        else:
            out.append(f"| {name} | {by} | | | incomplete |")
    for name, r in L["reported"].items():
        out.append(f"| {name} (reported) | {r['ratio']:.3f} | | {r['greedy_ratio']:.3f} | |")
    out.append(f"\nCheck: {'PASS' if L['pass'] else ('FAIL' if L['complete'] else 'incomplete')}"
               f" (threshold {L['threshold']}); CPU hours {L['cpu_hours']:.2f}.\n")
    out.append("| Run | gain of the exact BR (3 seats) | learner's gain | shortfall | CPU h |")
    out.append("| --- | ---: | ---: | ---: | ---: |")
    for rs in list(L["runs"].values()) + [[r] for r in L["reported"].values()]:
        for r in rs:
            out.append(f"| {r['strategy']} {r['seed']} | {r['gain']:.4f} | {r['learner_gain']:.4f}"
                       f" | {r['shortfall']:.4f} | {r['cpu_hours']:.3f} |")
    B = res["lab"]
    out.append("\n## Lab ranking check\n")
    if B["br6"]:
        b = B["br6"]
        out.append(f"BR6: 1M {fmt(b['1M']['bb_per_100'], b['1M']['se'])}, 16M "
                   f"{fmt(b['16M']['bb_per_100'], b['16M']['se'])}, D {fmt(*b['D'])} "
                   f"(z {b['z']:.1f}).\n")
    out.append("| Exploiter | 1M | 16M | D (paired) | z | verdict | A6 D | A6 verdict |")
    out.append("| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |")
    for k, x in B["exploiters"].items():
        e = x["all_in_equity"]
        out.append(f"| {k} | {fmt(*e['1M'])} | {fmt(*e['16M'])} | {fmt(*e['D'])} | {x['z']:.1f} | "
                   f"{x['verdict']} | {fmt(*x['a6']['D'])} | {x['verdict_a6']} |")
    out.append(f"\nLab check (ABR6-wide-t decides): {B['status']}.\n")
    out.append("| Training run | CPU h | decisions | training bb/100 by checkpoint |")
    out.append("| --- | ---: | ---: | --- |")
    for k, t in B["training"].items():
        if t:
            curve = ", ".join(f"{c[2]:.0f}" for c in t["curve"] if c[2] is not None)
            out.append(f"| {k} | {t['cpu_hours']:.2f} | {t['t']:,} | {curve} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--json", help="write the results here")
    ap.add_argument("--md", help="write the tables here")
    a = ap.parse_args(argv)
    res = {"leduc": leduc(a.root), "lab": lab(a.root)}
    md = markdown(res)
    print(md)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(res, f, indent=1)
            f.write("\n")
    if a.md:
        with open(a.md, "w") as f:
            f.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""N0's readings (docs/research/runs/n0/PREREG.md, sections 7 and 8), from the runs' files.

    python -m tools.n0.report screen --game kuhn2     # the screen's table and its ranking
    python -m tools.n0.report gate --game kuhn2       # the gate: median, flags, 2.8's rules
    python -m tools.n0.report check --game kuhn2      # the resume check: equal to the bit?
    python -m tools.n0.report diag --game kuhn2       # Addendum 5: the arms, findings, diagnosis
    python -m tools.n0.report gate-avg --game kuhn2   # Addendum 6: the gate on the linear average
    python -m tools.n0.report gate-a7 --game kuhn2    # Addendum 7's gate, read the same way

Markdown on stdout; --json for the numbers.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
from typing import Dict, List, Optional

from tools.n0 import flags
from tools.n0.average import KINDS
from tools.n0.queue import RESULTS, check_jobs
from tools.n0.spec import (ALL_CONFIGS, DIAG, DIAG_ORDER, GAMES, GATE_AVG_SCORED, GATE_SETS, ORDER,
                           diag_seeds, entropy_coef, screen_seeds)
from tools.n0.train import read_metrics

AQRE = os.path.join(os.path.dirname(RESULTS), "diagnosis")


def load(out: str) -> Optional[dict]:
    """A run's manifest, checkpoints and end, or None when it hasn't ended."""
    done_path = os.path.join(out, "done.json")
    if not os.path.exists(done_path):
        return None
    with open(done_path) as f:
        done = json.load(f)
    with open(os.path.join(out, "manifest.json")) as f:
        manifest = json.load(f)
    rows = read_metrics(out)
    ckpts = [r for r in rows if r["kind"] == "checkpoint"]
    windows = [r for r in rows if r["kind"] == "window"]
    return {"out": out, "done": done, "manifest": manifest, "checkpoints": ckpts, "windows": windows,
            "interrupted": os.path.exists(os.path.join(out, "interrupted.json"))}


def final(run: dict) -> float:
    return run["checkpoints"][-1]["exploitability"]


def geo_mean(xs: List[float]) -> float:
    if any(not math.isfinite(x) or x <= 0 for x in xs):
        return math.inf
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def screen(game: str, root: str = RESULTS) -> dict:
    spec = GAMES[game]
    rows = []
    for name in ORDER:
        runs = []
        for s in screen_seeds(game, name):
            runs.append(load(os.path.join(root, "screen", game, f"{name}-{s}")))
        if any(r is None for r in runs):
            rows.append({"config": name, "complete": False})
            continue
        fl = [flags.run_flags(r["checkpoints"], spec.target) for r in runs]
        flagged = (any(f["nan"] for f in fl) or any(f["collapses"] for f in fl)
                   or all(f["diverges"] for f in fl))
        rows.append({"config": name, "complete": True, "seeds": [r["manifest"]["seed"] for r in runs],
                     "final": [final(r) for r in runs], "geo_mean": geo_mean([final(r) for r in runs]),
                     "flags": fl, "flagged": flagged,
                     "cpu_hours": [r["done"]["cpu_hours"] for r in runs],
                     "status": [r["done"]["status"] for r in runs]})
    done = [r for r in rows if r["complete"]]
    ranked = sorted(done, key=lambda r: (r["flagged"], r["geo_mean"]))
    for i, r in enumerate(ranked):
        r["rank"] = i + 1
    return {"game": game, "target": spec.target, "rows": rows,
            "complete": len(done) == len(ORDER), "first": ranked[0]["config"] if ranked and len(done) == len(ORDER) else None}


def gate(game: str, config: Optional[str] = None, root: str = RESULTS) -> dict:
    spec = GAMES[game]
    folder = os.path.join(root, "gate", game)
    if config is None:
        names = sorted({d.split("-")[0] for d in os.listdir(folder)}) if os.path.isdir(folder) else []
        if len(names) != 1:
            return {"game": game, "complete": False, "error": f"gate configurations found: {names}"}
        config = names[0]
    runs = [load(os.path.join(folder, f"{config}-{s}")) for s in spec.gate_seeds]
    if any(r is None for r in runs):
        return {"game": game, "config": config, "complete": False}
    fl = [flags.run_flags(r["checkpoints"], spec.target) for r in runs]
    gf = flags.gate_flags(fl)
    length = max(r["done"]["length"] for r in runs)
    prog = [flags.progress(r["checkpoints"], r["manifest"]["checkpoint_every"], r["done"]["length"],
                           spec.target) for r in runs]
    finals = [final(r) for r in runs]
    med = statistics.median(finals)
    passed = med < spec.target and not any(gf.values())
    undertrained = sum(bool(p["undertrained"]) for p in prog)
    return {"game": game, "config": config, "complete": True, "target": spec.target,
            "seeds": list(spec.gate_seeds), "final": finals, "median": med, "flags": fl, "gate_flags": gf,
            "progress": prog, "length": length, "passed": passed,
            "extension_due": (med >= spec.target and undertrained >= 2),
            "cpu_hours": [r["done"]["cpu_hours"] for r in runs], "status": [r["done"]["status"] for r in runs],
            "commits": sorted({r["manifest"]["git"]["commit"] for r in runs if r["manifest"]["git"]["commit"]}),
            "interrupted": [r["interrupted"] for r in runs]}


def check(game: str, root: str = RESULTS) -> dict:
    j = check_jobs(game, root)[0]
    a = load(j["out"])
    b = load(os.path.join(root, "screen", game, os.path.basename(j["out"])))
    if a is None or b is None:
        return {"game": game, "complete": False}
    ca = [(c["t"], c["exploitability"], c["entropy_info_sets"]) for c in a["checkpoints"]]
    cb = [(c["t"], c["exploitability"], c["entropy_info_sets"]) for c in b["checkpoints"]]
    return {"game": game, "complete": True, "equal": ca == cb, "interrupted_run_resumed": b["interrupted"],
            "checkpoints": len(ca), "uninterrupted_final": ca[-1], "resumed_final": cb[-1]}


# ------------------------------------------------------------- Addendum 5: the diagnosis

def sig4(x: float) -> float:
    return float(f"{x:.4g}")


def tau_eff(run: dict, length: int) -> Optional[float]:
    """Section 5.6: alpha at the read length x the mean sigma over the updates of the last
    L / 16 decisions x M (sigma logged per update, averaged per window)."""
    spec = GAMES[run["manifest"]["game"]]
    cfg = ALL_CONFIGS[run["manifest"]["config"]["name"]]
    every = run["manifest"]["checkpoint_every"]
    ws = [w for w in run["windows"] if "adv_std" in w and w["t"] > length - every and w["t"] <= run["done"]["t"]]
    if not ws:
        return None
    n = sum(w["window_updates"] for w in ws)
    sigma = sum(w["adv_std"] * w["window_updates"] for w in ws) / n
    m = 2.0 * (spec.players - 1) if spec.game == "kuhn" else {2: 13.0, 3: 26.0}[spec.players]
    return entropy_coef(cfg, length, run["manifest"]["anchor"]) * sigma * m


def aqre_floor(game: str, tau: Optional[float], root: str = AQRE) -> Optional[dict]:
    """The AQRE point of Part A at tau (matched to 4 significant figures), or None."""
    path = os.path.join(root, f"aqre_{game}.json")
    if tau is None or not os.path.exists(path):
        return None
    with open(path) as f:
        pts = json.load(f)["points"]
    for p in pts:
        if sig4(p["tau"]) == sig4(tau):
            return p
    return None


def reaches(finals: List[float], fl: List[Dict[str, bool]], target: float) -> bool:
    """Section 5.6: both seeds under the target; no NaN, collapse or cycling in either;
    divergence in at most one."""
    return (all(math.isfinite(x) and x < target for x in finals)
            and not any(f["nan"] or f.get("collapses", False) or f["cycles"] for f in fl)
            and sum(f["diverges"] for f in fl) <= 1)


def series_flags(E: List[float]) -> Dict[str, bool]:
    return {"nan": flags.has_nan(E), "diverges": flags.diverges(E), "cycles": flags.cycles(E)}


def diag_arm(game: str, arm: str, root: str = RESULTS) -> dict:
    spec = GAMES[game]
    runs = [load(os.path.join(root, "diagnosis", game, f"{arm}-{s}")) for s in diag_seeds(game, arm)]
    if any(r is None for r in runs):
        return {"arm": arm, "complete": False}
    length = min(r["done"]["length"] for r in runs)
    fl = [flags.run_flags(r["checkpoints"], spec.target) for r in runs]
    prog = [flags.progress(r["checkpoints"], r["manifest"]["checkpoint_every"], r["done"]["length"], spec.target)
            for r in runs]
    finals = [final(r) for r in runs]
    out = {"arm": arm, "complete": True, "seeds": [r["manifest"]["seed"] for r in runs], "length": length,
           "final": finals, "geo_mean": geo_mean(finals), "flags": fl, "progress": prog,
           "status": [r["done"]["status"] for r in runs], "cpu_hours": [r["done"]["cpu_hours"] for r in runs],
           "interrupted": [r["interrupted"] for r in runs],
           "commits": sorted({r["manifest"]["git"]["commit"] for r in runs if r["manifest"]["git"]["commit"]})}
    out["reaches"] = reaches(finals, fl, spec.target)
    out["ranked_last"] = (any(f["nan"] or f["collapses"] for f in fl) or all(f["diverges"] for f in fl))
    out["undertrained"] = all(bool(p["undertrained"]) for p in prog)
    out["extension_due"] = (length == spec.length and out["geo_mean"] > spec.target and out["undertrained"])
    out["averages"] = {}
    for kind in KINDS:
        series = [[c.get(f"avg_{kind}") for c in r["checkpoints"][1:]] for r in runs]
        if any(x is None for s in series for x in s):
            continue
        af = [s[-1] for s in series]
        afl = [series_flags(s) for s in series]
        out["averages"][kind] = {"final": af, "geo_mean": geo_mean(af), "flags": afl,
                                 "reaches": reaches(af, afl, spec.target)}
    if DIAG[arm].magnet == "uniform":
        taus = [tau_eff(r, length) for r in runs]
        out["tau"] = sum(taus) / len(taus) if all(t is not None for t in taus) else None
        p = aqre_floor(game, out["tau"])
        out["floor"] = None if p is None else p["exploitability"]
    return out


def diagnose(game: str, root: str = RESULTS) -> dict:
    """Section 5.6's findings F1 to F3 and the diagnosis, the first rule that applies."""
    spec = GAMES[game]
    target = spec.target
    arms = {a: diag_arm(game, a, root) for a in DIAG_ORDER}
    done = {a: r for a, r in arms.items() if r["complete"]}
    res = {"game": game, "target": target, "arms": arms, "complete": len(done) == len(DIAG_ORDER)}
    if "D0" not in done:
        return res
    d0 = done["D0"]
    half = lambda x, y: x <= 0.5 * y  # noqa: E731
    B = d0.get("floor")
    f1 = None if B is None else ("above the target" if B >= target else
                                  "not the floor" if B <= target / 2 else "a material part")
    lin0 = d0["averages"].get("linear", {}).get("geo_mean", math.inf)
    f2 = {"averaging": half(lin0, d0["geo_mean"])}
    for a in ("D1", "D2"):
        if a in done:
            f2[a] = half(done[a]["geo_mean"], d0["geo_mean"])
    f3 = {a: half(done[a]["geo_mean"], d0["geo_mean"]) for a in ("D3", "D4") if a in done}
    ranked = sorted(done.values(), key=lambda r: (r["ranked_last"], r["geo_mean"]))
    for i, r in enumerate(ranked):
        r["rank"] = i + 1
    last = [a for a, r in done.items() if r["reaches"]]
    avg = [(a, k) for a, r in done.items() for k in KINDS if r["averages"].get(k, {}).get("reaches")]
    better = [a for a, r in done.items() if a != "D0" and (
        half(r["geo_mean"], d0["geo_mean"]) or half(r["averages"].get("linear", {}).get("geo_mean", math.inf),
                                                     d0["geo_mean"]))]
    if half(lin0, d0["geo_mean"]):
        better = ["D0 (linear average)"] + better
    under = [a for a, r in done.items() if r["undertrained"]]
    if last:
        cls = (1, f"(a), implementation failure, confirmed: {', '.join(last)} reach the target with the last iterate")
    elif avg:
        cls = (2, "(a): only averages reach the target: " + ", ".join(f"{a} {k}" for a, k in avg))
    elif better or under:
        cls = (3, "(a), undertrained or mistuned: " + ", ".join(
            [f"{a} at least 2 times better than D0" for a in better] + [f"{a} undertrained" for a in under]))
    else:
        cls = (4, "(a); the limit persisted across the five arms of this screen")
    res.update({"floor": B, "tau": d0.get("tau"), "F1": f1, "F2": f2, "F3": f3, "diagnosis": cls,
                "ranking": [r["arm"] for r in ranked]})
    return res


def diag_md(r: dict) -> str:
    t = r["target"]
    lines = [f"Diagnosis, {r['game']} (target {t}): " + ("complete" if r["complete"] else "incomplete"), "",
             "| Rank | Arm | Read at | Last iterate (seeds) | Geo. mean | Flags | Linear average | Uniform | "
             "Exponential | Reaches (last; averages) | tau, AQRE floor | CPU hours |",
             "| ---: | --- | ---: | --- | ---: | --- | --- | ---: | ---: | --- | --- | --- |"]
    for a in DIAG_ORDER:
        x = r["arms"][a]
        if not x["complete"]:
            lines.append(f"| | {a} | incomplete | | | | | | | | | |")
            continue
        fl = ", ".join(sorted({k for f in x["flags"] for k, v in f.items() if v})) or "none"
        if x["undertrained"]:
            fl += "; undertrained (both)"
        av = x["averages"]
        lin = av.get("linear")
        lin_s = f"{', '.join(fmt(v) for v in lin['final'])} ({fmt(lin['geo_mean'])})" if lin else ""
        reach_avg = ", ".join(k for k in KINDS if av.get(k, {}).get("reaches")) or "none"
        tf = "" if "tau" not in x else (f"{x['tau']:.4g}, " + (fmt(x["floor"]) if x.get("floor") is not None
                                                                  else "not computed")) if x["tau"] else ""
        lines.append(
            f"| {x.get('rank', '')} | {a} | {x['length']:,} | {', '.join(fmt(v) for v in x['final'])} | "
            f"{fmt(x['geo_mean'])} | {fl} | {lin_s} | {fmt(av['uniform']['geo_mean']) if 'uniform' in av else ''} | "
            f"{fmt(av['exp']['geo_mean']) if 'exp' in av else ''} | {'yes' if x['reaches'] else 'no'}; {reach_avg} | "
            f"{tf} | {', '.join(f'{h:.3f}' for h in x['cpu_hours'])} |")
    if "diagnosis" in r:
        lines += ["", f"F1 (bias): D0's tau {r['tau']:.4g} chips, AQRE floor "
                  f"{fmt(r['floor']) if r['floor'] is not None else 'not computed'}: {r['F1']}",
                  f"F2 (noise, at most half D0's last iterate): {r['F2']}",
                  f"F3 (moving magnet, at most half D0's last iterate): {r['F3']}",
                  f"Diagnosis, rule {r['diagnosis'][0]}: {r['diagnosis'][1]}",
                  "Extensions due: " + (", ".join(a for a in DIAG_ORDER if r['arms'][a].get('extension_due')) or "none")]
    return "\n".join(lines)


# ------------------------------------------- Addendum 6: the gate on the linear average

def scored_series(run: dict, kind: str = GATE_AVG_SCORED) -> List[dict]:
    """The scored average's checkpoint series (6.5): k >= 1, its exploitability and mean
    entropy in the fields the flags read. A missing value (no snapshot yet) reads as NaN."""
    out = []
    for c in run["checkpoints"][1:]:
        e, h = c.get(f"avg_{kind}"), c.get(f"avg_{kind}_entropy")
        out.append({"k": c["k"], "t": c["t"], "exploitability": math.nan if e is None else e,
                    "entropy_info_sets": math.nan if h is None else h})
    return out


def scored_flags(run: dict, target: float, kind: str = GATE_AVG_SCORED) -> Dict[str, bool]:
    """Section 7's per-run flags on the scored average's series (6.5). NaN: a NaN anywhere (the
    run ended on one, the network's exploitability, or the average's). Collapse: the
    average's entropy against H_0, the network's at t = 0."""
    s = scored_series(run, kind)
    E = [c["exploitability"] for c in s]
    H = [c["entropy_info_sets"] for c in s]
    c0 = run["checkpoints"][0]
    nan = (run["done"]["status"] == "nan" or flags.has_nan(E)
           or flags.has_nan([c["exploitability"] for c in run["checkpoints"]]))
    return {"nan": nan, "diverges": flags.diverges(E),
            "collapses": flags.collapses([c0["exploitability"]] + E, [c0["entropy_info_sets"]] + H, target),
            "cycles": flags.cycles(E)}


def gate_avg(game: str, root: str = RESULTS, which: str = "gate_avg") -> dict:
    """Addendum 6, 6.5 (which "gate_avg"), or Addendum 7's gate read the same way ("gate_a7"):
    the median of the 3 seeds' linear average at the read length, the flags on its series,
    2.8's rules, section 5's extension; the rest reported."""
    spec, g = GAMES[game], GATE_SETS[which][game]
    folder = os.path.join(root, which, game)
    runs = [load(os.path.join(folder, f"{g.arm}-{s}")) for s in g.seeds]
    if any(r is None for r in runs):
        return {"game": game, "arm": g.arm, "which": which, "complete": False,
                "ended": [r is not None for r in runs]}
    target = spec.target
    length = min(r["done"]["length"] for r in runs)
    series = [scored_series(r) for r in runs]
    finals = [s[-1]["exploitability"] for s in series]
    fl = [scored_flags(r, target) for r in runs]
    gf = flags.gate_flags(fl)
    prog = [flags.progress(s, r["manifest"]["checkpoint_every"], r["done"]["length"], target)
            for s, r in zip(series, runs)]
    med = statistics.median(finals)
    undertrained = sum(bool(p["undertrained"]) for p in prog)
    cpu = [r["done"]["cpu_hours"] for r in runs]
    out = {"game": game, "arm": g.arm, "which": which, "complete": True, "target": target, "seeds": list(g.seeds),
           "length": length, "read_length": g.length, "anchor": runs[0]["manifest"]["anchor"],
           "scored": f"avg_{GATE_AVG_SCORED}", "final": finals, "median": med, "flags": fl, "gate_flags": gf,
           "progress": prog, "passed": bool(med < target and not any(gf.values())),
           "extension_due": bool(med >= target and undertrained >= 2),
           "extension_fits": all(2.0 * h <= spec.cap_hours for h in cpu),
           "status": [r["done"]["status"] for r in runs], "cpu_hours": cpu,
           "interrupted": [r["interrupted"] for r in runs],
           "commits": sorted({r["manifest"]["git"]["commit"] for r in runs if r["manifest"]["git"]["commit"]})}
    out["last_iterate"] = {"final": [final(r) for r in runs],
                           "flags": [flags.run_flags(r["checkpoints"], target) for r in runs]}
    out["averages"] = {k: [r["checkpoints"][-1].get(f"avg_{k}") for r in runs] for k in KINDS}
    taus = [tau_eff(r, length) for r in runs]
    out["tau"] = sum(taus) / len(taus) if all(t is not None for t in taus) else None
    p = aqre_floor(game, out["tau"])
    out["floor"] = None if p is None else p["exploitability"]
    out["magnet"] = ALL_CONFIGS[g.arm].magnet
    return out


def gate_avg_md(r: dict) -> str:
    name = "Gate on the linear average" + (" (Addendum 7)" if r.get("which") == "gate_a7" else "")
    if not r.get("complete"):
        return f"{name}, {r['game']} ({r['arm']}): incomplete, runs ended {r.get('ended')}"
    lines = [f"{name}, {r['game']}, arm {r['arm']}, read at {r['length']:,} decisions "
             f"(R {r['read_length']:,}, A {r['anchor']:,}; target {r['target']})", "",
             "| Seed | Linear average | Flags (scored) | Undertrained | Stalled | Last iterate | Its flags (reported) | "
             "Uniform | Exponential | Status | CPU hours | Stopped and resumed |",
             "| --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |"]
    for i, s in enumerate(r["seeds"]):
        f = ", ".join(k for k, v in r["flags"][i].items() if v) or "none"
        lf = ", ".join(k for k, v in r["last_iterate"]["flags"][i].items() if v) or "none"
        p = r["progress"][i]
        av = r["averages"]
        lines.append(f"| {s} | {fmt(r['final'][i])} | {f} | {p['undertrained']} | {p['stalled']} | "
                     f"{fmt(r['last_iterate']['final'][i])} | {lf} | {fmt(av['uniform'][i])} | {fmt(av['exp'][i])} | "
                     f"{r['status'][i]} | {r['cpu_hours'][i]:.3f} | {r['interrupted'][i]} |")
    gf = ", ".join(k for k, v in r["gate_flags"].items() if v) or "none"
    tau = "not computed" if r["tau"] is None else f"{r['tau']:.4g} chips"
    floor = ("not its fixed point (moving magnet)" if r["magnet"] != "uniform" else
             fmt(r["floor"]) if r["floor"] is not None else "not computed")
    ext = ""
    if r["extension_due"]:
        ext = " (section 5's extension is due" + ("" if r["extension_fits"] else "; it does not fit the cap") + ")"
    lines += ["", f"Median {fmt(r['median'])} against {r['target']}; gate flags: {gf}. "
              f"**{'Pass' if r['passed'] else 'Fail'}**{ext}",
              f"tau at the read length {tau}; AQRE floor there: {floor}",
              f"Commits: {', '.join(r['commits'])}"]
    return "\n".join(lines)


def fmt(x: Optional[float]) -> str:
    if x is None:
        return "none"
    return "NaN" if not math.isfinite(x) else f"{x:.4g}"


def screen_md(r: dict) -> str:
    lines = [f"Screen, {r['game']} (target {r['target']}): " + ("complete" if r["complete"] else "incomplete"), "",
             "| Rank | Config | Seeds | Final exploitability | Geometric mean | Flags | CPU hours |",
             "| ---: | --- | --- | --- | ---: | --- | --- |"]
    for row in sorted([x for x in r["rows"] if x["complete"]], key=lambda x: x["rank"]):
        fl = ", ".join(sorted({k for f in row["flags"] for k, v in f.items() if v})) or "none"
        lines.append(f"| {row['rank']} | {row['config']} | {', '.join(map(str, row['seeds']))} | "
                     f"{', '.join(fmt(x) for x in row['final'])} | {fmt(row['geo_mean'])} | "
                     f"{fl}{' (ranked last)' if row['flagged'] else ''} | "
                     f"{', '.join(f'{h:.3f}' for h in row['cpu_hours'])} |")
    if r["first"]:
        lines += ["", f"First-ranked: **{r['first']}**"]
    return "\n".join(lines)


def gate_md(r: dict) -> str:
    if not r.get("complete"):
        return f"Gate, {r['game']}: incomplete {r.get('error', '')}"
    lines = [f"Gate, {r['game']}, configuration {r['config']}, length {r['length']:,} (target {r['target']})", "",
             "| Seed | Final exploitability | Status | Flags | Undertrained | Stalled | CPU hours | Stopped and resumed |",
             "| --- | ---: | --- | --- | --- | --- | ---: | --- |"]
    for i, s in enumerate(r["seeds"]):
        fl = ", ".join(k for k, v in r["flags"][i].items() if v) or "none"
        p = r["progress"][i]
        lines.append(f"| {s} | {fmt(r['final'][i])} | {r['status'][i]} | {fl} | {p['undertrained']} | "
                     f"{p['stalled']} | {r['cpu_hours'][i]:.3f} | {r['interrupted'][i]} |")
    gf = ", ".join(k for k, v in r["gate_flags"].items() if v) or "none"
    lines += ["", f"Median {fmt(r['median'])} against {r['target']}; gate flags: {gf}. "
              f"**{'Pass' if r['passed'] else 'Fail'}**" + (" (2.8's extension is due)" if r["extension_due"] else ""),
              f"Commits: {', '.join(r['commits'])}"]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("kind", choices=["screen", "gate", "check", "diag", "gate-avg", "gate-a7"])
    ap.add_argument("--game", required=True, choices=sorted(GAMES))
    ap.add_argument("--config")
    ap.add_argument("--root", default=RESULTS)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.kind == "screen":
        r = screen(a.game, a.root)
        text = screen_md(r)
    elif a.kind == "gate":
        r = gate(a.game, a.config, a.root)
        text = gate_md(r)
    elif a.kind == "diag":
        r = diagnose(a.game, a.root)
        text = diag_md(r)
    elif a.kind in ("gate-avg", "gate-a7"):
        r = gate_avg(a.game, a.root, a.kind.replace("-", "_"))
        text = gate_avg_md(r)
    else:
        r = check(a.game, a.root)
        text = json.dumps(r, indent=1)
    print(json.dumps(r, indent=1, default=str) if a.json else text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""N0's readings (docs/research/runs/n0/PREREG.md, sections 7 and 8), from the runs' files.

    python -m tools.n0.report screen --game kuhn2     # the screen's table and its ranking
    python -m tools.n0.report gate --game kuhn2       # the gate: median, flags, 2.8's rules
    python -m tools.n0.report check --game kuhn2      # the resume check: equal to the bit?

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
from tools.n0.queue import RESULTS, check_jobs
from tools.n0.spec import GAMES, ORDER, screen_seeds
from tools.n0.train import read_metrics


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


def fmt(x: float) -> str:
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
    ap.add_argument("kind", choices=["screen", "gate", "check"])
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
    else:
        r = check(a.game, a.root)
        text = json.dumps(r, indent=1)
    print(json.dumps(r, indent=1, default=str) if a.json else text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

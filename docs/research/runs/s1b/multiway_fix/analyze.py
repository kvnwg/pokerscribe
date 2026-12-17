"""The multiway fix's check, read once (PREREG.md, sections 5 to 7).

    python docs/research/runs/s1b/multiway_fix/analyze.py OUT [--json FILE]

OUT holds run.sh's files for the check: ARM-SEED.rows, ARM-SEED.report.json, ARM-SEED.line.json
and runs.jsonl. Every figure is agent 1's all-in-equity score (`main`), each deal's mean over its
hands, in bb/100; a paired difference is taken deal by deal on the same seed and pooled over the
three seeds (the deal is the unit). The bars are PREREG.md's, section 6, written before the runs.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "tools"))
from variance import Match, load_rows  # noqa: E402

SEEDS = (1303601, 1303602, 1303603)
PRIMARY = ("B", "S_fix", "S", "S_off")
SECONDARY = ("S_focus",)
CLASSES = ("0", "1_2", "3_9", "10_49", "50_plus")
COUNTS = (
    "decisions",
    "searched",
    "multiway",
    "unmet",
    "pruned",
    "past_leaf",
    "fallback",
    "unsolved",
    "work_capped",
    "clock_stopped",
    "solves",
)


def deal_scores(out: Path, arm: str, seed: int) -> np.ndarray:
    """Agent 1's score per deal (bb/100), checked against the arena's own figure."""
    header, rows = load_rows(out / f"{arm}-{seed}.rows")
    m = Match(header, rows, f"{arm}-{seed}")
    if m.agent != 1:
        raise ValueError(f"{arm}-{seed}: the rows are agent {m.agent}'s, not agent 1's")
    x = m.per_100(m.deal_mean(m.main))
    report = json.loads((out / f"{arm}-{seed}.report.json").read_text())
    one = [r for r in report["results"] if r["index"] == 1]
    if len(one) != 1:
        raise ValueError(f"{arm}-{seed}: agent 1 not in the report")
    if abs(float(x.mean()) - one[0]["bb_per_100"]) > 1e-6 * max(1.0, abs(one[0]["bb_per_100"])):
        raise ValueError(f"{arm}-{seed}: rows {x.mean()} against the report {one[0]['bb_per_100']}")
    return x


def stats(x: np.ndarray) -> dict:
    mean = float(x.mean())
    se = float(x.std(ddof=1) / math.sqrt(len(x)))
    return {"mean": mean, "se": se, "z": mean / se if se > 0 else float("nan"), "deals": len(x)}


def illegal(out: Path, arm: str, seed: int) -> int:
    report = json.loads((out / f"{arm}-{seed}.report.json").read_text())
    return sum(int(r["illegal_actions"]) for r in report["results"])


def seat_report(out: Path, arm: str, seed: int) -> dict | None:
    """The searcher's counts from the line's `other_seats` (None for B)."""
    line = json.loads((out / f"{arm}-{seed}.line.json").read_text())
    others = line.get("other_seats")
    if not others:
        return None
    entries = list(others.values()) if isinstance(others, dict) else list(others)
    if len(entries) != 1:
        raise ValueError(f"{arm}-{seed}: {len(entries)} other seats")
    e = entries[0]
    return e.get("report", e)


def wall(out: Path) -> dict[str, float]:
    seconds: dict[str, float] = {}
    for line in (out / "runs.jsonl").read_text().splitlines():
        d = json.loads(line)
        if "done" in d:
            seconds[d["run"]] = d["seconds"]
    return seconds


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument(
        "--seeds", help="other seeds, comma-separated (the smoke run's dry run of this script)"
    )
    a = ap.parse_args(argv)
    out = a.out
    global SEEDS
    if a.seeds:
        SEEDS = tuple(int(x) for x in a.seeds.split(","))

    arms = [x for x in PRIMARY + SECONDARY if all((out / f"{x}-{s}.rows").exists() for s in SEEDS)]
    missing = [x for x in PRIMARY if x not in arms]
    if missing:
        raise SystemExit(f"primary arms not done: {missing}")
    scores = {x: {s: deal_scores(out, x, s) for s in SEEDS} for x in arms}
    pooled = {x: np.concatenate([scores[x][s] for s in SEEDS]) for x in arms}

    def diff(a_: str, c: str) -> dict:
        d = stats(pooled[a_] - pooled[c])
        d["by_seed"] = {str(s): stats(scores[a_][s] - scores[c][s]) for s in SEEDS}
        return d

    result: dict = {"arms": {}, "differences": {}, "counts": {}, "wall_seconds": {}}
    for x in arms:
        result["arms"][x] = stats(pooled[x])
        result["arms"][x]["by_seed"] = {str(s): stats(scores[x][s]) for s in SEEDS}
    pairs = [("S", "B"), ("S_fix", "B"), ("S_fix", "S"), ("S_fix", "S_off"), ("S_off", "B")]
    if "S_focus" in arms:
        pairs += [("S_focus", "B"), ("S_focus", "S"), ("S_fix", "S_focus")]
    for a_, c in pairs:
        result["differences"][f"{a_} - {c}"] = diff(a_, c)

    illegal_actions = {f"{x}-{s}": illegal(out, x, s) for x in arms for s in SEEDS}
    for x in arms:
        if x == "B":
            continue
        total: dict[str, int] = {}
        for s in SEEDS:
            r = seat_report(out, x, s) or {}
            for k in COUNTS + tuple(f"multiway_rows_{c}" for c in CLASSES):
                if k in r:
                    total[k] = total.get(k, 0) + int(r[k])
        result["counts"][x] = total
    times = wall(out)
    result["wall_seconds"] = {f"{x}-{s}": times.get(f"{x}-{s}") for x in arms for s in SEEDS}
    result["illegal_actions"] = illegal_actions

    # The bars (PREREG.md, section 6).
    d = result["differences"]
    r0 = d["S - B"]["z"] <= -2
    f1 = d["S_fix - B"]["mean"] >= -10 and d["S_fix - B"]["z"] > -2
    f2 = d["S_fix - S"]["z"] >= 2
    f3 = d["S_fix - S_off"]["z"] > -2
    rows = result["counts"]["S_fix"]
    asked = sum(rows.get(f"multiway_rows_{c}", 0) for c in CLASSES)
    top = rows.get("multiway_rows_10_49", 0) + rows.get("multiway_rows_50_plus", 0)
    m1 = asked > 0 and 2 * top > asked
    legal = all(v == 0 for v in illegal_actions.values())
    bars = {"R0": r0, "F1": f1, "F2": f2 if r0 else None, "F3": f3, "M1": m1, "legality": legal}
    if r0:
        failed = [k for k in ("F1", "F2", "F3", "M1", "legality") if not bars[k]]
        verdict = "passes" if not failed else "fails: " + ", ".join(failed)
    else:
        failed = [k for k in ("F1", "F3", "M1", "legality") if not bars[k]]
        verdict = "uninformative about the fix's gain (R0 fails)" + (
            "; also fails: " + ", ".join(failed) if failed else ""
        )
    result["bars"] = bars
    result["m1"] = {"asked": asked, "top_classes": top}
    result["verdict"] = verdict

    text = json.dumps(result, indent=2)
    if a.json:
        a.json.write_text(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

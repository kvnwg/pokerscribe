"""The strength-versus-cost leaderboard (docs/research/leaderboard.csv; the roadmap of 2 Dec 2026,
section 2.7, S0-min item 6): one row per agent version, a column group per board.

    python tools/leaderboard.py                      # check the file and print it
    python tools/leaderboard.py --path other.csv     # another file

The boards (section 2.7): equilibrium strength (gated), exploitative strength (B0 head to
head and the held-out tables), robustness (an exploiter, gated), generalization, efficiency
(training compute, cost, decision time, memory), consistency (where the splits are). Each
figure is bb/100 for the version with its standard error, the opponents it was measured
against and the seeds. Every row cites its source (`source`: a file of the repository, with a
section after "#" when it is a document), and a row is never filled from memory.

tools/battery.py writes a row from the standard battery (write_row). Only the standard library.
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import os
import sys
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "docs", "research", "leaderboard.csv")

# The columns, in order, by board.
GROUPS = {
    "version": ["version", "agent", "format", "status", "date"],
    # Equilibrium strength (gated: the 2.5 SE gain, section 2.1): against the reference named
    "equilibrium": ["eq_reference", "eq_bb100", "eq_se", "eq_seeds"],
    # Exploitative strength: B0 head to head in the arena (duplicate deals)
    "b0": ["b0_set", "b0_bb100", "b0_se", "b0_deals", "b0_seeds"],
    # Exploitative strength: the held-out tables (the version minus B0 in the app's seat,
    # "replayed 6 times", tools/compare.py)
    "heldout": ["heldout_set", "heldout_bb100", "heldout_se", "heldout_hands", "heldout_seeds"],
    # Robustness (gated: the exploiter condition, section 2.2): what the exploiter wins against
    # the version (a lower bound on its exploitability)
    "robustness": ["exploiter", "exploiter_bb100", "exploiter_se", "exploiter_seeds"],
    # Generalization: unseen opponents (the out-of-distribution sets, S0-later)
    "generalization": ["ood_set", "ood_bb100", "ood_se"],
    # Efficiency: training and decision compute, dollars, memory
    "efficiency": ["train_iterations", "train_core_hours", "cost_usd", "decision_seconds", "memory_gb"],
    # Consistency: where the result splits by position, depth, table mix and players are
    "consistency": ["consistency_ref"],
    "source": ["source", "notes"],
}
COLUMNS = [c for group in GROUPS.values() for c in group]

NUMBERS = {"eq_bb100", "eq_se", "b0_bb100", "b0_se", "b0_deals", "heldout_bb100", "heldout_se",
           "heldout_hands", "exploiter_bb100", "exploiter_se", "ood_bb100", "ood_se",
           "train_iterations", "train_core_hours", "cost_usd", "decision_seconds", "memory_gb"}
STATUSES = ("baseline", "promoted", "rejected", "reported", "pending")
# Figure columns that come in pairs: a value needs its SE, and a SE its value.
PAIRS = [("eq_bb100", "eq_se"), ("b0_bb100", "b0_se"), ("heldout_bb100", "heldout_se"),
         ("exploiter_bb100", "exploiter_se"), ("ood_bb100", "ood_se")]
# What each pair was measured against: a figure needs it.
AGAINST = {"eq_bb100": "eq_reference", "b0_bb100": "b0_set", "heldout_bb100": "heldout_set",
           "exploiter_bb100": "exploiter", "ood_bb100": "ood_set"}


def read(path: str = PATH) -> List[Dict[str, str]]:
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path}: the columns are {reader.fieldnames}, not {COLUMNS}")
        return list(reader)


def source_problem(source: str, root: str = ROOT) -> Optional[str]:
    """None when `source` names files of the repository (several joined by " + "), each with an
    optional "#section" whose words appear in it as a heading or text."""
    if not source.strip():
        return "no source"
    for part in source.split(" + "):
        rel, _, section = part.strip().partition("#")
        path = os.path.normpath(os.path.join(root, rel))
        if os.path.isabs(rel) or os.path.relpath(path, root).startswith(os.pardir):
            return f"{rel} is outside the repository"
        if not os.path.isfile(path):
            return f"{rel} is not a file of the repository"
        if section:
            with open(path, encoding="utf-8") as f:
                if section.strip() not in f.read():
                    return f"{rel} has no {section.strip()!r}"
    return None


def problems(rows: List[Dict[str, str]], root: str = ROOT) -> List[str]:
    """What is wrong with the rows: a missing version or source, a version twice, a status not
    in STATUSES, a number that doesn't parse, a figure without its SE or its opponents."""
    out = []
    seen = set()
    for k, row in enumerate(rows, 2):  # line numbers, after the header
        v = row.get("version", "")
        where = f"line {k} ({v or 'no version'})"
        if not v:
            out.append(f"{where}: no version")
        if v in seen:
            out.append(f"{where}: the version is there twice")
        seen.add(v)
        if row.get("status") not in STATUSES:
            out.append(f"{where}: status {row.get('status')!r}, not one of {', '.join(STATUSES)}")
        for c in NUMBERS:
            x = row.get(c, "")
            if x:
                try:
                    if not math.isfinite(float(x)):
                        raise ValueError
                except ValueError:
                    out.append(f"{where}: {c} {x!r} is not a number")
        for a, b in PAIRS:
            if bool(row.get(a)) != bool(row.get(b)):
                out.append(f"{where}: {a} and {b} go together")
            if row.get(a) and not row.get(AGAINST[a]):
                out.append(f"{where}: {a} without {AGAINST[a]}")
        bad = source_problem(row.get("source", ""), root)
        if bad:
            out.append(f"{where}: {bad}")
    return out


def blank_row(**values) -> Dict[str, str]:
    unknown = set(values) - set(COLUMNS)
    if unknown:
        raise KeyError(f"not columns: {sorted(unknown)}")
    row = {c: "" for c in COLUMNS}
    for c, x in values.items():
        row[c] = "" if x is None else (f"{x:.4g}" if isinstance(x, float) else str(x))
    return row


def to_text(rows: List[Dict[str, str]]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def write_row(row: Dict[str, str], path: str = PATH) -> None:
    """Adds `row`, or replaces the row of the same version, keeping the others' order. A file
    not there yet is made with the header."""
    rows = read(path) if os.path.exists(path) else []
    for k, r in enumerate(rows):
        if r["version"] == row["version"]:
            rows[k] = row
            break
    else:
        rows.append(row)
    with open(path, "w", newline="") as f:
        f.write(to_text(rows))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--path", default=PATH)
    a = ap.parse_args(argv)
    rows = read(a.path)
    bad = problems(rows)
    for r in rows:
        figs = [f"{g} {r[g + '_bb100']} ± {r[g + '_se']}" for g in ("eq", "b0", "heldout", "exploiter")
                if r.get(g + "_bb100")]
        print(f"{r['version']:<14} {r['status']:<9} {'; '.join(figs) or '-'}")
    for p in bad:
        print("problem:", p)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

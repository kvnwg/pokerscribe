"""L3's κ (trade-off T3, `safety=kappa`; docs/research/runs/l3/DESIGN.md 5.4), calibrated on measured
commits.

In the measured form, every commit with a material node of the opponent's reports its D (the
extra exploitability X's solve adds, BR(X) - BR(reference), in big blinds a hand reaching the
round) and its largest p x |θ̂| (`p_size`); compare.py saves the ones actually measured (not where
the clock skipped X's solve) as each X stream's `commits`. κ for a street is the 0.95 quantile of D / p_size over
that street's commits, so κ's predicted D covers the measured one in 95% of them. The commits are
read from `compare.py --sessions --save` runs of a measured X (each stream's report names its
safety form; anything else is refused) at the training tables only, never a held-out table.

  python tools/l3_kappa.py RUN.json [RUN.json ...] [--quantile 0.95] \\
      [--l3 docs/research/runs/l3/l3.json --out l3_kappa.json]

--out writes a copy of the --l3 file with safety "kappa" and the calibrated κ, for the option's own
runs. The option stays off: it is adopted only after G3, G3f and G4 on it (Kevin's K4).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import simulate as sim  # noqa: E402

STREETS = ("flop", "turn", "river")


def check_table(table: str) -> None:
    """A table of the training set only (never HELD_OUT_TABLES)."""
    if table not in sim.TABLES:
        raise SystemExit(f"unknown table {table!r}")
    if table in sim.HELD_OUT_TABLES:
        raise SystemExit(f"{table} is a held-out table: never used here")


def commits_of(saved: dict) -> list:
    """Every restricted commit of a saved compare.py run: (street 1 to 3, D, p_size), from its X
    streams, each of which must have played the measured form."""
    out = []
    for table, result in saved["tables"].items():
        check_table(table)
        for stream in result.get("x_streams", []):
            config = stream.get("report", {}).get("config") or {}
            if config.get("safety") != "measured":
                raise SystemExit(f"{table}: a stream played safety={config.get('safety')!r}; "
                                 "κ is calibrated on measured commits only")
            out.extend(tuple(c) for c in stream.get("commits", []))
    return out


def quantile(values: list, q: float) -> float:
    """The q quantile by the inverted empirical distribution: the smallest value with at least a
    share q of the values at or below it."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def calibrate(commits: list, q: float = 0.95) -> dict:
    """κ by street from (street, D, p_size) commits: the q quantile of D / p_size, with each
    street's count and the share of its commits κ's D covers. None for a street without commits."""
    by_street = {s: [] for s in (1, 2, 3)}
    for street, d, p_size in commits:
        if p_size > 0 and math.isfinite(d):
            by_street[street].append(d / p_size)
    kappa, counts, covered = [], [], []
    for s in (1, 2, 3):
        ratios = by_street[s]
        counts.append(len(ratios))
        if not ratios:
            kappa.append(None)
            covered.append(None)
            continue
        k = quantile(ratios, q)
        kappa.append(k)
        covered.append(sum(r <= k for r in ratios) / len(ratios))
    return {"quantile": q, "kappa": kappa, "commits": counts, "covered": covered}


def kappa_file(l3: dict, kappa: list) -> dict:
    """A copy of an l3.json with safety "kappa" and κ by street (each above 0, else refused)."""
    for name, k in zip(STREETS, kappa):
        if k is None or not k > 0:
            raise SystemExit(f"κ on the {name} is {k}: the option needs every street's above 0")
    out = json.loads(json.dumps(l3))
    out["l3"]["safety"] = "kappa"
    out["l3"]["kappa"] = list(kappa)
    out.setdefault("notes", {})["kappa"] = (
        "Calibrated by tools/l3_kappa.py on measured commits (each street's quantile of D / p_size). "
        "The κ option is off by default and adopted only after G3, G3f and G4 on it (K4).")
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="compare.py --sessions --save files of a measured X")
    ap.add_argument("--quantile", type=float, default=0.95)
    ap.add_argument("--l3", help="the l3.json to copy for --out")
    ap.add_argument("--out", help="write the copy with safety kappa and the calibrated κ here")
    a = ap.parse_args(argv)
    if not 0 < a.quantile < 1:
        raise SystemExit("--quantile is in (0, 1)")
    if bool(a.l3) != bool(a.out):
        raise SystemExit("--l3 and --out go together")
    commits = []
    for path in a.runs:
        with open(path) as f:
            commits.extend(commits_of(json.load(f)))
    result = calibrate(commits, a.quantile)
    print(json.dumps(result))
    if a.out:
        with open(a.l3) as f:
            l3 = json.load(f)
        with open(a.out, "w") as f:
            json.dump(kappa_file(l3, result["kappa"]), f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    main()

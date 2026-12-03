"""Paired statistics over capture_diag runs (docs/research/CAPTURE_REQUIREMENTS.md, section 7).

    python tools/capture_stats.py --runs DIR [DIR ...] --pair TREATMENT,CONTROL [--pair ...]
                                  [--gate FULL,OPEN ...] [--resamples 10000] [--seed 1]
                                  [--level 0.95 ...] [--plan SESSIONS,DEALS ...] [--json FILE]

Each DIR is one capture_diag run (`--out DIR`): one session, a camera rig and its deals. A pair
compares two channels of every run on the very same pictures. The unit is the deal (a hand of a
layout): its pictures share cards, stacks and the reader's hand memory, so fields are summed per
deal. For each pair and each outcome (correct, incorrect, missing), the statistic is the paired
difference in the rate per truth field over all submitted pictures (a refused picture counts, as
an empty read):

    d = sum over deals of (count through TREATMENT - count through CONTROL) / sum of truth fields

The truth fields of a picture are those an empty read is scored on (tools/fieldscore.py
truth_keys): the same on every channel. Correct and missing count those fields; incorrect counts
every confident error, false positives included (a seat, card or acting seat read where there
is none), so a rate can't improve by reading things that aren't there.

Its uncertainty comes from the cluster bootstrap over sessions: sessions resampled with
replacement, each bringing all its deals (the deals' spread enters through the session totals).
Resampling deals again inside each session (`--two-stage`) counts that spread twice and widens the
interval by up to about 1.4 times when it dominates; it is kept for comparison only. The
bootstrap's spread is scaled by sqrt(S / (S - 1)) for S sessions (resampling S clusters shrinks
the variance by (S - 1) / S). Bounds are one-sided percentile bounds at each `--level` (lower for
"at least", upper for "at most"). Fewer than 10 sessions is too few to trust the bounds; the
report says so.

The variance components (between sessions, between deals within a session, of the per-deal
difference) give the standard error a planned size would have (`--plan SESSIONS,DEALS`, deals per
session), for the power analysis: a bound clears a tolerance T with power 0.8 at one-sided 95%
when the standard error is at most T / (1.645 + 0.842).

`--gate FULL,OPEN` compares a gated channel with the same steps with the gate open (S3: the full
configuration B against `:tone`): on the pictures the gate refused and on those it accepted, the
open channel's incorrect and missing rates. The coverage rule: a gate may refuse a class of
pictures only if those pictures carry more confident errors than the accepted ones.

Only numpy and the standard library; reads capture_diag's frames_*.jsonl and nothing else.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import sys
from collections import defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

OUTCOMES = ("correct", "incorrect", "missing")
Z80 = 0.842  # power 0.8
Z95 = 1.645  # one-sided 95%


def frames_path(run: str, channel: str) -> str:
    return os.path.join(run, f"frames_{channel.replace(':', '_')}.jsonl")


def load_channel(run: str, channel: str) -> List[dict]:
    """A channel's per-picture records: frames_CHANNEL.jsonl, or the same gzipped (.jsonl.gz, as
    committed under runs/)."""
    path = frames_path(run, channel)
    if os.path.exists(path):
        fh = open(path)
    elif os.path.exists(path + ".gz"):
        fh = gzip.open(path + ".gz", "rt")
    else:
        raise FileNotFoundError(f"{path}: no such channel in this run")
    with fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    for r in rows:
        if "base" not in r or "picture" not in r:
            raise ValueError(f"{path}: written by a capture_diag without per-picture truth fields")
    return rows


def picture_counts(row: dict) -> Dict[str, int]:
    """Per truth field: `fields` is the picture's truth fields, `correct` those read right,
    `missing` those not read, `incorrect` every confident error (false positives included)."""
    inc = sum(1 for p in row["problems"] if p["outcome"] == "incorrect")
    mis = sum(1 for p in row["problems"] if p["outcome"] == "missing")
    return {"fields": int(row["base"]), "incorrect": inc, "missing": mis, "correct": int(row["correct_base"]),
            "refused": 1 if row.get("refused") else 0, "pictures": 1}


def deal_table(rows: Sequence[dict]) -> Dict[Tuple[str, int], Dict[str, int]]:
    """Counts per deal (layout, hand)."""
    out: Dict[Tuple[str, int], Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in rows:
        for k, v in picture_counts(r).items():
            out[(r["layout"], int(r["hand"]))][k] += v
    return out


class PairedRun:
    """One session's deals, paired: per deal, fields and each outcome's count difference."""

    def __init__(self, run: str, treatment: str, control: str):
        t, c = load_channel(run, treatment), load_channel(run, control)
        kt = [(r["layout"], r["hand"], r["picture"], r["base"]) for r in t]
        kc = [(r["layout"], r["hand"], r["picture"], r["base"]) for r in c]
        if kt != kc:
            raise ValueError(f"{run}: {treatment} and {control} didn't see the same pictures with the same truth")
        dt, dc = deal_table(t), deal_table(c)
        self.run = run
        self.deals = sorted(dt)
        self.fields = np.array([dt[d]["fields"] for d in self.deals], float)
        self.diff = {o: np.array([dt[d][o] - dc[d][o] for d in self.deals], float) for o in OUTCOMES}
        self.treat = {o: np.array([dt[d][o] for d in self.deals], float) for o in OUTCOMES + ("refused", "pictures")}
        self.control = {o: np.array([dc[d][o] for d in self.deals], float) for o in OUTCOMES + ("refused", "pictures")}


MIN_SESSIONS = 10


def bootstrap(sessions: List[PairedRun], outcome: str, resamples: int, seed: int,
              two_stage: bool = False) -> np.ndarray:
    """The paired difference in the rate (TREATMENT minus CONTROL, a share of all fields), over
    `resamples` cluster resamples of the sessions, the spread scaled by sqrt(S / (S - 1)) around
    the estimate. `two_stage`: deals resampled again within each session drawn (no scaling)."""
    rng = np.random.default_rng(seed)
    S = len(sessions)
    nums = np.array([s.diff[outcome].sum() for s in sessions])
    dens = np.array([s.fields.sum() for s in sessions])
    est = nums.sum() / dens.sum()
    if not two_stage:
        idx = rng.integers(0, S, size=(resamples, S))
        out = nums[idx].sum(axis=1) / dens[idx].sum(axis=1)
        return est + (out - est) * (math.sqrt(S / (S - 1.0)) if S > 1 else 1.0)
    out = np.empty(resamples)
    for b in range(resamples):
        num = den = 0.0
        for s in rng.integers(0, S, size=S):
            sess = sessions[s]
            n = len(sess.deals)
            idx = rng.integers(0, n, size=n)
            num += sess.diff[outcome][idx].sum()
            den += sess.fields[idx].sum()
        out[b] = num / den if den else 0.0
    return out


def components(sessions: List[PairedRun], outcome: str) -> Dict[str, float]:
    """Variance components of the per-deal difference in the rate, fields-weighted: within a
    session between deals (per deal of average size) and between sessions."""
    means, within, sizes = [], [], []
    allf = np.concatenate([s.fields for s in sessions])
    fbar = float(allf.mean())
    for s in sessions:
        r = s.diff[outcome] / s.fields
        w = s.fields / fbar
        m = float((s.diff[outcome].sum()) / s.fields.sum())
        means.append(m)
        n = len(r)
        if n > 1:  # weighted variance of deal rates around the session's mean, per deal of average size
            within.append(float((w * w * (r - m) ** 2).sum() / (n - 1)))
        sizes.append(n)
    sw2 = float(np.mean(within)) if within else 0.0
    if len(means) > 1:
        vm = float(np.var(means, ddof=1))
        sb2 = max(0.0, vm - sw2 * float(np.mean([1.0 / n for n in sizes])))
    else:
        sb2 = float("nan")
    return {"within": sw2, "between": sb2, "deals_per_session": float(np.mean(sizes)), "fields_per_deal": fbar}


def planned_se(comp: Dict[str, float], sessions: int, deals: int) -> float:
    b = comp["between"] if not math.isnan(comp["between"]) else 0.0
    return math.sqrt(b / sessions + comp["within"] / (sessions * deals))


def summarize(sessions: List[PairedRun], resamples: int, seed: int, levels: Sequence[float],
              plans: Sequence[Tuple[int, int]], two_stage: bool = False) -> dict:
    tot_f = float(sum(s.fields.sum() for s in sessions))
    res = {"sessions": len(sessions), "estimator": "two-stage" if two_stage else "sessions", "deals": int(sum(len(s.deals) for s in sessions)), "fields": int(tot_f),
           "pictures": int(sum(s.treat["pictures"].sum() for s in sessions)),
           "refused_treatment": int(sum(s.treat["refused"].sum() for s in sessions)),
           "refused_control": int(sum(s.control["refused"].sum() for s in sessions)), "outcomes": {}}
    for k, o in enumerate(OUTCOMES):
        t = float(sum(s.treat[o].sum() for s in sessions)) / tot_f
        c = float(sum(s.control[o].sum() for s in sessions)) / tot_f
        bs = bootstrap(sessions, o, resamples, seed + k, two_stage)
        comp = components(sessions, o)
        d = t - c
        entry = {"treatment": t, "control": c, "difference": d, "se": float(bs.std(ddof=1)),
                 "lower": {str(lv): float(np.quantile(bs, 1 - lv)) for lv in levels},
                 "upper": {str(lv): float(np.quantile(bs, lv)) for lv in levels},
                 "components": comp,
                 "planned_se": {f"{a}x{b}": planned_se(comp, a, b) for a, b in plans}}
        res["outcomes"][o] = entry
    return res


def gate_split(runs: Sequence[str], full: str, open_: str) -> dict:
    """On the pictures the gated channel refused and those it accepted: the open channel's counts."""
    acc = defaultdict(int)
    ref = defaultdict(int)
    for run in runs:
        g, o = load_channel(run, full), load_channel(run, open_)
        if [(r["layout"], r["hand"], r["picture"]) for r in g] != [(r["layout"], r["hand"], r["picture"]) for r in o]:
            raise ValueError(f"{run}: {full} and {open_} didn't see the same pictures")
        for rg, ro in zip(g, o):
            side = ref if rg.get("refused") else acc
            for k, v in picture_counts(ro).items():
                side[k] += v
    def rates(x):
        f = max(1, x["fields"])
        return {"pictures": x["pictures"], "fields": x["fields"], "incorrect": x["incorrect"] / f,
                "missing": x["missing"] / f, "correct": x["correct"] / f}
    return {"refused": rates(ref), "accepted": rates(acc)}


def pp(x: float) -> str:
    return f"{100 * x:+.3f}"


def report(results: Dict[str, dict], gates: Dict[str, dict], levels: Sequence[float]) -> str:
    out = ["# Paired capture statistics", ""]
    for name, r in results.items():
        out += [f"## {name}", "",
                f"{r['sessions']} sessions, {r['deals']} deals, {r['pictures']} pictures, {r['fields']} fields; "
                f"refused: {r['refused_treatment']} through the first, {r['refused_control']} through the second. "
                f"Bootstrap: {r['estimator']}"
                + (f"; **fewer than {MIN_SESSIONS} sessions: the bounds are not to be trusted**." if r["sessions"] < MIN_SESSIONS
                   else "."), "",
                "Rates over all submitted fields, in percent; the difference is the first minus the second, in "
                "percentage points, with its bootstrap SE and one-sided bounds.", ""]
        head = "| Outcome | first | second | difference | SE |"
        sep = "| --- | ---: | ---: | ---: | ---: |"
        for lv in levels:
            head += f" lower {100 * lv:g}% | upper {100 * lv:g}% |"
            sep += " ---: | ---: |"
        out += [head, sep]
        for o in OUTCOMES:
            e = r["outcomes"][o]
            row = (f"| {o} | {100 * e['treatment']:.3f} | {100 * e['control']:.3f} | {pp(e['difference'])} | "
                   f"{100 * e['se']:.3f} |")
            for lv in levels:
                row += f" {pp(e['lower'][str(lv)])} | {pp(e['upper'][str(lv)])} |"
            out.append(row)
        out.append("")
        plans = list(next(iter(r["outcomes"].values()))["planned_se"])
        out.append("Variance components of the per-deal difference (rate squared, fields-weighted) and the SE "
                   "a planned size would give (sessions x deals per session), in points:")
        out.append("")
        out.append("| Outcome | between sessions | within (per deal) | " + " | ".join(plans) + " |")
        out.append("| --- | ---: | ---: |" + " ---: |" * len(plans))
        for o in OUTCOMES:
            c = r["outcomes"][o]["components"]
            out.append(f"| {o} | {c['between']:.3g} | {c['within']:.3g} | "
                       + " | ".join(f"{100 * v:.3f}" for v in r["outcomes"][o]["planned_se"].values()) + " |")
        out.append("")
    for name, g in gates.items():
        out += [f"## Gate: {name}", "",
                "The open channel's rates on the pictures the gate refused and on those it accepted:", "",
                "| Pictures | n | fields | incorrect % | missing % | correct % |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
        for side in ("refused", "accepted"):
            x = g[side]
            out.append(f"| {side} | {x['pictures']} | {x['fields']} | {100 * x['incorrect']:.3f} | "
                       f"{100 * x['missing']:.3f} | {100 * x['correct']:.3f} |")
        out.append("")
    return "\n".join(out)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--pair", action="append", default=[], help="TREATMENT,CONTROL (channel names)")
    ap.add_argument("--gate", action="append", default=[], help="FULL,OPEN (channel names)")
    ap.add_argument("--resamples", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--level", type=float, action="append", default=None)
    ap.add_argument("--plan", action="append", default=[], help="SESSIONS,DEALS: the SE that size would give")
    ap.add_argument("--json", default=None)
    ap.add_argument("--two-stage", action="store_true", help="resample deals within sessions too (for comparison)")
    args = ap.parse_args(argv)
    levels = args.level or [0.95]
    plans = [tuple(int(x) for x in p.split(",")) for p in args.plan]
    results, gates = {}, {}
    for p in args.pair:
        t, c = p.split(",")
        results[f"{t} against {c}"] = summarize([PairedRun(r, t, c) for r in args.runs], args.resamples, args.seed,
                                                levels, plans, args.two_stage)
    for g in args.gate:
        f, o = g.split(",")
        gates[f"{f} against {o}"] = gate_split(args.runs, f, o)
    print(report(results, gates, levels))
    if args.json:
        with open(args.json, "w") as fh:
            json.dump({"runs": args.runs, "pairs": results, "gates": gates, "levels": levels,
                       "resamples": args.resamples, "seed": args.seed}, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

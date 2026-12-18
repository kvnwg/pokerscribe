"""Addendum 1's numbers (docs/research/runs/n1/PREREG.md, sections 4 and 13), measured on the
development runs and written to docs/research/runs/n1/plan.json, which the queue and the reads
take every length, alpha_end and budget from.

    python -m tools.n1.plan            # prints the plan from the development runs
    python -m tools.n1.plan --write    # and writes plan.json

- Speed (section 13): push-or-fold, decisions per CPU hour over the whole development run
  (its evaluation is a table score, negligible). Full game, per form: r, decisions per CPU
  second of training (the run's CPU less its checkpoint matches), and e, the CPU seconds of one
  checkpoint's two matches; a run of budget C then fits A = r (C - 17 e) decisions, its 17
  scored checkpoints included (the speed "evaluation included" at the run's own size).
- sigma M (section 4): the mean of the window rows' advantage scale in chips over the last
  A / 16 decisions of the game's development run at alpha_end 0.05.
- alpha_end: push-or-fold by the floor rule; HU20 = alpha_end(PF20) sigma M(PF20) / sigma M(HU20)
  rounded down onto the ladder, at most 0.05 (the safety valve applies after, by its own dev run).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys

from tools.n1.pushfold import choose_alpha_end, game as pf_game
from tools.n1.queue import N1, PLAN
from tools.n1.spec import ALPHA_LADDER, round_length
from tools.n1.train import read_metrics

DEV = os.path.join(N1, "results", "development")
BLUEPRINT = "/root/n1/bp/hu20/strategy-64000000.bps"
BUDGETS = {"pf": 1.5, "screen": 6.0, "gate": 16.0}
CHECKPOINTS = 17


def rows(run: str, kind: str):
    return [r for r in read_metrics(os.path.join(DEV, run)) if r["kind"] == kind]


def done(run: str) -> dict:
    with open(os.path.join(DEV, run, "done.json")) as f:
        return json.load(f)


def sigma_m(run: str) -> float:
    d = done(run)
    a = d["length"]
    w = [r["sigma_m_chips"] for r in rows(run, "window") if r["t"] > a - a // 16]
    return statistics.mean(w)


def pf_rate(run: str) -> float:
    d = done(run)
    return d["t"] / d["cpu_hours"]


def full_rates(run: str) -> dict:
    ck = rows(run, "checkpoint")
    d = done(run)
    evals = [c["h2h_seconds"] for c in ck]
    cpu = d["cpu_hours"] * 3600.0
    train = cpu - sum(evals)
    return {"decisions": d["t"], "cpu_seconds": cpu, "eval_seconds": sum(evals),
            "train_rate": d["t"] / train, "eval_per_checkpoint": statistics.mean(evals[1:])}


def full_length(r: dict, budget_hours: float) -> int:
    seconds = budget_hours * 3600.0 - CHECKPOINTS * r["eval_per_checkpoint"]
    return int(r["train_rate"] * seconds // 2 ** 20) * 2 ** 20


def ladder_floor(x: float) -> float:
    """Rounded down onto the ladder, never above 0.05; the ladder's smallest if below it."""
    for a in ALPHA_LADDER:
        if a <= x + 1e-15:
            return a
    return ALPHA_LADDER[-1]


def build() -> dict:
    plan = {}
    for g in ("pf20", "pf10"):
        run = f"{g}-sigma"
        rate = pf_rate(run)
        sm = sigma_m(run)
        table = pf_game(g).floor_table()
        rule = choose_alpha_end(table, sm)
        plan[g] = {"length": round_length(rate, BUDGETS["pf"], True), "budget_hours": BUDGETS["pf"],
                   "rate_per_hour": rate, "sigma_m_chips": sm, "alpha_end": rule["alpha_end"],
                   "alpha_rule": rule["ladder"], "floor_table": table, "dev_run": run}
    ff, tf = full_rates("hu20-ff-sigma"), full_rates("hu20-tf-sigma")
    sm_hu = sigma_m("hu20-ff-sigma")
    raw = plan["pf20"]["alpha_end"] * plan["pf20"]["sigma_m_chips"] / sm_hu
    plan["hu20"] = {
        "blueprint": BLUEPRINT, "sigma_m_chips": sm_hu, "sigma_m_chips_tf": sigma_m("hu20-tf-sigma"),
        "alpha_end_raw": raw, "alpha_end": min(0.05, ladder_floor(raw)),
        "rates": {"ff": ff, "tf": tf},
        "screen": {"budget_hours": BUDGETS["screen"], "ff": {"length": full_length(ff, BUDGETS["screen"])},
                   "tf": {"length": full_length(tf, BUDGETS["screen"])}},
        "gate": {"budget_hours": BUDGETS["gate"], "ff": {"length": full_length(ff, BUDGETS["gate"])},
                 "tf": {"length": full_length(tf, BUDGETS["gate"])}},
    }
    return plan


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    plan = build()
    if a.write:
        old = {}
        if os.path.exists(PLAN):
            with open(PLAN) as f:
                old = json.load(f)
        # Entries Addendum 1 adds by hand (the valve's verdict, N_e) are kept.
        for g, extra in old.items():
            for k, v in extra.items():
                plan.setdefault(g, {}).setdefault(k, v)
        # Section 4's safety valve: HU20 at 0.05 if its development run at the rule's alpha_end
        # raised a NaN or the collapse flag before A / 4.
        if plan.get("hu20", {}).get("valve", {}).get("applies"):
            plan["hu20"]["alpha_end"] = 0.05
        with open(PLAN, "w") as f:
            json.dump(plan, f, indent=1, sort_keys=True)
            f.write("\n")
    show = {g: {k: v for k, v in p.items() if k not in ("floor_table", "alpha_rule")} for g, p in plan.items()}
    print(json.dumps(show, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

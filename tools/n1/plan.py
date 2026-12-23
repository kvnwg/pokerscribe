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
  rounded down onto the ladder, at most 0.05; then the safety valve (section 4), read from its two
  development runs: a NaN, or section 9's collapse flag at a checkpoint up to A / 4, sets 0.05.
- N_e (section 12, Addendum 1 A1.5), per form and setting, from LBR against the form's
  development candidate (results/development/lbr-timing/<form>.jsonl: fcpa14 twice, then b56_14,
  in one process): W, the CPU seconds of LBR's one-time set-up (the first fcpa14 pass less the
  second), and c, the CPU seconds a hand (the second fcpa14 pass; the b56_14 pass). A run of N
  hands is projected at (W + N c) / 3600 core-hours. N_e is the largest of 200,000, 100,000,
  50,000 and 20,000 projected at most 4 core-hours (T8); if none is, the largest multiple of
  100 that is.
- HU10 (section 18, step 5; Addendum 4), once its development runs exist
  (tools/n1/hu10_dev.sh): the same rules for the form that won the screen, with PF10 in PF20's
  place and its own timing run (lbr-timing/hu10-ff.jsonl). Its valve run has the screen's budget
  (there is no HU10 screen).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys

from tools.n1 import flags
from tools.n1.pushfold import choose_alpha_end, game as pf_game
from tools.n1.queue import N1, PLAN
from tools.n1.spec import ALPHA_LADDER, round_length
from tools.n1.train import read_metrics

DEV = os.path.join(N1, "results", "development")
BLUEPRINT = "/root/n1/bp/hu20/strategy-64000000.bps"
HU10_BLUEPRINT = "/root/n1/bp/hu10/strategy-64000000.bps"
HU10_FORM = "ff"                                # the screen's winner (Addendum 2)
BUDGETS = {"pf": 1.5, "screen": 6.0, "gate": 16.0}
CHECKPOINTS = 17
LBR_BUDGET_HOURS = 4.0                          # T8
LBR_LADDER = (200_000, 100_000, 50_000, 20_000)  # section 12
VALVE_RUNS = {"ff": "hu20-ff-valve", "tf": "hu20-tf-valve"}
HU10_VALVE_RUNS = {"ff": "hu10-ff-valve"}
FULL_T = 10.0                                   # section 9's T on the full game, bb/100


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


def lbr_costs(name: str) -> dict:
    """The costs from one timing file, named by its form (HU20) or `hu10-<form>`."""
    with open(os.path.join(DEV, "lbr-timing", f"{name}.jsonl")) as f:
        lines = [json.loads(x) for x in f if x.strip()]
    first, second, b56 = lines[0], lines[1], lines[2]
    assert (first["setting"], second["setting"], b56["setting"]) == ("fcpa14", "fcpa14", "b56_14")
    per_hand = {"fcpa14": second["cpu_seconds"] / second["hands"], "b56_14": b56["cpu_seconds"] / b56["hands"]}
    warm = first["cpu_seconds"] - per_hand["fcpa14"] * first["hands"]
    return {"setup_cpu_seconds": warm, "cpu_seconds_a_hand": per_hand, "timing_hands": first["hands"],
            "per_hand_sd_bb": {x["setting"]: x["std_err"] * x["hands"] ** 0.5 / 100.0 for x in (second, b56)}}


def n_e(costs: dict) -> dict:
    out = {}
    budget = LBR_BUDGET_HOURS * 3600.0
    for e, c in costs["cpu_seconds_a_hand"].items():
        fits = [n for n in LBR_LADDER if costs["setup_cpu_seconds"] + n * c <= budget]
        out[e] = fits[0] if fits else int((budget - costs["setup_cpu_seconds"]) / c // 100) * 100
    return out


def valve(length: dict, runs: dict = VALVE_RUNS) -> dict:
    """Section 4's safety valve on its development runs (each at its form's screen A)."""
    out = {}
    for form, run in runs.items():
        # Checkpoints 0 to 4 (checkpoint k is scored at the first update to reach k A / 16).
        ck = [c for c in rows(run, "checkpoint") if c["k"] <= 4]
        quarter = ck[-1]["t"] if ck and ck[-1]["k"] == 4 else length[form] // 4
        nan = any(w.get("nan") for w in rows(run, "window") if w["t"] <= quarter) or \
            any(c["E"] != c["E"] for c in ck)
        E, H = [c["E"] for c in ck], [c["H"] for c in ck]
        out[form] = {"run": run, "checkpoints": [c["k"] for c in ck], "E": E, "H": H, "nan": nan,
                     "collapse": flags.collapses(E, H, FULL_T),
                     "reached_quarter": any(c["k"] == 4 for c in ck)}
    out["applies"] = any(out[f]["nan"] or out[f]["collapse"] for f in runs)
    out["complete"] = all(out[f]["reached_quarter"] for f in runs)
    return out


def temperature(pf: dict, sm: float) -> float:
    """Section 4, step 2: the push-or-fold gate's temperature in chips, before rounding."""
    return pf["alpha_end"] * pf["sigma_m_chips"] / sm


def projected_hours(costs: dict, counts: dict) -> dict:
    return {e: (costs["setup_cpu_seconds"] + n * costs["cpu_seconds_a_hand"][e]) / 3600.0
            for e, n in counts.items()}


def exists(run: str, name: str) -> bool:
    return os.path.exists(os.path.join(DEV, run, name))


def hu10(plan: dict) -> dict:
    """HU10's entry, as far as its development runs have got: the length and alpha_end from the
    sigma run, then the valve and the exploiter hand counts."""
    f = HU10_FORM
    r, sm = full_rates(f"hu10-{f}-sigma"), sigma_m(f"hu10-{f}-sigma")
    raw = temperature(plan["pf10"], sm)
    rule = min(0.05, ladder_floor(raw))
    out = {"blueprint": HU10_BLUEPRINT, "form": f, "sigma_m_chips": sm, "alpha_end_raw": raw,
           "alpha_end_rule": rule, "alpha_end": rule, "rates": {f: r},
           "valve_length": full_length(r, BUDGETS["screen"]),
           "gate": {"budget_hours": BUDGETS["gate"], f: {"length": full_length(r, BUDGETS["gate"])}}}
    if exists(HU10_VALVE_RUNS[f], "metrics.jsonl"):
        out["valve"] = valve({f: out["valve_length"]}, HU10_VALVE_RUNS)
        if out["valve"]["applies"]:
            out["alpha_end"] = 0.05
    if exists("lbr-timing", f"hu10-{f}.jsonl"):
        costs = lbr_costs(f"hu10-{f}")
        out["lbr_costs"], out["n_e"] = {f: costs}, {f: n_e(costs)}
        out["n_e_projected_core_hours"] = {f: projected_hours(costs, out["n_e"][f])}
    return out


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
    raw = temperature(plan["pf20"], sm_hu)
    plan["hu20"] = {
        "blueprint": BLUEPRINT, "sigma_m_chips": sm_hu, "sigma_m_chips_tf": sigma_m("hu20-tf-sigma"),
        "alpha_end_raw": raw, "alpha_end": min(0.05, ladder_floor(raw)),
        "rates": {"ff": ff, "tf": tf},
        "screen": {"budget_hours": BUDGETS["screen"], "ff": {"length": full_length(ff, BUDGETS["screen"])},
                   "tf": {"length": full_length(tf, BUDGETS["screen"])}},
        "gate": {"budget_hours": BUDGETS["gate"], "ff": {"length": full_length(ff, BUDGETS["gate"])},
                 "tf": {"length": full_length(tf, BUDGETS["gate"])}},
    }
    hu = plan["hu20"]
    hu["alpha_end_rule"] = hu["alpha_end"]
    hu["valve"] = valve({f: hu["screen"][f]["length"] for f in ("ff", "tf")})
    if hu["valve"]["applies"]:
        hu["alpha_end"] = 0.05
    hu["lbr_costs"] = {f: lbr_costs(f) for f in ("ff", "tf")}
    hu["n_e"] = {f: n_e(hu["lbr_costs"][f]) for f in ("ff", "tf")}
    hu["n_e_projected_core_hours"] = {f: projected_hours(hu["lbr_costs"][f], hu["n_e"][f]) for f in ("ff", "tf")}
    if exists(f"hu10-{HU10_FORM}-sigma", "done.json"):
        plan["hu10"] = hu10(plan)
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
        # Entries a later addendum adds by hand (the screen's winner) are kept.
        for g, extra in old.items():
            for k, v in extra.items():
                plan.setdefault(g, {}).setdefault(k, v)
        if not plan["hu20"]["valve"]["complete"]:
            sys.exit("the safety valve's development runs have not both reached A / 4")
        if "hu10" in plan and not (plan["hu10"].get("valve", {}).get("complete") and "n_e" in plan["hu10"]):
            sys.exit("HU10's safety valve or its exploiter timing has not finished")
        with open(PLAN, "w") as f:
            json.dump(plan, f, indent=1, sort_keys=True)
            f.write("\n")
    show = {g: {k: v for k, v in p.items() if k not in ("floor_table", "alpha_rule")} for g, p in plan.items()}
    print(json.dumps(show, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

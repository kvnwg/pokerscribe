"""Phase 9 read on the Mac, by the rules pre-registered in README.md (sections 1, 5, 6 and 8)
with the numbers in phase9.json, both next to this file. Each stage's job decided on the
machine; this works every decision out again from the downloaded results and says where they
differ.

    python docs/research/runs/phase9/gate.py 1 OUT1 [--plan PLAN]
    python docs/research/runs/phase9/gate.py 2 OUT2 [--stage1 OUT1] [--plan PLAN]
    python docs/research/runs/phase9/gate.py 3 OUT3 [--plan PLAN]

**Stage 1** (OUT1 is ``python -m tools.valuenet stage1``'s OUT):

- each network was trained as registered: its sizes, its seed, the training settings, on the
  arrays it names (``t.json``, ``f-train.json`` by sha256); its log follows the schedule (the
  learning rate halved after ``lr_patience`` epochs without a better validation loss, stopped
  after ``patience``) and the kept epoch is the best;
- the size kept for T and for F by section 1's rule, from the training reports;
- F's labels came from the T that was kept (``f-train.json`` names its weights);
- the learning curve's drop (Stage 1+'s rule);
- O1 from ``o1/o1.jsonl`` (F's error less lane 0's, paired over the states, z against
  ``o1.pass_z``), with the F that was kept, on the data job's states;
- what comes next: Stage 2, Stage 1+ (proposed) or stopping the line (section 8).

**Stage 2** (the p9-gate job's results; the names are Phase 7's plan job's): ``bench.json``
(O2: each street's slowest decision against ``bench.bound_ms``), ``pilot.json`` (the sd a deal,
then N), ``match-NN.json`` (G1, pooled), ``compare-SETTING-NN.json`` (G2: V minus S, run by
run, from ``search compare``, pooled with equal weights), ``repeat-NN.json`` and
``compare-fresh-SETTING-NN.json`` (G3), ``blueprint-NN.json`` (V against it512M, reported). V
is the match's ``stage2.match.v`` side. The job's own readings, when present (``bounds.json``,
``size.json``, ``gate.json``, ``g2.json``, ``repeat.json``, ``g3.json``), are compared.

**Stage 3** (p9-river, the same names in its own folder): ``o3.jsonl`` (one line a state,
``{"r": R's error, "base": the 075 river's}``), ``bench.json`` and ``bench-base.json`` (O4,
C_R's turn p95 against C's), then the pilot, the match and LBR as in Stage 2 on Kevin's no-worse
bar (C_R is the ``v`` side).

It writes OUT/summary.md and OUT/summary.json, and exits 1 if a decision of the job doesn't
match the rules.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NET_MAGIC = b"PSVNET1\n"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha256_file(path) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def net_header(path) -> dict:
    """A network file's header (``valuenet``'s file: magic, u32 length, JSON)."""
    with open(path, "rb") as f:
        if f.read(8) != NET_MAGIC:
            raise ValueError(f"{path}: not a value network file")
        (n,) = struct.unpack("<I", f.read(4))
        return json.loads(f.read(n))


def close(a, b) -> bool:
    return a == b or (a is not None and b is not None and abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b)))


# --- the rules -----------------------------------------------------------------------------------

def size_rule(losses: dict, order: list, within: float) -> str:
    """Section 1: the lowest validation loss, but a size within ``within`` of the best loses to
    a smaller one."""
    best = min(losses[k] for k in order if k in losses)
    return next(k for k in order if k in losses and losses[k] <= best * (1 + within))


def schedule(epochs: list, t: dict) -> list:
    """What is wrong with a training log against the rules (``tools/valuenet/train.py``): the
    learning rate halved after ``lr_patience`` epochs without a better validation loss,
    training stopped after ``patience`` such epochs or at ``epochs``."""
    wrong, lr, best, since_best, since_cut = [], t["lr"], math.inf, 0, 0
    for i, e in enumerate(epochs):
        if e["epoch"] != i:
            wrong.append(f"epoch {i} is numbered {e['epoch']}")
        if not close(e["lr"], lr):
            wrong.append(f"epoch {i}: learning rate {e['lr']}, the schedule gives {lr}")
        if e["validation_loss"] < best:
            best, since_best, since_cut = e["validation_loss"], 0, 0
        else:
            since_best += 1
            since_cut += 1
            if since_best >= t["patience"]:
                if i != len(epochs) - 1:
                    wrong.append(f"training went on after epoch {i}")
                return wrong
            if since_cut >= t["lr_patience"]:
                lr, since_cut = lr / 2, 0
    if len(epochs) != t["epochs"]:
        wrong.append(f"{len(epochs)} epochs: neither stopped early nor at {t['epochs']}")
    return wrong


def paired(diffs: list) -> dict:
    """A mean over pairs with its SE (sample sd) and z."""
    n = len(diffs)
    mean = sum(diffs) / n if n else math.nan
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else math.nan
    se = sd / math.sqrt(n) if n > 1 else math.nan
    z = mean / se if n > 1 and se > 0 else math.nan
    return {"n": n, "mean": mean, "sd": sd, "se": se, "z": z}


def o1_reading(lines: list, pass_z: float) -> dict:
    d = paired([x["f"] - x["lanes"][0] for x in lines])
    n = len(lines)
    lanes = len(lines[0]["lanes"]) if lines else 0
    return {"states": n, "f_error": sum(x["f"] for x in lines) / n if n else math.nan,
            "lane_errors": [sum(x["lanes"][k] for x in lines) / n for k in range(lanes)],
            "best_lane_error": sum(min(x["lanes"]) for x in lines) / n if n else math.nan,
            "difference": d["mean"], "sd": d["sd"], "se": d["se"], "z": d["z"],
            "passes": n > 1 and d["z"] <= pass_z}


def deals_for(sd: float, rule: dict) -> int:
    """Section 5: N = (z x sd / edge)^2, rounded up to a multiple of ``step``, from ``min`` to
    ``max``."""
    n = math.ceil((rule["z"] * sd / rule["edge_bb_per_100"]) ** 2 / rule["step"]) * rule["step"]
    return min(rule["max"], max(rule["min"], n))


def side(report: dict, name: str) -> dict:
    return next(r for r in report["results"] if r["agent"] == name)


def pool(reports: list, who: str) -> dict:
    """One side's result over match chunks: the mean weighted by deals, its SE and z; the same
    for AIVAT (None unless every chunk has it), with its unexplained decisions."""
    total = sum(r["deals"] for r in reports)

    def pooled(of):
        mean = sum(of(r)["bb_per_100"] * r["deals"] for r in reports) / total
        se = math.sqrt(sum((of(r)["se"] * r["deals"]) ** 2 for r in reports)) / total
        return mean, se

    mean, se = pooled(lambda r: side(r, who))
    out = {"deals": total, "bb_per_100": mean, "se": se, "z": mean / se if se > 0 else 0.0,
           "illegal_actions": sum(x["illegal_actions"] for r in reports for x in r["results"]),
           "seeds": [r["config"]["seed"] for r in reports],
           "hours": sum(r["timing"]["seconds"] for r in reports) / 3600, "aivat": None}
    if all(side(r, who).get("aivat") for r in reports):
        am, ase = pooled(lambda r: side(r, who)["aivat"])
        out["aivat"] = {"bb_per_100": am, "se": ase, "z": am / ase if ase > 0 else 0.0,
                        "unexplained_decisions": sum(x["aivat"].get("unexplained_decisions", 0)
                                                     for r in reports for x in r["results"] if x.get("aivat"))}
    return out


def decides(p: dict, measure: str) -> dict:
    """AIVAT when every chunk has it and no decision is unexplained, else the plain figure."""
    a = p.get("aivat")
    why = None
    if measure != "aivat":
        why = "the plan reads the plain figure"
    elif not a:
        why = "no AIVAT figure"
    elif a["unexplained_decisions"]:
        why = "AIVAT has unexplained decisions"
    if why:
        return {"measure": "plain", "bb_per_100": p["bb_per_100"], "se": p["se"], "z": p["z"], "why": why}
    return {"measure": "aivat", "bb_per_100": a["bb_per_100"], "se": a["se"], "z": a["z"], "why": None}


def lbr_runs(compares: list) -> dict:
    """LBR's paired difference (V minus S, or C_R minus C) pooled over runs with equal
    weights (each run has the same hands)."""
    k = len(compares)
    mean = sum(c["a_minus_b"] for c in compares) / k
    se = math.sqrt(sum(c["se"] ** 2 for c in compares)) / k
    return {"runs": k, "bb_per_100": mean, "se": se, "z": mean / se if se > 0 else 0.0}


def bounds(bench: dict, limits: dict) -> dict:
    rows, over = {}, []
    for street in ("flop", "turn", "river"):
        x = bench.get(street) or {}
        slowest = x.get("decision_ms_max") if x.get("decisions") else None
        within = slowest is None or slowest <= limits[street]
        rows[street] = {"decisions": x.get("decisions", 0), "max_ms": slowest,
                        "p95_ms": x.get("decision_ms_p95"), "bound_ms": limits[street], "within": within}
        if not within:
            over.append(street)
    return {"streets": rows, "bounded": not over, "over": over}


# --- Stage 1 -------------------------------------------------------------------------------------

def stage1(out: str, plan: dict) -> dict:
    r = {"differences": []}
    diff = r["differences"].append
    net, t = plan["networks"], plan["networks"]["training"]
    job = load(os.path.join(out, "stage1.json"))
    if job.get("plan_sha256") and plan.get("_sha256") and job["plan_sha256"] != plan["_sha256"]:
        diff("stage1.json was run on another plan file")
    data_sha = {"t": sha256_file(os.path.join(out, "t.json")),
                "f": sha256_file(os.path.join(out, "f-train.json"))}
    manifest = load(os.path.join(out, "t.json"))["data_sha256"]
    best = plan["data"]["solve"].get("best_response", True)
    if load(os.path.join(out, "f-train.json")).get("best_response") != best:
        diff(f"F's labels: best_response {not best}, the plan has {best}")

    def trained(prefix, kind, size, first=0):
        name = f"{prefix}-{size}" + (f"-first{first}" if first else "")
        rep = load(os.path.join(out, f"{name}.psvnet.json"))
        s = rep["settings"]
        want = {"hidden": net["sizes"][size], "seed": net["seeds"][size], "batch": t["batch"], "lr": t["lr"],
                "huber_delta": t["huber_delta"], "patience": t["patience"], "lr_patience": t["lr_patience"],
                "epochs": t["epochs"], "best_response_weight": t.get("best_response_weight", 1.0)}
        for k, v in want.items():
            if s.get(k) != v:
                diff(f"{name}: {k} {s.get(k)}, the plan has {v}")
        if (rep.get("first") or 0) != first:
            diff(f"{name}: trained on the first {rep.get('first')} rows, not {first}")
        if rep["net"]["kind"] != kind:
            diff(f"{name}: a {rep['net']['kind']} network, not {kind}")
        if rep["net"]["data_sha256"] != data_sha[prefix]:
            diff(f"{name}: trained on other arrays than {prefix == 't' and 't.json' or 'f-train.json'}")
        path = os.path.join(out, f"{name}.psvnet")
        if os.path.exists(path) and net_header(path) != rep["net"]:
            diff(f"{name}.psvnet is not the network its report describes")
        for w in schedule(rep["epochs"], t):
            diff(f"{name}: {w}")
        losses = [e["validation_loss"] for e in rep["epochs"]]
        best = losses.index(min(losses))
        if rep["best_epoch"] != best or not close(rep["best_validation_loss"], losses[best]):
            diff(f"{name}: kept epoch {rep['best_epoch']}, the best is {best}")
        return rep

    for prefix, kind, sizes in (("t", "turn", net["t_sizes"]), ("f", "flop_end", net["f_sizes"])):
        reps = {s: trained(prefix, kind, s) for s in sizes}
        losses = {s: reps[s]["best_validation_loss"] for s in sizes}
        chosen = size_rule(losses, [s for s in net["order"] if s in losses], net["within"])
        r[prefix] = {"losses": losses, "chosen": chosen,
                     "weights_sha256": reps[chosen]["net"]["weights_sha256"],
                     "validation_error": {s: reps[s]["validation_error"] for s in sizes}}
        if job[prefix]["chosen"] != chosen:
            diff(f"stage1.json keeps {prefix.upper()} {job[prefix]['chosen']}, the rule keeps {chosen}")
    # F's labels came from the T that was kept.
    f_info = load(os.path.join(out, "f-train.json"))
    if f_info["net"]["weights_sha256"] != r["t"]["weights_sha256"]:
        diff("F's labels (f-train.json) are not from the T that was kept")
    if f_info["net"]["kind"] != "turn":
        diff("F's labels are not from a turn network")
    if not close(f_info["prune"], plan["data"]["solve"]["prune"]):
        diff(f"F's labels pruned at {f_info['prune']}, the plan at {plan['data']['solve']['prune']}")
    # The learning curve.
    first = net["learning_curve_first"]
    rows = load(os.path.join(out, "t.json"))["rows"]["train"]
    if first < rows:
        lc = trained("t", "turn", r["t"]["chosen"], first)
        loss_first, loss_all = lc["best_validation_loss"], r["t"]["losses"][r["t"]["chosen"]]
        r["curve"] = {"first": first, "loss_first": loss_first, "loss_all": loss_all,
                      "drop": 1 - loss_all / loss_first}
        jc = job.get("curve") or {}
        if not close(jc.get("drop"), r["curve"]["drop"]):
            diff("stage1.json's learning curve differs")
    else:
        r["curve"] = {"first": None, "drop": None, "why": f"{rows} training rows"}
    # O1.
    with open(os.path.join(out, "o1", "o1.jsonl"), encoding="utf-8") as f:
        lines = [json.loads(x) for x in f if x.strip()]
    o1 = o1_reading(lines, plan["o1"]["pass_z"])
    r["o1"] = o1
    jo = load(os.path.join(out, "o1", "o1.json"))
    if jo["net"]["weights_sha256"] != r["f"]["weights_sha256"]:
        diff("O1 was read with another F than the one kept")
    if jo["data_sha256"] != manifest:
        diff("O1 was read on another data job than T's arrays")
    if jo["states"] != o1["states"] or jo["passes"] != o1["passes"] or not close(jo["z"], o1["z"]):
        diff("o1.json's reading differs from o1.jsonl's")
    if job["o1"]["passes"] != o1["passes"]:
        diff("stage1.json's O1 differs")
    # What comes next.
    if o1["passes"]:
        r["next"] = "Stage 2"
    elif r["curve"]["drop"] is not None and r["curve"]["drop"] >= plan["stage1_plus"]["loss_drop"]:
        r["next"] = "Stage 1+ (proposed: Kevin approves it)"
    else:
        r["next"] = "stop the value-network line (back to Kevin)"
    if (job["next"]["o1"] == "passes") != o1["passes"]:
        diff("stage1.json's next step differs")
    return r


def stage1_md(r: dict, plan: dict) -> str:
    o = r["o1"]
    lines = ["# Phase 9, Stage 1, read again", ""]
    for p in ("t", "f"):
        x = r[p]
        losses = ", ".join(f"{s} {v:.6g}" for s, v in x["losses"].items())
        lines.append(f"- {p.upper()}: validation losses {losses}; kept {x['chosen']}.")
    c = r["curve"]
    lines.append(f"- Learning curve: " + (f"{c['drop']:.1%} lower on all rows than on the first {c['first']:,}."
                                          if c["first"] else f"not run ({c['why']})."))
    lines += [f"- O1: {o['states']:,} states, F {o['f_error']:.6g}, lane 0 {o['lane_errors'][0]:.6g}, best lane "
              f"{o['best_lane_error']:.6g}; F minus lane 0 {o['difference']:+.6g} ± {o['se']:.2g}, z {o['z']:+.2f}: "
              f"**{'passes' if o['passes'] else 'does not pass'}** (z <= {plan['o1']['pass_z']}).",
              f"- Next: {r['next']}.", ""]
    return "\n".join(lines)


# --- Stages 2 and 3 ------------------------------------------------------------------------------

def chunks(out: str, prefix: str, k: int):
    files = [os.path.join(out, f"{prefix}-{i:02d}.json") for i in range(1, k + 1)]
    missing = [os.path.basename(f) for f in files if not os.path.exists(f)]
    return ({"missing": missing}, None) if missing else (None, [load(f) for f in files])


def compares(out: str, prefix: str, settings: list, runs: int):
    rows = {}
    for s in settings:
        files = [os.path.join(out, f"{prefix}-{s['name']}-{i}.json") for i in range(1, runs + 1)]
        have = [f for f in files if os.path.exists(f)]
        rows[s["name"]] = lbr_runs([load(f) for f in have]) if len(have) == runs else {"missing": runs - len(have)}
    return rows


def match_stage(out: str, plan: dict, st: dict, rule) -> dict:
    """The pilot, N, the match and its repeat, read by ``rule(decided)`` (pass or not)."""
    r = {"differences": []}
    diff = r["differences"].append
    v, measure = plan["stage2"]["match"]["v"], plan["stage2"]["gate"]["measure"]
    if os.path.exists(os.path.join(out, "bench.json")):
        r["bounds"] = bounds(load(os.path.join(out, "bench.json")), plan["bench"]["bound_ms"])
        job = os.path.join(out, "bounds.json")
        if os.path.exists(job) and load(job)["bounded"] != r["bounds"]["bounded"]:
            diff("bounds.json: the bound check differs")
    if not os.path.exists(os.path.join(out, "pilot.json")):
        return r
    pilot = load(os.path.join(out, "pilot.json"))
    if pilot["config"]["seed"] != st["pilot"]["seed"] or pilot["deals"] != st["pilot"]["deals"]:
        diff("pilot.json: not the registered pilot")
    p = decides(pool([pilot], v), measure)
    sd = p["se"] * math.sqrt(pilot["deals"])
    n = deals_for(sd, st["size"])
    r["size"] = {"measure": p["measure"], "why": p["why"], "pilot_bb_per_100": p["bb_per_100"], "sd": sd,
                 "deals": n, "chunks": n // st["gate"]["chunk"]}
    job = os.path.join(out, "size.json")
    if os.path.exists(job) and load(job)["deals"] != n:
        diff(f"size.json: {load(job)['deals']} deals, the rule gives {n}")
    for key, prefix, base in (("gate", "match", st["gate"]["seed"]), ("repeat", "repeat", st["repeat"]["seed"])):
        missing, reports = chunks(out, prefix, r["size"]["chunks"])
        if missing:
            r[key] = missing
            continue
        seeds = [x["config"]["seed"] for x in reports]
        if seeds != list(range(base + 1, base + 1 + len(reports))):
            diff(f"{prefix}-NN.json: seeds {seeds[:3]}..., the plan's are {base + 1} on")
        pooled = pool(reports, v)
        d = decides(pooled, measure)
        r[key] = {**pooled, "decides": d, "passes": rule(d)}
        job = os.path.join(out, f"{key}.json")
        if os.path.exists(job) and load(job).get("passes") != r[key]["passes"]:
            diff(f"{key}.json: the job's reading differs")
    return r


def stage2(out: str, plan: dict, stage1_out: str | None) -> dict:
    st = plan["stage2"]
    r = match_stage(out, plan, st, lambda d: d["z"] >= st["gate"]["pass_z"])
    diff = r["differences"].append
    runs = st["lbr"]["chunks"]
    for key, prefix, settings, job in (("g2", "compare", st["lbr"]["settings"], "g2.json"),
                                       ("g3_lbr", "compare-fresh", st["repeat"]["lbr"], "g3.json")):
        rows = compares(out, prefix, settings, runs)
        r[key] = {"settings": rows}
        if all("missing" not in x for x in rows.values()):
            # G2: below 0 on both settings; section 8 stops the line if LBR wins more at +2.5.
            r[key]["passes"] = all(x["bb_per_100"] < st["g2"]["below"] for x in rows.values())
            r[key]["lbr_wins_more"] = any(x["z"] >= 2.5 for x in rows.values())
            job = os.path.join(out, job)
            if os.path.exists(job) and load(job).get("passes") != r[key]["passes"]:
                diff(f"{os.path.basename(job)}: the job's reading differs")
    ab = st["reported"]["against_blueprint"]
    missing, reports = chunks(out, "blueprint", ab["chunks"])
    r["against_blueprint"] = missing or {**pool(reports, "search")}
    g1 = r.get("gate", {}).get("passes")
    g2 = r["g2"].get("passes")
    g3 = r.get("repeat", {}).get("passes") and r["g3_lbr"].get("passes")
    r["promotion"] = bool(g1 and g2 and g3)
    if g1 is False:
        est = r["gate"]["decides"]["bb_per_100"]
        drop = None
        if stage1_out and os.path.exists(os.path.join(stage1_out, "stage1.json")):
            drop = (load(os.path.join(stage1_out, "stage1.json")).get("curve") or {}).get("drop")
        if est <= 0:
            r["next"] = "stop the value-network line: G1 failed at or below 0"
        elif drop is not None and drop >= plan["stage1_plus"]["loss_drop"]:
            r["next"] = "Stage 1+ (proposed: G1 failed with a positive estimate and the curve is steep)"
        else:
            r["next"] = "G1 failed with a positive estimate; Stage 1+'s rule " + (
                "needs Stage 1's learning curve (--stage1)" if drop is None else "does not call for it")
    if r["g2"].get("lbr_wins_more"):
        r["next"] = "stop the value-network line: LBR wins more against V at z >= +2.5"
    return r


def stage3(out: str, plan: dict) -> dict:
    s3 = plan["stage3"]
    st = {"pilot": s3["pilot"], "size": s3["size"], "gate": s3["gate"], "repeat": s3["repeat"]}
    g = s3["gate"]
    r = {"differences": []}
    o3_path = os.path.join(out, "o3.jsonl")
    if os.path.exists(o3_path):
        with open(o3_path, encoding="utf-8") as f:
            lines = [json.loads(x) for x in f if x.strip()]
        d = paired([x["r"] - x["base"] for x in lines])
        r["o3"] = {**d, "passes": d["n"] > 1 and d["z"] < s3["river"]["o3_fail_z"]}
    if os.path.exists(os.path.join(out, "bench.json")) and os.path.exists(os.path.join(out, "bench-base.json")):
        a, b = load(os.path.join(out, "bench.json")), load(os.path.join(out, "bench-base.json"))
        r["o4"] = {"turn_p95_ms": a["turn"]["decision_ms_p95"], "base_turn_p95_ms": b["turn"]["decision_ms_p95"],
                   "passes": a["turn"]["decision_ms_p95"] < b["turn"]["decision_ms_p95"]}
    m = match_stage(out, plan, st, lambda d: d["bb_per_100"] - g["z"] * d["se"] > g["bar_bb_per_100"])
    r["differences"] += m.pop("differences")
    r.update(m)
    runs = plan["stage2"]["lbr"]["chunks"]
    for key, prefix, settings in (("lbr", "compare", plan["stage2"]["lbr"]["settings"]),
                                  ("repeat_lbr", "compare-fresh", s3["repeat"]["lbr"])):
        rows = compares(out, prefix, settings, runs)
        r[key] = {"settings": rows}
        if all("missing" not in x for x in rows.values()):
            r[key]["fails"] = any(x["z"] >= s3["lbr"]["fail_z"] for x in rows.values())
    ok = [r.get("o3", {}).get("passes"), r.get("o4", {}).get("passes"), r.get("gate", {}).get("passes"),
          r.get("lbr", {}).get("fails") is False, r.get("repeat", {}).get("passes"),
          r.get("repeat_lbr", {}).get("fails") is False]
    r["passes"] = all(x is True for x in ok)
    return r


def main(argv) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stage", type=int, choices=(1, 2, 3))
    p.add_argument("out")
    p.add_argument("--plan", default=os.path.join(HERE, "phase9.json"))
    p.add_argument("--stage1", help="Stage 1's OUT, for Stage 1+'s rule after G1")
    a = p.parse_args(argv)
    out = os.path.expanduser(a.out)
    plan = load(a.plan)
    plan["_sha256"] = sha256_file(a.plan)
    if a.stage == 1:
        r = stage1(out, plan)
        md = stage1_md(r, plan)
    elif a.stage == 2:
        r = stage2(out, plan, a.stage1)
        md = "# Phase 9, Stage 2, read again\n\n```\n" + json.dumps(r, indent=1) + "\n```\n"
    else:
        r = stage3(out, plan)
        md = "# Phase 9, Stage 3, read again\n\n```\n" + json.dumps(r, indent=1) + "\n```\n"
    if r["differences"]:
        md += "\n**The job's decisions differ from the rules:**\n\n" + "".join(f"- {d}\n" for d in r["differences"])
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1)
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(md)
    return 1 if r["differences"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

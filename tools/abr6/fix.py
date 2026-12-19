"""ABR6's fix (docs/research/runs/s0/abr6/PREREG_FIX.md): the screen of candidate arms on
development seeds (never counted), the counted Leduc runs, and their reading.

    python -m tools.abr6.fix screen --root OUT --stage 1 [--workers 4]   # never counted
    python -m tools.abr6.fix summary --root OUT                         # a screen's runs
    python -m tools.abr6.fix leduc --root OUT [--workers 4]             # the counted check
    python -m tools.abr6.fix lab --root OUT --lab LAB [--workers 4]     # the lab rerun
    python -m tools.abr6.fix report --root OUT [--json results.json] [--md results.md]

Every run is tools/abr6/train.py with a configuration file written into OUT; the queue is
tools/abr6/campaign.py's (a job is skipped when its result is there). The counted runs are named
as the original campaign names them, so tools/abr6/report.py reads them (with the fix's seeds);
the lab rerun adds T2's wide-t runs on the same files and seeds (`t2-` names), reported beside.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from dataclasses import replace
from typing import Dict, List

from tools.abr6 import report, spec
from tools.abr6.campaign import BIN, Job, lab_name, run

# ------------------------------------------------------------------------- the arms

# The candidate arms (PREREG_FIX section 3), each a change to L2 (spec.LEDUC).
ARMS: Dict[str, spec.Config] = {
    # the registered learner, the control
    "base": replace(spec.LEDUC, name="base"),
    # arm 1: the exploring decision learned from, weight w = clip(pi_old / mu, floor, 1)
    "learn-w1": replace(spec.LEDUC, name="learn-w1", explore_learn=True, explore_floor=1.0),
    "learn-is": replace(spec.LEDUC, name="learn-is", explore_learn=True, explore_floor=0.0),
    # arm 1, asymmetric: the floor only where the explored action did better than the policy's
    # value (stage 1: a floor on worse actions drives abandoned logits down without end)
    "learn-up": replace(spec.LEDUC, name="learn-up", explore_learn=True, explore_floor=1.0,
                        explore_floor_down=0.0),
    "learn-up-0.25": replace(spec.LEDUC, name="learn-up-0.25", explore_learn=True,
                             explore_floor=0.25, explore_floor_down=0.0),
    # the floor annealed (stage 2: a constant floor of 1 learns more but keeps mass on worse
    # actions): to 0 at the run's end, or at its middle
    "learn-up-anneal": replace(spec.LEDUC, name="learn-up-anneal", explore_learn=True,
                               explore_floor=1.0, explore_floor_down=0.0, explore_floor_end=1.0),
    "learn-up-anneal-half": replace(spec.LEDUC, name="learn-up-anneal-half", explore_learn=True,
                                    explore_floor=1.0, explore_floor_down=0.0,
                                    explore_floor_end=0.5),
    # arm 2: an entropy floor
    "floor-0.01": replace(spec.LEDUC, name="floor-0.01", entropy_floor=0.01),
    "floor-0.03": replace(spec.LEDUC, name="floor-0.03", entropy_floor=0.03),
}

# The screen's development seeds (PREREG_FIX section 3; never counted).
DEV_SEEDS = (1300562, 1300563, 1300564, 1300565, 1300566, 1300567, 1300568, 1300569, 1300570,
             1300575, 1300576, 1300577, 1300578, 1300579, 1300580)

# The screen's stages: (arms, strategies, seeds, length).
STAGES = {
    1: (("base", "learn-w1", "learn-is", "floor-0.01", "floor-0.03"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    2: (("learn-up", "learn-up-0.25"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    3: (("learn-up-anneal", "learn-up-anneal-half"),
        ("call", "pilot-es-mccfr-1e4", "pilot-dirichlet"), DEV_SEEDS[:1], 2 ** 22),
    # arm 3 (length): the registered length against pilot ES-MCCFR 10^4
    4: (("base", "learn-up-anneal"), ("pilot-es-mccfr-1e4",), DEV_SEEDS[1:2], 2 ** 24),
    # the chosen arm on the five strategies at the registered length (development seeds)
    5: (("learn-up-anneal",), tuple(spec.LEDUC_STRATEGIES), DEV_SEEDS[2:3], 2 ** 24),
    6: (("learn-up-anneal",), ("es-mccfr", "pilot-dirichlet"), DEV_SEEDS[3:4], 2 ** 24),
}


def config_file(root: str, cfg: spec.Config) -> str:
    path = os.path.join(root, "configs", f"{cfg.name}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(cfg.to_dict(), f, indent=1, sort_keys=True)
        f.write("\n")
    return path


def leduc_job(root: str, cfg: spec.Config, strategy: str, seed: int, length: int) -> Job:
    name = f"{cfg.name}-{strategy}-{seed}-{length}"
    out = os.path.join(root, name)
    cmd = [sys.executable, "-m", "tools.abr6.train", "leduc", "--strategy", strategy,
           "--seed", str(seed), "--length", str(length), "--every", str(max(length // 16, 1)),
           "--config", config_file(root, cfg), "--out", out]
    return Job(name, cmd, os.path.join(out, "done.json"))


def stage_jobs(root: str, stage: int) -> List[Job]:
    arms, strategies, seeds, length = STAGES[stage]
    return [leduc_job(root, ARMS[a], s, seed, length)
            for a in arms for s in strategies for seed in seeds]


# --------------------------------------------------------------------- the counted runs

def counted_leduc_jobs(root: str) -> List[Job]:
    """The check (PREREG_FIX section 5): L3 on the five strategies x the fix's three seeds, and
    the reported strategy on the first, at the registered length."""
    conf = config_file(root, spec.LEDUC_FIX)
    runs = [(n, s) for n in spec.LEDUC_STRATEGIES for s in spec.FIX_LEDUC_SEEDS]
    runs += [(n, spec.FIX_LEDUC_SEEDS[0]) for n in spec.LEDUC_REPORTED]
    jobs = []
    for name, seed in runs:
        out = os.path.join(root, f"leduc-{name}-{seed}")
        jobs.append(Job(f"leduc-{name}-{seed}", [
            sys.executable, "-m", "tools.abr6.train", "leduc", "--strategy", name,
            "--seed", str(seed), "--length", str(spec.LEDUC_LENGTH), "--every",
            str(spec.LEDUC_EVERY), "--config", conf, "--out", out], os.path.join(out, "done.json")))
    return jobs


def counted_lab_jobs(root: str, lab: str, threads: int) -> List[Job]:
    """The lab rerun (PREREG_FIX section 7): T3 on both files with wide-t (decides) and menu,
    T2 with wide-t beside it (reported), each final policy evaluated sampled and greedy, LBR6
    fcpa6 and LBR6-wide-T, BR6; the original's names (campaign.lab_jobs), the fix's seeds."""
    jobs = []
    t3, t2 = config_file(root, spec.TABLE_FIX), config_file(root, spec.TABLE)
    for f in spec.LAB_FILES:
        target = f"blueprint:{os.path.join(lab, f)}"
        trainings = [("", g, t3) for g in spec.LAB_GRIDS] + [("t2-", "wide-t", t2)]
        for prefix, g, conf in trainings:
            name = f"{prefix}table-{g}-{lab_name(f)}"
            out = os.path.join(root, name)
            jobs.append(Job(name, [
                sys.executable, "-m", "tools.abr6.train", "table", "--against", target, "--grid",
                g, "--seed", str(spec.FIX_TABLE_SEED), "--length", str(spec.TABLE_LENGTH),
                "--every", str(spec.TABLE_EVERY), "--config", conf, "--out", out],
                os.path.join(out, "done.json")))
            for pick in ("sample", "greedy"):
                ev = os.path.join(root, f"{prefix}eval-{g}-{lab_name(f)}-{pick}")
                jobs.append(Job(os.path.basename(ev), [
                    os.path.join(BIN, "abr6"), "eval", "--policy",
                    os.path.join(out, "policy-16.json"), "--against", target, "--grid", g,
                    "--deals", str(spec.EVAL_DEALS), "--seed", str(spec.FIX_EVAL_SEED),
                    "--threads", str(threads), "--pick", pick, "--out", ev + ".json",
                    "--deal-rows", ev + ".csv"], ev + ".json", after=[name], threads=threads))
        for settings, deals in (("fcpa6", spec.LBR6_FCPA6_DEALS),
                                ("wide-t", spec.LBR6_WIDE_T_DEALS)):
            o = os.path.join(root, f"lbr6-{settings}-{lab_name(f)}")
            jobs.append(Job(os.path.basename(o), [
                os.path.join(BIN, "lbr6"), "--against", target, "--settings", settings,
                "--deals", str(deals), "--seed", str(spec.FIX_LBR6_SEED), "--threads",
                str(threads), "--out", o + ".json", "--deal-rows", o + ".csv"], o + ".json",
                threads=threads))
        o = os.path.join(root, f"br6-{lab_name(f)}.jsonl")
        jobs.append(Job(f"br6-{lab_name(f)}", [
            os.path.join(BIN, "examples", "six_max_lab"), "respond", "--file",
            os.path.join(lab, f), "--stages", str(spec.BR6_ITERATIONS), "--threads", str(threads),
            "--seed", str(spec.FIX_BR6_SEED), "--value-hands", str(spec.BR6_VALUE_HANDS),
            "--value-seed", str(spec.FIX_BR6_VALUE_SEED)], o, threads=threads))
    # The training runs first (one core each), then the matches.
    return [j for j in jobs if "table-" in j.name] + [j for j in jobs if "table-" not in j.name]


def t2_beside(root: str) -> dict:
    """T2's wide-t runs beside T3's on the same files and deals (reported): each file's values
    and T3 - T2, paired by deal."""
    out = {}
    for pick in ("sample", "greedy"):
        for f in report.FILES:
            a = os.path.join(root, f"eval-wide-t-{f}-{pick}.csv")
            b = os.path.join(root, f"t2-eval-wide-t-{f}-{pick}.csv")
            if os.path.exists(a) and os.path.exists(b):
                p = report.paired(a, b, "all_in_equity")
                out[f"{f} {pick}"] = {"T3": p["1M"], "T2": p["16M"], "T3 - T2": p["D"],
                                      "correlation": p["correlation"]}
        c = [os.path.join(root, f"t2-eval-wide-t-{f}-{pick}.csv") for f in report.FILES]
        if all(os.path.exists(x) for x in c):
            p = report.paired(c[0], c[1], "all_in_equity")
            out[f"T2 D {pick}"] = {"1M": p["1M"], "16M": p["16M"], "D": p["D"],
                                   "z": p["D"][0] / p["D"][1] if p["D"][1] else math.nan}
    out["training"] = {f"t2-wide-t-{f}": t2_training(root, f) for f in report.FILES}
    return out


def t2_training(root: str, f: str):
    run_dir = os.path.join(root, f"t2-table-wide-t-{f}")
    if not os.path.exists(os.path.join(run_dir, "done.json")):
        return None
    cps = report.checkpoints(run_dir)
    return {"curve": [(c["k"], c["t"], c.get("train_bb_per_100")) for c in cps]}


def fix_report(root: str) -> dict:
    return {"leduc": report.leduc(root, spec.FIX_LEDUC_SEEDS), "lab": report.lab(root),
            "t2_beside": t2_beside(root)}


def fix_markdown(res: dict) -> str:
    md = report.markdown(res)
    T = res["t2_beside"]
    rows = ["\n## T2 beside T3 (wide-t, reported)\n", "| Match | T3 | T2 | T3 - T2 (paired) |",
            "| --- | ---: | ---: | ---: |"]
    for k, x in T.items():
        if k.startswith("1M") or k.startswith("16M"):
            rows.append(f"| {k} | {report.fmt(*x['T3'])} | {report.fmt(*x['T2'])} | "
                        f"{report.fmt(*x['T3 - T2'])} |")
    for k in ("T2 D sample", "T2 D greedy"):
        if k in T:
            x = T[k]
            rows.append(f"\n{k}: 1M {report.fmt(*x['1M'])}, 16M {report.fmt(*x['16M'])}, "
                        f"D {report.fmt(*x['D'])} (z {x['z']:.1f}).")
    for k, t in T["training"].items():
        if t:
            rows.append(f"\n{k} training bb/100 by checkpoint: " + ", ".join(
                f"{c[2]:.0f}" for c in t["curve"] if c[2] is not None))
    return md + "\n".join(rows) + "\n"


# ------------------------------------------------------------------------- reading

def read_run(out: str) -> dict:
    with open(os.path.join(out, "metrics.jsonl")) as f:
        rows = [json.loads(ln) for ln in f if ln.strip()]
    cps = [r for r in rows if r["kind"] == "checkpoint"]
    with open(os.path.join(out, "manifest.json")) as f:
        man = json.load(f)
    last = cps[-1]
    ref = man["target"]["reference"]
    a, v, b = last["values"], ref["values"], ref["br_values"]
    return {"run": os.path.basename(out), "config": man["config"]["name"],
            "strategy": man["target"]["strategy"], "seed": man["seed"], "t": last["t"],
            "ratio": last["ratio"], "greedy_ratio": last["greedy_ratio"],
            "shortfall": sum(bp - ap for bp, ap in zip(b, a)),
            "curve": [round(c["ratio"], 4) for c in cps], "cpu_hours": last["cpu_s"] / 3600.0}


def summarize(root: str) -> List[dict]:
    out = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if os.path.exists(os.path.join(d, "done.json")):
            out.append(read_run(d))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("screen")
    s.add_argument("--root", required=True)
    s.add_argument("--stage", type=int, required=True, choices=sorted(STAGES))
    s.add_argument("--workers", type=int, default=4)
    r = sub.add_parser("summary")
    r.add_argument("--root", required=True)
    r.add_argument("--json")
    c = sub.add_parser("leduc")
    c.add_argument("--root", required=True)
    c.add_argument("--workers", type=int, default=4)
    b = sub.add_parser("lab")
    b.add_argument("--root", required=True)
    b.add_argument("--lab", required=True, help="the directory of the lab files")
    b.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("report")
    p.add_argument("--root", required=True)
    p.add_argument("--json")
    p.add_argument("--md")
    a = ap.parse_args(argv)
    os.makedirs(a.root, exist_ok=True)
    if a.cmd == "report":
        res = fix_report(a.root)
        md = fix_markdown(res)
        print(md)
        if a.json:
            with open(a.json, "w") as f:
                json.dump(res, f, indent=1)
                f.write("\n")
        if a.md:
            with open(a.md, "w") as f:
                f.write(md)
        return 0
    if a.cmd == "summary":
        rows = summarize(a.root)
        for x in rows:
            print(f"{x['run']:50s} ratio {x['ratio']:.4f} greedy {x['greedy_ratio']:.4f} "
                  f"short {x['shortfall']:.3f} curve {x['curve'][1::3]} cpu {x['cpu_hours']:.2f}")
        if a.json:
            with open(a.json, "w") as f:
                json.dump(rows, f, indent=1)
                f.write("\n")
        return 0

    def log(line: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {line}"
        print(line, flush=True)
        with open(os.path.join(a.root, "campaign.log"), "a") as f:
            f.write(line + "\n")
    if a.cmd == "leduc":
        jobs = counted_leduc_jobs(a.root)
    elif a.cmd == "lab":
        jobs = counted_lab_jobs(a.root, a.lab, a.workers)
    else:
        jobs = stage_jobs(a.root, a.stage)
    return run(jobs, a.workers, a.root, log)


if __name__ == "__main__":
    sys.exit(main())

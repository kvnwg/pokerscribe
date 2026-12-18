"""N1's reads (docs/research/runs/n1/PREREG.md, sections 10 to 12), each written to a JSON file
under docs/research/runs/n1/results/ and printed:

    python -m tools.n1.read pf                       # 11.1: the push-or-fold gates
    python -m tools.n1.read screen                   # 10: the screen's matches and ranking
    python -m tools.n1.read pilot --form ff          # 12: the A/A pilot at the form's N_e (Addendum 1)
    python -m tools.n1.read gate-h2h --form ff       # 11.2, condition 1 (and the decision speed)
    python -m tools.n1.read gate-lbr --form ff       # 11.2, condition 2, for the seeds that passed 1
    python -m tools.n1.read gate --form ff           # 11.2: the gate's verdict from the two

Matches run with the program policynet (`engine/crates/policynet`); a read already written is
not run again (delete its file to run it again, which a pre-registered read never does).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import subprocess
import sys
from typing import Dict, List, Optional

from tools.n1 import flags
from tools.n1.queue import PLAN, RESULTS, load_plan
from tools.n1.spec import FULL_T, GAMES, GATE_H2H_DEALS, PF_TARGET, SCREEN_H2H_DEALS, SCREEN_H2H_DEALS_N, SCREEN_SEEDS
from tools.n1.train import POLICYNET, read_metrics

TE_FACTOR = 2.97          # section 12
H2H_BOUND = -10.0         # section 11.2, condition 1
SETTINGS = ("fcpa14", "b56_14")


def write(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def load(path: str):
    with open(path) as f:
        return json.load(f)


def policynet(args: List[str]) -> List[dict]:
    out = subprocess.run([POLICYNET] + args, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"policynet {' '.join(args)}: {out.stderr.strip()}")
    return [json.loads(ln) for ln in out.stdout.splitlines() if ln.startswith("{")]


def checkpoints(run: str) -> List[dict]:
    return [r for r in read_metrics(run) if r["kind"] == "checkpoint"]


def run_dir(kind: str, game: str, form: str, seed: int) -> str:
    return os.path.join(RESULTS, kind, game, f"{form}-{seed}")


def final_mixture(run: str) -> str:
    """The candidate: the late linear mixture at the run's last scored checkpoint (A, or where
    the cap stopped it)."""
    k = checkpoints(run)[-1]["k"]
    return os.path.join(run, f"mixture-{k}.json")


def run_summary(run: str, target: float, floor: Optional[float]) -> dict:
    ck = checkpoints(run)
    done = load(os.path.join(run, "done.json"))
    last_k = ck[-1]["k"]
    return {"run": os.path.relpath(run, RESULTS), "status": done["status"], "t": done["t"],
            "length": done["length"], "cpu_hours": done["cpu_hours"], "final_k": last_k,
            "E": [c["E"] for c in ck], "H": [c["H"] for c in ck],
            "flags": flags.run_flags(ck, "E", "H", target, floor),
            "progress": flags.progress(ck, "E", 16, target, floor),
            "interrupted": os.path.exists(os.path.join(run, "interrupted.json")),
            "final": ck[-1]}


# ------------------------------------------------------------------ push-or-fold (11.1)

def read_pf(plan: dict) -> dict:
    from tools.n1.pushfold import game as pf_game, interpolate  # noqa: PLC0415
    out = {}
    for g in ("pf20", "pf10"):
        runs = [run_summary(run_dir("gate", g, "ff", s), PF_TARGET, None) for s in GAMES[g].gate_seeds]
        finals = [r["final"]["E"] for r in runs]
        med = statistics.median(finals)
        gf = flags.gate_flags([r["flags"] for r in runs])
        floor_table = plan[g].get("floor_table") or pf_game(g).floor_table()
        tau = plan[g]["alpha_end"] * plan[g]["sigma_m_chips"] / 100.0
        out[g] = {"median_exploitability": med, "target": PF_TARGET, "flags": gf,
                  "passes": med <= PF_TARGET and not any(gf.values()),
                  "aqre_floor_at_tau": interpolate(floor_table, tau), "tau_bb": tau,
                  "equilibrium": pf_game(g).equilibrium(),
                  "seeds": [{"seed": s, **{k: r[k] for k in ("status", "t", "cpu_hours", "flags", "progress",
                                                               "interrupted")},
                             "mixture": r["final"]["E"], "last_iterate": r["final"]["last_exploitability"],
                             "linear_average": r["final"].get("avg_linear"),
                             "mixture_entropy": r["final"]["H"], "value_sb": r["final"]["value_sb"]}
                            for s, r in zip(GAMES[g].gate_seeds, runs)]}
    write(os.path.join(RESULTS, "gate", "pf_read.json"), out)
    return out


# ------------------------------------------------------------------ the screen (10)

def h2h(candidate: str, game: str, blueprint: str, deals: int, seed: int, threads: int,
        latency: bool = False) -> dict:
    args = ["h2h", "--candidate", candidate, "--game", game, "--opponent", blueprint,
            "--deals", str(deals), "--seed", str(seed), "--threads", str(threads)]
    if latency:
        args.append("--latency")
    return policynet(args)[-1]


def read_screen(plan: dict, game: str, threads: int) -> dict:
    path = os.path.join(RESULTS, "screen", game, "screen_read.json")
    if os.path.exists(path):
        return load(path)
    bp = plan[game]["blueprint"]
    forms = {}
    for form in ("ff", "tf"):
        rows = []
        for s in SCREEN_SEEDS[form]:
            run = run_dir("screen", game, form, s)
            r = run_summary(run, FULL_T, FULL_T)
            m = h2h(final_mixture(run), game, bp, SCREEN_H2H_DEALS_N, SCREEN_H2H_DEALS, threads)
            last = h2h(os.path.join(run, f"ckpt-{r['final_k']}.psnet"), game, bp, SCREEN_H2H_DEALS_N,
                       SCREEN_H2H_DEALS, threads)
            rows.append({"seed": s, "h2h": m, "last_iterate_h2h": last,
                         **{k: r[k] for k in ("status", "t", "cpu_hours", "flags", "progress", "interrupted",
                                              "E", "H")}})
        broken = all(x["flags"]["nan"] or x["flags"]["collapses"] for x in rows)
        forms[form] = {"runs": rows, "mean_bb_per_100": statistics.mean(x["h2h"]["bb_per_100"] for x in rows),
                       "both_broken": broken}
    rank = sorted(forms, key=lambda f: (forms[f]["both_broken"], -forms[f]["mean_bb_per_100"]))
    out = {"forms": forms, "winner": rank[0], "rule": "section 10: a form whose two runs both raise a NaN or "
           "collapse ranks below; otherwise the higher mean result over its two seeds"}
    write(path, out)
    return out


# ------------------------------------------------------------------ LBR (11.2, 12)

def lbr(strategy: str, setting: str, hands: int, seed: int, threads: int, deals_dir: str, label: str,
        game: str = "hu20") -> dict:
    return policynet(["lbr", "--strategy", strategy, "--game", game, "--settings", setting, "--hands", str(hands),
                      "--seed", str(seed), "--threads", str(threads), "--deals", deals_dir, "--label", label])[-1]


def n_e_of(plan: dict, game: str, form: str) -> Dict[str, int]:
    """Addendum 1, A1.5: the exploiter hand counts of the gate's form, per setting."""
    return plan[game]["n_e"][form]


def read_pilot(plan: dict, game: str, form: str, threads: int) -> dict:
    path = os.path.join(RESULTS, "pilot", game, "pilot.json")
    if os.path.exists(path):
        return load(path)
    bp = plan[game]["blueprint"]
    n_e = n_e_of(plan, game, form)
    out = {"form": form}
    d = os.path.join(RESULTS, "pilot", game)
    for e in SETTINGS:
        runs = [lbr("blueprint:" + bp, e, n_e[e], s, threads, d, "blueprint") for s in GAMES[game].pilot_deals]
        se_aa = math.hypot(runs[0]["std_err"], runs[1]["std_err"])
        out[e] = {"hands": n_e[e], "runs": runs, "se_aa": se_aa, "te": TE_FACTOR * se_aa,
                  "per_hand_sd": [r["std_err"] * math.sqrt(r["hands"]) for r in runs],
                  "core_hours": [r.get("cpu_seconds", r["seconds"] * threads) / 3600.0 for r in runs]}
    write(path, out)
    return out


# ------------------------------------------------------------------ the gate (11.2)

def read_gate_h2h(plan: dict, game: str, form: str, threads: int) -> dict:
    path = os.path.join(RESULTS, "gate", game, "h2h_read.json")
    if os.path.exists(path):
        return load(path)
    bp = plan[game]["blueprint"]
    seeds = []
    for i, s in enumerate(GAMES[game].gate_seeds):
        run = run_dir("gate", game, form, s)
        r = run_summary(run, FULL_T, FULL_T)
        # The first seed's match is played on one thread with every decision timed (the
        # decision speed, reported, never a gate).
        m = h2h(final_mixture(run), game, bp, GATE_H2H_DEALS, GAMES[game].h2h_deals,
                1 if i == 0 else threads, latency=(i == 0))
        last = h2h(os.path.join(run, f"ckpt-{r['final_k']}.psnet"), game, bp, GATE_H2H_DEALS,
                   GAMES[game].h2h_deals, threads)
        lower = m["bb_per_100"] - 1.96 * m["se"]
        seeds.append({"seed": s, "h2h": m, "lower_bound": lower, "passes_h2h": lower > H2H_BOUND,
                      "last_iterate_h2h": last,
                      **{k: r[k] for k in ("status", "t", "cpu_hours", "flags", "progress", "interrupted", "E", "H")}})
    gf = flags.gate_flags([x["flags"] for x in seeds])
    out = {"form": form, "seeds": seeds, "flags": gf}
    write(path, out)
    return out


def read_gate_lbr(plan: dict, game: str, form: str, threads: int, all_seeds: bool = False) -> dict:
    """Section 11.2: the exploiter condition for each seed that passed the head-to-head, in seed
    order; once two seeds have failed the gate, the rest only if all_seeds (reported, never
    judged)."""
    path = os.path.join(RESULTS, "gate", game, "lbr_read.json")
    prior = load(path) if os.path.exists(path) else {"seeds": {}, "blueprint": {}}
    hh = load(os.path.join(RESULTS, "gate", game, "h2h_read.json"))
    pilot = load(os.path.join(RESULTS, "pilot", game, "pilot.json"))
    bp = plan[game]["blueprint"]
    n_e = n_e_of(plan, game, form)
    assert pilot.get("form") == form, "the pilot ran at another form's hand counts"
    d = os.path.join(RESULTS, "gate", game, "lbr")
    lbr_seed = GAMES[game].lbr_deals
    for e in SETTINGS:
        if e not in prior["blueprint"]:
            prior["blueprint"][e] = lbr("blueprint:" + bp, e, n_e[e], lbr_seed, threads, d, "blueprint")
            write(path, prior)
    failed = 0
    for row in hh["seeds"]:
        s = str(row["seed"])
        if not row["passes_h2h"]:
            failed += 1
            continue
        if failed >= 2 and not all_seeds:
            continue
        res = prior["seeds"].get(s, {})
        for e in SETTINGS:
            if e in res:
                continue
            run = run_dir("gate", game, form, int(s))
            c = lbr(final_mixture(run), e, n_e[e], lbr_seed, threads, d, f"{form}-{s}")
            diff = policynet(["minus", c["deals_file"], prior["blueprint"][e]["deals_file"]])[-1]
            te = pilot[e]["te"]
            res[e] = {"candidate": c, "delta": diff["difference"], "se": diff["se"], "te": te,
                      "passes": diff["difference"] + 1.96 * diff["se"] < te}
            prior["seeds"][s] = res
            write(path, prior)
        if not all(res[e]["passes"] for e in SETTINGS):
            failed += 1
    write(path, prior)
    return prior


def read_gate(game: str) -> dict:
    hh = load(os.path.join(RESULTS, "gate", game, "h2h_read.json"))
    lb = load(os.path.join(RESULTS, "gate", game, "lbr_read.json"))
    seeds = []
    for row in hh["seeds"]:
        s = str(row["seed"])
        ex = lb["seeds"].get(s)
        exploit = None if ex is None or any(e not in ex for e in SETTINGS) else all(ex[e]["passes"] for e in SETTINGS)
        seeds.append({"seed": row["seed"], "h2h": row["passes_h2h"], "exploiter": exploit,
                      "passes": bool(row["passes_h2h"] and exploit)})
    n_pass = sum(x["passes"] for x in seeds)
    out = {"seeds": seeds, "flags": hh["flags"], "passing_seeds": n_pass,
           "passes": n_pass >= 2 and not any(hh["flags"].values())}
    write(os.path.join(RESULTS, "gate", game, "gate_read.json"), out)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["pf", "screen", "pilot", "gate-h2h", "gate-lbr", "gate"])
    ap.add_argument("--game", default="hu20")
    ap.add_argument("--form", choices=["ff", "tf"])
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--all-seeds", action="store_true", help="gate-lbr: also the seeds after the gate failed")
    ap.add_argument("--plan", default=PLAN)
    a = ap.parse_args(argv)
    plan = load_plan(a.plan)
    if a.what == "pf":
        out = read_pf(plan)
    elif a.what == "screen":
        out = read_screen(plan, a.game, a.threads)
    elif a.what == "gate":
        out = read_gate(a.game)
    else:
        if not a.form:
            ap.error(f"{a.what} needs --form")
        if a.what == "pilot":
            out = read_pilot(plan, a.game, a.form, a.threads)
        else:
                out = (read_gate_h2h if a.what == "gate-h2h" else read_gate_lbr)(
                plan, a.game, a.form, a.threads, *([a.all_seeds] if a.what == "gate-lbr" else []))
    print(json.dumps(out, indent=1, sort_keys=True)[:20000])
    return 0


if __name__ == "__main__":
    sys.exit(main())

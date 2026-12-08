"""Reads one launch of S1b's full run (tools/s1b_launch/job.py) from its downloaded results:
every condition's shards merged with the existing tools (tools/shards.py for the tables, LBR6's
deal rows and the arena's rows; tools/b0_arena.py's pool_reports for the B0 arena), then the
phase's reading as PLAN.md fixes it (``docs/research/runs/s1b/launch/PLAN.md``, "Reading").

    python -m tools.s1b_launch.read --config gate.json --results DIR [--out reading.json]

- **bench**: CPU seconds a deal or hand by condition, the private memory's peak, and the
  exploiters' per-deal sds, unpaired and paired (C's rows minus R0-P's, the same deals): what
  make_config.py sizes the later launches with. Nothing here is a result.
- **loo**: for each component left out (N, the multiway search, the preflop search with S_pf),
  C minus C-x at the training tables (the "replayed 6 times" figure, pooled) and on LBR6-wide-T
  (what wide-T wins against C-x minus against C, paired by deal, all-in equity), in each run.
  KEEP when every figure is above 0 in both runs, DROP when none is, REFER (to Kevin) otherwise.
- **gate**: each gated condition in the run and the repeat. C among five B0 (z >= 2.5); C
  against B0 at the held-out tables pooled (z >= 2.5); C among five Mark 3 (z >= 2.5); for each
  exploiter e, delta e = what e wins against C minus against R0-P (all-in equity, deal rows),
  passing when delta e + 1.96 SE < Te, SE unpaired as registered (paired beside it, and R's
  figure beside R0-P's). PASS only if every gated condition passes in both runs. Reported: C
  against R0 at every table, the arena under rake K1, the decision speed.
- **Per-table regressions** (AMENDMENT.md section 5), in every leave-one-out (C against C-x) and
  in C against R0: a table triggers when x_t - 1.96 SE_t < -2 in either run; the two runs pooled
  (their mean, SE sqrt(SE_1^2 + SE_2^2) / 2) then rule it out (lower bound at least -2),
  confirm it (upper bound under -2) or leave it unresolved. Each trigger opens a written
  investigation (``runs/s1b/investigations/``); a confirmed or unresolved one under -2 goes to
  Kevin before any promotion.

Refuses a condition whose shards aren't all there (it names the first missing). Only the
standard library and the repository's tools.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from tools.s1b_launch import job as J  # noqa: E402
import shards as S  # noqa: E402  (tools/shards.py)

Z_GATE = 2.5
REGRESSION = -2.0       # AMENDMENT.md section 5: a table's 95% lower bound under -2 bb/100
TE = {"fcpa6": 10.0, "wide-h": 20.0, "wide-t": 20.0}
SHORT = {"fcpa6": "f", "wide-t": "wt", "wide-h": "wh"}


class Missing(Exception):
    pass


def files(results: str, cfg: dict, cond: str, ext: str) -> List[str]:
    names = [n for n in cfg["run"] if J.condition_of(cfg, n) == cond]
    if not names:
        names = [n for n in J.shard_names(cfg) if J.condition_of(cfg, n) == cond]
    out = []
    for n in names:
        p = os.path.join(results, f"{J.PREFIX}{n}.{ext}")
        if not os.path.exists(os.path.join(results, f"{J.PREFIX}{n}.done.json")) \
                or not os.path.exists(p):
            raise Missing(f"{cond}: shard {n} isn't done ({os.path.basename(p)})")
        out.append(p)
    return out


def z(m: float, se: Optional[float]) -> Optional[float]:
    return m / se if se else None


def merged(results: str, cfg: dict, cond: str, minus: Optional[str] = None) -> dict:
    """A condition's shards put together, by kind."""
    kind = cfg["conditions"][cond]["kind"]
    if kind == "compare":
        return S.merge_tables(files(results, cfg, cond, "json"))
    if kind == "lbr6":
        rows = files(results, cfg, cond, "csv")
        other = files(results, cfg, minus, "csv") if minus else ()
        return S.merge_lbr6(sorted(rows, key=first_deal), files(results, cfg, cond, "json"),
                            sorted(other, key=first_deal))
    if kind == "table-match":
        return S.merge_arena(files(results, cfg, cond, "rows"))
    if kind == "b0arena":
        import b0_arena
        reports = []
        for p in files(results, cfg, cond, "json"):
            with open(p) as f:
                reports.append(json.load(f))
        pooled = b0_arena.pool_reports(reports)
        one = next(r for r in pooled["results"] if r["index"] == 1)  # C, at one place of six
        return {"agent": one["agent"], "deals": pooled["deals"], "bb100": one["bb_per_100"],
                "se": one["se"], "z": one["z"], "plain_se": one.get("plain_se"),
                "aivat": one.get("aivat"), "rake_paid_bb100": one.get("rake_paid_bb_per_100"),
                "illegal_actions": one.get("illegal_actions")}
    if kind == "latency":
        (p,) = files(results, cfg, cond, "json")
        with open(p) as f:
            return json.load(f)
    raise ValueError(kind)


def regressions(runs: List[dict]) -> dict:
    """AMENDMENT.md section 5 over one comparison's tables: ``runs`` is each run's
    ``{table: {"bb100", "se"}}``."""
    out = {}
    for t in sorted(set().union(*runs)):
        rows = [r.get(t) for r in runs]
        fired = any(x and x["se"] is not None and x["bb100"] - 1.96 * x["se"] < REGRESSION
                    for x in rows)
        row = {"runs": rows, "triggered": fired}
        if fired and all(x and x["se"] is not None for x in rows):
            m = sum(x["bb100"] for x in rows) / len(rows)
            se = math.sqrt(sum(x["se"] ** 2 for x in rows)) / len(rows)
            row["pooled"] = {"bb100": m, "se": se}
            row["status"] = ("ruled out" if m - 1.96 * se >= REGRESSION else
                             "confirmed" if m + 1.96 * se < REGRESSION else "unresolved")
            row["to_kevin"] = row["status"] == "confirmed" or \
                (row["status"] == "unresolved" and m < REGRESSION)
        out[t] = row
    return out


def by_table(m: dict) -> dict:
    return {t: row["replayed"] for t, row in m["tables"].items() if row.get("replayed")}


def first_deal(path: str) -> int:
    """A deal-rows file's first deal (its shard's), so the rows go end to end in order."""
    with open(path) as f:
        f.readline()
        line = f.readline()
    return int(line.split(",", 1)[0]) if line else 0


def figure_of(m: dict, kind: str) -> dict:
    """The deciding figure of a merged condition: bb/100, SE, z."""
    if kind == "compare":
        f = m["all"]["replayed"]
    elif kind == "table-match":
        f = m["main"]
    elif kind == "b0arena":
        f = {"bb100": m["bb100"], "se": m["se"]}
    else:
        f = m["all_in_equity"]
    return {"bb100": f["bb100"], "se": f["se"], "z": z(f["bb100"], f["se"])}


# --- the phases ----------------------------------------------------------------------------------

def read_bench(results: str, cfg: dict) -> dict:
    summary = J.read_json(results, J.SUMMARY)
    if summary is None or not summary.get("complete"):
        raise Missing(f"the bench isn't complete ({J.SUMMARY})")
    out = {"rates": {}, "private_peak_gb": {}, "exploiter_sd": {}}
    for cond, b in summary["by_condition"].items():
        out["rates"][cond] = b.get("cpu_seconds_per_unit")
        out["private_peak_gb"][cond] = (b.get("private_peak_bytes") or 0) / 1e9
    for settings, c, r in (("fcpa6", "bench-fcpa6", "bench-fcpa6-r0"),
                           ("wide-t", "bench-wt", "bench-wt-r0")):
        if c in cfg["conditions"] and r in cfg["conditions"]:
            m = merged(results, cfg, c, minus=r)
            n = m["deals"]
            mr = merged(results, cfg, r)
            sd_c = m["all_in_equity"]["se"] * math.sqrt(n)
            sd_r = mr["all_in_equity"]["se"] * math.sqrt(n)
            sd_d = m["minus"]["all_in_equity"]["se"] * math.sqrt(n)
            te = TE[settings]
            out["exploiter_sd"][settings] = {
                "deals": n, "sd_c": sd_c, "sd_r0": sd_r, "sd_paired": sd_d,
                "deals_unpaired": math.ceil((math.hypot(sd_c, sd_r) * 3.753 / te) ** 2),
                "deals_paired": math.ceil((sd_d * 3.753 / te) ** 2)}
    # The leave-one-out's pilot: C against C-x a hand at the tables (pooled, replayed), and
    # LBR6-wide-T on C-x minus on C a deal; the sds that size the leave-one-out.
    out["loo_sd"] = {}
    for cond in sorted(cfg["conditions"]):
        if cond.startswith("bench-loo-") and cond.endswith("-t"):
            x = cond.split("-")[2]
            t = merged(results, cfg, cond)["all"]
            e = merged(results, cfg, f"bench-loo-{x}-e", minus="bench-wt")
            n = e["deals"]
            out["loo_sd"][x] = {
                "tables": {"hands": t["hands"], "bb100": t["replayed"]["bb100"],
                           "se": t["replayed"]["se"],
                           "sd_hand": t["replayed"]["se"] * math.sqrt(t["hands"])},
                "wide_t": {"deals": n, "bb100": e["minus"]["all_in_equity"]["bb100"],
                           "se": e["minus"]["all_in_equity"]["se"],
                           "sd_deal": e["minus"]["all_in_equity"]["se"] * math.sqrt(n)}}
    out["leaf"] = summary.get("leaf")
    out["pfleaf"] = summary.get("pfleaf")
    return out


def read_loo(results: str, cfg: dict) -> dict:
    out = {"components": {}}
    comps = sorted({c.split("-")[1] for c in cfg["conditions"] if c.startswith("loo")} - {"c"})
    for x in comps:
        runs, tables = [], []
        for run in (1, 2):
            t = f"loo{run}-{x}-t"
            if t not in cfg["conditions"]:
                continue
            mt = merged(results, cfg, t)
            tables.append(by_table(mt))
            r = {"tables": figure_of(mt, "compare")}
            # What wide-T wins against C-x minus against C: above 0 when x makes C harder
            # to exploit.
            e = merged(results, cfg, f"loo{run}-{x}-e", minus=f"loo{run}-c-e")
            d = e["minus"]["all_in_equity"]
            r["wide_t"] = {"bb100": d["bb100"], "se": d["se"], "z": z(d["bb100"], d["se"])}
            a = f"loo{run}-{x}-a"
            if a in cfg["conditions"]:
                r["arena"] = figure_of(merged(results, cfg, a), "table-match")
            runs.append(r)
        signs = [f["bb100"] > 0 for r in runs for f in r.values()]
        verdict = ("KEEP" if signs and all(signs) else
                   "DROP" if signs and not any(signs) else "REFER")
        out["components"][x] = {"runs": runs, "verdict": verdict,
                                "regressions": regressions(tables)}
    return out


def read_gate(results: str, cfg: dict) -> dict:
    out = {"runs": {}, "reported": {}}
    paired = cfg.get("exploiters") == "paired"
    every = True
    reg_tables = []
    for tag, label in (("g", "run"), ("r", "repeat")):
        run = {}
        for cond, kind in ((f"{tag}-arena", "b0arena"), (f"{tag}-held", "compare"),
                           (f"{tag}-eq", "table-match")):
            f = figure_of(merged(results, cfg, cond), kind)
            f["passes"] = f["z"] is not None and f["z"] >= Z_GATE
            run[cond] = f
        for settings, short in SHORT.items():
            c, r0, r = f"{tag}-{short}-c", f"{tag}-{short}-r0", f"{tag}-{short}-r"
            mc = merged(results, cfg, c, minus=r0)
            m0 = merged(results, cfg, r0)
            mr = merged(results, cfg, r)
            de = mc["minus"]["all_in_equity"]["bb100"]
            se_un = math.hypot(mc["all_in_equity"]["se"], m0["all_in_equity"]["se"])
            se_pa = mc["minus"]["all_in_equity"]["se"]
            se = se_pa if paired else se_un
            te = TE[settings]
            run[f"{tag}-{short}"] = {
                "exploiter": settings, "te": te, "delta_e": de, "se": se, "se_unpaired": se_un,
                "se_paired": se_pa, "sized": se <= te / 3.753 + 1e-12,
                "passes": de + 1.96 * se < te,
                "against_c": mc["all_in_equity"], "against_r0": m0["all_in_equity"],
                "against_r": mr["all_in_equity"],
                "delta_e_r": mc["all_in_equity"]["bb100"] - mr["all_in_equity"]["bb100"],
                "a6_against_c": mc["a6"], "search6": mc.get("search6")}
        reg_tables.append(by_table(merged(results, cfg, f"{tag}-reg")))
        run["passes"] = all(v["passes"] for k, v in run.items() if isinstance(v, dict))
        every = every and run["passes"]
        out["runs"][label] = run
    out["reported"]["c_against_r0"] = regressions(reg_tables)
    if "rake" in cfg["conditions"]:
        out["reported"]["rake"] = figure_of(merged(results, cfg, "rake"), "b0arena")
    if "lat" in cfg["conditions"]:
        lat = merged(results, cfg, "lat")
        out["reported"]["latency"] = {k: lat.get(k) for k in
                                      ("summary", "ms", "p50", "p95", "p99", "worst", "fallbacks",
                                       "deadline_violations", "seats") if k in lat} or lat
    out["verdict"] = "PASS" if every else "FAIL"
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_launch.read",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--results", required=True, help="the launch's downloaded s1b-launch-* files")
    p.add_argument("--out", default=None)
    a = p.parse_args(argv)
    with open(a.config) as f:
        cfg = json.load(f)
    try:
        reading = {"read_bench": read_bench, "read_loo": read_loo,
                   "read_gate": read_gate}[f"read_{cfg['phase']}"](a.results, cfg)
    except Missing as e:
        print(f"not read: {e}", file=sys.stderr)
        return 2
    reading = {"phase": cfg["phase"], "searcher": cfg["searcher"], "edge": cfg.get("edge"),
               "build": cfg["build"], **reading}
    text = json.dumps(reading, indent=1, sort_keys=True)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

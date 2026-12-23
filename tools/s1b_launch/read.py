"""Reads one launch of S1b's full run (tools/s1b_launch/job.py) from its downloaded results:
every condition's shards merged with the existing tools (tools/shards.py for the tables, LBR6's
deal rows and the arena's rows; tools/b0_arena.py's pool_reports for the B0 arena), then the
phase's reading as PLAN.md fixes it (``docs/research/runs/s1b/launch/PLAN.md``, "Reading").

    python -m tools.s1b_launch.read --config gate.json --results DIR [--out reading.json]
    python -m tools.s1b_launch.read --config gate-s.json --results C1 \\
        [--config gate-e.json --results C2] [--out reading.json]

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
  figure beside R0-P's), or as the config's ``exploiters`` reads it (Kevin's decision, 8 Dec
  2026: paired, j; neyman, r; control, s; ``estimate``). PASS only if every gated condition
  passes in both runs. Reported: C
  against R0 at every table, the arena under rake K1, the decision speed. A gate run in two
  launches (``make_config --part``, PLAN.md row q) is read the same way from both: the
  strength part (C1) alone gives FAIL if any of its six strength readings fails (the gate
  fails whatever the exploiters show, and C2 isn't launched), else NEXT (launch C2, the
  exploiters); then both parts together give PASS or FAIL, the whole gate's reading. The two
  configs must be the one gate's two parts (every field the same but the conditions).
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

from tools import multiway_guard  # noqa: E402
from tools.s1b_launch import job as J  # noqa: E402
import shards as S  # noqa: E402  (tools/shards.py)

Z_GATE = 2.5
REGRESSION = -2.0       # AMENDMENT.md section 5: a table's 95% lower bound under -2 bb/100
TE = {"fcpa6": 10.0, "wide-h": 20.0, "wide-t": 20.0}
SHORT = {"fcpa6": "f", "wide-t": "wt", "wide-h": "wh"}


class Missing(Exception):
    pass


class Unpaired(Missing):
    """The two sides of a paired LBR6 figure didn't play the same deals."""


class NotOneGate(Missing):
    """Two configs that aren't one gate's two parts."""


# What the two parts of one gate may differ in: everything else is the one gate's.
PART_KEYS = ("part", "conditions", "run", "projection")


def one_gate(cfgs: List[dict]) -> None:
    """Refuses configs that aren't one whole gate, its strength part alone, or its two parts
    (row q): the same commit, sources, switches, agents, files and memory, and between them
    every condition of the gate once."""
    parts = sorted(c.get("part") or "all" for c in cfgs)
    if any(c.get("phase") != "gate" for c in cfgs) and len(cfgs) > 1:
        raise NotOneGate("two configs are read together only as the gate's two parts")
    if len(cfgs) == 1:
        if parts == ["exploiters"]:
            raise NotOneGate("the exploiters (C2) are read with the strength part (C1): give "
                             "both configs and both results folders")
        return
    if parts != ["exploiters", "strength"]:
        raise NotOneGate("two configs are the gate's strength part and its exploiters")
    a, b = cfgs
    for k in sorted((set(a) | set(b)) - set(PART_KEYS)):
        if a.get(k) != b.get(k):
            raise NotOneGate(f"the two parts differ in {k}: not one gate's")
    if set(a["conditions"]) & set(b["conditions"]):
        raise NotOneGate("the two parts share a condition")


# What both sides of a paired LBR6 figure must share, report by report (reviewer M2): the deals
# themselves come from the seed and the deal numbers; the rest is the exploiter's settings.
PAIRED_KEYS = ("seed", "settings", "plays", "players", "stack_bb", "rake", "replays_per_deal")


def same_deals(results: str, cfg: dict, cond: str, minus: str) -> None:
    """Refuses a paired LBR6 reading unless ``minus`` played ``cond``'s deals: the same seed
    and exploiter in every report, and the same deal numbers (``merge_lbr6`` then compares
    deal by deal)."""
    sides = {}
    for c in (cond, minus):
        reports = []
        for p in files(results, cfg, c, "json"):
            with open(p) as f:
                reports.append(json.load(f))
        keys = {json.dumps([r.get(k) for k in PAIRED_KEYS], sort_keys=True) for r in reports}
        if len(keys) != 1:
            raise Unpaired(f"{c}: its shards differ in seed or exploiter")
        spans = sorted((r.get("first_deal", 0), r["deals"]) for r in reports)
        end = None
        for first, n in spans:
            if end is not None and first != end:
                raise Unpaired(f"{c}: its shards' deals don't run on from one another")
            end = first + n
        sides[c] = (keys.pop(), spans[0][0], end)
    if sides[cond] != sides[minus]:
        raise Unpaired(f"{minus} didn't play {cond}'s deals (seed, exploiter or deal numbers)")


def covers(results: str, cfg: dict, cond: str, longer: str) -> None:
    """Refuses a reading of ``cond`` against ``longer`` (R0 on more deals than C: the neyman
    and control readings, rows r and s) unless both played from deal 0 on the same seed and
    exploiter, each its deals in one run, and ``longer`` at least all of ``cond``'s."""
    sides = {}
    for c in (cond, longer):
        reports = []
        for p in files(results, cfg, c, "json"):
            with open(p) as f:
                reports.append(json.load(f))
        keys = {json.dumps([r.get(k) for k in PAIRED_KEYS], sort_keys=True) for r in reports}
        if len(keys) != 1:
            raise Unpaired(f"{c}: its shards differ in seed or exploiter")
        spans = sorted((r.get("first_deal", 0), r["deals"]) for r in reports)
        end = 0
        for first, n in spans:
            if first != end:
                raise Unpaired(f"{c}: its deals don't run from deal 0 one shard on from another")
            end = first + n
        sides[c] = (keys.pop(), end)
    if sides[cond][0] != sides[longer][0] or sides[longer][1] < sides[cond][1]:
        raise Unpaired(f"{longer} didn't play every one of {cond}'s deals (seed, exploiter or "
                       f"deal numbers)")


def per_deal(results: str, cfg: dict, cond: str) -> List[dict]:
    """A condition's LBR6 deal rows in deal order, from deal 0 (tools/shards.py)."""
    return S.read_lbr6_rows(sorted(files(results, cfg, cond, "csv"), key=first_deal))


def _var(xs: List[float]) -> float:
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def estimate(how: str, beta: Optional[float], c: List[float], r0: List[float],
             big_blind: float = S.BIG_BLIND) -> dict:
    """Delta e (C's side's mean minus R0's, bb/100) and its SE under reading ``how``, from
    per-deal values in chips a hand: ``c`` on deals 0 to n - 1, ``r0`` on deals 0 to N - 1
    (N >= n, the same deals first). Beside it, the plain figures: unpaired (C's mean on n
    minus R0's on N, the SE of two independent sides) and paired (on the n deals both
    played).

    - neyman (r): the unpaired figure. Its SE is the larger of the two independent sides'
      (PLAN.md's) and the SE with the two sides' covariance on their common deals: the
      same when that covariance is at least 0 (as the bench measured), larger when it isn't.
    - control (s): C's mean minus beta R0's on C's deals minus (1 - beta) R0's on all its
      deals, beta fixed in the config: a = beta + (1 - beta) n / N on C's deals and
      b = (1 - beta) (N - n) / N on R0's other deals, Var = Var(c - a r0) / n
      + b^2 Var(r0 on the others) / (N - n), the two parts on disjoint deals. With N = n it
      is the paired figure."""
    n, big = len(c), len(r0)
    if n < 2 or big < n:
        raise ValueError("at least 2 deals of C's, and R0's at least C's")
    scale = 100.0 / big_blind
    mc, m0 = sum(c) / n, sum(r0) / big
    common = r0[:n]
    diff = [x - y for x, y in zip(c, common)]
    paired = {"delta_e": sum(diff) / n * scale, "se": math.sqrt(_var(diff) / n) * scale}
    se_sides = math.sqrt(_var(c) / n + _var(r0) / big)
    mcc = sum(common) / n
    cov = sum((x - mc) * (y - mcc) for x, y in zip(c, common)) / (n - 1)
    se_cov = math.sqrt(max(0.0, _var(c) / n + _var(r0) / big - 2 * cov / big))
    unpaired = {"delta_e": (mc - m0) * scale, "se": se_sides * scale,
                "se_with_covariance": se_cov * scale}
    out = {"c_deals": n, "r0_deals": big, "unpaired": unpaired, "paired": paired}
    if how == "neyman":
        out.update(delta_e=unpaired["delta_e"], se=max(se_sides, se_cov) * scale)
    elif how == "control":
        a = beta + (1 - beta) * n / big
        b = (1 - beta) * (big - n) / big
        resid = [x - a * y for x, y in zip(c, common)]
        rest = r0[n:]
        if b and len(rest) < 2:
            raise ValueError("the control reading needs at least 2 of R0's deals beyond C's")
        de = sum(resid) / n - (b * sum(rest) / len(rest) if b else 0.0)
        var = _var(resid) / n + (b * b * _var(rest) / len(rest) if b else 0.0)
        out.update(delta_e=de * scale, se=math.sqrt(var) * scale, beta=beta, a=a, b=b)
    else:
        raise ValueError(how)
    return out


def files(results: str, cfg: dict, cond: str, ext: str) -> List[str]:
    names = [n for n in cfg["run"] if J.condition_of(cfg, n) == cond]
    if not names:
        names = [n for n in J.shard_names(cfg) if J.condition_of(cfg, n) == cond]
    out = []
    for n in names:
        p = os.path.join(results, f"{J.PREFIX}{n}.{ext}")
        done = J.read_json(results, f"{J.PREFIX}{n}.done.json")
        if done is None or not os.path.exists(p):
            raise Missing(f"{cond}: shard {n} isn't done ({os.path.basename(p)})")
        # The file as the job kept it (a truncated or other download isn't read).
        want = (done.get("files") or {}).get(os.path.basename(p))
        if want is None or J.sha256_of(p) != want:
            raise Missing(f"{cond}: {os.path.basename(p)} isn't the file its shard kept "
                          f"(sha256 against {J.PREFIX}{n}.done.json)")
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
        if minus:
            same_deals(results, cfg, cond, minus)
        return S.merge_lbr6(sorted(rows, key=first_deal), files(results, cfg, cond, "json"),
                            sorted(other, key=first_deal))
    if kind == "table-match":
        m = S.merge_arena(files(results, cfg, cond, "rows"))
        if cfg["conditions"][cond].get("aivat", "on") == "off":
            m["aivat"] = None  # not computed: the rows' zeros are no figure
        return m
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


def by_players(results: str, cfg: dict, cond: str) -> List[dict]:
    """Reported only: what LBR6 wins by the players who saw the flop, its shards' reports
    pooled (each shard's contribution weighted by its hands; SEs as independent)."""
    rows: dict = {}
    total = 0
    for p in files(results, cfg, cond, "json"):
        with open(p) as f:
            r = json.load(f)
        hands = r.get("hands") or 0
        total += hands
        for row in r.get("by_players_at_flop") or []:
            k = row["players"]
            got = rows.setdefault(k, {"players": k, "hands": 0, "sum": 0.0, "var": 0.0})
            c = row.get("contribution") or {}
            got["hands"] += row.get("hands", 0)
            got["sum"] += (c.get("bb_per_100") or 0.0) * hands
            got["var"] += ((c.get("se") or 0.0) * hands) ** 2
    return [{"players": k, "hands": v["hands"],
             "contribution": {"bb_per_100": v["sum"] / total if total else None,
                              "se": math.sqrt(v["var"]) / total if total else None}}
            for k, v in sorted(rows.items())]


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


# --- the bench's stops (PLAN.md, "Stops before the next launch") -------------------------------

FALLBACK_SHARE = 0.01    # stop 2: fallbacks over 1% of the searcher's decisions
SLOTS_MIN = 32           # stop 4: the projection assumed 62 slots; fewer than 32 is a stop
MAJOR_FAULTS = 10_000    # stop 4: a shard's page reads from the disk (the mapped files evicted)


def count(x) -> int:
    return sum(x.values()) if isinstance(x, dict) else int(x or 0)


def bench_stops(results: str, cfg: dict, summary: dict) -> List[dict]:
    """Stops 1 to 4 with their figures and bars, each PASS or STOP. Stop 5 (the next launch's
    projection over its cap) is make_config's ``--cap``; stop 6 follows the leave-one-out."""
    conds = cfg["conditions"]
    out: List[dict] = []

    def row(n: int, what: str, figure, bar, stop: bool) -> None:
        out.append({"stop": n, "what": what, "figure": figure, "bar": bar,
                    "verdict": "STOP" if stop else "PASS"})

    illegal, share = {}, {}
    for cond, c in sorted(conds.items()):
        if c["kind"] == "lbr6":
            m = merged(results, cfg, cond)
            n = count(m.get("illegal_lbr6")) + count(m.get("illegal_opponents"))
            fb = sum(count(v.get("fallback")) for v in (m.get("search6") or {}).values())
            dec = sum(count(v.get("decisions")) for v in (m.get("search6") or {}).values())
            if dec:
                share[cond] = fb / dec
        elif c["kind"] == "b0arena":
            n = count(merged(results, cfg, cond).get("illegal_actions"))
        elif c["kind"] == "latency":
            m = merged(results, cfg, cond)
            g = (m.get("groups") or {}).get("all") or m
            dec = count(g.get("n", g.get("decisions")))
            if dec:
                share[cond] = count(g.get("fallbacks")) / dec
            continue
        else:
            continue
        if n:
            illegal[cond] = n
    failed = list(summary["shards"].get("failed") or [])
    row(1, "illegal actions (LBR6's and the B0 arena's reports), shards failed twice",
        {"illegal": illegal, "failed": failed}, "none", bool(illegal or failed))
    row(2, "fallbacks over the searcher's decisions (search6 counts, the latency harness)",
        share, FALLBACK_SHARE, any(v > FALLBACK_SHARE for v in share.values()))

    mb, mt = merged(results, cfg, "bench-b"), merged(results, cfg, "bench-t")
    pooled = dict(mb["all"]["replayed"])
    pooled["z"] = z(pooled["bb100"], pooled["se"])
    low = {t: v for t, v in by_table(mb).items() if v["se"] and v["bb100"] / v["se"] < -2.5}
    trail = {t: v for t, v in by_table(mt).items() if v["se"] and v["bb100"] / v["se"] < -3.0}
    row(3, "C against B0 at the training tables (pooled z < -2, or a table under -2.5 SE); a "
        "table where C trails R by more than 3 SE",
        {"c_vs_b0": pooled, "tables_under": low, "tables_trailing_r": trail},
        {"pooled_z": -2.0, "table_z_b0": -2.5, "table_z_r": -3.0},
        (pooled["z"] is not None and pooled["z"] < -2.0) or bool(low) or bool(trail))

    from tools.s1b_launch import make_config as M
    mem = cfg["memory"]
    total = summary.get("mem_total_bytes")
    bar = min(SLOTS_MIN, cfg["slots"])
    fits, faults = {}, {}
    for cond, b in summary["by_condition"].items():
        faults[cond] = b.get("major_faults_max") or 0
        if total and conds.get(cond, {}).get("kind") == "lbr6" \
                and conds[cond].get("against") == "C":
            gb = max((b.get("private_peak_bytes") or 0) / 1e9 * M.MARGIN, 0.1)
            fits[cond] = int((total / J.GB - mem["mapped_gb"] - mem["spare_gb"]) // gb)
    heavy = {k: v for k, v in faults.items() if v > MAJOR_FAULTS}
    row(4, "LBR6 shards on C that fit in memory at once (the bench's private peaks times the "
        "margin, the machine's memory less the mapped files and the spare); a shard's major "
        "page faults", {"fit": fits, "machine_gb": total and total / J.GB,
                        "major_faults_over": heavy},
        {"fit_at_least": bar, "major_faults_at_most": MAJOR_FAULTS},
        not total or any(v < bar for v in fits.values()) or bool(heavy))
    return out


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
    out["stops"] = bench_stops(results, cfg, summary)
    out["verdict"] = "STOP" if any(r["verdict"] == "STOP" for r in out["stops"]) else "GO"
    return out


def loo_verdict(runs: List[dict]) -> tuple:
    """ROADMAP 2.9 as written (AMENDMENT.md, "N's rule"): the component stays (KEEP) only if
    C's figure is above C-x's (point estimate above 0) on every condition read, in both runs;
    otherwise it is removed (DROP). A mixed reading is flagged beside the verdict, not referred:
    a REFER for it would be Kevin's change to the rule (PLAN.md, "The reading")."""
    signs = [f["bb100"] > 0 for r in runs for f in r.values()]
    keep = len(runs) == 2 and bool(signs) and all(signs)
    return ("KEEP" if keep else "DROP"), (any(signs) and not all(signs))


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
        verdict, mixed = loo_verdict(runs)
        out["components"][x] = {"runs": runs, "verdict": verdict, "mixed": mixed,
                                "regressions": regressions(tables)}
    return out


def read_gate(results: str, cfg: dict, more: Optional[List[tuple]] = None) -> dict:
    """The gate from one launch (``results``, ``cfg``: the whole gate, or its strength part
    alone), or from two: ``more`` the exploiters' ``(results, cfg)``. Each condition is read
    from the launch that ran it."""
    parts = [(results, cfg)] + list(more or [])
    one_gate([c for _, c in parts])
    where = {cond: (r, c) for r, c in parts for cond in c["conditions"]}
    strength_only = [c.get("part") for _, c in parts] == ["strength"]

    def at(cond: str, minus: Optional[str] = None) -> dict:
        if cond not in where:
            raise Missing(f"{cond}: in neither config")
        r, c = where[cond]
        return merged(r, c, cond, minus)

    out = {"runs": {}, "reported": {}}
    how = cfg.get("exploiters")
    paired = how == "paired"
    every = True
    reg_tables = []
    for tag, label in (("g", "run"), ("r", "repeat")):
        run = {}
        for cond, kind in ((f"{tag}-arena", "b0arena"), (f"{tag}-held", "compare"),
                           (f"{tag}-eq", "table-match")):
            m = at(cond)
            f = figure_of(m, kind)
            f["passes"] = f["z"] is not None and f["z"] >= Z_GATE
            if kind == "compare":
                f["by_table"] = by_table(m)          # reported: each held-out table
            if kind == "b0arena":
                f["illegal_actions"] = m.get("illegal_actions")
            run[cond] = f
        for settings, short in SHORT.items():
            if strength_only:
                break
            c, r0, r = f"{tag}-{short}-c", f"{tag}-{short}-r0", f"{tag}-{short}-r"
            te = TE[settings]
            m0 = at(r0)
            mr = at(r)
            if how in ("neyman", "control"):
                # Rows r and s: R0 from deal 0 on more deals than C (its first n C's).
                rc, cc = where[c]
                if where[r0] != where[c]:
                    raise Missing(f"{r0}: not in {c}'s launch")
                covers(rc, cc, c, r0)
                mc = at(c)
                rows_c, rows_0 = per_deal(rc, cc, c), per_deal(rc, cc, r0)
                if any(x["hands"] != y["hands"] for x, y in zip(rows_c, rows_0)):
                    raise Unpaired(f"{r0}: a deal with another number of hands than {c}'s")
                v = lambda rows, k="all_in_equity": [d[k] / max(d["hands"], 1)  # noqa: E731
                                                     for d in rows]
                plan = cfg["exploiter_plan"][settings]
                est = estimate(how, plan.get("beta"), v(rows_c), v(rows_0))
                de, se = est["delta_e"], est["se"]
                se_un, se_pa = est["unpaired"]["se"], est["paired"]["se"]
                a6 = estimate("neyman", None, v(rows_c, "a6"), v(rows_0, "a6"))["paired"]
                a6_de = {"bb100": a6["delta_e"], "se": a6["se"]}
                extra = {"estimate": est}
            else:
                mc = at(c, minus=r0)
                de = mc["minus"]["all_in_equity"]["bb100"]
                se_un = math.hypot(mc["all_in_equity"]["se"], m0["all_in_equity"]["se"])
                se_pa = mc["minus"]["all_in_equity"]["se"]
                se = se_pa if paired else se_un
                a6_de = mc["minus"]["a6"]
                extra = {}
            run[f"{tag}-{short}"] = {
                "exploiter": settings, "te": te, "reading": how or "unpaired",
                "delta_e": de, "se": se, "se_unpaired": se_un,
                "se_paired": se_pa, "sized": se <= te / 3.753 + 1e-12,
                "passes": de + 1.96 * se < te,
                "against_c": mc["all_in_equity"], "against_r0": m0["all_in_equity"],
                "against_r": mr["all_in_equity"],
                "delta_e_r": mc["all_in_equity"]["bb100"] - mr["all_in_equity"]["bb100"],
                "a6_against_c": mc["a6"], "a6_delta_e": a6_de,
                "illegal": {side: {k: m.get(k) for k in ("illegal_lbr6", "illegal_opponents")}
                            for side, m in (("c", mc), ("r0", m0), ("r", mr))},
                "by_players_at_flop": by_players(*where[c], c),
                "search6": mc.get("search6"), **extra}
        reg_tables.append(by_table(at(f"{tag}-reg")))
        run["passes"] = all(v["passes"] for k, v in run.items() if isinstance(v, dict))
        every = every and run["passes"]
        out["runs"][label] = run
    out["reported"]["c_against_r0"] = regressions(reg_tables)
    if "rake" in where:
        out["reported"]["rake"] = figure_of(at("rake"), "b0arena")
    if "lat" in where:
        lat = at("lat")
        out["reported"]["latency"] = {k: lat.get(k) for k in
                                      ("groups", "seats", "deadline_ms", "condition")
                                      if k in lat} or lat
    out["parts"] = sorted((c.get("part") or "all" for _, c in parts), key=J.PARTS.index)
    if strength_only:
        # Every strength reading passing doesn't pass the gate: the exploiters decide it next.
        out["verdict"] = "NEXT" if every else "FAIL"
        out["next"] = "launch C2, the exploiters" if every else None
    else:
        out["verdict"] = "PASS" if every else "FAIL"
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_launch.read",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True, action="append",
                   help="the launch's config; for a gate in two launches, the strength part's "
                        "then the exploiters' (each with its --results, in the same order)")
    p.add_argument("--results", required=True, action="append",
                   help="the launch's downloaded s1b-launch-* files")
    p.add_argument("--out", default=None)
    a = p.parse_args(argv)
    if len(a.config) != len(a.results) or len(a.config) > 2:
        p.error("one --results for each --config, and at most two of each (the gate's parts)")
    cfgs = []
    for path in a.config:
        with open(path) as f:
            cfgs.append(json.load(f))
        why = multiway_guard.reason(cfgs[-1]["agents"].values())
        if why:
            print(f"not read: {path}: {why}", file=sys.stderr)
            return 2
    cfg = cfgs[0]
    try:
        if len(cfgs) > 1 or cfg["phase"] == "gate":
            one_gate(cfgs)
            reading = read_gate(a.results[0], cfg, list(zip(a.results[1:], cfgs[1:])))
        else:
            reading = {"read_bench": read_bench,
                       "read_loo": read_loo}[f"read_{cfg['phase']}"](a.results[0], cfg)
    except Missing as e:
        print(f"not read: {e}", file=sys.stderr)
        return 2
    reading = {"phase": cfg["phase"], "searcher": cfg["searcher"], "edge": cfg.get("edge"),
               "build": cfg["build"], **reading}
    for r in reading.get("stops", []):
        print(f"stop {r['stop']}: {r['verdict']}: {r['what']}: figure "
              f"{json.dumps(r['figure'], sort_keys=True, default=str)}, bar "
              f"{json.dumps(r['bar'], sort_keys=True, default=str)}", file=sys.stderr)
    if "verdict" in reading:
        then = f" ({reading['next']})" if reading.get("next") else ""
        print(f"verdict: {reading['verdict']}{then}", file=sys.stderr)
    text = json.dumps(reading, indent=1, sort_keys=True)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

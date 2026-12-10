"""Read (b) at full scale from its downloaded shards (docs/research/runs/s1b/r0_search/PLAN.md):

    python3 -m tools.s1b_r0s.read --config CONFIG --results DIR [--pilot --judged JUDGED
        [--price 2.342] [--boot-hours 0.42]]

DIR holds the job's ``s1b-r0s-*`` files. Prints one JSON object. Frozen before the judged run
(its sha256 is in PLAN.md): every rule the plan states is here, so nothing is chosen after the
data is in.

The shards read, for each comparison: the shard indices 0 to K-1, where K is the first index
not done at every table, less any index whose shard failed twice at some table (left out at
every table and named; the indices after it still count). A stop by the cap or anything else
is read this way, a prefix of the same decks at every table.

Each figure is compare.py's "replayed 6 times" (``resampled``), per hand, in bb/100, with each
deck of each table one unit (the cluster SE of compare.py's ALL line):
- G = S minus R+ (comparison t), R+ minus B0 (b), P = S_pf minus R+ (p);
- H = S minus B0: each deck's sum of its b and t values, on the decks both read;
- H_pf = S_pf minus B0 (b plus p) and S_pf minus S (p minus t), on the decks both read;
- per table, and pooled over the tables.
Then f = G / 13.44 with Fieller's 95% interval (the lab's ± 2.14, independent); the reading of H
against +1.5 (closes the gap, falls short, can't tell); the check of R+ minus B0 against R0-P's
-18.3 ± 2.5 (reported beside H, which stays the reading); the tables where G + 2.5 SE < 0.

``--pilot`` adds the [P] values for the judged config, by PLAN.md's rules: the per-deck spread of
H and G, N_T (the smallest multiple of 600 from 3,000 to 12,000 with a projected SE of H at most
3.0, else 12,000), each outcome's probability at f = 0.5 and 1.0 at that N_T and at 12,000, the
memory estimate, the speed run's deals, the cost of each route and arm set, and the two caps.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

PREFIX = "s1b-r0s-"
DECK = 6                     # hands a deck (compare.py's duplicate deals, six seats)
LAB_G, LAB_G_SE = 13.44, 2.14            # the lab's x_T (S minus R, lab_n)
LAB_P, LAB_P_SE = 13.2, 2.2              # the lab's S_pf minus R
R0P, R0P_SE = -18.3, 2.5                 # R0-P minus B0 on Kevin's Mac
BAR = 1.5                                # the bar against B0 at the training tables
Z95, CHECK_Z, PATTERN_SE = 1.96, 3.0, 2.5
SE_TARGET, N_STEP, N_MIN, N_MAX = 3.0, 600, 3000, 12000
CAP_FACTOR, STOP_CENTRAL = 1.25, 20.0
PACKING = 0.85               # slots busy on average (start-up and the tail)
KERNEL_GB = 10               # memory the machine keeps for itself
HIGHCPU_PRICE = 1.537        # c4a-highcpu-64 Spot with its IP and the 320 GB disk, an hour
FETCH_GBPS = 0.5             # the kept tables back from the bucket, GB a second
HASH_GBPS = 1.0              # sha256 of the kept tables, GB a second
ROUTE_B_SAVING = 2.0         # route B if it saves more than this, in dollars
GB = 1e9


class ReadError(ValueError):
    pass


# --- the shards ------------------------------------------------------------------------------

def load(path: str) -> Optional[dict]:
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def status(results: str, name: str) -> str:
    if os.path.exists(os.path.join(results, f"{PREFIX}{name}.failed.json")):
        return "failed"
    if os.path.exists(os.path.join(results, f"{PREFIX}{name}.done.json")) \
            and os.path.exists(os.path.join(results, f"{PREFIX}{name}.json")):
        return "done"
    return "missing"


def chosen(cfg: dict, results: str, comp: dict) -> Tuple[List[int], List[int], int]:
    """The indices read (the prefix rule), the failed indices left out, and the planned count."""
    tables = cfg["tables_run"]["names"]
    planned = cfg["tables_run"]["hands"] // comp["shard_hands"]
    got = {k: [status(results, f"{comp['name']}-{tb}-{k:02d}") for tb in tables]
           for k in range(planned)}
    failed = [k for k in range(planned) if "failed" in got[k]]
    read = []
    for k in range(planned):
        if k in failed:
            continue
        if any(s != "done" for s in got[k]):
            break
        read.append(k)
    return read, failed, planned


def agent_name(cfg: dict, key: str) -> str:
    return "{}" if key == "B0" else cfg["agents"][key]


def deck_sums(cfg: dict, results: str, comp: dict, read: List[int]) -> Dict[str, dict]:
    """Per table: {deck: [sum of its hands' replayed values, hands]}, and the counts."""
    out = {}
    n = comp["shard_hands"]
    for tb in cfg["tables_run"]["names"]:
        decks: Dict[int, list] = {}
        counts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        cpu = 0.0
        for k in read:
            name = f"{PREFIX}{comp['name']}-{tb}-{k:02d}.json"
            r = load(os.path.join(results, name))
            a = r["args"]
            want = {"other": agent_name(cfg, comp["other"]), "base": agent_name(cfg, comp["base"]),
                    "seed": cfg["tables_run"]["seeds"][tb], "first_hand": k * n, "hands": n,
                    "tables": tb}
            bad = [x for x, v in want.items() if a.get(x) != v]
            if bad:
                raise ReadError(f"{name}: {', '.join(bad)} not the config's")
            d = r["tables"][tb]
            vals, units = d["resampled"], d["decks"]
            if len(vals) != n or len(units) != n:
                raise ReadError(f"{name}: {len(vals)} replayed values, {n} hands")
            lo, hi = k * n // DECK, (k + 1) * n // DECK
            for v, u in zip(vals, units):
                if not lo <= u < hi:
                    raise ReadError(f"{name}: deck {u} outside {lo} to {hi - 1}")
                cell = decks.setdefault(u, [0.0, 0])
                cell[0] += v
                cell[1] += 1
            for c in ("agent", "problems", "other_problems"):
                for key, v in (d.get(c) or {}).items():
                    counts[c][key] += v
            cpu += d.get("cpu_seconds") or 0.0
        if any(h != DECK for _, h in decks.values()):
            raise ReadError(f"{comp['name']} at {tb}: a deck without {DECK} hands")
        out[tb] = {"decks": decks, "counts": {c: dict(v) for c, v in counts.items()},
                   "cpu_seconds": cpu}
    return out


def cluster(cells: List[Tuple[float, int]]) -> dict:
    """compare.py's summary on per-unit sums: the mean a hand and its cluster SE, in bb/100,
    and the spread of a deck's sum (for sizing)."""
    n = sum(h for _, h in cells)
    g = len(cells)
    if n == 0:
        return {"bb100": None, "se": None, "hands": 0, "decks": 0}
    m = sum(x for x, _ in cells) / n
    ss = sum((x - h * m) ** 2 for x, h in cells)
    return {"bb100": 100 * m, "se": 100 * math.sqrt(ss * g / max(1, g - 1)) / n, "hands": n,
            "decks": g, "deck_sd": math.sqrt(ss / max(1, g - 1))}


def combine(a: Dict[str, dict], b: Dict[str, dict], sign: int = 1) -> Tuple[dict, dict, int]:
    """Per deck a + sign x b on the decks both hold: per table and pooled; and the decks of
    either left out."""
    per, pooled, dropped = {}, [], 0
    for tb in a:
        da, db = a[tb]["decks"], b[tb]["decks"]
        both = sorted(set(da) & set(db))
        dropped += len(set(da) ^ set(db))
        cells = [(da[u][0] + sign * db[u][0], DECK) for u in both]
        per[tb] = cluster(cells)
        pooled += cells
    return per, cluster(pooled), dropped


def single(a: Dict[str, dict]) -> Tuple[dict, dict]:
    per, pooled = {}, []
    for tb, d in a.items():
        cells = [tuple(v) for _, v in sorted(d["decks"].items())]
        per[tb] = cluster(cells)
        pooled += cells
    return per, cluster(pooled)


def fieller(num: dict, den: float, den_se: float, z: float = Z95) -> dict:
    """num / den with Fieller's interval, num and den independent normals."""
    g, sg = num["bb100"], num["se"]
    a = den * den - z * z * den_se * den_se
    disc = g * g * den_se * den_se + den * den * sg * sg - z * z * sg * sg * den_se * den_se
    out = {"f": g / den, "lo": None, "hi": None, "bounded": False}
    if a > 0 and disc >= 0:
        r = z * math.sqrt(disc)
        out.update(lo=(g * den - r) / a, hi=(g * den + r) / a, bounded=True)
    return out


def reading(h: dict) -> str:
    if h["bb100"] >= BAR:
        return "closes the gap"
    if h["bb100"] + Z95 * h["se"] < BAR:
        return "falls short"
    return "can't tell"


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def odds(true_h: float, se: float) -> dict:
    closes = 1 - phi((BAR - true_h) / se)
    short = phi((BAR - Z95 * se - true_h) / se)
    return {"closes the gap": closes, "falls short": short,
            "can't tell": max(0.0, 1 - closes - short)}


def projected_se(deck_sd: float, hands_a_table: int, tables: int) -> float:
    g = tables * hands_a_table / DECK
    return 100 * deck_sd / (DECK * math.sqrt(g))


def size_n(deck_sd: float, tables: int) -> int:
    for n in range(N_MIN, N_MAX + 1, N_STEP):
        if projected_se(deck_sd, n, tables) <= SE_TARGET:
            return n
    return N_MAX


# --- the reading -----------------------------------------------------------------------------

def read(cfg: dict, results: str) -> dict:
    comps = {c["name"]: c for c in cfg["comparisons"]}
    by_other = {c["other"]: c["name"] for c in cfg["comparisons"]}
    shards, sums = {}, {}
    for name, comp in comps.items():
        got, failed, planned = chosen(cfg, results, comp)
        shards[name] = {"read": len(got), "planned": planned, "failed_left_out": failed,
                        "hands_a_table": len(got) * comp["shard_hands"]}
        sums[name] = deck_sums(cfg, results, comp, got)
    out = {"format": "s1b-r0s-read/1", "phase": cfg.get("phase"), "shards": shards,
           "figures": {}, "per_table": {}, "counts": {}}

    def put(label, per, pooled):
        out["figures"][label] = pooled
        out["per_table"][label] = per

    b, t, p = by_other.get("R"), by_other.get("S"), by_other.get("S_pf")
    for label, key in (("G = S - R+", t), ("R+ - B0", b), ("P = S_pf - R+", p)):
        if key:
            put(label, *single(sums[key]))
            out["counts"][label] = {tb: v["counts"] for tb, v in sums[key].items()}
    dropped = {}
    for label, x, y, sign in (("H = S - B0", b, t, 1), ("H_pf = S_pf - B0", b, p, 1),
                              ("S_pf - S", p, t, -1)):
        if x and y:
            per, pooled, dropped[label] = combine(sums[x], sums[y], sign)
            put(label, per, pooled)
    out["decks_left_out_of_sums"] = dropped
    f = out["figures"]
    if f.get("G = S - R+", {}).get("hands"):
        out["transfer_factor"] = fieller(f["G = S - R+"], LAB_G, LAB_G_SE)
        out["tables_where_S_loses"] = [
            tb for tb, v in out["per_table"]["G = S - R+"].items()
            if v["hands"] and v["bb100"] + PATTERN_SE * v["se"] < 0]
    if f.get("P = S_pf - R+", {}).get("hands"):
        out["transfer_factor_pf"] = fieller(f["P = S_pf - R+"], LAB_P, LAB_P_SE)
    if f.get("H = S - B0", {}).get("hands"):
        out["reading"] = reading(f["H = S - B0"])
    if f.get("R+ - B0", {}).get("hands"):
        rb = f["R+ - B0"]
        z = (rb["bb100"] - R0P) / math.sqrt(rb["se"] ** 2 + R0P_SE ** 2)
        out["check"] = {"z": z, "flagged": abs(z) > CHECK_Z,
                        "note": "reported beside H; H stays the reading (PLAN.md)"}
    planned = cfg["tables_run"]["hands"]
    out["short_of_plan"] = {k: v["hands_a_table"] < planned for k, v in shards.items()}
    return out


# --- the pilot's [P] values ------------------------------------------------------------------

def project(pilot_cfg: dict, judged: dict, results: str, got: dict, price: float,
            boot_hours: float) -> dict:
    summ = load(os.path.join(results, PREFIX + "summary.json")) or {}
    tables = judged["tables_run"]["names"]
    cores = judged["slots"]
    mem_total = (summ.get("machine") or {}).get("memory_bytes") or 512 * 2 ** 30
    out: dict = {}

    # N_T and the odds.
    h = got["figures"].get("H = S - B0", {})
    g = got["figures"].get("G = S - R+", {})
    n_t = size_n(h["deck_sd"], len(tables))
    out["deck_sd"] = {"H": h["deck_sd"], "G": g["deck_sd"]}
    out["N_T"] = n_t
    out["se_at"] = {str(n): {"H": projected_se(h["deck_sd"], n, len(tables)),
                             "G": projected_se(g["deck_sd"], n, len(tables))}
                    for n in sorted({n_t, N_MAX})}
    out["odds"] = {str(n): {f"f={f}": odds(R0P + LAB_G * f, se["H"]) for f in (0.5, 1.0)}
                   for n, se in out["se_at"].items()}

    # Memory: the judged shard_gb for the searching arms, 1.25 times the pilot's largest.
    by = summ.get("by_comparison_table", {})
    seen = max([v.get("max_private_bytes", 0) for k, v in by.items()
                if k.split("-", 1)[0] in ("t", "p")] + [0])
    speed_done = load(os.path.join(results, PREFIX + "speed.done.json")) or {}
    seen = max(seen, (speed_done.get("memory") or {}).get("private", 0))
    shard_gb = math.ceil(1.25 * seen / GB * 2) / 2
    out["shard_gb"] = shard_gb
    reserve = judged["memory"]["reserve_gb"] * GB
    slots = int(max(1, min(cores, (mem_total - KERNEL_GB * GB - reserve) // (shard_gb * GB))))
    out["search_slots"] = slots

    # Hours, each part.
    hrs: Dict[str, float] = {"boot and builds": boot_hours}
    bnd = load(os.path.join(results, PREFIX + "bindings.json")) or {}
    hrs["boot and builds"] += (bnd.get("wall_seconds") or 0) / 3600
    leaf = load(os.path.join(results, PREFIX + "leaf.json")) or {}
    scale = judged["leaf"]["deals"] / leaf["deals"]
    write_s = max(0.0, leaf["seconds"] - leaf["cpu_seconds"] / cores)
    kept_gb = ((leaf.get("bytes") or 0) + ((load(os.path.join(results, PREFIX + "pfleaf.json"))
                                             or {}).get("bytes") or 0)) / GB
    hrs["leaf"] = (leaf["cpu_seconds"] * scale / cores + write_s) / 3600 \
        + kept_gb / HASH_GBPS / 3600
    pf = load(os.path.join(results, PREFIX + "pfleaf.json")) or {}
    hrs["pfleaf"] = (pf.get("seconds") or 0) / 3600
    hrs["warm"] = ((summ.get("warm") or {}).get("seconds") or 0) / 3600
    out["leaf_note"] = ("an upper bound: each part's fixed work is scaled with the deals "
                        "(REVIEW.md, M3)")

    def arm(name, slots_):
        core_s = 0.0
        for tb in tables:
            row = by.get(f"{name}-{tb}") or {}
            if not row.get("hands"):
                raise ReadError(f"the pilot has no {name} hands at {tb}")
            core_s += n_t * row["cpu_seconds"] / row["hands"]
        return core_s / (slots_ * PACKING) / 3600

    small = max(1, min(cores, int((mem_total - KERNEL_GB * GB - reserve)
                                  // (judged["memory"]["shard_gb"].get("b", 2) * GB))))
    hrs["R+ against B0"] = arm("b", small)
    hrs["S against R+"] = arm("t", slots)
    p_h = arm("p", slots) if any(k.startswith("p-") for k in by) else None
    sp = pilot_cfg.get("speed") or {}
    per_deal = (speed_done.get("seconds") or 0) / max(1, sp.get("deals", 1))
    out["speed_seconds_a_deal"] = per_deal

    def total(with_p: bool) -> dict:
        h_ = dict(hrs)
        if with_p:
            h_["S_pf against R+"] = p_h
        shards = sum(v for k, v in h_.items() if "against" in k)
        # The speed run runs beside the shards: fewer deals only if it would outlast them.
        deals = judged["speed"]["deals"]
        if per_deal and per_deal * deals / 3600 > shards:
            deals = int(shards * 3600 / per_deal)
        a_h = sum(h_.values())
        # Route B: the builds on the cheaper machine (its own boot), then the play run fetches
        # the kept tables and checks their sha256 before the same shards.
        build_h = hrs["leaf"] + hrs["pfleaf"]
        b_cost = (boot_hours + build_h) * HIGHCPU_PRICE \
            + (a_h - build_h + kept_gb / FETCH_GBPS / 3600 + kept_gb / HASH_GBPS / 3600) * price
        a_cost = a_h * price
        route = "B" if a_cost - b_cost > ROUTE_B_SAVING else "A"
        central = b_cost if route == "B" else a_cost
        return {"hours": h_, "route_A_dollars": a_cost, "route_B_dollars": b_cost,
                "route": route, "central_dollars": central,
                "cap": math.ceil(CAP_FACTOR * central),
                "over_stop": central > STOP_CENTRAL, "speed_deals": deals}

    out["S alone"] = total(False)
    if p_h is not None:
        out["S and S_pf"] = total(True)
    out["price_an_hour"] = price
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.s1b_r0s.read",
                                 description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True, help="the run's config (pilot.json, judged.json)")
    ap.add_argument("--results", required=True, help="the downloaded s1b-r0s-* files")
    ap.add_argument("--pilot", action="store_true", help="add the judged run's [P] values")
    ap.add_argument("--judged", help="judged.json (with --pilot)")
    ap.add_argument("--price", type=float, default=2.342, help="c4a-highmem-64 an hour")
    ap.add_argument("--boot-hours", type=float, default=0.42,
                    help="the pilot's boot to the job's start (its report)")
    a = ap.parse_args(argv)
    with open(a.config) as f:
        cfg = json.load(f)
    got = read(cfg, a.results)
    if a.pilot:
        with open(a.judged) as f:
            judged = json.load(f)
        got["pilot"] = project(cfg, judged, a.results, got, a.price, a.boot_hours)
    json.dump(got, sys.stdout, indent=1, sort_keys=True)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())

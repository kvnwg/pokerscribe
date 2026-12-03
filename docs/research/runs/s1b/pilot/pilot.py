"""The exploiter-tolerance pilot's numbers (ROADMAP 2.2) from readings already taken.

    python docs/research/runs/s1b/pilot/pilot.py --e1 DIR [--screen DIR] > pilot.txt

ROADMAP 2.2 asks, for each exploiter e of the set D: the per-deal sd of e's winnings against
the incumbent, the sd of the difference Δe between two agents paired by deal and unpaired,
SE(Δe) at two or three sizes, e's hands a second and its cost, then Te's cost. This script
reads what exists:

- E1's lab bank (`runs/s0/evaluation/bank/results/` on PR #162's branch): LBR6-wide-T on six
  trainings of one lab configuration, each on the same two deal sets (seeds 1,301,909 and
  1,300,911, 3,000 deals), and LBR6 fcpa6 on each on two seeds (1,301,905 and 1,301,906,
  20,000 deals). Two files read on one seed pair by deal (a stand-in for candidate against
  anchor: different files, one configuration); one file read on two seeds is an A/A test.
- Mark 3's LBR6 fcpa6 on Kevin's Mac (`runs/s0/mac_mark3/results/lbr6/fcpa6.json`, 20,000
  deals; no deal rows, so its sd comes from its SE).
- The S1a repair screen's LBR6-wide-T on Mark 3 (50,000 deals): its SE as relayed (the deal rows
  stay in the bucket), or its deal rows and its arms' when `--screen` points at them
  (`screen-lbr6-<agent>.csv`).

Per-deal figures: a deal row's chips over its hands, in bb/100 (blinds 50/100), as `lbr6`'s
report computes its mean. Only the standard library.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
import json
import math
import os
import re
from statistics import NormalDist
from typing import Dict, List, Optional, Tuple

BIG_BLIND = 100.0
FAMILY_RATE = 0.20  # ROADMAP 2.2, proposed: one family-wise false-fail rate
PRICE_PER_CORE_HOUR = 0.024  # ROADMAP 2.5, c4a-highcpu-64 Spot all in


def read_rows(path: str) -> Dict[str, List[float]]:
    """Per-deal bb/100 for all-in equity and A6, keyed by deal number order."""
    opener = gzip.open if path.endswith(".gz") else open
    eq, a6, deals = [], [], []
    with opener(path, "rt", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            hands = float(row["hands"])
            scale = 100.0 / (hands * BIG_BLIND)  # chips over the deal's hands, per 100 hands
            deals.append(int(row["deal"]))
            eq.append(float(row["all_in_equity"]) * scale)
            a6.append(float(row["a6"]) * scale)
    if deals != list(range(len(deals))):
        raise ValueError(f"{path}: deal numbers are not 0, 1, 2, ...")
    return {"equity": eq, "a6": a6}


def mean_sd(xs: List[float]) -> Tuple[float, float]:
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v)


def corr(xs: List[float], ys: List[float]) -> float:
    mx, sx = mean_sd(xs)
    my, sy = mean_sd(ys)
    n = len(xs)
    c = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (n - 1)
    return c / (sx * sy)


def report_check(path_json: str, rows: Dict[str, List[float]]) -> Optional[str]:
    """The rows' mean against the report's figure (all-in equity)."""
    if not os.path.exists(path_json):
        return None
    with open(path_json) as f:
        rep = json.load(f)
    want = rep["all_in_equity"]["bb_per_100"]
    got = sum(rows["equity"]) / len(rows["equity"])
    if abs(got - want) > 1e-6 * max(1.0, abs(want)):
        return f"MISMATCH {path_json}: rows {got:.6f}, report {want:.6f}"
    return None


def te_ratio(k: int) -> float:
    """Te / SE(Δe) for k conditions under one family-wise false-fail rate (ROADMAP 2.2)."""
    a = 1.0 - (1.0 - FAMILY_RATE) ** (1.0 / k)
    return 1.96 + NormalDist().inv_cdf(1.0 - a)


def deals_needed(sd: float, rho: float, se: float) -> float:
    """Deals a side for SE(Δe) = se, with per-deal sd sd on each side and correlation rho."""
    return 2.0 * sd * sd * (1.0 - rho) / (se * se)


def e1_section(e1: str, out: List[str]) -> Dict[str, dict]:
    found = {}
    out.append("## E1's lab bank (six trainings of one lab configuration, k10, 64M)")
    out.append("")
    for exploiter, seeds in (("widet", ("1301909", "1300911")), ("fcpa6", ("1301905", "1301906"))):
        files = {}
        for seed in seeds:
            for p in sorted(glob.glob(os.path.join(e1, f"lbr6-{exploiter}-*-{seed}.csv*"))):
                name = re.match(rf"lbr6-{exploiter}-(\w+?)-{seed}\.csv", os.path.basename(p))
                if not name or "M" in name.group(1):
                    continue  # the 16M and 32M files of E2 are left out
                rows = read_rows(p)
                bad = report_check(re.sub(r"\.csv(\.gz)?$", ".json", p), rows)
                if bad:
                    out.append(bad)
                files[(name.group(1), seed)] = rows
        if not files:
            continue
        out.append(f"### {exploiter}")
        out.append("")
        out.append("| File, seed | Deals | Mean (all-in equity) | sd a deal | A6 mean | A6 sd a deal |")
        out.append("| --- | ---: | ---: | ---: | ---: | ---: |")
        sds_eq, sds_a6 = [], []
        for (f, s), r in sorted(files.items()):
            m, sd = mean_sd(r["equity"])
            ma, sda = mean_sd(r["a6"])
            sds_eq.append(sd)
            sds_a6.append(sda)
            out.append(f"| {f}, {s} | {len(r['equity'])} | {m:.1f} | {sd:.0f} | {ma:.1f} | {sda:.0f} |")
        out.append("")
        # Paired: two files on one seed.
        pairs = []
        for seed in seeds:
            names = sorted(f for f, s in files if s == seed)
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    a, b = files[(names[i], seed)], files[(names[j], seed)]
                    for fig in ("equity", "a6"):
                        d = [x - y for x, y in zip(a[fig], b[fig])]
                        md, sdd = mean_sd(d)
                        pairs.append((fig, seed, names[i], names[j], md, sdd,
                                      corr(a[fig], b[fig])))
        for fig in ("equity", "a6"):
            ps = [p for p in pairs if p[0] == fig]
            if not ps:
                continue
            rhos = sorted(p[6] for p in ps)
            sdds = sorted(p[5] for p in ps)
            n = len(files[next(iter(files))][fig])
            zs = [p[4] / (p[5] / math.sqrt(n)) for p in ps]
            out.append(f"Paired by deal, two different files on one seed ({fig}): {len(ps)} pairs; "
                       f"correlation {rhos[0]:.2f} to {rhos[-1]:.2f} (median "
                       f"{rhos[len(rhos) // 2]:.2f}); sd of the difference a deal {sdds[0]:.0f} to "
                       f"{sdds[-1]:.0f}; the pairs' z, mean square {sum(z * z for z in zs) / len(zs):.2f}"
                       " (training noise shows as a mean square above 1)")
        # A/A: one file, two seeds.
        aa = []
        for f in sorted({f for f, _ in files}):
            if all((f, s) in files for s in seeds):
                for fig in ("equity", "a6"):
                    m1, s1 = mean_sd(files[(f, seeds[0])][fig])
                    m2, s2 = mean_sd(files[(f, seeds[1])][fig])
                    n1, n2 = len(files[(f, seeds[0])][fig]), len(files[(f, seeds[1])][fig])
                    se = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
                    aa.append((fig, f, m1 - m2, se))
        for fig in ("equity", "a6"):
            zs = [d / se for g, _, d, se in aa if g == fig]
            if zs:
                mz, sz = mean_sd(zs) if len(zs) > 1 else (zs[0], 0.0)
                out.append(f"A/A, one file on two seeds ({fig}): {len(zs)} files, z "
                           + ", ".join(f"{z:+.2f}" for z in zs)
                           + f"; mean {mz:+.2f}, sd around it {sz:.2f}. Every file is read on the "
                           "same two deal sets, so the z's share one draw of the deal sets' "
                           "difference (their mean) and are not independent checks of the SE")
        out.append("")
        found[exploiter] = {
            "sd_equity": sorted(sds_eq)[len(sds_eq) // 2],
            "sd_a6": sorted(sds_a6)[len(sds_a6) // 2],
            "rho_equity": sorted(p[6] for p in pairs if p[0] == "equity")[len(pairs) // 4]
            if pairs else 0.0,
        }
    return found


def screen_section(screen: str, out: List[str]) -> Optional[dict]:
    paths = sorted(glob.glob(os.path.join(screen, "screen-lbr6-*.csv*")))
    if not paths:
        return None
    rows = {}
    for p in paths:
        agent = re.match(r"screen-lbr6-(\w+)\.csv", os.path.basename(p)).group(1)
        rows[agent] = read_rows(p)
    base = rows.get("base") or rows.get("mark3") or rows.get(sorted(rows)[0])
    out.append("## The S1a repair screen: LBR6-wide-T on Mark 3 and its arms (one seed)")
    out.append("")
    out.append("| Agent | Deals | Mean | sd a deal | A6 sd | Paired with Mark 3: correlation | sd of the difference |")
    out.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    res = {}
    for agent, r in rows.items():
        m, sd = mean_sd(r["equity"])
        _, sda = mean_sd(r["a6"])
        if r is base:
            out.append(f"| {agent} | {len(r['equity'])} | {m:.1f} | {sd:.0f} | {sda:.0f} | | |")
            res["sd_equity"], res["sd_a6"] = sd, sda
            continue
        d = [x - y for x, y in zip(r["equity"], base["equity"])]
        _, sdd = mean_sd(d)
        rho = corr(r["equity"], base["equity"])
        out.append(f"| {agent} | {len(r['equity'])} | {m:.1f} | {sd:.0f} | {sda:.0f} | {rho:.2f} | {sdd:.0f} |")
    out.append("")
    return res


def te_section(sds: Dict[str, Tuple[float, float, float]], out: List[str]) -> None:
    """sds: exploiter -> (sd a deal, correlation when paired, hands a second a thread)."""
    out.append("## Te's cost")
    out.append("")
    for k in (4, 6, 8):
        out.append(f"- {k} conditions under one {FAMILY_RATE:.0%} false-fail rate: each condition "
                   f"{1 - (1 - FAMILY_RATE) ** (1 / k):.2%}, Te ≥ {te_ratio(k):.3f} SE(Δe)")
    out.append("")
    out.append("Six conditions (fcpa6, wide-H, wide-T, each with its repeat). Deals a side for "
               "SE(Δe) = Te / 3.753; core-hours for the four readings of one exploiter (candidate "
               "and anchor, run and repeat) at the speed given; dollars at $0.024 a core-hour.")
    out.append("")
    out.append("| Exploiter (sd a deal, speed) | Te | SE(Δe) | Deals a side, unpaired | Core-hours, unpaired | Deals a side, paired | Core-hours, paired | Dollars, unpaired |")
    out.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    ratio = te_ratio(6)
    for name, (sd, rho, speed) in sds.items():
        for te in (5, 10, 15, 20, 30):
            se = te / ratio
            nu = deals_needed(sd, 0.0, se)
            npd = deals_needed(sd, rho, se)
            hu = 4 * 6 * nu / speed / 3600.0
            hp = 4 * 6 * npd / speed / 3600.0
            out.append(f"| {name} | {te} | {se:.2f} | {nu:,.0f} | {hu:,.1f} | {npd:,.0f} | {hp:,.1f} | "
                       f"${hu * PRICE_PER_CORE_HOUR:,.2f} |")
    out.append("")


def pass_section(out: List[str]) -> None:
    """What the condition passes at the gate's own size, SE(Δe) = Te / ratio: one condition
    passes when the estimate + 1.96 SE < Te, so with true rise d it passes with probability
    Φ(ratio - 1.96 - d / SE); run and repeat both pass with its square."""
    ratio = te_ratio(6)
    nd = NormalDist()
    deltas = (0, 2.5, 5, 7.5, 10, 15, 20)
    out.append("## What the condition passes at the gate's size (SE(Δe) = Te / 3.753)")
    out.append("")
    out.append("Probability that a candidate passes both the run and the repeat of one exploiter's "
               "condition, by its true rise Δe (bb/100 the exploiter wins more against it than "
               "against the anchor); the last column is the true rise passed half the time.")
    out.append("")
    out.append("| Te | SE(Δe) | " + " | ".join(f"Δe {d:g}" for d in deltas) + " | Δe passed half the time |")
    out.append("| ---: | ---: | " + " | ".join("---:" for _ in deltas) + " | ---: |")
    half = ratio - 1.96 - nd.inv_cdf(math.sqrt(0.5))
    for te in (5, 10, 15, 20, 30):
        se = te / ratio
        cells = [f"{nd.cdf(ratio - 1.96 - d / se) ** 2:.2f}" for d in deltas]
        out.append(f"| {te} | {se:.2f} | " + " | ".join(cells) + f" | {half * se:.1f} |")
    out.append("")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--e1", required=True, help="folder with E1's lbr6-*.csv(.gz) and .json")
    ap.add_argument("--mac", default=os.path.join(os.path.dirname(__file__), "..", "..", "s0",
                                                   "mac_mark3", "results", "lbr6", "fcpa6.json"))
    ap.add_argument("--screen", help="folder with the screen's screen-lbr6-*.csv")
    ap.add_argument("--widet-speed", type=float, default=30.0,
                    help="LBR6-wide-T hands a second a thread on a Mark 3-sized file (default: what "
                         "the screen measured on the cloud machine, about 30; a cloud session's "
                         "container ran the stand-in at 7.9)")
    ap.add_argument("--widet-se", type=float, default=3.5,
                    help="LBR6-wide-T's SE against Mark 3 in the screen (50,000 deals), for its sd "
                         "a deal when the deal rows are not given")
    args = ap.parse_args()
    out: List[str] = ["# The exploiter pilot's numbers (generated by pilot.py)", ""]
    lab = e1_section(args.e1, out)
    with open(args.mac) as f:
        mac = json.load(f)
    n = mac["deals"]
    sd_mac = mac["all_in_equity"]["se"] * math.sqrt(n)
    sd_mac_a6 = mac["a6"]["se"] * math.sqrt(n)
    speed_mac = mac.get("hands_per_second_per_thread") or 774.0
    out.append("## Mark 3, LBR6 fcpa6 on Kevin's Mac (20,000 deals, from its SE)")
    out.append("")
    out.append(f"+{mac['all_in_equity']['bb_per_100']:.1f} ± {mac['all_in_equity']['se']:.1f}; "
               f"sd a deal {sd_mac:.0f} (all-in equity), {sd_mac_a6:.0f} (A6); "
               f"{speed_mac:.0f} hands a second a thread")
    out.append("")
    scr = screen_section(args.screen, out) if args.screen else None
    rho_f = lab.get("fcpa6", {}).get("rho_equity", 0.0)
    rho_w = lab.get("widet", {}).get("rho_equity", 0.0)
    sds = {
        f"fcpa6, Mark 3 (sd {sd_mac:.0f}, {speed_mac:.0f} h/s)": (sd_mac, rho_f, speed_mac),
    }
    if scr:
        sds[f"wide-T and wide-H, Mark 3 (sd {scr['sd_equity']:.0f}, {args.widet_speed} h/s)"] = (
            scr["sd_equity"], rho_w, args.widet_speed)
    else:
        sd_w = args.widet_se * math.sqrt(50000)
        out.append("## Mark 3, LBR6-wide-T in the S1a screen (50,000 deals, from its SE)")
        out.append("")
        out.append(f"+344.1 ± {args.widet_se}; sd a deal {sd_w:.0f} (all-in equity); the deal rows "
                   "stay in the bucket")
        out.append("")
        for label, sd in (("Mark 3's", sd_w), ("twice Mark 3's", 2 * sd_w)):
            sds[f"wide-T and wide-H, {label} sd ({sd:.0f}, {args.widet_speed:g} h/s)"] = (
                sd, rho_w, args.widet_speed)
    out.append(f"Paired figures use the lower quartile of E1's correlation between two files on "
               f"one seed (fcpa6 {rho_f:.2f}, wide-T {rho_w:.2f}): a candidate and its anchor "
               "differ more than two trainings of one configuration, so pairing may gain less.")
    out.append("")
    te_section(sds, out)
    pass_section(out)
    print("\n".join(out))


if __name__ == "__main__":
    main()

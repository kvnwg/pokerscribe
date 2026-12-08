"""Read S_pf's trade-offs p1, p3 and p5 once, as PREREG.md fixes it ("Reading (fixed)").

    POKERSCRIBE_ROOT=<checkout> python read_tr.py OUT

OUT holds run_tr.py's shards (`e-<arm>-<kk>.json/.csv`, `t-<arm>-<table>-<kk>.json`). For each
arm X and group g (the seven tables, the tables pooled, E):
  c_g, the current setting's cost against g: x(X) - x(C) at the tables (compare.py's "replayed
  6 times", each deck one unit; pooled, each deck of each table); against LBR6-wide-T, minus
  Delta_E (its win against C minus against X, paired by deal, all-in equity).
  "costs" if c - 2.5 SE > 0, "better" (the current setting) if c + 2.5 SE < 0, otherwise "no
  difference seen"; the bound is c + 2.5 SE.
Per trade-off (p1: P1t, P1s, P1l, P1p; p3: P3; p5: P5): under the line at the tables if every
arm's bound is at most 2 at every table and pooled; a measured cost where any arm "costs"; E's
figure, bound and direction beside. P3r is reported beside (the leaf tables' draw).
Writes OUT/reading.json and prints the report.
"""
import glob
import json
import os
import sys

ROOT = os.environ.get("POKERSCRIBE_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 7))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shards  # noqa: E402
from run_tr import ARMS, BP, N_E, N_T, SEED, TABLES, table_name  # noqa: E402

STREETS = ["preflop", "flop", "turn", "river"]
TRADEOFFS = {"p1": ["P1t", "P1s", "P1l", "P1p"], "p3": ["P3"], "p5": ["P5"]}
Z = 2.5
LINE = 2.0


def verdict(c, se):
    return {"c": c, "se": se, "z": c / se if se else None, "bound": c + Z * se,
            "reads": "costs" if c - Z * se > 0 else ("better" if c + Z * se < 0 else "no difference seen")}


def over_fcpa(reports):
    """Over fcpa by street, bb/100 of the match (../../../preflop/read_b.py's sum), several shards."""
    hands = sum(r["hands"] for r in reports)
    out = {s: 0.0 for s in STREETS}
    for r in reports:
        for label, g in r["stats"]["by_size"].items():
            out[label.split()[0]] += g["over_fcpa"]
    return {s: v / 100.0 / hands * 100 for s, v in out.items()}


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = max(0, min(len(xs) - 1, int(-(-q * len(xs) // 1)) - 1))  # nearest rank
    return xs[k]


def counts_of(reports):
    """The preflop search's counts summed over the shards, its solve times joined."""
    vals = [v for r in reports for v in (r.get("pfsearch") or {}).values()]
    c = shards.sum_counts(vals)
    ms = c.pop("preflop_solve_ms", None) or [x for r in reports for x in r.get("preflop_solve_ms", [])]
    if ms:
        c["solve_ms"] = {"count": len(ms), "p50": pct(ms, 0.5), "p95": pct(ms, 0.95),
                         "p99": pct(ms, 0.99), "worst": max(ms)}
    return c


def e_figures(out):
    rows = {a: sorted(glob.glob(os.path.join(out, f"e-{a}-[0-9][0-9].csv"))) for a in ARMS}
    reps = {a: sorted(glob.glob(os.path.join(out, f"e-{a}-[0-9][0-9].json"))) for a in ARMS}
    res = {}
    for a in ARMS:
        m = shards.merge_lbr6(rows[a], reps[a], minus=[] if a == "C" else rows["C"])
        if m["deals"] != N_E:
            raise SystemExit(f"E, {a}: {m['deals']} deals, not {N_E}")
        loaded = [json.load(open(p)) for p in reps[a]]
        if any(r["seed"] != SEED["e"] for r in loaded):
            raise SystemExit(f"E, {a}: a shard not on seed {SEED['e']}")
        cpu = sum(json.load(open(p[:-5] + ".done.json"))["cpu_seconds"] for p in reps[a])
        res[a] = {"against": loaded[0]["against"], "figures": {k: m[k] for k in ("actual", "all_in_equity", "a6")},
                  "illegal_lbr6": m["illegal_lbr6"], "illegal_opponents": m["illegal_opponents"],
                  "counts": counts_of(loaded), "over_fcpa": over_fcpa(loaded), "cpu_hours": cpu / 3600}
        if a != "C":
            res[a]["minus_C"] = m["minus"]
            d = m["minus"]["all_in_equity"]
            res[a]["c_E"] = verdict(-d["bb100"], d["se"])
    return res


def t_figures(out):
    res = {}
    for a, opts in list(ARMS.items())[1:]:
        saves = sorted(glob.glob(os.path.join(out, f"t-{a}-*-[0-9][0-9].json")))
        m = shards.merge_tables(saves)
        if m["other"] != table_name(opts) or m["base"] != table_name(""):
            raise SystemExit(f"T, {a}: not {a} against C ({m['other']} against {m['base']})")
        row = {"tables": {}, "hands": m["all"]["hands"]}
        for i, t in enumerate(TABLES):
            tt = m["tables"][t]
            if tt["hands"] != N_T or tt["seed"] != SEED["t"] + i:
                raise SystemExit(f"T, {a}, {t}: {tt['hands']} hands on {tt['seed']}")
            r = tt["replayed"]
            row["tables"][t] = dict(verdict(r["bb100"], r["se"]), differ=tt["differ"],
                                    raw=tt.get("difference"), cpu_seconds=tt.get("cpu_seconds"),
                                    **{k: tt[k] for k in ("agent", "problems", "other_problems") if k in tt})
        p = m["all"]["replayed"]
        row["pooled"] = verdict(p["bb100"], p["se"])
        cpu = sum(json.load(open(s[:-5] + ".done.json"))["cpu_seconds"] for s in saves)
        row["cpu_hours"] = cpu / 3600
        res[a] = row
    return res


def main(out):
    E, T = e_figures(out), t_figures(out)
    arms = {}
    for a in list(ARMS)[1:]:
        groups = dict(T[a]["tables"], pooled=T[a]["pooled"])
        arms[a] = {"tables": {g: {k: v[k] for k in ("c", "se", "z", "bound", "reads")} for g, v in groups.items()},
                   "E": E[a]["c_E"],
                   "under_line_at_tables": all(v["bound"] <= LINE for v in groups.values()),
                   "costs_at": [g for g, v in groups.items() if v["reads"] == "costs"]
                   + (["E"] if E[a]["c_E"]["reads"] == "costs" else []),
                   "better_at": [g for g, v in groups.items() if v["reads"] == "better"]
                   + (["E"] if E[a]["c_E"]["reads"] == "better" else [])}
    trade = {}
    for p, members in TRADEOFFS.items():
        trade[p] = {"arms": members,
                    "under_line_at_tables": all(arms[a]["under_line_at_tables"] for a in members),
                    "measured_costs": {a: {g: (arms[a]["tables"][g] if g != "E" else arms[a]["E"])
                                           for g in arms[a]["costs_at"]} for a in members if arms[a]["costs_at"]},
                    "E": {a: arms[a]["E"] for a in members}}
    reading = {"file": BP, "E": E, "T": T, "arms": arms, "tradeoffs": trade, "z": Z, "line": LINE}
    with open(os.path.join(out, "reading.json"), "w") as f:
        json.dump(reading, f, indent=1, sort_keys=True)

    print(f"S_pf's trade-offs p1, p3, p5 on pfsearch:{BP} (PREREG.md), read once")
    c = E["C"]["figures"]["all_in_equity"]
    print(f"  E, LBR6-wide-T against C: {c['bb100']:+.2f} ± {c['se']:.2f} bb/100 over {N_E:,} deals")
    for a in list(ARMS)[1:]:
        x = arms[a]
        e = x["E"]
        print(f"  {a:4} E: c {e['c']:+.2f} ± {e['se']:.2f} (bound {e['bound']:+.2f}, {e['reads']}); "
              f"tables pooled c {x['tables']['pooled']['c']:+.2f} ± {x['tables']['pooled']['se']:.2f} "
              f"(bound {x['tables']['pooled']['bound']:+.2f}); worst table bound "
              f"{max(v['bound'] for v in x['tables'].values()):+.2f}; under the line at the tables: "
              f"{'yes' if x['under_line_at_tables'] else 'no'}; costs at {x['costs_at'] or 'none'}; "
              f"better at {x['better_at'] or 'none'}")
        print("        " + ", ".join(f"{t} {x['tables'][t]['c']:+.2f} ± {x['tables'][t]['se']:.2f}" for t in TABLES))
    for p, v in trade.items():
        print(f"  {p}: under the line at the tables {'yes' if v['under_line_at_tables'] else 'no'}; "
              f"measured costs {v['measured_costs'] or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1])

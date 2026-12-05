"""Read S1b step 3(b) once, as PREREG.md fixes it ("Reading (fixed)"), from `run_b.sh`'s results.

    python docs/research/runs/s1b/preflop/read_b.py [FILES]

FILES is the scratch folder with the full files (`run_b.sh`'s `$S/files/pre`: E's deal rows and
compare.py's saves); without it, E's rows come from `results/*.csv.gz` and T from the reduced
files (`results/T-*.json`, each deck's sum), which give the same figures.

For each menu X (Q_re, Q_op), against R (B, the baseline):
1. The preflop leak falls if De_X + 2.5 SE < 0 (LBR6-wide-T against X minus against R, paired
   by deal, all-in equity) and X's preflop total over fcpa (by size) is below R's.
2. The tables don't lose if x_T + 1.96 SE_T >= 0 (X against R, "replayed 6 times", the seven
   training tables pooled, each deck of each table one unit).
3. Both: X's sizes are worth (c)'s budget, and a plan for the paid step goes to the manager.

Reported beside, never judged: E's actual and A6 figures, each arm's own figure, each table,
the over-fcpa totals by street, the illegal actions. Writes `results/reading_b.json`.
"""
import gzip
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "tools"))
import shards  # noqa: E402

RES = os.path.join(HERE, "results")
ARMS = {"Qre": "six-lean-reraises", "Qop": "six-lean-opens"}
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
STREETS = ["preflop", "flop", "turn", "river"]


def rows_path(arm, files, tmp):
    if files and os.path.exists(os.path.join(files, f"E-{arm}.csv")):
        return os.path.join(files, f"E-{arm}.csv")
    out = os.path.join(tmp, f"E-{arm}.csv")
    with gzip.open(os.path.join(RES, f"E-{arm}.csv.gz"), "rb") as src, open(out, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return out


def over_fcpa(report):
    """The over-fcpa totals by street in bb/100 of the match (lbr6_sizes.py's sum)."""
    hands = report["hands"]
    out = {s: 0.0 for s in STREETS}
    for label, g in report["stats"]["by_size"].items():
        out[label.split()[0]] += g["over_fcpa"]
    return {s: v / 100.0 / hands * 100 for s, v in out.items()}


def cluster(deck_sums, hands):
    g = len(deck_sums)
    m = sum(deck_sums) / hands
    per = hands / g
    ss = sum((s - per * m) ** 2 for s in deck_sums)
    return 100 * m, 100 * math.sqrt(ss * g / (g - 1)) / hands


def tables(arm, files):
    """Per table and pooled "replayed 6 times", X against R."""
    saves = [os.path.join(files, f"T-{arm}-{t}.json") for t in TABLES] if files else []
    if saves and all(os.path.exists(p) for p in saves):
        m = shards.merge_tables(saves)
        per = {t: m["tables"][t]["replayed"] for t in TABLES}
        return per, m["all"]["replayed"], m["all"]["hands"]
    per, sums, hands = {}, [], 0
    for t in TABLES:
        tt = json.load(open(os.path.join(RES, f"T-{arm}-{t}.json")))["tables"][t]
        x, se = cluster(tt["deck_sums"], tt["hands"])
        per[t] = {"bb100": x, "se": se}
        sums += tt["deck_sums"]
        hands += tt["hands"]
    x, se = cluster(sums, hands)
    return per, {"bb100": x, "se": se}, hands


def main(files=None):
    tmp = tempfile.mkdtemp()
    try:
        r_rows = rows_path("R", files, tmp)
        reports = {a: json.load(open(os.path.join(RES, f"E-{a}.json"))) for a in ["R", *ARMS]}
        fcpa = {a: over_fcpa(r) for a, r in reports.items()}
        out = {"arms": {}}
        print("S1b step 3(b), read once (PREREG.md)")
        r = reports["R"]
        print(f"  R: LBR6-wide-T {r['all_in_equity']['bb_per_100']:+.1f} ± "
              f"{r['all_in_equity']['se']:.1f} bb/100 (all-in equity); preflop over fcpa "
              f"{fcpa['R']['preflop']:.1f}")
        for arm, menu in ARMS.items():
            m = shards.merge_lbr6([rows_path(arm, files, tmp)], minus=[r_rows])
            de = m["minus"]["all_in_equity"]
            leak = de["bb100"] + 2.5 * de["se"] < 0 and fcpa[arm]["preflop"] < fcpa["R"]["preflop"]
            per, pooled, hands = tables(arm, files)
            guard = pooled["bb100"] + 1.96 * pooled["se"] >= 0
            rep = reports[arm]
            out["arms"][arm] = {
                "menu": menu,
                "E": {"all_in_equity": rep["all_in_equity"], "actual": rep["actual"],
                      "a6": rep["a6"], "illegal_lbr6": rep["illegal_lbr6"],
                      "illegal_opponents": rep["illegal_opponents"]},
                "De": m["minus"],
                "over_fcpa": fcpa[arm],
                "T": {"tables": per, "pooled": pooled, "hands": hands},
                "leak_falls": leak,
                "tables_dont_lose": guard,
                "worth_c_budget": leak and guard,
            }
            print(f"\n  {arm} ({menu}):")
            print(f"    E: {rep['all_in_equity']['bb_per_100']:+.1f} ± {rep['all_in_equity']['se']:.1f}; "
                  f"De {de['bb100']:+.1f} ± {de['se']:.1f} bb/100 (z {de['bb100'] / de['se']:+.2f}); "
                  f"actual {m['minus']['actual']['bb100']:+.1f} ± {m['minus']['actual']['se']:.1f}, "
                  f"A6 {m['minus']['a6']['bb100']:+.1f} ± {m['minus']['a6']['se']:.1f}")
            print("    over fcpa by street, X against R: " + ", ".join(
                f"{s} {fcpa[arm][s]:.1f} ({fcpa['R'][s]:.1f})" for s in STREETS))
            for t in TABLES:
                print(f"    {t:9} {per[t]['bb100']:+7.1f} ± {per[t]['se']:5.1f}")
            print(f"    pooled    {pooled['bb100']:+7.1f} ± {pooled['se']:5.1f} bb/100 over "
                  f"{hands:,} hands")
            print(f"    1. the preflop leak falls: {'yes' if leak else 'no'}; "
                  f"2. the tables don't lose: {'yes' if guard else 'no'}; "
                  f"3. worth (c)'s budget: {'yes' if leak and guard else 'no'}")
        out["R"] = {"E": reports["R"]["all_in_equity"], "over_fcpa": fcpa["R"]}
        json.dump(out, open(os.path.join(RES, "reading_b.json"), "w"), indent=1)
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

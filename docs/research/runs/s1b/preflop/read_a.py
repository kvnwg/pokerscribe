"""Read S1b step 3(a) once, as PREREG.md fixes it ("Reading (fixed)"), from `run_a.sh`'s shards.

    python docs/research/runs/s1b/preflop/read_a.py [FILES [RESULTS]]

FILES is `run_a.sh`'s scratch folder (`$S/files/pre/a`: E's deal rows and compare.py's full
saves); without it, E's rows come from `results/a/*.csv.gz` and T from the reduced files
(`results/a/T-A-*.json`, each deck's sum), which give the same figures. RESULTS is the folder
of `run_a.sh`'s results (default `results/a`), R's E beside it in `results/`.

A is B with the preflop search of pots of two on (`pfsearch:`), against R (B):
1. The preflop leak falls if De_A + 2.5 SE < 0 (LBR6-wide-T against A minus against R, paired
   by deal on E's seed, all-in equity) and A's preflop total over fcpa (by size) is below R's.
2. The tables don't lose if x_T + 1.96 SE_T >= 0 (A against R, "replayed 6 times", the seven
   training tables pooled, each deck of each table one unit).
3. Both: (b) with preflop search on is worth registering.

Reported beside, never judged: E's actual and A6 figures, A's own figure, each table, the
over-fcpa totals by street, the illegal actions, A's search counts. Writes `reading_a.json`
in RESULTS.
"""
import glob
import gzip
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "tools"))
sys.path.insert(0, HERE)
import shards  # noqa: E402
from pilot_a import illegal  # noqa: E402
from read_b import STREETS, TABLES, cluster, over_fcpa, rows_path  # noqa: E402

RES = os.path.join(HERE, "results")


def unzip(path, tmp):
    out = os.path.join(tmp, os.path.basename(path)[:-3])
    with gzip.open(path, "rb") as src, open(out, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return out


def over_fcpa_of(reports):
    """over_fcpa (read_b) of several shards' reports as one: the by-size sums and hands added."""
    merged = {"hands": sum(r["hands"] for r in reports), "stats": {"by_size": {}}}
    for r in reports:
        for label, g in r["stats"]["by_size"].items():
            m = merged["stats"]["by_size"].setdefault(label, {"over_fcpa": 0.0})
            m["over_fcpa"] += g["over_fcpa"]
    return over_fcpa(merged)


def tables(files, res):
    """Per table and pooled "replayed 6 times", A against R; the problems and replays beside."""
    saves = sorted(glob.glob(os.path.join(files, "T-A-*-*.json"))) if files else []
    if saves:
        m = shards.merge_tables(saves)
        per = {t: m["tables"][t]["replayed"] for t in TABLES}
        hands = m["all"]["hands"]
        pooled = m["all"]["replayed"]
        beside = {"R": {}, "A": {}, "unreplayable": 0}
        for p in saves:
            for t in json.load(open(p))["tables"].values():
                for arm, key in (("R", "problems"), ("A", "other_problems")):
                    for k, v in t[key].items():
                        beside[arm][k] = beside[arm].get(k, 0) + v
                beside["unreplayable"] += t["agent"]["unreplayable"]
        return per, pooled, hands, beside
    per, sums, hands = {}, [], 0
    for t in TABLES:
        decks, n = [], 0
        for p in sorted(glob.glob(os.path.join(res, f"T-A-{t}-*.json"))):
            tt = json.load(open(p))["tables"][t]
            decks += tt["deck_sums"]
            n += tt["hands"]
        x, se = cluster(decks, n)
        per[t] = {"bb100": x, "se": se}
        sums += decks
        hands += n
    x, se = cluster(sums, hands)
    return per, {"bb100": x, "se": se}, hands, None


def main(files=None, res=None):
    res = res or os.path.join(RES, "a")
    tmp = tempfile.mkdtemp()
    try:
        r_rows = rows_path("R", None if files is None else os.path.dirname(files), tmp)
        shard_reports = sorted(glob.glob(os.path.join(res, "E-A-*.json")))
        if files and glob.glob(os.path.join(files, "E-A-*.csv")):
            a_rows = sorted(glob.glob(os.path.join(files, "E-A-*.csv")))
        else:
            a_rows = [unzip(p, tmp) for p in sorted(glob.glob(os.path.join(res, "E-A-*.csv.gz")))]
        m = shards.merge_lbr6(a_rows, shard_reports, minus=[r_rows])
        reports = [json.load(open(p)) for p in shard_reports]
        counts = shards.sum_counts([v for r in reports for v in (r.get("pfsearch") or {}).values()])
        r_rep = json.load(open(os.path.join(RES, "E-R.json")))
        fcpa = {"R": over_fcpa(r_rep), "A": over_fcpa_of(reports)}
        de = m["minus"]["all_in_equity"]
        leak = de["bb100"] + 2.5 * de["se"] < 0 and fcpa["A"]["preflop"] < fcpa["R"]["preflop"]
        per, pooled, hands, beside = tables(files, res)
        guard = pooled["bb100"] + 1.96 * pooled["se"] >= 0
        bad = {} if beside is None else {arm: illegal(beside[arm]) for arm in ("R", "A")
                                          if illegal(beside[arm])}
        out = {
            "E": {"deals": len(shards.read_lbr6_rows(a_rows)), "A": {k: m[k] for k in ("actual", "all_in_equity", "a6")},
                  "illegal_lbr6": m["illegal_lbr6"], "illegal_opponents": m["illegal_opponents"],
                  "seconds": m["seconds"], "pfsearch": counts},
            "R": {"E": r_rep["all_in_equity"]},
            "De": m["minus"],
            "over_fcpa": fcpa,
            "T": {"tables": per, "pooled": pooled, "hands": hands, "problems": beside,
                  "illegal": bad},
            "leak_falls": leak,
            "tables_dont_lose": guard,
            "worth_registering_b_with_search": leak and guard,
        }
        print("S1b step 3(a), read once (PREREG.md)")
        print(f"  R: LBR6-wide-T {r_rep['all_in_equity']['bb_per_100']:+.1f} ± "
              f"{r_rep['all_in_equity']['se']:.1f} bb/100 (all-in equity)")
        a = m["all_in_equity"]
        print(f"  A (pfsearch:): E {a['bb100']:+.1f} ± {a['se']:.1f} over {out['E']['deals']:,} deals; "
              f"De {de['bb100']:+.1f} ± {de['se']:.1f} bb/100 (z {de['bb100'] / de['se']:+.2f}); "
              f"actual {m['minus']['actual']['bb100']:+.1f} ± {m['minus']['actual']['se']:.1f}, "
              f"A6 {m['minus']['a6']['bb100']:+.1f} ± {m['minus']['a6']['se']:.1f}")
        print(f"  illegal in E: LBR6 {m['illegal_lbr6']}, A {m['illegal_opponents']}; "
              f"A's counts {counts}")
        print("  over fcpa by street, A against R: " + ", ".join(
            f"{s} {fcpa['A'][s]:.1f} ({fcpa['R'][s]:.1f})" for s in STREETS))
        for t in TABLES:
            print(f"  {t:9} {per[t]['bb100']:+7.1f} ± {per[t]['se']:5.1f}")
        print(f"  pooled    {pooled['bb100']:+7.1f} ± {pooled['se']:5.1f} bb/100 over {hands:,} hands")
        if beside is not None:
            print(f"  at the tables: {beside['unreplayable']} decisions the engine could not replay; "
                  f"illegal or always wrong (pilot_a.illegal) {bad or 'none'}")
        print(f"  1. the preflop leak falls: {'yes' if leak else 'no'}; "
              f"2. the tables don't lose: {'yes' if guard else 'no'}; "
              f"3. (b) with preflop search on worth registering: {'yes' if leak and guard else 'no'}")
        json.dump(out, open(os.path.join(res, "reading_a.json"), "w"), indent=1)
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main(*sys.argv[1:3])

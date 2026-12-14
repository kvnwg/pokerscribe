"""The seven tables' splits pooled as the run pools them (DIAGNOSIS.md, section 3): the mean over
the tables of each table's bb/100, its SE the root of the summed squared SEs over 7 (the tables
are independent). A part missing at a table counts 0 there.

    python -I docs/research/runs/s1b/r0_search/diagnosis/pooled.py results/stations.json results/maniacs.json ...

Each file is analyze.py's output for one table. Prints, for every split, each part's figure per
table and pooled, and the weak-bet table (analyze.py, weak_bets) by table.
"""
import collections
import json
import math
import sys

SPLITS = ("by_pot_before_app", "by_split_street", "by_pot_and_street", "by_phase", "by_action",
          "by_action_and_pot", "by_action_and_players", "by_position", "by_preflop_all_in")


def main():
    reports = [r for f in sys.argv[1:] for r in json.load(open(f))]
    n = len(reports)
    out = {"tables": [r["table"] for r in reports],
           "R+ - B0": {r["table"]: r["R+ - B0"] for r in reports},
           "base_ok": {r["table"]: f'{r["base_ok"]} of {r["hands"]}' for r in reports},
           "label_reconcile": {r["table"]: {"contradictions": len(r["label_reconcile"]["violations"]),
                                            "struck": r["label_reconcile"]["struck"]} for r in reports},
           "unique": {r["table"]: f'{r["unique"]} of {r["diverged"]}' for r in reports}}
    tot = [r["R+ - B0"] for r in reports]
    out["R+ - B0"]["pooled"] = [round(sum(b for b, _ in tot) / n, 2),
                                round(math.sqrt(sum(s * s for _, s in tot)) / n, 2)]
    for name in SPLITS:
        parts = collections.defaultdict(dict)
        for r in reports:
            for p in r[name]:
                parts[p["part"]][r["table"]] = (p["bb100"], p["se"])
        rows = []
        for part, by in parts.items():
            bb = sum(by.get(t, (0.0, 0.0))[0] for t in out["tables"]) / n
            se = math.sqrt(sum(by.get(t, (0.0, 0.0))[1] ** 2 for t in out["tables"])) / n
            rows.append({"part": part, "pooled": [round(bb, 2), round(se, 2)],
                         "by_table": {t: list(v) for t, v in by.items()}})
        rows.sort(key=lambda x: x["pooled"][0])
        out[name] = rows
    out["weak_bets_after_the_flop"] = {r["table"]: r["weak_bets_after_the_flop"] for r in reports}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

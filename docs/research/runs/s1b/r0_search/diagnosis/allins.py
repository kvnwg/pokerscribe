"""The preflop flags of R+ (all in 100bb deep with a hand outside the top 5%, AA folded) by how
the tree read the spot (docs/research/runs/s1b/r0_search/DIAGNOSIS.md, section 2).

    python -I docs/research/runs/s1b/r0_search/diagnosis/allins.py SPOTS.json [REREAD.json ...]

SPOTS.json is spots.py's output; each REREAD.json is spots.py --from's (a strategy's probability
of the all-in at each spot). For each flagged spot:
- the level the tree read it at: the raises before R+'s decision on the abstract line (0 an open,
  1 a 3-bet, 2 a 4-bet, 3 or more a 5-bet or later) and on the real one;
- whether a limp was read as the 2.5bb open (the abstract line has more raises than the real);
- whether all-in was the only raise on R+'s menu there;
- whether B0 made the same move.
With each hand's run figure (R+ minus B0, replayed and luck-adjusted) summed over the flagged hands
of a table, per 100 hands of the table's 30,000, the SE clustered by deck.
"""
from __future__ import annotations

import collections
import json
import math
import sys

HANDS = 30000
DECKS = 5000


def level(n):
    return ("an open" if n == 0 else "a 3-bet" if n == 1 else "a 4-bet" if n == 2 else "a 5-bet or later")


def classify(sp):
    abstract = sum(1 for w in sp["abstract_line"] if " raise to " in w)
    real = sum(1 for e in sp["real_log"] if e[1] == "raise")
    raises = [m for m in sp["menu"] if m[0] == "raise"]
    return {"abstract_level": level(abstract), "real_level": level(real),
            "limp_read_as_open": abstract > real,
            "only_raise_is_all_in": len(raises) == 1 and raises[0][2] == "all-in",
            "same_as_b0": sp["same_as_b0"]}


def cluster(cells):
    vals = [cells.get(d, 0.0) for d in range(DECKS)]
    m = sum(vals) / HANDS
    per = HANDS / DECKS
    ss = sum((x - per * m) ** 2 for x in vals)
    return round(100 * m, 2), round(100 * math.sqrt(ss * DECKS / (DECKS - 1)) / HANDS, 2)


def main():
    spots = json.load(open(sys.argv[1]))
    rereads, folds = {}, {}
    for path in sys.argv[2:]:
        for r in json.load(open(path)):
            key = (r["table"], r["k"], r["decision"])
            rereads.setdefault(key, {}).update(r["all_in"])
            for name, ps in r["probs"].items():
                folds.setdefault(key, {})[name] = round(sum(p for m, p in ps if m == "fold"), 4)
    out = {"tables": {}, "aa_folds": []}
    pooled = collections.Counter()
    for table in sorted({e["table"] for e in spots}):
        es = [e for e in spots if e["table"] == table and e["label"].startswith("all in")]
        flags = sum(e["count"] for e in es)
        found = [f for e in es for f in e.get("found", [])]
        kinds = collections.Counter()
        cells = collections.defaultdict(float)
        split_cells = {True: collections.defaultdict(float), False: collections.defaultdict(float)}
        probs = collections.defaultdict(list)
        for f in found:
            w = 1.0 / len(f["spots"])
            cells[f["k"] // 6] += f["resampled"]
            for sp in f["spots"]:
                c = classify(sp)
                split_cells[c["limp_read_as_open"]][f["k"] // 6] += w * f["resampled"]
                key = (f"read as {c['abstract_level']}"
                       + (f" (really {c['real_level']}: limps read as opens)" if c["limp_read_as_open"] else "")
                       + ("; all-in the menu's only raise" if c["only_raise_is_all_in"] else ""))
                kinds[key] += w
                pooled[key] += w
                kinds["B0 made the same move"] += w * c["same_as_b0"]
                for name, p in rereads.get((table, f["k"], sp["decision"]), {}).items():
                    if p is not None:
                        probs[name].append(p)
        by_cls = collections.Counter(e["cls"] for e in es for _ in range(e["count"]))
        bb, se = cluster(cells)
        out["tables"][table] = {
            "flags": flags, "placed": len(found),
            "classes": by_cls.most_common(),
            "kinds": {k: round(v, 2) for k, v in sorted(kinds.items(), key=lambda x: -x[1])},
            "R+ - B0 in the flagged hands": [bb, se],
            "of which limps read as opens": list(cluster(split_cells[True])),
            "of which not": list(cluster(split_cells[False])),
            "mean all-in probability": {n: round(sum(v) / len(v), 3) for n, v in probs.items()},
        }
    for e in spots:
        if e["label"] == "folded AA before the flop":
            for f in e.get("found", []):
                for sp in f["spots"]:
                    out["aa_folds"].append({"table": e["table"], "k": f["k"], "pos": f["pos"], "cards": f["cards"],
                                            "abstract_line": sp["abstract_line"], "real_log": sp["real_log"],
                                            "menu": sp["menu"], "pot_bb": sp["pot_bb"], "to_call_bb": sp["to_call_bb"],
                                            "resampled": f["resampled"], **classify(sp),
                                            "fold_probability": folds.get((e["table"], f["k"], sp["decision"]), {})})
    out["pooled_kinds"] = {k: round(v, 2) for k, v in sorted(pooled.items(), key=lambda x: -x[1])}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

"""S1a's free check: every reading of declared.md from eval/, in one JSON (free_check.json) and
a few lines of text.

    python summarize_free.py WORK REPO

WORK holds eval/ (eval.sh's results); REPO is the repository (for tools/compare.py's summary).
"""
import csv
import glob
import json
import math
import os
import sys

w, repo = sys.argv[1], sys.argv[2]
sys.path[:0] = [os.path.join(repo, "tools"), repo]
from compare import summary  # noqa: E402

ev = os.path.join(w, "eval")
out = {"arena": {}, "lbr6": {}, "lbr6_paired": {}, "tables": {}, "br6": {}, "variants": []}
BAR, Z = -2.0, 2.5


def arena(path):
    d = json.load(open(path))
    r = d["results"][1]  # the candidate's place (one seat; the lineup's file 1)
    deals = d["deals"]
    x, se = r["bb_per_100"], r["se"]
    return {"deals": deals, "x": x, "se": se, "sd_a_deal": se * math.sqrt(deals),
            "x_minus_2_5_se": x - Z * se, "no_worse": x - Z * se > BAR,
            "aivat": r["aivat"]["bb_per_100"], "aivat_se": r["aivat"]["se"],
            "illegal": r["illegal_actions"], "hands_per_second": d["timing"]["hands_per_second"],
            "field": d["results"][0]["bb_per_100"]}


for p in sorted(glob.glob(f"{ev}/arena-*.json")):
    out["arena"][os.path.basename(p)[6:-5]] = arena(p)


def rows(path):
    with open(path) as f:
        return {int(r["deal"]): r for r in csv.DictReader(f)}


def stat(values):
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1))
    return {"bb_per_100": m, "se": sd / math.sqrt(n), "sd_a_deal": sd, "deals": n}


lbr = {}
for p in sorted(glob.glob(f"{ev}/lbr6-*.csv")):
    name = os.path.basename(p)[5:-4]
    if not os.path.exists(p[:-4] + ".json"):
        continue  # still running
    rs = rows(p)
    lbr[name] = rs
    out["lbr6"][name] = {k: stat([float(r[k]) / int(r["hands"]) for r in rs.values()])
                         for k in ("a6", "all_in_equity")}


def per_deal(rs, k):
    return [float(rs[i][k]) / int(rs[i]["hands"]) for i in sorted(rs)]


# Paired by deal: each fcpa6 file minus I, minus A (the control) and minus C, on each seed, and
# pooled over the seeds where both were read (independent deals, so the rows pool).
pooled = {}
for name, rs in lbr.items():
    parts = name.split("-")
    kind = parts[0]
    if kind not in ("fcpa6", "widet"):
        continue
    seed, who = parts[-1], "-".join(parts[1:-1])
    for base in ("I", "A", "C"):
        other = lbr.get(f"{kind}-{base}-{seed}")
        if other is None or base == who:
            continue
        pair = {}
        for k in ("a6", "all_in_equity"):
            d = [x - y for x, y in zip(per_deal(rs, k), per_deal(other, k))]
            st = stat(d)
            st["z"] = st["bb_per_100"] / st["se"] if st["se"] else None
            pair[k] = st
            if kind == "fcpa6":
                pooled.setdefault((who, base, k), []).extend(d)
        pair["lbr6_wins_more_at_2_5"] = (pair["a6"]["z"] or 0) >= Z
        label = "" if kind == "fcpa6" else "wide-T "
        out["lbr6_paired"][f"{label}{who} minus {base}, seed {seed}"] = pair
# Between schedules on the same deals (seed 1301905), the comparisons NO_WORSE.md cites.
for who, base in (("var-f18e2", "var-f32e2"), ("var-all", "var-f18e2"), ("var-f32e8", "var-f32e2"),
                  ("var-f4e4", "var-f8e8"), ("var-f4e4", "var-all")):
    a, b = lbr.get(f"fcpa6-{who}-1301905"), lbr.get(f"fcpa6-{base}-1301905")
    if a is None or b is None:
        continue
    pair = {}
    for k in ("a6", "all_in_equity"):
        st = stat([x - y for x, y in zip(per_deal(a, k), per_deal(b, k))])
        st["z"] = st["bb_per_100"] / st["se"] if st["se"] else None
        pair[k] = st
    out["lbr6_paired"][f"{who} minus {base}, seed 1301905"] = pair
out["lbr6_paired_pooled"] = {}
for (who, base, k), d in sorted(pooled.items()):
    if len(d) == 20000:
        continue  # read on one seed only
    st = stat(d)
    st["z"] = st["bb_per_100"] / st["se"] if st["se"] else None
    out["lbr6_paired_pooled"].setdefault(f"{who} minus {base}", {})[k] = st

for cand in ("C", "f4e4"):
    values, units, per_table = [], [], {}
    for p in sorted(glob.glob(f"{ev}/tables-{cand}-*.json")):
        t = os.path.basename(p)[len(f"tables-{cand}-"):-5]
        per = json.load(open(p))["tables"][t]
        decks = per["decks"]
        m, se = summary(per["resampled"], decks)
        d, de = summary(per["diffs"], decks)
        per_table[t] = {"hands": len(decks), "differ": per["replayed"], "replayed_6": m, "se": se,
                        "z": m / se if se else None, "raw_difference": d, "raw_se": de,
                        "seconds": per["seconds"]}
        values += per["resampled"]
        units += [(t, u) for u in decks]
    if not values:
        continue
    m, se = summary(values, units)
    out["tables"][cand] = {"per_table": per_table, "pooled": {
        "tables": len(per_table), "hands": len(values), "replayed_6": m, "se": se, "z": m / se,
        "x_minus_2_5_se": m - Z * se, "no_worse": m - Z * se > BAR,
        "sd_a_hand": se * math.sqrt(len(values))}}

for p in sorted(glob.glob(f"{ev}/br6-*.json")):
    try:
        lines = [json.loads(x) for x in open(p) if x.startswith("{")]
    except json.JSONDecodeError:
        continue
    if lines:
        out["br6"][os.path.basename(p)[4:-5]] = lines[-1]
for line in open(f"{ev}/variants.jsonl"):
    out["variants"].append(json.loads(line))
json.dump(out, open(os.path.join(w, "free_check.json"), "w"), indent=1)

for k, a in out["arena"].items():
    print(f"arena {k:12s} x {a['x']:+6.2f} ± {a['se']:.2f} (sd {a['sd_a_deal']:.0f}), x - 2.5 SE "
          f"{a['x_minus_2_5_se']:+6.2f}, AIVAT {a['aivat']:+6.2f} ± {a['aivat_se']:.2f}, deals {a['deals']}")
for k, p in out["lbr6_paired"].items():
    a, e = p["a6"], p["all_in_equity"]
    print(f"lbr6 {k:32s} A6 {a['bb_per_100']:+6.2f} ± {a['se']:.2f} (z {a['z'] or 0:+.2f}); "
          f"all-in equity {e['bb_per_100']:+6.2f} ± {e['se']:.2f}")
for k, p in out["lbr6_paired_pooled"].items():
    a = p["a6"]
    print(f"lbr6 pooled {k:22s} A6 {a['bb_per_100']:+6.2f} ± {a['se']:.2f} (z {a['z'] or 0:+.2f}, "
          f"sd {a['sd_a_deal']:.0f})")
for k, s_ in out["lbr6"].items():
    print(f"lbr6 {k:28s} A6 {s_['a6']['bb_per_100']:+7.2f} ± {s_['a6']['se']:.2f}; all-in equity "
          f"{s_['all_in_equity']['bb_per_100']:+7.2f} ± {s_['all_in_equity']['se']:.2f}")
for cand, tb in out["tables"].items():
    for t, s_ in tb["per_table"].items():
        print(f"tables {cand} {t:9s} replayed 6 {s_['replayed_6']:+7.2f} ± {s_['se']:.2f} "
              f"({s_['differ']} of {s_['hands']} differ)")
    s_ = tb["pooled"]
    print(f"tables {cand} pooled {s_['replayed_6']:+6.2f} ± {s_['se']:.2f} (z {s_['z']:+.2f}), "
          f"x - 2.5 SE {s_['x_minus_2_5_se']:+6.2f}, sd a hand {s_['sd_a_hand']:.0f}")
for k, b in out["br6"].items():
    print(f"br6 {k}: {json.dumps(b)[:300]}")

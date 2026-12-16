"""The free check's readings read once (PLAN.md section 8, plan.json): every item's figures and
the stop rules, from the small results readings.sh keeps (results/readings/).

    python3 summarize.py [RESULTS] [--plan plan.json] [--out summary.json] [--dry]

Prints and writes one JSON object: the items' figures and `stop`, the list of stop rules that
fired (empty: the free check passes). With --dry, the sizes and seeds are not checked against
plan.json (the dry run's small sizes). Standard library, tools/shards.py and
tools/s1b_bp2/read.py's cluster (the deck-clustered SE).

The rules (plan.json "items", each with its "stop"):
- (i) Vlm minus C at the seven tables, compare.py's "replayed 6 times" value, each deck of each
  table one unit: stop if pooled z < -2 or a table's z < -3; the off-tree share by street,
  pooled over the tables: stop if Vlm's is above C's at two-proportion z > 3 on any street.
- (ii) LBR6-fcpa6, De = against Vlm minus against C, all-in equity, deal by deal on the same
  deals with the same exploiter: stop if De + 1.96 SE > 10 bb/100, or an illegal action.
- (iii) the arena, reported (an illegal action stops).
- (iv) BR6, reported: each seat's value and the mean of the six (SE from the seats' SEs).
- (v) the leaf build and S against Vlm at the seven tables: stop if a step failed (readings.sh
  stops there), S's pooled z < -2, a decision of S's the engine could not replay, or in the
  searcher's counts an unsolved or unmet decision or an illegal action. Under amendment 5, S is
  S_off (multi=off) on the amendment's seeds: the tables on its seed + i, the counts on its
  count seed.
- (vi) coverage.py's stop.
"""
import argparse
import gzip
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[os.pardir] * 7))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)
import shards as S  # noqa: E402
from tools.s1b_bp2.read import PAIRED_KEYS, cluster  # noqa: E402

TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
STREETS = ("preflop", "flop", "turn", "river")
DECK = 6


def load(path):
    with open(path) as f:
        return json.load(f)


def last_line(path):
    with open(path) as f:
        return json.loads(f.read().strip().splitlines()[-1])


def z_of(f):
    return f["bb100"] / f["se"] if f.get("se") else None


def amendment5(plan):
    """Item (v)'s searcher and seeds under amendment 5 (S_off), or None before it."""
    a = [x for x in plan.get("amendments", []) if x.get("number") == 5]
    return a[0]["item_v"] if a else None


def seed_base(plan, prefix):
    """The first table's seed: item (i)'s for T (and for S before amendment 5), amendment 5's for
    S under it."""
    a5 = amendment5(plan)
    return a5["seed"] if prefix == "S" and a5 else plan["items"]["i"]["seed"]


def tables(res, prefix, plan, dry, hands_key, problems):
    """A comparison at the seven tables (reduced compare.py saves): per table and pooled."""
    per, pooled, off, by_name, examples, args = {}, [], {}, {}, [], None
    for i, t in enumerate(TABLES):
        r = load(os.path.join(res, f"{prefix}-{t}.json"))
        d = r["tables"][t]
        args = r["args"]
        if d["hands_per_deck"] != [DECK]:
            problems.append(f"{prefix}-{t}: decks of {d['hands_per_deck']} hands")
        if not dry:
            want = {"seed": seed_base(plan, prefix) + i, "hands": plan["items"][hands_key[0]][hands_key[1]],
                    "tables": t}
            bad = [k for k, v in want.items() if args.get(k) != v]
            if bad:
                problems.append(f"{prefix}-{t}: {', '.join(bad)} not plan.json's")
        cells = [(s, DECK) for s in d["deck_sums"]]
        per[t] = cluster(cells)
        per[t]["z"] = z_of(per[t])
        per[t]["seconds"] = round(d["seconds"])
        per[t]["hands_that_part"] = d["replayed"]
        pooled += cells
        for name, streets in d["off_tree"].items():
            for st, (n, o) in streets.items():
                c = off.setdefault(name, {}).setdefault(st, [0, 0])
                c[0] += n
                c[1] += o
        for name, counts in d["agent_by_name"].items():
            c = by_name.setdefault(name, {})
            for k, v in counts.items():
                c[k] = c.get(k, 0) + v
        examples += d["agent_examples"]
    p = cluster(pooled)
    p["z"] = z_of(p)
    return {"pooled": p, "per_table": per, "off_tree": off, "agent_by_name": by_name,
            "agent_examples": examples[:20], "other": args["other"], "base": args["base"]}


def two_proportions(a, b):
    """z of a's share above b's ([decisions, off] each), the pooled-share SE."""
    (na, oa), (nb, ob) = a, b
    if not na or not nb:
        return None
    p = (oa + ob) / (na + nb)
    se = math.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    return (oa / na - ob / nb) / se if se else 0.0


def item_i(res, plan, dry, stop, problems):
    out = tables(res, "T", plan, dry, ("i", "hands_a_table"), problems)
    rule = plan["items"]["i"]["stop"]
    p = out["pooled"]
    if p["z"] is not None and p["z"] < rule["pooled_z_below"]:
        stop.append(f"(i) Vlm minus C pooled {p['bb100']:+.2f} ± {p['se']:.2f} bb/100, z {p['z']:.2f}")
    for t, f in out["per_table"].items():
        if f["z"] is not None and f["z"] < rule["table_z_below"]:
            stop.append(f"(i) {t}: Vlm minus C {f['bb100']:+.2f} ± {f['se']:.2f}, z {f['z']:.2f}")
    vlm, c = out["other"], out["base"]
    shares = {}
    for st in STREETS:
        a = out["off_tree"].get(vlm, {}).get(st, [0, 0])
        b = out["off_tree"].get(c, {}).get(st, [0, 0])
        z = two_proportions(a, b)
        shares[st] = {"Vlm": {"decisions": a[0], "off": a[1], "share": a[1] / a[0] if a[0] else None},
                      "C": {"decisions": b[0], "off": b[1], "share": b[1] / b[0] if b[0] else None},
                      "z_vlm_above_c": z}
        if z is not None and z > rule["off_tree_street_z_above"]:
            stop.append(f"(i) the {st}: Vlm's off-tree share {a[1] / a[0]:.4f} above C's {b[1] / b[0]:.4f}, "
                        f"z {z:.2f}")
    out["off_tree_by_street"] = shares
    return out


def deal_rows(res, name, tmp):
    plain = os.path.join(tmp, f"{name}.csv")
    with gzip.open(os.path.join(res, f"{name}.csv.gz"), "rb") as src, open(plain, "wb") as dst:
        shutil.copyfileobj(src, dst)
    return S.read_lbr6_rows([plain])


def item_ii(res, plan, dry, stop, problems):
    reps = {r: load(os.path.join(res, f"E-{r}.json")) for r in ("Vlm", "C")}
    with tempfile.TemporaryDirectory() as tmp:
        rows = {r: deal_rows(res, f"E-{r}", tmp) for r in ("Vlm", "C")}
    sig = {r: [reps[r].get(k) for k in PAIRED_KEYS] for r in reps}
    if sig["Vlm"] != sig["C"]:
        problems.append("(ii) the two exploiter runs differ in seed or exploiter (PAIRED_KEYS)")
    if len(rows["Vlm"]) != len(rows["C"]) or any(x["hands"] != y["hands"] for x, y in zip(rows["Vlm"], rows["C"])):
        problems.append("(ii) the two exploiter runs didn't play the same deals")
    if not dry:
        it = plan["items"]["ii"]
        for r in reps:
            if reps[r]["seed"] != it["seed"] or reps[r]["deals"] != it["deals"]:
                problems.append(f"(ii) E-{r}: seed or deals not plan.json's")
    for r in reps:
        if reps[r]["illegal_lbr6"] or reps[r]["illegal_opponents"]:
            stop.append(f"(ii) an illegal action in LBR6 against {r}")
    per = [x["all_in_equity"] / max(x["hands"], 1) - y["all_in_equity"] / max(y["hands"], 1)
           for x, y in zip(rows["Vlm"], rows["C"])]
    de = S.figure(per)
    de["deals"] = len(per)
    bound = plan["items"]["ii"]["stop"]["de_upper_above"]
    upper = de["bb100"] + 1.96 * de["se"] if de["se"] is not None else None
    de["upper_95"] = upper
    if upper is not None and upper > bound:
        stop.append(f"(ii) De {de['bb100']:+.2f} ± {de['se']:.2f} bb/100: De + 1.96 SE = {upper:.2f} > {bound}")
    figs = {r: S.lbr6_figures(rows[r]) for r in rows}
    return {"de": de, "against": {r: {"all_in_equity": figs[r]["all_in_equity"], "actual": figs[r]["actual"],
                                      "a6": figs[r]["a6"], "deals": figs[r]["deals"],
                                      "seconds": reps[r].get("seconds")} for r in figs}}


def arena_result(line, which):
    rep = line["report"]
    res = [r for r in rep["results"] if r["index"] == which]
    if len(res) != 1:
        raise SystemExit(f"no agent {which} in the arena's report")
    r = res[0]
    return {"agent": r["agent"], "seats": r["seats"], "hands": r["hands"],
            "all_in_equity": {"bb100": r["bb_per_100"], "se": r["se"]},
            "actual": {"bb100": r["actual_bb_per_100"], "se": r["actual_se"]},
            "aivat": r.get("aivat"), "illegal": {x["agent"]: x["illegal_actions"] for x in rep["results"]},
            "deals": rep["deals"], "seconds": (rep.get("timing") or {}).get("seconds"),
            "off_tree": line.get("off_tree"), "peak_resident_bytes": line.get("peak_resident_bytes")}


def item_iii(res, plan, dry, stop, problems):
    line = last_line(os.path.join(res, "A.out"))   # the table-match's line: its report and more
    out = arena_result(line, 1)
    if any(out["illegal"].values()):
        stop.append(f"(iii) an illegal action in the arena: {out['illegal']}")
    if not dry and (line["report"]["deals"] != plan["items"]["iii"]["deals"]
                    or line["report"]["config"]["seed"] != plan["items"]["iii"]["seed"]):
        problems.append("(iii) deals or seed not plan.json's")
    return out


def item_iv(res, plan, dry, stop, problems):
    out = {}
    for r in ("Vlm", "C"):
        tr = last_line(os.path.join(res, f"BR6-{r}.json"))
        seats = []
        for k in range(6):
            v = last_line(os.path.join(res, f"BR6-{r}-seat{k}.json"))
            if v["seat"] != k:
                problems.append(f"(iv) BR6-{r}-seat{k}: seat {v['seat']}")
            seats.append({"seat": k, "bb100": v["value"]["bb_per_100"], "se": v["value"]["std_err"],
                          "hands": v["value"]["hands"], "seed": v["seed"]})
        mean = sum(s["bb100"] for s in seats) / 6
        se = math.sqrt(sum(s["se"] ** 2 for s in seats)) / 6
        out[r] = {"mean": {"bb100": mean, "se": se}, "seats": seats, "iterations": tr["iterations"],
                  "train_seconds": tr["train_seconds"], "peak_resident_bytes": tr.get("peak_resident_bytes"),
                  "info_sets": tr.get("info_sets"), "visited": tr.get("visited"), "seed": tr["seed"]}
        if not dry and (tr["iterations"] != plan["items"]["iv"]["iterations"] or tr["seed"] != plan["items"]["iv"]["seed"]):
            problems.append(f"(iv) BR6-{r}: iterations or seed not plan.json's")
    return out


def item_v(res, plan, dry, stop, problems):
    leaf = load(os.path.join(res, "leaf.json"))   # the tables' header, as search leaf printed it
    leaf_file = load(os.path.join(res, "leaf-file.json"))
    header = {k: (len(v) if k == "nodes" else v) for k, v in leaf.items()}
    if not dry and (leaf["deals"] != plan["items"]["v"]["leaf_deals"] or leaf["seed"] != plan["items"]["v"]["leaf_seed"]
                    or leaf["lanes"] != plan["items"]["v"]["lanes"]):
        problems.append("(v) the leaf tables' deals, seed or lanes not plan.json's")
    out = {"leaf": {"header": header, **leaf_file}}
    s = tables(res, "S", plan, dry, ("v", "hands_a_table"), problems)
    rule = plan["items"]["v"]["stop"]
    p = s["pooled"]
    if p["z"] is not None and p["z"] < rule["pooled_z_below"]:
        stop.append(f"(v) S minus Vlm pooled {p['bb100']:+.2f} ± {p['se']:.2f} bb/100, z {p['z']:.2f}")
    searcher = s["other"]
    mine = s["agent_by_name"].get(searcher, {})
    if not mine.get("decisions"):
        stop.append("(v) S was never asked")
    if mine.get("unreplayable"):
        stop.append(f"(v) {mine['unreplayable']} of S's decisions the engine could not replay: "
                    f"{[x for x in s['agent_examples'] if x.startswith('search6:')][:3]}")
    out["tables"] = {k: s[k] for k in ("pooled", "per_table", "agent_by_name", "agent_examples")}
    line = last_line(os.path.join(res, "S-count.out"))
    a5 = amendment5(plan)
    if not dry and a5 and (line.get("seed") != a5["count_seed"]
                           or not any("&multi=off&" in x for x in line.get("strategies", []))):
        problems.append("(v) the counting run's seed or searcher not amendment 5's")
    if not dry and a5 and "&multi=off&" not in s["other"]:
        problems.append("(v) S at the tables not amendment 5's searcher (multi=off)")
    arena = arena_result(line, 1)
    counts = [o for o in line.get("other_seats", []) if o.get("name", "").startswith("search6:")]
    if len(counts) != 1:
        problems.append("(v) the searcher's counts are not in the counting run's line")
        counts = [{}]
    c = counts[0]
    for k in rule["count_zero"]:
        if c.get(k):
            stop.append(f"(v) the searcher's counts: {k} {c[k]}")
    if any(arena["illegal"].values()):
        stop.append(f"(v) an illegal action in the counting run: {arena['illegal']}")
    out["counts"] = {"arena": arena, "searcher": c}
    return out


def item_vi(res, plan, dry, stop, problems):
    cov = load(os.path.join(res, "vi", "coverage.json"))
    stop += cov["stop"]
    out = {"coverage": cov["groups"]}
    for fam in ("spots", "bets"):
        for r in ("Vlm", "C"):
            out[f"untrained_{fam}_{r}"] = load(os.path.join(res, "vi", f"untrained-{fam}-{r}.json"))["by_group"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="?", default=os.path.join(HERE, "results", "readings"))
    ap.add_argument("--plan", default=os.path.join(HERE, "plan.json"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    plan = load(a.plan)
    stop, problems, items = [], [], {}
    for name, f in (("i", item_i), ("ii", item_ii), ("iii", item_iii), ("iv", item_iv), ("v", item_v),
                    ("vi", item_vi)):
        items[name] = f(a.results, plan, a.dry, stop, problems)
    steps = [json.loads(x) for x in open(os.path.join(a.results, "steps.jsonl"))]
    out = {"items": items, "stop": stop, "problems": problems,
           "steps": [s for s in steps if s["step"].endswith(" done") or s["step"].startswith("STOP")],
           "passes": not stop and not problems}
    text = json.dumps(out, indent=1)
    with open(a.out or os.path.join(a.results, "summary.json"), "w") as f:
        f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

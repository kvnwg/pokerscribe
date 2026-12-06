"""(b)'s reading on lab_n (../PREREG_N.md, "Reading"; ../PREREG.md, "Reading", items 1 to 7), from
the merged figures in this folder (merge.sh) and the shards' reports in shards.tar.xz.

    python3 summary.py > summary.json

Only the standard library. Te is 20 bb/100, provisional (Kevin hasn't fixed it).
"""
import json
import math
import os
import tarfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
TE = 20.0
Z196 = 1.96


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f)


def upper(z):
    """1 - Phi(z)."""
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def fig(x):
    return {"bb100": round(x["bb100"], 2), "se": round(x["se"], 2), "z": round(x["bb100"] / x["se"], 2)}


def shard_reports(prefix):
    """The shards' LBR6 reports (es- or er-) from shards.tar.xz."""
    out = []
    with tarfile.open(os.path.join(HERE, "shards.tar.xz")) as tar:
        for m in sorted(tar.getmembers(), key=lambda m: m.name):
            base = os.path.basename(m.name)
            if base.startswith(prefix) and base.endswith(".json"):
                out.append(json.load(tar.extractfile(m)))
    return out


def questions(reports):
    """LBR6's questions (its decisions, by the number of opponents still in), summed."""
    by = defaultdict(int)
    for r in reports:
        for i, n in enumerate(r["stats"]["by_opponents"]):
            by[i] += n
    total = sum(by.values())
    deals = sum(r["deals"] for r in reports)
    return {"total": total, "a_deal": round(total / deals, 2),
            "by_opponents": [by[i] for i in sorted(by)]}


def counts(c, deals):
    d = c["decisions"]
    return {"decisions": d, "searched": c["searched"], "searched_share": round(c["searched"] / d, 4),
            "multiway": c["multiway"], "past_leaf": c["past_leaf"], "past_leaf_share": round(c["past_leaf"] / d, 4),
            "unmet": c["unmet"], "fallback": c["fallback"], "work_capped": c["work_capped"],
            "clock_stopped": c["clock_stopped"], "unsolved": c["unsolved"], "pruned": c["pruned"],
            "solves": c["solves"], "solves_a_deal": round(c["solves"] / deals, 2)}


def main():
    t, e, er, a = load("t.json"), load("e.json"), load("er.json"), load("a.json")
    out = {}

    # T: the pooled "replayed 6 times" figure, each deck of each table one unit (item 3: the lab gain).
    x, se = t["all"]["replayed"]["bb100"], t["all"]["replayed"]["se"]
    out["T"] = {
        "hands": t["all"]["hands"], "x_T": round(x, 2), "SE_T": round(se, 2), "z": round(x / se, 2),
        "p_T": upper(x / se), "guard x_T + 1.96 SE_T": round(x + Z196 * se, 2),
        "guard_holds": x + Z196 * se >= 0,
        "plain_difference": fig(t["all"]["difference"]), "luck_adjusted": fig(t["all"]["luck_adjusted"]),
        "tables": {k: {"replayed": fig(v["replayed"]), "replayed_raw": fig(v["replayed_raw"]),
                       "hands_that_differ": v["differ"], "rust_decisions": v["agent"]["decisions"],
                       "unreplayable": v["agent"]["unreplayable"],
                       "R_preflop_jam_labels": sum(n for p, n in v["problems"].items() if p.startswith("all in")),
                       "R_other_labels": {p: n for p, n in v["problems"].items() if not p.startswith("all in")},
                       "S_labels": v["other_problems"], "cpu_seconds": round(v["cpu_seconds"])}
                   for k, v in t["tables"].items()},
        "cpu_hours": round(sum(v["cpu_seconds"] for v in t["tables"].values()) / 3600, 1),
    }

    # E: De = against S minus against R, paired by deal, all-in equity (items 1, 2).
    de = e["minus"]["all_in_equity"]
    out["E"] = {
        "deals": e["deals"], "against_R": fig(er["all_in_equity"]), "against_S": fig(e["all_in_equity"]),
        "De": round(de["bb100"], 2), "SE_E": round(de["se"], 2), "z": round(de["bb100"] / de["se"], 2),
        "p_E": 1.0 - upper(de["bb100"] / de["se"]),
        "guard De + 1.96 SE_E": round(de["bb100"] + Z196 * de["se"], 2), "Te": TE,
        "guard_holds": de["bb100"] + Z196 * de["se"] < TE,
        "De_a6": fig(e["minus"]["a6"]), "De_actual": fig(e["minus"]["actual"]),
        "a6": {"against_R": fig(er["a6"]), "against_S": fig(e["a6"]),
               "a6_minus_all_in_equity": {"R": fig(er["a6_minus_all_in_equity"]),
                                           "S": fig(e["a6_minus_all_in_equity"])},
               "a6_hands": {"R": er["a6_hands"], "S": e["a6_hands"]}},
        "illegal": {"lbr6": e["illegal_lbr6"] + er["illegal_lbr6"],
                    "opponents": e["illegal_opponents"] + er["illegal_opponents"]},
        "questions": {"against_R": questions(shard_reports("er-")), "against_S": questions(shard_reports("es-"))},
        "searcher": counts(next(iter(e["search6"].values())), e["deals"]),
        "seconds": {"against_R": round(er["seconds"]), "against_S": round(e["seconds"])},
    }

    # A (reported): S at one seat among five R, the plain figure (all-in equity), AIVAT beside it.
    out["A"] = {"deals": a["deals"], "hands": a["hands"], "plain": fig(a["main"]), "actual": fig(a["actual"]),
                "aivat": fig(a["aivat"]), "plain_play_se": round(a["plain_se"], 2),
                "illegal": a["illegal_actions"],
                "searcher": counts(next(iter(a["other_seats"].values())), a["deals"])}

    # Speed (reported): the latency harness, one thread, guard 59 s (deadline 60 s, margin 1 s).
    s = load("speed/speed.json")
    out["speed"] = {g: {"n": v["n"], "p50_ms": round(v["median_ms"]), "p95_ms": round(v["p95_ms"]),
                        "p99_ms": round(v["p99_ms"]), "worst_ms": round(v["max_ms"]),
                        "fallbacks": v["fallbacks"], "deadline_violations": v["deadline_violations"]}
                    for g, v in s["groups"].items() if g != "set:sample"}
    out["speed"]["guard_ms"] = s["run"]["guard_ms"]
    out["speed"]["init_ms"] = round(s["run"]["init_ms"])
    out["speed"]["peak_rss_gb"] = round(s["memory"]["peak_rss_bytes"] / 1e9, 2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

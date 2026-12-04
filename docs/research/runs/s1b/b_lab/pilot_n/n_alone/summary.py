"""The timing pilot's figures for (b)'s sizes on lab_n (PREREG_N.md), from pilot.sh's files
(../pilot/summary.py with the searcher's counts from the arena's line and LBR6 added).

Tables: core-seconds a hand (the process's user + sys over the table's hands, S and R both
played and the replays included), the "replayed 6 times" difference (S minus R) with each deck
as one unit, and its per-hand sd: the effective one (SE x sqrt(hands), which carries the
clustering by deck) and the plain one. Pooled within tables (each table about its own mean)
and as compare.py's ALL line pools them (one grand mean, each deck of each table one unit).

Arena: core-seconds and wall seconds a deal, S's result with its SE, and the sd per deal
(SE x sqrt(deals), a deal's mean per hand, in bb/100).
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

P = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)


def clustered(values, units):
    n = len(values)
    mean = sum(values) / n
    sums, sizes = defaultdict(float), defaultdict(int)
    for x, u in zip(values, units):
        sums[u] += x
        sizes[u] += 1
    g = len(sums)
    ss = sum((sums[u] - sizes[u] * mean) ** 2 for u in sums)
    return mean, math.sqrt(ss * g / max(1, g - 1)) / n, ss, g


def plain_sd(values):
    n = len(values)
    m = sum(values) / n
    return math.sqrt(sum((x - m) ** 2 for x in values) / max(1, n - 1))


def times(path):
    text = path.read_text()
    j = json.loads(text.splitlines()[0])
    code = re.search(r"exit=(\d+)", text)
    return j["wall"], j["user"] + j["sys"], int(code.group(1)) if code else None


out = {"tables": {}, "arena": None}
pool = {"n": 0, "ss_eff": 0.0, "ss_plain": 0.0, "dof_plain": 0}
all_values, all_units = [], []
for f in sorted(P.glob("table-*.json")):
    name = f.stem[len("table-"):]
    saved = json.loads(f.read_text())["tables"][name]
    res, decks = saved["resampled"], saved["decks"]
    n = len(res)
    wall, cpu, code = times(P / f"table-{name}.time")
    mean, se, ss, g = clustered(res, decks)
    sd_eff = se * math.sqrt(n)
    sdp = plain_sd(res)
    raw_mean, raw_se, _, _ = clustered(saved["diffs"], decks)
    text = (P / f"table-{name}.out").read_text()
    problems = re.findall(r"problems ([^\]]+)\]", text)
    replay = re.search(r"asked (\d+) times, (\d+) the engine could not replay", text)
    out["tables"][name] = {
        "hands": n, "decks": g, "exit": code, "wall_s": wall, "cpu_s": cpu,
        "cpu_s_saved": saved.get("cpu_seconds"),
        "core_s_a_hand": cpu / n, "replayed_hands": saved["replayed"],
        "replayed6_bb100": 100 * mean, "replayed6_se_bb100": 100 * se,
        "z": mean / se if se > 0 else None, "loses_by_over_3se": mean < -3 * se,
        "sd_eff_bb_a_hand": sd_eff, "sd_plain_bb_a_hand": sdp,
        "raw_bb100": 100 * raw_mean, "raw_se_bb100": 100 * raw_se,
        "problems": problems, "asked": int(replay.group(1)) if replay else None,
        "unreplayable": int(replay.group(2)) if replay else None,
    }
    pool["n"] += n
    pool["ss_eff"] += ss * g / max(1, g - 1)
    pool["ss_plain"] += sdp ** 2 * (n - 1)
    pool["dof_plain"] += n - 1
    all_values += res
    all_units += [(name, d) for d in decks]

if pool["n"]:
    m, se, _, g = clustered(all_values, all_units)
    t = out["tables"].values()
    out["pooled"] = {
        "tables": len(out["tables"]), "hands": pool["n"],
        "sd_eff_within_bb_a_hand": math.sqrt(pool["ss_eff"] / pool["n"]),
        "sd_plain_within_bb_a_hand": math.sqrt(pool["ss_plain"] / pool["dof_plain"]),
        "all_line_bb100": 100 * m, "all_line_se_bb100": 100 * se,
        "sd_eff_all_line_bb_a_hand": se * math.sqrt(pool["n"]),
        "core_s_a_hand_mean": sum(x["cpu_s"] for x in t) / pool["n"],
        "cpu_s_total": sum(x["cpu_s"] for x in t),
    }

arena = P / "arena.json"
if arena.exists():
    a = json.loads(arena.read_text())
    wall, cpu, code = times(P / "arena.time")
    deals = a["deals"]
    s = next(r for r in a["results"] if "search6" in r["agent"])
    row = {"deals": deals, "hands_s": s["hands"], "exit": code, "wall_s": wall, "cpu_s": cpu,
           "core_s_a_deal": cpu / deals, "wall_s_a_deal": wall / deals,
           "threads": a["config"]["threads"], "illegal_actions": s["illegal_actions"]}
    for k, mean, se in (("main", s["bb_per_100"], s["se"]),
                        ("actual", s["actual_bb_per_100"], s["actual_se"]),
                        ("aivat", s["aivat"]["bb_per_100"], s["aivat"]["se"])):
        row[k] = {"bb100": mean, "se": se, "sd_a_deal_bb100": se * math.sqrt(deals)}
    for k in ("counts", "search", "limits"):
        if k in s:
            row[k] = s[k]
    out["arena"] = row

aout = P / "arena.out"
if out["arena"] is not None and aout.exists() and aout.read_text().strip():
    line = json.loads(aout.read_text().strip().splitlines()[-1])
    out["arena"]["other_seats"] = line.get("other_seats")
    out["arena"]["illegal_actions_all"] = {r["agent"]: r["illegal_actions"] for r in line["report"]["results"]}
    seat = (line.get("other_seats") or [{}])[0]
    if seat.get("decisions"):
        out["arena"]["searcher"] = {k: seat.get(k) for k in ("decisions", "searched", "solves", "multiway",
                                                               "past_leaf", "fallback", "work_capped",
                                                               "clock_stopped", "unsolved", "unmet")}
        out["arena"]["searcher"]["solves_a_deal"] = seat["solves"] / out["arena"]["deals"]

lb = P / "lbr6.json"
if lb.exists():
    r = json.loads(lb.read_text())
    wall, cpu, code = times(P / "lbr6.time")
    counts = next(iter(r.get("search6", {}).values()), {})
    out["lbr6"] = {
        "deals": r["deals"], "hands": r["hands"], "threads": r["threads"], "exit": code,
        "wall_s": wall, "cpu_s": cpu, "core_s_a_deal": cpu / r["deals"], "seconds": r["seconds"],
        "illegal_lbr6": r.get("illegal_lbr6"), "illegal_opponents": r.get("illegal_opponents"),
        "all_in_equity": r.get("all_in_equity"), "actual": r.get("actual"), "a6": r.get("a6"),
        "searcher": counts, "solves_a_deal": counts.get("solves", 0) / r["deals"],
        "past_leaf": counts.get("past_leaf"), "fallback": counts.get("fallback"),
    }

print(json.dumps(out, indent=1))

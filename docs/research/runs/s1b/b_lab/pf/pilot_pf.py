"""S_pf's pilot (PREREG_PF.md, safeguard 2): its figures and its stop rule, from run_pf.py's
files (pilot-table-<table>, pilot-arena, pilot-lbr6, each .json, .out and .done.json).

    python pilot_pf.py OUT

Prints the summary as JSON; exits 3 if the stop rule holds ("stops" lists why). The rule, as
registered: an illegal action; the searcher's fallback share over 1% (arena, LBR6); a table
where S_pf loses to R by more than 3 SE; LBR6's solves a deal outside 10 to 40; the preflop
search's fallback share over 1% (its fallbacks over its pots of two after an off-menu action).
The tables give no searcher counts (compare.py saves none): a decision the engine could not
replay stops it there; compare.py's problems (its flags on hands, such as an all-in 100 big blinds
deep before the flop) are reported, as in (b)'s pilot, not a stop. A pilot, never pooled.
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
PRE = ("preflop_decisions", "preflop_off_menu", "preflop_two", "preflop_searched",
       "preflop_fallback", "preflop_solves")


def clustered(values, units):
    n = len(values)
    mean = sum(values) / n
    sums, sizes = defaultdict(float), defaultdict(int)
    for x, u in zip(values, units):
        sums[u] += x
        sizes[u] += 1
    g = len(sums)
    ss = sum((sums[u] - sizes[u] * mean) ** 2 for u in sums)
    return mean, math.sqrt(ss * g / max(1, g - 1)) / n


def done(p: Path, name: str) -> dict:
    return json.loads((p / f"{name}.done.json").read_text())


def share(num, den):
    return num / den if den else 0.0


def searcher(counts: dict) -> dict:
    c = {k: counts.get(k) for k in ("decisions", "searched", "solves", "multiway", "past_leaf",
                                    "fallback", "work_capped", "clock_stopped", "unsolved",
                                    "unmet", "blueprint_off_tree_share")}
    for k in PRE:
        c[k] = counts.get(k, 0)
    c["fallback_share"] = share(counts.get("fallback", 0), counts.get("decisions", 0))
    c["preflop_fallback_share"] = share(c["preflop_fallback"], c["preflop_two"])
    return c


def main(p: Path) -> int:
    out = {"tables": {}, "stops": []}
    stops = out["stops"]
    vals, units = [], []
    for tb in TABLES:
        name = f"pilot-table-{tb}"
        saved = json.loads((p / f"{name}.json").read_text())["tables"][tb]
        text = (p / f"{name}.out").read_text()
        res, decks = saved["resampled"], saved["decks"]
        mean, se = clustered(res, decks)
        problems = re.findall(r"problems ([^\]]+)\]", text)
        replay = re.search(r"asked (\d+) times, (\d+) the engine could not replay", text)
        differ = re.search(r"\[(\d+)/(\d+) hands differ", text)
        d = done(p, name)
        row = {"hands": len(res), "decks": len(set(decks)), "replayed6_bb100": 100 * mean,
               "replayed6_se_bb100": 100 * se, "z": mean / se if se > 0 else None,
               "hands_differ": int(differ.group(1)) if differ else None,
               "problems": problems, "asked": int(replay.group(1)) if replay else None,
               "unreplayable": int(replay.group(2)) if replay else None,
               "cpu_s": d["cpu_seconds"], "core_s_a_hand": d["cpu_seconds"] / len(res)}
        out["tables"][tb] = row
        vals += res
        units += [(tb, x) for x in decks]
        if mean < -3 * se:
            stops.append(f"{tb}: S_pf loses to R by more than 3 SE ({100 * mean:+.1f} ± {100 * se:.1f})")
        if row["unreplayable"] != 0:
            stops.append(f"{tb}: {row['unreplayable']} decisions the engine could not replay")
    m, se = clustered(vals, units)
    out["pooled"] = {"hands": len(vals), "replayed6_bb100": 100 * m, "replayed6_se_bb100": 100 * se}

    a = json.loads((p / "pilot-arena.json").read_text())
    line = json.loads((p / "pilot-arena.out").read_text().strip().splitlines()[-1])
    s = next(r for r in a["results"] if "search6" in r["agent"])
    seat = (line.get("other_seats") or [{}])[0]
    d = done(p, "pilot-arena")
    illegal = {r["agent"]: r["illegal_actions"] for r in a["results"]}
    out["arena"] = {"deals": a["deals"], "bb100": s["bb_per_100"], "se": s["se"],
                    "illegal_actions": illegal, "searcher": searcher(seat),
                    "cpu_s": d["cpu_seconds"], "wall_s": d["seconds"],
                    "core_s_a_deal": d["cpu_seconds"] / a["deals"]}
    if any(illegal.values()):
        stops.append(f"arena: illegal actions {illegal}")
    for where, c in (("arena", out["arena"]["searcher"]),):
        if c["fallback_share"] > 0.01:
            stops.append(f"{where}: fallback share {c['fallback_share']:.4f}")
        if c["preflop_fallback_share"] > 0.01:
            stops.append(f"{where}: preflop fallback share {c['preflop_fallback_share']:.4f}")

    r = json.loads((p / "pilot-lbr6.json").read_text())
    counts = next(iter(r.get("search6", {}).values()), {})
    d = done(p, "pilot-lbr6")
    c = searcher(counts)
    ms = sorted(counts.get("preflop_solve_ms") or [])
    out["lbr6"] = {"deals": r["deals"], "hands": r.get("hands"),
                   "illegal_lbr6": r.get("illegal_lbr6"),
                   "illegal_opponents": r.get("illegal_opponents"),
                   "all_in_equity": r.get("all_in_equity"), "actual": r.get("actual"),
                   "searcher": c, "solves_a_deal": share(counts.get("solves", 0), r["deals"]),
                   "preflop_solve_ms": {"count": len(ms), "worst": ms[-1] if ms else None},
                   "cpu_s": d["cpu_seconds"], "wall_s": d["seconds"],
                   "core_s_a_deal": d["cpu_seconds"] / r["deals"]}
    if r.get("illegal_lbr6") or r.get("illegal_opponents"):
        stops.append(f"lbr6: illegal actions {r.get('illegal_lbr6')}, {r.get('illegal_opponents')}")
    if not 10 <= out["lbr6"]["solves_a_deal"] <= 40:
        stops.append(f"lbr6: {out['lbr6']['solves_a_deal']:.1f} solves a deal, outside 10 to 40")
    if c["fallback_share"] > 0.01:
        stops.append(f"lbr6: fallback share {c['fallback_share']:.4f}")
    if c["preflop_fallback_share"] > 0.01:
        stops.append(f"lbr6: preflop fallback share {c['preflop_fallback_share']:.4f}")
    if not c["preflop_two"]:
        stops.append("lbr6: the preflop search met no pot of two after an off-menu action "
                     "(is it on?)")

    print(json.dumps(out, indent=1))
    return 3 if stops else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))

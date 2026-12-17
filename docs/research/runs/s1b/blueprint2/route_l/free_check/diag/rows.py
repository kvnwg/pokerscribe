"""Diagnostic (c), D5-w (16 Dec 2026): what the multiway rows S plays from hold. Standard library.

    python3 rows.py D5W_DIR S_DIR

D5W_DIR is a run of `diag.patch`'s build with the note (each multiway decision's row: its
average strategy's weight, its current strategy, the hand's weight and share of the
searcher's range in the solve, the range's live combos and the players). S_DIR is the same
seed's S run of the first build: the hands D5W_DIR played must be the same, every field.

Prints JSON: the check, and for the multiway decisions S played from its solve, by where they
are (S's first decision of the round or facing a bet; limped or raised before the flop): how
many, how many exactly even, how many whose current strategy is even (no regret positive), the
hand's share of S's range against one live combo's (1 / live), and the average weight.
"""
import json
import os
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze import read  # noqa: E402


def even(p):
    return len(p) > 1 and max(p) - min(p) < 1e-9


def main(w_dir, s_dir):
    hw = read(os.path.join(w_dir, "hands.jsonl"))
    hs = {(h["deal"], h["rotation"]): h for h in read(os.path.join(s_dir, "hands.jsonl"))}
    diff = sum(1 for h in hw if hs.get((h["deal"], h["rotation"])) != h)
    out = {"hands": len(hw), "hands_not_as_in_s_dir": diff}
    groups = defaultdict(list)
    for d in read(os.path.join(w_dir, "decisions.jsonl")):
        if d["kind"] != "multi" or d["result"] != "played" or not d.get("note"):
            continue
        n = d["note"]
        st = d["street"]
        rnd = [m.split(":") for m in d["history"] if m.startswith(st + ":")]
        pre = [m.split(":") for m in d["history"] if m.startswith("Preflop:")]
        where = ("facing a bet" if any(a[2].startswith("raise") for a in rnd)
                 else "no bet yet") + (
            ", S acted before in the round" if any(int(a[1]) == d["seat"] for a in rnd)
            else ", S's first decision of the round")
        pot = "limped" if not any(a[2].startswith("raise") for a in pre) else "raised"
        row = {
            "even": even([p for _, p in d["probs"]]),
            "current_even": even(n["current"]),
            "share": n["range"]["share"],
            "one_combo": 1 / n["range"]["live"],
            "weight": n["range"]["weight"],
            "avg_weight": n["avg_weight"],
            "players": n["range"]["players"],
        }
        for k in ["all", where, pot, f"{pot}, {where}", f"{row['players']} players"]:
            groups[k].append(row)
    summary = {}
    for k, rows in sorted(groups.items()):
        rel = [r["share"] / r["one_combo"] for r in rows]
        summary[k] = {
            "decisions": len(rows),
            "exactly_even": sum(r["even"] for r in rows),
            "current_even": sum(r["current_even"] for r in rows),
            "even_and_current_even": sum(r["even"] and r["current_even"] for r in rows),
            "share_over_one_combo_median": statistics.median(rel),
            "share_over_one_combo_q10": sorted(rel)[len(rel) // 10],
            "share_under_a_tenth_of_one_combo": sum(x < 0.1 for x in rel),
            "hand_weight_median": statistics.median(r["weight"] for r in rows),
            "avg_weight_median": statistics.median(r["avg_weight"] for r in rows),
            "even_share_over_one_combo_median": (
                statistics.median([x for x, r in zip(rel, rows) if r["even"]])
                if any(r["even"] for r in rows) else None),
        }
    out["multiway_played"] = summary
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])

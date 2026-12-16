"""Diagnostic (c) of the free check (16 Dec 2026): reads the logs of `diag.patch`'s build.

    python3 analyze.py DIR [DIR ...]

Each DIR is a pair of runs on one seed, `S_DIR` and `vlm-SEED` beside it (the same command
with Vlm in S's place, so the same cards): `d2-s-1302949`, `d3-s-1316011`, ... Each run holds
`hands.jsonl` (every hand: deal, rotation, the agent at each seat, the scores, the actions) and
the S run `decisions.jsonl` (every decision of the searcher, `diag.patch`). Agent 1 is S (or
Vlm in its place). Seat 0 is the button, so a seat is a position. Chips: the big blind is 100,
so a hand's mean score in chips is bb/100. SEs are by deal (a deal's six rotations one unit).

Prints JSON: S's figure and the paired S minus Vlm, by position, by kind of hand (whether S
searched a pot of two or of three or more in it, limped or raised before the flop, how many saw
the flop), the decision counts, how far S's play is from Vlm's by kind and street, and every
`unmet` decision with Vlm's play there and the twin's (8 times the multiway iterations).
Standard library only.
"""
import json
import math
import os
import sys
from collections import defaultdict

POS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]


def read(path):
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip()]


def mean_se(units):
    """units: {deal: (sum, count)} -> mean per hand and its SE, deals as clusters."""
    n = sum(c for _, c in units.values())
    if n == 0:
        return None
    m = sum(s for s, _ in units.values()) / n
    k = len(units)
    if k < 2:
        return {"bb100": m, "se": None, "hands": n}
    # ratio estimator's SE over clusters
    v = sum((s - m * c) ** 2 for s, c in units.values()) * k / (k - 1) / n ** 2
    return {"bb100": m, "se": math.sqrt(v), "hands": n}


def tv(p, q):
    a, b = dict(p), dict(q)
    return 0.5 * sum(abs(a.get(k, 0.0) - b.get(k, 0.0)) for k in set(a) | set(b))


def kinds_of(h, seat):
    """The hand's kind from its actions: limped or raised before the flop, and how many saw
    the flop (0 when it ended before)."""
    pre = [m.split(":") for m in h["history"] if m.startswith("Preflop:")]
    raised = any(a[2].startswith("raise") for a in pre)
    folded = {int(a[1]) for a in pre if a[2] == "fold"}
    flop = any(m.startswith("Flop:") for m in h["history"])
    n = len(h["agents"]) - len(folded) if flop else 0
    s_folded_pre = seat in folded
    return {
        "preflop": "raised" if raised else "limped",
        "saw_flop": "S folded before the flop" if s_folded_pre else (
            "no flop" if not flop else f"{n} saw the flop"),
    }


def analyze(s_dir):
    seed = s_dir.rstrip("/").rsplit("-", 1)[1]
    v_dir = os.path.join(os.path.dirname(s_dir.rstrip("/")), f"vlm-{seed}")
    hs = read(os.path.join(s_dir, "hands.jsonl"))
    hv = {(h["deal"], h["rotation"]): h for h in read(os.path.join(v_dir, "hands.jsonl"))}
    ds = read(os.path.join(s_dir, "decisions.jsonl"))
    by_hand = defaultdict(list)
    for d in ds:
        by_hand[(d["deal"], d["rotation"])].append(d)

    groups = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))       # S's score
    paired = defaultdict(lambda: defaultdict(lambda: [0.0, 0]))       # S minus Vlm
    for h in hs:
        key = (h["deal"], h["rotation"])
        seat = h["agents"].index(1)
        v = hv[key]
        assert v["agents"].index(1) == seat
        s, sv = h["scores"][seat], v["scores"][seat]
        dec = by_hand.get(key, [])
        played = {d["kind"] for d in dec if d["result"] == "played"}
        search = ("multiway searched" if "multi" in played else
                  "pot of two searched" if "two" in played else "no search")
        k = kinds_of(h, seat)
        labels = ["all", "pos " + POS[seat], "search: " + search, "preflop: " + k["preflop"],
                  "flop: " + k["saw_flop"]]
        if any(d["result"] == "unmet" for d in dec):
            labels.append("has an unmet decision")
        for lab in labels:
            g = groups[lab][h["deal"]]
            g[0] += s
            g[1] += 1
            p = paired[lab][h["deal"]]
            p[0] += s - sv
            p[1] += 1
    out = {"run": s_dir, "pair": v_dir, "hands": len(hs), "decisions": len(ds)}
    out["by"] = {lab: {"S": mean_se({d: tuple(x) for d, x in groups[lab].items()}),
                       "S_minus_Vlm": mean_se({d: tuple(x) for d, x in paired[lab].items()})}
                 for lab in sorted(groups)}
    counts = defaultdict(int)
    dist = defaultdict(lambda: [0.0, 0])
    for d in ds:
        counts[f"{d['kind']}/{d['result']}"] += 1
        if d["result"] == "played":
            x = dist[f"{d['kind']} {d['street']}"]
            x[0] += tv(d["probs"], d["bp"])
            x[1] += 1
    out["decision_counts"] = dict(sorted(counts.items()))
    out["tv_from_vlm_by_kind_street"] = {k: {"mean_tv": v[0] / v[1], "decisions": v[1]}
                                         for k, v in sorted(dist.items())}
    unmet = []
    for d in ds:
        if d["result"] != "unmet":
            continue
        hist = [m.split(":") for m in d["history"]]
        folded = {int(a[1]) for a in hist if a[2] == "fold"}
        tw = d.get("twin") or {}
        unmet.append({
            "deal": d["deal"], "rotation": d["rotation"], "position": POS[d["seat"]],
            "street": d["street"], "pot_bb": d["pot"] / 100, "players_in": 6 - len(folded),
            "line": " ".join(f"{a[0][0]}{a[1]}{a[2].replace('raise to ', 'r')}" for a in hist),
            "hole": d["hole"], "board": d["board"],
            "vlm_plays": d["bp"], "twin_plays": tw.get("probs"),
            # the twin played from its own solve when its play is not Vlm's (its counters are
            # shared by the four threads, so a delta can include another thread's call)
            "twin_from_its_solve": bool(tw.get("probs")) and tv(d["bp"], tw["probs"]) > 1e-9,
            "tv_vlm_vs_twin": tv(d["bp"], tw["probs"]) if tw.get("probs") else None,
        })
    out["unmet"] = unmet
    return out


def main(argv):
    print(json.dumps([analyze(d) for d in argv], indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])

"""Where R+ loses to B0, from reconstruct.py's lines (docs/research/runs/s1b/r0_search/DIAGNOSIS.md).

    python -I docs/research/runs/s1b/r0_search/diagnosis/analyze.py RESULTS REC TABLE [TABLE ...] > out.json

RESULTS is the unpacked `s1b-r0s-judged/results/`, REC reconstruct.py's output folder. For each
table it prints JSON: the checks, the lines kept, and the replayed-6 figure (the reader's per-hand
figure, `resampled`) split by where R+ first parts from B0, by position, by the hand, and the
preflop all-ins. Every split adds up to the table's R+ - B0 figure; each part is bb/100 over all
the table's hands with its SE, decks the units (as tools/s1b_r0s/read.py's cluster()).

Lines kept for a hand: those whose result and luck features match the run's records
(reconstruct.py), then those whose labels agree with the t row's problem counts, shard by shard:
R+ is the t row's base and plays every hand with the same deals and keyed draws as in the b
row, so its problems there are counted over every hand, 120 hands a shard. A hand left with
several lines shares its figure among them equally ("ambiguous" counts it).
"""
from __future__ import annotations

import collections
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "..")))

DECKS = 5000
HANDS = 30000
T_SHARD = 120


def load(rec_dir, table):
    rows = []
    for path in sorted(glob.glob(os.path.join(rec_dir, f"{table}-*.jsonl"))):
        rows.extend(json.loads(line) for line in open(path))
    rows.sort(key=lambda r: r["k"])
    return rows


def t_labels(results, table):
    out = {}
    for s in range(HANDS // T_SHARD):
        d = json.load(open(os.path.join(results, f"s1b-r0s-t-{table}-{s:02d}.json")))["tables"][table]
        out[s] = collections.Counter(d.get("problems") or {})
    return out


def b0_labels(r):
    """R+'s labels in a hand where it played as B0 did (simulate.check_advice's strategy flags)."""
    out = []
    for sp in r["base_spots"]:
        if sp["street"] == "preflop" and sp["move"] == "raise" and sp["to_bb"] >= 100 - 1e-9 and r["pct"] > 0.05:
            out.append(f"all in 100bb deep preflop with {r['cls']}")
        if sp["street"] == "preflop" and sp["move"] == "fold" and r["cls"] == "AA":
            out.append("folded AA before the flop")
    return out


def line_labels(m):
    return [lab for sp in m["spots"] for lab in (sp.get("labels") or [])]


def candidates(r):
    if not r["diverged"]:
        return [{"b0": True, "labels": b0_labels(r)}]
    out = []
    for m in r.get("matches", []):
        if m["features_ok"] and m.get("replay_ok") is not False:
            out.append(dict(m, b0=False, labels=line_labels(m)))
    return out


def reconcile(rows, labels):
    """Keep the lines whose labels the t row's counts allow, shard by shard (a small constraint
    propagation: a label every line of a hand carries is forced there; once a label's count is
    met by forced hands it is struck from the others, and when only as many hands can carry it as
    the count asks, they must)."""
    report = {"violations": [], "struck": 0}
    by_shard = collections.defaultdict(list)
    for r in rows:
        r["lines"] = candidates(r)
        by_shard[r["k"] // T_SHARD].append(r)
    for s, hands in by_shard.items():
        want = labels[s]
        for r in hands:
            keep = [m for m in r["lines"] if all(want[x] > 0 for x in m["labels"])]
            report["struck"] += len(r["lines"]) - len(keep)
            r["lines"] = keep
        for _ in range(10):
            changed = False
            for lab, n in want.items():
                forced = [r for r in hands if r["lines"] and all(lab in m["labels"] for m in r["lines"])]
                possible = [r for r in hands if any(lab in m["labels"] for m in r["lines"])]
                if len(forced) == n:
                    for r in possible:
                        if r not in forced:
                            keep = [m for m in r["lines"] if lab not in m["labels"]]
                            if keep and len(keep) < len(r["lines"]):
                                report["struck"] += len(r["lines"]) - len(keep)
                                r["lines"], changed = keep, True
                elif len(possible) == n:
                    for r in possible:
                        keep = [m for m in r["lines"] if lab in m["labels"]]
                        if len(keep) < len(r["lines"]):
                            report["struck"] += len(r["lines"]) - len(keep)
                            r["lines"], changed = keep, True
            if not changed:
                break
        for lab, n in want.items():
            forced = sum(1 for r in hands if r["lines"] and all(lab in m["labels"] for m in r["lines"]))
            possible = sum(1 for r in hands if any(lab in m["labels"] for m in r["lines"]))
            if not forced <= n <= possible:
                report["violations"].append({"shard": s, "label": lab, "count": n, "forced": forced,
                                             "possible": possible})
    return report


def kind(move, to_bb, stack=100.0):
    if move == "raise" and to_bb >= stack - 1e-9:
        return "all-in"
    return {"raise": "raise"}.get(move, move)


def split_key(r, m):
    """Where R+ first parts from B0: street, what the app faced, B0's move and R+'s."""
    j = m["split"]
    b = r["base_spots"][j]
    rm = m["moves"][j]
    bk = kind(b["move"], b["to_bb"])
    rk = kind(rm[0], rm[1])
    if bk == "raise" and rk == "raise":
        rk = "raise smaller" if rm[1] < b["to_bb"] - 1e-9 else "raise larger"
    facing = "facing a bet" if b["facing"] else "no bet"
    if b["street"] == "preflop":
        facing = b["situation"]
    return f"{b['street']}, {facing}: B0 {bk}, R+ {rk}"


BOARD_LEN = {"preflop": 0, "flop": 3, "turn": 4, "river": 5}
RANK = {r: i for i, r in enumerate("23456789TJQKA", 2)}


def strength(r, j):
    """R+'s hand at decision j after the flop, roughly: what its hole cards make with the board
    (two pair or better, top pair or an overpair, a weaker pair, a draw, or nothing)."""
    from app.poker import hands
    street = r["base_spots"][j]["street"]
    board = r["base_board"][:BOARD_LEN[street]]
    cards = r["cards"]
    hole = [RANK[c[0]] for c in cards]
    ranks = [RANK[c[0]] for c in board]
    cat = hands.category(tuple(cards), tuple(board))
    counts = collections.Counter(ranks)
    board_cat = 6 if 3 in counts.values() else 7 if list(counts.values()).count(2) >= 2 else 8 if 2 in counts.values() else 9
    if cat <= 6 and cat < board_cat:
        if cat in (4, 5) or cat <= 3:
            return "two pair or better"
    pocket = hole[0] == hole[1]
    hits = {h for h in hole if h in counts}
    if pocket and hole[0] in counts:
        return "two pair or better"  # a set
    if len(hits) == 2 or any(counts[h] >= 2 for h in hits):
        return "two pair or better"
    if pocket:
        return "top pair or overpair" if hole[0] > max(ranks) else "weaker pair"
    if hits:
        return "top pair or overpair" if max(ranks) in hits else "weaker pair"
    if street != "river" and hands.draws(tuple(cards), tuple(board)):
        return "draw"
    return "nothing"


def cluster(cells, n=HANDS):
    """bb/100 a hand over n hands and its SE, units the decks (read.py's cluster with every deck,
    a deck without a hand in the part counting 0)."""
    vals = [cells.get(d, 0.0) for d in range(DECKS)]
    g = len(vals)
    m = sum(vals) / n
    per = n / g
    ss = sum((x - per * m) ** 2 for x in vals)
    return round(100 * m, 2), round(100 * math.sqrt(ss * g / (g - 1)) / n, 2)


def table_report(results, rec_dir, table):
    rows = load(rec_dir, table)
    labels = t_labels(results, table)
    rec = reconcile(rows, labels)
    out = {"table": table, "hands": len(rows), "base_ok": sum(r["base_ok"] for r in rows),
           "diverged": sum(r["diverged"] for r in rows), "label_reconcile": rec}
    dv = [r for r in rows if r["diverged"]]
    out["capped"] = sum(r.get("status") == "capped" for r in dv)
    out["no_line"] = sum(1 for r in dv if not r["lines"])
    out["unique"] = sum(1 for r in dv if len(r["lines"]) == 1)
    out["lines_per_hand"] = dict(collections.Counter(min(len(r["lines"]), 5) for r in dv))
    total = collections.defaultdict(float)
    for r in rows:
        total[r["deck"]] += r["resampled"]
    out["R+ - B0"] = cluster(total)

    def split_by(keyfn, name):
        cells = collections.defaultdict(lambda: collections.defaultdict(float))
        hands_in = collections.Counter()
        unique_in = collections.Counter()
        for r in dv:
            lines = r["lines"]
            if not lines:
                keys = [("(no line)",)]
                lines = [None]
            keys = [keyfn(r, m) for m in lines]
            w = 1.0 / len(keys)
            for key in keys:
                cells[key][r["deck"]] += w * r["resampled"]
            for key in set(keys):
                hands_in[key] += 1
            if len(set(keys)) == 1:
                unique_in[keys[0]] += 1
        res = []
        for key, c in cells.items():
            bb, se = cluster(c)
            res.append({"part": key, "bb100": bb, "se": se, "hands": hands_in[key],
                        "hands_unique": unique_in[key]})
        res.sort(key=lambda x: x["bb100"])
        out[name] = res

    split_by(lambda r, m: split_key(r, m) if m else "(no line)", "by_split")
    split_by(lambda r, m: r["base_spots"][m["split"]]["street"] if m else "(no line)", "by_split_street")
    split_by(lambda r, m: (split_key(r, m) + " | " + (hand_group(r) if r["base_spots"][m["split"]]["street"] == "preflop"
                                                         else strength(r, m["split"]))) if m else "(no line)",
             "by_split_and_hand")
    split_by(lambda r, m: leak(r, m) if m else "(no line)", "by_leak")
    split_by(lambda r, m: r["pos"], "by_position")
    split_by(lambda r, m: hand_group(r), "by_hand")
    split_by(lambda r, m: limped(r), "by_pot_before_app")
    split_by(lambda r, m: outcome(r, m) if m else "(no line)", "by_outcome")
    split_by(lambda r, m: (leak(r, m) if m else "(no line)") + " || " + limped(r), "by_leak_and_pot")
    split_by(lambda r, m: limped(r) + " | " + (r["base_spots"][m["split"]]["street"] if m else "(no line)"),
             "by_pot_and_street")
    split_by(lambda r, m: jammed(r, m), "by_preflop_all_in")
    split_by(lambda r, m: action_group(r, m) if m else "(no line)", "by_action")
    split_by(lambda r, m: (action_group(r, m) if m else "(no line)") + " || " + limped(r), "by_action_and_pot")
    split_by(lambda r, m: (action_group(r, m) + " || " + players(r, m)) if m else "(no line)", "by_action_and_players")
    split_by(lambda r, m: phase(r, m) if m else "(no line)", "by_phase")
    out["weak_bets_after_the_flop"] = weak_bets(rows)
    out["all_ins"] = all_ins(rows)
    return out


def weak_bets(rows):
    """How often R+ bets a weak hand after the flop where B0 checks, by players in (DIAGNOSIS.md,
    section 1, "Multiway pots"). The spots are B0's: each decision after the flop with no bet to
    face where B0 checks a hand weaker than top pair, counted while R+ is still on B0's line (a
    hand with several lines split evenly). R+ bets there when its line parts from B0's at that
    decision with a bet; the cost is the hand's recorded figure, as in the other splits."""
    spots = collections.defaultdict(float)
    bets = collections.defaultdict(float)
    shoves = collections.defaultdict(float)
    cost = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in rows:
        lines = r["lines"] if r["diverged"] else [None]
        if not lines:
            continue
        w = 1.0 / len(lines)
        for i, b in enumerate(r["base_spots"]):
            if b["street"] == "preflop" or b["facing"] or b["move"] != "check" or strength(r, i) in STRONG:
                continue
            n = b["players"]
            key = "4 or more players in" if n >= 4 else f"{n} players in"
            for m in lines:
                if m is not None and m["split"] < i:
                    continue
                spots[key] += w
                if m is not None and m["split"] == i and m["moves"][i][0] == "raise":
                    bets[key] += w
                    shoves[key] += w * (m["moves"][i][2] == "all-in")
                    cost[key][r["deck"]] += w * r["resampled"]
    out = {}
    for key in sorted(spots):
        bb, se = cluster(cost[key])
        out[key] = {"spots": round(spots[key], 1), "R+ bets": round(bets[key], 1),
                    "share bet": round(bets[key] / spots[key], 3),
                    "share all in": round(shoves[key] / spots[key], 3),
                    "R+ - B0 in those hands": [bb, se],
                    "bb a bet": round(sum(cost[key].values()) / bets[key], 2) if bets[key] else None}
    return out


def leak(r, m):
    """The first parting decision in a few kinds: what R+ did instead of B0, and with what."""
    j = m["split"]
    b = r["base_spots"][j]
    rm = m["moves"][j]
    bk, rk = kind(b["move"], b["to_bb"]), kind(rm[0], rm[1])
    aggr = ("raise", "all-in")
    if b["street"] == "preflop":
        where = "preflop, after limps" if b["situation"] == "limpers" else (
            "preflop, first in" if b["situation"] in ("first in", "checked to") else "preflop, facing a raise")
        if rk == "fold":
            what = "R+ folds where B0 plays"
        elif bk == "fold":
            what = "R+ plays where B0 folds"
        elif bk in aggr and rk in aggr:
            what = "both raise, R+ smaller" if rm[1] < b["to_bb"] - 1e-9 else "both raise, R+ larger"
        elif bk in aggr:
            what = "R+ calls or checks where B0 raises"
        else:
            what = "R+ raises where B0 calls or checks"
        return f"{where}: {what}"
    st = strength(r, j)
    if rk in aggr and bk not in aggr:
        what = "R+ bets or raises where B0 checks or calls"
    elif bk in aggr and rk not in aggr:
        what = ("R+ folds where B0 raises" if rk == "fold" else "R+ checks or calls where B0 bets or raises")
    elif bk in aggr and rk in aggr:
        what = "both bet, R+ smaller" if rm[1] < b["to_bb"] - 1e-9 else "both bet, R+ larger"
    elif rk == "fold":
        what = "R+ folds where B0 calls"
    elif bk == "fold":
        what = "R+ calls where B0 folds"
    else:
        what = f"B0 {bk}, R+ {rk}"
    return f"after the flop: {what} | {st}"


STRONG = ("two pair or better", "top pair or overpair")


def action_group(r, m):
    """The brief's kinds of leak (folding, calling, bluffing into callers, value too small or too
    rare) for the first parting decision."""
    j = m["split"]
    b = r["base_spots"][j]
    rm = m["moves"][j]
    bk, rk = kind(b["move"], b["to_bb"]), kind(rm[0], rm[1])
    aggr = ("raise", "all-in")
    street = "preflop" if b["street"] == "preflop" else "after the flop"
    if rk == "fold":
        return f"{street}: R+ folds where B0 plays on"
    if bk == "fold":
        return f"{street}: R+ calls or raises where B0 folds"
    if street == "preflop":
        if bk in aggr and rk in aggr:
            return "preflop: both raise, R+ " + ("smaller" if rm[1] < b["to_bb"] - 1e-9 else "larger")
        if rk in aggr:
            return "preflop: R+ raises where B0 checks or calls"
        return "preflop: R+ checks or calls where B0 raises"
    strong = strength(r, j) in STRONG
    if rk in aggr and bk not in aggr:
        return ("after the flop: R+ bets a strong hand where B0 checks or calls" if strong else
                "after the flop: R+ bets or raises a weak hand or draw where B0 checks or calls")
    if bk in aggr and rk not in aggr:
        return ("after the flop: R+ checks or calls a strong hand where B0 bets (value missed)" if strong else
                "after the flop: R+ checks or calls a weak hand where B0 bets")
    if bk in aggr and rk in aggr:
        smaller = rm[1] < b["to_bb"] - 1e-9
        return ("after the flop: both bet, R+ smaller" + (" with a strong hand (value too small)" if strong else
                                                          " with a weak hand")) if smaller else (
            "after the flop: both bet, R+ larger")
    return f"after the flop: B0 {bk}, R+ {rk}"


def phase(r, m):
    """Where R+ first parts from B0: before the flop; after it, with a weak-hand bet into four or
    more players (section 1's rank 1 in those pots); or anywhere else after the flop."""
    if r["base_spots"][m["split"]]["street"] == "preflop":
        return "before the flop"
    if action_group(r, m).startswith("after the flop: R+ bets or raises a weak") and players(r, m) == "4 or more players in":
        return "after the flop: weak-hand bets into four or more players"
    return "after the flop: everything else"


def players(r, m):
    """Players still in the hand at the parting decision."""
    n = r["base_spots"][m["split"]]["players"]
    return "4 or more players in" if n >= 4 else f"{n} players in"


def hand_group(r):
    p = r["pct"]
    return ("top 5%" if p <= 0.05 else "top 5-15%" if p <= 0.15 else "top 15-35%" if p <= 0.35
            else "35-60%" if p <= 0.60 else "bottom 40%")


def limped(r):
    """What the bots did before the app's first decision."""
    kinds = [a[1] for a in r["pre"]]
    if "raise" in kinds:
        return "raised before the app"
    if "call" in kinds:
        return "limped before the app"
    return "folded to the app"


def outcome(r, m):
    """How R+'s hand ended against B0's: who reached a showdown."""
    last = m["spots"][-1] if m["spots"] else None
    r_show = m["final_live"] > 1 and not (last and last["move"] == "fold")
    b_show = r["base_live"] > 1 and r["base_spots"] and r["base_spots"][-1]["move"] != "fold"
    return f"R+ {'showdown' if r_show else 'no showdown'}, B0 {'showdown' if b_show else 'no showdown'}"


def jammed(r, m):
    """Whether R+'s line moves all in before the flop where B0's did not, and with what."""
    if not m:
        return "(no line)"
    for j, sp in enumerate(m["spots"]):
        if j >= m["split"] and sp["street"] == "preflop" and sp["move"] == "raise" and sp["to_bb"] >= 100 - 1e-9:
            return "R+ all in preflop, B0 not | " + ("top 5%" if r["pct"] <= 0.05 else "outside the top 5%")
    return "no preflop all-in by R+ alone"


def all_ins(rows):
    """Every R+ line (kept) with a preflop all-in: the spot, the action before it, the result."""
    out = []
    for r in rows:
        for m in r["lines"]:
            spots = m["spots"] if not m.get("b0") else r["base_spots"]
            for j, sp in enumerate(spots):
                if sp["street"] == "preflop" and sp["move"] == "raise" and sp["to_bb"] >= 100 - 1e-9:
                    out.append({"k": r["k"], "pos": r["pos"], "cls": r["cls"], "pct": round(r["pct"], 3),
                                "pre": r["pre"], "decision": j, "situation": sp["situation"],
                                "to_call_bb": sp["to_call_bb"], "pot_bb": sp["pot_bb"],
                                "b0_same": bool(m.get("b0")) or (j < m["split"]),
                                "lines_for_hand": len(r["lines"]), "other": r["other"], "base": r["base"],
                                "resampled": r["resampled"], "labels": sp.get("labels") or b0_labels(r)})
    return out


def main():
    results, rec_dir, tables = sys.argv[1], sys.argv[2], sys.argv[3:]
    print(json.dumps([table_report(results, rec_dir, t) for t in tables], indent=1))


if __name__ == "__main__":
    main()

"""The flagged preflop moves of R+ (an all-in 100bb deep with a hand outside the top 5%, AA folded
before the flop), found hand by hand from the judged run's records, with the abstract spot the
blueprint read each one at (docs/research/runs/s1b/r0_search/DIAGNOSIS.md, "The preflop all-ins").

    python -I docs/research/runs/s1b/r0_search/diagnosis/spots.py RESULTS UNIFORM TABLES OUT.json \
        [--strategy NAME ...] [--tables-run fish247,...] [--jobs 4]

1. The t row (R+ the base, every hand, 120 hands a shard) counts each flag with the hand's class.
   For every flagged shard, the hands there whose class the flag names are reconstructed
   (reconstruct.py: B0 replayed, R+'s lines that reproduce the recorded result and features).
   The flag is placed on the hand whose kept lines carry it.
2. At the flagged decision the hand is replayed in the rules engine and read by UNIFORM (the
   same tree, read rules and translation seed as Mark 3): the abstract decision point, the
   abstract line (each real action as the tree read it), the menu there in real chips.
3. With --strategy (a strategy name as tools/compare.py takes it), each strategy's
   probabilities at that spot, for the hand's own cards.

--from rereads an earlier OUT.json's spots without reconstructing anything (seconds a table):
RESULTS is then that OUT.json, and UNIFORM may be "-" to read the spots with the first
--strategy. Mark 3's frequencies at every flagged spot, on Kevin's Mac ($0, a minute or two;
Mark 3 is mapped, not read into memory):

    python -I docs/research/runs/s1b/r0_search/diagnosis/spots.py \
        docs/research/runs/s1b/r0_search/diagnosis/results/spots.json - - mark3_spots.json --from \
        --strategy 'blueprint:<strategy-1024000000.bps>?tables=<k200>&read=never-all-in+near-all-in&map=1'

(the judged run's R+, judged.json "agents"); then allins.py SPOTS.json mark3_spots.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import multiprocessing as mp
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reconstruct as rc  # noqa: E402

T_SHARD = 120
ENGINE_BB = 100  # the engine's chips a big blind (its moves' amounts)
_MENU = rc.menu
FLAG = re.compile(r"^all in (\d+)bb deep preflop with (\S+)$")
OTHERS = []


def flagged(results, table):
    """[(t shard, label, count, class)] for every flag of the t row at this table."""
    out = []
    for s in range(250):
        d = json.load(open(os.path.join(results, f"s1b-r0s-t-{table}-{s:02d}.json")))["tables"][table]
        for lab, n in (d.get("problems") or {}).items():
            m = FLAG.match(lab)
            cls = m.group(2) if m else ("AA" if lab == "folded AA before the flop" else None)
            if cls:
                out.append((s, lab, n, cls))
    return out


def spot_at(table, k, moves, j):
    """Replays R+'s moves up to its decision j and reads the spot: (reading, menu, situation,
    the engine state's history)."""
    seed = rc.SEEDS[table]
    st = rc.compare.new_stats({}, None)
    holder = {}

    def grab(h, me):
        state = rc.sim.engine_state(h, me)
        holder["state"] = state
        holder["reading"] = rc.UNIFORM.reading(state)
        holder["menu"] = [(m[0], round(m[1] / rc.sim.BB, 2), a) for m, a, _e in _MENU(h, me)]
        holder["log"] = [(i, kind, round(amt / rc.sim.BB, 3), b) for i, kind, amt, b in h.log]
        holder["pot_bb"] = h.pot / rc.sim.BB
        holder["to_call_bb"] = (h.current - h.seats[me].bet) / rc.sim.BB
        holder["me"] = me
        holder["button"] = h.button
        holder["positions"] = {i: h.position(i) for i in range(len(h.seats))}
        holder["styles"] = [s.style for s in h.seats]
        holder["cards"] = list(h.seats[me].cards)
        holder["probs"] = {name: [(m if isinstance(m, str) else [m[0], m[1]], p)
                                  for m, p in strat.probabilities(state)] for name, strat in OTHERS}
        raise rc.Branch

    st["ctl"] = {"moves": moves[:j]}
    try:
        rc.menu = grab
        rc.play(table, seed, k, st)
    except rc.Branch:
        pass
    finally:
        rc.menu = _MENU
    return holder


def describe_reading(reading, holder):
    """The abstract line in words: each real action as the tree read it, chips in big blinds."""
    node, line = reading
    n = len(holder["styles"])
    words = []
    for seat, act in line:
        name = ["BTN", "SB", "BB", "UTG", "HJ", "CO"][seat] if n == 6 else str(seat)
        words.append(f"{name} {act if isinstance(act, str) else 'raise to ' + format(act[1] / 100, 'g')}")
    return node, words


def work(args):
    table, results, uniform, tables, strategies, cap = args
    rc.load_uniform(uniform, tables)
    global OTHERS
    if strategies and not OTHERS:
        import pokerscribe_engine as pe
        OTHERS = [(s, pe.Strategy(s)) for s in strategies]
    rc.sim.app_decide = rc.decide
    out = []
    by_b = {}
    for s, lab, n, cls in flagged(results, table):
        lo = s * T_SHARD
        b = lo // rc.SHARD_HANDS
        if b not in by_b:
            by_b[b] = rc.shard_rows(results, table, b)
        first, rows = by_b[b]
        cands = []
        for k in range(lo, lo + T_SHARD):
            r = rc.hand_record(table, rc.SEEDS[table], k, rows, cap, check_replays=True) if _cls(table, k) == cls else None
            if r is None:
                continue
            lines = ([m for m in r.get("matches", []) if m["features_ok"] and m.get("replay_ok") is not False]
                     if r["diverged"]
                     else [{"b0": True, "moves": [[sp["move"], sp["to_bb"], sp["action"]] for sp in r["base_spots"]],
                            "spots": [dict(sp, labels=_b0_labels(r, sp)) for sp in r["base_spots"]], "split": None}])
            with_flag = [m for m in lines if any(lab in (sp.get("labels") or []) for sp in m["spots"])]
            if with_flag:
                cands.append((r, with_flag, lines))
        entry = {"table": table, "t_shard": s, "label": lab, "count": n, "cls": cls,
                 "hands_with_the_flag_possible": [c[0]["k"] for c in cands]}
        if len(cands) == n:
            entry["found"] = []
            for r, with_flag, lines in cands:
                spots = []
                for m in with_flag:
                    j = next(i for i, sp in enumerate(m["spots"]) if lab in (sp.get("labels") or []))
                    moves = [((mv[0], mv[1] * rc.sim.BB), mv[2]) for mv in m["moves"]]
                    hold = spot_at(table, r["k"], moves, j)
                    node, words = describe_reading(hold["reading"], hold)
                    spots.append({"decision": j, "split": m.get("split"), "same_as_b0": m.get("b0", False) or
                                  (m.get("split") is not None and j < m["split"]),
                                  "node": node, "abstract_line": words, "real_log": hold["log"],
                                  "positions": hold["positions"], "styles": hold["styles"],
                                  "pot_bb": hold["pot_bb"], "to_call_bb": hold["to_call_bb"],
                                  "menu": hold["menu"], "probs": hold["probs"],
                                  "replay_ok": m.get("replay_ok"), "moves": m["moves"], "spots": m["spots"]})
                entry["found"].append({"k": r["k"], "pos": r["pos"], "cards": r["cards"], "base": r["base"],
                                       "other": r["other"], "resampled": r["resampled"],
                                       "lines_kept": len(lines), "lines_with_flag": len(with_flag),
                                       "spots": spots})
        out.append(entry)
    return out


def _b0_labels(r, sp):
    labs = []
    if sp["street"] == "preflop" and sp["move"] == "raise" and sp["to_bb"] >= 100 - 1e-9 and r["pct"] > 0.05:
        labs.append(f"all in 100bb deep preflop with {r['cls']}")
    if sp["street"] == "preflop" and sp["move"] == "fold" and r["cls"] == "AA":
        labs.append("folded AA before the flop")
    return labs


_SEATING = {}


def _cls(table, k):
    """The class of the app's cards in hand k (the deal alone, no play)."""
    import random
    d, r = rc.compare.deal(k, "duplicate", 6)
    seed = rc.SEEDS[table] * 100003 + d
    deck = list(rc.hands.DECK)
    random.Random(seed).shuffle(deck)
    slot = r % 6
    return rc.hands.preflop_class((deck[2 * slot], deck[2 * slot + 1]))


def allin_prob(probs, menu):
    """The probability of the all-in move among a strategy's probabilities at a spot."""
    allin_to = next((to for kind, to, act in menu if act == "all-in"), None)
    if allin_to is None:
        return None
    total = 0.0
    for m, p in probs:
        if not isinstance(m, str) and m[0] == "raise" and abs(m[1] / ENGINE_BB - allin_to) < 1e-6:
            total += p
    return total


def move_prob(probs, move):
    """The probability of R+'s move on the line ([kind, to in bb, action]) among a strategy's
    probabilities at the spot (a check and a call are the same passive move)."""
    if move is None:
        return None
    kind, to_bb = move[0], move[1]
    total = 0.0
    for m, p in probs:
        if isinstance(m, str):
            if m == kind or (m in ("call", "check") and kind in ("call", "check")):
                total += p
        elif kind == "raise" and m[0] == "raise" and abs(m[1] / ENGINE_BB - to_bb) < 0.006:
            total += p
    return total


def reread(spots_file, uniform, tables, strategies, out):
    """--from: no reconstruction. Replays every found spot of an earlier run and reads each
    strategy there (Kevin's Mac with Mark 3: a minute). Checks the abstract node is the one
    recorded. The menu is the recorded one (every action of the node; a trained strategy reading
    the spot would leave out its actions of probability 0)."""
    import pokerscribe_engine as pe
    global OTHERS
    OTHERS = [(s, pe.Strategy(s)) for s in strategies]
    if uniform == "-":
        rc.UNIFORM = OTHERS[0][1]  # the first strategy reads the spot (Mark 3 loaded once)
    else:
        rc.load_uniform(uniform, tables)
    rc.sim.app_decide = rc.decide
    rows = []
    for e in json.load(open(spots_file)):
        for f in e.get("found", []):
            for sp in f["spots"]:
                moves = [((mv[0], mv[1] * rc.sim.BB), mv[2]) for mv in sp["moves"]]
                hold = spot_at(e["table"], f["k"], moves, sp["decision"])
                node, words = describe_reading(hold["reading"], hold)
                move = sp["moves"][sp["decision"]] if sp["decision"] < len(sp["moves"]) else None
                rows.append({"table": e["table"], "label": e["label"], "k": f["k"], "cards": f["cards"],
                             "pos": f["pos"], "decision": sp["decision"], "node": node,
                             "node_as_recorded": node == sp.get("node"), "abstract_line": words,
                             "menu": sp["menu"], "probs": hold["probs"], "move": move,
                             "all_in": {name: allin_prob(p, sp["menu"]) for name, p in hold["probs"].items()},
                             "move_prob": {name: move_prob(p, move) for name, p in hold["probs"].items()}})
    json.dump(rows, open(out, "w"), indent=1)
    for name, _ in OTHERS:
        ps = [r["all_in"][name] for r in rows if r["all_in"].get(name) is not None]
        print(f"{name}: {len(ps)} spots, mean all-in probability {sum(ps) / max(1, len(ps)):.3f}")
    print("nodes as recorded:", sum(r["node_as_recorded"] for r in rows), "of", len(rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", help="the unpacked results folder, or with --from the spots JSON")
    ap.add_argument("uniform")
    ap.add_argument("tables")
    ap.add_argument("out")
    ap.add_argument("--strategy", action="append", default=[])
    ap.add_argument("--from", dest="from_spots", action="store_true",
                    help="RESULTS is an earlier run's OUT.json: reread its spots only")
    ap.add_argument("--tables-run", default=",".join(rc.SEEDS))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--cap", type=int, default=4000)
    a = ap.parse_args()
    if a.from_spots:
        reread(a.results, a.uniform, a.tables, a.strategy, a.out)
        return
    jobs = [(t, a.results, a.uniform, a.tables, a.strategy, a.cap) for t in a.tables_run.split(",")]
    with mp.get_context("fork").Pool(min(a.jobs, len(jobs))) as pool:
        res = [e for part in pool.map(work, jobs) for e in part]
    json.dump(res, open(a.out, "w"), indent=1)
    print(collections.Counter((e["table"], "found" in e) for e in res))


if __name__ == "__main__":
    main()

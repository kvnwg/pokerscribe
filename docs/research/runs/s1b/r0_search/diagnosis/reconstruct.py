"""Reconstruct R+'s line in each hand of the judged run's b row (R+ against B0) from what the run
recorded, $0, on local CPU (docs/research/runs/s1b/r0_search/DIAGNOSIS.md, "How the hands were
recovered").

    python -I docs/research/runs/s1b/r0_search/diagnosis/reconstruct.py TABLE RESULTS UNIFORM TABLES OUT \
        [--shards 0-49] [--jobs 4] [--cap 4000] [--check-replays]

RESULTS is the unpacked `s1b-r0s-judged/results/` (results.tar.xz); UNIFORM a six-lean table
strategy file whose every probability is zero (`mk_uniform.py`), so that it lists every menu
action of the tree at any spot, in real chips, as Mark 3 reads it (the same tree, read rules and
translation seed; neither the strategy nor the buckets enter the reading or the chip amounts);
TABLES that file's bucket tables. OUT gets one JSON line a hand.

What a shard recorded for each hand (tools/compare.py --save): B0's result (base), R+'s
(other), the replayed-6 difference (resampled), the luck features of the first play (x,
checked_down), the deck. Not R+'s moves. They are recovered here:

1. The hand is played again with B0 in the app's seat (same seeds, keyed bots): its result must
   equal the recorded base exactly (it does for every hand), which checks the deal, the seats
   and the bots' seeds.
2. R+ moves as B0 does up to the first decision where their moves differ (tools/compare.py:
   that is where the hand is replayed with R+, and the keyed bots draw the same numbers). For
   each possible split decision j, every menu move other than B0's at j, and every menu move
   at R+'s later decisions, the hand is played to the end (depth-first, the bots keyed as in
   the run). A line matches when R+'s result equals the recorded other and the luck features
   of the line against B0's (tools/luck.features, after the split's board, exact_only as the
   run used) equal the recorded x and checked_down.
3. The line's labels: tools/simulate.check_advice's all-in rule and AA fold for R+'s moves, as
   the run counted them (problems per shard: read.py's "problems").

4. With --check-replays, where the kept lines part at different decisions or with different
   moves, each line's replayed-6 raw figure is recomputed (tools/compare.py's replays: the
   hidden cards redealt from the split, salts 1 to 5) and must equal the recorded
   resampled_raw; a line that fails is marked replay_ok false. Computable only where R+ has no
   decision after its parting move (a fold, an all-in): R+'s later moves in the replays are
   fresh draws from Mark 3's strategy.

A hand where the recorded results say the two never parted (difference, replayed-6 figure and
features all zero) is not searched. More than --cap lines for one hand stops its search
("capped").
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import compare  # noqa: E402
import luck  # noqa: E402
import simulate as sim  # noqa: E402
from app.poker import hands  # noqa: E402
from app.poker.advice import Advice  # noqa: E402
from app.poker.ranges import preflop_percentile  # noqa: E402

SEEDS = {"mixed": 1301833, "stations": 1301834, "nits": 1301835, "tags": 1301836, "lags": 1301837,
         "maniacs": 1301838, "fish247": 1301839}
SHARD_HANDS = 600
EPS = 1e-6
_ORIG_DECIDE = sim.app_decide
UNIFORM = None


class Branch(Exception):
    """The scripted app has no move for this decision: the menu is in the controller."""


class Capped(Exception):
    pass


def load_uniform(path: str, tables: str):
    global UNIFORM
    if UNIFORM is not None:
        return
    import pokerscribe_engine as pe
    UNIFORM = pe.Strategy(f"blueprint:{path}?tables={tables}&read=never-all-in+near-all-in&map=1")


def menu(h, me):
    """Every move R+ could make here, as tools/simulate.agent_decision turns an engine move into
    the app's move: [(sim move, advice action, engine move)]. Where the engine can't follow the
    hand (or it is over there by rounding) the one forced move, as agent_decision plays it."""
    seat = h.seats[me]
    to_call = h.current - seat.bet
    total = seat.stack + seat.bet
    try:
        state = sim.engine_state(h, me)
    except sim.HandOver:
        adv = (Advice("call", "CALL", "", amount=min(to_call, seat.stack), basis="agent-over") if to_call > 1e-9
               else Advice("check", "CHECK", "", basis="agent-over"))
        return [(sim.app_move(h, me, adv), adv.action, "over")]
    except sim.Unreplayable:
        adv = (Advice("fold", "FOLD", "", basis="agent-fallback") if to_call > 1e-9
               else Advice("check", "CHECK", "", basis="agent-fallback"))
        return [(sim.app_move(h, me, adv), adv.action, "fallback")]
    legal = state.legal_actions()
    out = []
    for move, _p in UNIFORM.probabilities(state):
        if move == "fold":
            adv = Advice("fold", "FOLD", "", basis="agent")
        elif move == "check":
            adv = Advice("check", "CHECK", "", basis="agent")
        elif move == "call":
            adv = Advice("call", f"CALL {min(to_call, seat.stack):g}", "", amount=min(to_call, seat.stack),
                         basis="agent")
        elif move[1] >= legal.max_raise_to:
            adv = Advice("all-in", f"ALL IN ({total:g})", "", amount=total, basis="agent")
        else:
            lowest = min(total, h.current + h.min_raise)
            to = lowest if move[1] <= legal.min_raise_to else min(total, max(lowest, move[1] / sim.UNIT))
            word = "bet" if h.current <= 0 else "raise"
            adv = Advice(word, f"{'BET' if word == 'bet' else 'RAISE TO'} {to:g}", "", amount=to, basis="agent")
        m = sim.app_move(h, me, adv)
        if not any(same(m, x[0]) for x in out):
            out.append((m, adv.action, move if isinstance(move, str) else ["raise", move[1]]))
    return out


def same(a, b) -> bool:
    return a[0] == b[0] and abs(a[1] - b[1]) < 1e-9


def labels(h, me, action: str):
    """tools/simulate.check_advice's strategy labels for a move of R+'s (the run's problems)."""
    seat = h.seats[me]
    cls = hands.preflop_class(seat.cards)
    out = []
    if action == "all-in":
        depth = (seat.stack + seat.bet) / sim.BB
        if depth >= 40 and not h.board and preflop_percentile(cls) > 0.05:
            out.append(f"all in {depth:.0f}bb deep preflop with {cls}")
        elif depth >= 25 and not h.board and preflop_percentile(cls) > 0.10 and any(
                not o.folded and o.stack + o.bet >= 25 * sim.BB for j, o in enumerate(h.seats) if j != me):
            out.append(f"all in {depth:.0f}bb with {cls} while a big stack is in")
    if action == "fold" and not h.board and cls == "AA":
        out.append("folded AA before the flop")
    return out


def decide(h, me, budget_ms, stats):
    """The app's move: B0's (recorded in stats["moves"]), or the script's (stats["ctl"])."""
    ctl = stats.get("ctl")
    if ctl is None:
        move = _ORIG_DECIDE(h, me, budget_ms, stats)
        stats.setdefault("moves", []).append(move)
        return move
    j = len(h.spots)
    if j < len(ctl["moves"]):
        move, action = ctl["moves"][j]
    else:
        ctl["menu"] = menu(h, me)
        raise Branch
    if move[0] == "raise" and move[1] >= h.seats[me].stack + h.seats[me].bet - 1e-9:
        action = "all-in"  # what R+'s advice is for this move (agent_decision), whoever's move it was
    rec = sim.spot(h, me, action)
    rec["move"], rec["to_bb"] = move[0], move[1] / sim.BB
    rec["labels"] = labels(h, me, action)
    rec["to_call"] = h.current - h.seats[me].bet
    h.spots.append(rec)
    return move


def play(table, seed, k, stats):
    d, r = compare.deal(k, "duplicate", 6)
    styles, names = sim.seating(table, seed, d, 6)
    net = sim.play_hand(styles, d % 6, seed * 100003 + d, 0, 100.0, stats, "even", names, None, k + 1,
                        rotate=r, keyed=True)[0] / sim.BB
    return net


def spot_summary(sp):
    return {k: sp.get(k) for k in ("street", "pos", "pot_type", "situation", "players", "facing", "made", "draw",
                                   "action", "pot_bb", "to_call_bb", "put_in_bb", "move", "to_bb", "labels")}


def search(table, seed, k, base_moves, base_rec, want, x, cd, cap):
    """Every line of R+'s from a split that gives the recorded result and luck features."""
    found, leaves = [], [0]
    base_features = {}

    def run(prefix):
        st = compare.new_stats({}, None)
        st["ctl"] = {"moves": prefix}
        try:
            net = play(table, seed, k, st)
        except Branch:
            return None, st["ctl"]["menu"]
        return (net, st["last"]), None

    def explore(prefix, split):
        res, options = run(prefix)
        if res is not None:
            leaves[0] += 1
            if leaves[0] > cap:
                raise Capped
            net, rec = res
            if abs(net - want) < EPS:
                after = base_rec["spots"][split]["board_len"]
                if after not in base_features:
                    base_features[after] = luck.features(base_rec, after=after, exact_only=True)
                f0 = base_features[after]
                f1 = luck.features(rec, after=after, exact_only=True)
                fd = [b - a for a, b in zip(f0, f1)]
                ok = (all(abs(a - b) < EPS for a, b in zip(fd[1:], x))
                      and abs((net - base_rec["net"]) - fd[0] - cd) < EPS)
                found.append({"split": split, "net": net, "moves": [[m[0], m[1] / sim.BB, a] for m, a in prefix],
                              "spots": [spot_summary(s) for s in rec["spots"]], "features_ok": ok,
                              "final_live": len(rec["final_live"]), "board": list(rec["final_board"])})
            return
        for m, action, _eng in options:
            if len(prefix) == split and same(m, base_moves[split]):
                continue  # at the split R+'s move differs from B0's
            explore(prefix + [(m, action)], split)

    b0_actions = [s["action"] for s in base_rec["spots"]]
    for split in range(len(base_moves)):
        explore([(m, a) for m, a in zip(base_moves[:split], b0_actions[:split])], split)
    return found, leaves[0]


def replay_raw(table, k, base_rec, line, resample=6):
    """The run's replayed-6 raw difference (resampled_raw) for this line of R+'s, as
    tools/compare.paired makes it: the first play, then resample - 1 plays from the split with
    fresh bot numbers and board, the bots still in redealt (hidden.redeal), B0 and R+ each.
    Computable only where R+ has no decision after the split in any of them (a fold, an all-in,
    a call that puts it all in, or nobody acting after it): else None, since R+'s later moves
    there are fresh draws from Mark 3's strategy."""
    import hidden
    seed = SEEDS[table]
    d, r = compare.deal(k, "duplicate", 6)
    styles, names = sim.seating(table, seed, d, 6)
    hand_seed = seed * 100003 + d
    j = line["split"]
    classes = hidden.live_classes(base_rec, j)
    draws = hidden.redeal(classes, resample - 1, (hand_seed, r, "redeal")) if classes else None
    moves = [((m[0], m[1] * sim.BB), m[2]) for m in line["moves"][:j + 1]]
    raws = [line["net"] - base_rec["net"]]
    sim.clear_advice_cache()
    for salt in range(1, resample):
        nets = []
        for ctl in ({"moves": moves}, None):  # R+ first: it stops the check soonest
            st = compare.new_stats({}, None)
            if ctl is not None:
                st["ctl"] = ctl
            try:
                sim.play_hand(styles, d % 6, hand_seed, 0, 100.0, st, "even", names, None, k + 1, rotate=r,
                              keyed=True, split_at=j, resample=salt,
                              hole_override=draws[salt - 1] if draws else None)
            except Branch:
                return None
            nets.append(st["last"]["net"])
        raws.append(nets[0] - nets[1])
    return sum(raws) / len(raws)


def hand_record(table, seed, k, rows, cap, check_replays=False):
    i = k % SHARD_HANDS
    st = compare.new_stats({}, None)
    net = play(table, seed, k, st)
    rec = st["last"]
    base, other = rows["base"][i], rows["other"][i]
    seat_cards = rec["cards"][rec["me"]]
    cls = hands.preflop_class(seat_cards)
    pre = []
    for ev in rec["events"]:
        if ev[0] == "app":
            break
        if ev[0] == "bot":
            b = rec["bot_decisions"][ev[1]]
            pre.append([b["i"], b["action"][0], round(b["action"][1], 4)])
    out = {"table": table, "k": k, "deck": rows["decks"][i], "pos": rec["pos"], "cards": list(seat_cards),
           "cls": cls, "pct": preflop_percentile(cls), "pre": pre, "base": base, "other": other,
           "diff": rows["diffs"][i], "resampled": rows["resampled"][i], "resampled_raw": rows["resampled_raw"][i],
           "checked_down": rows["checked_down"][i], "x": rows["x"][i], "base_ok": abs(net - base) < EPS,
           "base_spots": [spot_summary(s) for s in rec["spots"]], "base_board": list(rec["final_board"]),
           "base_live": len(rec["final_live"])}
    diverged = (abs(rows["diffs"][i]) > 0 or abs(rows["resampled"][i]) > 0 or any(abs(v) > 0 for v in rows["x"][i]))
    out["diverged"] = diverged
    if not diverged:
        return out
    t = time.time()
    try:
        found, n = search(table, seed, k, st["moves"], rec, other, rows["x"][i], rows["checked_down"][i], cap)
        out["status"] = "searched"
    except Capped:
        found, n = [], cap
        out["status"] = "capped"
    out["leaves"], out["seconds"] = n, round(time.time() - t, 3)
    out["matches"] = found
    ok = [m for m in found if m["features_ok"]]
    if check_replays and len(ok) > 1 and len({(m["split"], m["moves"][m["split"]][0]) for m in ok}) > 1:
        # only where the lines part at different decisions or with different kinds of move
        for m in ok:
            raw = replay_raw(table, k, rec, m)
            m["replay_raw"] = raw
            m["replay_ok"] = None if raw is None else abs(raw - rows["resampled_raw"][i]) < EPS
    return out


def shard_rows(results, table, s):
    name = os.path.join(results, f"s1b-r0s-b-{table}-{s:02d}")
    d = json.load(open(name + ".json"))["tables"][table]
    first = json.load(open(name + ".done.json"))["command"]
    first = int(first[first.index("--first-hand") + 1])
    return first, d


def work(args):
    table, results, uniform, tables, s, cap, out, check = args
    load_uniform(uniform, tables)
    sim.app_decide = decide
    first, rows = shard_rows(results, table, s)
    seed = SEEDS[table]
    path = os.path.join(out, f"{table}-{s:02d}.jsonl")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        for k in range(first, first + SHARD_HANDS):
            f.write(json.dumps(hand_record(table, seed, k, rows, cap, check)) + "\n")
    os.replace(tmp, path)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("results")
    ap.add_argument("uniform")
    ap.add_argument("tables")
    ap.add_argument("out")
    ap.add_argument("--shards", default="0-49")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--cap", type=int, default=4000)
    ap.add_argument("--check-replays", action="store_true",
                    help="check each kept line's replayed-6 raw figure where it is computable (replay_raw)")
    a = ap.parse_args()
    lo, hi = (int(v) for v in a.shards.split("-"))
    os.makedirs(a.out, exist_ok=True)
    todo = [s for s in range(lo, hi + 1) if not os.path.exists(os.path.join(a.out, f"{a.table}-{s:02d}.jsonl"))]
    jobs = [(a.table, a.results, a.uniform, a.tables, s, a.cap, a.out, a.check_replays) for s in todo]
    with mp.get_context("fork").Pool(a.jobs) as pool:
        for s in pool.imap_unordered(work, jobs):
            print(f"{a.table} shard {s:02d} done", flush=True)


if __name__ == "__main__":
    main()

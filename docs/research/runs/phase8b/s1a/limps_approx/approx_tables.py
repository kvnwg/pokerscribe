"""The table runs of S1a's cheap limp handling (LIMP_APPROX.md, pre-registered in
experiments.md, "S1a: cheap approximate limp handling"). #153's limp_tables.py (the paired
duplicate comparison of tools/compare.py, replayed 6 times, every hand tagged by what the bots
did before the agent's first action, and the twin tables) with:

- `route:BASE;PATCH[;SCOPE]` names (the Python bindings' limp router) as variants;
- more tags: our cards, the limpers' seats and cards, the pot and players at the flop, how the
  hand ended, whether the agent saw the flop and whether anyone raised before it;
- `--force fold|limp|iso1|iso2` (measurement B): OTHER is BASE's strategy except at its first
  decision after a bot's limp with no raise yet, where it plays one fixed action: `fold` (a
  check in the big blind), `limp` (call; a check in the big blind), `iso1` (a raise to the
  largest bet plus the pot after calling), `iso2` (plus twice that pot), clamped to the legal
  raises;
- `--audit` (measurement A): OTHER is BASE itself (nothing differs, nothing is replayed); at
  each of BASE's decisions in a hand where a bot limped before its first action, the real pot,
  stacks and history and the abstract node and line (`Strategy.reading`) are kept for audit.py.

    python approx_tables.py OTHER BASE --tables mixed,stations --hands 20004 --seed 1301211 \\
        [--twin none|fold|open] [--force fold|limp|iso1|iso2] [--audit] [--jobs 4] --out r.json

OTHER and BASE are compare.py variants (`blueprint:FILE?tables=DIR[&read=...]`,
`route:BASE;PATCH;SCOPE`). Each table gets its own seed, `--seed` plus the table's place in
TUNING_TABLES (mixed 0, stations 1, nits 2, tags 3, lags 4, maniacs 5, fish247 6). Only the
training tables are allowed.

Like limp_tables.py, the script changes nothing in tools/: it wraps simulate.play_hand (tags,
audit rows), simulate.bot_decide (twins), simulate.decision (forced first actions, the audit)
and simulate.parse_variant (route names) in this process; compare.run_paired forks its workers
after the wraps, so they share them.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
for _ in range(6):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import compare  # noqa: E402
import simulate as sim  # noqa: E402

TWIN = "none"
REPLACED = set()  # the seeds (h.last_spec) of the bot decisions a twin table replaced
AUDIT_ROWS = []  # the hand being played: the audited variant's rows, moved to stats by play_hand
STREET_OF = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}


def tag(rec) -> dict:
    """What happened before the agent's first action (limp_tables.py's tags), and more."""
    limpers = replaced = 0
    seats = len(rec["seats"])
    names = sim.POSITIONS if seats == 6 else sim.position_names(seats)
    button = (rec["me"] - names.index(rec["pos"])) % seats
    limps = []  # (the limper's position, limps before it)
    limper_seats = []
    for kind, idx in rec["events"]:
        if kind == "app":
            break
        snap = rec["bot_decisions"][idx]
        if snap["board"] or snap["current"] > sim.BB + 1e-9 or snap["bet"] > 1e-9:
            continue
        if snap["action"][0] == "call":
            limps.append((names[(snap["i"] - button) % seats], limpers + replaced))
            limper_seats.append(snap["i"])
            limpers += 1
        elif snap.get("spec") is not None and snap["spec"] in REPLACED:
            limps.append((names[(snap["i"] - button) % seats], limpers + replaced))
            limper_seats.append(snap["i"])
            replaced += 1
    spots = rec["spots"]
    own_limp = any(sp["street"] == "preflop" and sp["move"] == "call" and sp["put_in_bb"] <= 1e-9
                   and sp["current_bb"] <= 1.0 + 1e-9 for sp in spots)
    flop = None
    for snap in rec["bot_decisions"]:
        if len(snap["board"]) == 3:
            flop = len(snap["live"])
            break
    first = spots[0] if spots else None
    two = (any(not b["board"] and len(b["live"]) == 2 for b in rec["bot_decisions"])
           or any(sp["street"] == "preflop" and sp["players"] == 2 for sp in spots))
    flop_pot = flop_live = None
    for c in rec["chance"]:
        if len(c["board"]) == 0:
            flop_pot = sum(c["put_in"]) / sim.BB
            flop_live = len(c["live"])
    raised_pre = (any(sp["street"] == "preflop" and sp["move"] == "raise" for sp in spots)
                  or any(not b["board"] and b["action"][0] == "raise" for b in rec["bot_decisions"]))
    ended = ("showdown" if len(rec["final_live"]) > 1 else STREET_OF[len(rec["final_board"])])
    return {"limpers": limpers, "replaced": replaced, "limps": limps, "own_limp": own_limp, "pos": rec["pos"],
            "players_at_first": first["players"] if first else None, "pot_of_two_preflop": two,
            "flop_players": flop,
            # S1a's own tags
            "me_cards": list(rec["cards"][rec["me"]]), "limper_seats": limper_seats,
            "limper_cards": [list(rec["cards"][i]) for i in limper_seats],
            "first_unraised": (first["current_bb"] <= 1.0 + 1e-9) if first else None,
            "saw_flop": any(sp["street"] == "flop" for sp in spots), "flop_pot": flop_pot,
            "flop_live": flop_live, "raised_pre": raised_pre, "ended": ended, "net": rec["net"]}


_play_hand = sim.play_hand
_bot_decide = sim.bot_decide
_decision = sim.decision
_parse_variant = sim.parse_variant


def play_hand(*args, **kwargs):
    AUDIT_ROWS.clear()
    net = _play_hand(*args, **kwargs)
    if kwargs.get("split_at") is None:
        stats = args[5] if len(args) > 5 else kwargs["stats"]
        stats.setdefault("limp_tags", []).append(tag(stats["last"]))
        if isinstance(stats.get("variant"), dict) and stats["variant"].get("audit"):
            stats.setdefault("audit_rows", []).append(list(AUDIT_ROWS))
    AUDIT_ROWS.clear()
    return net


def bot_decide(h, i, rng):
    kind, to = _bot_decide(h, i, rng)
    if TWIN != "none" and kind == "call" and not h.board and h.current <= sim.BB + 1e-9:
        if h.seats[i].bet <= 1e-9:  # a limp (not the small blind completing)
            if getattr(h, "last_spec", None) is not None:
                REPLACED.add(h.last_spec)
            return ("fold", 0.0) if TWIN == "fold" else ("raise", 2.5 * sim.BB)
    return kind, to


def parse_variant(text: str) -> dict:
    if text.startswith("route:"):
        return {"agent": text}
    return _parse_variant(text)


def limp_seats(h, me) -> list:
    """The seats that limped before the agent's first action: calls of the big blind before
    any raise, by a seat other than the small blind (the blinds aren't in the log)."""
    sb, _ = sim.blind_seats(h.button, len(h.seats))
    out = []
    for i, kind, _amount, board_len in h.log:
        if i == me or board_len != 0 or kind == "raise":
            break
        if kind == "call" and i != sb:
            out.append(i)
    return out


class Forced:
    """One fixed action (measurement B) at the engine's state, in engine chips."""

    def __init__(self, how: str):
        self.how = how

    def probabilities(self, state):
        legal = state.legal_actions()
        to_call = legal.call or 0
        if self.how == "fold":
            return [("check" if legal.check else "fold", 1.0)]
        if self.how == "limp" or not legal.can_raise:
            return [("check" if legal.check else "call", 1.0)]
        times = {"iso1": 1, "iso2": 2}[self.how]
        to = state.max_bet + times * (state.pot + to_call)
        return [(("raise", min(max(to, legal.min_raise_to), legal.max_raise_to)), 1.0)]


def audit_row(h, me, name) -> None:
    """The audited variant's decision in a hand where a bot limped before its first action."""
    if not limp_seats(h, me):
        return
    try:
        state = sim.engine_state(h, me)
    except (sim.HandOver, sim.Unreplayable):
        return
    node, line = sim.strategy(name).reading(state)
    n = state.num_players
    AUDIT_ROWS.append({
        "spot": len(h.spots), "me": me, "street": state.street, "button": state.button,
        "live": [j for j in range(n) if not state.is_folded(j)], "pot": state.pot,
        "stacks": list(state.stacks), "bets": list(state.bets), "max_bet": state.max_bet,
        "history": [(m["street"], m["seat"], m["action"], m["amount"]) for m in state.history()],
        "node": node, "line": [(s, a) for s, a in line],
    })


def decision(h, me, overrides, st=None):
    if isinstance(overrides, dict) and ("force" in overrides or overrides.get("audit")):
        name = overrides["agent"]
        how = overrides.get("force")
        if how is not None and not h.spots and not h.board and h.current <= sim.BB + 1e-9 and limp_seats(h, me):
            saved = sim.strategy
            sim.strategy = lambda n: Forced(how) if n == name else saved(n)
            try:
                return sim.agent_decision(h, me, name)  # its fallbacks and conversion, one answer
            finally:
                sim.strategy = saved
        adv = _decision(h, me, {"agent": name}, st)
        if overrides.get("audit") and h.split_at is None:
            audit_row(h, me, name)
        return adv
    return _decision(h, me, overrides, st)


sim.play_hand = play_hand
sim.bot_decide = bot_decide
sim.decision = decision
sim.parse_variant = parse_variant


def summary(values, units):
    return compare.summary(values, units) if values else (float("nan"), float("nan"))


def by_class(values, units, tags, total):
    """Each class's contribution to the table's bb/100 (its hands' values over all hands)
    with a deck-clustered SE, and its mean per hand of the class."""
    out = {}

    def limps(t):
        return t["limpers"] + t["replaced"]
    classes = {"A": lambda t: limps(t) >= 1, "B": lambda t: limps(t) == 0, "A1": lambda t: limps(t) == 1,
               "A2": lambda t: limps(t) == 2, "A3+": lambda t: limps(t) >= 3}
    for name, keep in classes.items():
        masked = [v if keep(t) else 0.0 for v, t in zip(values, tags)]
        contrib, se = summary(masked, units)
        n = sum(1 for t in tags if keep(t))
        inside = [v for v, t in zip(values, tags) if keep(t)]
        mean = 100 * sum(inside) / n if n else float("nan")
        out[name] = {"hands": n, "share": n / total, "contribution": contrib, "se": se, "per_class_hand": mean}
    return out


def main():
    global TWIN
    ap = argparse.ArgumentParser()
    ap.add_argument("other")
    ap.add_argument("base")
    ap.add_argument("--tables", default=",".join(sim.TUNING_TABLES))
    ap.add_argument("--hands", type=int, default=20004)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--twin", default="none", choices=("none", "fold", "open"))
    ap.add_argument("--force", choices=("fold", "limp", "iso1", "iso2"),
                    help="measurement B: OTHER (= BASE) plays this at its first decision after a limp")
    ap.add_argument("--audit", action="store_true", help="measurement A: OTHER = BASE, BASE's limped decisions kept")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    TWIN = a.twin
    for t in a.tables.split(","):
        if t not in sim.TUNING_TABLES:
            sys.exit(f"{t}: only the training tables (TUNING_TABLES) are allowed here")
    if a.hands % 6:
        sys.exit("--hands must be a multiple of 6 (whole decks)")
    other, base = sim.parse_variant(a.other), sim.parse_variant(a.base)
    if a.force or a.audit:
        if a.force and a.audit:
            sys.exit("--force and --audit are separate runs")
        if sim.agent_name(other) is None or sim.agent_name(other) != sim.agent_name(base):
            sys.exit("--force and --audit need OTHER to be BASE (a Rust strategy)")
        if a.force:
            other = dict(other, force=a.force)
        else:
            base = dict(base, audit=True)
    result = {"args": vars(a), "tables": {}}
    for table in a.tables.split(","):
        seed = a.seed + sim.TUNING_TABLES.index(table)
        t0 = time.time()
        sa, sb, diffs, replayed, extra = compare.run_paired(
            base, other, a.hands, table, seed, 100.0, "even", False, "duplicate", True, False, a.jobs,
            6, False, False, True, True, 6, shared_cards=True)
        tags = sa["limp_tags"]
        assert len(tags) == len(diffs) == len(extra["resampled"]), (len(tags), len(diffs))
        units = [(table, d) for d in extra["decks"]]
        rs, rse = summary(extra["resampled"], units)
        row = {"seed": seed, "hands": a.hands, "replayed": replayed, "seconds": time.time() - t0,
               "replayed6": [rs, rse], "raw": list(summary(diffs, units)),
               "classes": by_class(extra["resampled"], units, tags, a.hands),
               "own_limps": {"base": sum(t["own_limp"] for t in tags),
                             "other": sum(t["own_limp"] for t in sb.get("limp_tags", []))},
               "hand_over": len(extra["hand_over"]),
               "agent": {"base": dict(sa.get("agent", {})), "other": dict(sb.get("agent", {}))},
               "per_hand": {"resampled": extra["resampled"], "diffs": diffs, "decks": extra["decks"],
                            "tags": tags, "other_tags": sb.get("limp_tags", [])}}
        if a.audit:
            assert len(sa["audit_rows"]) == len(tags)
            row["audit_rows"] = sa["audit_rows"]
        result["tables"][table] = row
        c = row["classes"]
        print(f"{table:9s} {a.twin:4s} replayed 6: {rs:+6.2f} ± {rse:4.2f} bb/100 | A (limp before us, "
              f"{100 * c['A']['share']:4.1f}%): {c['A']['contribution']:+6.2f} ± {c['A']['se']:4.2f} | "
              f"B: {c['B']['contribution']:+6.2f} ± {c['B']['se']:4.2f} | {replayed}/{a.hands} differ, "
              f"{row['seconds']:.0f}s", flush=True)
    # Pooled over the tables: the mean of the tables' figures (each table the same hands).
    k = len(result["tables"])
    if k:
        rows = list(result["tables"].values())
        mean = sum(r["replayed6"][0] for r in rows) / k
        se = math.sqrt(sum(r["replayed6"][1] ** 2 for r in rows)) / k
        cls = {}
        for name in ("A", "B", "A1", "A2", "A3+"):
            m = sum(r["classes"][name]["contribution"] for r in rows) / k
            s = math.sqrt(sum(r["classes"][name]["se"] ** 2 for r in rows)) / k
            cls[name] = [m, s]
        result["pooled"] = {"replayed6": [mean, se], "classes": cls}
        print(f"POOLED    {a.twin:4s} replayed 6: {mean:+6.2f} ± {se:4.2f} | A {cls['A'][0]:+6.2f} ± "
              f"{cls['A'][1]:4.2f} | B {cls['B'][0]:+6.2f} ± {cls['B'][1]:4.2f}", flush=True)
    with open(a.out, "w") as f:
        json.dump(result, f)


if __name__ == "__main__":
    main()

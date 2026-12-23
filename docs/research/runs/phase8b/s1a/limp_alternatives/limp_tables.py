"""The limp alternatives' table runs (LIMP_ALTERNATIVES.md, pre-registered in experiments.md):
tools/compare.py's paired duplicate comparison, replayed 6 times, with each hand tagged by
what the opponents did before the agent's first action, and optionally at "twin" tables where
every bot's limp is replaced.

    python limp_tables.py OTHER BASE --tables mixed,stations --hands 20004 --seed 1301701 \
        [--twin none|fold|open] [--no-own-limp] [--jobs 4] --out result.json

OTHER and BASE are compare.py variants (`blueprint:FILE?tables=DIR`, `{}` for B0). Each table
gets its own seed, `--seed` plus the table's place in TUNING_TABLES (mixed 0, stations 1, nits 2,
tags 3, lags 4, maniacs 5, fish247 6), so a subset of the tables keeps each table's seed.

Tags (one per hand, from the base variant's play, which both variants share up to the
agent's first action, so a hand's tag is the same whichever variant plays it):

- `limpers`: bots that limped (called the big blind before any raise, not the small blind
  completing) before the agent's first action;
- `pos`: the agent's position;
- `replaced`: at twin tables, the limps replaced before the agent's first action (the hand
  would have been one with `limpers` >= 1 at the original table);
- `limps`: each of those limps (replaced or not) as (the limper's position, limps before it);
- `players_at_first`: players still in at the agent's first decision (2: a pot of two, where
  two-player preflop search could act);
- `pot_of_two_preflop`: some decision before the flop (a bot's or the agent's) had only two
  players in (where part (c)'s preflop search may act);
- `own_limp`: the agent limped itself (called the big blind before any raise, not from a blind);
- `flop_players`: players still in at the first bot decision on the flop (None if no bot
  decided there).

The base variant's tags give the classes (every hand is played by it); the other variant's,
kept for the hands it played differently, give its own limps.

`--no-own-limp` is alternative (i) as a play-time switch: OTHER never limps itself (open, or
behind a limper), its chances at such a spot renormalized without the call; BASE is unchanged.

Twin tables (`--twin`): the same bots, each limp replaced: `fold` (the hand the bot would limp
with folds) or `open` (it raises to 2.5 big blinds, the size the lean blueprint reads a limp
as). The small blind's complete and every other decision are unchanged.

The script changes nothing in tools/: it wraps simulate.play_hand (to tag) and
simulate.bot_decide (for twins) in this process; compare.run_paired forks its workers after
the wrap, so they share it (on macOS too: run_paired forks when a Rust strategy plays).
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


def tag(rec) -> dict:
    """What happened before the agent's first action, and how many saw the flop."""
    limpers = replaced = 0
    seats = len(rec["seats"])
    names = sim.POSITIONS if seats == 6 else sim.position_names(seats)
    button = (rec["me"] - names.index(rec["pos"])) % seats
    limps = []  # (the limper's position, limpers before it), every limp before the agent's first action
    for kind, idx in rec["events"]:
        if kind == "app":
            break
        snap = rec["bot_decisions"][idx]
        if snap["board"] or snap["current"] > sim.BB + 1e-9 or snap["bet"] > 1e-9:
            continue
        if snap["action"][0] == "call":
            limps.append((names[(snap["i"] - button) % seats], limpers + replaced))
            limpers += 1
        elif snap.get("spec") is not None and snap["spec"] in REPLACED:
            limps.append((names[(snap["i"] - button) % seats], limpers + replaced))
            replaced += 1
    own_limp = any(sp["street"] == "preflop" and sp["move"] == "call" and sp["put_in_bb"] <= 1e-9
                   and sp["current_bb"] <= 1.0 + 1e-9 for sp in rec["spots"])
    flop = None
    for snap in rec["bot_decisions"]:
        if len(snap["board"]) == 3:
            flop = len(snap["live"])
            break
    first = rec["spots"][0] if rec["spots"] else None
    two = (any(not b["board"] and len(b["live"]) == 2 for b in rec["bot_decisions"])
           or any(sp["street"] == "preflop" and sp["players"] == 2 for sp in rec["spots"]))
    return {"limpers": limpers, "replaced": replaced, "limps": limps, "own_limp": own_limp, "pos": rec["pos"],
            "players_at_first": first["players"] if first else None, "pot_of_two_preflop": two,
            "flop_players": flop}


_play_hand = sim.play_hand
_bot_decide = sim.bot_decide


def play_hand(*args, **kwargs):
    net = _play_hand(*args, **kwargs)
    if kwargs.get("split_at") is None:
        stats = args[5] if len(args) > 5 else kwargs["stats"]
        stats.setdefault("limp_tags", []).append(tag(stats["last"]))
    return net


def bot_decide(h, i, rng):
    kind, to = _bot_decide(h, i, rng)
    if TWIN != "none" and kind == "call" and not h.board and h.current <= sim.BB + 1e-9:
        if h.seats[i].bet <= 1e-9:  # a limp (not the small blind completing)
            if getattr(h, "last_spec", None) is not None:
                REPLACED.add(h.last_spec)
            return ("fold", 0.0) if TWIN == "fold" else ("raise", 2.5 * sim.BB)
    return kind, to


sim.play_hand = play_hand
sim.bot_decide = bot_decide

# Alternative (i), a play-time switch (--no-own-limp): OTHER never limps itself (open or behind a
# limper: calling the big blind before any raise, not from a blind). At such a spot its chances
# without the call are renormalized and drawn as usual; everything else is as it was.
NO_LIMP_NAME = None
_agent_decision = sim.agent_decision
_strategy = sim.strategy


class _NoCall:
    def __init__(self, inner):
        self.inner = inner

    def probabilities(self, state):
        probs = self.inner.probabilities(state)
        kept = [(m, p) for m, p in probs if m != "call"]
        return kept if sum(p for _, p in kept) > 0 else probs


def agent_decision(h, me, name):
    seat = h.seats[me]
    if (name is not None and name == NO_LIMP_NAME and not h.board and h.current <= sim.BB + 1e-9
            and seat.bet <= 1e-9):
        sim.strategy = lambda n: _NoCall(_strategy(n)) if n == name else _strategy(n)
        try:
            return _agent_decision(h, me, name)
        finally:
            sim.strategy = _strategy
    return _agent_decision(h, me, name)


sim.agent_decision = agent_decision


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
    global TWIN, NO_LIMP_NAME
    ap = argparse.ArgumentParser()
    ap.add_argument("other")
    ap.add_argument("base")
    ap.add_argument("--tables", default=",".join(sim.TUNING_TABLES))
    ap.add_argument("--hands", type=int, default=20004)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--twin", default="none", choices=("none", "fold", "open"))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-own-limp", action="store_true",
                    help="alternative (i): OTHER never limps itself (its chances renormalized without the call)")
    a = ap.parse_args()
    TWIN = a.twin
    for t in a.tables.split(","):
        if t not in sim.TUNING_TABLES:
            sys.exit(f"{t}: only the training tables (TUNING_TABLES) are allowed here")
    if a.hands % 6:
        sys.exit("--hands must be a multiple of 6 (whole decks)")
    other, base = sim.parse_variant(a.other), sim.parse_variant(a.base)
    if a.no_own_limp:
        NO_LIMP_NAME = sim.agent_name(other)
        if NO_LIMP_NAME is None or NO_LIMP_NAME == sim.agent_name(base):
            sys.exit("--no-own-limp needs OTHER to be a Rust strategy other than BASE")
    result = {"args": vars(a), "tables": {}}
    pooled = defaultdict(list)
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
               "per_hand": {"resampled": extra["resampled"], "diffs": diffs, "decks": extra["decks"],
                            "tags": tags, "other_tags": sb.get("limp_tags", [])}}
        result["tables"][table] = row
        pooled["values"] += extra["resampled"]
        pooled["units"] += units
        pooled["tags"] += tags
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

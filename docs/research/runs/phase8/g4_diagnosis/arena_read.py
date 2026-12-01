"""How the blueprint read the arena's hands (B0's sizes): python arena_read.py AGENT REC.jsonl

For each hand, the longest history B0 saw is replayed in the engine and read by the
blueprint (Strategy.reading): the share of raises read as all in (not all in), limps read
as opens, and the share of the blueprint's own decisions that were off its tree."""
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.getcwd())
import pokerscribe_engine as pe  # noqa: E402

from app.poker import hands  # noqa: E402

agent, rec = sys.argv[1:3]
strat = pe.Strategy(agent)
ABS_ALL_IN = 10000
longest, b0_seats = {}, defaultdict(set)
for line in open(rec):
    r = json.loads(line)
    b0_seats[r["hand"]].add(r["me"])
    if r["hand"] not in longest or len(r["history"]) >= len(longest[r["hand"]]["history"]):
        longest[r["hand"]] = r


def state_of(r, upto):
    used = set(r["board"])
    spare = [c for c in hands.DECK if c not in used]
    n = len(r["start"])
    hole = [spare[2 * i:2 * i + 2] for i in range(n)]
    board = list(r["board"]) + spare[2 * n:2 * n + 5 - len(r["board"])]
    s = pe.new_hand(r["start"], 50, 100, button=r["button"], hole=hole, board=board)
    for seat, street, action, amount in r["history"][:upto]:
        if action == "raise":
            s.apply("raise", amount)
        else:
            s.apply(action)
    return s


tags = Counter()
bp_dec = bp_off = 0
for h, r in longest.items():
    n = len(r["start"])
    bp = [i for i in range(n) if i not in b0_seats[h]]
    bp = bp[0] if len(bp) == 1 else None
    s = state_of(r, len(r["history"]))
    node, line = strat.reading(s)
    for m, (aseat, a) in zip(s.history(), line):
        if m["action"] == "raise":
            real_all_in = m["amount"] >= r["start"][m["seat"]]
            if isinstance(a, tuple) and a[1] >= ABS_ALL_IN and not real_all_in:
                tags["raise read as all in"] += 1
            else:
                tags["raise read as a menu raise"] += 1
        elif m["action"] == "call" and isinstance(a, tuple):
            tags["call read as a raise (a limp)"] += 1
    if bp is not None:
        for i, (seat, street, action, amount) in enumerate(r["history"]):
            if seat == bp:
                bp_dec += 1
                node, _ = strat.reading(state_of(r, i))
                bp_off += node is None
raises = tags["raise read as all in"] + tags["raise read as a menu raise"]
print(json.dumps({"hands": len(longest), "raises": raises,
                  "raise_read_as_all_in_share": round(tags["raise read as all in"] / max(1, raises), 4),
                  "limps_read_as_opens": tags["call read as a raise (a limp)"],
                  "blueprint_decisions_seen": bp_dec, "off_tree_share": round(bp_off / max(1, bp_dec), 4)}))

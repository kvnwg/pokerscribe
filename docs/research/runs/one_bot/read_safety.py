"""Reads the rows of safety.sh: python3 read_safety.py [again=DIR] FILE [FILE ...]        (ATTACKER-SLOT.jsonl)

again=DIR: the bot with both comes from there, played again on the same cards by safety_again.sh, and what that changed is told.

Arm 0 is the searcher alone: what the bot is for somebody it has no notes about. Arm 1 is the bot with both, its notes fooled, arm 2 the council alone with the same
notes. Every figure is what the attacker wins more a hand than from five plain files, in big blinds, by the forks. The error is over the sets of notes.
"""

import json
import math
import re
import sys
from collections import defaultdict

# Of 100 hands so many are open at most in a planned session (../council/planner/README.md: 7% to 8%), and 5 bb/100 are allowed.
OPEN, ALLOWED = 8, 5.0


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.nan


by, was = defaultdict(dict), defaultdict(dict)
paths = [x for x in sys.argv[1:] if not x.startswith("again=")]
again = next((x[6:] for x in sys.argv[1:] if x.startswith("again=")), None)
for path in paths:
    who, slot = re.search(r"(\w+)-(\d+)\.jsonl$", path).groups()
    rows = [json.loads(line) for line in open(path)]
    if again and who != "thinkers":
        new = {r["number"]: r["arms"][0] for r in map(json.loads, open(f"{again}/{who}-{slot}.jsonl"))}
        assert sorted(new) == sorted(r["number"] for r in rows), f"{path}: other table numbers"
        was[who][int(slot)] = [r["arms"][1] for r in rows]
        for r in rows:
            r["arms"][1] = new[r["number"]]
    by[who][int(slot)] = rows
# The council among five that think and have none. The error is over the sessions.
thinkers = [r for x in by.pop("thinkers", {}).values() for r in x]
if thinkers:
    n = sum(r["hands"] for r in thinkers)
    get = lambda key: sum(r["arms"][0][key] for r in thinkers)
    print(f"the council among five that think: {len(thinkers)} sessions, {n} hands, {sum(r['seconds'] for r in thinkers) / n:.1f} core s a hand, odd {get('odd')}")
    print(f"  {get('forks')} of its {get('decisions')} decisions would be others than the file's with some hand it could hold")
    m, e = mean([r["arms"][0]["ways"][2] / r["hands"] for r in thinkers])
    print(f"  what its own moves win there, if the file plays on: {m:+6.2f} ± {e:4.2f} bb/100")
for who, slots in sorted(by.items(), reverse=True):
    rows = [r for x in slots.values() for r in x]
    n = sum(r["hands"] for r in rows)
    print(f"{who}: {len(slots)} sets of notes, {n} hands, {sum(r['seconds'] for r in rows) / n:.1f} core s a hand, odd {sum(a['odd'] for r in rows for a in r['arms'])}")
    a_hand = lambda get: mean([sum(get(r["arms"]) for r in x) / sum(r["hands"] for r in x) / 100 for x in slots.values()])
    for name, get in [
        ("the searcher, with no notes", lambda a: a[0]["ways"][2]),
        ("the bot with both, open", lambda a: a[1]["ways"][2]),
        ("the council alone, open", lambda a: a[2]["ways"][2]),
        ("A STRIKE: both open, minus the searcher", lambda a: a[1]["ways"][2] - a[0]["ways"][2]),
        ("the same by the chips", lambda a: a[1]["chips"] - a[0]["chips"]),
        ("a strike at both, minus one at the council", lambda a: a[1]["ways"][2] - a[0]["ways"][2] - a[2]["ways"][2]),
    ]:
        m, e = a_hand(get)
        print(f"  {name:44} {m:+6.2f} ± {e:4.2f}")
    if who in was:
        n_of = {slot: sum(r["hands"] for r in x) for slot, x in slots.items()}
        apart = [sum(r["arms"][1]["ways"][2] - old["ways"][2] for r, old in zip(slots[k], was[who][k])) / n_of[k] / 100 for k in slots]
        old = [a for x in was[who].values() for a in x]
        same = sum(r["arms"][1]["chips"] == a["chips"] for k in slots for r, a in zip(slots[k], was[who][k]))
        print(f"  played again: {sum(a['odd'] for a in old)} of {sum(a['decisions'] for a in old)} decisions were odd before; the same chips in {same} of {len(old)} table numbers")
        print("  {:44} {:+6.3f} ± {:5.3f}".format("the bot with both, now minus before", *mean(apart)))
    m, e = a_hand(lambda a: a[1]["ways"][2] - a[0]["ways"][2])
    top = OPEN * (m + 1.645 * e)
    print(f"  over a planned session: {OPEN * m:+.1f} ± {OPEN * e:.1f} bb/100, upper 95% bound {top:+.1f}: {'below' if top < ALLOWED else 'NOT below'} {ALLOWED:g}")

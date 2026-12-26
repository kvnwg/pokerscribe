"""Reads the rows of safety.sh: python3 read_safety.py FILE [FILE ...]        (ATTACKER-SLOT.jsonl)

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


by = defaultdict(dict)
for path in sys.argv[1:]:
    who, slot = re.search(r"(\w+)-(\d+)\.jsonl$", path).groups()
    by[who][int(slot)] = [json.loads(line) for line in open(path)]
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
    m, e = a_hand(lambda a: a[1]["ways"][2] - a[0]["ways"][2])
    top = OPEN * (m + 1.645 * e)
    print(f"  over a planned session: {OPEN * m:+.1f} ± {OPEN * e:.1f} bb/100, upper 95% bound {top:+.1f}: {'below' if top < ALLOWED else 'NOT below'} {ALLOWED:g}")

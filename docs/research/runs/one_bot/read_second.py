"""Reads the rows of second.sh beside the first try's: python3 read_second.py [--ready] FIRST_DIR SECOND_DIR

FIRST_DIR holds KIND.jsonl (rows.sh: arm 0 the council, arm 1 the first bot with both), SECOND_DIR the files KIND-ARM-FROM.jsonl or .jsonl.gz. Every figure is on the
sessions that all have. --ready: only which sessions are there and that `odd` is 0; no figure.
"""

import glob
import gzip
import json
import math
import os
import re
import sys
from collections import defaultdict

ready = "--ready" in sys.argv
first, second = [x for x in sys.argv[1:] if x != "--ready"]
KINDS, ARMS = {"formula": 95, "amateur": 82, "learned": 100}, ["council", "full", "open", "d-open", "d2-open", "late", "d", "d2"]


def lines(path):
    with (gzip.open if path.endswith(".gz") else open)(path, "rt") as f:
        return [json.loads(x) for x in f]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


rows = {kind: defaultdict(dict) for kind in KINDS}
for path in glob.glob(os.path.join(second, "*.jsonl*")):
    found = re.fullmatch(r"(formula|amateur|learned)-(council|full|open|late|d|d2|d-open|d2-open)-(?:from-)?\d+\.jsonl(\.gz)?", os.path.basename(path))
    for r in lines(path) if found else []:
        kind, arm = found[1], found[2]
        old = rows[kind][arm].setdefault(r["number"], r["arms"][0])
        assert old["ways"] == r["arms"][0]["ways"], f"{path}: session {r['number']} twice, and not the same"
best = {}
for kind, n in KINDS.items():
    old = {r["number"]: r for r in lines(os.path.join(first, f"{kind}.jsonl"))}
    here = {arm: {k: old[k]["arms"][i] for k in range(n)} for i, arm in enumerate(ARMS[:2])}
    for arm in ARMS[:2]:
        same = [here[arm][k]["ways"] == x["ways"] and here[arm][k]["chips"] == x["chips"] for k, x in rows[kind][arm].items()]
        if same:
            print(f"{kind}: {arm} played again in {len(same)} sessions, the same to the last digit in {sum(same)}")
    for arm in ARMS[2:]:
        new = rows[kind][arm]
        if not new:
            continue
        odd, missing = sum(x["odd"] for x in new.values()), [k for k in range(n) if k not in new]
        print(f"{kind} {arm}: {len(new)} of {n} sessions, odd {odd}" + (f", missing {missing}" if missing else ""))
        if ready:
            continue
        both = sorted(new)
        assert odd == 0, "find out why first"
        for name, against in (("the council", "council"), ("the first bot", "full")):
            m, e = mean([(new[k]["ways"][2] - here[against][k]["ways"][2]) / 300 for k in both])
            print(f"  minus {name:14} {m:+6.2f} ± {e:4.2f}   x - 2.5 e {m - 2.5 * e:+6.2f}   x + 2.5 e {m + 2.5 * e:+6.2f}")
            if against == "council":
                best[arm, kind] = (m, e)
        m, e = mean([(new[k]["ways"][2] - new[k]["chips"]) / 300 for k in both])
        streets = [mean([(new[k]["streets"][s] - here["council"][k]["streets"][s]) / 300 for k in both]) for s in range(4)]
        print("  minus the council by street: " + ", ".join(f"{name} {x[0]:+.2f} ± {x[1]:.2f}" for name, x in zip(("before", "flop", "turn", "river"), streets)))
        print(f"  forks minus chips {m:+.2f} ± {e:.2f}; thinking {sum(x['thinking'] for x in new.values()) / 300 / len(new):.2f} core s a hand")
if not ready:
    for arm in ARMS[2:]:
        x = [best.get((arm, kind)) for kind in KINDS]
        if all(x):
            good = all(m > -1 and m - 2.5 * e > -2 for m, e in x)
            m, e = sum(v[0] for v in x) / 3, math.sqrt(sum(v[1] ** 2 for v in x)) / 3
            print(f"{arm}: {'MAY SIT THE EXAM' if good else 'does not pass'} (above -1 at each kind: {all(v[0] > -1 for v in x)}; x - 2.5 e above -2 at each: {all(v[0] - 2.5 * v[1] > -2 for v in x)}); mean of the three {m:+.2f} ± {e:.2f}")

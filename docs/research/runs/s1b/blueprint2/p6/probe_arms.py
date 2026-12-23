"""A diagnostic of the timing pilot, not part of the reading (PREREG.md, "Set from the pilot"):
plays compare.py's hands as a shard does and, at every decision where compare.py asks the base
arm (E), also asks the other arm (R) on the same state, recording how far the two arms' chances
differ. It shows whether hands where the arms never part come from arms that play alike or from
the keyed draw landing on the same action.

    python probe_arms.py OUT.jsonl R HANDS --base E --tables TABLE --seed SEED [compare.py args]

run from anywhere with the Python that has the bindings; one line of OUT a decision of the
base: the street, the players still in, the pot, the largest change in one action's
probability between the arms, whether their action lists match, and E's chances.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
out = open(sys.argv[1], "w")
os.chdir(ROOT)

import compare  # noqa: E402
import simulate as sim  # noqa: E402

argv = sys.argv[2:]
other = argv[0]
base = argv[argv.index("--base") + 1]
real = sim.strategy


class Proxy:
    def __init__(self, name):
        self.name = name
        self.inner = real(name)

    def probabilities(self, state):
        p = self.inner.probabilities(state)
        if self.name == base:
            q = real(other).probabilities(state)
            dp = {str(a): v for a, v in p}
            dq = {str(a): v for a, v in q}
            diff = max(abs(dp.get(k, 0.0) - dq.get(k, 0.0)) for k in set(dp) | set(dq))
            live = sum(1 for s in range(state.num_players) if not state.is_folded(s))
            out.write(json.dumps({"street": str(state.street), "live": live, "pot": state.pot,
                                  "diff": diff, "same_actions": set(dp) == set(dq),
                                  "e": [(str(a), round(v, 4)) for a, v in p]}) + "\n")
            out.flush()
        return p

    def __getattr__(self, k):
        return getattr(self.inner, k)


_proxies = {}


def wrapped(name):
    if name not in _proxies:
        _proxies[name] = Proxy(name)
    return _proxies[name]


sim.strategy = wrapped
sys.argv = ["compare.py"] + argv + ["--shared-cards"]
compare.main()

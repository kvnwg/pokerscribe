"""tools/compare.py with X's rounds recorded hand by hand, for the development round's first
rule (PREREG_FC.md, "The development round": the share of X's rounds that mix in the second
half of a stream). compare.py saves X's report only at each stream's end; this runs its main
unchanged and wraps the X object compare.py itself asks for (``sim.strategy`` of the base's
name) so that each ``observe_hand`` also writes the hand's rounds, and each ``report`` (a
stream's end) a marker, to FILE. The seats play the same object, unwrapped: nothing played
changes.

    python dev_compare.py --x-hands FILE REPO -- COMPARE_ARGS...

FILE gets one JSON line a hand, {"rounds": [[street, [lambda, ...]], ...], "detail": [...]}
("detail": the hand's round reports as X gave them, one an opponent and round: FC-T's "also
reported"), and {"end": true} at each stream's end, in compare.py's order (each rotation's
decks in order).
"""
from __future__ import annotations

import json
import os
import sys


class Recorder:
    """The X compare.py reads: every call goes to the real object."""

    def __init__(self, real, out):
        self._real = real
        self._out = out

    def __getattr__(self, name):
        return getattr(self._real, name)

    def observe_hand(self, *args, **kwargs):
        rep = self._real.observe_hand(*args, **kwargs)
        rounds = [[rd["street"], list(rd["lambda"])] for rd in rep["rounds"]]
        self._out.write(json.dumps({"rounds": rounds, "detail": rep["rounds"]}) + "\n")
        return rep

    def report(self, *args, **kwargs):
        rep = self._real.report(*args, **kwargs)
        self._out.write(json.dumps({"end": True}) + "\n")
        self._out.flush()
        return rep


class SimFor:
    """compare.py's ``sim``: the real module, but ``strategy`` of X's name wrapped."""

    def __init__(self, sim, out):
        self._sim = sim
        self._out = out

    def __getattr__(self, name):
        return getattr(self._sim, name)

    def strategy(self, name):
        real = self._sim.strategy(name)
        return Recorder(real, self._out) if self._sim.is_x(name) else real


def main() -> None:
    argv = sys.argv[1:]
    if len(argv) < 4 or argv[0] != "--x-hands" or argv[3] != "--":
        raise SystemExit(__doc__)
    path, repo, rest = argv[1], argv[2], argv[4:]
    sys.path.insert(0, os.path.join(repo, "tools"))
    import compare  # noqa: E402

    with open(path, "w") as out:
        compare.sim = SimFor(compare.sim, out)
        sys.argv = [os.path.join(repo, "tools", "compare.py")] + rest
        compare.main()


if __name__ == "__main__":
    main()

"""Refuses the search setting that must not launch.

The searcher judged on 13 Dec 2026 is faulty in pots of three or more: its multiway search
(``multi=average``) keys its regrets by exact hand, so the hand it plays gets about 3 updates, and
it lost 24.0 +- 7.4 bb/100 among copies of its own blueprint
(``docs/research/runs/s1b/multiway_fix/RESULTS.md``). ``docs/research/runs/s1b/launch/PLAN.md``
says no config with it may launch. The two repaired settings
(``docs/research/runs/s1b/searcher_check/PLAN.md``):

- S_off, ``multi=off``: no search in pots of three or more;
- S_fix, ``multi=average`` with ``mcache=32&mfocus=on&mkeys=bucket``.

The tools that can launch a searcher call ``refuse`` on the agents they are given
(``tools/s1b_launch``, ``tools/s1b_sc``, ``tools/s1b_r0s``, ``tools/s1b_b``, and
``tools/latency/condition.sh`` through the command below). A finished run may still be replayed;
each job says which ones it knows.

    python3 tools/multiway_guard.py ARG...    # exit 2, with the reason, if an ARG names it

Standard library only: the jobs run on the cloud machine's own Python.
"""
from __future__ import annotations

import re
import sys
from typing import Dict, Iterable, List

PLAN = "docs/research/runs/s1b/launch/PLAN.md"
LINE = 70       # the correction's line in PLAN (a test checks that it is there)
MESSAGE = (f"{PLAN}, line {LINE} (the correction of 22 Dec 2026): the multiway setting judged on "
           "13 Dec 2026 is faulty in pots of three or more and must not launch. Use a repaired one: "
           "multi=off (S_off), or multi=average with mcache=32&mfocus=on&mkeys=bucket (S_fix)")
SPEC = re.compile(r"search6:[^\s'\",]+")


def options(spec: str) -> Dict[str, str]:
    """A ``search6:`` name's options."""
    return dict(x.partition("=")[::2] for x in spec.partition("?")[2].split("&") if x)


def faulty(spec: str) -> bool:
    """Whether a searcher's name has a multiway search without the repair."""
    if not spec.startswith("search6:"):
        return False
    o = options(spec)
    return o.get("multi", "off") != "off" and (o.get("mfocus"), o.get("mkeys")) != ("on", "bucket")


def find(texts: Iterable[str]) -> List[str]:
    """The faulty searchers named anywhere in some texts (a command's arguments, agents)."""
    return [s for t in texts for s in SPEC.findall(str(t)) if faulty(s)]


def reason(texts: Iterable[str]) -> str:
    """Why a launch with these agents or arguments is refused; empty if it isn't."""
    bad = find(texts)
    return f"{MESSAGE}. Found: {bad[0]}" if bad else ""


if __name__ == "__main__":
    why = reason(sys.argv[1:])
    if why:
        print(f"refused: {why}", file=sys.stderr)
        sys.exit(2)

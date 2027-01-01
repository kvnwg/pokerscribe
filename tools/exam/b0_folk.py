"""B0, the project's old rule engine, at the tables of engine/crates/folk (weak players made of single real people)::

    python3 -m tools.exam.b0_folk --seed 1317844 --sessions 200 [--processes 4] [--gut]

The same seat, cards and people as ``folk play --seed`` gives any other agent. B0 is frozen and plays as in
``tools/exam/b0.py``. Sealed seeds are refused. ``--gut``: at the tables of engine/crates/gut instead, whose seed may be any.

Needs the engine's Python module (``python -m pip install ./engine/crates/py``) and ``treys``."""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing
from typing import List, Tuple

from tools.exam import b0  # also puts the repo and tools/ on the path

PIECE = 5  # sessions a process plays at a time


def piece(work: Tuple[int, int, int, int, bool]) -> Tuple[List[float], int, int]:
    """Some sessions: bb/100 in each, B0's decisions, and how many of them had to be corrected."""
    import b0_arena
    import pokerscribe_engine as pe

    seed, first, sessions, hands, gut = work
    player = b0_arena.B0Player()
    with b0.fast():
        won = pe.folk_play(seed, [player], sessions, first=first, hands=hands, gut=gut)[0]
    return won, player.instructions, sum(player.illegal.values())


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--sessions", type=int, default=200)
    p.add_argument("--first", type=int, default=0)
    p.add_argument("--hands", type=int, default=300)
    p.add_argument("--processes", type=int, default=4)
    p.add_argument("--rows", help="a file for every session's figure, one JSON line each, as `folk`'s example `seats` prints them")
    p.add_argument("--gut", action="store_true")
    a = p.parse_args()
    end = a.first + a.sessions
    todo = [(a.seed, i, min(PIECE, end - i), a.hands, a.gut) for i in range(a.first, end, PIECE)]
    with multiprocessing.get_context("spawn").Pool(a.processes) as pool:
        done = pool.map(piece, todo, chunksize=1)
    won = [x for d in done for x in d[0]]
    if a.rows:
        with open(a.rows, "w", encoding="utf-8") as f:
            f.writelines(json.dumps({"session": a.first + i, "bb_per_100": [x]}) + "\n" for i, x in enumerate(won))
    mean = sum(won) / len(won)
    error = math.sqrt(sum((x - mean) ** 2 for x in won) / max(len(won) - 1, 1) / len(won))
    print(json.dumps({"agent": "b0", "seed": a.seed, "sessions": len(won), "hands": a.hands, "bb_per_100": mean, "error": error,
                      "decisions": sum(d[1] for d in done), "corrected": sum(d[2] for d in done)}))


if __name__ == "__main__":
    main()

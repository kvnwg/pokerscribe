"""B0, the project's old rule engine, at the exam's three kinds of weak tables::

    python3 -m tools.exam.b0 --config exam.json DIR [--processes 4]

B0 still beats our files at some bot tables, so nobody may say that a version "beats weak players" without
B0's score beside it. This plays it: the exam's own seeds, tables and cards, B0 in the seat where the version
sat, the session of 300 hands as the unit. It needs the exam's config only, no strategy file, so it runs on a free
container before, during or after the exam. It writes ``exam-b0-GROUP-TEST-KIND.json`` into DIR, the folder with
the exam's own results, and prints the page with the comparison on it. It decides nothing. After a stop, the
same command goes on.

**B0 is frozen** (``docs/research/baseline_tuning.json``) and plays here as in ``tools/b0_arena.py``, its settings
untouched. Only its card simulation is computed in Rust instead of Python (``engine/crates/exam/src/b0.rs``):
the same random numbers in the same order, so the same answers to the last digit and the same moves.

Needs the engine's Python module (``python -m pip install ./engine/crates/py``) and ``treys``."""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import subprocess
import sys
import time
from functools import lru_cache
from typing import Dict, List, Optional, Sequence

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [p for p in (ROOT, os.path.join(ROOT, "tools")) if p not in sys.path]

from tools.exam import read as R  # noqa: E402

PIECE = 25      # sessions a process plays before it writes them down


# --- B0's card simulation, in Rust ----------------------------------------------------------------------

def fast_equity():
    """``app.poker.equity._equity_cached``, with the counting done in Rust."""
    import pokerscribe_engine as pe
    from app.poker import equity as E
    from app.poker.hands import DECK

    number = {c: pe.card_index(c) for c in DECK}
    packed: Dict[int, tuple] = {}

    def pack(hands: tuple) -> bytes:
        got = packed.get(id(hands))
        if got is None or got[0] is not hands:      # it is kept with its number, so the number stays its own
            if len(packed) > 4096:
                packed.clear()
            got = packed[id(hands)] = (hands, bytes(number[c] for two in hands for c in two))
        return got[1]

    @lru_cache(maxsize=4096)
    def equity(hero, board, opponents, villain_range, budget_s, max_iterations):
        if len(hero) != 2 or len(set(hero) | set(board)) != len(hero) + len(board):
            raise ValueError("Hero cards and board must be distinct known cards.")
        if not 1 <= opponents <= 9:
            raise ValueError("Opponents must be between 1 and 9.")
        dead = set(hero) | set(board)
        hero_n, board_n = bytes(number[c] for c in hero), bytes(number[c] for c in board)
        hands = None
        if villain_range is not None:
            hands = pe.b0_range(pack(villain_range), hero_n + board_n)
            if not hands:
                raise ValueError("Every hand in the range conflicts with the known cards.")
        seed = E._seed(hero, board, opponents, len(hands or b"") // 2, budget_s)
        total, squares, n, exact = pe.b0_equity(hero_n, board_n, opponents, hands, bytes(number[c] for c in DECK if c not in dead),
                                                seed, max_iterations)
        mean = total / n
        if exact:
            return E.EquityResult(round(mean, 4), 0.0, n, exact=True)
        var = max(0.0, squares / n - mean * mean)
        return E.EquityResult(round(mean, 4), round(math.sqrt(var / n), 4), n)

    return equity


@contextlib.contextmanager
def fast():
    """B0 with its card simulation in Rust, for as long as this lasts."""
    from app.poker import equity as E
    slow, E._equity_cached = E._equity_cached, fast_equity()
    try:
        yield
    finally:
        E._equity_cached = slow


# --- at the exam's tables --------------------------------------------------------------------------------

def shard(work: tuple) -> dict:
    """Some sessions of one table, played by B0 in one process."""
    table, seed, stream, first, sessions, hands, slow = work
    import b0_arena
    import pokerscribe_engine as pe

    b0, t0 = b0_arena.B0Player(), time.process_time()
    with contextlib.nullcontext() if slow else fast():
        line = json.loads(pe.exam_play(table, seed, [b0], sessions, stream=stream, first=first, hands=hands, keep=sessions))
    return {"first": first, "bb": line["kept"][0], "illegal": line["illegal"][0], "seconds": time.process_time() - t0,
            "decisions": b0.instructions, "corrected": sum(b0.illegal.values())}


def tables(cfg: dict) -> List[dict]:
    """The weak tables where a version sits, as the job plays them."""
    from tools.exam import job as J
    sat = {R.row_config(cfg, n)["group"] for n in cfg["rows"] if R.row_config(cfg, n)["version"]}
    return [x for x in J.plays(cfg) if x["part"] == "weak" and x["group"] in sat]


def play(cfg: dict, folder: str, sessions: int, processes: int) -> None:
    """Every table; the finished pieces are kept in ``folder/b0-pieces``, so it goes on after a stop."""
    cfg = R.sits(cfg, R.load(folder))[0]
    pieces = os.path.join(folder, "b0-pieces")
    os.makedirs(pieces, exist_ok=True)
    todo, parts = [], {}
    for x in tables(cfg):
        seed = cfg["seeds"]["test"][x["test"] - 1]
        name = R.b0_name(x["group"], x["test"], x["table"])
        parts[name] = (x, seed, [])
        for first in range(0, sessions, PIECE):
            n = min(PIECE, sessions - first)
            path = os.path.join(pieces, f"{name[:-5]}-{seed}-{x['stream']}-{first}-{n}.json")
            parts[name][2].append(path)
            if not os.path.exists(path):
                todo.append((path, (x["table"], seed, x["stream"], first, n, 300, False)))
    # One piece of every table after another, so that a look before the end sees all of them.
    todo.sort(key=lambda t: t[1][3])
    going: List[tuple] = []
    while todo or going:
        while todo and len(going) < processes:
            path, work = todo.pop(0)
            going.append((path, subprocess.Popen([sys.executable, "-m", "tools.exam.b0", "piece", path, json.dumps(work)], cwd=ROOT)))
        for item in list(going):
            if item[1].poll() is not None:
                going.remove(item)
                if item[1].returncode:
                    for _, p in going:
                        p.wait()
                    raise SystemExit(f"{item[0]}: exit {item[1].returncode}")
        time.sleep(0.05)
    for name, (x, seed, paths) in parts.items():
        got = []
        for p in paths:
            with open(p, encoding="utf-8") as f:
                got.append(json.load(f))
        line = {"table": x["table"], "seed": seed, "stream": x["stream"], "hands": 300, "bb": [b for g in got for b in g["bb"]],
                **{k: sum(g[k] for g in got) for k in ("illegal", "decisions", "corrected", "seconds")}}
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            json.dump(line, f)


def main(argv: Optional[Sequence[str]] = None) -> int:
    a = sys.argv[1:] if argv is None else list(argv)
    if a[:1] == ["piece"]:
        got, tmp = shard(tuple(json.loads(a[2]))), a[1] + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(got, f)
        os.replace(tmp, a[1])
        return 0
    p = argparse.ArgumentParser(prog="python -m tools.exam.b0")
    p.add_argument("--config", required=True)
    p.add_argument("--processes", type=int, default=os.cpu_count() or 1)
    p.add_argument("dir")
    o = p.parse_args(a)
    with open(o.config, encoding="utf-8") as f:
        cfg = json.load(f)
    folder = os.path.abspath(os.path.expanduser(o.dir))
    play(cfg, folder, cfg["b0"]["sessions"], o.processes)
    print(R.page(R.reading(cfg, R.load(folder))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

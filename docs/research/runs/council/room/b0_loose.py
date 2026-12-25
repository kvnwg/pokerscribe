"""B0, the old rule engine, at the very loose table of PLAN.md: the same players and cards as the other arms there.

    python3 docs/research/runs/council/room/b0_loose.py OUT.csv SESSIONS [PROCESSES]      plays; goes on after a stop
    python3 docs/research/runs/council/room/b0_loose.py OUT.csv read ROWS.csv [ROWS.csv ...]      beside the plain file's chips

Needs ``python -m pip install ./engine/crates/py`` and ``treys``. B0 is frozen and plays as in ``tools/exam/b0.py``. It decides nothing.
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from statistics import mean, stdev

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
TABLES, CARDS, PIECE = 1_316_654, 1_317_734, 4


def piece(first):
    from tools.exam.b0 import shard
    return first, shard(("loose", TABLES, CARDS, first, PIECE, 300, False))


def play(out, sessions, processes):
    done = {int(r["session"]) for r in csv.DictReader(open(out, newline=""))} if os.path.exists(out) else set()
    if not done:
        with open(out, "w") as f:
            f.write("session,b0,illegal,seconds\n")
    todo = [s for s in range(0, sessions, PIECE) if s not in done]
    with ProcessPoolExecutor(processes) as pool:
        for x in as_completed([pool.submit(piece, s) for s in todo]):
            first, got = x.result()
            with open(out, "a") as f:
                f.writelines(f"{first + i},{bb},{got['illegal']},{got['seconds'] / PIECE:.1f}\n" for i, bb in enumerate(got["bb"]))
            print(first, got["illegal"], round(got["seconds"]), flush=True)


def read(out, paths):
    b0 = {int(r["session"]): float(r["b0"]) for r in csv.DictReader(open(out, newline=""))}
    arms = {}
    for path in paths:
        for r in csv.DictReader(open(path, newline="")):
            assert (int(r["tables"]), int(r["seed"])) == (TABLES, CARDS), path
            arms.setdefault(r["arm"], {})[int(r["session"])] = float(r["played"]) * 100 / float(r["hands"])

    def show(name, x):
        print(f"{name:70} {mean(x):+8.2f} ± {stdev(x) / len(x) ** 0.5:5.2f}   {len(x)} sessions")
    show("B0, chips", list(b0.values()))
    for arm, x in arms.items():
        both = sorted(b0.keys() & x.keys())
        show(f"B0 less {arm}, chips, the same cards", [b0[s] - x[s] for s in both])


if __name__ == "__main__":
    if sys.argv[2] == "read":
        read(sys.argv[1], sys.argv[3:])
    else:
        play(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4)

"""The Python bindings' blueprint read and memory-mapped (`blueprint:<file>` and
`blueprint:<file>?map=1`, IDEAS.md A4): self-play hands from a seed, every seat asked by both,
each answer compared to the last bit (float.hex), the action drawn from the read one's answer.

    python3 strategy_check.py --strategy FILE [--tables DIR] [--hands N] [--seed S]

Prints one JSON line: decisions compared, how many differed (0 is the pass), the time each
took to open, and a hash of every answer (the same on any run with the same seed and file).
A heads-up file plays at its stack (200bb: 20,000 chips) on two seats, a table file on its
seats; blinds 50 and 100.
"""

import argparse
import hashlib
import json
import random
import time

import pokerscribe_engine as pe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strategy", required=True)
    ap.add_argument("--tables")
    ap.add_argument("--hands", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--players", type=int, default=2)
    ap.add_argument("--stack-bb", type=int, default=200)
    a = ap.parse_args()
    name = "blueprint:" + a.strategy + (f"?tables={a.tables}" if a.tables else "")
    join = "&" if a.tables else "?"
    t0 = time.time()
    read = pe.Strategy(name)
    t1 = time.time()
    mapped = pe.Strategy(name + join + "map=1")
    t2 = time.time()
    rng = random.Random(a.seed)
    digest = hashlib.sha256()
    decisions = differ = 0
    for hand in range(a.hands):
        state = pe.State([a.stack_bb * 100] * a.players, 50, 100, 0, hand % a.players,
                         seed=a.seed * 1_000_003 + hand)
        while not state.is_terminal and state.current_player is not None:
            x = read.probabilities(state)
            y = mapped.probabilities(state)
            fx = [(str(act), p.hex()) for act, p in x]
            fy = [(str(act), p.hex()) for act, p in y]
            decisions += 1
            differ += fx != fy
            digest.update(json.dumps(fx).encode())
            u, acc, pick = rng.random(), 0.0, x[-1][0]
            for act, p in x:
                acc += p
                if u < acc:
                    pick = act
                    break
            if isinstance(pick, tuple):
                state.apply(pick[0], pick[1])
            else:
                state.apply(pick)
    print(json.dumps({"strategy": a.strategy, "hands": a.hands, "seed": a.seed,
                      "decisions": decisions, "differ": differ,
                      "open_read_seconds": round(t1 - t0, 2),
                      "open_mapped_seconds": round(t2 - t1, 2),
                      "answers_sha256": digest.hexdigest()}))


if __name__ == "__main__":
    main()

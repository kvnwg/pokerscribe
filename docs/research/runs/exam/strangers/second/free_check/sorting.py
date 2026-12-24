"""How differently two sets of card tables sort the hands (PLAN.md, "The cards")::

    python3 sorting.py TABLES_A TABLES_B

Take two hands that A puts into one group. How often does B put them into one group too? 100% means
the same sorting, 0.5% is what 200 groups of equal size give by pure chance. Every hand that differs by more than the
names of the suits counts once. Both tables number the hands in the same way, so no cards are needed."""
import json
import os
import sys

import numpy as np


def groups(path: str) -> np.ndarray:
    """A table's group of every hand (engine/crates/abstraction/README.md, "The file")."""
    with open(path, "rb") as f:
        start = f.read(16)
        assert start[:8] == b"PSABSTR\n"
        n = int.from_bytes(start[12:16], "little")
        header = json.loads(f.read(n))
        assert header["bytes_per_bucket"] == 1
        return np.frombuffer(f.read(header["hands"]), dtype=np.uint8)


def together(a: np.ndarray, b: np.ndarray) -> float:
    both = np.bincount(a.astype(np.int64) * 256 + b, minlength=65536).astype(float).reshape(256, 256)
    of_a = both.sum(axis=1)
    return float((both * (both - 1)).sum() / (of_a * (of_a - 1)).sum())


if __name__ == "__main__":
    for street in ("flop", "turn", "river"):
        paths = [os.path.join(d, street + ".abs") for d in sys.argv[1:3]]
        if all(map(os.path.exists, paths)):
            a, b = map(groups, paths)
            print(f"{street}: {100 * together(a, b):.1f}% one way, {100 * together(b, a):.1f}% the other, "
                  f"{len(a):,} hands")

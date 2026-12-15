"""A diagnostic beside the table report (PREREG.md, "Set from the pilot"): for each start, how
many members' tables at every member (E) equal their representative's (R, expanded: Rx) bit for
bit, and the quantiles of the largest |E - R| over a member's values for the others.

    python equal_members.py DIR

DIR holds E.leaf, E.pfleaf, Rx.leaf and Rx.pfleaf (run_p6.py's --files). Needs numpy.
"""
import json
import struct
import sys

import numpy as np


def load(path):
    with open(path, "rb") as f:
        f.read(8)
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
    values = np.memmap(path, dtype="<f4", mode="r", offset=16 + n)
    return header, values.reshape(len(header["nodes"]), -1)


def main():
    files = sys.argv[1]
    for ext, start in (("leaf", "turn"), ("pfleaf", "flop")):
        he, e = load(f"{files}/E.{ext}")
        hr, r = load(f"{files}/Rx.{ext}")
        assert he["nodes"] == hr["nodes"] and e.shape == r.shape
        nodes, reps = he["nodes"], hr["groups"]["representatives"]
        is_rep = np.array([n == rp for n, rp in zip(nodes, reps)])
        equal = np.array([np.array_equal(e[i].view("<u4"), r[i].view("<u4")) for i in range(len(nodes))])
        assert equal[is_rep].all(), "a representative's table differs from E's"
        largest = np.abs(e.astype(np.float64) - r.astype(np.float64)).max(axis=1)
        q = np.quantile(largest[~is_rep & ~equal], [0.25, 0.5, 0.75, 0.9, 1.0])
        print(f"{start} starts {len(nodes)}: representatives {int(is_rep.sum())}, other members "
              f"{int((~is_rep).sum())}, of which equal to their representative bit for bit "
              f"{int((equal & ~is_rep).sum())}; the rest, largest |E - R| a member, quantiles "
              f"25/50/75/90/100%: {' '.join(f'{x:.4f}' for x in q)} pot shares")


if __name__ == "__main__":
    main()

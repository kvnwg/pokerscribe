"""Checks S1a's lab files (lab.sh): for the index run and the dense run, the export from the
checkpoint alone (`blueprint export`, as off the machine) is the trainer's own file: the same
probabilities, and the same header but for the training seconds. The runs are on 4 threads,
so the index and dense runs are not the same run and their files are not compared here;
`engine/crates/blueprint/tests/dense.rs` compares them exactly on one thread.

    python docs/research/runs/phase8b/s1a/compare_files.py WORK N
"""
import json
import struct
import sys

import numpy as np


def load(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"PSBLUEP\n"
    h = struct.unpack("<I", data[12:16])[0]
    header = json.loads(data[16:16 + h])
    probs = np.frombuffer(data[16 + h:-8], dtype="<u2")
    return header, probs


w, n = sys.argv[1], int(sys.argv[2])
out = {"compare": "files"}
for kind in ("index", "dense"):
    th, tp = load(f"{w}/{kind}/strategy-{n}.bps")
    eh, ep = load(f"{w}/{kind}/exported.bps")
    th2, eh2 = dict(th), dict(eh)
    th2["train_seconds"] = eh2["train_seconds"] = 0
    out[f"{kind}_export_is_trainers"] = bool(np.array_equal(tp, ep)) and th2 == eh2
    out[f"{kind}_snapshots"] = th.get("snapshots")
    out[f"{kind}_visited"] = th["visited"]
print(json.dumps(out))

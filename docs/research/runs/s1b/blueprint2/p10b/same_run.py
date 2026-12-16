"""Part 10b's checkpoint-recovery check (`PREREG.md`, section 4): is a lab run stopped and
resumed the run trained in one session?

    python3 same_run.py ONE_DIR STOPPED_DIR N

Compares the two run directories' `checkpoint.ckpt` byte for byte, their `groups.json` byte
for byte, and their strategy files at N iterations (`strategy-N.bps`): the probabilities, byte
for byte, and the headers field by field, where only `train_seconds` (the seconds the
sessions took, which no two runs share) may differ. Prints one JSON line: each comparison,
the files' sha256 and sizes, and `"same": true` when every comparison holds. Exits 1 when
one does not.

The strategy file (engine/crates/blueprint/src/file.rs, `write_to`): "PSBLUEP\\n", the format
(u32), the header's length (u32), the header (JSON), the probabilities (u16 each), the
xxh64 checksum of everything before it (u64). Only the standard library.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys

MAGIC = b"PSBLUEP\n"
# The one header field two runs of one spec may differ in: wall-clock seconds.
MAY_DIFFER = {"train_seconds"}


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def same_bytes(a: str, b: str) -> bool:
    if os.path.getsize(a) != os.path.getsize(b):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            x, y = fa.read(1 << 20), fb.read(1 << 20)
            if x != y:
                return False
            if not x:
                return True


def split(path: str) -> tuple[int, dict, int, int]:
    """The format, the header, and where the probabilities start and end (bytes)."""
    with open(path, "rb") as f:
        start = f.read(16)
        if start[:8] != MAGIC:
            raise SystemExit(f"{path}: not a strategy file")
        fmt, n = struct.unpack("<II", start[8:16])
        header = json.loads(f.read(n))
    return fmt, header, 16 + n, os.path.getsize(path) - 8


def same_probs(a: str, b: str, ra: tuple[int, int], rb: tuple[int, int]) -> bool:
    if ra[1] - ra[0] != rb[1] - rb[0]:
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        fa.seek(ra[0])
        fb.seek(rb[0])
        left = ra[1] - ra[0]
        while left:
            k = min(left, 1 << 20)
            if fa.read(k) != fb.read(k):
                return False
            left -= k
    return True


def main(one: str, stopped: str, n: str) -> int:
    out: dict = {"one": one, "stopped": stopped, "iterations": int(n)}
    ok = True
    for name in ("checkpoint.ckpt", "groups.json"):
        a, b = os.path.join(one, name), os.path.join(stopped, name)
        if not (os.path.exists(a) and os.path.exists(b)):
            out[name] = {"present": [os.path.exists(a), os.path.exists(b)]}
            ok = ok and not os.path.exists(a) and not os.path.exists(b)
            continue
        same = same_bytes(a, b)
        out[name] = {"same_bytes": same, "sha256": sha(a), "bytes": os.path.getsize(a)}
        ok = ok and same
    a = os.path.join(one, f"strategy-{n}.bps")
    b = os.path.join(stopped, f"strategy-{n}.bps")
    fa, ha, *ra = split(a)
    fb, hb, *rb = split(b)
    differ = sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k))
    probs = same_probs(a, b, tuple(ra), tuple(rb))
    header_ok = fa == fb and set(differ) <= MAY_DIFFER
    out["strategy"] = {
        "same_probabilities": probs,
        "format": [fa, fb],
        "header_fields_differing": differ,
        "train_seconds": [ha.get("train_seconds"), hb.get("train_seconds")],
        "probability_bytes": ra[1] - ra[0],
        "sha256": [sha(a), sha(b)],
    }
    ok = ok and probs and header_ok
    out["same"] = ok
    print(json.dumps(out))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))

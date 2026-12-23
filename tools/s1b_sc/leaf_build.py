"""The searcher check, run 1 of 2 (``docs/research/runs/s1b/searcher_check/PLAN.md``, "Two runs"):
the base file's leaf tables, as one tools/cloud job::

    python3 -m tools.s1b_sc.leaf_build --config F --checkpoint-dir D [--resume]

It is tools/s1b_r0s/job.py, the job that built R+'s tables, unchanged, and one step after it: a look
at the values of the kept table, written to ``s1b-r0s-values.json`` for the check between the two
runs (searcher_check/prepare.py ``table``). The job's records say that a table is whole; this says
that its numbers mean what they should. Whatever it finds, the job ends as the build did, so the
table is always uploaded.

**The look.** Buckets are numbered by strength, weakest first (engine/crates/abstraction/README.md),
and a table holds the share of the pot of the player out of position, by that player's bucket and
then the other's. So at any turn start the share must go up with the first and down with the second.
``values`` takes every 46th turn start (1,000), both players on the blueprint (lane 0), and gives
the correlation between the share and the first bucket minus the second. Seats swapped, rows and
columns swapped, values out of place or all alike put it at or below 0. It can't see a table given
to a neighbouring turn start: that the starts are the right ones, in order, is the header's check.
Standard library only."""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import struct
import sys
from array import array
from operator import mul

from tools.s1b_b.job import write_json
from tools.s1b_r0s import job as R0

VALUES = R0.PREFIX + "values.json"
EVERY = 46
MAGIC = b"PSLEAF1\n"


def values(path: str, every: int = EVERY) -> dict:
    """The look at a leaf table file (engine/crates/search/src/leaf.rs, "A file holds")."""
    with open(path, "rb") as f:
        if f.read(8) != MAGIC:
            raise ValueError("not a leaf table file")
        n = struct.unpack("<Q", f.read(8))[0]
        h = json.loads(f.read(n))
        starts, b = len(h["nodes"]), h["buckets"]
        cells = b * b
        if os.path.getsize(path) != 16 + n + 4 * starts * h["lanes"] * cells:
            raise ValueError("its size is not its header's")
        spread = 2 * b * sum(i * i for i in range(b)) - 2 * sum(range(b)) ** 2   # of i - j
        got, total, most = [], 0.0, 0.0
        for k in range(0, starts, every):
            f.seek(16 + n + 4 * k * h["lanes"] * cells)
            y = array("f")
            y.frombytes(f.read(4 * cells))
            if sys.byteorder == "big":
                y.byteswap()
            s, sq = sum(y), sum(map(mul, y, y))
            if not math.isfinite(sq):
                raise ValueError(f"turn start {k}: a value that isn't a number")
            cov = sum(i * sum(y[i * b:(i + 1) * b]) for i in range(b)) \
                - sum(j * sum(y[j::b]) for j in range(b))
            var = sq - s * s / cells
            got.append(cov / math.sqrt(spread * var) if var > 1e-9 * cells else 0.0)
            total += s / cells
            most = max(most, -min(y), max(y))
    order = sorted(got)
    return {"turn_starts": len(got), "median": order[len(got) // 2],
            "lowest_1_percent": order[len(got) // 100], "lowest": order[0],
            "share_above_0": sum(c > 0 for c in got) / len(got),
            "mean_share": total / len(got), "largest_value": most}


class Job(R0.Job):
    def run(self) -> int:
        rc = super().run()
        if rc == 0:
            try:
                rec = values(self.path(R0.KEPT + self.cfg["mark3"]["file"] + ".leaf"))
            except (OSError, ValueError, KeyError) as e:
                rec = {"error": f"{type(e).__name__}: {e}"}
            write_json(self.dir, VALUES, rec)
            self.say(event="step", step="leaf-values", state="done", **rec)
        return rc


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_sc.leaf_build",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--engine", help="the search binary (default: PSCLOUD_ENGINE_BIN)")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, engine=R0.engine_binary(a.engine),
              config_text=text)
    signal.signal(signal.SIGTERM, job.on_signal)
    return job.run()


if __name__ == "__main__":
    sys.exit(main())

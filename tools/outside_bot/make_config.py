"""Writes the config of the full-size match against the outside bot
(``docs/research/runs/outside_bot/full_size/PLAN.md``), so that no number is typed twice::

    python3 -m tools.outside_bot.make_config [OUT]     # default: the run's outside.json

The committed file is the plan. The launch's own (``launch``, written beside the settings by
``full_size/prepare.py``) adds the checksums of the engine and of this package as they are then."""
from __future__ import annotations

import json
import os
import sys

from tools.council.make_config import CARDS, FILES, R4, VM
from tools.outside_bot import job as J
from tools.s1b_b.job import sha256_of, tree_digest

RUN = os.path.join(J.ROOT, "docs", "research", "runs", "outside_bot", "full_size")
OUT = os.path.join(RUN, "outside.json")
# Mark 3's 1,024M file, as the faster trainer's run pins it (docs/research/runs/s1b/blueprint2/).
R_PLUS = {"file": "strategy-1024000000.bps", "bytes": 5881958696,
          "sha256": "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"}


def make() -> dict:
    return {
        "format": J.FORMAT,
        "about": "Our full-size files against the outside bot (docs/research/runs/outside_bot/full_size/PLAN.md). "
                 "Written by tools/outside_bot/make_config.py; never changed once launched.",
        "engine": {"path": VM + "/src/engine", "digest": None},     # filled in by launch()
        "python": None,
        "cards": {"dir": FILES + "/k200", "files": CARDS},
        "cargo": {"path": VM + "/rust/cargo/bin/cargo",
                  "env": {"CARGO_HOME": VM + "/rust/cargo", "RUSTUP_HOME": VM + "/rust/rustup"}},
        # In the order played: all of R4's matches first.
        "files": {"r4": {**R4, "label": "R4 (4,096M)"}, "r-plus": {**R_PLUS, "label": "R+ (1,024M)"}},
        "read": "never-all-in+near-all-in",
        # Both files on the same deals. The second test is fresh deals.
        "tests": [{"ours-alone": 1316913, "theirs-alone": 1316914}, {"ours-alone": 1316915, "theirs-alone": 1316916}],
        "deals": 1000000, "part_deals": 25000, "part_limit_seconds": 3600,
        # [the outside bot's servers side by side, threads for each]
        "arrangements": [[1, 64], [4, 16], [8, 8], [16, 4], [16, 6], [16, 8]],
        "speed": {"seed": 1316917, "deals": 19200},
        # For the forecast only; the cap itself is tools/cloud's BUDGET_USD.
        "money": {"cap": 5.0, "price_per_hour": 1.52, "before_the_job": 0.20},
    }


def launch() -> dict:
    """The plan with this checkout's checksums."""
    cfg = make()
    cfg["engine"]["digest"] = tree_digest(os.path.join(J.ROOT, "engine"))["digest"]
    cfg["python"] = {p: sha256_of(os.path.join(J.ROOT, p)) for p in J.PYTHON_FILES}
    return cfg


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    cfg = make()
    J.check_config(cfg)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
        f.write("\n")
    n = 2 * len(cfg["files"]) * len(cfg["tests"])
    print(f"{out}: {n} matches of {cfg['deals']:,} deals, {n * cfg['deals'] // cfg['part_deals']} parts")
    return 0


if __name__ == "__main__":
    sys.exit(main())

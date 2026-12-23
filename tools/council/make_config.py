"""Writes the config of the council at full size (``docs/research/runs/council_full_size/PLAN.md``),
so that no number is typed twice::

    python3 -m tools.council.make_config [OUT]     # default: the run's council.json

The sha256s are this checkout's: run it last, with nothing uncommitted under ``engine/``."""
from __future__ import annotations

import json
import os
import sys
from typing import Optional

from tools.council import job as J
from tools.s1b_b.job import sha256_of, tree_digest

RUN = os.path.join(J.ROOT, "docs", "research", "runs", "council_full_size")
OUT = os.path.join(RUN, "council.json")
VM = "/opt/pscloud"
FILES = VM + "/bundle/files"
PROGRAMS = ("vec/spec-k10.json", "vec/vec_lab.rs", "x24/Cargo.lock", "x24/Cargo.toml",
            "x24/src/main.rs", *(f"pops/{x}.bin" for x in (
                "big-even", "big-odd", "small-even", "small-odd", "doubles-big-even2",
                "doubles-big-odd2", "doubles-small-odd2")))
# Mark 3's own card tables and its 4,096M file, as Mark 3's fresh-deals run pinned them
# (docs/research/runs/s1b/blueprint2/m4r/m4r.json).
CARDS = {"flop.abs": "668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc",
         "turn.abs": "5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e",
         "river.abs": "2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325"}
R4 = {"file": "strategy-4096000000.bps", "bytes": 5881958700,
      "sha256": "6941478ef58a3e9b5c624afaf9f0d3ad5a217e98c2eca12b8a8d5e1542aaecf8"}
# Route L's 4,096M file: its size from experiments.md, its sha256 from its run's stage record.
L4096 = {"file": "route-l-4096000000.bps", "bytes": 14664264888, "sha256": None,
         "record": "s1b-bp2-stage-s4096.json"}
# The first seeds of the two halves. Eight blocks each. A table of players who change is never on
# the seeds of the same players' own table: its first 150 hands would be the same hands.
SEEDS = {"p": [1316951, 1316959], "q": [1316967, 1316975]}


def table(name: str, council: str, seconds: int, seeds: str, group: str = "weak", *,
          table: Optional[str] = None, session: int = 300, both: bool = True, priced: bool = True,
          **more) -> dict:
    """``council``: the kinds of model in it (G invented, T learned, D doubles, R hand-written)."""
    return {"group": group, "table": table or name, "council": council,
            "plain": council + "uo" if both else None, "seconds": seconds, "session": session,
            "seeds": seeds, "priced": priced, **more}


def tables() -> dict:
    """In the order they are played. ``seconds``: of play, a half."""
    small, big = {"doubles-file": "doubles-small-odd2.bin"}, {"doubles-file": "doubles-big-odd2.bin"}
    t = {
        "doubles-small": table("doubles", "GTR", 240, "p", **small),
        "doubles-big": table("doubles", "GTR", 240, "q", **big),
        "real-average": table("real-average", "GTD", 120, "q"),
        "stations": table("stations", "TDR", 100, "p"),
        "real-five": table("real-five", "GTD", 60, "q"),
        "recs": table("recs", "GTD", 90, "p"),
        "recmix": table("recmix", "GTD", 60, "p"),
        "mixed": table("mixed", "TDR", 60, "q"),
        "nits": table("nits", "TDR", 45, "p"),
        "types-small": table("types", "GDR", 90, "p", bots="small-odd.bin"),
        "types-big": table("types", "GDR", 90, "q", bots="big-odd.bin"),
        "sensible-tag": table("sensible-tag", "GTDR", 60, "q", priced=False),
        "copies": table("file", "GTDR", 45, "q"),
    }
    for opp in ("stranger", "route-l", "likeliest"):
        t[f"{opp}-300"] = table("file", "GTDR", 150, "p", "strong", opp=opp, priced=False)
        # Without memory a session's length means nothing, so only the council plays these. A
        # thread needs about two minutes for a whole session (the dry run's container),
        # and the clock cuts a longer one short.
        t[f"{opp}-3000"] = table("file", "GTDR", 180, "p", "strong", opp=opp, priced=False,
                                 session=3000, both=False)
    for name, kinds, more in (("doubles-small", "GTR", small), ("doubles-big", "GTR", big),
                              ("real-average", "GTD", {}), ("stations", "TDR", {})):
        t[f"change-{name}"] = table(t[name]["table"], kinds, 60, "q" if t[name]["seeds"] == "p" else "p",
                                    "change", bait=150, **more)
    return t


def make() -> dict:
    prog = os.path.join(J.ROOT, J.AUDIT)
    return {
        "format": J.FORMAT,
        "about": "The council at full size (docs/research/runs/council_full_size/PLAN.md). Written by "
                 "tools/council/make_config.py; never changed once launched.",
        "engine": {"path": VM + "/src/engine", "digest": tree_digest(os.path.join(J.ROOT, "engine"))["digest"]},
        "python": {p: sha256_of(os.path.join(J.ROOT, p)) for p in J.PYTHON_FILES},
        "programs": {"dir": FILES, "files": {p: sha256_of(os.path.join(prog, p)) for p in PROGRAMS}},
        "cards": {"dir": FILES + "/k200", "files": CARDS},
        "files": {"base": R4, "route_l": L4096},
        "cargo": {"path": VM + "/rust/cargo/bin/cargo",
                  "env": {"CARGO_HOME": VM + "/rust/cargo", "RUSTUP_HOME": VM + "/rust/rustup"}},
        "stranger": {"groups": 10, "cards_seed": 1, "seed": 1, "seconds": 240, "threads": 32,
                     "linear": "20000,800000"},
        "halves": 2, "blocks": 8, "threads": 8, "seeds": SEEDS, "min_hands": 20000,
        "tables": tables(),
    }


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    cfg = make()
    J.check_config(cfg)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
        f.write("\n")
    secs = cfg["halves"] * sum(t["seconds"] for t in cfg["tables"].values())
    print(f"{out}: {len(cfg['tables'])} tables a half, {secs / 60:.0f} minutes of play")
    return 0


if __name__ == "__main__":
    sys.exit(main())

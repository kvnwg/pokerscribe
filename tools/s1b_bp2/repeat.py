"""A0's pending repeat, rule ``a0r`` (docs/research/runs/s1b/blueprint2/a0r/PREREG.md; Kevin, 22
Dec 2026): Mark 3's 2,048M file is the base candidate if d2' >= z SE on fresh decks, else R+ stays
the comparator. The exploiter conditions were read once, in A0, and are not read again.

``read.py`` is frozen (its sha256 is in the launch briefs), so the rule is here and the figures are
its own. Every other rule is read by ``read.py`` unchanged.
"""
from __future__ import annotations

from tools.s1b_bp2 import read as R

RULE = "a0r"
RULES = R.RULES + (RULE,)


def rule_a0r(cfg: dict, st: dict, now: dict) -> dict:
    z = cfg["rules"]["z"]
    m2 = cfg["candidates"][0]
    d2 = now[R.find(st["conditions"], "compare", other=m2, base=cfg["reference"])]["pooled"]
    holds = R.lower(d2, z) >= 0
    base = ({"candidate": m2, "note": "2,048M repeated: it is the base candidate"} if holds else
            {"candidate": None, "note": "2,048M did not repeat: R+ stays the comparator"})
    return {"rule": RULE, "base": base, "d2_repeat": d2,
            "conditions_2048": [{"name": f"d2' >= {z} SE (the repeat)", "value": d2["bb100"],
                                 "bar": z * d2["se"], "holds": holds}]}


def read_stage(cfg: dict, results: str, label: str) -> dict:
    st = R.stage_of(cfg, label)
    if st["rule"] != RULE:
        return R.read_stage(cfg, results, label)
    now = R.figures(cfg, results, label)
    return {"format": "s1b-bp2-reading/1", "stage": label, "iterations": st["iterations"],
            "rule": RULE, "figures": R.public(now), "outcome": rule_a0r(cfg, st, now),
            "unreplayable": {cond: (f.get("counts") or {}).get("agent", {}).get("unreplayable", 0)
                             for cond, f in now.items() if f["kind"] == "compare"}}

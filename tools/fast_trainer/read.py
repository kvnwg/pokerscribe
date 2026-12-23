"""The full-size run's reading, fixed before the run (``docs/research/runs/fast_trainer/full_size/
PLAN.md``, "How it is read"). The job (``job.py``) calls it once a step and keeps what it says.

- ``budget``: R+'s computing, from its own log, counted on the dense layout.
- ``points``: the four training lengths, worked out from the measured speed before training.
- ``matches``: the seat matches' figures, shard reports pooled.
- ``verdict``: which file ties R+, and how much less it cost.
- ``attackers``: what each attacker wins from the new file above what it wins from R+.

Standard library only.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional

from tools.s1b_bp2 import read as R

LABELS = ("p1", "p2", "p3", "p4")     # a quarter, a half, all and twice the quarter-cost point


def budget(cfg: dict) -> dict:
    """R+'s core hours: its log's training seconds less what its checkpoints took, times its
    threads, over the dense layout's measured gain (R+ was trained with the older index layout)."""
    r = cfg["r_plus"]
    index = (r["train_seconds"] - r["save_seconds"]) * r["threads"] / 3600
    return {"index_core_hours": index, "core_hours": index / r["dense_gain"]}


def against_today(cfg: dict, today: float, trained: List[dict]) -> dict:
    """Reported, never decides: how many times less each file took than today's trainer with
    its new speed-ups would need for R+'s iterations, at the ``today`` iterations a second it
    just showed on the same cores. That speed is an early one, and today's trainer speeds up as
    it goes (R+: 240,000 at first, 279,000 over the whole run), so this leans towards the new
    trainer."""
    hours = cfg["r_plus"]["iterations"] / today * cfg["training"]["cores"] / 3600
    return {"core_hours": hours, "times_less": {t["label"]: hours / t["core_hours"]
                                                for t in trained}}


def edges(regrets: Optional[dict]) -> Optional[dict]:
    """How close a file's regrets came to the largest number they can hold: the highest one as
    a share of it, and how many sit there and at the floor, over the four streets."""
    if not regrets or not regrets.get("ceiling"):
        return None
    st = regrets["streets"].values()
    slots = sum(x["slots"] for x in st)
    return {"highest": max(x["highest"] for x in st) / regrets["ceiling"],
            "at_ceiling": sum(x["at_ceiling_count"] for x in st),
            "at_floor": sum(x["at_floor_count"] for x in st), "slots": slots,
            **{k: sum(x[k] * x["slots"] for x in st) / max(slots, 1)
               for k in ("above_quarter", "above_half")}}


def points(cfg: dict, iterations_per_second: float) -> dict:
    """The training lengths. p3 is the pass mark's: what a quarter of R+'s computing buys at the
    speed just measured, less a margin for a slower long run. p4 costs twice that (half of R+),
    p1 and p2 a quarter and a half of it (the curve; they decide nothing)."""
    t = cfg["training"]
    seconds = budget(cfg)["core_hours"] * 3600 / t["cores"] / cfg["rules"]["build"]
    unit = 4 * t["round"]
    top = int(seconds * iterations_per_second * t["margin"] // unit) * unit
    if top <= 0:
        raise R.ReadError(f"{iterations_per_second:,.0f} iterations a second buy no training")
    # The audit's shape: 40 discounts ending at 27% of the shortest file, so that every file is
    # the same whether or not the run goes on.
    every = max(1, round(top / 4 * t["linear_share"] / t["linear_steps"]))
    return {"iterations_per_second": iterations_per_second, "seconds": seconds,
            "at": [top // 4, top // 2, top, 2 * top], "linear": [every, every * t["linear_steps"]]}


def hole(sessions: List[dict], until: int) -> Optional[List[int]]:
    """The first iterations no session of the trainer's log covers, or None. The trainer adds up
    its sessions, so a log that lost one (a machine that started without it) makes every later
    file look cheaper than it was. Iterations done twice after a hard stop count twice."""
    at = 0
    for x in sessions:
        if x["from"] > at:
            return [at, x["from"]]
        at = max(at, x["to"])
    return None if at >= until else [at, until]


def matches(cfg: dict, results: str, label: str, cond: str, c: dict) -> dict:
    """One seat match: the lone agent's all-in equity result in bb/100 and its standard error,
    over shards of the same size on different deals (so their errors are independent)."""
    n = R.shard_count(c)
    mean = var = 0.0
    hands = 0
    for k in range(n):
        name = R.shard_name(label, cond, c, k)
        rep = R.load(R.shard_file(results, name, "json"))
        conf = rep.get("config") or {}
        want = {"seed": c["seed"], "deals": c["shard_deals"], "first_deal": k * c["shard_deals"]}
        bad = [x for x, v in want.items() if conf.get(x, 0) != v]
        res = rep.get("results") or []
        if bad or len(res) != 2:
            raise R.ReadError(f"{name}: {', '.join(bad) or 'its results'} not the config's")
        for r in res:
            if R.illegal_count(r, "illegal_actions", name):
                raise R.ReadError(f"{name}: {r['illegal_actions']} illegal actions")
        lone = [r for r in res if r.get("seats") == 1]
        if len(lone) != 1:
            raise R.ReadError(f"{name}: no single lone agent")
        mean += lone[0]["bb_per_100"] / n
        var += lone[0]["se"] ** 2 / n ** 2
        hands += lone[0]["hands"]
    return {"agent": c["agent"], "field": c["field"], "bb100": mean, "se": math.sqrt(var),
            "hands": hands, "deals": c["deals"]}


def seat(x: float, se: float, z: float) -> str:
    return "ahead" if x > z * se else "behind" if x < -z * se else "tie"


def verdict(cfg: dict, trained: List[dict], figs: Dict[str, dict]) -> dict:
    """The pass mark. A file holds up if it isn't behind R+ by more than 2 standard errors in
    either seating: a tie, or ahead. ``trained``: each point's label and core hours."""
    rules, full = cfg["rules"], budget(cfg)["core_hours"]
    out = []
    for t in trained:
        a, b = figs[t["label"] + "a"], figs[t["label"] + "b"]
        # b is R+ alone among five of the new file: the new file's side of it is minus that.
        sides = {"new_file_alone": {"bb100": a["bb100"], "se": a["se"]},
                 "r_plus_alone": {"bb100": -b["bb100"], "se": b["se"]}}
        for s in sides.values():
            s["reads"] = seat(s["bb100"], s["se"], rules["tie_z"])
        both = (a["bb100"] - b["bb100"]) / 2
        out.append({"label": t["label"], "iterations": t["iterations"],
                    "core_hours": t["core_hours"], "times_less": full / t["core_hours"],
                    "sides": sides, "both": {"bb100": both,
                                             "se": math.hypot(a["se"], b["se"]) / 2},
                    "holds_up": all(s["reads"] != "behind" for s in sides.values())})
    by = {x["label"]: x for x in out}
    p3, p4 = by["p3"], by["p4"]
    if p3["holds_up"] and p3["times_less"] >= rules["build"]:
        what, file = "build", "p3"
    elif any(x["holds_up"] and x["times_less"] >= rules["lab"] for x in (p3, p4)):
        what, file = "lab", None
    else:
        what, file = "stop", None
    return {"points": out, "r_plus_core_hours": full, "outcome": what, "file": file,
            "ties_at_times_less": crossing(out)}


def crossing(pts: List[dict]) -> Optional[dict]:
    """Reported, never decides: how many times less computing than R+ the new trainer needed to
    draw level with it, between the two points around zero on a logarithmic scale of cost."""
    if pts[0]["both"]["bb100"] >= 0:
        return {"at_least": pts[0]["times_less"]}
    for a, b in zip(pts, pts[1:]):
        x, y = a["both"]["bb100"], b["both"]["bb100"]
        if x < 0 <= y:
            f = -x / (y - x)
            return {"about": math.exp((1 - f) * math.log(a["times_less"])
                                      + f * math.log(b["times_less"]))}
    return {"under": pts[-1]["times_less"]}


def limit(d: dict, bar: float, inclusive: bool, z95: float) -> dict:
    top = d["bb100"] + z95 * d["se"]
    return {**d, "upper": top, "limit": bar, "holds": top <= bar if inclusive else top < bar}


def lbr6_gap(cfg: dict, results: str, label: str, conds: Dict[str, dict], new: str,
             base: str) -> dict:
    """What an LBR6 setting wins from the new file minus from R+, on the same deals."""
    got = []
    for cond in (new, base):
        rows, sig, illegal = R.lbr6_rows(cfg, results, label, cond, conds[cond])
        if any(illegal.values()):
            raise R.ReadError(f"{label}-{cond}: illegal actions {illegal}")
        got.append({"_rows": rows, "_sig": sig})
    d = R.de(*got)
    d["new"], d["r_plus"] = (R.exploiter(g["_rows"])["all_in_equity"] for g in got)
    return d


def br6_gap(new: List[dict], base: List[dict]) -> dict:
    """The best response's average win over the six seats, the new file minus R+."""
    def mean(seats):
        n = len(seats)
        return (sum(s["bb_per_100"] for s in seats) / n,
                math.sqrt(sum(s["se"] ** 2 for s in seats)) / n)
    (a, sa), (b, sb) = mean(new), mean(base)
    return {"bb100": a - b, "se": math.hypot(sa, sb), "new": {"bb100": a, "se": sa},
            "r_plus": {"bb100": b, "se": sb}}


def attackers(cfg: dict, gaps: Dict[str, dict]) -> dict:
    """The upper 95% bound of each gap: under 10 (fcpa6), under 20 (wide-T), at most 5 (BR6)."""
    r = cfg["rules"]
    out = {k: limit(gaps[k], r["over"][k], k == "br6", r["z95"]) for k in ("fcpa6", "wide-t", "br6")}
    return {"attackers": out, "holds": all(x["holds"] for x in out.values())}

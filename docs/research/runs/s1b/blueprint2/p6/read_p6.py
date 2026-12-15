"""Read part 6's match once (PREREG.md here, "The reading"), or size it from the pilot.

    python read_p6.py pilot  RESULTS/pilot
    python read_p6.py judged RESULTS/judged --hands N [--dry]

Each table's shards are joined in hand order (tools/shards.py's contiguity check: every hand
once, none missing), each checked against its done file (sha256) and its arguments (R against E,
the table's seed, its first hand, compare.py's defaults). The figure is compare.py's "replayed
6 times", R minus E, bb/100, each deck one unit (compare.py's own ``summary``); pooled with each
deck of each table one unit.

- ``pilot``: the stops (an illegal action, a decision the engine could not replay), each table's
  CPU seconds a hand and peak memory, and N by the pre-registered rule (60,000 hands a table if
  the seven tables project at most 10 container-hours at four shards at a time, else the largest
  multiple of 600 within 10, at least 1,200), with the projected SE and MDE. Writes
  ``pilot.json`` beside the shards.
- ``judged``: x and x_t with their SEs, each read against safeguard 1's 2 bb/100 line in the
  no-worse form: within 2 bb/100 if x - 2.5 SE > -2.0, more than 2 if x + 2.5 SE < -2.0, else
  not resolved at this length. Writes ``reading.json``. ``--dry`` reads whatever shards are there
  and writes nothing: a test of the script, never the reading.
"""
import glob
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import shards  # noqa: E402
from compare import summary  # noqa: E402
from run_p6 import (JUDGED_SEED, PILOT_HANDS, PILOT_SEED, SHARD_HANDS, TABLES,  # noqa: E402
                    arms)

# compare.py's defaults, as every shard must have them.
FIXED = {"deep": False, "stacks": "even", "profiles": False, "method": "duplicate",
         "no_luck": False, "adjust_all": False, "resample": 6, "jobs": 1, "lean": False,
         "hidden": False, "no_redeal": False, "full_luck": False, "short_raise": False,
         "players": 6}
# compare.py's problems that are illegal actions (tools/simulate.py); the others ("all in 100bb
# deep preflop", "folded AA before the flop", ...) describe play and are reported.
ILLEGAL = ("call with nothing to call", "check facing a bet", "below the minimum bet or raise",
           "more than the stack")
BUDGET_HOURS = 10.0
WORKERS = 4


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def join(folder, prefix, table, seed, hands, shards_wanted, dry):
    """A table's shards joined in hand order, each checked."""
    pat = re.compile(rf"^{prefix}-{table}(?:-(\d+))?\.json$")
    parts = []
    for p in glob.glob(os.path.join(folder, f"{prefix}-{table}*.json")):
        m = pat.match(os.path.basename(p))
        if not m:
            continue
        k = int(m.group(1), 10) if m.group(1) else 0
        done_path = p[:-5] + ".done.json"
        if not os.path.exists(done_path):
            if dry:
                continue
            raise SystemExit(f"{p}: no done record")
        done = json.load(open(done_path))
        if done["files"].get(os.path.basename(p)) != sha256_of(p):
            raise SystemExit(f"{p}: not the file its done record names")
        r = json.load(open(p))
        a = r["args"]
        other, base = arms(os.path.dirname(a["other"].split("?")[0].split(":", 1)[1]))
        want = {"other": other, "base": base, "tables": table, "seed": seed,
                "first_hand": k * hands, "hands": hands}
        for key, v in list(want.items()) + list(FIXED.items()):
            if a.get(key) != v:
                raise SystemExit(f"{p}: {key} is {a.get(key)!r}, not {v!r}")
        d = r["tables"][table]
        if len(d["resampled"]) != hands:
            raise SystemExit(f"{p}: {len(d['resampled'])} hands, not {hands}")
        parts.append((a["first_hand"], hands, p, d, done))
    if not parts:
        raise SystemExit(f"{folder}: no {prefix}-{table} shards")
    _, total = shards._contiguous([(f, n, p) for f, n, p, _, _ in parts],
                                  f"{prefix}-{table}: hands")
    if not dry and total != shards_wanted * hands:
        raise SystemExit(f"{prefix}-{table}: {total:,} hands, not {shards_wanted * hands:,}")
    parts.sort(key=lambda x: x[0])
    out = {"hands": total, "shards": len(parts), "decks": [], "resampled": [],
           "resampled_raw": [], "diffs": [], "adjusted": [], "replayed": 0, "decisions": 0,
           "unreplayable": 0, "hand_over": 0, "problems": {}, "other_problems": {},
           "cpu_s": 0.0, "peak_gb": 0.0, "seed": seed}
    for _, _, p, d, done in parts:
        for k in ("decks", "resampled", "resampled_raw", "diffs", "adjusted"):
            out[k] += d[k]
        out["replayed"] += d.get("replayed") or 0
        ag = d.get("agent") or {}
        for k in ("decisions", "unreplayable", "hand_over"):
            out[k] += ag.get(k, 0)
        for k in ("problems", "other_problems"):
            for x, n in (d.get(k) or {}).items():
                out[k][x] = out[k].get(x, 0) + n
        out["cpu_s"] += done["cpu_seconds"]
        out["peak_gb"] = max(out["peak_gb"], done["peak_bytes"] / 1e9)
    return out


def figure(values, units):
    x, se = summary(values, units)
    return {"bb100": x, "se": se, "z": x / se if se > 0 else None}


def line(f):
    """Safeguard 1's 2 bb/100 line, in the no-worse rule's form."""
    if f["bb100"] - 2.5 * f["se"] > -2.0:
        return "within 2 bb/100"
    if f["bb100"] + 2.5 * f["se"] < -2.0:
        return "more than 2 bb/100"
    return "not resolved at this length"


def read(folder, prefix, seed_of, hands, shards_wanted, dry):
    per = {}
    pooled = {"d": [], "u": [], "raw": [], "adj": []}
    for t in TABLES:
        j = join(folder, prefix, t, seed_of(t), hands, shards_wanted, dry)
        if any(math.isnan(x) for x in j["resampled"]):
            raise SystemExit(f"{t}: a hand without a replayed figure")
        differ = [u for u, x in zip(j["decks"], j["resampled"]) if x != 0]
        illegal = {k: n for p in ("problems", "other_problems")
                   for k, n in j[p].items() if k in ILLEGAL}
        per[t] = {"hands": j["hands"], "shards": j["shards"], "seed": j["seed"],
                  "decks": len(set(j["decks"])), "decks_differ": len(set(differ)),
                  "hands_differ": len(differ), "replayed": j["replayed"],
                  "delta": figure(j["resampled"], j["decks"]),
                  "raw": figure(j["diffs"], j["decks"]),
                  "luck_adjusted": figure(j["adjusted"], j["decks"]),
                  "replayed_raw": figure(j["resampled_raw"], j["decks"]),
                  "decisions": j["decisions"], "unreplayable": j["unreplayable"],
                  "hand_over": j["hand_over"], "problems": j["problems"],
                  "other_problems": j["other_problems"], "illegal": illegal,
                  "cpu_s": j["cpu_s"], "cpu_s_per_hand": j["cpu_s"] / j["hands"],
                  "peak_gb": j["peak_gb"]}
        per[t]["line"] = line(per[t]["delta"])
        pooled["d"] += j["resampled"]
        pooled["raw"] += j["diffs"]
        pooled["adj"] += j["adjusted"]
        pooled["u"] += [(t, u) for u in j["decks"]]
    u = pooled["u"]
    out = {"delta": figure(pooled["d"], u), "raw": figure(pooled["raw"], u),
           "luck_adjusted": figure(pooled["adj"], u), "hands": len(u),
           "cpu_hours": sum(p["cpu_s"] for p in per.values()) / 3600}
    out["line"] = line(out["delta"])
    return per, out


def fmt(x):
    return f"{x['bb100']:+.2f} ± {x['se']:.2f}"


def report(per, pooled, title):
    print(title)
    print("  compare.py R --base E, replayed 6 times, R minus E, bb/100, each deck one unit")
    for t, r in per.items():
        print(f"  {t:9s} {fmt(r['delta'])} (z {r['delta']['z'] or 0:+.2f}) over {r['hands']:,} "
              f"hands [{r['hands_differ']} hands, {r['decks_differ']}/{r['decks']} decks differ; "
              f"unreplayable {r['unreplayable']}; illegal {r['illegal'] or 'none'}; CPU "
              f"{r['cpu_s_per_hand']:.2f} s a hand; peak {r['peak_gb']:.2f} GB; {r['line']}]")
    print(f"  pooled    {fmt(pooled['delta'])} (z {pooled['delta']['z'] or 0:+.2f}) over "
          f"{pooled['hands']:,} hands [{pooled['line']}]; CPU {pooled['cpu_hours']:.2f} core-hours")


def size(per, pooled):
    """N by the pre-registered rule, with the projected SE and MDE."""
    cost = sum(r["cpu_s_per_hand"] for r in per.values())  # CPU seconds for a hand at each table

    def hours(n):
        return cost * n / WORKERS / 3600

    if hours(60_000) <= BUDGET_HOURS:
        n = 60_000
    else:
        n = int(BUDGET_HOURS * WORKERS * 3600 / cost) // SHARD_HANDS * SHARD_HANDS
        n = max(n, 2 * SHARD_HANDS)
    se = pooled["delta"]["se"] * math.sqrt(pooled["hands"] / (len(per) * n))
    return {"hands_a_table": n, "projected_container_hours": hours(n),
            "cpu_s_a_hand_each_table": cost, "projected_se": se, "projected_mde": 3.34 * se}


def main(argv):
    dry = "--dry" in argv
    hands = 0
    if "--hands" in argv:
        hands = int(argv[argv.index("--hands") + 1])
        argv = argv[:argv.index("--hands")] + argv[argv.index("--hands") + 2:]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2 or args[0] not in ("pilot", "judged"):
        raise SystemExit(__doc__)
    step, folder = args
    if step == "pilot":
        per, pooled = read(folder, "p", lambda t: PILOT_SEED, PILOT_HANDS, 1, dry)
        stops = []
        for t, r in per.items():
            if r["unreplayable"]:
                stops.append(f"{t}: {r['unreplayable']} decisions the engine could not replay")
            if r["illegal"]:
                stops.append(f"{t}: illegal actions {r['illegal']}")
        n = size(per, pooled)
        report(per, pooled, "PILOT (never pooled, never read as a result)")
        print(f"  stops: {'; '.join(stops) if stops else 'none'}")
        print(f"  N = {n['hands_a_table']:,} hands a table: {n['projected_container_hours']:.1f} "
              f"container-hours projected, SE {n['projected_se']:.2f}, MDE "
              f"{n['projected_mde']:.2f} bb/100")
        if not dry:
            with open(os.path.join(folder, "pilot.json"), "w") as fh:
                json.dump({"tables": per, "pooled": pooled, "stops": stops, "size": n}, fh,
                          indent=1, sort_keys=True)
        return 1 if stops else 0
    if hands <= 0 or hands % SHARD_HANDS:
        raise SystemExit(f"--hands {hands}: the registered N, a multiple of {SHARD_HANDS}")
    per, pooled = read(folder, "t", lambda t: JUDGED_SEED + TABLES.index(t), SHARD_HANDS,
                       hands // SHARD_HANDS, dry)
    report(per, pooled, "PART 6, THE REPRESENTATIVE'S ERROR" + (" (DRY: not the reading)"
                                                               if dry else ""))
    if not dry:
        with open(os.path.join(folder, "reading.json"), "w") as fh:
            json.dump({"tables": per, "pooled": pooled}, fh, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

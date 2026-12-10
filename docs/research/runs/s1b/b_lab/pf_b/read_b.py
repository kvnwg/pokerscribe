"""Read option B of S_pf once (PLAN.md, "The reading"; ../pf/NEXT.md, "Pass").

    python read_b.py RESULTS [--dry] [--free]

RESULTS holds every judged shard, ``t-<table>-<kkk>.json`` with its ``.done.json`` (all the
containers' parts put together). Each table's 100 shards of 600 hands are joined in hand order
(tools/shards.py's contiguity check: every hand once, none missing), each checked against its
done file (sha256) and its arguments (S_pf against S, the table's seed, its first hand, the
registered options). Then, ``compare.py S_pf --base S``'s "replayed 6 times" figure, each deck of
each table one unit (compare.py's own ``summary``):

- **Δ_t** at each table, S_pf minus S, bb/100 ± one SE. It holds if Δ_t + 2.45 SE_t ≥ 0.
- **Δ pooled** over the seven tables (each deck of each table one unit). It holds if
  Δ + 1.96 SE ≥ 0.
- **Pass** if every table and the pool hold; **Fail** otherwise.

Reported beside, never judged: the raw and luck-adjusted differences, the hands and decks that
differ, the Rust strategy's decisions and the ones the engine could not replay, both arms'
problems, the CPU and peak memory per table.

``--dry`` reads whatever shards are there (no size checks) and writes nothing: a test of the
script, never the reading. ``--free`` reads the free check's ``fc-<table>-<k>`` shards (1,200
hands a table) and its own stop rule (PLAN.md, "The free check"); it writes free_check.json.
Without either, every registered shard must be there and the reading goes to
RESULTS/reading_b.json.
"""
import glob
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("POKERSCRIBE_ROOT") or os.path.normpath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import shards  # noqa: E402
from compare import summary  # noqa: E402  (compare.py's own SE, each deck one unit)

sys.path.insert(0, HERE)
from run_b import PLAN, S, S_PF, TABLES  # noqa: E402

# The options every shard must have as registered (compare.py's defaults, option A's T).
FIXED = {"deep": False, "stacks": "even", "profiles": False, "method": "duplicate",
         "no_luck": False, "adjust_all": False, "resample": 6, "jobs": 1, "lean": False,
         "hidden": False, "no_redeal": False, "full_luck": False, "short_raise": False,
         "players": 6}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def join(folder, prefix, table, c, dry):
    """A table's shards joined in hand order, each checked."""
    pat = re.compile(rf"^{prefix}-{table}-(\d+)\.json$")
    seed = c["seed0"] + TABLES.index(table)
    parts = []
    for p in glob.glob(os.path.join(folder, f"{prefix}-{table}-*.json")):
        m = pat.match(os.path.basename(p))
        if not m:
            continue
        k = int(m.group(1), 10)
        done = json.load(open(p[:-5] + ".done.json"))
        if done["files"].get(os.path.basename(p)) != sha256_of(p):
            raise SystemExit(f"{p}: not the file its done record names")
        r = json.load(open(p))
        a = r["args"]
        want = {"other": S_PF, "base": S, "tables": table, "seed": seed,
                "first_hand": k * c["hands"], "hands": c["hands"]}
        for key, v in list(want.items()) + list(FIXED.items()):
            if a.get(key) != v:
                raise SystemExit(f"{p}: {key} is {a.get(key)!r}, not {v!r}")
        d = r["tables"][table]
        if len(d["resampled"]) != c["hands"]:
            raise SystemExit(f"{p}: {len(d['resampled'])} hands, not {c['hands']}")
        parts.append((a["first_hand"], c["hands"], p, d, done))
    if not parts:
        raise SystemExit(f"{folder}: no {prefix}-{table} shards")
    spans, hands = shards._contiguous([(f, n, p) for f, n, p, _, _ in parts],
                                      f"{prefix}-{table}: hands")
    total = c["shards"] * c["hands"]
    if not dry and hands != total:
        raise SystemExit(f"{prefix}-{table}: {hands:,} hands, not {total:,}")
    parts.sort(key=lambda x: x[0])
    out = {"hands": hands, "shards": len(parts), "decks": [], "resampled": [],
           "resampled_raw": [], "diffs": [], "adjusted": [], "replayed": 0, "decisions": 0,
           "unreplayable": 0, "hand_over": 0, "problems": {}, "other_problems": {},
           "cpu_s": 0.0, "peak_gb": 0.0, "anon_gb": 0.0, "seed": seed}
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
        out["anon_gb"] = max(out["anon_gb"], (done.get("peaks") or {}).get("RssAnon", 0) / 1e9)
    return out


def figure(values, units):
    x, se = summary(values, units)
    return {"bb100": x, "se": se, "z": x / se if se > 0 else None}


def holds(f, k):
    return f["bb100"] + k * f["se"] >= 0


def read(folder, prefix, c, dry):
    per = {}
    pooled = {"d": [], "u": [], "raw": [], "diffs": [], "adj": []}
    for t in TABLES:
        j = join(folder, prefix, t, c, dry)
        if any(math.isnan(x) for x in j["resampled"]):
            raise SystemExit(f"{t}: a hand without a replayed figure")
        differ = [u for u, x in zip(j["decks"], j["resampled"]) if x != 0]
        per[t] = {"hands": j["hands"], "shards": j["shards"], "seed": j["seed"],
                  "decks": len(set(j["decks"])), "decks_differ": len(set(differ)),
                  "hands_differ": len(differ), "replayed": j["replayed"],
                  "delta": figure(j["resampled"], j["decks"]),
                  "raw": figure(j["diffs"], j["decks"]),
                  "luck_adjusted": figure(j["adjusted"], j["decks"]),
                  "replayed_raw": figure(j["resampled_raw"], j["decks"]),
                  "decisions": j["decisions"], "unreplayable": j["unreplayable"],
                  "hand_over": j["hand_over"], "problems": j["problems"],
                  "other_problems": j["other_problems"], "cpu_s": j["cpu_s"],
                  "cpu_s_per_hand": j["cpu_s"] / j["hands"], "peak_gb": j["peak_gb"],
                  "anon_gb": j["anon_gb"]}
        per[t]["holds"] = holds(per[t]["delta"], 2.45)
        pooled["d"] += j["resampled"]
        pooled["raw"] += j["diffs"]
        pooled["adj"] += j["adjusted"]
        pooled["u"] += [(t, u) for u in j["decks"]]
    u = pooled["u"]
    out = {"delta": figure(pooled["d"], u), "raw": figure(pooled["raw"], u),
           "luck_adjusted": figure(pooled["adj"], u), "hands": len(u),
           "cpu_hours": sum(p["cpu_s"] for p in per.values()) / 3600}
    out["holds"] = holds(out["delta"], 1.96)
    return per, out


def f(x):
    return f"{x['bb100']:+.2f} ± {x['se']:.2f}"


def report(per, pooled, title):
    print(title)
    print("  compare.py S_pf --base S, replayed 6 times, bb/100, each deck one unit")
    for t, r in per.items():
        print(f"  {t:9s} Δ_t {f(r['delta'])} (z {r['delta']['z'] or 0:+.2f}) over {r['hands']:,} "
              f"hands [{r['hands_differ']} hands, {r['decks_differ']}/{r['decks']} decks differ; "
              f"unreplayable {r['unreplayable']}; CPU {r['cpu_s_per_hand']:.2f} s a hand; "
              f"peak {r['peak_gb']:.2f} GB, anon {r['anon_gb']:.2f}; bar Δ + 2.45 SE ≥ 0: "
              f"{'holds' if r['holds'] else 'FAILS'}]")
    print(f"  pooled    Δ {f(pooled['delta'])} (z {pooled['delta']['z'] or 0:+.2f}) over "
          f"{pooled['hands']:,} hands [bar Δ + 1.96 SE ≥ 0: "
          f"{'holds' if pooled['holds'] else 'FAILS'}]; CPU {pooled['cpu_hours']:.1f} core-hours")


def main(argv):
    dry = "--dry" in argv
    free = "--free" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        raise SystemExit(__doc__)
    folder = args[0]
    if free:
        per, pooled = read(folder, "fc", PLAN["free"], dry)
        stops = []
        for t, r in per.items():
            if r["unreplayable"]:
                stops.append(f"{t}: {r['unreplayable']} decisions the engine could not replay")
            if r["delta"]["se"] > 0 and r["delta"]["bb100"] + 3 * r["delta"]["se"] < 0:
                stops.append(f"{t}: S_pf loses to S by more than 3 SE")
        rec = {"tables": per, "pooled": pooled, "stops": stops, "dry": dry}
        report(per, pooled, "FREE CHECK" + (" (DRY)" if dry else ""))
        print("  stops: " + ("; ".join(stops) if stops else "none"))
        if not dry:
            with open(os.path.join(folder, "free_check.json"), "w") as fh:
                json.dump(rec, fh, indent=1, sort_keys=True)
        return 1 if stops else 0
    per, pooled = read(folder, "t", PLAN["judged"], dry)
    outcome = "PASS" if pooled["holds"] and all(r["holds"] for r in per.values()) else "FAIL"
    report(per, pooled, f"OPTION B: {outcome}" + (" (DRY: not the reading)" if dry else ""))
    if not dry:
        with open(os.path.join(folder, "reading_b.json"), "w") as fh:
            json.dump({"tables": per, "pooled": pooled, "outcome": outcome}, fh, indent=1,
                      sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

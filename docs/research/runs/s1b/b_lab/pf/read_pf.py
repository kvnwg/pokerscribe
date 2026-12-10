"""Read S_pf once, as PREREG_PF.md fixes it ("Reading (fixed)", with Amendment 1), against (b)'s
files.

    python read_pf.py PF B [--dry]

PF is S_pf's results folder (`run_pf.py`'s OUT: `es-NNN.json`, `es-NNN.csv[.gz]`,
`t-<table>-NN.json`, `speed.json`, `speed.ms.json`, `acheck.json`); B is (b)'s results folder
(`<shard>.<ext>`, as `results_n/shards.tar.xz` holds them, or `s1b-b-<shard>.<ext>`: E against S `es-NNN`, E against R `er-NN`, T `t-<table>-NN`, A `a-NN`).
S_pf and S meet the same deals and decks ((b)'s seeds), so:

- **Δ_E** = (LBR6-wide-T against S_pf) - (against S), paired by deal, all-in equity (actual and
  A6 beside); De_pf = (against S_pf) - (against R), (b)'s own form.
- **Δ_T** = x_T(S_pf) - x_T(S), both against R, "replayed 6 times", hand by hand on the same
  hands (R's own results must match hand for hand), each deck of each table one unit: per table
  and pooled. A deck where S_pf plays as S adds exactly 0.

The reading (fixed):
1. The preflop leak falls if Δ_E + 2.5 SE < 0 and S_pf's preflop total over fcpa (by size) is
   below S's.
2. The tables don't lose: pooled Δ_T + 1.96 SE >= 0, and at each table Δ_t + 2.45 SE_t >= 0.
3. The flop watch: the over-fcpa totals by street, S_pf against S (no SE); a postflop street
   rising by more than 5 bb/100 is flagged to the manager whatever 1 and 2 say.
4. Both 1 and 2: S_pf is the (b) searcher worth carrying forward (the manager's call).
5. (b)'s own form, beside: x_T(S_pf) and De_pf, and (b)'s guards (x_T + 1.96 SE_T >= 0,
   De + 1.96 SE_E < Te, Te 20 bb/100 provisional); they rank nothing.

Reported beside, never judged: the arena ((b)'s, Amendment 1, and A's equivalence check), A6 and
actual, speed (the table-latency set and the preflop solves' times from E), both searchers'
counts, the off-tree shares, the preflop rows of E's by-size table.

`--dry` reads whatever shards are there (no size checks), prints DRY and writes nothing: a test
of the script, never the reading. Without it every registered shard must be there and the
reading is written to PF/reading_pf.json.
"""
import glob
import gzip
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("POKERSCRIBE_ROOT") or os.path.join(HERE, "..", "..", "..", "..", "..", "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import shards  # noqa: E402
from compare import summary  # noqa: E402  (compare.py's own SE, each deck one unit)

TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
STREETS = ["preflop", "flop", "turn", "river"]
SEEDS = {"mixed": 1301526, "stations": 1301527, "nits": 1301528, "tags": 1301529,
         "lags": 1301530, "maniacs": 1301531, "fish247": 1301532}
N_E, N_T, TE = 12000, 10800, 20.0
PF = "&preflop=two"
BASE_TOL = 1e-9  # bb a hand: R's results in the two runs agree to floating point's last digits
BP = "s1b-b-"  # (b)'s names as its driver wrote them; "" for results_n/shards.tar.xz's
CAVEAT = ("The per-table bar (item 2) only detects losses of about 4 to 7 bb/100 at nits, tags "
          "and the busier tables (about 2 at fish247 and stations) at 10,800 hands a table, so a "
          "pass is not evidence against 3(a)'s nits (-2.3 ± 0.7) and tags (-1.7 ± 0.8) losses.")


def shard_files(folder, prefix, cond, ext):
    """{number: path} of a condition's shards, e.g. es-007.json; .done.json and the like out."""
    pat = re.compile(rf"^{re.escape(prefix)}{cond}-(\d+)\.{re.escape(ext)}$")
    out = {}
    for p in glob.glob(os.path.join(folder, f"{prefix}{cond}-*")):
        m = pat.match(os.path.basename(p))
        if m:
            out[int(m.group(1))] = p
    return dict(sorted(out.items()))


def rows(folder, prefix, cond, tmp):
    """The deal rows (CSV) of a condition's shards, unzipped into tmp where gzipped."""
    plain = shard_files(folder, prefix, cond, "csv")
    zipped = shard_files(folder, prefix, cond, "csv.gz")
    out = []
    for k in sorted(set(plain) | set(zipped)):
        if k in plain:
            out.append(plain[k])
        else:
            dest = os.path.join(tmp, f"{prefix}{cond}-{k:03d}.csv")
            with gzip.open(zipped[k], "rb") as src, open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst)
            out.append(dest)
    return out


def over_fcpa(reports):
    """The over-fcpa totals by street in bb/100 of the match (lbr6_sizes.py's sum), and the
    preflop rows by size, of several shards' reports as one."""
    hands = sum(r["hands"] for r in reports)
    by_size = {}
    for r in reports:
        for label, g in r["stats"]["by_size"].items():
            m = by_size.setdefault(label, {"count": 0, "over_fcpa": 0.0})
            m["count"] += g["count"]
            m["over_fcpa"] += g["over_fcpa"]
    street = {s: 0.0 for s in STREETS}
    for label, g in by_size.items():
        street[label.split()[0]] += g["over_fcpa"]
    scale = lambda v: v / 100.0 / hands * 100  # noqa: E731  (chips, blinds 50/100, per 100 hands)
    pre = {label: {"count": g["count"], "bb100": scale(g["over_fcpa"])}
           for label, g in sorted(by_size.items()) if label.startswith("preflop")}
    return {s: scale(v) for s, v in street.items()}, pre


def counts_of(reports):
    """The searcher's counts (search6) summed over the shards, its one name's."""
    per = [next(iter((r.get("search6") or {"": {}}).values())) for r in reports]
    return shards.sum_counts(per)


def nearest_rank(xs, p):
    xs = sorted(xs)
    return xs[max(0, math.ceil(p * len(xs)) - 1)] if xs else None


def t_join(folder, prefix, table, dry):
    """One arm's T shards at a table joined in hand order: the per-hand lists and the args."""
    parts = []
    for k, p in shard_files(folder, prefix, f"t-{table}", "json").items():
        r = json.load(open(p))
        if r["args"].get("seed") != SEEDS[table]:
            raise SystemExit(f"{p}: seed {r['args'].get('seed')}, not {SEEDS[table]}")
        d = r["tables"][table]
        parts.append((r["args"].get("first_hand") or 0, len(d["resampled"]), p, d, r["args"]))
    if not parts:
        raise SystemExit(f"{folder}: no {prefix}t-{table} shards")
    parts.sort(key=lambda x: x[0])
    _, hands = shards._contiguous([(f, n, p) for f, n, p, _, _ in parts], f"{prefix}t-{table}: hands")
    if not dry and hands != N_T:
        raise SystemExit(f"{prefix}t-{table}: {hands:,} hands, not {N_T:,}")
    out = {"hands": hands, "other": parts[0][4]["other"], "base": parts[0][4]["base"],
           "decks": [], "resampled": [], "base_hands": [], "unreplayable": 0, "cpu": 0.0}
    for _, _, p, d, a in parts:
        if a["other"] != out["other"] or a["base"] != out["base"]:
            raise SystemExit(f"{p}: another run (its agents differ)")
        out["decks"] += d["decks"]
        out["resampled"] += d["resampled"]
        out["base_hands"] += d.get("base") or []
        out["unreplayable"] += (d.get("agent") or {}).get("unreplayable", 0)
        out["cpu"] += d.get("cpu_seconds") or 0.0
    return out


def figure(values, units):
    x, se = summary(values, units)
    return {"bb100": x, "se": se, "z": x / se if se > 0 else None}


def tables(pf, b, dry):
    """Δ_T per table and pooled; x_T of each arm beside."""
    per, pooled = {}, {"d": [], "pf": [], "s": [], "u": []}
    for t in TABLES:
        a, s = t_join(pf, "", t, dry), t_join(b, BP, t, dry)
        if dry and s["hands"] > a["hands"]:  # a test on the first shards only
            for k in ("decks", "resampled", "base_hands"):
                s[k] = s[k][:a["hands"]]
            s["hands"] = a["hands"]
        if a["hands"] != s["hands"] or a["decks"] != s["decks"]:
            raise SystemExit(f"{t}: S_pf's and S's hands or decks differ ({a['hands']}, {s['hands']})")
        # R's results hand for hand: the same hands give the same values up to floating point's
        # last digits ((b)'s shards were played on other machines; 244 of 75,600 hands differ,
        # by at most 5.7e-14 bb, at the first attempt to read). BASE_TOL bb a hand, far below
        # anything a hand's play could change; the count and the largest gap are reported.
        gaps = [abs(x - y) for x, y in zip(a["base_hands"], s["base_hands"])]
        if (a["base"] != s["base"] or len(a["base_hands"]) != len(s["base_hands"])
                or (gaps and max(gaps) > BASE_TOL)):
            raise SystemExit(f"{t}: R's own results differ between the two runs (not the same hands)")
        if a["other"].replace(PF, "") != s["other"] or PF not in a["other"]:
            raise SystemExit(f"{t}: the agents are not S_pf and S ({a['other']}, {s['other']})")
        d = [x - y for x, y in zip(a["resampled"], s["resampled"])]
        differ = [u for u, x, y in zip(a["decks"], a["resampled"], s["resampled"]) if x != y]
        per[t] = {"hands": a["hands"], "decks": len(set(a["decks"])),
                  "decks_differ": len(set(differ)), "hands_differ": len(differ),
                  "delta": figure(d, a["decks"]), "S_pf": figure(a["resampled"], a["decks"]),
                  "S": figure(s["resampled"], s["decks"]),
                  "unreplayable": {"S_pf": a["unreplayable"], "S": s["unreplayable"]},
                  "cpu_s": {"S_pf": a["cpu"], "S": s["cpu"]},
                  "R_same_hands": {"hands_differing": sum(1 for g in gaps if g > 0),
                                   "largest_gap_bb": max(gaps) if gaps else 0.0,
                                   "tolerance_bb": BASE_TOL}}
        per[t]["holds"] = d_ok(per[t]["delta"], 2.45)
        pooled["d"] += d
        pooled["pf"] += a["resampled"]
        pooled["s"] += s["resampled"]
        pooled["u"] += [(t, u) for u in a["decks"]]
    u = pooled["u"]
    out = {"delta": figure(pooled["d"], u), "S_pf": figure(pooled["pf"], u),
           "S": figure(pooled["s"], u), "hands": len(u)}
    out["holds"] = d_ok(out["delta"], 1.96)
    return per, out


def d_ok(f, k):
    return f["bb100"] + k * f["se"] >= 0


def main(argv):
    dry = "--dry" in argv
    args = [a for a in argv if a != "--dry"]
    if len(args) != 2:
        raise SystemExit(__doc__)
    pf, b = args
    global BP
    BP = "s1b-b-" if glob.glob(os.path.join(b, "s1b-b-*")) else ""
    tmp = tempfile.mkdtemp()
    try:
        pf_rows, s_rows, r_rows = rows(pf, "", "es", tmp), rows(b, BP, "es", tmp), \
            rows(b, BP, "er", tmp)
        pf_rep = [json.load(open(p)) for p in shard_files(pf, "", "es", "json").values()]
        s_rep = [json.load(open(p)) for p in shard_files(b, BP, "es", "json").values()]
        r_rep = [json.load(open(p)) for p in shard_files(b, BP, "er", "json").values()]
        if dry:  # only the deals both arms have
            n = min(len(shards.read_lbr6_rows(pf_rows)), len(shards.read_lbr6_rows(s_rows)))
            keep = len(pf_rows)
            s_rows, s_rep = s_rows[:keep], s_rep[:keep]
            print(f"DRY (a test of the script, not the reading): {n:,} deals, {keep} E shards")
        m = shards.merge_lbr6(pf_rows, [p for p in shard_files(pf, "", "es", "json").values()],
                              minus=s_rows)
        if not dry:
            m_r = shards.merge_lbr6(r_rows)
            if m["deals"] != N_E or m_r["deals"] != N_E:
                raise SystemExit(f"E: {m['deals']:,} deals against S_pf, {m_r['deals']:,} against R, "
                                 f"not {N_E:,}")
            de = shards.merge_lbr6(pf_rows, minus=r_rows)["minus"]
        else:
            de = None
        s_fig = shards.lbr6_figures(shards.read_lbr6_rows(s_rows))
        dE = m["minus"]
        c_pf, c_s = counts_of(pf_rep), counts_of(s_rep)
        (f_pf, pre_pf), (f_s, pre_s) = over_fcpa(pf_rep), over_fcpa(s_rep)
        leak = dE["all_in_equity"]["bb100"] + 2.5 * dE["all_in_equity"]["se"] < 0 \
            and f_pf["preflop"] < f_s["preflop"]
        rise = {s: f_pf[s] - f_s[s] for s in STREETS}
        flags = [s for s in ("flop", "turn", "river") if rise[s] > 5.0]
        per, pooled = tables(pf, b, dry)
        tables_ok = pooled["holds"] and all(per[t]["holds"] for t in TABLES)
        ms = c_pf.get("preflop_solve_ms") or []
        solves = {"count": len(ms), "p50": nearest_rank(ms, 0.50), "p95": nearest_rank(ms, 0.95),
                  "p99": nearest_rank(ms, 0.99), "worst": max(ms) if ms else None}
        speed = json.load(open(os.path.join(pf, "speed.json"))) \
            if os.path.exists(os.path.join(pf, "speed.json")) else None
        acheck = json.load(open(os.path.join(pf, "acheck.json"))) \
            if os.path.exists(os.path.join(pf, "acheck.json")) else None
        guards = {"x_T": d_ok(pooled["S_pf"], 1.96),
                  "De": None if de is None else de["all_in_equity"]["bb100"]
                  + 1.96 * de["all_in_equity"]["se"] < TE}
        out = {
            "dry": dry,
            "E": {"deals": m["deals"], "S_pf": {k: m[k] for k in ("actual", "all_in_equity", "a6")},
                  "S": {k: s_fig[k] for k in ("actual", "all_in_equity", "a6")},
                  "delta": dE, "De_pf": de, "illegal_lbr6": m["illegal_lbr6"],
                  "illegal_opponents": m["illegal_opponents"], "seconds": m["seconds"]},
            "counts": {"S_pf": {k: v for k, v in c_pf.items() if k != "preflop_solve_ms"},
                       "S": c_s},
            "preflop_solve_ms": solves,
            "over_fcpa": {"S_pf": f_pf, "S": f_s, "rise": rise, "flagged": flags,
                          "preflop_by_size": {"S_pf": pre_pf, "S": pre_s}},
            "T": {"tables": per, "pooled": pooled},
            "speed": speed, "acheck": acheck,
            "1_leak_falls": leak, "2_tables_dont_lose": tables_ok, "3_flagged_streets": flags,
            "4_worth_carrying_forward": leak and tables_ok,
            "5_b_form": {"x_T": pooled["S_pf"], "De_pf": de, "guards": guards},
            "caveat": CAVEAT,
        }
        report(out)
        if not dry:
            json.dump(out, open(os.path.join(pf, "reading_pf.json"), "w"), indent=1)
    finally:
        shutil.rmtree(tmp)


def f(x):
    return f"{x['bb100']:+.1f} ± {x['se']:.1f}" + (f" (z {x['z']:+.2f})" if x.get("z") else "")


def report(o):
    E, T = o["E"], o["T"]
    print("S_pf ((b) with the preflop search on), read once (PREREG_PF.md)")
    print(f"  E, LBR6-wide-T over {E['deals']:,} deals, all-in equity: against S_pf "
          f"{f(E['S_pf']['all_in_equity'])}, against S {f(E['S']['all_in_equity'])}")
    d = E["delta"]
    print(f"  Δ_E (paired by deal) {f(d['all_in_equity'])}; actual {f(d['actual'])}, "
          f"A6 {f(d['a6'])}")
    if E["De_pf"]:
        print(f"  De_pf (against S_pf minus against R) {f(E['De_pf']['all_in_equity'])}")
    print(f"  illegal in E: LBR6 {E['illegal_lbr6']}, the opponents {E['illegal_opponents']}")
    fc = o["over_fcpa"]
    print("  over fcpa by street, S_pf (S): " + ", ".join(
        f"{s} {fc['S_pf'][s]:.1f} ({fc['S'][s]:.1f})" for s in STREETS))
    print("  T, against R, replayed 6 times, bb/100: Δ_T (paired by deck), S_pf, S")
    for t in TABLES:
        r = T["tables"][t]
        print(f"    {t:9} Δ {f(r['delta']):26} S_pf {f(r['S_pf']):24} S {f(r['S']):24} "
              f"[{r['decks_differ']}/{r['decks']} decks differ; bar Δ + 2.45 SE ≥ 0: "
              f"{'holds' if r['holds'] else 'FAILS'}]")
    p = T["pooled"]
    print(f"    pooled    Δ {f(p['delta']):26} S_pf {f(p['S_pf']):24} S {f(p['S']):24} "
          f"over {p['hands']:,} hands [bar Δ + 1.96 SE ≥ 0: {'holds' if p['holds'] else 'FAILS'}]")
    c = o["counts"]["S_pf"]
    print("  S_pf's preflop counts in E: " + ", ".join(
        f"{k[8:]} {c.get(k, 0):,}" for k in ("preflop_decisions", "preflop_off_menu", "preflop_two",
                                             "preflop_searched", "preflop_fallback", "preflop_solves")))
    s = o["preflop_solve_ms"]
    if s["count"]:
        print(f"  preflop solves' times (ms, nearest rank): {s['count']:,} solves, p50 {s['p50']:.0f}, "
              f"p95 {s['p95']:.0f}, p99 {s['p99']:.0f}, worst {s['worst']:.0f}")
    if o["acheck"] is not None:
        print(f"  A's equivalence check: {'same' if o['acheck']['same'] else 'DIFFERS'}")
    print(f"  1. the preflop leak falls: {'yes' if o['1_leak_falls'] else 'no'}; "
          f"2. the tables don't lose: {'yes' if o['2_tables_dont_lose'] else 'no'}; "
          f"3. postflop streets up by more than 5: {', '.join(o['3_flagged_streets']) or 'none'}; "
          f"4. worth carrying forward: {'yes' if o['4_worth_carrying_forward'] else 'no'}")
    g = o["5_b_form"]["guards"]
    print(f"  5. (b)'s form, beside: x_T(S_pf) {f(o['5_b_form']['x_T'])}, guard x_T + 1.96 SE ≥ 0 "
          f"{'holds' if g['x_T'] else 'fails'}; De + 1.96 SE < 20 "
          f"{'n/a' if g['De'] is None else 'holds' if g['De'] else 'fails'}")
    print(f"  Note: {o['caveat']}")


if __name__ == "__main__":
    main(sys.argv[1:])

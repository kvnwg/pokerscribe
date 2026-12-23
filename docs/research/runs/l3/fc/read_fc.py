"""L3's free check: the readings of run_fc.py's results (docs/research/runs/l3/PREREG_FC.md).

    python read_fc.py pilot OUT     the pilot's reading (JSON on stdout; exit 1 on a problem)
    python read_fc.py dev OUT ROUND REPO   the development round's reading (REPO: the build's checkout)
    python read_fc.py t OUT REPO    FC-T's reading (exit 1 on a stop or a problem)
    python read_fc.py e1|e2 OUT REPO SHARDS DEALS   FC-E1's or FC-E2's reading (S fresh: e-s-NN)
    python read_fc.py a|a2 OUT REPO SHARDS          FC-A's or FC-A2's reading (S fresh)
    python read_fc.py b OUT REPO    FC-B's reading (X - B0 and S - B0, reported)
    python read_fc.py m OUT REPO    FC-M's reading (M1-6 from FC-T's streams, N1-6's notes)
    python read_fc.py s OUT         FC-S's reading (the latency runs on both sets)

The pilot reads no result (no difference between X and S): it measures the CPU a hand of each
arm and the memory, the share of X's rounds that mix, that every host ran end to end, and from
those the CPU each condition would take at its registered size. The sizes are then kept or
shrunk in PREREG_FC.md (never grown), the reason written there.
"""
from __future__ import annotations

import json
import math
import os
import sys

TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
GB = 1 << 30


def done(out: str, name: str) -> dict:
    return json.load(open(os.path.join(out, f"{name}.done.json")))


def x_counts(reports) -> dict:
    total: dict = {}
    for r in reports:
        for k, v in (r.get("l3") or {}).items():
            if isinstance(v, (int, float)):
                total[k] = total.get(k, 0) + v
    return total


def lbr6_x_reports(rep: dict) -> list:
    l3 = rep.get("l3") or {}
    return list(l3.values()) if isinstance(l3, dict) and l3 and all(
        isinstance(v, dict) and "l3" in v for v in l3.values()) else [rep] if "l3" in rep else []


def pilot(out: str) -> int:
    problems = []
    arms = {}
    # The sizes the runner used (run_fc.py writes them before its first command).
    P = json.load(open(os.path.join(out, "pilot-sizes.json")))
    # A session is six rotations of table_decks hands each, one X stream a rotation.
    streams_expected = P["table_hands"] // P["table_decks"]
    # compare.py: X against S, 120 hands a table (both agents' CPU together).
    tables = {}
    for tb in TABLES:
        name = f"pilot-table-{tb}"
        d = done(out, name)
        r = json.load(open(os.path.join(out, f"{name}.json")))["tables"][tb]
        hands = len(r["diffs"])
        streams = r["x_streams"]
        c = x_counts(s["report"] for s in streams)
        unobserved = sum(s["unobserved"] for s in streams)
        tables[tb] = {"hands": hands, "cpu_s": d["cpu_seconds"], "cpu_s_a_hand": d["cpu_seconds"] / hands,
                      "peak_gb": d["peak_bytes"] / GB, "streams": len(streams), "x": c,
                      "mixed_share": c.get("mixed", 0) / max(1, c.get("x_decisions", 0)),
                      "restricted_share": c.get("restricted_segments", 0) / max(1, c.get("segments", 0)),
                      "unobserved": unobserved, "agent": r["agent"]}
        if hands != P["table_hands"] or len(streams) != streams_expected:
            problems.append(f"{tb}: {hands} hands, {len(streams)} streams "
                            f"({P['table_hands']} and {streams_expected} expected)")
        if c.get("fallback") or c.get("unsolved"):
            problems.append(f"{tb}: X's fallback {c.get('fallback')}, unsolved {c.get('unsolved')}")
        if r["agent"].get("unreplayable"):
            problems.append(f"{tb}: {r['agent']['unreplayable']} hands the engine couldn't replay")
    arms["tables"] = tables
    # LBR6 and the arena: X learning (one stream), S and X frozen and empty (duplicate).
    for name, hands_a_deal in (("pilot-lbr6", 1), ("pilot-lbr6-s", 6), ("pilot-lbr6-x0", 6),
                               ("pilot-arena", 1), ("pilot-arena-s", 6), ("pilot-arena-x0", 6)):
        d = done(out, name)
        rep = json.load(open(os.path.join(out, f"{name}.json")))
        deals = rep.get("deals") or rep.get("summary", {}).get("deals")
        hands = (deals or 0) * hands_a_deal
        c = x_counts(lbr6_x_reports(rep)) if "lbr6" in name else x_counts([rep]) if "l3" in rep else {}
        arms[name] = {"deals": deals, "hands": hands, "cpu_s": d["cpu_seconds"],
                      "cpu_s_a_hand": d["cpu_seconds"] / hands if hands else None,
                      "peak_gb": d["peak_bytes"] / GB, "x": c}
        if not hands:
            problems.append(f"{name}: no deals in its report")
        for k in ("illegal_lbr6", "illegal_opponents", "illegal"):
            if rep.get(k):
                problems.append(f"{name}: {k} {rep[k]}")
    for name in ("pilot-latency-s", "pilot-latency-x0"):
        d = done(out, name)
        ms = json.load(open(os.path.join(out, f"{name}.ms.json")))
        cpu = sorted(r["cpu_s"] for r in ms)
        arms[name] = {"decisions": len(ms), "cpu_s": d["cpu_seconds"],
                      "cpu_s_a_decision": sum(cpu) / len(cpu), "worst_cpu_s": cpu[-1],
                      "fallbacks": sum(r["source"] != "agent" for r in ms),
                      "peak_gb": d["peak_bytes"] / GB}
    d = done(out, "pilot-oracle")
    oh = P["oracle_hands"]
    arms["pilot-oracle"] = {"hands": oh, "cpu_s": d["cpu_seconds"],
                            "cpu_s_a_hand": d["cpu_seconds"] / oh, "peak_gb": d["peak_bytes"] / GB}
    n1 = json.load(open(os.path.join(out, "pilot-notes.json")))
    arms["pilot-notes"] = {"books_read": (n1.get("pooled") or {}).get("books")
                           if isinstance(n1, dict) else None,
                           "keys": sorted(n1)[:20] if isinstance(n1, dict) else None}
    for name in ("repro-es-00", "repro-a-00"):
        if not os.path.exists(os.path.join(out, f"{name}.done.json")):
            problems.append(f"{name}: not run")
            continue
        d = done(out, name)
        arms[name] = {"cpu_s": d["cpu_seconds"], "peak_gb": d["peak_bytes"] / GB, "check": d["check"]}
    eq = {n: json.load(open(os.path.join(out, f"{n}.json")))
          for n in ("eq-pilot-lbr6-s", "eq-pilot-arena-s", "eq-pilot-latency")}
    for n, v in eq.items():
        if not (v.get("same") or v.get("same_actions")):
            problems.append(f"{n}: X frozen and empty is not S")

    # The projection at the registered sizes (CPU-hours). compare.py's CPU a hand is X's and
    # S's together; FC-B's two arms (X - B0, S - B0) cost about the same as X - S.
    cph = {tb: tables[tb]["cpu_s_a_hand"] for tb in TABLES}
    h = 3600.0
    lb, ar = arms["pilot-lbr6"]["cpu_s_a_hand"], arms["pilot-arena"]["cpu_s_a_hand"]
    lb0 = arms["pilot-lbr6-x0"]["cpu_s_a_hand"]
    ar0 = arms["pilot-arena-x0"]["cpu_s_a_hand"]
    proj = {
        "development round (3 tables x 3,600 hands)": sum(cph[t] for t in ("stations", "nits", "maniacs")) * 3600 / h,
        "FC-T (7 x 10,800 hands)": sum(cph.values()) * 10800 / h,
        "FC-B (7 x 3,600 hands, two arms)": sum(cph.values()) * 3600 / h,
        "FC-E1 (2,400 deals x 6 streams, X learning)": lb * 2400 * 6 / h,
        "FC-E2 (6 x 1,200 deals duplicate, X frozen; X's solves as the learning stream's)": max(lb, lb0) * 6 * 1200 * 6 / h,
        "FC-A (1,215 deals x 6 streams)": ar * 1215 * 6 / h,
        "FC-A2 (2 fields x 1,215 deals, X 6 streams and S duplicate; training aside)": (ar + ar0) * 2 * 1215 * 6 / h,
        "FC-M oracles (7 x 200,000 hands)": arms["pilot-oracle"]["cpu_s_a_hand"] * 7 * 200000 / h,
        "FC-S (4 runs x 800 decisions, plus L-Wc at the app's threads)": arms["pilot-latency-x0"]["cpu_s_a_decision"] * 800 * 5 / h,
    }
    proj["total"] = sum(proj.values())
    mixed = sum(t["x"].get("mixed", 0) for t in tables.values())
    xdec = sum(t["x"].get("x_decisions", 0) for t in tables.values())
    report = {"arms": arms, "equivalence": eq, "projected_cpu_hours": proj,
              "mixed_share_all_tables": mixed / max(1, xdec), "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True))
    return 1 if problems else 0


P_MAX_STEPS = (0.5, 0.8, 1.0)     # PREREG_FC.md, "The development round"
EPS0_STEPS = (0.02, 0.05, 0.10)


def x_hand_streams(path: str) -> list:
    """dev_compare.py's records split into streams (each ends at an {"end": true} line): each
    stream a list of hands, each hand a list of rounds [street, [lambda, ...]]."""
    streams, cur = [], []
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("end"):
                streams.append(cur)
                cur = []
            else:
                cur.append(rec["rounds"])
    if cur:
        raise ValueError(f"{path}: {len(cur)} hands after the last stream's end")
    return streams


def dev(out: str, rnd: int, repo: str) -> int:
    """The development round's reading (PREREG_FC.md, "The development round", with its
    readings as written there before the round): at stations, nits and maniacs,
    1. X's rounds in the second half of each stations stream (the hands after its middle),
       pooled: if fewer than 5% mix (some commit with λ > 0), raise eps0_bb one step;
    2. a stream's played budget falls when its opponents' budgets at its end sum below their
       start (b_start_bb each): if it falls in more than half the streams at a table, lower
       p_max one step;
    3. X - S at a table (compare.py's judged values, "replayed 6 times", luck-adjusted, base -
       other, the session-unit SE): if x + 2 SE < 0, lower p_max one step.
    p_max goes down one step at most, whichever of 2 and 3 fires."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import compare  # noqa: E402

    problems, tables, cfgs = [], {}, []
    names = sorted(n[:-len(".done.json")] for n in os.listdir(out)
                   if n.startswith(f"dev{rnd}-") and n.endswith(".done.json"))
    for tb in ("stations", "nits", "maniacs"):
        sess = sorted(n for n in names if n.startswith(f"dev{rnd}-{tb}-s"))
        if not sess:
            problems.append(f"{tb}: no session")
            continue
        vals, units, streams, hands = [], [], [], []
        for n in sess:
            r = json.load(open(os.path.join(out, f"{n}.json")))["tables"][tb]
            judged = r["resampled"]
            if len(set(r["sessions"])) != 1:
                problems.append(f"{n}: {len(set(r['sessions']))} sessions in one command")
            vals += [-v for v in judged]   # base - other: X - S
            units += [n] * len(judged)
            streams += r["x_streams"]
            hs = x_hand_streams(os.path.join(out, f"{n}.x_hands.jsonl"))
            if len(hs) != len(r["x_streams"]):
                problems.append(f"{n}: {len(hs)} recorded streams, {len(r['x_streams'])} reports")
            hands += hs
        m, se = compare.summary(vals, units)
        falls = 0
        for st in streams:
            cfg = st["report"]["config"]
            cfgs.append((cfg["p_max"], cfg["eps0_bb"]))
            led = st["report"]["ledgers"]
            start = cfg["b_start_bb"] * len(led)
            end = sum(e["ledger"]["budget_bb"] for e in led)
            falls += end < start
        row = {"sessions": len(sess), "hands": len(vals), "x_minus_s": m, "se_session": se,
               "rule3": m + 2 * se < 0, "streams": len(streams), "budget_falls": falls,
               "rule2": falls > len(streams) / 2,
               "mixed_share_whole_stream": (sum(s["report"]["l3"]["mixed"] for s in streams)
                                            / max(1, sum(s["report"]["l3"]["x_decisions"]
                                                         for s in streams)))}
        if tb == "stations":
            rounds = mixed = 0
            for h in hands:
                for hand in h[len(h) // 2:]:
                    for _street, lambdas in hand:
                        rounds += 1
                        mixed += any(lam > 0 for lam in lambdas)
            row.update(second_half_rounds=rounds, second_half_mixed=mixed,
                       second_half_share=mixed / rounds if rounds else None,
                       rule1=(mixed / rounds < 0.05) if rounds else True)
        tables[tb] = row
    if len(set(cfgs)) != 1:
        problems.append(f"the streams played other constants: {sorted(set(cfgs))}")
    p_max, eps0 = cfgs[0] if cfgs else (None, None)
    change = {}
    if tables.get("stations", {}).get("rule1"):
        i = EPS0_STEPS.index(eps0)
        change["eps0_bb"] = EPS0_STEPS[min(i + 1, len(EPS0_STEPS) - 1)]
    if any(t.get("rule2") or t.get("rule3") for t in tables.values()):
        i = P_MAX_STEPS.index(p_max)
        change["p_max"] = P_MAX_STEPS[max(i - 1, 0)]
    change = {k: v for k, v in change.items() if v != {"eps0_bb": eps0, "p_max": p_max}[k]}
    report = {"round": rnd, "played": {"p_max": p_max, "eps0_bb": eps0}, "tables": tables,
              "change": change, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True))
    return 1 if problems else 0


def sessions_of(out: str, prefix: str, table: str) -> list:
    """compare.py's saved tables of a step's sessions at a table, in session order."""
    names = sorted((n[:-len(".done.json")] for n in os.listdir(out)
                    if n.startswith(f"{prefix}-{table}-s") and n.endswith(".done.json")),
                   key=lambda n: int(n.rsplit("-s", 1)[1]))
    return [(n, json.load(open(os.path.join(out, f"{n}.json")))["tables"][table]) for n in names]


def ledger_totals(streams) -> dict:
    """The end ledgers summed by opponent id (each stream's book is its own)."""
    out: dict = {}
    for st in streams:
        for e in st["report"]["ledgers"]:
            acc = out.setdefault(e["id"], {"streams": 0})
            acc["streams"] += 1
            for k, v in e["ledger"].items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    acc[k] = acc.get(k, 0) + v
                elif isinstance(v, dict):
                    for k2, v2 in v.items():
                        if isinstance(v2, (int, float)) and not isinstance(v2, bool):
                            acc[f"{k}.{k2}"] = acc.get(f"{k}.{k2}", 0) + v2
    return out


STREETS = ("preflop", "flop", "turn", "river")


def quantile(xs, q: float):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, math.ceil(len(xs) * q) - 1))] if xs else None


def also_reported(paths, streams) -> dict:
    """PREREG_FC.md's "also reported" from dev_compare.py's hand records (each hand's "detail":
    X's round reports as X gave them, one an opponent and round): X's rounds by street, the
    share exploited (a commit with lambda > 0), lambda over the commits, the charges under the
    played and the shadow ledger, D by street (the measured commits), the gifts by street,
    those played and those not read; and the blueprint's off-tree share from the stream
    reports."""
    acc: dict = {}
    for p in paths:
        with open(p) as f:
            for line in f:
                for rd in json.loads(line).get("detail", []):
                    a = acc.setdefault(STREETS[rd["street"]], {
                        "rounds": 0, "commits": 0, "restricted_commits": 0, "exploited": 0,
                        "lambdas": [], "charge_bb": 0.0, "shadow_charge_bb": 0.0, "d": [],
                        "gifts_bb": 0.0, "gifts": 0, "gifts_played_bb": 0.0, "gifts_missed": 0})
                    a["rounds"] += 1
                    a["commits"] += rd["commits"]
                    a["restricted_commits"] += rd["restricted_commits"]
                    a["exploited"] += any(x > 0 for x in rd["lambda"])
                    a["lambdas"] += rd["lambda"]
                    a["charge_bb"] += rd["charge_bb"]
                    a["shadow_charge_bb"] += rd["shadow_charge_bb"]
                    a["d"] += [d for d, m in zip(rd["d_bb"], rd["measured"]) if m]
                    a["gifts_bb"] += sum(rd["gifts_bb"])
                    a["gifts"] += len(rd["gifts_bb"])
                    a["gifts_played_bb"] += rd["gifts_played_bb"]
                    a["gifts_missed"] += rd["gifts_missed"]
    by = {}
    for street, a in acc.items():
        lam, d = a.pop("lambdas"), a.pop("d")
        a["exploited_share"] = a["exploited"] / a["rounds"] if a["rounds"] else None
        a["lambda_mean"] = sum(lam) / len(lam) if lam else None
        a["lambda_p95"] = quantile(lam, 0.95)
        a["lambda_max"] = max(lam) if lam else None
        a["d_measured"] = {"n": len(d), "mean_bb": sum(d) / len(d) if d else None,
                           "p95_bb": quantile(d, 0.95), "max_bb": max(d) if d else None}
        by[street] = a
    bd = sum(s["report"]["s"].get("blueprint_decisions", 0) for s in streams)
    off = sum(s["report"]["s"].get("blueprint_off_tree_share", 0.0)
              * s["report"]["s"].get("blueprint_decisions", 0) for s in streams)
    return {"by_street": by, "blueprint_off_tree_share": off / bd if bd else None,
            "recorded_files": len(paths)}


def t_reading(out: str, repo: str, prefix: str = "t", decks: int = 300) -> int:
    """FC-T (PREREG_FC.md, "The conditions"): X - S at each training table and pooled over
    them, compare.py's judged values ("replayed 6 times", luck-adjusted) as base - other, the
    session the unit. Stop if the pooled z < -2 (x/SE as z under t with sessions - 1 degrees
    of freedom) or a table's z < -2.5 on the deck-unit SE (approximate with six sessions).
    Beside: the learning curve (X - S by hands into the stream, blocks of 50), M1-6, X's
    counts and the ledgers by bot, the hands X couldn't learn."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import compare  # noqa: E402

    problems, stops, per = [], [], {}
    all_v, all_s = [], []
    curve: dict = {}
    for tb in TABLES:
        runs = sessions_of(out, prefix, tb)
        if not runs:
            problems.append(f"{tb}: no session")
            continue
        vals, su, du, streams = [], [], [], []
        for n, r in runs:
            v = [-x for x in r["resampled"]]
            if any(x != x for x in v):
                problems.append(f"{n}: a judged value is NaN")
            vals += v
            su += [(tb, n)] * len(v)
            du += [(tb, d) for d in r["decks"]]
            streams += r["x_streams"]
            for x, d in zip(v, r["decks"]):
                curve.setdefault((d % decks) // 50, []).append((x, (tb, n)))
        m, se = compare.summary(vals, su)
        _, se_d = compare.summary(vals, du)
        z_d = m / se_d if se_d > 0 else 0.0
        c = x_counts(s["report"] for s in streams)
        recs = [os.path.join(out, f"{n}.x_hands.jsonl") for n, _ in runs]
        recs = [p for p in recs if os.path.exists(p)]
        per[tb] = {"also": also_reported(recs, streams),
                   "sessions": len(runs), "hands": len(vals), "x_minus_s": m, "se_session": se,
                   "se_deck": se_d, "z_deck_approx": z_d, "x": c,
                   "mixed_share": c.get("mixed", 0) / max(1, c.get("x_decisions", 0)),
                   "unobserved": sum(s["unobserved"] for s in streams),
                   "m1": compare.m1_summary(streams), "ledgers": ledger_totals(streams),
                   "unreplayable": sum((r["agent"] or {}).get("unreplayable", 0) for _, r in runs)}
        if z_d < -2.5:
            stops.append(f"{tb}: z {z_d:+.2f} on the deck-unit SE (< -2.5)")
        all_v += vals
        all_s += su
    pooled = None
    if all_v:
        m, se = compare.summary(all_v, all_s)
        g = len(set(all_s))
        t_ = m / se if se > 0 else 0.0
        z = compare.t_as_z(t_, g - 1) if g > 1 else 0.0
        pooled = {"x_minus_s": m, "se_session": se, "sessions": g, "x_over_se": t_,
                  "z_under_t": z}
        if z < -2:
            stops.append(f"pooled: z {z:+.2f} under t({g - 1}) (< -2)")
    blocks = {}
    for b, xs in sorted(curve.items()):
        m, se = compare.summary([x for x, _ in xs], [u for _, u in xs])
        blocks[f"{50 * b}-{50 * b + 49}"] = {"x_minus_s": m, "se_session": se, "hands": len(xs)}
    report = {"tables": per, "pooled": pooled, "learning_curve": blocks, "stop": stops,
              "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True, default=str))
    return 1 if problems or stops else 0


TE = 20.0   # Te, bb/100 (provisional, as S1b's)


def lbr6_x_counts(out: str, names) -> dict:
    reps = []
    for n in names:
        reps += lbr6_x_reports(json.load(open(os.path.join(out, f"{n}.json"))))
    return x_counts(reps)


def e_reading(out: str, repo: str, step: str, shards_n: int, deals: int) -> int:
    """FC-E1 (step e1) and FC-E2 (step e2): LBR6-wide-T against X minus against S (S_pf),
    paired by deal with S played fresh in duplicate on the same deals (e-s-NN; E2's are E1's
    first shards), all-in equity judged (actual and A6 beside), in bb/100 a hand. E1: each
    shard's six rotations (one hand a deal each, a learning X) are the deal's six hands,
    against S's six replays. E2: duplicate against duplicate, each
    bait and arm. Stop if Δ + 1.96 SE >= Te (20): E1's Δ, E2 (a)'s for any bait."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import shards as sh  # noqa: E402

    problems, stops, arms = [], [], {}
    s_deals = sh.read_lbr6_rows([os.path.join(out, f"e-s-{k:02d}.csv") for k in range(shards_n)])
    if step == "e1":
        groups = {"e1": None}
    else:
        groups = {f"{tb}-{arm}": (tb, arm) for tb in ("stations", "nits", "maniacs")
                  for arm in ("a", "b")}
    for label in groups:
        if step == "e1":
            per_r = [sh.read_lbr6_rows([os.path.join(out, f"e1-{k:02d}-r{r}.csv")
                                        for k in range(shards_n)]) for r in range(6)]
            x_deals = []
            for d in range(len(per_r[0])):
                rows = [p[d] for p in per_r]
                if any(rw["hands"] != 1 for rw in rows):
                    problems.append(f"e1 deal {d}: a rotation with {[rw['hands'] for rw in rows]} hands")
                x_deals.append({k: sum(rw[k] for rw in rows) for k in sh.LBR6_FIELDS})
            names = [f"e1-{k:02d}-r{r}" for k in range(shards_n) for r in range(6)]
        else:
            names = [f"e2-{label}-{k:02d}" for k in range(shards_n)]
            x_deals = sh.read_lbr6_rows([os.path.join(out, f"{n}.csv") for n in names])
        if len(x_deals) != len(s_deals) or any(a["hands"] != b["hands"]
                                               for a, b in zip(x_deals, s_deals)):
            problems.append(f"{label}: {len(x_deals)} deals against S's {len(s_deals)}, "
                            "or another number of hands")
            continue
        diff = {k: sh.figure([a[k] / a["hands"] - b[k] / b["hands"]
                              for a, b in zip(x_deals, s_deals)])
                for k in ("all_in_equity", "actual", "a6")}
        row = {"deals": len(x_deals), "delta": diff, "against_x": sh.lbr6_figures(x_deals),
               "x": lbr6_x_counts(out, names)}
        d = diff["all_in_equity"]
        judged = step == "e1" or label.endswith("-a")
        if judged and d["se"] is not None and d["bb100"] + 1.96 * d["se"] >= TE:
            stops.append(f"{label}: Δ {d['bb100']:+.1f} + 1.96 x {d['se']:.1f} >= {TE}")
        arms[label] = row
    report = {"step": step, "against_s_pf": sh.lbr6_figures(s_deals), "arms": arms,
              "stop": stops, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True, default=str))
    return 1 if problems or stops else 0


def arena_pairs(sh, x_paths, s_paths) -> tuple:
    """X's rows (one rotation a file) and S's (duplicate) paired by deal and rotation: the
    per-deal means over the rotations of X - S, 'main' (all-in equity) and 'aivat'."""
    xs, ss = {}, {}
    for p in x_paths:
        for rw in sh.read_arena_rows(p)[1]:
            xs[(int(rw["deal"]), int(rw["rotation"]))] = rw
    for p in s_paths:
        for rw in sh.read_arena_rows(p)[1]:
            ss[(int(rw["deal"]), int(rw["rotation"]))] = rw
    missing = sorted(set(xs) ^ set(ss))
    by_deal: dict = {}
    for key in sorted(set(xs) & set(ss)):
        by_deal.setdefault(key[0], []).append((xs[key]["main"] - ss[key]["main"],
                                               xs[key]["aivat"] - ss[key]["aivat"]))
    main = [sum(a for a, _ in v) / len(v) for v in by_deal.values()]
    aivat = [sum(b for _, b in v) / len(v) for v in by_deal.values()]
    return sh.figure(main), sh.figure(aivat), len(by_deal), missing


def arena_x_counts(out: str, names) -> dict:
    """X's counts from table-match's stdout lines (other_seats' l3)."""
    reps = []
    for n in names:
        line = open(os.path.join(out, f"{n}.out")).read().strip().splitlines()[-1]
        for seat in json.loads(line).get("other_seats", []):
            if "l3" in seat:
                reps.append(seat)
    return x_counts(reps)


def mean_se(v) -> dict:
    """The mean over streams, its SE and the total."""
    m = sum(v) / len(v)
    se = (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5 if len(v) > 1 else None
    return {"streams": len(v), "mean": m, "se": se, "total": sum(v)}


def arena_ledgers(out: str, name: str) -> dict:
    """X's ledgers over the field at the end of one stream (table-match's stdout line): the
    gifts it credits the opponents, the risk it charged and the budget left, summed, bb."""
    line = open(os.path.join(out, f"{name}.out")).read().strip().splitlines()[-1]
    total = {"gifts_bb": 0.0, "risk_bb": 0.0, "budget_bb": 0.0}
    for seat in json.loads(line).get("other_seats", []):
        for led in seat.get("ledgers", []):
            for k in total:
                total[k] += led["ledger"][k]
    return total


def a_reading(out: str, repo: str, step: str, shards_n: int) -> int:
    """FC-A (step a: five R) and FC-A2 (step a2: lab_t's field and the k20 file's): X at one
    seat among five, each rotation one stream, minus S there (played fresh in duplicate),
    paired by deal and rotation, the deal the unit; 'main' (all-in equity)
    judged, 'aivat' beside (not validated for search agents). Stop if |x| > 2.5 SE, or the
    book restricts more than 5% of X's commits against the field (restricted_segments /
    segments: the material classes it finds, where σ* is the field's own play or near it).
    X's ledgers over the streams are reported beside (Amendment 2 reads the gifts against the
    field's real mistakes, which a replay measures: fc/diag/gifts.py)."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import shards as sh  # noqa: E402

    problems, stops, fields = [], [], {}
    labels = ["a"] if step == "a" else ["a2-t", "a2-k20"]
    for label in labels:
        x_name = "a" if step == "a" else f"{label}-x"
        xn = [f"{x_name}-{k:02d}-r{r}" for k in range(shards_n) for r in range(6)]
        s_paths = [os.path.join(out, f"{label}-s-{k:02d}.rows") for k in range(shards_n)]
        main, aivat, deals, missing = arena_pairs(
            sh, [os.path.join(out, f"{n}.rows") for n in xn], s_paths)
        if missing:
            problems.append(f"{label}: {len(missing)} (deal, rotation) unpaired, e.g. {missing[:3]}")
        c = arena_x_counts(out, xn)
        share = c.get("restricted_segments", 0) / max(1, c.get("segments", 0))
        ledgers = [arena_ledgers(out, n) for n in xn]
        per_stream = []
        for n in xn:
            cs = arena_x_counts(out, [n])
            per_stream.append(cs.get("restricted_segments", 0) / max(1, cs.get("segments", 0)))
        fields[label] = {"deals": deals, "x_minus_s_main": main, "x_minus_s_aivat": aivat,
                         "x": c, "restricted_share": share,
                         "restricted_share_by_stream": per_stream,
                         "ledgers": {k: mean_se([led[k] for led in ledgers])
                                     for k in ("gifts_bb", "risk_bb", "budget_bb")}}
        if main["se"] and abs(main["bb100"]) > 2.5 * main["se"]:
            stops.append(f"{label}: |{main['bb100']:+.1f}| > 2.5 x {main['se']:.1f}")
        if share > 0.05:
            stops.append(f"{label}: the book restricts {100 * share:.1f}% of X's commits (> 5%)")
    report = {"step": step, "fields": fields, "stop": stops, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True, default=str))
    return 1 if problems or stops else 0


def b_reading(out: str, repo: str) -> int:
    """FC-B (reported): X - B0 and S - B0 at each training table and pooled, compare.py's
    judged values as base - other, the session the unit; and their difference beside."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import compare  # noqa: E402

    arms, problems = {}, []
    for arm in ("b-x", "b-s"):
        per, all_v, all_u = {}, [], []
        for tb in TABLES:
            runs = sessions_of(out, arm, tb)
            if not runs:
                problems.append(f"{arm} {tb}: no session")
                continue
            v, u = [], []
            for n, r in runs:
                v += [-x for x in r["resampled"]]
                u += [(tb, n)] * len(r["resampled"])
            m, se = compare.summary(v, u)
            per[tb] = {"sessions": len(runs), "hands": len(v), "minus_b0": m, "se_session": se}
            all_v += v
            all_u += u
        m, se = compare.summary(all_v, all_u) if all_v else (None, None)
        arms[arm] = {"tables": per, "pooled": {"minus_b0": m, "se_session": se,
                                               "sessions": len(set(all_u))}}
    report = {"arms": arms, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True))
    return 1 if problems else 0


def m_reading(out: str, repo: str) -> int:
    """FC-M (reported): M1-6 over every FC-T stream by bot (the ids name a table's seat, so a
    bot is one table's) and pooled, and by table; N1-6 as tools/l3_notes.py compare wrote it
    (m-notes)."""
    sys.path.insert(0, os.path.join(repo, "tools"))
    import compare  # noqa: E402

    problems, by_table, every = [], {}, []
    for tb in TABLES:
        streams = [s for _, r in sessions_of(out, "t", tb) for s in r["x_streams"]]
        if not streams:
            problems.append(f"{tb}: no FC-T stream")
            continue
        by_table[tb] = compare.m1_summary(streams)
        every += streams
    n1_path = os.path.join(out, "m-notes.json")
    n1 = json.load(open(n1_path)) if os.path.exists(n1_path) else None
    if n1 is None:
        problems.append("m-notes.json missing")
    report = {"m1": {"all_tables": compare.m1_summary(every), "tables": by_table},
              "n1": n1, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True, default=str))
    return 1 if problems else 0


def percentiles(xs) -> dict:
    xs = sorted(xs)
    if not xs:
        return {}
    rank = lambda p: xs[min(len(xs) - 1, max(0, -(-len(xs) * p // 100) - 1))]  # noqa: E731
    return {"n": len(xs), "p50": rank(50), "p95": rank(95), "p99": rank(99), "max": xs[-1],
            "mean": sum(xs) / len(xs)}


def s_reading(out: str) -> int:
    """FC-S (reported): DESIGN 8's runs on both sets: each run's times (p50, p95, p99, worst,
    by street and pot type as the harness groups them), fallbacks by cause and deadline
    violations; X's counts (its solves, the clock's skips, the rounds it mixed or restricted);
    L-0's actions against L-S's (must be equal); the time X adds to S on the same decision
    (L-0, L-W), paired; for L-Wc the share of X's restricted commits whose X solve ran."""
    problems, runs = [], {}
    for sn in ("1", "2"):
        ms = {}
        for tag in ("ls", "l0", "lw", "lwc1", "lwc4"):
            name = f"s{sn}-{tag}"
            rep = json.load(open(os.path.join(out, f"{name}.json")))
            ms[tag] = json.load(open(os.path.join(out, f"{name}.ms.json")))
            seat = next(iter(rep["seats"].values()), {}) if rep.get("seats") else {}
            g = rep["groups"]
            runs[name] = {"all": g["all"],
                          "by": {k: {f: g[k][f] for f in ("n", "median_ms", "p95_ms", "p99_ms",
                                                         "max_ms", "fallbacks")}
                                 for k in g if k != "all"},
                          "x": seat.get("l3"), "s": seat.get("s"), "threads": seat.get("threads"),
                          "clock_ms": seat.get("clock_ms")}
            if g["all"].get("deadline_violations"):
                problems.append(f"{name}: {g['all']['deadline_violations']} deadline violations")
        acts = {t: [(r["id"], r["source"], r["action"]) for r in ms[t]] for t in ("ls", "l0")}
        runs[f"s{sn}-l0"]["actions_equal_l_s"] = acts["ls"] == acts["l0"]
        if acts["ls"] != acts["l0"]:
            problems.append(f"set {sn}: L-0's actions differ from L-S's")
        s_by = {r["id"]: r for r in ms["ls"]}
        for tag in ("l0", "lw"):
            added = [r["ms"] - s_by[r["id"]]["ms"] for r in ms[tag] if r["id"] in s_by]
            runs[f"s{sn}-{tag}"]["added_ms_paired"] = percentiles(added)
        for tag in ("lwc1", "lwc4"):
            x = runs[f"s{sn}-{tag}"]["x"] or {}
            r_ = x.get("restricted_segments", 0)
            runs[f"s{sn}-{tag}"]["x_solve_ran_share"] = (
                (r_ - x.get("l3_skipped_clock", 0)) / r_ if r_ else None)
    report = {"runs": runs, "problems": problems}
    print(json.dumps(report, indent=1, sort_keys=True))
    return 1 if problems else 0


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "b":
        return b_reading(sys.argv[2], sys.argv[3])
    if len(sys.argv) == 4 and sys.argv[1] == "m":
        return m_reading(sys.argv[2], sys.argv[3])
    if len(sys.argv) == 3 and sys.argv[1] == "s":
        return s_reading(sys.argv[2])
    if len(sys.argv) == 6 and sys.argv[1] in ("e1", "e2"):
        return e_reading(sys.argv[2], sys.argv[3], sys.argv[1], int(sys.argv[4]),
                         int(sys.argv[5]))
    if len(sys.argv) == 5 and sys.argv[1] in ("a", "a2"):
        return a_reading(sys.argv[2], sys.argv[3], sys.argv[1], int(sys.argv[4]))
    if len(sys.argv) == 3 and sys.argv[1] == "pilot":
        return pilot(sys.argv[2])
    if len(sys.argv) == 5 and sys.argv[1] == "dev":
        return dev(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    if len(sys.argv) == 4 and sys.argv[1] == "t":
        return t_reading(sys.argv[2], sys.argv[3])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

"""L3's free check: the readings of run_fc.py's results (docs/research/runs/l3/PREREG_FC.md).

    python read_fc.py pilot OUT     the pilot's reading (JSON on stdout; exit 1 on a problem)
    python read_fc.py dev OUT ROUND REPO   the development round's reading (REPO: the build's checkout)
    python read_fc.py t OUT REPO    FC-T's reading (exit 1 on a stop or a problem)

The pilot reads no result (no difference between X and S): it measures the CPU a hand of each
arm and the memory, the share of X's rounds that mix, that every host ran end to end, and from
those the CPU each condition would take at its registered size. The sizes are then kept or
shrunk in PREREG_FC.md (never grown), the reason written there.
"""
from __future__ import annotations

import json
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
    arms["pilot-notes"] = {"books_read": n1.get("books") if isinstance(n1, dict) else None,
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
        per[tb] = {"sessions": len(runs), "hands": len(vals), "x_minus_s": m, "se_session": se,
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


def main() -> int:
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

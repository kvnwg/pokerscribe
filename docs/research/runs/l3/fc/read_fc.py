"""L3's free check: the readings of run_fc.py's results (docs/research/runs/l3/PREREG_FC.md).

    python read_fc.py pilot OUT     the pilot's reading (JSON on stdout; exit 1 on a problem)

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


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("pilot",):
        print(__doc__, file=sys.stderr)
        return 2
    return pilot(sys.argv[2])


if __name__ == "__main__":
    sys.exit(main())

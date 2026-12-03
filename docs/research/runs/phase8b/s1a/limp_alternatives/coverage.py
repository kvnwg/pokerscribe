"""What the cheap trees would cover, from limp_tables.py's tags (LIMP_ALTERNATIVES.md, section 3).

    python coverage.py RUN.json [RUN.json ...] [--json out.json]

Reads original-table runs (`--twin none`); every hand's tag comes from the base's play before
the agent's first action, so it is the same whichever agent is compared. Per table and over all
of them:

- class A's share (a bot limped before the agent's first action), and its hands by the number
  of limpers (1, 2, 3 or more);
- the limpers' positions;
- the class-A hands a restricted tree reads right in full: every limp before the agent is on
  the tree (`first_in`: one limper; `limited:SEATS:MOST`: at most MOST limpers, each from SEATS);
- the class-A hands where part (c)'s two-player preflop search could act (some preflop decision
  with two players left), and those where the agent's first decision already has two;
- the class-A hands that reach the flop two-handed (where a heads-up blueprint could be reused);
- each agent's own limps (the other variant's tags), when the runs hold them.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict

RULES = {
    "first_in": (None, 1),
    "limited:all:2": (None, 2),
    "limited:all:3": (None, 3),
    "limited:btn+sb:1": ({"BTN", "SB"}, 1),
    "limited:btn+sb+co:1": ({"BTN", "SB", "CO"}, 1),
    "limited:btn+sb+co:2": ({"BTN", "SB", "CO"}, 2),
    "limited:btn+sb+hj+co:1": ({"BTN", "SB", "CO", "HJ"}, 1),
}


def covered(tag, seats, most):
    limps = tag["limps"]
    return len(limps) <= most and all(seats is None or pos in seats for pos, _ in limps)


def table_stats(tags, other_tags=None):
    n = len(tags)
    a = [t for t in tags if t["limpers"] + t["replaced"] >= 1]
    na = len(a) or 1
    by_count = Counter(min(t["limpers"] + t["replaced"], 3) for t in a)
    pos = Counter(p for t in a for p, _ in t["limps"])
    nlimps = sum(pos.values()) or 1
    out = {
        "hands": n,
        "A": len(a),
        "A_share": len(a) / n,
        "A_by_limpers": {"1": by_count[1] / na, "2": by_count[2] / na, "3+": by_count[3] / na},
        "limper_positions": {p: c / nlimps for p, c in sorted(pos.items())},
        "covered": {r: sum(covered(t, s, m) for t in a) / na for r, (s, m) in RULES.items()},
        "two_player_preflop": sum(bool(t["pot_of_two_preflop"]) for t in a) / na,
        "two_at_first_decision": sum(t["players_at_first"] == 2 for t in a) / na,
        "flop_heads_up": sum(t["flop_players"] == 2 for t in a) / na,
        "flop_seen": sum(t["flop_players"] is not None for t in a) / na,
        "own_limps_base": sum(bool(t["own_limp"]) for t in tags),
    }
    if other_tags is not None:
        out["own_limps_other"] = sum(bool(t["own_limp"]) for t in other_tags)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    per = {}
    all_tags = []
    own_other = defaultdict(int)
    for path in a.runs:
        run = json.load(open(path))
        assert run["args"]["twin"] == "none", f"{path}: coverage reads original tables only"
        for table, row in run["tables"].items():
            tags = row["per_hand"]["tags"]
            other = row["per_hand"].get("other_tags")
            per[table] = table_stats(tags, other)
            all_tags += tags
            if other is not None:
                own_other[table] = per[table]["own_limps_other"]
    pooled = table_stats(all_tags)
    pooled["own_limps_other"] = sum(own_other.values())
    result = {"tables": per, "pooled": pooled}

    def pct(x):
        return f"{100 * x:5.1f}%"

    print(f"{'table':9s} {'A':>6s} {'1':>6s} {'2':>6s} {'3+':>6s} {'2-pl pf':>8s} {'flop HU':>8s} "
          f"{'2 at 1st':>8s} {'first_in':>8s} {'btn+sb:1':>8s} {'co:1':>6s} {'hj:1':>6s} own(base/other)")
    for name, s in list(per.items()) + [("ALL", pooled)]:
        c = s["covered"]
        print(f"{name:9s} {pct(s['A_share'])} {pct(s['A_by_limpers']['1'])} {pct(s['A_by_limpers']['2'])} "
              f"{pct(s['A_by_limpers']['3+'])} {pct(s['two_player_preflop']):>8s} {pct(s['flop_heads_up']):>8s} "
              f"{pct(s['two_at_first_decision']):>8s} "
              f"{pct(c['first_in']):>8s} {pct(c['limited:btn+sb:1']):>8s} {pct(c['limited:btn+sb+co:1'])} "
              f"{pct(c['limited:btn+sb+hj+co:1'])} {s['own_limps_base']}/{s.get('own_limps_other', '-')}")
    print("limper positions (all tables):", {p: round(100 * v, 1) for p, v in pooled["limper_positions"].items()})
    print("covered (all tables):", {r: round(100 * v, 1) for r, v in pooled["covered"].items()})
    if a.json:
        with open(a.json, "w") as f:
            json.dump(result, f, indent=1)


if __name__ == "__main__":
    main()

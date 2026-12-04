"""Where N (read=never-all-in) changes the reading: the training tables' raise sizes against
six-lean, counted at $0 (the salvage review, docs/research/runs/phase8b/s1a/SALVAGE.md, N).

    python docs/research/runs/phase8b/s1a/salvage/raise_sizes.py [HANDS] > raise_sizes.txt

The bots of the seven training tables (tools/simulate.py, TUNING_TABLES, never the held-out
ones) play HANDS hands a table (2,000) on seeds 1,301,801 + i (table i of TUNING_TABLES,
allocation s1a-salvage-raise-sizes), even 100 big blind stacks, a tag bot standing in for the
agent in seat 0. Every raise of seats 1 to 5 is placed on six-lean's menu (abstract_game,
TableMenus::by_name): the street, the raise level (raises before it this street, plus one
before the flop after a limp by anyone but the small blind, which six-lean reads as its open),
the players still in, the small blind's own opens. Then, as blueprint::TableBlueprint::read:

- a real all-in: read as the menu's all-in by every rule;
- a raise at a level whose menu is all in only: read as all-in by every rule (N can't change it);
- a raise at a level with no raise (the third multiway flop level): off the tree;
- a raise at or under the largest other raise of the menu (as pot shares): read the same way with
  and without N;
- a raise above it, not all in: N fires. Without N the reading mixes the largest other raise
  and the all-in (pseudo-harmonic, p_ai below); with N it is the largest other raise.
  `commits` is the near-all-in rule's test (blueprint::commits: at most a quarter of the pot
  behind once one player calls).

The pot shares are taken on the real state: the reader takes the menu's on the abstract state,
which differs where earlier raises were off the menu's sizes, so the split near the boundary is
approximate (the free check's counts, read by the real reader, are the exact frequencies).
Only the standard library and tools/simulate.py.
"""
import os
import random
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[os.pardir] * 6))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, ROOT)
import simulate  # noqa: E402

FIRST_SEED = 1301801
STANDIN = "tag"
NEAR_ALL_IN_BEHIND = 0.25  # blueprint::NEAR_ALL_IN_BEHIND

# six-lean (abstract_game::TableMenus::by_name): ("x", t) is t times the bet faced, ("p", f)
# f of the pot, "ai" all in
PRE = [[("x", 2.5), "ai"], [("x", 3.0), "ai"], [("x", 2.25), "ai"], ["ai"]]
SB_OPEN = [("x", 3.0), "ai"]
HU = {1: [[("p", 0.33), ("p", 0.75), ("p", 1.5), "ai"], [("p", 0.75), "ai"], ["ai"]],
      2: [[("p", 0.5), ("p", 1.0), ("p", 1.5), "ai"], [("p", 0.75), "ai"], ["ai"]]}
HU[3] = HU[2]
MW = {1: [[("p", 0.5), "ai"], ["ai"], []], 2: [[("p", 0.66), "ai"], ["ai"], []]}
MW[3] = MW[2]


def menu(street, level, in_hand, sb_unopened):
    if street == 0:
        if sb_unopened:
            return SB_OPEN
        return PRE[min(level, len(PRE) - 1)]
    lists = HU[street] if in_hand <= 2 else MW[street]
    return lists[min(level, len(lists) - 1)]


def pseudo_harmonic_low(a, b, x):
    """The probability of the smaller size a, for a <= x <= b (as pot shares)."""
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return (b - x) * (1 + a) / ((b - a) * (1 + x))


class Recorder:
    """Follows each hand on the real table and, before the flop, on six-lean's tree as N reads
    it (every raise that isn't all in at a level with another raise is the menu's raise, a limp
    by anyone but the small blind is the open), so the menu's raise is a pot share of the
    abstract state, as TableBlueprint::read takes it."""

    def __init__(self):
        self.rows = []
        self.hand = None

    def start(self, table, button, n):
        sb, bb = simulate.blind_seats(button, n)
        abs_bet = [0.0] * n
        abs_bet[sb], abs_bet[bb] = simulate.SB, simulate.BB
        self.hand = {"table": table, "sb": sb, "street": -1, "raises": 0, "level": 0, "limp_shift": False,
                     "abs_cur": simulate.BB, "abs_bet": abs_bet, "ai_line": False}

    def before(self, h, i, kind, to):
        st = {0: 0, 3: 1, 4: 2, 5: 3}[len(h.board)]
        hs = self.hand
        if st != hs["street"]:
            hs.update(street=st, raises=0)
            if st > 0:
                hs["level"] = 0
        s = h.seats[i]
        return {"i": i, "street": st, "current": h.current, "bet": s.bet, "stack": s.stack, "pot": h.pot,
                "in_hand": len(h.active()), "level": hs["level"] if st == 0 else hs["raises"],
                "sb_unopened": st == 0 and i == hs["sb"] and hs["level"] == 0,
                "abs_cur": hs["abs_cur"], "abs_pot": sum(hs["abs_bet"]), "abs_bet_i": hs["abs_bet"][i],
                "limp_shift": hs["limp_shift"], "ai_line": hs["ai_line"]}

    def after(self, h, i, pre):
        hs = self.hand
        last = h.log[-1]
        st = pre["street"]
        s = h.seats[i]
        if last[1] == "call" and st == 0 and not hs["ai_line"]:
            if hs["level"] == 0 and i != hs["sb"]:
                # six-lean reads a limp by anyone but the small blind as its open
                hs.update(level=1, limp_shift=True, abs_cur=2.5 * simulate.BB)
            hs["abs_bet"][i] = hs["abs_cur"]
        if last[1] != "raise":
            return
        hs["raises"] += 1
        to = last[2]
        cur, bet, stack, pot = pre["current"], pre["bet"], pre["stack"], pre["pot"]
        to_call = cur - bet
        base = pot + to_call
        frac = (to - cur) / base
        total = stack + bet
        ai_frac = (total - cur) / base
        sizes = menu(st, pre["level"], pre["in_hand"], pre["sb_unopened"])
        others = []
        for z in sizes:
            if z == "ai":
                continue
            kind, v = z
            if kind == "x":  # on the abstract state, as the reader takes it
                c, b = pre["abs_cur"], pre["abs_bet_i"]
                others.append((v * c - c) / (pre["abs_pot"] + c - b))
            else:
                others.append(v)
        all_in = s.all_in
        if all_in:
            cls = "real all-in"
        elif st == 0 and pre["ai_line"]:
            cls = "after an all-in read"
        elif not sizes:
            cls = "no raise on the menu"
        elif not others:
            cls = "all-in-only level"
        elif frac <= max(others) + 1e-9:
            cls = "within the menu"
        else:
            cls = "N fires"
        if st == 0:
            hs["level"] += 1
            if cls in ("within the menu", "N fires"):
                kind, v = next(z for z in sizes if z != "ai")
                hs["abs_cur"] = v * pre["abs_cur"]
                hs["abs_bet"][i] = hs["abs_cur"]
            else:
                hs["ai_line"] = True
        if i == 0:
            return  # the stand-in's own raises: N reads only the opponents'
        put = to - bet
        behind = stack - put
        called = pot + put + (to - cur)
        commits = behind <= NEAR_ALL_IN_BEHIND * called + 1e-9
        y = max(others) if others else None
        p_ai = 1.0 - pseudo_harmonic_low(y, ai_frac, frac) if cls == "N fires" else None
        if st == 0:
            if pre["sb_unopened"]:
                spot = "SB open"
            elif pre["limp_shift"]:
                spot = ["", "raise after a limp (read as a 3-bet)", "after a limp, 4-bet level",
                        "after a limp, 5-bet level+"][min(pre["level"], 3)]
            else:
                spot = ["open", "3-bet", "4-bet", "5-bet+"][min(pre["level"], 3)]
        else:
            pot_kind = "HU" if pre["in_hand"] <= 2 else "MW"
            spot = f"{['', 'flop', 'turn', 'river'][st]} {pot_kind} {['bet', 'raise', 're-raise+'][min(pre['level'], 2)]}"
        self.rows.append({"table": hs["table"], "street": st, "spot": spot, "cls": cls, "frac": frac, "y": y,
                          "ai_frac": ai_frac, "commits": commits, "p_ai": p_ai, "to_bb": to / simulate.BB,
                          "behind_bb": behind / simulate.BB, "called_bb": called / simulate.BB, "limp_shift": st == 0 and pre["limp_shift"]})


REC = Recorder()
_act = simulate.act


def act(h, i, kind, to):
    pre = REC.before(h, i, kind, to)
    _act(h, i, kind, to)
    REC.after(h, i, pre)


def standin(h, me, budget_ms, stats):
    s = h.seats[me]
    old = s.style
    s.style = STANDIN
    try:
        return simulate.bot_decide(h, me, h.bot_rng(me, STANDIN_RNG[0]))
    finally:
        s.style = old


STANDIN_RNG = [random.Random(0)]
simulate.act = act
simulate.app_decide = standin


def play(table, seed, hands):
    stats = {"hands": [], "by_pos": defaultdict(list), "by_street": defaultdict(list), "all_in": [],
             "preflop_first": defaultdict(int), "advice": defaultdict(int), "problems": defaultdict(int),
             "examples": []}
    for k in range(hands):
        styles, names = simulate.seating(table, seed, k, 6)
        STANDIN_RNG[0] = random.Random(seed * 1000003 + k)
        REC.start(table, k % 6, 6)
        simulate.play_hand(styles, button=k % 6, seed=seed * 100003 + k, budget_ms=0, depth_bb=100.0,
                           stats=stats, names=names, number=k + 1)


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else float("nan")


def main():
    hands = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    tables = simulate.TUNING_TABLES
    for i, t in enumerate(tables):
        play(t, FIRST_SEED + i, hands)
    rows = REC.rows
    print(f"# Raise sizes against six-lean, {hands} hands a table, seeds {FIRST_SEED} to {FIRST_SEED + len(tables) - 1}")
    print()
    classes = ["real all-in", "all-in-only level", "after an all-in read", "no raise on the menu", "within the menu", "N fires"]
    print("## Each table: the bots' raises by how six-lean reads them (shares of the raises)")
    print()
    print("| table | raises | " + " | ".join(classes) + " | N fires and commits | default reads N's as all-in (sum of p_ai) |")
    print("|---|---:|" + "---:|" * len(classes) + "---:|---:|")
    for t in list(tables) + ["all"]:
        rs = [r for r in rows if t == "all" or r["table"] == t]
        n = len(rs)
        c = defaultdict(int)
        for r in rs:
            c[r["cls"]] += 1
        fires = [r for r in rs if r["cls"] == "N fires"]
        com = sum(1 for r in fires if r["commits"])
        pai = sum(r["p_ai"] for r in fires)
        cells = " | ".join(f"{100 * c[k] / n:.2f}%" for k in classes)
        print(f"| {t} | {n} | {cells} | {100 * com / n:.2f}% | {100 * pai / n:.2f}% |")
    print()
    print("## Where N fires: by spot (all tables)")
    print()
    print("| spot | N fires | share of that spot's raises | median raise (pot shares) | menu's largest other | "
          "raise / largest (10%, 50%, 90%) | median p_ai | commits | median to (bb) |")
    print("|---|---:|---:|---:|---:|---|---:|---:|---:|")
    order = ["open", "SB open", "3-bet", "4-bet", "5-bet+", "raise after a limp (read as a 3-bet)",
             "after a limp, 4-bet level", "after a limp, 5-bet level+"]
    spots = sorted({r["spot"] for r in rows}, key=lambda s: (order.index(s) if s in order else 99, s))
    for sp in spots:
        rs = [r for r in rows if r["spot"] == sp]
        fires = [r for r in rs if r["cls"] == "N fires"]
        if not fires:
            print(f"| {sp} | 0 | 0.0% of {len(rs)} | | | | | | |")
            continue
        ratio = [r["frac"] / r["y"] for r in fires]
        print(f"| {sp} | {len(fires)} | {100 * len(fires) / len(rs):.1f}% of {len(rs)} | "
              f"{statistics.median(r['frac'] for r in fires):.2f} | {statistics.median(r['y'] for r in fires):.2f} | "
              f"{q(ratio, .1):.2f}, {q(ratio, .5):.2f}, {q(ratio, .9):.2f} | "
              f"{statistics.median(r['p_ai'] for r in fires):.2f} | {sum(r['commits'] for r in fires)} | "
              f"{statistics.median(r['to_bb'] for r in fires):.1f} |")
    print()
    print("## N fires: the raise as a multiple of the menu's largest other raise (all tables)")
    print()
    fires = [r for r in rows if r["cls"] == "N fires"]
    edges = [1.0, 1.1, 1.25, 1.5, 2.0, 3.0, 5.0, float("inf")]
    print("| raise / largest | N fires | median p_ai | commits |")
    print("|---|---:|---:|---:|")
    for lo, hi in zip(edges, edges[1:]):
        b = [r for r in fires if lo < r["frac"] / r["y"] <= hi]
        if b:
            print(f"| {lo:g} to {hi:g} | {len(b)} | {statistics.median(r['p_ai'] for r in b):.2f} | "
                  f"{sum(r['commits'] for r in b)} |")
    print()
    print("## Raises at all-in-only levels (read as all in by every rule): what the raiser keeps")
    print()
    print("Off the tree afterwards when the hand goes on (the abstract all-in is called, the real raiser has")
    print("chips behind): N leaves these, and they are most of its remaining off-tree spots at these tables.")
    print()
    print("| table | raises | commit the raiser | behind (bb): 50%, 90% | behind / pot once called: 50%, 90% |")
    print("|---|---:|---:|---|---|")
    for t in list(tables) + ["all"]:
        rs = [r for r in rows if r["cls"] == "all-in-only level" and (t == "all" or r["table"] == t)]
        if not rs:
            print(f"| {t} | 0 | | | |")
            continue
        share = [r["behind_bb"] / r["called_bb"] for r in rs]
        print(f"| {t} | {len(rs)} | {sum(r['commits'] for r in rs)} | {q([r['behind_bb'] for r in rs], .5):.1f}, "
              f"{q([r['behind_bb'] for r in rs], .9):.1f} | {q(share, .5):.3f}, {q(share, .9):.3f} |")
    print()
    print("## Raises after a limp read as the open (six-lean's limp shift), all tables")
    print()
    ls = [r for r in rows if r["limp_shift"]]
    c = defaultdict(int)
    for r in ls:
        c[r["cls"]] += 1
    print(f"{len(ls)} raises; " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))


if __name__ == "__main__":
    main()

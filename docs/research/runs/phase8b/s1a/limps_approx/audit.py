"""Measurement A of S1a's cheap limp handling (pre-registered in experiments.md): how a file
without limps (S64, Mark 3's tree: a limp read as the 2.5bb open) reads the hands where a bot
limped before its first action. Descriptive; no decision rule.

    python audit.py AUDIT.json --strategy 'blueprint:S64.bps?tables=DIR' --out audit_summary.json

AUDIT.json is approx_tables.py's `--audit` output (S64 against itself, nothing replayed). For
each table it reports:

- **Pot, stacks and players at the flop**: the real pot and effective stack (the smaller of the
  agent's chips behind and the largest behind among the others still in) against the abstract
  ones (the abstract line, `Strategy.reading`, replayed on a fresh 100bb hand), SPR both ways,
  players in both ways; by the number of limpers.
- **How each real preflop action was read**: every real action before the flop (the last
  audited decision of each hand, its history beside its abstract line), as (the real action in
  its context, the abstract action in its context), counted.
- **The first limper's range at the flop**, at the agent's first decision on the flop with
  the first limper still in: the range S64 believes that seat has (its own probabilities, at
  the abstract line's states, of each of that seat's abstract actions before the flop, for each
  of the 169 hand classes, times the class's combos; card removal ignored) against the
  limper's real cards: mean preflop percentile both ways, share in the top 15% both ways, and
  the total variation distance between the mean believed distribution and the real classes'
  distribution, beside the TVD sampling alone gives (as many classes drawn from the believed
  distribution itself, 200 draws: mean and 95th percentile); by the limper's position.
- **S64's class-A result by how the hand ended** (preflop, flop, turn, river, showdown): its
  share of class-A hands and its mean result in bb per hand, from the tags.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
for _ in range(6):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import pokerscribe_engine as pe  # noqa: E402

from app.poker import hands  # noqa: E402
from app.poker.ranges import PREFLOP_RANKING, class_combos, preflop_percentile  # noqa: E402

N = 6
STACK = 10000  # the abstract game's chips: 100 a big blind, 100bb
POSITIONS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]
PCT = {c: preflop_percentile(c) for c in PREFLOP_RANKING}
COMBOS = {c: len(class_combos(c)) for c in PREFLOP_RANKING}


def action_of(a):
    """An action from JSON: "fold", "check", "call" or ("raise", to)."""
    return a if isinstance(a, str) else (a[0], int(a[1]))


def replay(line, holes=None, board=None):
    """The abstract hand after `line`, (abstract seat, action) pairs, the button seat 0."""
    kw = {"hole": holes, "board": board} if holes is not None else {"seed": 0}
    st = pe.new_hand([STACK] * N, 50, 100, button=0, **kw)
    for seat, a in line:
        assert st.current_player == seat, (st.current_player, seat, line)
        a = action_of(a)
        if isinstance(a, tuple):
            st.apply(a[0], a[1])
        else:
            st.apply(a)
    return st


def effective(stacks, live, me):
    others = [stacks[j] for j in live if j != me]
    return min(stacks[me], max(others)) if others else stacks[me]


def label(history_upto, seat, action, sb):
    """A real or abstract preflop action in its context: limp, complete, check, fold, open,
    call of an open (cold call), 3-bet, ... by the raises before it."""
    raises = sum(1 for _, _, a, _ in history_upto if a == "raise")
    if action == "raise":
        return ["open", "3-bet", "4-bet"][min(raises, 2)] if raises < 3 else "5-bet+"
    if action == "call":
        if raises == 0:
            return "complete" if seat == sb else "limp"
        return "call " + ["open", "3-bet", "4-bet"][min(raises - 1, 2)]
    return action


def representative(cls):
    """Two cards of the class: a pair in spades and hearts, a suited hand in spades, an
    offsuit hand spades then hearts."""
    a, b = cls[0], cls[1]
    if a == b:
        return [a + "s", b + "h"]
    return [a + "s", b + ("s" if cls.endswith("s") else "h")]


class Beliefs:
    """S64's own probabilities of a seat's abstract preflop actions, by hand class."""

    def __init__(self, name):
        self.strategy = pe.Strategy(name)
        self.cache = {}

    def prob(self, prefix, seat, action):
        """For each class: the chance the strategy takes `action` at the state after `prefix`
        with `seat` (to act) holding the class."""
        key = (tuple((s, json.dumps(a)) for s, a in prefix), seat, json.dumps(action))
        if key in self.cache:
            return self.cache[key]
        want = action_of(action)
        out = {}
        for cls in PREFLOP_RANKING:
            mine = representative(cls)
            rest = [c for c in hands.DECK if c not in mine]
            holes, k = [], 0
            for j in range(N):
                if j == seat:
                    holes.append(mine)
                else:
                    holes.append(rest[k:k + 2])
                    k += 2
            st = replay(prefix, holes, rest[k:k + 5])
            p = 0.0
            for ans, q in self.strategy.probabilities(st):
                ans = ans if isinstance(ans, str) else (ans[0], int(ans[1]) if ans[1] is not None else None)
                if ans == want:
                    p += q
            out[cls] = p
        self.cache[key] = out
        return out

    def range_of(self, line, seat):
        """The seat's believed preflop range along the abstract line (combos times chances)."""
        w = {c: float(COMBOS[c]) for c in PREFLOP_RANKING}
        for j, (s, a) in enumerate(line):
            if s == seat:
                p = self.prob(line[:j], seat, a)
                for c in w:
                    w[c] *= p[c]
        total = sum(w.values())
        return {c: v / total for c, v in w.items()} if total > 0 else None


def quantiles(xs):
    if not xs:
        return None
    xs = sorted(xs)
    q = lambda f: xs[min(len(xs) - 1, int(f * len(xs)))]  # noqa: E731
    return {"n": len(xs), "p25": q(0.25), "median": q(0.5), "p75": q(0.75), "mean": statistics.fmean(xs)}


def audit_table(rows_by_hand, tags, beliefs):
    flop = defaultdict(lambda: defaultdict(list))  # limpers class -> measure -> values
    reads = Counter()
    off_tree = Counter()
    believed = defaultdict(lambda: defaultdict(float))  # limper position -> class -> summed belief
    real = defaultdict(Counter)  # limper position -> class -> count
    pct = defaultdict(lambda: {"believed": [], "real": [], "top15_believed": [], "top15_real": []})
    ended = defaultdict(list)
    for rows, t in zip(rows_by_hand, tags):
        if t["limpers"] < 1:
            continue
        ended[t["ended"]].append(t["net"])
        if not rows:
            continue
        nl = "1" if t["limpers"] == 1 else "2" if t["limpers"] == 2 else "3+"
        for r in rows:
            off_tree[(r["street"], r["node"] is None)] += 1
        # every real preflop action beside how it was read (the hand's last audited decision)
        last = rows[-1]
        sb = (last["button"] + 1) % N
        hist = [tuple(h) for h in last["history"]]
        line = [(s, action_of(a)) for s, a in last["line"]]
        for k, (street, seat, act, amount) in enumerate(hist):
            if street != "preflop":
                break
            real_label = label(hist[:k], seat, act, sb)
            if k >= len(line):
                reads[(real_label, "(not followed)")] += 1
                continue
            a = line[k][1]
            abs_hist = [("preflop", s, x if isinstance(x, str) else "raise", None) for s, x in line[:k]]
            abs_label = label(abs_hist, line[k][0], a if isinstance(a, str) else "raise", 1)
            if isinstance(a, tuple):
                abs_label += f" to {a[1] / 100:g}bb"
            reads[(real_label, abs_label)] += 1
        # the flop: the agent's first decision there
        first_flop = next((r for r in rows if r["street"] == "flop"), None)
        if first_flop is None:
            continue
        me = first_flop["me"]
        live = first_flop["live"]
        # the pot and the stacks as the flop came (bets made on the flop before us added back)
        pot = first_flop["pot"] - sum(first_flop["bets"])
        eff = effective([s + b for s, b in zip(first_flop["stacks"], first_flop["bets"])], live, me)
        flop["all"]["real_pot_bb"].append(pot / 100)
        flop[nl]["real_pot_bb"].append(pot / 100)
        flop["all"]["real_players"].append(len(live))
        flop[nl]["real_players"].append(len(live))
        flop["all"]["real_spr"].append(eff / pot)
        flop[nl]["real_spr"].append(eff / pot)
        line = [(s, action_of(a)) for s, a in first_flop["line"]]
        pre = line[:sum(1 for h in first_flop["history"] if h[0] == "preflop")]
        if first_flop["node"] is None or len(line) < len(first_flop["history"]):
            flop["all"]["off_tree"].append(1)
            continue
        flop["all"]["off_tree"].append(0)
        ab = replay(pre)
        abs_live = [j for j in range(N) if not ab.is_folded(j)]
        abs_me = (me - first_flop["button"]) % N
        abs_pot = ab.pot
        abs_eff = effective(ab.stacks, abs_live, abs_me)
        for key, val in (("abs_pot_bb", abs_pot / 100), ("abs_players", len(abs_live)), ("abs_spr", abs_eff / abs_pot),
                         ("pot_ratio", abs_pot / pot), ("spr_ratio", (abs_eff / abs_pot) / (eff / pot))):
            flop["all"][key].append(val)
            flop[nl][key].append(val)
        # the first limper's range, if still in
        limper = t["limper_seats"][0]
        if limper not in live:
            continue
        idx = next(k for k, h in enumerate(first_flop["history"]) if h[1] == limper)
        abs_seat = line[idx][0]
        belief = beliefs.range_of(pre, abs_seat)
        if belief is None:
            continue
        pos = POSITIONS[(limper - first_flop["button"]) % N]
        cls = hands.preflop_class(t["limper_cards"][0])
        for c, v in belief.items():
            believed[pos][c] += v
            believed["all"][c] += v
        real[pos][cls] += 1
        real["all"][cls] += 1
        for p_ in (pos, "all"):
            pct[p_]["believed"].append(sum(v * PCT[c] for c, v in belief.items()))
            pct[p_]["real"].append(PCT[cls])
            pct[p_]["top15_believed"].append(sum(v for c, v in belief.items() if PCT[c] <= 0.15))
            pct[p_]["top15_real"].append(1.0 if PCT[cls] <= 0.15 else 0.0)
    ranges = {}
    for pos in real:
        m = sum(real[pos].values())
        b = {c: believed[pos][c] / m for c in PREFLOP_RANKING}
        e = {c: real[pos][c] / m for c in PREFLOP_RANKING}
        tvd = 0.5 * sum(abs(b[c] - e[c]) for c in PREFLOP_RANKING)
        # the TVD sampling alone gives: m classes drawn from the believed range itself, 200 times
        rng = random.Random(f"tvd/{pos}/{m}")
        classes, weights = list(b), [b[c] for c in b]
        null = []
        for _ in range(200):
            drawn = Counter(rng.choices(classes, weights, k=m))
            null.append(0.5 * sum(abs(b[c] - drawn[c] / m) for c in PREFLOP_RANKING))
        null.sort()
        ranges[pos] = {"hands": m, "tvd": tvd, "tvd_null_mean": statistics.fmean(null), "tvd_null_p95": null[189],
                       "mean_pct_believed": statistics.fmean(pct[pos]["believed"]),
                       "mean_pct_real": statistics.fmean(pct[pos]["real"]),
                       "top15_believed": statistics.fmean(pct[pos]["top15_believed"]),
                       "top15_real": statistics.fmean(pct[pos]["top15_real"])}
    total_a = sum(len(v) for v in ended.values())
    by_end = {k: {"share": len(v) / total_a, "hands": len(v), "bb_per_hand": statistics.fmean(v)}
              for k, v in sorted(ended.items())}
    return {"flop": {nl: {k: quantiles(v) for k, v in d.items()} for nl, d in flop.items()},
            "reads": [[r, a, c] for (r, a), c in reads.most_common()],
            "decisions": [[s, off, c] for (s, off), c in sorted(off_tree.items())],
            "limper_range": ranges, "class_a_by_end": by_end}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audit")
    ap.add_argument("--strategy", required=True, help="the audited file's name, as in the run")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.audit) as f:
        data = json.load(f)
    beliefs = Beliefs(a.strategy)
    out = {"source": os.path.basename(a.audit), "tables": {}}
    for table, row in data["tables"].items():
        out["tables"][table] = audit_table(row["audit_rows"], row["per_hand"]["tags"], beliefs)
        r = out["tables"][table]
        fl = r["flop"].get("all", {})
        lr = r["limper_range"].get("all", {})
        print(f"{table:9s} flop pot real {fl.get('real_pot_bb', {}).get('median')} abstract "
              f"{fl.get('abs_pot_bb', {}).get('median')} | SPR {fl.get('real_spr', {}).get('median')} vs "
              f"{fl.get('abs_spr', {}).get('median')} | limper TVD {lr.get('tvd')}", flush=True)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

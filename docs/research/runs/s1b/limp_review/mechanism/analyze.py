"""The mechanism review's figures (PREREG.md, section 6), from readings.py's reports and rows.

    python analyze.py --raw DIR [--results DIR] [--what item3,item2,other,tables] [--out-name analysis]
        [--seed 4 --pool 3=results/analysis.json]

Writes results/analysis.json and results/analysis.txt. Units: bb/100 over all of LBR6's hands
with the SE over deals (each deal's chips over its hands, as the diagnosis's analyze.py), all-in
equity; bb a hand for the loss per hand in a cell (the ratio's SE by the delta method over deals).
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
REMEDIES = os.path.join(REPO, "docs", "research", "runs", "s1b", "blueprint2", "limp_remedies", "results",
                        "analysis.json")
sys.path.insert(0, HERE)
import readings as R  # noqa: E402

BIG_BLIND = 100.0  # chips in lbr6's rows
POSITIONS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]
LINE_NAMES = ["no-flop", "sb-limped", "limped", "limp-raised", "raised"]
RANKS = "23456789TJQKA"
ARMS = R.ARMS
RES = os.path.join(HERE, "results")
SEED = 3  # this run's replicate (--seed); EXTRA: other replicates' f_c, pooled in item 2 (--pool)
EXTRA: list = []


# ---------------------------------------------------------------- rows

class Rows:
    """One lbr6 run's per-hand rows (--line-rows with --row-detail)."""

    def __init__(self, path: str):
        with gzip.open(path, "rt") as g:
            lines = g.read().splitlines()
        self.header = lines[0].split(",")
        self.raw = lines[1:]
        col = {k: i for i, k in enumerate(self.header)}
        parts = [r.split(",") for r in self.raw]
        self.deal = np.array([int(p[col["deal"]]) for p in parts])
        self.replay = np.array([int(p[col["replay"]]) for p in parts])
        self.position = np.array([p[col["position"]] for p in parts])
        self.line = np.array([p[col["line"]] for p in parts])
        self.players = np.array([int(p[col["players"]]) for p in parts])
        self.x = np.array([float(p[col["all_in_equity"]]) for p in parts])
        self.hole = [p[col["hole"]] for p in parts]
        self.preflop = [p[col["preflop"]] for p in parts]
        first = self.deal.min()
        self.idx = self.deal - first
        self.n = int(self.idx.max()) + 1
        self.hands = np.bincount(self.idx, minlength=self.n).astype(float)
        assert (self.hands > 0).all(), f"{path}: a deal without hands"

    def key(self):
        return list(zip(self.deal.tolist(), self.replay.tolist()))

    def per_deal(self, mask=None, values=None) -> np.ndarray:
        v = self.x if values is None else values
        if mask is not None:
            v = np.where(mask, v, 0.0)
        return np.bincount(self.idx, weights=v, minlength=self.n) / self.hands

    def first(self, deals: int) -> "Rows":
        """The rows of the first `deals` deals (a run of N deals plays a longer run's first N)."""
        keep = self.idx < deals
        out = object.__new__(Rows)
        out.header = self.header
        out.raw = [r for r, k in zip(self.raw, keep) if k]
        for name in ("deal", "replay", "position", "line", "players", "x", "idx"):
            setattr(out, name, getattr(self, name)[keep])
        out.hole = [h for h, k in zip(self.hole, keep) if k]
        out.preflop = [p for p, k in zip(self.preflop, keep) if k]
        out.n = min(deals, self.n)
        out.hands = self.hands[:out.n]
        return out


def figure(v: np.ndarray) -> list:
    """[bb/100, SE] of per-deal chips a hand."""
    s = 100.0 / BIG_BLIND
    return [float(v.mean() * s), float(v.std(ddof=1) / math.sqrt(len(v)) * s)]


def ratio(v: np.ndarray, n: np.ndarray) -> list:
    """[bb a hand, SE]: chips v over hands n, both per deal (delta method)."""
    tv, tn = v.sum(), n.sum()
    if tn == 0:
        return [float("nan"), float("nan")]
    c = tv / tn
    d = len(v)
    se = math.sqrt(((v - c * n) ** 2).sum() * d / max(d - 1, 1)) / tn
    return [float(c / BIG_BLIND), float(se / BIG_BLIND)]


def z(f: list) -> float:
    return f[0] / f[1] if f[1] and f[1] > 0 else float("nan")


def fmt(f: list, p: int = 2) -> str:
    if f is None or any(map(lambda t: t is None or (isinstance(t, float) and math.isnan(t)), f)):
        return "n/a"
    return f"{f[0]:+.{p}f} ± {f[1]:.{p}f}"


def hand_class(hole: str) -> str:
    r1, s1, r2, s2 = hole[0], hole[1], hole[2], hole[3]
    a, b = sorted((r1, r2), key=RANKS.index, reverse=True)
    if a == b:
        return a + b
    return a + b + ("s" if s1 == s2 else "o")


# ---------------------------------------------------------------- preflop sequences

def moves(seq: str) -> list:
    """[(position, act, to)]: act f, x, c or r; to in bb for r."""
    out = []
    if not seq:
        return out
    for m in seq.split("/"):
        pos, code = m.split(":")
        if code[0] == "r":
            out.append((pos, "r", float(code[1:])))
        else:
            out.append((pos, code, 0.0))
    return out


def state_at(ms: list, me: str):
    """(limpers, raised, index of me's first move or None) before me's first move."""
    limpers, raised = 0, False
    for i, (pos, act, _) in enumerate(ms):
        if pos == me:
            return limpers, raised, i
        if act == "c" and not raised and pos != "SB":
            limpers += 1
        if act == "r":
            raised = True
    return limpers, raised, None


FIRST = {
    "limp-utg": ("open", "UTG"), "limp-hj": ("open", "HJ"), "limp-co": ("open", "CO"),
    "limp-btn": ("open", "BTN"), "overlimp-1": ("over", 1), "overlimp-2": ("over", 2),
    "complete-1": ("complete", 1), "complete-2": ("complete", 2), "bbcheck": ("bbcheck", None),
    "iso-4": ("iso", 4.0), "iso-8": ("iso", 8.0),
}


def first_step(line: str) -> str:
    return line.split("+")[0]


def spot(line: str, me: str, limpers: int, raised: bool) -> bool:
    """force.rs's first-step spot for the seat at `me`."""
    if raised:
        return False
    kind, arg = FIRST[first_step(line)]
    blind = me in ("SB", "BB")
    if kind == "open":
        return me == arg and not blind and limpers == 0
    if kind == "over":
        return not blind and (limpers == 1 if arg == 1 else limpers >= 2)
    if kind == "complete":
        return me == "SB" and (limpers == 1 if arg == 1 else limpers >= 2)
    if kind == "bbcheck":
        return me == "BB" and limpers >= 1
    return limpers >= 1  # iso


def took(line: str, ms: list, pos: str) -> bool:
    """Whether the seat at `pos` took `line` in the sequence (its first move at the first step's
    spot was the line's kind of move; for a two-step line, its second move answered a raise as
    the line does). Isolation raises: below 6bb count as iso-4, from 6bb as iso-8."""
    limpers, raised, i = state_at(ms, pos)
    if i is None or not spot(line, pos, limpers, raised):
        return False
    kind, arg = FIRST[first_step(line)]
    act, to = ms[i][1], ms[i][2]
    if kind == "bbcheck":
        ok = act == "x"
    elif kind == "iso":
        ok = act == "r" and ((to < 6.0) if arg == 4.0 else (to >= 6.0))
    else:
        ok = act == "c"
    if not ok:
        return False
    if "+" not in line:
        return True
    second = line.split("+")[1]
    later = [m for m in ms[i + 1:] if m[0] == pos]
    if not later:
        return False
    a2 = later[0][1]
    return (a2 == "c") if second == "call" else (a2 == "r")


# ---------------------------------------------------------------- the audit

def load_json(path: str):
    """A report, or its gzipped copy (the observed audit is kept gzipped)."""
    if not os.path.exists(path) and os.path.exists(path + ".gz"):
        with gzip.open(path + ".gz", "rt") as g:
            return json.load(g)
    return json.load(open(path))


def audit_index(path: str) -> dict:
    """arm -> sequence -> the audit's entry."""
    d = load_json(path)
    return {arm: {q["name"]: q for q in f["sequences"]} for arm, f in d["files"].items()}


def read_class(q: dict | None) -> str:
    if q is None:
        return "unknown"
    if not q["reached_flop"]:
        return "no flop"
    if not q["on_tree_at_flop"]:
        return "off the tree"
    reads = set(q["reads"])
    if "limp-as-raise" in reads:
        return "limp read as a raise"
    if reads - {"same"}:
        return "raise resized" if "raise-resized" in reads else "other reading"
    return "exact"


def consistent(q: dict) -> dict:
    """For an on-tree walk: whether players, seat to act, pot, contributions and stacks agree."""
    close = lambda a, b: abs(a - b) < 0.011  # noqa: E731
    return {
        "players": bool(q.get("same_players")),
        "to_act": bool(q.get("same_to_act")),
        "pot": close(q["abs_pot_bb"], q["real_pot_bb"]),
        "put": all(close(a, b) for a, b in zip(q["abs_put_bb"], q["real_put_bb"])),
        "stacks": all(close(a, b) for a, b in zip(q["abs_stack_bb"], q["real_stack_bb"])),
    }


def audit_summary(path: str) -> dict:
    d = load_json(path)
    out = {"read": d.get("read"), "stack_bb": d.get("stack_bb"), "files": {}}
    for arm, f in d["files"].items():
        classes = Counter()
        flagged = []
        failing = Counter()
        for q in f["sequences"]:
            k = read_class(q)
            classes[k] += 1
            if k == "exact":
                c = consistent(q)
                if not all(c.values()):
                    flagged.append({"sequence": q["name"], "check": c})
                    failing.update(name for name, ok in c.items() if not ok)
        out["files"][arm] = {"classes": dict(classes), "exact_but_inconsistent": flagged[:20],
                             "exact_but_inconsistent_count": len(flagged),
                             "failing_checks": dict(failing),
                             "off_the_tree": [q["name"] for q in f["sequences"]
                                              if read_class(q) == "off the tree"][:40]}
    return out


# ---------------------------------------------------------------- item 2

def cells(r: Rows) -> dict:
    c = {"total": np.ones(len(r.x), bool)}
    for ln in LINE_NAMES:
        c[f"{ln}"] = r.line == ln
        c[f"{ln} 2"] = (r.line == ln) & (r.players == 2)
        c[f"{ln} 3+"] = (r.line == ln) & (r.players >= 3)
    for pos in POSITIONS:
        c[f"limped 3+ {pos}"] = (r.line == "limped") & (r.players >= 3) & (r.position == pos)
        c[f"position {pos}"] = r.position == pos
    return c


def item2(raw: str, res: dict, txt: list) -> None:
    rows = {arm: Rows(os.path.join(raw, "i3", f"{arm}-fcpa6.lines.csv.gz")) for arm in ARMS}
    own = {"S": rows["S"]}
    for arm in ("L2", "M"):
        own[arm] = Rows(os.path.join(raw, "i4", f"{arm}-fcpa6-own.lines.csv.gz"))
    base = rows["S"]
    out = {"X": {}, "f_c": {}, "X_post": {}, "decomposition": {}, "pooled_c": {}, "H1": {}}
    cs = {arm: cells(rows[arm]) for arm in ARMS}
    for arm in ARMS:
        assert rows[arm].n == base.n
        out["X"][arm] = {}
        for name in cs[arm]:
            v = rows[arm].per_deal(cs[arm][name]) - base.per_deal(cells(base)[name])
            out["X"][arm][name] = figure(v)
        out["f_c"][arm] = {}
        r = rows[arm]
        for name in ["limped 3+"] + [f"limped 3+ {p}" for p in POSITIONS]:
            m = (r.line == "limped") & (r.players >= 3)
            if name != "limped 3+":
                m = m & (r.position == name.split()[-1])
            n = np.bincount(r.idx, weights=m.astype(float), minlength=r.n)
            v = np.bincount(r.idx, weights=np.where(m, r.x, 0.0), minlength=r.n)
            out["f_c"][arm][name] = {"hands": int(m.sum()), "f": float(m.sum() / len(r.x)),
                                     "c": ratio(v, n), "contribution": figure(v / r.hands)}
    # Preflop against postflop: X_post = I4(Y) - I3(S).
    for arm in ("L2", "M"):
        oc = cells(own[arm])
        bc = cells(base)
        out["X_post"][arm] = {}
        for name in ("total", "limped", "limped 3+", "limped 3+ BB"):
            out["X_post"][arm][name] = figure(own[arm].per_deal(oc[name]) - base.per_deal(bc[name]))
        for name in ("total", "limped"):
            x, xp = out["X"][arm][name][0], out["X_post"][arm][name][0]
            out["X_post"][arm][f"share kept {name}"] = xp / x if x else float("nan")
    # Frequency against loss, M against L2, seed 3.
    for cell in ("limped 3+", "limped 3+ BB"):
        fm, fl = out["f_c"]["M"][cell]["f"], out["f_c"]["L2"][cell]["f"]
        cm, cl = out["f_c"]["M"][cell]["c"][0], out["f_c"]["L2"][cell]["c"][0]
        xm, xl = 100 * fm * cm, 100 * fl * cl
        out["decomposition"][cell] = {
            "X_M": xm, "X_L2": xl, "difference": xm - xl,
            "frequency_part": 100 * (fm - fl) * (cm + cl) / 2, "loss_part": 100 * (cm - cl) * (fm + fl) / 2,
            "swap_fL2_cM": 100 * fl * cm, "swap_fM_cL2": 100 * fm * cl}
    # Pooled over the three seeds: seeds 1 and 2 from the remedies' seat split (BB), seed 3 here.
    rem = json.load(open(REMEDIES))["seat_split"]
    for arm in ("M", "L2"):
        cells_c = {}
        for pos in POSITIONS:
            per = []
            for s in ("1", "2"):
                e = rem[arm][s][pos]
                hands_total = 600_000.0
                f = e["hands"] / hands_total
                se = e["contribution"][1] / (100 * f) if f else float("nan")
                per.append({"seed": int(s), "f": f, "c": [e["bb_a_hand"], se]})
            for seed, fc in [(SEED, out["f_c"])] + EXTRA:
                e3 = fc[arm][f"limped 3+ {pos}"]
                per.append({"seed": seed, "f": e3["f"], "c": e3["c"]})
            k = len(per)
            mean = sum(p["c"][0] for p in per) / k
            se = math.sqrt(sum(p["c"][1] ** 2 for p in per)) / k
            cells_c[pos] = {"per_seed": per, "c": [mean, se], "f": sum(p["f"] for p in per) / k}
        out["pooled_c"][arm] = cells_c
    bm, bl = out["pooled_c"]["M"]["BB"], out["pooled_c"]["L2"]["BB"]
    diff = [bl["c"][0] - bm["c"][0], math.sqrt(bl["c"][1] ** 2 + bm["c"][1] ** 2)]
    fm, fl, cm, cl = bm["f"], bl["f"], bm["c"][0], bl["c"][0]
    freq = 100 * (fm - fl) * (cm + cl) / 2
    loss = 100 * (cm - cl) * (fm + fl) / 2
    total = freq + loss
    out["H1"] = {"c_L2_minus_c_M_BB": diff, "z": z(diff), "frequency_part": freq, "loss_part": loss,
                 "difference": total, "frequency_share": freq / total if total else float("nan"),
                 "holds": (not z(diff) <= -2.5) and total != 0 and freq / total > 0.5,
                 "fixes": z(diff) <= -2.5}
    # Menu (H2): fca6 and menu6 against fcpa6 on the first 50,000 deals, limped 3+.
    i5 = {}
    first = {arm: rows[arm].first(R.DEALS_I5) for arm in ARMS}
    for settings in ("fca6", "menu6"):
        rr = {arm: Rows(os.path.join(raw, "i5", f"{arm}-{settings}.lines.csv.gz")) for arm in ARMS}
        i5[settings] = {}
        for arm in ("L2", "M"):
            m_y = (rr[arm].line == "limped") & (rr[arm].players >= 3)
            m_s = (rr["S"].line == "limped") & (rr["S"].players >= 3)
            i5[settings][arm] = figure(rr[arm].per_deal(m_y) - rr["S"].per_deal(m_s))
    i5["fcpa6"] = {}
    for arm in ("L2", "M"):
        m_y = (first[arm].line == "limped") & (first[arm].players >= 3)
        m_s = (first["S"].line == "limped") & (first["S"].players >= 3)
        i5["fcpa6"][arm] = figure(first[arm].per_deal(m_y) - first["S"].per_deal(m_s))
    for arm in ("L2", "M"):
        r6 = i5["menu6"][arm][0] / i5["fcpa6"][arm][0] if i5["fcpa6"][arm][0] else float("nan")
        i5.setdefault("H2", {})[arm] = {"menu6_over_fcpa6": r6, "holds": r6 <= 1 / 3, "fails": r6 >= 2 / 3}
    out["menu"] = i5
    # Translation classes of I3's hands (each arm's tree on its own hands' sequences).
    obs = audit_index(os.path.join(RES, "audit", "observed-100.json"))
    tr = {}
    for arm in ARMS:
        r = rows[arm]
        k = np.array([read_class(obs[arm].get(s)) for s in r.preflop])
        tr[arm] = {}
        for cls in sorted(set(k)):
            m = k == cls
            n = np.bincount(r.idx, weights=m.astype(float), minlength=r.n)
            v = np.bincount(r.idx, weights=np.where(m, r.x, 0.0), minlength=r.n)
            tr[arm][cls] = {"hands": int(m.sum()), "contribution": figure(v / r.hands), "c": ratio(v, n)}
    out["translation"] = tr
    # Who is in: the limpers before the flop in limped 3+ hands (LBR6 excluded).
    who = {}
    for arm in ARMS:
        r = rows[arm]
        nl, seats = Counter(), Counter()
        for i in np.nonzero((r.line == "limped") & (r.players >= 3))[0]:
            ms = moves(r.preflop[i])
            limpers = [p for p, a, _ in ms if a == "c" and p != r.position[i]]
            nl[len(limpers)] += 1
            seats.update(limpers)
        who[arm] = {"limpers": dict(sorted(nl.items())), "seats": dict(seats)}
    out["who_is_in"] = who
    res["item2"] = out
    txt.append("ITEM 2")
    txt.append("X = I3(Y) - I3(S), bb/100:")
    for arm in ("L2", "M"):
        x = out["X"][arm]
        txt.append(f"  {arm}: total {fmt(x['total'])}, limped 3+ {fmt(x['limped 3+'])}, "
                   f"limped 3+ BB {fmt(x['limped 3+ BB'])}")
    for arm in ARMS:
        e = out["f_c"][arm]["limped 3+ BB"]
        e2 = out["f_c"][arm]["limped 3+"]
        txt.append(f"  f, c {arm}: limped 3+ f {100 * e2['f']:.2f}% c {fmt(e2['c'])} bb | BB f "
                   f"{100 * e['f']:.2f}% c {fmt(e['c'])} bb")
    for cell, d in out["decomposition"].items():
        txt.append(f"  M - L2 in {cell} (seed {SEED}): {d['difference']:+.2f} = frequency {d['frequency_part']:+.2f}"
                   f" + loss {d['loss_part']:+.2f}; swaps fL2*cM {d['swap_fL2_cM']:+.2f}, "
                   f"fM*cL2 {d['swap_fM_cL2']:+.2f}")
    h = out["H1"]
    txt.append(f"  H1 (pooled, BB): c_L2 - c_M {fmt(h['c_L2_minus_c_M_BB'])} (z {h['z']:+.2f}); frequency "
               f"{h['frequency_part']:+.2f} of {h['difference']:+.2f}; holds {h['holds']}, fixes {h['fixes']}")
    for arm in ("L2", "M"):
        p = out["X_post"][arm]
        txt.append(f"  X_post {arm}: total {fmt(p['total'])} (kept {p['share kept total']:.2f}), limped "
                   f"{fmt(p['limped'])} (kept {p['share kept limped']:.2f})")
    for arm in ("L2", "M"):
        txt.append(f"  menu {arm}, limped 3+: fcpa6 {fmt(i5['fcpa6'][arm])}, fca6 {fmt(i5['fca6'][arm])}, "
                   f"menu6 {fmt(i5['menu6'][arm])}; H2 ratio {i5['H2'][arm]['menu6_over_fcpa6']:.2f}")
    for arm in ARMS:
        txt.append(f"  translation {arm}: " + "; ".join(
            f"{k} {v['hands']} {fmt(v['contribution'])}" for k, v in tr[arm].items()))


# ---------------------------------------------------------------- item 3

def compare_runs(base: Rows, forced: Rows, line: str) -> dict:
    """G, f, c and the cross-fitted worst case of one forced run against its base."""
    assert base.n == forced.n
    kb, kf = base.key(), forced.key()
    assert kb == kf, "rows in another order"
    spot_mask = np.zeros(len(kb), bool)
    for i, (pos, seq) in enumerate(zip(base.position, base.preflop)):
        ms = moves(seq)
        limpers, raised, j = state_at(ms, pos)
        spot_mask[i] = j is not None and spot(line, pos, limpers, raised)
    differ = np.array([a != b for a, b in zip(base.raw, forced.raw)])
    unexpected = int((differ & ~spot_mask).sum())
    d = forced.x - base.x
    g = forced.per_deal() - base.per_deal()
    n = np.bincount(base.idx, weights=spot_mask.astype(float), minlength=base.n)
    v = np.bincount(base.idx, weights=np.where(spot_mask, d, 0.0), minlength=base.n)
    # Worst case: the classes with a positive mean gain in one half, scored on the other.
    cls = np.array([hand_class(h) for h in base.hole])
    even = (base.deal % 2) == 0
    chosen = {}
    for half, m_half in (("even", even), ("odd", ~even)):
        sums, counts = defaultdict(float), defaultdict(int)
        for i in np.nonzero(spot_mask & m_half)[0]:
            sums[cls[i]] += d[i]
            counts[cls[i]] += 1
        chosen[half] = {k for k in sums if sums[k] / counts[k] > 0}
    take = np.array([spot_mask[i] and (cls[i] in (chosen["odd"] if even[i] else chosen["even"]))
                     for i in range(len(d))])
    w = np.bincount(base.idx, weights=np.where(take, d, 0.0), minlength=base.n) / base.hands
    f = float(spot_mask.sum() / len(d))
    wf = figure(w)
    return {"hands": len(d), "spot_hands": int(spot_mask.sum()), "f": f, "differ": int(differ.sum()),
            "unexpected": unexpected, "G": figure(g), "c": ratio(v, n), "W": wf,
            "W_per_spot": [wf[0] / (100 * f), wf[1] / (100 * f)] if f else [float("nan")] * 2,
            "classes_taken": [len(chosen["even"]), len(chosen["odd"])],
            "spot_sequences": Counter(forced.preflop[i] for i in np.nonzero(spot_mask)[0]).most_common()}


def rates(seqs: list, line: str, who) -> list:
    """Occurrences of `line` per 100 hands and the SE; who(i) gives the seats counted in hand i."""
    k = []
    for i, seq in enumerate(seqs):
        ms = moves(seq)
        k.append(sum(1 for pos in who(i, ms) if took(line, ms, pos)))
    a = np.array(k, float)
    return [float(100 * a.mean()), float(100 * a.std(ddof=1) / math.sqrt(len(a)))] if len(a) > 1 else [0.0, 0.0]


def frequencies(raw: str) -> dict:
    """phi(L): bots against each arm and B0 (I10), B0's own, wide-T's own (I7)."""
    out = {"tables_bots": {}, "B0_own": {}, "widet_own": {}}
    for name in ARMS + ["B0"]:
        path = os.path.join(raw, "i10", f"{name}.json")
        if not os.path.exists(path):
            out["tables_bots"][name] = {ln: {"pooled": [float("nan")] * 2} for ln in R.LINES.values()}
            out["B0_own"] = {ln: {"pooled": [float("nan")] * 2} for ln in R.LINES.values()}
            continue
        d = json.load(open(path))
        out["tables_bots"][name] = {}
        if name == "B0":
            out["B0_own"] = {}
        for ln in R.LINES.values():
            per_table = {}
            own_table = {}
            for table, t in d["tables"].items():
                seqs = [row[2] for row in t["rows"]]
                me = [row[0] for row in t["rows"]]
                per_table[table] = rates(seqs, ln, lambda i, ms: {p for p, _, _ in ms if p != me[i]})
                if name == "B0":
                    own_table[table] = rates(seqs, ln, lambda i, ms: {me[i]})
            k = len(per_table)
            pooled = [sum(v[0] for v in per_table.values()) / k,
                      math.sqrt(sum(v[1] ** 2 for v in per_table.values())) / k]
            out["tables_bots"][name][ln] = {"pooled": pooled, "by_table": per_table}
            if name == "B0":
                out["B0_own"][ln] = {"pooled": [sum(v[0] for v in own_table.values()) / k,
                                                math.sqrt(sum(v[1] ** 2 for v in own_table.values())) / k],
                                     "by_table": own_table}
    for arm in ARMS:
        r = Rows(os.path.join(raw, "i7", f"{arm}-widet.lines.csv.gz"))
        out["widet_own"][arm] = {ln: rates(r.preflop, ln, lambda i, ms, r=r: {r.position[i]})
                                 for ln in R.LINES.values()}
    return out


def item3(raw: str, res: dict, txt: list) -> None:
    obs = audit_index(os.path.join(RES, "audit", "observed-100.json"))
    runs = {}
    for arm in ARMS:
        envs = [("plain", k) for k in R.PLAIN[arm]]
        envs += [(env, k) for env, (_, ks) in R.ENVS.items() for k in ks]
        for env, k in envs:
            ln = R.LINES[k]
            e = {}
            for settings in ("fcpa6", "play6"):
                base = Rows(os.path.join(raw, "i6", f"{arm}-{env}-base-{settings}.lines.csv.gz"))
                forced = Rows(os.path.join(raw, "i6", f"{arm}-{env}-{k}-{settings}.lines.csv.gz"))
                e[settings] = compare_runs(base, forced, ln)
            seqs = e["fcpa6"].pop("spot_sequences")
            e["play6"].pop("spot_sequences")
            tree = Counter()
            for s, cnt in seqs:
                tree[read_class(obs[arm].get(s))] += cnt
            e["tree"] = dict(tree)
            e["top_sequences"] = seqs[:5]
            runs[f"{arm} {env} {k}"] = e
    freq = frequencies(raw)
    table = []
    for arm in ARMS:
        for k, ln in R.LINES.items():
            env = "plain" if k in R.PLAIN[arm] else ("U" if k in R.ENVS["U"][1] else
                                                     ("UH" if k in R.ENVS["UH"][1] else None))
            e = runs.get(f"{arm} {env} {k}") if env else None
            phi = freq["tables_bots"][arm][ln]["pooled"]
            row = {"arm": arm, "line": k, "name": ln, "env": env, "phi_tables": phi,
                   "phi_B0_own": freq["B0_own"][ln]["pooled"], "phi_widet_own": freq["widet_own"][arm][ln]}
            if e:
                fc, pl = e["fcpa6"], e["play6"]
                off = e["tree"].get("off the tree", 0)
                flops = sum(v for kk, v in e["tree"].items() if kk not in ("no flop", "unknown"))
                row.update({
                    "f": fc["f"], "c_fcpa6": fc["c"], "c_play6": pl["c"], "G_fcpa6": fc["G"], "G_play6": pl["G"],
                    "W": fc["W"], "W_per_spot": fc["W_per_spot"],
                    "realized": phi[0] * pl["c"][0] / 5, "realized_br": phi[0] * fc["W_per_spot"][0] / 5,
                    "off_tree_share_of_flops": off / flops if flops else None,
                    "unexpected_rows": fc["unexpected"] + pl["unexpected"]})
                row["material"] = bool((fc["W"][0] >= 1.0 and z(fc["W"]) >= 2.5) or row["realized"] >= 0.5)
                row["catastrophic"] = bool(fc["W_per_spot"][0] >= 20)
            table.append(row)
    res["item3"] = {"runs": runs, "frequencies": freq, "table": table}
    txt.append("ITEM 3")
    txt.append("arm line env | f% | c fcpa6 bb | W bb/100 | W/f bb | c play6 bb | phi bots/100 | realized | "
               "realized BR | off-tree share | material catastrophic | unexpected")
    for row in table:
        if "f" not in row:
            txt.append(f"{row['arm']:2s} {row['line']} {row['name']:17s} not run | phi {row['phi_tables'][0]:.2f}")
            continue
        ot = row["off_tree_share_of_flops"]
        txt.append(
            f"{row['arm']:2s} {row['line']} {row['name']:17s} {row['env']:5s} | {100 * row['f']:5.2f} | "
            f"{fmt(row['c_fcpa6'])} | {fmt(row['W'])} | {row['W_per_spot'][0]:+.1f} | {fmt(row['c_play6'])} | "
            f"{row['phi_tables'][0]:.2f} | {row['realized']:+.3f} | {row['realized_br']:+.3f} | "
            f"{'n/a' if ot is None else f'{ot:.2f}'} | {row['material']} {row['catastrophic']} | "
            f"{row['unexpected_rows']}")


def tables_paired(raw: str, res: dict, txt: list) -> None:
    """I9: T(Y) - S at the tuning tables (replayed 6 times), split by the lines the bots took in
    S's hand (its preflop sequence), each line's contribution to the table's bb/100 with the deck
    clustered SE, pooled over the seven tables as limp_tables.py pools (mean, SE sqrt(sum)/7)."""
    sys.path.insert(0, os.path.join(REPO, "tools"))
    import compare  # noqa: E402
    out = {}
    for arm in ("L2", "M"):
        d = json.load(open(os.path.join(raw, "i9", f"{arm}-vs-S.json")))
        per = {"total": d["pooled"]["replayed6"], "lines": {}}
        for ln in list(R.LINES.values()) + ["any"]:
            figs, hands = [], 0
            for table, t in d["tables"].items():
                ph = t["per_hand"]
                units = [(table, k) for k in ph["decks"]]
                keep = []
                for tag in ph["tags"]:
                    ms = moves(tag["preflop"])
                    seats = {p for p, _, _ in ms if p != tag["pos"]}
                    names = list(R.LINES.values()) if ln == "any" else [ln]
                    keep.append(any(took(n, ms, p) for n in names for p in seats))
                vals = [v if k else 0.0 for v, k in zip(ph["resampled"], keep)]
                figs.append(compare.summary(vals, units))
                hands += sum(keep)
            k = len(figs)
            per["lines"][ln] = {"hands": hands, "contribution": [sum(f[0] for f in figs) / k,
                                                                 math.sqrt(sum(f[1] ** 2 for f in figs)) / k]}
        out[arm] = per
    res["tables_paired"] = out
    txt.append("I9: T(Y) - S at the tuning tables, bb/100, by the lines the bots took in S's hand")
    for arm, per in out.items():
        txt.append(f"  {arm}: total {fmt(per['total'])}; " + "; ".join(
            f"{ln} {v['hands']} {fmt(v['contribution'])}" for ln, v in per["lines"].items()))


# ---------------------------------------------------------------- the rest

def reports(res: dict, txt: list, raw: str) -> None:
    """I7, I8, I11 summaries; the audits."""
    out = {}
    for arm in ARMS:
        d = json.load(open(os.path.join(RES, "i7", f"{arm}-widet.json")))
        out.setdefault("widet", {})[arm] = {"all_in_equity": d["all_in_equity"],
                                            "by_line": d["by_line"]["lines"]}
    for arm in ARMS:
        out.setdefault("self", {})[arm] = json.load(open(os.path.join(RES, "i8", f"{arm}-self.json")))
    i3 = {arm: Rows(os.path.join(raw, "i3", f"{arm}-fcpa6.lines.csv.gz")).first(R.DEALS_STACK) for arm in ARMS}
    out["stacks"] = {}
    for stack in (50, 200):
        rr = {arm: Rows(os.path.join(raw, "i11", f"{arm}-fcpa6-{stack}bb.lines.csv.gz")) for arm in ARMS}
        for arm in ("L2", "M"):
            cy, cs = cells(rr[arm]), cells(rr["S"])
            c3, c3s = cells(i3[arm]), cells(i3["S"])
            out["stacks"].setdefault(str(stack), {})[arm] = {
                name: {"X": figure(rr[arm].per_deal(cy[name]) - rr["S"].per_deal(cs[name])),
                       "X_100bb_same_deals": figure(i3[arm].per_deal(c3[name]) - i3["S"].per_deal(c3s[name]))}
                for name in ("total", "limped", "limped 3+", "raised")}
    out["audits"] = {}
    for name in ("catalogue-100", "catalogue-100-none", "catalogue-50", "catalogue-200", "observed-100"):
        out["audits"][name] = audit_summary(os.path.join(RES, "audit", name + ".json"))
    res["other"] = out
    txt.append("OTHER")
    for arm in ARMS:
        txt.append(f"  wide-T {arm}: {out['widet'][arm]['all_in_equity']}")
    for stack, d in out["stacks"].items():
        for arm, v in d.items():
            txt.append(f"  {stack}bb {arm}: total {fmt(v['total']['X'])} (100bb {fmt(v['total']['X_100bb_same_deals'])}),"
                       f" limped 3+ {fmt(v['limped 3+']['X'])} (100bb {fmt(v['limped 3+']['X_100bb_same_deals'])})")
    for name, a in out["audits"].items():
        for arm, f in a["files"].items():
            txt.append(f"  audit {name} {arm}: {f['classes']}; exact but inconsistent "
                       f"{f['exact_but_inconsistent_count']} {f['failing_checks']}")


def main() -> int:
    global RES
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--what", default="item3,item2,other,tables")
    ap.add_argument("--out-name", default="analysis")
    ap.add_argument("--results", default=RES)
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--pool", action="append", default=[],
                    help="SEED=analysis.json of another replicate, pooled in item 2's loss a hand")
    a = ap.parse_args()
    global SEED
    RES = a.results
    SEED = a.seed
    for item in a.pool:
        seed, path = item.split("=", 1)
        EXTRA.append((int(seed), json.load(open(path))["item2"]["f_c"]))
    res, txt = {}, []
    what = a.what.split(",")
    if "item3" in what:
        item3(a.raw, res, txt)
    if "item2" in what:
        item2(a.raw, res, txt)
    if "other" in what:
        reports(res, txt, a.raw)
    if "tables" in what:
        tables_paired(a.raw, res, txt)
    with open(os.path.join(RES, a.out_name + ".json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    with open(os.path.join(RES, a.out_name + ".txt"), "w") as f:
        f.write("\n".join(txt) + "\n")
    print("\n".join(txt))
    return 0


if __name__ == "__main__":
    sys.exit(main())

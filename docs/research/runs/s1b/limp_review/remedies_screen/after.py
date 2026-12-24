"""Looks made after the registered analysis (23 Dec 2026). No rule reads any of this.

    python after.py --raw DIR > results/after.txt

1. How often LBR6 reaches a limped pot of three or more against each arm, and what it wins a hand
   there: does an arm play those pots better, or meet fewer of them?
2. MW and L2W against SW: what limping still costs once the no-limp tree has the raise too.
3. The main figures with the shared deals counted: both seeds meet the same deals, so the SE is
   over deals of the two seeds' mean (analyze.py's pooled SE treats the seeds as independent).
4. Self-play limping and multiway flops; training cost.
5. Table differences with the shared decks counted (both seeds meet the same decks).
6. Every limp-raised pot, whatever the players: reach and win a hand, fcpa6 (two seeds) and wide-T
   (seed 1), the second hole.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BB = 100.0


def load(raw: str, folder: str, arm: str, seed: int) -> dict:
    f = pd.read_csv(os.path.join(raw, folder, f"{arm}_{seed}-64M.lines.csv.gz"),
                    usecols=["deal", "position", "line", "players", "all_in_equity"])
    idx = (f["deal"] - f["deal"].min()).to_numpy()
    n = idx.max() + 1
    hands = np.bincount(idx, minlength=n).astype(float)
    x, p3 = f["all_in_equity"].to_numpy(float), (f["players"] >= 3).to_numpy()
    lim, bb = (f["line"] == "limped").to_numpy(), (f["position"] == "BB").to_numpy()
    out = {}
    for name, m in {"total": np.ones(len(f), bool), "3+": p3, "limped 3+": lim & p3,
                    "limped 3+ BB": lim & p3 & bb, "limp-raised 3+": (f["line"] == "limp-raised").to_numpy() & p3,
                    "raised 3+": (f["line"] == "raised").to_numpy() & p3,
                    "limp-raised": (f["line"] == "limp-raised").to_numpy()}.items():
        out[name] = (np.bincount(idx, weights=np.where(m, x, 0.0), minlength=n) / hands / BB,
                     np.bincount(idx, weights=m.astype(float), minlength=n) / hands)
    return out


def ms(v: np.ndarray, scale: float = 100.0) -> tuple:
    return v.mean() * scale, v.std(ddof=1) / math.sqrt(len(v)) * scale


def ratio(v: np.ndarray, k: np.ndarray) -> tuple:
    c = v.mean() / k.mean()
    r = v - c * k
    return c, r.std(ddof=1) / math.sqrt(len(v)) / k.mean()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    raw = ap.parse_args().raw
    arms = ["S", "M", "MW", "L2", "L2W", "MI", "SW"]
    d = {(a, s): load(raw, "fcpa6", a, s) for a in arms for s in (1, 2)}
    mean = {a: {c: tuple((d[a, 1][c][i] + d[a, 2][c][i]) / 2 for i in (0, 1)) for c in d[a, 1]} for a in arms}

    print("## 1. fcpa6: reach (share of LBR6's hands) and win a hand there (bb), two seeds pooled over deals\n")
    for cell in ("limped 3+", "limped 3+ BB", "limp-raised 3+", "raised 3+"):
        print(cell)
        for a in arms:
            v, k = mean[a][cell]
            if k.sum() == 0:
                print(f"  {a:4s} never reached")
                continue
            c, se = ratio(v, k)
            per = "  ".join(f"s{s} {100 * d[a, s][cell][1].mean():.2f}% x {ratio(*d[a, s][cell])[0]:+.2f}" for s in (1, 2))
            print(f"  {a:4s} {100 * k.mean():5.2f}% x {c:+.2f} ± {se:.2f} = {100 * v.mean():+.2f} bb/100   ({per})")
        for a, b in (("MW", "M"), ("L2W", "L2"), ("MI", "M"), ("SW", "S")):
            fa, fb = 100 * mean[a][cell][1].mean(), 100 * mean[b][cell][1].mean()
            if fa and fb:
                ca, cb = ratio(*mean[a][cell])[0], ratio(*mean[b][cell])[0]
                print(f"  {a} - {b}: frequency {(fa - fb) * (ca + cb) / 2:+.2f}, loss a hand {(ca - cb) * (fa + fb) / 2:+.2f}")

    print("\n## 2 and 3. fcpa6 differences, bb/100, SE over deals of the two seeds' mean\n")
    pairs = [("M", "S"), ("MW", "S"), ("SW", "S"), ("MW", "M"), ("MW", "SW"), ("L2", "S"), ("L2W", "S"),
             ("L2W", "L2"), ("L2W", "SW"), ("L2W", "MW"), ("MI", "M")]
    for a, b in pairs:
        row = []
        for cell in ("total", "3+", "limped 3+", "limp-raised 3+", "raised 3+"):
            m, se = ms(mean[a][cell][0] - mean[b][cell][0])
            row.append(f"{cell} {m:+6.2f} ± {se:4.2f} (z {m / se if se else float('nan'):+.1f})")
        print(f"  {a:>4s} - {b:3s} " + "   ".join(row))

    print("\n## 4. Self-play (50,000 deals, mean of the two seeds) and training (mean of 64M stages)\n")
    tr = {}
    for line in open(os.path.join(HERE, "results", "train.jsonl")):
        t = json.loads(line)
        if t.get("exit") == 0 and t["until"] == 64_000_000:
            tr.setdefault(t["run"][:-2], []).append(t)
    for a in arms:
        rs = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(HERE, "results", "self", f"{a}_?-64M.json")))]
        mw = np.mean([sum(r["by_players_at_flop"][3:]) / sum(r["by_players_at_flop"]) for r in rs])
        first = {p["position"]: np.mean([next(q for q in r["by_position"] if q["position"] == p["position"])["first_in"]["limp_rate"] or 0
                                         for r in rs]) for p in rs[0]["by_position"]}
        t = tr[a]
        print(f"  {a:4s} flops of 3+ {100 * mw:.1f}% of hands; first-in limps "
              + ", ".join(f"{k} {100 * v:.0f}%" for k, v in first.items() if k != "BB")
              + f"; file {np.mean([x['strategy_bytes'] for x in t]) / 1e6:.0f} MB, peak {max(x['train']['peak_resident_bytes'] for x in t) / 1e9:.1f} GB,"
              + f" information sets visited {np.mean([x['train']['visited'] for x in t]) / 1e6:.1f}M,"
              + f" {np.mean([x['train']['session']['nodes_per_second'] / x['train']['session']['iterations_per_second'] for x in t]):.0f} nodes an iteration")

    print("\n## 5. Tables, bb/100 a table, SE over decks of the two seeds' mean\n")
    repo = os.path.abspath(os.path.join(HERE, *[".."] * 6))
    sys.path[:0] = [repo, os.path.join(repo, "tools")]
    import compare
    full = {(a, s): json.load(open(os.path.join(raw, "tables", f"{a}_{s}.json")))["tables"]
            for a in ("M", "L2", "MW", "MI", "SW", "L2W", "R") for s in (1, 2)}
    for a, b in (("M", None), ("L2", None), ("MW", None), ("MI", None), ("SW", None), ("L2W", None), ("R", None),
                 ("MW", "M"), ("MI", "M"), ("L2W", "M"), ("R", "M"), ("L2W", "L2"), ("MW", "SW"), ("L2W", "SW")):
        figs = []
        for t in full[a, 1]:
            rows = {(x, s): full[x, s][t]["per_hand"] for x in (a, b) if x for s in (1, 2)}
            decks = rows[a, 1]["decks"]
            assert all(r["decks"] == decks for r in rows.values())
            v = sum(np.array(rows[a, s]["resampled"]) - (np.array(rows[b, s]["resampled"]) if b else 0) for s in (1, 2)) / 2
            figs.append(compare.summary(list(v), [(t, k) for k in decks]))
        m = sum(f[0] for f in figs) / len(figs)
        se = math.sqrt(sum(f[1] ** 2 for f in figs)) / len(figs)
        print(f"  {a:>4s} - {b or 'S':3s} {m:+.2f} ± {se:.2f} (z {m / se:+.2f})")

    print("\n## 6. Limp-raised pots, any number of players: reach x win a hand (bb)\n")
    for name, src in (("fcpa6, two seeds", mean), ("wide-T, seed 1", None)):
        print(name)
        w = src or {a: load(raw, "widet", a, 1) for a in ("M", "MW", "L2", "L2W", "MI")}
        for a in ("M", "MW", "L2", "L2W", "MI"):
            v, k = w[a]["limp-raised"]
            c, se = ratio(v, k)
            m, ms_ = ms(v)
            print(f"  {a:4s} {100 * k.mean():5.2f}% x {c:+.2f} ± {se:.2f} = {m:+.2f} ± {ms_:.2f} bb/100")
        for a, b in (("MI", "M"), ("MW", "M"), ("L2W", "L2")):
            m, se = ms(w[a]["limp-raised"][0] - w[b]["limp-raised"][0])
            fa, fb = 100 * w[a]["limp-raised"][1].mean(), 100 * w[b]["limp-raised"][1].mean()
            ca, cb = ratio(*w[a]["limp-raised"])[0], ratio(*w[b]["limp-raised"])[0]
            print(f"  {a} - {b}: {m:+.2f} ± {se:.2f} = frequency {(fa - fb) * (ca + cb) / 2:+.2f}, loss a hand {(ca - cb) * (fa + fb) / 2:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

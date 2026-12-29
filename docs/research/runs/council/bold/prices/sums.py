"""The reading of README.md, steps 1 to 5, from a gathered folder: python3 sums.py FOLDER. The price of each way, a cheat's best plan against each form (five of ours, and one alone), and the two lists.

A way's worst strike is the one with the highest middle. Forms that play by the average were read in ../rented/RESULTS.md and are left out.
What a strike is booked was measured with five of ours only. Alone it is lent from there, on the safe side, and that decides; without it the plan is shown beside."""
import csv
import os
import sys
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "safety"), os.path.join(HERE, "..", "fielded")]
import importlib.util  # noqa: E402

import paper as Q  # noqa: E402


def of(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S, T = of("sums_strikes", "read.py").R, of("sums_tables", "..", "fielded", "read.py")
KINDS = T.KINDS[:3]


def ways(words):
    """How a form plays the usual way and the braver one, from its words. With fitted models today's own rule was never struck: today's strike is lent to it."""
    x = dict(w.split("=") for w in words.split("&"))
    brave = "fitted" if "pull" in x else "agreed"
    if x.get("bold", "::agreed").split(":")[2] != "agreed" or x.get("agree") == "off" and x.get("bluffs") != "agree":
        return None
    return {"pays": float(x["pays"]), "credit": float(x["credit"]), "usual": brave if x.get("agree") == "off" else "today", "bold": tuple(float(y) for y in x["bold"].split(":")[:2]) if "bold" in x else None, "brave": brave}


def alone(folder):
    """By way, attacker and kind: what the attacker wins more a hand with one open council at the table, and its error, as ../safety/read.py has it."""
    by = defaultdict(lambda: defaultdict(list))
    for f in sorted(os.listdir(folder)):
        if f.endswith(".csv") and not f.startswith("."):
            way, kind = f[:-4].split("-")
            for r in csv.DictReader(open(os.path.join(folder, f), encoding="utf-8")):
                by[way, r["attacker"], kind][r["session"]].append((float(r["with_council"]) - float(r["with_file"])) / 6)
    return {k: (mean(mean(y) for y in v.values()), max(S.P.error([mean(y) for y in v.values()]), S.P.error([z for y in v.values() for z in y]))) for k, v in by.items()}


def main(at):
    show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"
    strikes = S.Strikes(os.path.join(at, "safety", "strikes", "1320363-300"))
    worst, books = {}, {}
    print("## The price of each way, five of ours")
    for way in ("today", "agreed", "fitted"):
        if keys := [k for k in strikes.rows if k[1] == way]:
            key = max(keys, key=lambda k: strikes.worth(k)["worth"][0])
            x = strikes.worth(key)
            worst[way], books[way] = x["worth"], x["booked"]
            print(f"{way}: {key[2]} after {key[0]}: {show(x['worth'])} a hand, booked {show(x['booked'])} more: a price of {S.price(*x['worth']):.2f}")
    lone, one = alone(os.path.join(at, "safety", "lone")), {}
    print("## One of ours alone")
    for way in worst:
        by = {who: {kind: lone[way, who, kind] for kind in KINDS} for who in {k[1] for k in lone if k[0] == way}}
        if by:
            all_ = {who: T.together(list(x.values())) for who, x in by.items()}
            who = max(all_, key=lambda w: all_[w][0])
            one[way] = {"all": all_[who], **{kind: max((x[kind] for x in by.values()), key=lambda y: y[0]) for kind in KINDS}}
            print(f"{way}: {who} {show(all_[who])}; the worst at " + ", ".join(f"{k} {show(one[way][k])}" for k in KINDS))
    rows, names = T.load(os.path.join(at, "together"), "priced"), [x.split() for x in open(os.path.join(at, "forms.txt"), encoding="utf-8") if x.strip()]
    pay = lambda *x: Q.Paper(",".join(os.path.join(at, "safety", "pay", y) for y in x))
    seats = {"five": (pay("five"), 5, worst), "alone": (pay(*KINDS), 1, {w: x["all"] for w, x in one.items()}), "alone, no bookings lent": (pay(*KINDS), 1, {w: x["all"] for w, x in one.items()}), **{f"alone, {k}": (pay(k), 1, {w: x[k] for w, x in one.items()}) for k in KINDS}}
    print("## A cheat's best plan, bb/100 (upper bound), and what each form wins more than today's from weak players: the exam's three kinds, then all five")
    base, first = {}, names[0][1]
    for name, words in names:
        if not (w := ways(words)) or any(w[x] not in y for x in ("usual", "brave") for y in (worst, one)) and name != "today":
            continue
        cell = {}
        for seat, (paper, many, strike) in seats.items():
            form = {**Q.form_of(name), "pays": w["pays"], "credit": w["credit"], "bold": w["bold"], "many": many, "strike": strike[w["usual"]]}
            if "lent" not in seat:
                form["books"] = books[w["usual"]]
            if w["bold"]:
                form["strike2"] = strike[w["brave"]]
                if "lent" not in seat:
                    form["books2"] = books[w["brave"]]
            cell[seat] = paper.worth(form)[0][:2]
        base = base or cell
        parts = [T.stats([rows[k][words][s] - rows[k][first][s] for s in rows[k][words]]) for k in T.KINDS if k in rows] if name != "today" else []
        safe = all(cell[s][i] <= base[s][i] + 1e-9 for s in ("five", "alone") for i in (0, 1))
        won = "" if not parts else f"; wins {show(T.together(parts[:3]), 1)}, {show(T.together(parts), 1)}, the least less two errors {min(m - 2 * e for m, e in parts[:3]):+.1f}; {'AS SAFE as today' if safe else 'more risk'}"
        print(f"{name:18} " + ", ".join(f"{s} {m:.1f} ({u:.1f})" for s, (m, u) in cell.items()) + won, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])

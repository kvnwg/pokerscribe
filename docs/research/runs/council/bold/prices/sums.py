"""The reading of README.md, from a gathered folder: python3 sums.py FOLDER. The price of each way, and the menu: a cheat's best plan against each form (five of ours, two, one alone) beside what it wins.

A way's worst strike is the one with the highest middle. What a strike is booked alone is what `lone` measured; where it didn't, it is lent from five of ours, on the safe side."""
import csv
import math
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
    """How a form plays the usual way and the braver one, from its words: names of ways.txt. None: a way without strikes here."""
    x = dict(w.split("=") for w in words.split("&"))
    fitted = "pull" in x
    way = lambda name: {"today": "todayfitted", "agreed": "fitted", "average": "averagefitted"}[name] if fitted else name
    usual = "today" if x.get("agree") != "off" else "agreed" if x.get("bluffs") == "agree" else "average"
    bold = x["bold"].split(":") if "bold" in x else None
    return {"pays": float(x["pays"]), "credit": float(x["credit"]), "copies": float(x.get("copies", 1)), "usual": way(usual), "bold": tuple(float(y) for y in bold[:2]) if bold else None, "brave": way(bold[2] if bold else usual)}


def booked(folder):
    """By way and attacker: what a strike is booked more a hand by one open council among weak players than by its account at our file, and the error, over the sessions of the three kinds."""
    by = defaultdict(lambda: defaultdict(list))
    for f in sorted(os.listdir(folder)):
        if f.endswith(".books") and not f.startswith("."):
            way, kind = f[:-6].split("-")
            for line in open(os.path.join(folder, f), encoding="utf-8"):
                who, _, a, b = line.split()
                by[way, who][kind].append(float(a) - float(b))
    return {k: T.together([(mean(x), S.P.error(x)) for x in v.values()]) for k, v in by.items() if all(len(x) > 1 for x in v.values())}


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
    print("## The price of each way")
    for way in S.WAYS:
        if keys := [k for k in strikes.rows if k[1] == way]:
            key = max(keys, key=lambda k: strikes.worth(k)["worth"][0])
            x = strikes.worth(key)
            worst[way], books[way] = x["worth"], x["booked"]
            many = 2 if way.endswith("two") else 5
            print(f"{way}, {many} of ours: {key[2]} after {key[0]}: {show(x['worth'])} a hand, booked {show(x['booked'])} more: a price of {math.ceil((x['worth'][0] + 2 * x['worth'][1]) / many * 100 - 1e-9) / 100:.2f} for each")
    lone, measured, one, its = alone(os.path.join(at, "safety", "lone")), booked(os.path.join(at, "safety", "lone")), {}, {}
    print("## One of ours alone")
    for way in S.WAYS:
        by = {who: {kind: lone[way, who, kind] for kind in KINDS} for who in {k[1] for k in lone if k[0] == way}}
        if by:
            all_ = {who: T.together(list(x.values())) for who, x in by.items()}
            who = max(all_, key=lambda w: all_[w][0])
            one[way] = {"all": all_[who], **{kind: max((x[kind] for x in by.values()), key=lambda y: y[0]) for kind in KINDS}}
            its[way] = measured.get((way, who), books.get(way))
            print(f"{way}: {who} {show(all_[who])}, booked {show(its[way])} more ({'measured' if (way, who) in measured else 'lent from five'}); the worst at " + ", ".join(f"{k} {show(one[way][k])}" for k in KINDS))
    rows, names = T.load(os.path.join(at, "together"), "priced"), [x.split() for x in open(os.path.join(at, "forms.txt"), encoding="utf-8") if x.strip()]
    pay = lambda *x: Q.Paper(",".join(os.path.join(at, "safety", "pay", y) for y in x))
    five = pay("five")
    two = lambda x: {w[:-3]: y for w, y in x.items() if w.endswith("two")}
    seats = {"five": (five, 5, worst, books), "two": (five, 2, two(worst), two(books)), "alone": (pay(*KINDS), 1, {w: x["all"] for w, x in one.items()}, its),
             **{f"alone, {k}": (pay(k), 1, {w: x[k] for w, x in one.items()}, its) for k in KINDS}}
    print("## The menu: a cheat's best plan, bb/100 (upper bound), and what each form wins more than today's from weak players: the exam's three kinds, then all five")
    base, first = {}, names[0][1]
    for name, words in names:
        w, cell = ways(words), {}
        for seat, (paper, many, strike, more) in seats.items():
            if w["usual"] not in strike or w["brave"] not in strike:
                continue
            # what a hand costs all of ours together is pays x many: by the square with copies=2
            times = many ** (w["copies"] - 1)
            form = {**Q.form_of(name), "pays": w["pays"] * times, "credit": w["credit"], "many": many, "strike": strike[w["usual"]], "books": more[w["usual"]]}
            if w["bold"]:
                form.update(bold=(w["bold"][0] * times, w["bold"][1] * times), strike2=strike[w["brave"]], books2=more[w["brave"]])
            cell[seat] = paper.worth(form)[0][:2]
        base = base or cell
        parts = [T.stats([rows[k][words][s] - rows[k][first][s] for s in rows[k][words]]) for k in T.KINDS if k in rows] if name != "today" else []
        safe = {s: all(cell[s][i] <= base[s][i] + 1e-9 for i in (0, 1)) for s in ("five", "alone") if s in cell}
        told = "not struck" if len(safe) < 2 else "AS SAFE as today's" if all(safe.values()) else "more risk " + " and ".join({"five": "with five", "alone": "alone"}[s] for s in safe if not safe[s])
        won = f"; wins {show(T.together(parts[:3]), 1)}, {show(T.together(parts), 1)}, the least less two errors {min(m - 2 * e for m, e in parts[:3]):+.1f}; {told}" if parts else ""
        print(f"{name:20} " + ", ".join(f"{s} {m:.1f} ({u:.1f})" for s, (m, u) in cell.items()) + won, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])

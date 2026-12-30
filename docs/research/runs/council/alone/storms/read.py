#!/usr/bin/env python3
"""The storms round on the real file, read by the rules of README.md. Needs numpy.

    python3 read.py gather TO ARCHIVE...    the machines' archives (machine-M-of-N.tar.xz) in a new folder TO, with the rows of ../safer beside them
    python3 read.py check TO                the same rows as before from this engine, to the last digit; and what is there
    python3 read.py strikes TO              five of ours, two, and two beside strong strangers: a strike after `storms:100`, less plain files, and less the one after `gives:6`
    python3 read.py alone TO                one of ours alone beside weak players, less our plain file in its chair, and less the strike after limping (the figures of ../safer)
    python3 read.py mask TO                 after how many hands of storms ours are open to him, with the line that climbs for A and B
    python3 read.py evening TO              his best evening on paper, bb/100, with the price of the mask taken off, beside the best one with the disguises of before

Blinds a hand unless it says bb/100; one standard error after the ±, the greater one of by session and by deal."""
import csv
import glob
import importlib.util
import os
import re
import subprocess
import sys
import tarfile
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SAFER = os.path.join(HERE, "..", "safer")
_spec = importlib.util.spec_from_file_location("figures", os.path.join(SAFER, "check", "figures.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

KINDS, WAYS, WHO = G.KINDS, ("today", "fitted", "trim"), ("trap-all", "trap6")
NAME = {"today": "today's", "fitted": "A", "trim": "B"}
RISE = {"today": 0.0, "fitted": 0.02, "trim": 0.02}
SURE = np.log(19)
# What a hand in the mask costs him, less the best he could do there against plain files, from the lab's live evenings (../PICKS.md, 30 December): beside weak players less `trap-all`; at five of ours less our file,
# to which comes what the best attacker wins from five plain files. And what a hand of it is booked.
COST = {"alone": (1.41, 0.28), "two, weak": (1.81, 0.30), "five": (0.37, 0.22)}
BOOKED = 0.13
show = lambda m, e, d=3: f"{m:+.{d}f} ± {e:.{d}f}"


def err(parts):
    """The error of a mean over sessions, each with its deals: the greater one of the two."""
    parts = [np.asarray(x) for x in parts]
    return max(G.se([x.mean() for x in parts]) if len(parts) > 1 else 0.0, G.se(np.concatenate(parts)))


mean = lambda parts: float(np.mean([np.mean(x) for x in parts]))


def gather(to, *archives):
    old = [os.path.join(SAFER, "rows", x) for x in sorted(os.listdir(os.path.join(SAFER, "rows"))) if x.endswith(".tar.xz")]
    subprocess.run([sys.executable, os.path.join(SAFER, "read.py"), "gather", to, *old], check=True)
    seen, whole = {}, 0
    for a in archives:
        with tarfile.open(a) as tar:
            for m in tar:
                name = os.path.normpath(m.name)
                if not m.isfile() or name.startswith(".."):
                    continue
                if os.path.basename(name).startswith("done-"):
                    whole += 1
                    continue
                if name == "steps.txt":
                    name = os.path.basename(a).split(".")[0] + ".steps"
                data = tar.extractfile(m).read()
                if name in seen and seen[name] != data and not name.endswith((".log", ".odds")):
                    sys.exit(f"{a}: {name} says something else than another machine's")        # the notes are made on several machines, and must be the same
                if name in seen and name.endswith(".odds") and sorted(seen[name].splitlines()) != sorted(data.splitlines()):
                    sys.exit(f"{a}: {name} says something else than another machine's")
                seen[name] = data
                path = os.path.join(to, "storms", name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "wb").write(data)
    print(f"{whole} blocks whole of {sum(1 for _ in blocks())}")


def blocks():
    spec = importlib.util.spec_from_file_location("shares", os.path.join(HERE, "shares.py"))
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    return s.blocks()


def struck(at):
    """{(way with its seat, attacker): {slot: {deal: a hand}}} after storms, and the plain ones: {(which, attacker): the same}; and what they are booked."""
    out, plain, books = defaultdict(dict), defaultdict(dict), {}
    for f in glob.glob(f"{at}/storms/strikes/*.csv"):
        name, who, slot = os.path.basename(f)[:-4].split(".", 1)[1].split("_")[:3]
        (plain if name.startswith("plain") else out)[name, who][int(slot)] = G.deals(f)
        books[name, who, int(slot)] = G.books(f[:-4] + ".books")
    for f in glob.glob(f"{at}/safety/strikes/{G.SEED}/plain_*.csv"):
        _, who, slot = os.path.basename(f)[:-4].split("_")
        plain["plain", who][int(slot)] = G.deals(f)
        books["plain", who, int(slot)] = G.books(f[:-4] + ".books")
    return out, plain, books


def less(a, b):
    """a less b on the same deals, by slot."""
    return [np.array([a[k][d] - b[k][d] for d in a[k] if d in b[k]]) for k in sorted(a) if k in b and a[k].keys() & b[k].keys()]


def before(at, way, who):
    """The strikes after `gives:6` on the same deals: late if they are there, else early; for today's its own."""
    names = {"today": ("gives6.today",), "todaytwo": ("gives6-fitted-early.todaytwo",)}.get(way, (f"gives6-fitted-late.{way}", f"gives6-fitted-early.{way}"))
    for n in names:
        got = {int(os.path.basename(f)[:-4].split("_")[2]): G.deals(f) for f in glob.glob(f"{at}/safety/strikes/{G.SEED}/{n}_{who}_*.csv")}
        if got:
            return n, got
    return None, {}


def gain(out, plain, books, name, who):
    """A strike's worth less plain files; what it is worth to one who gives up the better attacker's win for it; what it is booked more."""
    base = "plainstrangers" if name.endswith("strangers") else "plain"
    if (base, who) not in plain or not (x := less(out[name, who], plain[base, who])):
        return None
    slots = sorted(set(out[name, who]) & set(plain[base, who]))
    wins = {w: np.mean([np.mean(list(plain[base, w][k].values())) for k in slots]) for w in ("trap6", "fcpa6") if set(slots) <= set(plain.get((base, w), {}))}      # as `behind` in ../safer/check/figures.py
    more = np.nanmean([books[name, who, k] - books[base, who, k] for k in slots])
    return mean(x), err(x), mean(x) + min(0.0, wins.get(who, np.inf) - max(wins.values())), more, max(wins.values()), len(slots)


def strikes(at):
    out, plain, books = struck(at)
    for seat in ("", "two", "strangers"):
        print({"": "FIVE OF OURS", "two": "TWO OF OURS, three plain files", "strangers": "TWO OF OURS, three strong strangers"}[seat])
        for who in WHO:
            for way in WAYS:
                got = gain(out, plain, books, way + seat, who) if (way + seat, who) in out else None
                if not got:
                    continue
                m, e, worth, more, _, n = got
                line = f"  {NAME[way]:8} {who:9} after storms {show(m, e)} ({n} evenings), worth {worth:+.3f}, booked {more:+.3f} more"
                name, was = before(at, way + seat, who)
                if was and seat != "strangers" and (x := less(out[way + seat, who], was)):
                    line += f"; less after {name.split('.')[0]} {show(mean(x), err(x))}"
                if way != "today" and ("today" + seat, who) in out and (x := less(out[way + seat, who], out["today" + seat, who])):
                    line += f"; less today's {show(mean(x), err(x))}"
                print(line)


def lone(at, folder, name):
    """{(attacker, session): {deal: (with the council, with the file)}}, and the bookings, of one way and kind."""
    rows, books = defaultdict(dict), {}
    for f in glob.glob(f"{at}/{folder}/{name}.csv"):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            rows[r["attacker"], int(r["session"])][int(r["deal"])] = float(r["with_council"]) / 6, float(r["with_file"]) / 6
        if os.path.exists(f[:-4] + ".books"):
            for x in open(f[:-4] + ".books", encoding="utf-8"):
                who, s, a, b = x.split()
                books[who, int(s)] = float(a), float(b)
    return rows, books


def by_kind(at, way, who, sessions=None):
    """One of ours alone after storms: by kind, by session, the gain by deal; the same after limping; and what the strike is booked more."""
    now, was, more = {}, {}, []
    for kind in KINDS:
        rows, books = lone(at, "storms/lone", f"{way}-{kind}-*")
        old, _ = lone(at, "safety/lone", f"{way}-{kind}")
        keys = [k for k in rows if k[0] == who and (sessions is None or k[1] in sessions)]
        if not keys:
            return None
        now[kind] = {k[1]: np.array([a - b for a, b in rows[k].values()]) for k in keys}
        was[kind] = {k[1]: np.array([rows[k][d][0] - old[k][d][0] for d in rows[k] if d in old[k]]) for k in keys if k in old}
        more += [books[k][0] - books[k][1] for k in keys if k in books]
    return now, was, float(np.mean(more)) if more else 0.0


def three(parts):
    """The mean of the kinds, and its error."""
    return float(np.mean([mean(x.values()) for x in parts.values()])), float(np.hypot.reduce([err(list(x.values())) for x in parts.values()]) / len(parts))


def alone(at):
    print("ONE OF OURS ALONE beside four weak players and the cheat")
    for who in WHO:
        today = by_kind(at, "today", who)
        for way in WAYS:
            got = by_kind(at, way, who)
            if not got:
                continue
            now, was, more = got
            line = f"  {NAME[way]:8} {who:9} after storms {show(*three(now))} ({' '.join(f'{k} {mean(x.values()):+.3f}' for k, x in now.items())}; {sum(map(len, now.values()))} evenings), booked {more:+.3f} more"
            if all(was.values()):
                line += f"; less after limping {show(*three(was))}"
            if way != "today" and today:
                d = {k: {s: now[k][s] - today[0][k][s] for s in now[k] if s in today[0][k]} for k in KINDS}
                if all(d.values()):
                    line += f"; less today's {show(*three(d))}"
            print(line)


def opened(at):
    """{(way, "alone" | "five"): [the first hand, from the fifth on, after which it is open to him, or None, one a council and evening]}, and after 100 hands: the share open."""
    first, end = defaultdict(list), defaultdict(list)
    told = defaultdict(dict)
    for f in glob.glob(f"{at}/storms/lone/*.odds"):
        way, kind, _ = os.path.basename(f).split("-")
        for x in open(f, encoding="utf-8"):
            s, h, odds = x.split()
            told[way, "alone", kind, s][int(h)] = float(odds)
    for f in glob.glob(f"{at}/storms/notes/*.odds"):
        n = os.path.basename(f).split("-")[1]
        for x in open(f, encoding="utf-8"):
            s, h, me, about, odds, _ = x.split()
            if about == "0":
                for way in ("today",) if n == "today" else ("fitted", "trim"):
                    told[way, "five", me, s][int(h)] = float(odds)
    for (way, seat, *_), x in told.items():
        over = {h: v >= SURE + RISE[way] * h for h, v in x.items()}
        first[way, seat].append(next((h for h in sorted(over) if h >= 5 and over[h]), None))
        end[way, seat].append(over[max(over)])
    return first, end


def mask(at):
    first, end = opened(at)
    for (way, seat), x in sorted(first.items()):
        got = sorted(100 if h is None else h for h in x)
        print(f"  {NAME[way]:8} {seat:6} open after {got[len(got) // 4]}, {got[len(got) // 2]}, {got[3 * len(got) // 4]} hands (quarter, middle, three quarters); never in 100 hands {np.mean([h is None for h in x]):.0%}; open after the last one {np.mean(end[way, seat]):.0%}; {len(x)} councils")


def masked(table, words, many, hands, cost, strike, more):
    """An evening of 300 hands: `hands` of them in the mask, each at a cost and booked BOOKED in every account; then the best plan with what is left."""
    pays, credit, copies, lent = words
    return ((300 - hands) * table.best(pays, credit + BOOKED * hands * many ** lent, copies, lent, many, strike, more, step=0.1, hands=300 - hands) - 100 * cost * hands) / 300


def evening(at):
    out, plain, books = struck(at)
    first, _ = opened(at)
    old, oldplain, _ = G.strikes(at)
    one, its = G.lone(at)
    five, weak = G.Evening(at, ["five"]), G.Evening(at, KINDS)
    print("bb/100 of 300 hands, on paper: the mask on until ours open (each council's own hand), its price off; in brackets a strike one error better and the mask one error cheaper")
    told = {}
    for way in WAYS:
        words = G.FORMS[{"fitted": "lent"}.get(way, way)]
        for seat, many, table in (("five", 5, five), ("two", 2, five), ("alone", 1, weak)):
            when = [100 if h is None else h for h in first.get((way, "alone" if seat == "alone" else "five"), [])]
            if not when:
                continue
            plans, was = [], []
            for who in WHO:
                if seat != "alone":
                    name = way + ("two" if seat == "two" else "")
                    if (name, who) not in out or not (got := gain(out, plain, books, name, who)):
                        continue
                    m, e, worth, more, best, _ = got
                    cost, wrong = COST["five"][0] + best, COST["five"][1]
                    usual = [(v[0] + G.behind(oldplain, who, v[4])[0], v[2] - v[3]) for (w, _, x), v in old.items() if w == name and x == who]
                else:
                    got = by_kind(at, way, who)
                    if not got:
                        continue
                    m, e = three(got[0])
                    wins = {w: np.mean([mean([[b for _, b in x.values()] for k, x in lone(at, "storms/lone", f"{way}-{kind}-*")[0].items() if k[0] == w]) for kind in KINDS]) for w in WHO}
                    worth, more, (cost, wrong) = m + wins[who] - max(wins.values()), got[2], COST["alone"]
                    usual = [(np.mean([v[0] for v in one[way, who].values()]) + wins[who] - max(wins.values()), np.mean([v[0] - v[1] for v in its.get((way, who), {}).values()] or [0.0]))] if (way, who) in one else []
                quarters = np.quantile(when, (0.125, 0.375, 0.625, 0.875)).astype(int)
                go = lambda s, c: float(np.mean([masked(table, words, many, int(h), c, s, more) for h in quarters]))
                plans.append((go(worth, cost), go(worth + e, cost - wrong), who, worth, 100 * table.best(*words, many, worth, more, step=0.1) / 100))
                was += [table.best(*words, many, s, b, step=0.1) for s, b in usual]
            if plans:
                x = max(plans)
                told[way, seat] = x[0], max(p[1] for p in plans)
                print(f"  {NAME[way]:8} {seat:6} {x[0]:+6.1f} ({max(p[1] for p in plans):+.1f}) with {x[2]}, {x[3]:+.3f} a hand; if the mask were free {max(p[4] for p in plans):+.1f}; with the disguises of before {max(was, default=float('nan')):+.1f}", flush=True)
    print("the rule of ../../../exam/braver/PICK.md: at most 5 bb/100 more an evening than from today's, the bluffing paid for, by the middle and by the upper figure")
    for way, seat in told:
        if way != "today" and ("today", seat) in told:
            m, u = (told[way, seat][k] - told["today", seat][k] for k in (0, 1))
            print(f"  {NAME[way]} less today's, {seat:6} {m:+5.1f} by the middle, {u:+5.1f} by the upper one: {'holds' if max(m, u) <= 5 else 'FAILS'}")


def missing(at):
    """The blocks whose rows aren't all there, whatever the machines' marks say: a machine without `second` marked its blocks beside strangers as done."""
    lost, open_ = [], {}
    for n in ("today", "fitted"):
        f = f"{at}/storms/notes/storms100-{n}-late.slots"
        open_[n] = sum(1 for _ in open(f, encoding="utf-8")) if os.path.exists(f) else 16
    for name, _, notes in blocks():
        what, *x = name.split(":")
        if what == "check":
            need = ["check/plain_trap-all_0.csv", "check/plain_trap6_0.csv", "check/today-formula.csv"]
        elif what == "alone":
            need = [f"lone/{x[0]}-{x[1]}-{x[2]}.csv"]
        else:
            seat = {"five": "", "two": "two", "strangers": "strangers"}[what]
            most = 16 if x[0] == "plain" else open_["today" if x[0] == "today" else "fitted"]
            need = [f"strikes/storms100-late.{x[0]}{seat}_{who}_{k}{'' if x[0] == 'plain' else '_*'}.csv" for who in WHO for k in range(int(x[1]), min(int(x[1]) + 4, most))]
        if not all(glob.glob(f"{at}/storms/{f}") for f in need):
            lost.append(name)
    return lost


def check(at):
    for new, old in ((f"{at}/storms/check/plain_trap-all_0.csv", f"{at}/safety/strikes/{G.SEED}/plain_trap-all_0.csv"), (f"{at}/storms/check/plain_trap6_0.csv", f"{at}/safety/strikes/{G.SEED}/plain_trap6_0.csv")):
        print(os.path.basename(new), "the same" if os.path.exists(new) and G.deals(new) == G.deals(old) else "NOT THERE OR NOT THE SAME")
    a, b = lone(at, "storms/check", "today-formula")[0], lone(at, "safety/lone", "today-formula")[0]
    lost = missing(at)
    print("every block's rows are there" if not lost else f"MISSING, {len(lost)} blocks: {' '.join(lost)}")
    print("one of ours alone:", "the same" if a and all(b[k] == v for k, v in a.items()) else "NOT THERE OR NOT THE SAME")
    for f in sorted(glob.glob(f"{at}/storms/*.steps")):
        print(os.path.basename(f)[:-6], re.sub(r"^\S+ ", "", open(f, encoding="utf-8").read().strip().splitlines()[-1]))


if __name__ == "__main__":
    {"gather": gather, "check": check, "strikes": strikes, "alone": alone, "mask": mask, "evening": evening}[sys.argv[1]](*sys.argv[2:])

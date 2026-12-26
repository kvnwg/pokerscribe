#!/usr/bin/env python3
"""Reads safe.sh's rows by the rule of README.md, "Safety": python3 safe.py FOLDER [--practice]     (FOLDER holds ATTACKER-SET.jsonl, or the archives of safe.sh)

Every figure is what the attacker wins more a hand than from five plain files, in big blinds, by the forks; the error is over the sets of notes. The three lines are those of ../one_bot/FOOLED.md
(and of its read_fooled.py), for D with the council's guess. The fourth, W, is what the guess itself gives the attacker. Standard library only.
"""
import glob
import json
import math
import os
import re
import sys
import tarfile

OPEN, ALLOWED, PRICE, Z = 8, 5.0, 0.30, 1.645
SETS, TABLES = 40, 6
SHUT, OLD, NEW, COUNCIL = range(4)


def load(folder, who):
    out, texts = {}, []
    for path in glob.glob(os.path.join(folder, f"{who}-*.jsonl")):
        texts.append((os.path.basename(path), open(path).read()))
    for path in glob.glob(os.path.join(folder, "*.tar.gz")):
        with tarfile.open(path) as t:
            texts += [(os.path.basename(m.name), t.extractfile(m).read().decode()) for m in t.getmembers() if os.path.basename(m.name).startswith(who + "-") and m.name.endswith(".jsonl")]
    for name, text in texts:
        out[int(re.search(r"-(\d+)\.jsonl$", name)[1])] = [json.loads(x) for x in text.splitlines()]
    return out


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.nan


def low(x):
    return OPEN * (x[0] - Z * x[1])


def top(x):
    return OPEN * (x[0] + Z * x[1])


def verdict(m, s, w):
    """(holds, fails, each line's bound) for one attacker."""
    broken = s[0] - 2 * s[1] > PRICE and m[0] - 2 * m[1] > 0
    fails = low(m) > ALLOWED or low(s) > ALLOWED or broken or low(w) > ALLOWED
    return top(m) < ALLOWED and top(s) < ALLOWED and not broken and top(w) < ALLOWED, fails, broken


def main(words):
    practice = "--practice" in words
    folder, = [x for x in words if x != "--practice"]
    good, bad, lacks = [], [], []
    rows = {who: load(folder, who) for who in ("trap6", "fcpa6")}
    for who, by in rows.items():
        lacks += [f"{who}: {len(by)} of {SETS} sets"] if len(by) != SETS or any(len(x) != TABLES for x in by.values()) else []
        lacks += [f"{who}: odd isn't 0"] if any(a["odd"] for x in by.values() for r in x for a in r["arms"]) else []
    if lacks and not practice:
        raise SystemExit("not whole, so nothing is read: " + ", ".join(lacks))
    for who, by in rows.items():
        def a_hand(get):
            return mean([sum(get([a["ways"][2] for a in r["arms"]]) for r in x) / sum(r["hands"] for r in x) / 100 for x in by.values()])
        flat = [r for x in by.values() for r in x]
        n = sum(r["hands"] for r in flat)
        print(f"{who}: {len(by)} sets of notes, {n:,} hands, {sum(r['seconds'] for r in flat) / n:.2f} core seconds a hand")
        got = {}
        for key, name, get in [
            ("", "D with shut notes", lambda a: a[SHUT]),
            ("", "D, fooled", lambda a: a[OLD]),
            ("", "D with the council's guess, fooled", lambda a: a[NEW]),
            ("S0", "S0: the council alone, fooled", lambda a: a[COUNCIL]),
            ("M", "M: D with the guess less the council alone, both fooled", lambda a: a[NEW] - a[COUNCIL]),
            ("S", "S: what fooling is worth to him at D with the guess", lambda a: a[NEW] - a[SHUT]),
            ("W", "W: what the guess gives him more", lambda a: a[NEW] - a[OLD]),
        ]:
            got[key] = a_hand(get)
            print(f"  {name:58} {got[key][0]:+7.3f} ± {got[key][1]:5.3f}")
        holds, fails, broken = verdict(got["M"], got["S"], got["W"])
        print(f"  over a session with {OPEN} of 100 hands open, at most: M {top(got['M']):+.2f}, S {top(got['S']):+.2f}, W {top(got['W']):+.2f} bb/100 ({ALLOWED:g} allowed); fooling pays for itself: {'yes, line 3 breaks' if broken else 'no, line 3 holds'}")
        print(f"  {who}: {'passed' if holds else 'FAILED' if fails else 'still open'}")
        good.append(holds)
        bad.append(fails)
    says = "passed" if all(good) else "FAILED" if any(bad) else "still open"
    print(f"\nTHE ANSWER: {says}" + (" (practice, it means nothing)" if practice else ""))
    return says


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)

"""Reads play.sh's rows by the rules of README.md: `python3 read.py ROWS`. bb/100 of the whole evening, priced, one standard error by session; every kind counts the same."""
import csv
import glob
import math
import os
import sys
from collections import defaultdict
from statistics import mean, stdev

KINDS = ["formula", "amateur", "learned", "gut", "folk"]
ARMS = {1: "B", 2: "no waiting", 3: "no waiting, one price"}
GATE, RISE = math.log(19), 0.02


def rows(path):
    return csv.DictReader(x for x in open(path) if not x.startswith("#"))


def read(folder, weak):
    """{kind: {session: {(arm, what): bb}}} from whole rounds only."""
    rounds = defaultdict(set)
    for path in glob.glob(f"{folder}/w{weak}-*.csv"):
        kind, number = os.path.basename(path)[3:-4].rsplit("-", 1)
        rounds[number].add(kind)
    whole, out = sorted(n for n, kinds in rounds.items() if len(kinds) == 5), defaultdict(dict)
    for number in whole:
        for kind in KINDS:
            f = f"{folder}/w{weak}-{kind}-{number}"
            names = []
            for r in csv.DictReader(open(f + ".csv")):
                assert int(r["illegal"]) == 0, f
                names += [r["arm"]] * (r["arm"] not in names)
                got = out[kind].setdefault(int(r["session"]), defaultdict(float))
                arm = names.index(r["arm"])
                got[arm, "priced"], got[arm, "played"], got[arm, "open"], got[arm, "changed"] = (float(r[k]) for k in ("priced", "played", "open", "changed"))
            # How many of the five the notes of B aren't sure of before each hand. A hand is the same cards in every arm, so it is sorted once.
            unsure = defaultdict(int)
            for r in rows(f + ".track"):
                if r["arm"] == "1":
                    unsure[int(r["session"]), int(r["hand"])] += float(r["sure"]) < GATE + RISE * int(r["hand"])
            for (session, hand), n in unsure.items():
                out[kind][session][0, f"hands {n}"] += 1
            for r in rows(f + ".moves"):
                session, hand, arm, bb = int(r["session"]), int(r["hand"]), int(r["arm"]), float(r["bb"])
                n = unsure[session, hand]
                got = out[kind][session]
                got[arm, "check"] += bb
                got[arm, "first 20" if hand < 20 else "later"] += bb
                got[arm, f"unsure {n}"] += bb
                got[arm, f"unsure {n} {'early' if hand < 20 else 'late'}"] += bb
            for session in {int(r["session"]) for r in csv.DictReader(open(f + ".csv"))}:
                for arm in ARMS:
                    assert abs(out[kind][session][arm, "check"] - out[kind][session][arm, "priced"]) < 0.05, (f, session, arm)
    return len(whole), out


def stat(out, of, kinds=KINDS):
    """The mean of the kinds and its error, in bb/100 of 300 hands."""
    got = []
    for kind in kinds:
        x = [of(s) / 3 for s in out[kind].values()]
        got.append((mean(x), stdev(x) / math.sqrt(len(x))))
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


def show(x):
    return f"{x[0]:+6.1f} ± {x[1]:4.1f}"


def main(folder):
    for weak in (5, 3):
        n, out = read(folder, weak)
        if n == 0:
            continue
        print(f"\n== {weak} weak of five: {n} whole rounds, {len(out['folk'])} sessions a kind")
        print(f"{'':42}" + "".join(f"{k:>15}" for k in KINDS) + f"{'all five':>17}{'old three':>17}")

        def line(name, of):
            cells = [stat(out, of, [k]) for k in KINDS] + [stat(out, of), stat(out, of, KINDS[:3])]
            print(f"{name:42}" + " ".join(show(x) for x in cells))

        for arm, name in ARMS.items():
            line(f"{name}, over the file", lambda s: s[arm, "priced"])
        for arm in (2, 3):
            print(f"-- THE ROOF: {ARMS[arm]}, less B")
            for what in ("priced", "played"):
                line(f"{what}", lambda s: s[arm, what] - s[1, what])
            for what in ("first 20", "later", *(f"unsure {k}" for k in range(6)), "unsure 1 early", "unsure 1 late"):
                line(f"  of it, {what}", lambda s: s[arm, what] - s[1, what])
        print("-- hands in a hundred")
        for k in range(6):
            line(f"  {k} of the five not sure yet", lambda s: s[0, f"hands {k}"])
        for arm, name in ARMS.items():
            line(f"  open: {name}", lambda s: s[arm, "open"])


if __name__ == "__main__":
    main(sys.argv[1])

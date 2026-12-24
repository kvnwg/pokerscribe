"""Reads weak.sh's and attack.sh's results by the rule of ../AS_BASE.md. Standard library only.

    python3 -I read.py OUT [EXAM]

EXAM: the folder with the first real exam's raw files (../../exam/first/results/raw.tar.xz, unpacked). With it the first
sessions are compared with R4's one by one, and the attacker's deals with R+'s. Everything is in bb/100 with one
standard error. The rule's numbers were written down before the first real session and are here only."""
import csv
import glob
import json
import math
import os
import re
import sys

KINDS, SEEDS = ("formula", "amateur", "learned"), (1316710, 1316711)
# The first real exam, 18,000 sessions each, as `exam play` prints them (the manager's table of 24 December 2026).
OURS = {
    "R4": {1316710: ((27.12, 0.35), (12.81, 0.42), (34.45, 0.44)), 1316711: ((26.08, 0.36), (12.17, 0.43), (34.39, 0.44))},
    "R+": {1316710: ((26.54, 0.36), (10.22, 0.43), (35.21, 0.44)), 1316711: ((25.92, 0.36), (9.96, 0.44), (34.64, 0.44))},
    "L4096": {1316710: ((31.95, 0.37), (16.17, 0.46), (36.50, 0.45)), 1316711: ((31.20, 0.37), (15.92, 0.47), (35.27, 0.45))},
}
KIND_BAR, MEAN_BAR, ATTACK_BAR, WIDE = -2.0, -8.0, 10.0, 1.96


def mean(xs):
    """The mean and its standard error."""
    n, m = len(xs), sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 1 else math.inf


def pooled(parts):
    """The average of independent figures, each counted once."""
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(s * s for _, s in parts)) / len(parts)


def minus(a, b):
    return a[0] - b[0], math.hypot(a[1], b[1])


def show(x):
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def verdict(kinds, average, attack):
    """The rule. ``kinds``: the bot minus R4 at each weak kind. ``average``: over the three. ``attack``: what fcpa6 wins
    more from it than from R+, or None. Each is (estimate, error)."""
    if average[0] < MEAN_BAR:
        return "no"
    if attack is None:
        return "open: fcpa6 is missing"
    if attack[0] - 2 * attack[1] > ATTACK_BAR:
        return "no"
    if attack[0] > ATTACK_BAR:
        return "open: fcpa6 wins more than 10 more, but not by 2 errors"
    if all(m - WIDE * s > KIND_BAR for m, s in kinds):
        return "yes, as it is"
    return "only with the council on top"


def weak(out):
    """By seed and kind: the sessions in order, and how the bot answered. A gap or an unusable answer stops the reading."""
    got = {}
    for path in glob.glob(os.path.join(out, "weak-*.json")):
        seed, kind, first = re.fullmatch(r"weak-(\d+)-(\w+)-(\d+)\.json", os.path.basename(path)).groups()
        with open(path, encoding="utf-8") as f:
            line = json.load(f)
        bot = line["outside_arms"][0]
        if line["illegal"] != [0] or bot["refused"] or bot["bad_answers"] or line["hands"] != 300 or line["first"] != int(first):
            sys.exit(f"{path}: this part can't be used")
        got.setdefault((int(seed), kind), {})[int(first)] = (line["kept"][0], bot)
    whole = {}
    for key, parts in got.items():
        sessions, answered, decisions = [], {}, 0
        for first in sorted(parts):
            if first != len(sessions):
                break       # only what follows without a gap
            sessions += parts[first][0]
            decisions += parts[first][1]["decisions"]
            for how, x in parts[first][1]["by_answer"].items():
                a = answered.setdefault(how, [0, 0.0, 0.0])
                a[:] = a[0] + x["hands"], a[1] + x["sums"][0], a[2] + x["sums"][1]
            for how, n in parts[first][1]["sources"].items():
                answered.setdefault("decisions: " + how, [0, 0.0, 0.0])[0] += n
        whole[key] = sessions, answered, decisions
    return whole


def deals(out, how, seed=1316712):
    """The attacker's result a deal, from deal 0 on without a gap."""
    got = {}
    for path in glob.glob(os.path.join(out, f"{how}-{seed}-*.csv")):
        with open(path, newline="", encoding="utf-8") as f:
            got.update({int(x["deal"]): float(x["all_in_equity"]) / int(x["hands"]) for x in csv.DictReader(f)})
    return in_a_row(got)


def in_a_row(got):
    """The figures of deals 0, 1, 2 and so on, as far as there is no gap."""
    out = []
    while len(out) in got:
        out.append(got[len(out)])
    return out


def exam_deals(exam, how, who):
    got = {}
    for path in glob.glob(os.path.join(exam, "**", f"exam-attack-{how}-{who}-*.json"), recursive=True):
        with open(path, encoding="utf-8") as f:
            x = json.load(f)
        got.update(enumerate(x["deals"], x["first"]))
    return in_a_row(got)


def main(out, exam=None):
    whole = weak(out)
    print("Weak tables: the outside bot, then minus each of ours (18,000 other sessions of the same tables)\n")
    print("| Seed | Kind | Sessions | It wins | Minus R4 | Minus R+ | Minus L4096 |\n|" + " --- |" * 7)
    diffs = {k: [] for k in KINDS}
    for seed in SEEDS:
        for i, kind in enumerate(KINDS):
            if (seed, kind) not in whole:
                continue
            it = mean(whole[seed, kind][0])
            less = {n: minus(it, x[seed][i]) for n, x in OURS.items()}
            diffs[kind].append(less["R4"])
            print(f"| {seed:,} | {kind} | {len(whole[seed, kind][0]):,} | {show(it)} | " + " | ".join(show(less[n]) for n in OURS) + " |")
    print("\n| How it answered in the hand | " + " | ".join(KINDS) + " |\n|" + " --- |" * 4)
    ways = sorted({h for _, answered, _ in whole.values() for h in answered})
    for how in ways:
        cells = []
        for kind in KINDS:
            of = [(answered.get(how, [0, 0.0, 0.0]), len(s), n) for (_, k), (s, answered, n) in whole.items() if k == kind]
            n = sum(x[1] for x in of)
            if how.startswith("decisions: "):
                cells.append(f"{100 * sum(x[0][0] for x in of) / max(1, sum(x[2] for x in of)):.2f}%")
            elif n:
                hands, m = sum(x[0][0] for x in of), sum(x[0][1] for x in of) / n
                se = math.sqrt(max(0.0, sum(x[0][2] for x in of) / n - m * m) / n)
                cells.append(f"{100 * hands / (300 * n):.2f}% of hands, adds {m:+.2f} ± {se:.2f}")
        print(f"| {how} | " + " | ".join(cells) + " |")
    if exam:
        print("\nThe sessions the exam kept one by one, the outside bot minus R4 on the same cards:")
        for (seed, kind), (sessions, _, _) in sorted(whole.items()):
            path, = glob.glob(os.path.join(exam, "**", f"exam-play-versions-{SEEDS.index(seed) + 1}-{kind}.json"), recursive=True)
            with open(path, encoding="utf-8") as f:
                line = json.load(f)
            r4 = line["kept"][line["names"].index("r4")]
            pairs = [a - b for a, b in zip(sessions, r4)]
            print(f"  {seed} {kind}: {show(mean(pairs))} over {len(pairs):,}")
    attack = None
    for how in ("fcpa6", "wide-t"):
        won = deals(out, how)
        if won:
            print(f"\n{how} wins {show(mean(won))} from the outside bot, {len(won):,} deals")
            for who in ("r-plus", "r4", "l4096") if exam else ():
                theirs = exam_deals(exam, how, who)
                n = min(len(won), len(theirs))
                more = mean([a - b for a, b in zip(won[:n], theirs[:n])])
                print(f"  more than from {who}, the same {n:,} deals: {show(more)}")
                if (how, who) == ("fcpa6", "r-plus"):
                    attack = more
    if all(len(diffs[k]) == len(SEEDS) for k in KINDS):
        kinds = [pooled(diffs[k]) for k in KINDS]
        average = pooled(kinds)
        print("\nMinus R4, both seeds: " + ", ".join(f"{k} {show(x)} (from {x[0] - WIDE * x[1]:+.2f})" for k, x in zip(KINDS, kinds))
              + f". The three together: {show(average)}")
        print("The reading: " + verdict(kinds, average, attack))
    else:
        print("\nThe reading: open: a kind or a seed is missing")


if __name__ == "__main__":
    main(*sys.argv[1:])

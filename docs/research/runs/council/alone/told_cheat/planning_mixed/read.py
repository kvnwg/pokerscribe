"""What planning ahead (ahead=12:2 behind trust=10:0.3) brings at the mixed tables. README.md here, "How it is read".

    python3 read.py NEW OLD[,OLD...]      NEW: play.sh's folder; OLD: the folders with the rows of the same forms without the two words (../upper/lines.sh, with ONE=10:0.3 for the told form)"""
import csv, glob, os, re, sys
from collections import defaultdict
from math import sqrt
from statistics import mean, stdev

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "upper"))
from lines import figure, rows                                       # noqa: E402

KINDS, LINE, NAMES = ("formula", "folk", "amateur", "learned"), (10, 0.3), {"a": "a, the told form", "b": "b, our best bot untold"}


def form(word):
    """a: the told form with fits=10:0.3; b: our best bot untold; and whether it plans"""
    if "rise=" not in word or not ("fits=10:0.3" in word or "fits=" not in word and "clean=" not in word and "rise=0.02" in word):
        return None, False
    return "a" if "fits=" in word else "b", "ahead=" in word


def shut_and_open(path):
    """Of the hands of the only arm: how many had the council open to everybody in at one of our decisions (one of the two doors; without them, the gate), and in how many of those every such decision was over the lock's line"""
    shut, hands, now = 0, 0, None
    for line in [*open(path), "H,0,0,0"]:
        if line[0] == "H":
            if now and now[1]:
                hands += 1
                shut += all(now[1])
            head, *rest = line.strip().split(";")
            _, arm, _, hand = head.split(",")
            who = {}
            for x in rest if arm == "1" else []:
                x = x.split(",")
                bits = x[8:] if len(x) >= 8 else x[4:]
                who[x[0]] = ("1" in x[5][2:] if len(x) >= 8 else float(x[1]) > 0, bool(bits) and float(bits[0]) > LINE[0] + LINE[1] * int(hand))
            now = (who, []) if arm == "1" else None
        elif now:
            ids = line.strip().split(",")[5]
            if ids and all(now[0][p][0] for p in ids):
                now[1].append(any(now[0][p][1] for p in ids))
    return shut, hands


def load(folder):
    """{(form, plans): {(table, session): (priced, chips over the plain file, blinds)}}, and the moves of each hand"""
    figures, moves = defaultdict(dict), defaultdict(lambda: defaultdict(set))
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        if f.endswith(".moves.csv") or not re.search(r"(^|-)m[23]-", os.path.basename(f)):
            continue
        table, plain, order = re.search(r"m[23]-\w+-\d", os.path.basename(f))[0], {}, []
        for r in rows(f):
            if r["arm"] == "plain":
                plain[r["session"]] = float(r["played"])
            else:
                order += [r["arm"]] if r["arm"] not in order else []
                if form(r["arm"])[0]:
                    figures[form(r["arm"])][table, int(r["session"])] = float(r["priced"]), float(r["played"]) - plain[r["session"]]
        for r in rows(f[:-4] + ".moves.csv"):
            if form(order[int(r["arm"]) - 1])[0]:
                moves[form(order[int(r["arm"]) - 1])][table, int(r["session"]), int(r["hand"])].add((r["street"], r["pot"], r["bet"], r["ours_in"], r["move"]))
    return figures, moves


def main(new, old):
    figures, moves = load(new)
    for at in old.split(","):
        for mine, its in zip((figures, moves), load(at)):
            for k, v in its.items():
                mine[k].update({x: y for x, y in v.items() if x not in mine[k]})
    say = lambda by: "{:+.1f} ± {:.1f}".format(*figure(by))
    for arm in "ab":
        files = [f for f in sorted(glob.glob(os.path.join(new, arm + "-*.csv"))) if not f.endswith(".moves.csv")]
        whole = [r for r in "012" if sum(os.path.basename(f).startswith(f"{arm}-{r}-") for f in files) == 16]
        if not whole:
            print(f"{NAMES[arm]}: no round is whole ({len(files)} tables)")
            continue
        its, before = figures[arm, True], figures[arm, False]
        files = [f for f in files if os.path.basename(f).split("-")[1] in whole]
        played = sorted({(re.search(r"m[23]-\w+-\d", f)[0], int(r["session"])) for f in files for r in rows(f)})
        print(f"{NAMES[arm]}: {len(played)} sessions, {len(whole)} whole rounds")
        for i, name in enumerate(("priced", "chips")):
            by = lambda want, f=lambda k: (its[k][i] - before[k][i]) / 3: {t: [f(k) for k in played if k[0].split("-")[1] == t and want(k)] for t in KINDS}
            every = [(its[k][i] - before[k][i]) / sqrt(300) for k in played]
            print(f"  {name}: all {say(by(lambda k: True))}; two weak {say(by(lambda k: k[0][1] == '2'))}, three weak {say(by(lambda k: k[0][1] == '3'))}; " + ", ".join(f"{t} {say({t: x})}" for t, x in by(lambda k: True).items()) + f"; noise a hand {stdev(every):.2f} blinds")
            print(f"    over the plain file: without {say(by(lambda k: True, lambda k: before[k][i] / 3))}, with {say(by(lambda k: True, lambda k: its[k][i] / 3))}")
        differs = lambda ks: mean(moves[arm, True].get((*k, h), set()) != moves[arm, False].get((*k, h), set()) for k in ks for h in range(300))
        print(f"  hands with a move that differs: {differs(played):.1%}; " + ", ".join(f"{t} {differs([k for k in played if k[0].split('-')[1] == t]):.1%}" for t in KINDS))
        core = lambda fs: sum(sum(map(float, open(f[:-4] + ".time").read().split()[-2:])) for f in fs) / (1200 * len(fs))
        base = sorted(glob.glob(os.path.join(new, {"a": "told", "b": "ours"}[arm] + "-*.time")))
        print(f"  core seconds a hand: {core(files):.3f}" + (f"; at the two tables of the check {core([x for x in files if any(x.split(arm + '-0-')[-1][:-4] == b.split('-0-')[-1][:-5] for b in base)] or files):.3f}, without the two words {core([b[:-5] + '.csv' for b in base]):.3f}" if base else ""))
        shut = defaultdict(list)
        for f in files:
            shut[re.search(r"m[23]-(\w+)-\d", f)[1]].append(shut_and_open(f[:-4] + ".books"))
        print("  the lock shuts planning, of the open hands: " + ", ".join("{} {} of {} ({:.1%})".format(t, a, b, a / max(b, 1)) for t in KINDS for a, b in [map(sum, zip(*shut[t]))]))


if __name__ == "__main__":
    main(*sys.argv[1:])

"""What each line of fits= keeps for us at the mixed tables. README.md here, "What each line of `fits=` keeps for us".

    python3 lines.py ROWS[,ROWS...] [PLAYED]      ROWS: lines.sh's folder and its OLD one; PLAYED: lines.sh with ONE=..., to check the reading-off

The told form was played with a line that shuts nobody out (fits=100:100). A move of its council counts under a line if everybody still in was under it when the hand started, or if B's door was open to all of them;
else our file's move stands, which is worth 0 here. bb/100 of all hands, one standard error by session, every kind the same."""
import csv, glob, os, re, sys
from collections import defaultdict
from math import sqrt
from statistics import mean, stdev

LINES = [(10, 0.1), (10, 0.15), (10, 0.2), (10, 0.3), (6, 0.1)]
EXAM = ("formula", "amateur", "learned")


def book(path):
    """{session: {hand: ({player: (told door open, B's door open, bits when the hand started)}, decisions)}} of the first arm; the doors as they were at the start or at one of our decisions"""
    out, now = defaultdict(dict), None
    for line in open(path):
        if line[0] == "H":
            head, *rest = line.strip().split(";")
            _, arm, session, hand = head.split(",")
            now, who = None, {}
            for x in rest if arm == "1" else []:
                p, _, _, _, _, doors, _, _, *bits = x.split(",")
                who[int(p)] = (doors[2] == "1", doors[3] == "1", float(bits[0]) if bits else 0.0)
            if arm == "1":
                now = out[int(session)].setdefault(int(hand), (who, []))
        elif now:
            _, street, pot, bet, ours, ids = line.strip().split(",")
            now[1].append((int(street), round(float(pot) * 100), round(float(bet) * 100), round(float(ours) * 100), {int(c) for c in ids}))
    return out


def rows(path):
    return csv.DictReader(x for x in open(path) if x[0] != "#")


def priced(folders):
    """{(table, session): {"T", "B" or the line played: bb/100}}; B's rows and the endless told door's of an older folder too"""
    out = defaultdict(dict)
    for f in (f for at in folders for f in sorted(glob.glob(os.path.join(at, "m*.csv"))) if not f.endswith(".moves.csv")):
        for r in rows(f):
            if "rise=" in r["arm"]:
                m = re.search(r"&(fits|clean)=([\d.:]+)", r["arm"])
                out[os.path.basename(f)[:-4], int(r["session"])][m[1] + "=" + m[2] if m else "B"] = float(r["priced"]) / 3
    return out


def over(hands, h, who, line):
    return any(hands[h][0][p][2] > line[0] + line[1] * h for p in who)


def figure(by):
    """{kind: [a figure a session]}: the mean of the kinds and its error"""
    return mean(map(mean, by.values())), sqrt(sum(stdev(v) ** 2 / len(v) for v in by.values())) / len(by)


def main(folders, played=None):
    folders = folders.split(",")
    alone, real = priced(folders), priced([played]) if played else {}
    gain, left, shares, checks, wrong, unmatched = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(lambda: [0, 0])), defaultdict(lambda: defaultdict(list)), [0, 0], 0
    for f in sorted(glob.glob(os.path.join(folders[0], "m*.csv"))):
        if f.endswith(".moves.csv"):
            continue
        table, moves = os.path.basename(f)[:-4], defaultdict(list)
        kind = table.split("-")[1]
        for r in rows(f[:-4] + ".moves.csv"):
            if r["arm"] == "1":
                moves[int(r["session"])].append(r)
        for s, hands in book(f[:-4] + ".books").items():
            two, mine = alone[table, s], []
            for r in moves[s]:
                h, key = int(r["hand"]), (int(r["street"]), int(r["pot"]), int(r["bet"]), int(r["ours_in"]))
                fits = [a[4] for a in hands[h][1] if a[:4] == key and len(a[4]) == int(r["live"])]
                unmatched += not fits
                who = fits[0] if fits else set()
                mine.append((h, who, float(r["bb"]) / 3, bool(who) and all(hands[h][0][p][1] for p in who)))
            wrong[0] = max(wrong[0], abs(sum(x[2] for x in mine) - two["fits=100:100"]))
            if "clean=900:0.19" in two:
                wrong[1] = max(wrong[1], abs(two["clean=900:0.19"] - two["fits=100:100"]))
            gain[kind].append(two["fits=100:100"] - two["B"])
            opened = [(h, [a[4] for a in at if a[4] and all(who[p][0] or who[p][1] for p in a[4]) and not all(who[p][1] for p in a[4])]) for h, (who, at) in hands.items()]
            for line in LINES:
                kept = sum(bb for h, who, bb, free in mine if free or not over(hands, h, who, line))
                left[line][kind].append(kept - two["B"])
                n = shares[line][kind]
                n[0] += sum(any(not over(hands, h, who, line) for who in at) for h, at in opened)
                n[1] += sum(bool(at) for _, at in opened)
                word = f"fits={line[0]}:{line[1]:g}"
                if word in real.get((table, s), {}):
                    checks[word][kind].append((kept - two["B"], real[table, s][word] - two["B"]))
    kinds = [k for k in (*EXAM, "folk", "gut") if k in gain]
    exam = lambda by: figure({k: by[k] for k in EXAM if k in by})
    print("sessions: " + ", ".join(f"{k} {len(gain[k])}" for k in kinds) + f"; moves without a decision in the book: {unmatched}; the moves' sum is off the session's by {wrong[0]:.4f} at most, the old endless purse's by {wrong[1]:.4f}")
    say = lambda x: f"{x[0]:+.2f} ± {x[1]:.2f}"
    print("line | over B: " + ", ".join(kinds) + " | the exam's three | all | kept: the exam's three, folk, all | open hands kept")
    print("no line | " + ", ".join(say(figure({k: gain[k]})) for k in kinds) + f" | {say(exam(gain))} | {say(figure(gain))}")
    for line in LINES:
        by, n = left[line], shares[line]
        lost = {k: [a - b for a, b in zip(gain[k], by[k])] for k in kinds}
        part = lambda a, b: f"{a[0] / b[0]:.0%}"
        print(f"{line[0]} + {line[1]:g} | " + ", ".join(say(figure({k: by[k]})) for k in kinds) + f" | {say(exam(by))} | {say(figure(by))} | {part(exam(by), exam(gain))}, "
              + (part(figure({'folk': by['folk']}), figure({'folk': gain['folk']})) if "folk" in kinds else "-") + f", {part(figure(by), figure(gain))} | " + ", ".join(f"{k} {n[k][0] / max(n[k][1], 1):.0%}" for k in kinds) + f" | it costs {say(figure(lost))}, the exam's three {say(exam(lost))}" + (f", folk {say(figure({'folk': lost['folk']}))}" if "folk" in kinds else ""))
    for word, by in checks.items():
        for name, part in [(k, {k: x}) for k, x in by.items()] + [("together", by)]:
            a, b, c = (say(figure({k: [f(y) for y in x] for k, x in part.items()})) for f in (lambda y: y[0], lambda y: y[1], lambda y: y[0] - y[1]))
            print(f"played, {word}, {name}, {sum(map(len, part.values()))} sessions, over B: read off {a}, played {b}, the difference {c}")


if __name__ == "__main__":
    main(*sys.argv[1:])

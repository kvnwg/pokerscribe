"""What the told door's two lines together keep for us at the mixed tables: the lock `fits=` and a cap on what one hand may say for "not like us". README.md here.

    python3 ours.py ROWS      ROWS: `../upper/rows.tar.xz` of claude/mixed-pots-1 unpacked (its folders lines and old)

Read off as `../upper/lines.py` there does it: a move of the told form's council counts if B's door was open to everybody still in, or if each of them was under the lock's line and over the gate's when the hand
started; else our file's move stands. bb/100 over B untold on the same cards, every kind the same, one standard error by session. B's own door is left as it is."""
import csv, glob, os, sys
from collections import defaultdict
from math import sqrt
from statistics import mean, stdev

EXAM = ("formula", "amateur", "learned")
GATES = [("as it stands", 99.0, 0.04), ("rise 0.1", 99.0, 0.1), ("cap 1.5, flat", 1.5, 0.0), ("cap 1, flat", 1.0, 0.0)]
LOCKS = [(100, 100), (10, 0.3), (10, 0.2), (10, 0.15), (10, 0.1)]


def rows(path):
    return csv.DictReader(x for x in open(path) if x[0] != "#")


def book(path):
    """{session: {hand: ({player: (B's door open, bits, {cap: sureness})}, decisions)}} of the first arm"""
    out, now, last, capped = defaultdict(dict), None, {}, {}
    for line in open(path):
        if line[0] == "H":
            head, *rest = line.strip().split(";")
            _, arm, session, hand = head.split(",")
            now, who = None, {}
            if arm != "1":
                continue
            for x in rest:
                p, _, sure, _, _, doors, _, _, *bits = x.split(",")
                key, sure = (int(session), int(p)), float(sure)
                before = capped.get(key, {})
                capped[key] = {cap: before.get(cap, 0.0) + min(cap, sure - last.get(key, 0.0)) for _, cap, _ in GATES}
                last[key] = sure
                who[int(p)] = doors[3] == "1", float(bits[0]) if bits else 0.0, capped[key]
            now = out[int(session)].setdefault(int(hand), (who, []))
        elif now:
            _, street, pot, bet, ours, ids = line.strip().split(",")
            now[1].append((int(street), round(float(pot) * 100), round(float(bet) * 100), round(float(ours) * 100), {int(c) for c in ids}))
    return out


def main(at):
    untold, form = {}, {}
    for f in (f for d in ("old", "lines") for f in sorted(glob.glob(os.path.join(at, d, "m*.csv")))):
        if not f.endswith(".moves.csv"):
            for r in rows(f):
                if "rise=" in r["arm"] and "clean=" not in r["arm"]:
                    (form if "fits=100:100" in r["arm"] else untold)[os.path.basename(f)[:-4], int(r["session"])] = float(r["priced"]) / 3
    kept, off = defaultdict(lambda: defaultdict(list)), 0.0
    for f in sorted(glob.glob(os.path.join(at, "lines", "m*.books"))):
        table, moves = os.path.basename(f)[:-6], defaultdict(list)
        for r in rows(f[:-6] + ".moves.csv"):
            if r["arm"] == "1":
                moves[int(r["session"])].append(r)
        for s, hands in book(f).items():
            sums = defaultdict(float)
            for r in moves[s]:
                h, key, bb = int(r["hand"]), (int(r["street"]), int(r["pot"]), int(r["bet"]), int(r["ours_in"])), float(r["bb"]) / 3
                who = [hands[h][0][p] for p in next(a[4] for a in hands[h][1] if a[:4] == key and len(a[4]) == int(r["live"]))]
                free = all(x[0] for x in who)
                for name, cap, rise in GATES:
                    for lock in LOCKS:
                        # with today's gate the move itself says that the door was open, the moves of the hand being played among the evidence
                        gate = cap == 99.0 and rise == 0.04 or all(x[2][cap] >= 2.94 + rise * h for x in who)
                        sums[name, lock] += bb if free or gate and all(x[1] <= lock[0] + lock[1] * h for x in who) else 0.0
            off = max(off, abs(sums[GATES[0][0], LOCKS[0]] - form[table, s]))
            for name, _, _ in GATES:
                for lock in LOCKS:
                    kept[name, lock][table.split("-")[1]].append(sums[name, lock] - untold[table, s])
    figure = lambda by: f"{mean(map(mean, by.values())):+.1f} ± {sqrt(sum(stdev(v) ** 2 / len(v) for v in by.values())) / len(by):.1f}"
    print(f"the moves' sum is off the session's by {off:.4f} at most; sessions a kind: " + ", ".join(f"{k} {len(v)}" for k, v in kept[GATES[0][0], LOCKS[0]].items()))
    print("| the gate | the lock | the exam's three | formula | amateur | learned | folk | all four | it costs against the lock as it stands |\n|---|---|---:|---:|---:|---:|---:|---:|---:|")
    stands = kept[GATES[0][0], (10, 0.3)]
    for name, _, _ in GATES:
        for lock in LOCKS:
            by = kept[name, lock]
            exam = {k: by[k] for k in EXAM}
            print(f"| {name} | {'none' if lock[0] == 100 else f'{lock[0]} + {lock[1]:g}'} | {figure(exam)} | " + " | ".join(figure({k: by[k]}) for k in (*EXAM, "folk")) + f" | {figure(by)} | {figure({k: [a - b for a, b in zip(stands[k], by[k])] for k in by})} |")


if __name__ == "__main__":
    main(*sys.argv[1:])

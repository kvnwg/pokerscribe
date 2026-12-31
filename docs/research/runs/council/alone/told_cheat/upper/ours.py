"""The upper lines played: what each keeps over B untold at the mixed tables, by thirds of the evening, and who is over each line. README.md here, "The rule".

    python3 ours.py ROWS [OLD]      ROWS: the folder of ours.sh, w5-* of WEAK=1 in it too; OLD: ../clean's rows, whose B untold has to be the same

bb/100 of all hands, one standard error by session, every kind of table the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

LINES, ORDER = ("6:0.3", "6:0.4", "6:0.5"), (0, 2, 4, 1, 3)       # the chairs of the weak ones, room.rs


def both(by):
    parts = [(mean(x), stdev(x) / len(x) ** .5 if len(x) > 1 else 0.0) for x in by.values()]
    return sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)


def show(x):
    return f"{x[0]:+.1f} ± {x[1]:.1f}"


def tables(at, first="m"):
    """{(kind of table, session): {arm: [priced a session of 300 hands, and by thirds], bb/100}}"""
    out = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(at, first + "*.csv"))):
        if f.endswith(".moves.csv"):
            continue
        for r in csv.DictReader(x for x in open(f) if x[0] != "#"):
            if "rise" in r["arm"]:
                word = re.search(r"(?:upper|clean)=([\d.:a-z]+)", r["arm"])
                kind = tuple(os.path.basename(f)[:-4].split("-")[:2])
                out[kind, int(r["session"])][word[1] if word else "B"] = [float(r["priced"]) / 3] + [float(r[f"priced_{k}"]) for k in (1, 2, 3)]
    return out


def odds(path, weak):
    """(session, player): the notes' sureness of each weak player by hand, in the last arm (B untold)"""
    out, last = defaultdict(dict), None
    rows = [x.split(";") for x in open(path) if x[0] == "H"]
    last = max(int(x[0].split(",")[1]) for x in rows)
    for head, *rest in rows:
        _, arm, session, hand = head.split(",")
        if int(arm) == last:
            ours = {(k + int(session)) % 5 + 1 for k in ORDER[:weak]}
            for x in rest:
                p, _, sure, *_ = x.split(",")
                if int(p) in ours:
                    out[int(session), int(p)][int(hand)] = float(sure)
    return out


def main(at, old=None):
    rows = tables(at)
    if old:
        before = tables(old)
        same = [abs(rows[k]["B"][0] - before[k]["B"][0]) for k in rows if k in before]
        print(f"B untold against the rows of before: {len(same)} sessions, the largest difference {max(same, default=0):.4f}")
    kinds = sorted({k for k, _ in rows})
    print("sessions: " + ", ".join(f"{' '.join(k)} {sum(t == k for t, _ in rows)}" for k in kinds))
    pick = lambda want, new=None: {k: [want(x) for (t, s), x in rows.items() if t == k and (new is None or new == fresh(t, s))] for k in kinds}

    def fresh(t, s):        # the lines were found on the first round of two weak ones and of three of the kinds gut and folk
        return s // 100 % 10 in (1, 6) or t[0] == "m3" and t[1] not in ("gut", "folk")

    print(f"B untold, its own moves: {show(both(pick(lambda x: x['B'][0])))}")
    for w in LINES:
        parts = [both(pick(lambda x, k=k: x[w][k] - x["B"][k])) for k in range(4)]
        by = pick(lambda x: x[w][0] - x["B"][0])
        print(f"6 + {w[2:]} a hand: over B {show(parts[0])} ({parts[0][0] / parts[0][1]:.1f} errors); by thirds " + ", ".join(show(x) for x in parts[1:]) + "; " + ", ".join(f"{' '.join(k)} {mean(by[k]):+.1f}" for k in kinds))
        halves = [{k: x for k, x in pick(lambda x: x[w][0] - x["B"][0], new).items() if len(x) > 1} for new in (False, True)]
        print("    where the lines were found, and elsewhere: " + ", ".join(f"{show(both(x))} ({sum(map(len, x.values()))} sessions)" if x else "none" for x in halves))
    for a, b in zip(LINES, LINES[1:]):
        print(f"6 + {b[2:]} over 6 + {a[2:]}: {show(both(pick(lambda x: x[b][0] - x[a][0])))}")
    print("who is over the line when a hand starts: of their hands from the 10th on; of the people at the end")
    for name in ("m2", "m3", "w5"):
        for f in sorted(glob.glob(os.path.join(at, name + "-*.books"))):
            if os.path.exists(f[:-6] + ".csv"):
                PEOPLE[name if name == "w5" else "mixed", os.path.basename(f).split("-")[1]].append(odds(f, int(name[1])))
    for (name, kind), many in sorted(PEOPLE.items()):
        them = [x for one in many for x in one.values()]
        text = []
        for w in LINES:
            free, rate = map(float, w.split(":"))
            over = [[x[h] > free + rate * h for h in x if h >= 10] for x in them]
            text.append(f"{mean(mean(x) for x in over):.0%}; {mean(x[max(x)] > free + rate * max(x) for x in them):.0%}")
        pace = sorted(x[max(x)] / max(x) for x in them)
        print(f"{name} {kind}: {len(them)} people, surer by {pace[len(pace) // 20]:.2f}, {pace[len(pace) // 2]:.2f}, {pace[-1 - len(pace) // 20]:.2f} a hand | " + " | ".join(text))


PEOPLE = defaultdict(list)
if __name__ == "__main__":
    main(*sys.argv[1:])

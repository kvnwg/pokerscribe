"""Where our council's moves pay the cheat, and what a cap on the stakes would leave of the gain from weak players. README.md here, "The stakes".

    python3 stakes.py HIS PURSE      HIS: rows of `fill --price N` (a folder of folders); PURSE: ../purse/rows.tar.xz unpacked (the first arm: the told form with an endless purse)

A changed move's stake: how many blinds more it puts in at once than our file's move, against the pot before it."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean, stdev

CAPS = (0.5, 1.0, 1.5, 2.0, 3.0, 1e9)


def puts(a, bet, ours):
    return 0.0 if a[0] in "fFX" or a == "c" and bet == ours else bet - ours if a[0] in "cC" else float(a[1:]) - ours


def his(folder):
    """{way and stranger: {evening: [(street, stake in pots, file's move, move, blinds it wins him)]}}, and how many evenings' hands had the door open"""
    out, opened = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for f in sorted(glob.glob(os.path.join(folder, "**", "*.csv"), recursive=True)):
        if f.endswith(".moves.csv"):
            continue
        with open(f) as rows:
            for r in csv.DictReader(rows):
                if "each" not in r:
                    break
                key = os.path.basename(f)[:-4], f.split(os.sep)[-3]
                evening = out[key][r["session"]]
                opened[key].append(r["open"] == "1")
                for x, won in zip(r["changed"].split(";"), r["each"].split(";")) if r["changed"] else ():
                    street, live, him, pot, bet, ours, home, move = x.split()
                    pot, bet, ours = map(float, (pot, bet, ours))
                    evening.append((int(street), (puts(move, bet, ours) - puts(home, bet, ours)) / pot, home[0], move[0], float(won)))
    return out, opened


def weak(folder):
    """{kind of table: {session: [the same, bb/100 x 3 that it wins us]}}"""
    out = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(folder, "**", "m*.moves.csv"), recursive=True)):
        kind, name = "-".join(os.path.basename(f).split("-")[:2]), os.path.basename(f)
        for r in csv.DictReader(x for x in open(f[:-10] + ".csv") if x[0] != "#"):
            out[kind].setdefault((name, r["session"]), [])
        for r in csv.DictReader(x for x in open(f) if x[0] != "#"):
            if r["arm"] == "1":
                pot, bet, ours = (float(r[k]) / 100 for k in ("pot", "bet", "ours_in"))
                move = lambda a: a if a[0] != "R" else f"R{float(a[1:]) / 100}"
                stake = (puts(move(r["move"]), bet, ours) - puts(move(r["home"]), bet, ours)) / pot
                out[kind][name, r["session"]].append((int(r["street"]), stake, r["home"][0], r["move"][0], float(r["bb"])))
    return out


def show(x):
    return f"{mean(x):+.1f} ± {stdev(x) / len(x) ** .5:.1f}"


def main(cheats, purse):
    theirs = weak(purse)
    line = []
    for cap in CAPS:
        parts = [[sum(m[4] for m in s if m[1] <= cap) / 3 for s in k.values()] for k in theirs.values()]
        line.append(f"{sum(map(mean, parts)) / len(parts):+.1f} ± {sum(stdev(x) ** 2 / len(x) for x in parts) ** .5 / len(parts):.1f}")
    print("a move of the council may put in at most so many pots more than our file's: " + ", ".join(f"{c:g}" for c in CAPS[:-1]) + ", anything")
    print("what its moves win us at the mixed tables, bb/100: " + " | ".join(line))
    all_, opened = his(cheats)
    for key, evenings in sorted(all_.items()):
        print(f"{' beside '.join(key)}, {len(evenings)} evenings, a door open in {mean(opened[key]):.0%}: what they win him: " + " | ".join(show([sum(m[4] for m in e if m[1] <= cap) / 3 for e in evenings.values()]) for cap in CAPS))
        by = defaultdict(list)
        for e in evenings.values():
            for street, stake, home, move, won in e:
                by[street, "over 2 pots" if stake > 2 else "up to 2 pots" if stake > 0 else "less than the file"].append(won)
        print("    " + "; ".join(f"{('before the flop', 'flop', 'turn', 'river')[k[0]]}, {k[1]}: {len(v)} moves, {sum(v) / 3 / len(evenings):+.1f}" for k, v in sorted(by.items())))


if __name__ == "__main__":
    main(*sys.argv[1:])

"""What each clean purse costs us at the mixed tables, and what is left over B untold. README.md here, "Our side".

    python3 ours.py ROWS [PLAYED]      ROWS: ours.sh with the endless purse and B untold; PLAYED: ours.sh with PURSES=..., to check the sum

From the book of the endless purse: a player starts with the credit; a hand that only the told door opens, at its start or at one of our decisions, costs the price if the purse has it; what he
gave before our fold counts in a hand in which the council was open to him at none of our decisions. A move of ours is lost if at that decision somebody still in isn't covered, unless the other door was open to
everybody still in (`found`). bb/100 of all hands, one standard error by session, every kind the same."""
import csv, glob, os, re, sys
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "purse")]
from his import GRID, MORE                                           # noqa: E402
from importlib import util                                           # noqa: E402

spec = util.spec_from_file_location("purse_ours", os.path.join(HERE, "..", "purse", "ours.py"))
purse_ours = util.module_from_spec(spec)
spec.loader.exec_module(purse_ours)
both, show = purse_ours.both, purse_ours.show


def book(path):
    """{session: {hand: ({player: (told at the start, other at the start, told found, other found, gave, after our fold)}, decisions)}} of the first arm"""
    out, now = defaultdict(dict), None
    for line in open(path):
        if line[0] == "H":
            head, *rest = line.strip().split(";")
            _, arm, session, hand = head.split(",")
            now = None
            if arm == "1":
                who = {}
                for x in rest:
                    p, _, _, _, _, doors, gave, gone = x.split(",")
                    who[int(p)] = (*(c == "1" for c in doors), float(gave), float(gone))
                now = out[int(session)].setdefault(int(hand), (who, []))
        elif now:
            _, street, pot, bet, ours, ids = line.strip().split(",")
            now[1].append((int(street), round(float(pot) * 100), round(float(bet) * 100), round(float(ours) * 100), {int(c) for c in ids}))
    return out


def covered(hands, price, credit, debts):
    """By hand: whose purse covers it; and of the hands that the told door alone would open to them, how many the purse shut"""
    purse, out, shut, asked = defaultdict(lambda: float(credit)), {}, 0, 0
    for h in sorted(hands):
        out[h] = ok = {p for p in hands[h][0] if purse[p] >= price - 1e-9}
        for p, (told, other, found, found_other, gave, gone) in hands[h][0].items():
            asked += told or found
            shut += (told or found) and p not in ok
            told = (told or found) and p in ok
            now = purse[p] - price * told + (0.0 if told and found or found_other else gave - gone)
            purse[p] = now if debts else max(now, 0.0)
    return out, shut / max(asked, 1)


def sessions(at, want):
    """{(kind of table, session): {arm's word: priced, bb/100}}"""
    out = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(at, "m*.csv"))):
        if f.endswith(".moves.csv"):
            continue
        for r in csv.DictReader(x for x in open(f) if x[0] != "#"):
            m = re.search(r"clean=([\d.:a-z]+)", r["arm"])
            if "rise" in r["arm"]:
                out[tuple(os.path.basename(f)[:-4].split("-")[:2]), int(r["session"])][m[1] if m else "B"] = float(r["priced"]) / 3
    return out


def main(at, played=None):
    lost, shut, won, over, gifts, unmatched = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list)), defaultdict(list), defaultdict(list), defaultdict(list), 0
    alone, real = sessions(at, None), sessions(played, None) if played else {}
    checks = defaultdict(lambda: defaultdict(list))
    for f in sorted(glob.glob(os.path.join(at, "m*.books"))):
        if not os.path.exists(f[:-6] + ".csv"):
            continue
        kind, moves = tuple(os.path.basename(f)[:-6].split("-")[:2]), defaultdict(list)
        for r in csv.DictReader(x for x in open(f[:-6] + ".moves.csv") if x[0] != "#"):
            if r["arm"] == "1":
                moves[int(r["session"])].append(r)
        for s, hands in book(f).items():
            mine = []
            for r in moves[s]:
                key = (int(r["street"]), int(r["pot"]), int(r["bet"]), int(r["ours_in"]))
                fits = [a[4] for a in hands[int(r["hand"])][1] if a[:4] == key and len(a[4]) == int(r["live"])]
                unmatched += not fits
                who = fits[0] if fits else set()
                mine.append((int(r["hand"]), who, float(r["bb"]) / 3, bool(who) and all(hands[int(r["hand"])][0][p][3] for p in who)))
            won[kind].append(sum(x[2] for x in mine))
            two = alone[kind, s]
            over[kind].append(two["900:0.19"] - two["B"])
            for told, other, found, found_other, gave, gone in (x for h in hands.values() for p, x in h[0].items() if h[0][p][0] or h[0][p][2]):
                gifts[kind].append((gave, 0.0 if found or found_other else gave - gone))
            for purse in GRID + MORE:
                if purse not in lost or len(lost[purse][kind]) < len(won[kind]):
                    ok, part = covered(hands, *purse)
                    lost[purse][kind].append(sum(bb for h, who, bb, free in mine if not free and not who <= ok[h]))
                    shut[purse][kind].append(part)
                    word = f"{purse[1]}:{purse[0]:g}" + (":debts" if purse[2] else "")
                    if word in real.get((kind, s), {}):
                        checks[word][kind].append((two["900:0.19"] - real[kind, s][word], lost[purse][kind][-1], real[kind, s][word] - two["B"]))
    kinds = sorted(won)
    print("sessions: " + ", ".join(f"{t[0]} {t[1]} {len(won[t])}" for t in kinds) + f"; moves without a decision in the book: {unmatched}")
    print(f"the council's own moves with an endless purse: {show(both(won))}; over B untold: {show(both(over))} (" + ", ".join(f"{t[0]} {t[1]} {mean(over[t]):+.1f}" for t in kinds) + ")")
    print("given a hand by those to whom only the told door was open, all moves, and before our fold where the council was open at none of our decisions: " + ", ".join(f"{t[0]} {t[1]} {mean(x[0] for x in gifts[t]):.2f} {mean(x[1] for x in gifts[t]):.2f}" for t in kinds))
    print("price credit | it costs us; left over B untold | the told door shut for want of money")
    for title, purses in (("the order's grid", GRID), ("outside it", MORE)):
        print(title)
        for p in purses:
            left = {t: [a - b for a, b in zip(over[t], lost[p][t])] for t in kinds}
            print(f"{p[0]:.2f} {p[1]:2}{' debts' if p[2] else '      '} | {show(both(lost[p]))}; {show(both(left))} | " + ", ".join(f"{t[0][1]} {t[1]} {mean(shut[p][t]):.0%}" for t in kinds))
    for word, by in checks.items():
        part = lambda k: {t: [x[k] for x in v] for t, v in by.items()}
        print(f"played, {word}: it costs {show(both(part(0)))}, by the sum {show(both(part(1)))}, the difference {show(both({t: [x[0] - x[1] for x in v] for t, v in by.items()}))}; over B untold {show(both(part(2)))}")


if __name__ == "__main__":
    main(*sys.argv[1:])

"""What a smaller purse costs a told council at mixed tables. README.md here, "What it costs us".

    python3 ours.py ROWS      the folder of mixed.sh. The first arm's purse (900) never runs dry; from its book any purse is worked out. The others are played: they check the sum.

An account by `council::notes`: he starts with the credit; every hand that starts open to him and covered costs him the price; what he is booked is added; without debts bad luck takes him no
lower than what he has used. A hand isn't covered if less than a price is left. Then no move of ours that he is still in for can differ from the file's: what it was worth is lost.
bb/100 of all hands, one standard error by session, every kind the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

PURSES = [(0.19, c, d) for d in (False, True) for c in (60, 40, 30, 20, 10, 5, 0)] + [(p, c, d) for p in (0.38, 0.57, 0.76) for d in (False, True) for c in (60, 30, 10)]
show = lambda x, d=1: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


def both(by):
    parts = [(mean(x), stdev(x) / len(x) ** .5 if len(x) > 1 else 0.0) for x in by.values()]
    return sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)


def book(path):
    """{session: [(open and paid by player at the start of the hand, [(street, pot, bet, ours, who is in)])]} of the first arm"""
    out, now = defaultdict(dict), None
    for line in open(path):
        if line[0] == "H":
            head, *rest = line.strip().split(";")
            _, arm, session, hand = head.split(",")
            now = None
            if arm == "1":
                who = {}
                for x in rest:
                    p, many, _, paid = x.split(",")
                    who[int(p)] = (float(many) > 0, 0.0 if paid == "NaN" else float(paid) - 900)
                now = out[int(session)].setdefault(int(hand), (who, []))
        elif now:
            _, street, pot, bet, ours, ids = line.strip().split(",")
            now[1].append((int(street), round(float(pot) * 100), round(float(bet) * 100), round(float(ours) * 100), {int(c) for c in ids}))
    return out


def covered(hands, price, credit, debts):
    """By hand: the players whose account covers it; and how many of the open ones' hands were shut for want of money"""
    paid, used, out, want, open_ = defaultdict(lambda: credit), defaultdict(float), {}, 0, 0
    for h in sorted(hands):
        who = hands[h][0]
        after = hands[h + 1][0] if h + 1 in hands else None
        ok = {p for p in who if paid[p] - used[p] >= price - 1e-9}
        out[h] = ok
        for p, (is_open, gave) in who.items():
            open_ += is_open
            want += is_open and p not in ok
            if is_open and p in ok:
                used[p] += price
            if after:
                g = after[p][1] - gave
                new = paid[p] + g
                paid[p] = new if g >= 0 or debts else max(new, min(paid[p], used[p]))
    return out, want, open_


def main(at):
    lost, shut, won, checks = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list)), defaultdict(list), defaultdict(lambda: defaultdict(list))
    unmatched = 0
    for f in sorted(glob.glob(os.path.join(at, "*.books"))):
        name = os.path.basename(f)[:-6]
        if not os.path.exists(f[:-6] + ".csv"):
            continue
        kind = tuple(name.split("-")[:2])
        books, moves, played = book(f), defaultdict(list), defaultdict(dict)
        for r in csv.DictReader(x for x in open(f[:-6] + ".moves.csv") if x[0] != "#"):
            if r["arm"] == "1":
                moves[int(r["session"])].append(r)
        for r in csv.DictReader(x for x in open(f[:-6] + ".csv") if x[0] != "#"):
            m = re.search(r"credit=(\d+)(&debts=on)?", r["arm"])
            if m:
                played[int(m[1]), bool(m[2]) or "debts=on" in r["arm"]][int(r["session"])] = float(r["priced"]) / 3
        for s, hands in books.items():
            all_ = []
            for r in moves[s]:
                key = (int(r["street"]), int(r["pot"]), int(r["bet"]), int(r["ours_in"]))
                fits = [a[4] for a in hands[int(r["hand"])][1] if a[:4] == key and len(a[4]) == int(r["live"])]
                unmatched += not fits
                all_.append((int(r["hand"]), fits[0] if fits else set(), float(r["bb"]) / 3))
            won[kind].append(sum(x[2] for x in all_))
            for purse in PURSES:
                ok, want, open_ = covered(hands, *purse)
                lost[purse][kind].append(sum(bb for h, who, bb in all_ if not who <= ok[h]))
                shut[purse][kind].append(want / max(open_, 1))
                if purse[0] == 0.19 and (purse[1], purse[2]) in played:
                    real = played[900, False][s] - played[purse[1], purse[2]][s]
                    checks[purse[1:]][kind].append(real - lost[purse][kind][-1])
                    checks[purse[1:] + ("played",)][kind].append(real)
    tables = sorted(won)
    print("sessions: " + ", ".join(f"{t[0]} {t[1]} {len(won[t])}" for t in tables) + f"; moves without a decision in the book: {unmatched}")
    print(f"the council's own moves with a purse that never runs dry: {show(both(won))}; " + ", ".join(f"{t[0]} {t[1]} {mean(won[t]):+.1f}" for t in tables))
    print("purse: price, credit, debts | what it costs us; two weak; three weak | shut for want of money, of the hands that the line leaves open")
    for p in PURSES:
        part = lambda n: both({t: v for t, v in lost[p].items() if t[0] == n}) if any(t[0] == n for t in tables) else (0, 0)
        print(f"{p[0]:.2f} {p[1]:3} {'debts' if p[2] else '     '} | {show(both(lost[p]))}; {show(part('m2'))}; {show(part('m3'))} | " + ", ".join(f"{t[0][1]} {t[1]} {mean(shut[p][t]):.0%}" for t in tables))
    for c in sorted((k for k in checks if len(k) == 2), key=str):
        print(f"check, credit {c[0]}{' with debts' if c[1] else ''}: really played it costs {show(both(checks[c + ('played',)]))}, which is {show(both(checks[c]))} more than this sum says")


if __name__ == "__main__":
    main(*sys.argv[1:])

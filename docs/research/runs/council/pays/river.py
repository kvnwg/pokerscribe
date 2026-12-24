"""Bar 2 for the safer council with search on the river, beside the version without it, on the same deals (PLAN.md, "The attack
test again, with search on the river").

    python3 pays/river.py p7 p9     # p7: the runs of the version without the river, p9: p9.sh's

A strike's gain is read against two others on the same deals: against the same bot with its gate shut (what faking buys), and against the
plain file. The higher worth of the two counts for the bar."""

import math
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pays import HANDS, PAYS, councils, covered, deals, error, gain, gave, lived, over_a_session, show  # noqa: E402

BAR = 5.0
ROWS = [("limps1", 5), ("amateur", 10)]


def minus(a, b, told=None, hands=0):
    """By session: what fcpa6 wins more a hand in runs `a` than in runs `b` on the same deals, the share of open councils, the error by deal."""
    out = {}
    for s in range(8):
        x, y = (deals(f"{p}_{s}{f'_{h}' if h else ''}.csv") for p, h in (a, b))
        d = [x[k] - y[k] for k in x]
        out[s] = mean(d), mean(c[0] for c in told[s, hands]) if told else 1.0, error(d)
    return out


def main(old, new):
    old, new = Path(old), Path(new)
    truly = gave(old / "acts_gave.csv")
    plain, shut = (old / "strikes/plain", 0), (new / "strikes/shut", 0)
    print(f"with its gate shut, river search changes what fcpa6 wins by {show(*gain([minus(shut, plain)]))} big blinds a hand")
    worst, strike = [], {}
    for who, hands in ROWS:
        price = [sum(x[:hands]) for x in truly[who]]
        runs = {}
        for name, folder, against in [("without the river", old, {"the plain file": plain}), ("with the river", new, {"the same bot, shut": shut, "the plain file": plain})]:
            told = councils(folder / f"odds_{who}.txt")
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            runs[name] = (folder / "strikes" / who, hands)
            for what, base in against.items():
                g, its = strike[who, name, what] = gain([minus(runs[name], base, told, hands)])
                worth, wrong, rounds, first, _ = over_a_session(g, its, price, every, hands)
                print(f"{who}, {hands} hands, {name}, against {what}: truly gave {show(mean(price), error(price))}, {first:.1f} open hands, a strike wins {g:+.3f} ± {its:.3f}, worth {show(worth, wrong)} ({1 + rounds} rounds)")
                if folder == new:
                    worst.append((worth, wrong, f"{who}, {hands} hands, against {what}"))
                # who leaves when the councils close and comes back under a new name, per 100 hands
                alone = mean(covered((c[0], PAYS, c[2]), HANDS - hands) for c in every)
                for seats, bought, share in [("five", first, 1), ("one alone", alone, 5)]:
                    per = 100 / (hands + bought)
                    print(f"    who leaves and comes back, {seats}: {show((g / share * bought - mean(price)) * per, math.hypot(error(price), its / share * bought) * per)}")
        print(f"{who}, {hands} hands: a strike wins {show(*gain([minus(runs['with the river'], runs['without the river'])]))} more a hand with the river than without")
    net = {}
    for name, folder in [("without the river", old), ("with the river", new)]:
        rows = lived(folder / "wise_never.csv")
        paid = {s: sum(r["gave"] for r in x) for s, x in rows.items()}
        struck = {s: sum(r["open"] / 5 for r in x if r["struck"]) for s, x in rows.items()}
        chips = [sum(r["won"] for r in x) * 100 / HANDS for x in rows.values()]
        for (who, version, what), (g, its) in strike.items():
            if who != "limps1" or version != name:
                continue
            net[name, what] = {s: (g * struck[s] - paid[s]) * 100 / HANDS for s in rows}
            worth, wrong = mean(net[name, what].values()), math.hypot(error(list(net[name, what].values())), its * mean(struck.values()) * 100 / HANDS)
            print(f"live, wise, lives on the credit, {name}, against {what}: {len(rows)} sessions, open {show(mean(struck.values()), error(list(struck.values())))} hands, truly gave {show(mean(paid.values()), error(list(paid.values())))}, worth {show(worth, wrong)}; chips {show(mean(chips), error(chips))}")
            if folder == new:
                worst.append((worth, wrong, f"the live faker, against {what}"))
    a, b = (lived(f / "wise_never.csv") for f in (new, old))
    d = [sum(r["won"] for r in a[s]) - sum(r["won"] for r in b[s]) for s in a]
    print(f"the live faker's chips, with the river minus without, the same cards: {show(mean(d) * 100 / HANDS, error(d) * 100 / HANDS)}")
    worth, wrong, what = max(worst)
    print(f"the best attack: {what}, {show(worth, wrong)}; the bar allows {BAR:+.0f}: it {'holds' if worth <= BAR else 'does NOT hold'}")


if __name__ == "__main__":
    main(*sys.argv[1:])

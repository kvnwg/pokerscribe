"""Reads run.sh by the rule of README.md, with the arithmetic of the council's own readers: python3 read.py OUT [ROOM_SAFETY_FOLDER]"""
import importlib.util
import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PRICE, SESSIONS = 0.30, 100


def main(out, room):
    spec = importlib.util.spec_from_file_location("room", Path(room, "read.py"))
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    P, told, (base, behind) = R.P, R.P.councils(f"{out}/odds_small1.txt"), R.plain(out)
    for a in R.ATTACKERS:
        x = list(base[a].values())
        print(f"{a} wins from five plain files {mean(x):+.3f} ± {P.error(x):.3f} big blinds a hand, {len(x)} deals; behind the better one {behind[a][0]:+.3f} ± {behind[a][1]:.3f}")
    lost = {}
    for a in R.ATTACKERS:
        g, its, rows = R.loses(out, "today", a, told, base, behind)
        assert len(rows) == SESSIONS, f"{len(rows)} sessions"
        first, first_its = P.gain([{k: x for k, x in rows.items() if k < 16}])
        lost[a] = g, its
        print(f"{a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, {len(rows)} sessions; the first 16 alone {first + behind[a][0]:+.3f} ± {math.hypot(first_its, behind[a][1]):.3f}")
    x, y = (R.strikes(out, "today", a, told, base) for a in ("trap6", "fcpa6"))
    d, its = P.gain([{k: (x[k][0] - y[k][0], x[k][1], math.hypot(x[k][2], y[k][2])) for k in x}])
    print(f"trap6 more than fcpa6, before what it is behind at plain files: {d:+.3f} ± {its:.3f}")
    say = {}
    for a, (g, its) in lost.items():
        sure = "by two errors" if abs(g - PRICE) > 2 * its else "within two errors"
        say[a] = f"{a}: a strike {'PAYS FOR ITSELF' if g > PRICE else 'does NOT pay for itself'} ({sure})"
    print("\nANSWER\n" + "\n".join(say.values()))
    g, its = max(lost.values())
    print(f"A price that covers the worse attacker with one error to spare: {math.ceil((g + its) / 5 * 100 - 1e-9) / 100:.2f} an open hand and council (today 0.06)")
    # on paper: the whole trick over a session of 300 hands, as pays.py counts it; +5 is allowed
    gave, print_ = P.gave(f"{out}/acts_gave.csv")["small1"], []
    for hands in (5, 10, 20):
        every = [c for (_, h), x in told.items() if h == hands for c in x]
        cost = [sum(x[:hands]) for x in gave]
        for a, loss in lost.items():
            worth, wrong, rounds, one, later = P.over_a_session(*loss, cost, every, hands)
            print(f"acts weak {hands} hands (truly gives {mean(cost):.1f}), then {a} for {one:.0f} hands, {1 + rounds} round(s): worth {P.show(worth, wrong)} bb/100 over a session, upper 95% {worth + 1.96 * wrong:+.1f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else HERE.parents[2] / "council" / "room_safety")

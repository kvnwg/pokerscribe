"""Should a kind of model have the more say the better it has foretold this very player? Reads what bits.rs and room.rs write (PLAN.md here).

    python3 say.py pick DIR            the forms, at the players of step 1, and the one that the rule picks
    python3 say.py look DIR MAKER ...  the same table without picking, for example at the blind kind
    python3 say.py who DIR MAKER ...   how much say every kind gets from the notes, by the hands seen, and how much the first of them has
    python3 say.py chips ROWS.csv ...  the picked form beside the plain average, in chips
    python3 say.py guard ROWS.csv ...  the same at our own practice players, and whether the fresh players may be played: exit code 0 if so

Bits lost a decision by measure F of ../reading/bits.py (the cards known, each decision counted by the size of the pot), less those of the plain
average of the same kinds: below 0 is better. The kinds related to the maker never count. The session is the unit of every error, "together" is the
plain mean of the makers. Needs numpy.
"""

import csv
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reading"))
import bits  # noqa: E402

# Single people are learned from recorded hands as the learned players are.
RELATED = {"formula": "G", "amateur": "R", "learned": "TDP", "folk": "", "gut": ""}
PICKED_AT = ["formula", "amateur", "learned", "folk"]
# The power t, and the part of an equal say that every kind keeps. Above 1 a power is a number of hands N: N / (N + hands).
POWERS, KEPT = [0.03, 0.1, 0.3, 1.0, 15.0], [0.5, 0.25, 0.0]
FORMS = [(t, keep) for keep in KEPT for t in POWERS]
# Notes after so many hands stand for this part of a session of 300: hands 1 to 30, 31 to 100, 101 to 300.
PARTS = {15: 30 / 300, 60: 70 / 300, 200: 200 / 300}


def mildness(form):
    """The milder the form the smaller: first by what every kind keeps, then by the power. 15 stands between 0.1 and 0.3."""
    t, keep = form
    return -keep, 0.2 if t > 1 else t


def name(form):
    t, keep = form
    return f"t = {t:g}{' hands' if t > 1 else ''}, keeps {keep:g}"


def of(folder, maker, measure="F by the pot"):
    """[session, form, notes]: bits of each form less those of the plain average, and the average's own."""
    about, sessions = bits.load(folder, maker)
    groups = [k for k in about["letters"] if k not in RELATED[maker]]
    out, base = [], []
    for s in sessions:
        less, own = [], []
        for i, hands in enumerate(about["at"]):
            heard = bits.heard(s, about, groups, i)
            plain = bits.lost(s, bits.weighed(s, heard, 0.0), measure)
            less.append([bits.lost(s, bits.weighed(s, heard, bits.power_after(t, hands), keep), measure) - plain for t, keep in FORMS])
            own.append(plain)
        out.append(np.array(less).T)
        base.append(own)
    return about["at"], np.array(out), np.array(base), "".join(groups)


def in_a_session(at, x):
    """The mean over a session of 300 hands: [..., notes] by PARTS."""
    return sum(x[..., at.index(n)] * part for n, part in PARTS.items())


def table(folder, makers):
    """{maker: [session, form]} over a whole session, and prints the forms."""
    data = dict(zip(makers, bits.side_by_side(of, [(folder, m) for m in makers])))
    print("The plain average's own bits: " + ", ".join(f"{m} ({kinds}, {len(base)} sessions) {bits.cell(*bits.mean(in_a_session(at, base)))}" for m, (at, _, base, kinds) in data.items()))
    print(f"\n{'less than the average, a session':34}" + "".join(f" | {m:>16}" for m in makers) + f" | {'together':>16}")
    whole = {m: in_a_session(at, x) for m, (at, x, _, _) in data.items()}
    for f, form in enumerate(FORMS):
        cells = [bits.mean(whole[m][:, f]) for m in makers]
        print(f"{name(form):34}" + "".join(f" | {show(c)}" for c in cells) + f" | {show(bits.together(cells))}")
    for i, hands in enumerate(data[makers[0]][0]):
        print(f"\n{f'after {hands} hands':34}" + "".join(f" | {m:>16}" for m in makers) + f" | {'together':>16}")
        for f, form in enumerate(FORMS):
            cells = [bits.mean(data[m][1][:, f, i]) for m in makers]
            print(f"{name(form):34}" + "".join(f" | {show(c)}" for c in cells) + f" | {show(bits.together(cells))}")
    return whole


def says_of(notes, slices, t, keep):
    """[player, kind]: the say of every kind from the notes alone, before the hand being played."""
    fits = np.stack([bits.lse(notes[:, g], 1) - np.log(notes[:, g].shape[1]) for g in slices], 1)
    share = np.exp(t * (fits - fits.max(axis=1, keepdims=True)))
    return keep / len(slices) + (1 - keep) * share / share.sum(axis=1, keepdims=True)


def who(folder, makers, forms=((0.1, 0.25), (0.1, 0.0), (1.0, 0.0))):
    for maker in makers:
        about, sessions = bits.load(folder, maker)
        groups = [k for k in about["letters"] if k not in RELATED[maker]]
        for t, keep in forms:
            for i, hands in enumerate(about["at"]):
                if hands:
                    x = np.concatenate([says_of(s.notes[i], [s.groups[g] for g in groups], t, keep) for s in sessions])
                    print(f"{maker:8} {name((t, keep)):22} after {hands:3} hands: " + ", ".join(f"{g} {x[:, k].mean():.2f}" for k, g in enumerate(groups))
                          + f"; the first has {x.max(axis=1).mean():.2f}, at most {x.max():.2f}")


def show(c):
    return f"{c[0]:+7.4f} ± {c[1]:.4f}"


def chosen(whole):
    """The rule of PLAN.md: of all forms within one error of the one with the fewest bits, the mildest. And whether it may play for chips."""
    each = lambda x: [bits.mean(x(whole[m])) for m in whole]
    best = min(range(len(FORMS)), key=lambda f: bits.together(each(lambda x: x[:, f]))[0])
    near = []
    for f in range(len(FORMS)):
        mean, error = bits.together(each(lambda x: x[:, f] - x[:, best]))
        if f == best or mean <= error:
            near.append(f)
    pick = min(near, key=lambda f: mildness(FORMS[f]))
    mean, error = bits.together(each(lambda x: x[:, pick]))
    worse = [m for m in whole if bits.mean(whole[m][:, pick])[0] > 2.5 * bits.mean(whole[m][:, pick])[1]]
    return FORMS[best], [FORMS[f] for f in near], FORMS[pick], mean < -2.5 * error and not worse


def pick(folder):
    best, near, picked, plays = chosen(table(folder, PICKED_AT))
    print(f"\nThe fewest bits: {name(best)}. Within one error of it: {'; '.join(name(x) for x in near)}.")
    print(f"PICKED, the mildest of them: {name(picked)}. {'It plays for chips.' if plays else 'It does NOT play for chips.'}")


def chips(paths):
    """{maker: {version: {session: bb/100}}}, priced. A version is the average, the say, or the average of fewer kinds."""
    rows = defaultdict(lambda: defaultdict(dict))
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                assert int(r["illegal"]) == 0, r
                ways = dict(w.split("=", 1) for w in r["arm"].split("&") if "=" in w)
                if not ways:
                    continue
                version = "the say" if "between" in ways else "the average" if float(ways.get("deals", 1)) == 1 else "the average of the old kinds"
                rows[r["table"]][version][(r["tables"], r["seed"], int(r["session"]))] = float(r["priced"]) * 100 / float(r["hands"])
    return rows


def read_chips(paths):
    rows = chips(paths)
    makers = [m for m in list(RELATED) + ["G", "T", "D", "R"] if m in rows]
    lines = [("the plain file: 0. The average", "the average", None), ("the say", "the say", None), ("THE SAY LESS THE AVERAGE", "the say", "the average"),
             ("the average of the old kinds", "the average of the old kinds", None), ("the average less that of the old kinds", "the average", "the average of the old kinds"),
             ("the say less that of the old kinds", "the say", "the average of the old kinds")]
    print(f"{'bb/100, priced':40}" + "".join(f" | {m:>16}" for m in makers) + " | together")
    for title, one, two in lines:
        cells = []
        for m in makers:
            keys = [k for k in rows[m][one] if two is None or k in rows[m][two]]
            if len(keys) > 1:
                cells.append(bits.mean([rows[m][one][k] - (rows[m][two][k] if two else 0) for k in keys]))
        if len(cells) == len(makers):
            mean, error = bits.together(cells)
            print(f"{title:40}" + "".join(f" | {a:+7.1f} ± {b:6.1f}" for a, b in cells) + f" | {mean:+7.1f} ± {error:.1f}, {mean / (error or 1e-9):+.1f} errors")


def guard(paths):
    """Step 3a: the picked form isn't behind the average by 2.5 errors at any of our four own makers."""
    rows, behind = chips(paths), []
    assert set(rows) == set("GTDR"), f"makers {sorted(rows)}"
    read_chips(paths)
    for m in rows:
        a, b = rows[m]["the say"], rows[m]["the average"]
        assert a.keys() == b.keys() and len(a) == 40, f"{m}: sessions are missing"
        mean, error = bits.mean([a[k] - b[k] for k in a])
        if mean < -2.5 * error:
            behind.append(m)
    print(f"STOP: behind by 2.5 errors at {', '.join(behind)}" if behind else "GO ON: behind by 2.5 errors at none")
    return not behind


if __name__ == "__main__":
    if sys.argv[1] == "guard":
        sys.exit(0 if guard(sys.argv[2:]) else 1)
    {"pick": lambda x: pick(x[0]), "look": lambda x: table(x[0], x[1:]), "who": lambda x: who(x[0], x[1:]), "chips": read_chips}[sys.argv[1]](sys.argv[2:])

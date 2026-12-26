"""Reads what engine/crates/council/examples/bits.rs writes (PLAN.md here).

    python3 bits.py known DIR MAKER [MAKER ...]             the known ones: bits lost against the truth, by six measures
    python3 bits.py pick DIR ROWS.csv [ROWS.csv ...]        which measure puts the known ones in the order of their chips (chips.py's rows)
    python3 bits.py sides DIR ROWS.csv [ROWS.csv ...]       the second round: DIR holds sessions that the average played (run.sh's step played)
    python3 bits.py soft DIR MAKER [MAKER ...] [--away]     softer weights: a table of the powers a and b
        --away: without the models related to the maker; --measures=AB: which measures; --asked=12: models asked of each kind; --at=30: only the notes after 30 hands
    python3 bits.py fitted DIR MAKER [MAKER ...] [--away]   fitted models, for every pull that was tried; --powers=a:b,...

Bits a decision. The session is the unit of every error. Needs numpy.
"""

import csv
import json
import multiprocessing
import sys

import numpy as np

KINDS = "GTDR"  # about["letters"] says if there are more (../kinds)
RELATED = {"formula": "G", "amateur": "R", "learned": "TD", "G": "G", "R": "R", "T": "TD", "D": "TD"}
ASKED = 12
# With the cards known, no single move says more than this against anybody: the council's own floor (council::notes). Some players and some models
# never do certain things with certain hands, and one such move would otherwise count for more than all the others.
LEAST_SHOWN = 0.02
# The same for the cards: nobody is called wrong by more than a factor of 50 about them.
LEAST_CARDS = 0.02
# bits.rs writes no chance below 1e-30. A model that is down there called what happened impossible, and has nothing more to say about the hand.
NEVER = np.log(1e-30) + 1e-3
OUT = -1e4
MEASURES = {
    "A move": lambda x: (x["move"], None),
    "B with cards": lambda x: (x["with"], None),
    "C both": lambda x: (x["with"] + x["cards"], None),
    "D against a bet": lambda x: (x["with"], x["free"] == 0),
    "E after the flop": lambda x: (x["with"], x["street"] > 0),
    "F by the pot": lambda x: (x["with"], x["pot"]),
    # For sessions that a council played (`bits --play`): only while we are still in the hand.
    "P in the hand": lambda x: (x["with"], x["pot"] * (x["we"] > 0)),
}
# The six of the first rule in PLAN.md.
SIX = [m for m in MEASURES if m[0] in "ABCDEF"]


class Session:
    """One session: the notes and what every model said about every decision of the test hands."""

    def __init__(self, folder, maker, number, about):
        self.number = number
        with open(f"{folder}/{maker}-{number}.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        self.rows = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
        self.who = self.rows["who"].astype(int)
        kinds, crowd = about["kinds"], about["crowd"]
        models = sum(kinds) + crowd + 2
        told = np.fromfile(f"{folder}/{maker}-{number}.told", dtype="<f4").reshape(len(rows), models, 4).astype(float)
        self.told, self.truth = told[:, :-1], told[:, -1:]
        self.notes = np.fromfile(f"{folder}/{maker}-{number}.notes", dtype="<f4").reshape(len(about["at"]), 5, models - 1).astype(float)
        edges = np.cumsum([0] + kinds + [crowd, 1])
        self.groups = {k: slice(edges[i], edges[i + 1]) for i, k in enumerate(list(about.get("letters", KINDS)) + ["maker", "file"])}


def load(folder, maker):
    about = json.load(open(f"{folder}/{maker}.json"))
    numbers = sorted(int(p.name.split("-")[-1][:-4]) for p in __import__("pathlib").Path(folder).glob(f"{maker}-*.csv"))
    return about, [Session(folder, maker, n, about) for n in numbers]


class Fitted:
    """The fitted models of one session (`--fit`, number `fit`): what [`says`] needs, in the same shape."""

    def __init__(self, folder, maker, number, about, session, fit):
        self.rows, self.who, self.truth = session.rows, session.who, session.truth
        kinds, kept, times = about["kinds"], [min(k, about["kept"]) for k in about["kinds"]], len(about["at"])
        n = sum(kept)
        who = np.fromfile(f"{folder}/{maker}-{number}.who{fit}", dtype="<f4").reshape(times, 5, 2 * n + 4).astype(float)
        self.fits = who[:, :, 2 * n:]
        self.best = who[:, :, 1:2 * n:2]
        self.said = np.fromfile(f"{folder}/{maker}-{number}.said{fit}", dtype="<f4").reshape(times, len(self.who), n, 4).astype(float)
        edges = np.cumsum([0] + kept)
        self.groups = {k: slice(edges[i], edges[i + 1]) for i, k in enumerate(KINDS)}

    def part(self, about, group, at, count):
        g = self.groups[group]
        g = slice(g.start, min(g.stop, g.start + count))
        return self.said[at][:, g], self.best[at][:, g], self.fits[at][:, KINDS.index(group)]


def lse(x, axis):
    top = x.max(axis=axis, keepdims=True)
    return (top + np.log(np.exp(x - top).sum(axis=axis, keepdims=True))).squeeze(axis)


def asked(session, about, group, at, count=ASKED):
    """Which models of a group are asked about each player, and their notes: [5, asked]."""
    notes = session.notes[at][:, session.groups[group]]
    letters = about.get("letters", KINDS)
    order = np.array(about["order"][letters.index(group)]) if group in letters else np.arange(notes.shape[1])
    if about["at"][at] == 0:
        chosen = np.tile(order[:count], (5, 1))
    else:
        chosen = order[np.argsort(-notes[:, order], axis=1, kind="stable")[:, :count]]
    return chosen, np.take_along_axis(notes, chosen, axis=1)


def power_after(p, hands):
    """A power up to 1 is itself. Above 1 it is a number of hands N: the power is N / (N + hands), as if no more than N hands counted."""
    return p if p <= 1 else p / (p + hands)


def says(session, about, groups, at, power=1.0, between=0.0, count=ASKED, played=False, keep=0.0):
    """What a mixture says about each decision, as logarithms: the move, the move with the cards known, the cards.

    Within a group a model counts by its fit to `power`; between groups a group counts by its fit to `between`, in the notes and, at the same
    power, in the hand being played. Two groups are two readers with a say each if `between` is 0. `played`: a group's fit counts only the models
    that are asked, as in the pot that the room played (`Council::pooled`): the big kinds then count for little while there are few notes.
    `keep`: every group keeps this part of an equal say (`keep=` in the council)."""
    return weighed(session, heard(session, about, groups, at, power, count, played), power_after(between, about["at"][at]), keep)


def heard(session, about, groups, at, power=1.0, count=ASKED, played=False):
    """What each group says before the groups are weighed: the four numbers, the models' weights and the group's fit, [decision, group] each."""
    who = session.who
    power = power_after(power, about["at"][at])
    parts, fits = [], []
    for g in groups:
        if isinstance(session, Fitted):
            told, notes, fit = session.part(about, g, at, count)
        else:
            chosen, notes = asked(session, about, g, at, count)
            told = np.take_along_axis(session.told[:, session.groups[g]], chosen[who][:, :, None], axis=1)
            # How well the whole group fits, every model of it as likely as the others before anything was seen.
            n = session.notes[at][:, session.groups[g]]
            fit = lse(notes if played else n, 1) - np.log(n.shape[1])
        w = power * (notes - notes.max(axis=1, keepdims=True))[who]
        told = np.where(told <= NEVER, OUT, told)
        b, a, cb, ca = (lse(w + told[:, :, k], 1) for k in range(4))
        parts.append((b, a, cb, ca, lse(w, 1)))
        fits.append(fit[who])
    return [np.stack([p[k] for p in parts], 1) for k in range(5)] + [np.stack(fits, 1)]


def weighed(session, heard, between, keep=0.0):
    """[`says`] from [`heard`], with the power `between` as it is after these hands."""
    b, a, cb, ca, w0, fits = heard
    share = between * (fits + b - w0)  # the hand so far counts too
    # A kind that called the hand so far impossible has no say in the rest of it, whether by what everybody saw or with the cards known.
    share = np.where(b < OUT / 2, OUT, share)
    share = share - lse(share, 1)[:, None]
    if keep:
        share = np.log(keep / share.shape[1] + (1 - keep) * np.exp(share))
    a, cb, ca = (np.where(x < OUT / 2, OUT, x - b) for x in (a, cb, ca))
    move = lse(share + a, 1)
    cards = lse(share + cb, 1)
    with_cards = lse(share + ca, 1) - cards
    said = {"move": np.maximum(move, np.log(LEAST_SHOWN)), "with": np.maximum(with_cards, np.log(LEAST_SHOWN)), "cards": np.maximum(cards, np.log(LEAST_CARDS))}
    # If nobody has a say left, they paid for it at the move they called impossible. The rest of the hand counts for nothing: what the truth says.
    truth = of_truth(session)
    said["move"] = np.where(np.all(b < OUT / 2, axis=1), truth["move"], said["move"])
    said["with"] = np.where(cards < OUT / 2, truth["with"], said["with"])
    return said


def of_truth(session):
    b, a, cb, ca = (session.truth[:, 0, k] for k in range(4))
    return {"move": a - b, "with": ca - cb, "cards": cb - b}


def lost(session, said, measure):
    """Bits lost against the truth in one session: the mean over its decisions."""
    x = {k: (of_truth(session)[k] - said[k]) / np.log(2) for k in said}
    x.update(session.rows)
    value, weight = MEASURES[measure](x)
    return np.average(value, weights=None if weight is None else weight)


def level(session, measure):
    """The truth's own bits."""
    x = {k: -v / np.log(2) for k, v in of_truth(session).items()}
    x.update(session.rows)
    value, weight = MEASURES[measure](x)
    return np.average(value, weights=None if weight is None else weight)


def mean(x):
    x = np.asarray(x)
    return x.mean(), x.std(ddof=1) / len(x) ** 0.5


def cell(m, e):
    return f"{m:6.3f} ± {e:5.3f}"


ARMS = {
    "the right maker": dict(groups=["maker"]),
    "G alone": dict(groups=["G"]), "T alone": dict(groups=["T"]), "D alone": dict(groups=["D"]), "R alone": dict(groups=["R"]),
    "the average": dict(groups=list(KINDS)),
    "the pot": dict(groups=list(KINDS), between=1.0, played=True),
    "a fairer pot": dict(groups=list(KINDS), between=1.0),
    "our file": dict(groups=["file"]),
}


# The order of their chips, for the rule of PLAN.md.
CHAIN = ["the right maker", "the average", "the pot"]


def known(folder, makers):
    data = {m: load(folder, m) for m in makers}
    about = data[makers[0]][0]
    # What each says is worked out once, for all measures.
    said = {(name, m): [[says(s, a, at=i, **arm) for i in range(len(a["at"]))] for s in d]
            for name, arm in ARMS.items() for m, (a, d) in data.items() if name != "the right maker" or a["crowd"]}
    for measure in SIX:
        print(f"\n== {measure}: bits lost a decision. The truth itself: " + ", ".join(f"{m} {cell(*mean([level(s, measure) for s in d]))}" for m, (_, d) in data.items()))
        print(f"{'':18}" + "".join(f" | {'after ' + str(n) + ' hands':>15}" for n in about["at"]) + "".join(f" | {m + ' 30-300':>16}" for m in makers))
        late = [i for i, n in enumerate(about["at"]) if n >= 30]
        per = {}
        for name in ARMS:
            if name == "the right maker" and any(a["crowd"] == 0 for a, _ in data.values()):
                continue
            x = {m: np.array([[lost(s, w, measure) for w in all_] for s, all_ in zip(d, said[name, m])]) for m, (_, d) in data.items()}
            cells = []
            for i in range(len(about["at"])):
                each = [mean(v[:, i]) for v in x.values()]
                cells.append(cell(np.mean([e[0] for e in each]), sum(e[1] ** 2 for e in each) ** 0.5 / len(each)))
            print(f"{name:18}" + "".join(f" | {c:>15}" for c in cells) + "".join(f" | {cell(*mean(v[:, late].mean(axis=1))):>16}" for v in x.values()))
            per[name] = {m: v[:, late].mean(axis=1) for m, v in x.items()}
        print("Bits more than the one before it, session by session, after 30 to 300 hands. They should all be above 0:")
        for one, two in zip([None] + CHAIN, CHAIN):
            if two not in per:
                continue
            each = [mean(v - (per[one][m] if one else 0)) for m, v in per[two].items()]
            all_ = (np.mean([e[0] for e in each]), sum(e[1] ** 2 for e in each) ** 0.5 / len(each))
            print(f"  {two + ' over ' + (one or 'the truth'):32}" + "".join(f" | {m} {cell(*e)}" for m, e in zip(per[two], each)) + f" | together {cell(*all_)}")


# The eight that play in one and the same way, by one plan: their words in the room, and whose belief it is.
PLAYED = {
    "see=truth&margin=0&hedge=0": "the truth", "see=maker&margin=0&hedge=0": "the right maker",
    "pool=on&deals=4": "the pot", "pool=on&deals=4&between=0": "the average",
    "kinds=G": "G alone", "kinds=T": "T alone", "kinds=D": "D alone", "kinds=R": "R alone",
}


def pick(folder, paths):
    """At every kind of player, each two of the known ones whose chips differ by more than two errors: does a measure put them in the same order?"""
    import chips
    rows = chips.read(paths)
    free = "salt=1&home=seat&margin=0&hedge=0&gate=off&"
    right = {m: [] for m in SIX}
    for maker, arms in rows.items():
        about, sessions = load(folder, maker)
        won, lost_ = {}, {}
        for played, name in PLAYED.items():
            arm = arms[chips.words("", played if "see=" in played else free + played)]
            won[name] = {k: chips.figure(r, None, True) for k, r in arm.items()}
            lost_[name] = np.zeros(len(SIX)) if name == "the truth" else over(sessions, about, ARMS[name]["groups"], SIX, 0, 1.0, ARMS[name].get("between", 0.0)).mean(axis=0)
        names = list(won)
        pairs = []
        for i, one in enumerate(names):
            for two in names[i + 1:]:
                m, e = mean([won[one][k] - won[two][k] for k in won[one]])
                if abs(m) > 2 * e:
                    pairs.append((one, two) if m > 0 else (two, one))
        x = np.array([lost_[n] for n in names])
        y = np.array([mean(list(won[n].values()))[0] for n in names])
        print(f"\n== {maker}: {len(pairs)} pairs of {len(names)} differ clearly in chips")
        print(f"{'':18} | {'chips':>7}" + "".join(f" | {m:>16}" for m in SIX))
        for n in sorted(names, key=lambda n: -mean(list(won[n].values()))[0]):
            print(f"{n:18} | {mean(list(won[n].values()))[0]:+7.0f}" + "".join(f" | {v:16.3f}" for v in lost_[n]))
        cells = []
        for k, m in enumerate(SIX):
            good = [lost_[a][k] < lost_[b][k] for a, b in pairs]
            right[m] += good
            cells.append(f"{sum(good)} of {len(good)}, {np.corrcoef(x[:, k], y)[0, 1]:+.2f}")
        print(f"{'right, correlation':18} | {'':>7}" + "".join(f" | {c:>16}" for c in cells))
    print("\nRight in all: " + ", ".join(f"{m} {sum(g)} of {len(g)}" for m, g in right.items()))


POWERS = [0.0, 0.05, 0.1, 0.3, 1.0, 5.0, 10.0, 15.0, 25.0, 40.0]


def groups_of(maker, away):
    return [k for k in KINDS if not (away and k in RELATED[maker])]


def over(sessions, about, groups, measures, only, power, between, count=ASKED):
    """[session, measure]: bits lost, the mean over the notes after 30, 100 and 300 hands, or after `only` hands."""
    late = [i for i, n in enumerate(about["at"]) if (n == only if only else n >= 30)]
    out = []
    for s in sessions:
        said = [says(s, about, groups, i, power, between, count) for i in late]
        out.append([np.mean([lost(s, x, m) for x in said]) for m in measures])
    return np.array(out)


def together(each):
    """The plain average of the makers' means, and its error."""
    return np.mean([e[0] for e in each]), sum(e[1] ** 2 for e in each) ** 0.5 / len(each)


def side_by_side(work, jobs):
    with multiprocessing.Pool(min(4, len(jobs))) as pool:
        return pool.starmap(work, jobs)


def soft_of(folder, maker, away, measures, count, only):
    about, sessions = load(folder, maker)
    groups = groups_of(maker, away)
    base = over(sessions, about, groups, measures, only, 1.0, 0.0)
    return base, {(a, b): over(sessions, about, groups, measures, only, a, b, count) for a in POWERS for b in POWERS}


def soft(folder, makers, away, measures, count, only):
    """Every pair of powers: bits lost less those of the average (a = 1, b = 0)."""
    all_ = side_by_side(soft_of, [(folder, m, away, measures, count, only) for m in makers])
    for k, measure in enumerate(measures):
        print(f"\n== {measure}, {count} asked of each kind{', without the related kind' if away else ''}. The average: " + ", ".join(f"{m} {cell(*mean(base[:, k]))}" for m, (base, _) in zip(makers, all_)))
        print("a \\ b  " + "".join(f"{b:>17}" for b in POWERS))
        for a in POWERS:
            cells = [together([mean(x[a, b][:, k] - base[:, k]) for base, x in all_]) for b in POWERS]
            print(f"{a:5} " + "".join(f"{f'{m:+7.4f} ± {e:6.4f}':>17}" for m, e in cells))


def fitted_of(folder, maker, away, measures, powers, only):
    about, sessions = load(folder, maker)
    groups = groups_of(maker, away)
    base = over(sessions, about, groups, measures, only, 1.0, 0.0)
    out = {}
    for f in range(-1, len(about["fits"])):
        x = sessions if f < 0 else [Fitted(folder, maker, s.number, about, s, f) for s in sessions]
        for a, b in powers:
            out[f, a, b] = over(x, about, groups, measures, only, a, b)
    return about["fits"], base, out


def fitted(folder, makers, away, measures, powers, only):
    """Every pull, for some pairs of powers: bits less those of the average of today."""
    all_ = side_by_side(fitted_of, [(folder, m, away, measures, powers, only) for m in makers])
    for k, measure in enumerate(measures):
        print(f"\n== {measure}{', without the related kind' if away else ''}. The average: " + ", ".join(f"{m} {cell(*mean(base[:, k]))}" for m, (_, base, _) in zip(makers, all_)))
        print(f"{'pull; a, b':28}" + "".join(f"{f'{a:g}, {b:g}':>18}" for a, b in powers))
        for f, name in enumerate(["as they are"] + [str(p) for p in all_[0][0]], -1):
            cells = [together([mean(x[f, a, b][:, k] - base[:, k]) for _, base, x in all_]) for a, b in powers]
            print(f"{name:28}" + "".join(f"{f'{m:+7.4f} ± {e:6.4f}':>18}" for m, e in cells))


def arm_of(words, about):
    """A council's words as a mixture: (number of the pull or -1, a, b), or None if it is something else or these sessions don't have the pull."""
    ways = dict(w.split("=", 1) for w in words.split("&") if "=" in w)
    if "away" not in words.split("&") or set(ways) - {"agree", "gate", "hedge", "margin", "within", "between", "pull"} or ways.get("gate") != "off":
        return None
    pull = [float(x) for x in ways["pull"].split(":")] if "pull" in ways else None
    if pull and pull not in about["fits"]:
        return None
    return about["fits"].index(pull) if pull else -1, float(ways.get("within", 1)), float(ways.get("between", 0))


def sides(folder, paths):
    """Sessions that the average played, the related kind away: is a candidate with more chips than the average the one with fewer bits, by F and by P?"""
    import chips
    measures, right = ["F by the pot", "P in the hand"], {}
    print(f"{'more than the average':44} | {'chips':>14}" + "".join(f" | {m:>17}" for m in measures))
    for maker, arms in chips.read(paths).items():
        about, sessions = load(folder, maker)
        usual = next(w for w in arms if arm_of(w, about) == (-1, 1.0, 0.0))
        base = over(sessions, about, groups_of(maker, True), measures, 0, 1.0, 0.0)
        for words, rows in arms.items():
            way = arm_of(words, about)
            if way is None or words == usual:
                continue
            f, a, b = way
            won = mean([chips.figure(r, None, True) - chips.figure(arms[usual][k], None, True) for k, r in rows.items()])
            x = sessions if f < 0 else [Fitted(folder, maker, s.number, about, s, f) for s in sessions]
            less = over(x, about, groups_of(maker, True), measures, 0, a, b) - base
            clear = abs(won[0]) > 1.5 * won[1]
            name = "&".join(w for w in words.split("&") if w.split("=")[0] in ("within", "between", "pull"))
            print(f"{maker + ' ' + name:44} | {won[0]:+7.0f} ± {won[1]:4.0f}" + "".join(f" | {'{:+.3f} ± {:.3f}'.format(*mean(less[:, k])):>17}" for k in range(2)) + ("  clear" if clear else ""))
            if clear:
                for k, m in enumerate(measures):
                    right.setdefault(m, []).append((less[:, k].mean() < 0) == (won[0] > 0))
    print("\nOn the right side, where the chips are 1.5 errors from 0: " + ", ".join(f"{m} {sum(g)} of {len(g)}" for m, g in right.items()))


def main():
    words = [w for w in sys.argv[1:] if not w.startswith("--")]
    if words[0] == "known":
        known(words[1], words[2:])
    elif words[0] == "pick":
        pick(words[1], words[2:])
    elif words[0] == "sides":
        sides(words[1], words[2:])
    elif words[0] == "soft":
        option = lambda name, usual: next((w.split("=")[1] for w in sys.argv if w.startswith(f"--{name}=")), usual)
        soft(words[1], words[2:], "--away" in sys.argv, [m for m in MEASURES if m[0] in option("measures", "AB")], int(option("asked", ASKED)), int(option("at", 0)))
    elif words[0] == "fitted":
        option = lambda name, usual: next((w.split("=")[1] for w in sys.argv if w.startswith(f"--{name}=")), usual)
        powers = [tuple(float(x) for x in p.split(":")) for p in option("powers", "1:0,0.3:0,0.1:0,0.3:0.1,0.1:0.1,0.3:0.3,0.1:0.3,1:1").split(",")]
        fitted(words[1], words[2:], "--away" in sys.argv, [m for m in MEASURES if m[0] in option("measures", "AB")], powers, int(option("at", 0)))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

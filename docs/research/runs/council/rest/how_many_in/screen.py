"""The first look at `several=` and `reraised=` (README.md here), read from what screen.rs wrote.

    screen.py time OUT    how many evenings are there, and how many decisions; no figure
    screen.py read OUT    the forecasts and the one-bet game, and what the rule on the page says
"""
import csv, pathlib, sys
import numpy as np

KINDS = ["formula", "amateur", "learned", "folk"]
DECIDE = ["learned", "folk"]
FORMS = ["today", "several", "reraised", "both"]
LATER = 150
LEAST = 0.5


def rows(path):
    return np.array([[float(x) for x in r] for r in csv.reader(open(path))]) if path.stat().st_size else np.zeros((0, 1))


def by_evening(session, x):
    """The mean of an evening's sum in bb/100, with its error."""
    _, at = np.unique(session, return_inverse=True)
    sums = np.bincount(at, x) / LATER * 100
    return sums


def said(x):
    return f"{x.mean():+5.1f} ± {x.std(ddof=1) / len(x) ** .5:3.1f}"


def picks(g):
    """For every form the gain of its picks over the file's move, by row of `g` that is the file's own, once as the bot and once with everything allowed."""
    key = g[:, 0] * 1e7 + g[:, 1] * 1e3 + g[:, 2]
    begin = np.r_[0, np.flatnonzero(np.diff(key)) + 1, len(g)]
    worth = g[:, 10:]
    out = np.zeros((len(begin) - 1, 2, len(FORMS)))
    other = np.zeros_like(out)
    top = np.zeros(len(begin) - 1)
    for d, (a, b) in enumerate(zip(begin, begin[1:])):
        home = int(np.flatnonzero(g[a:b, 7] == 1)[0])
        gain = worth[a:b] - worth[a + home]
        raises, beats = g[a:b, 8] == 2, g[a, 6]
        bluff = raises & (not raises[home]) & (beats < 0.6)
        size = raises & raises[home]
        size[home] = False
        true = gain[:, -1]
        top[d] = true.max()
        for f in range(len(FORMS)):
            each = gain[:, 4 * f:4 * f + 4]
            mean = each.mean(1)
            bot = np.where(size, each.min(1), mean)
            bot[bluff] = -np.inf
            for k, score in enumerate((bot, mean)):
                score = score.copy()
                score[home] = 0.0
                best = int(np.argmax(score))
                out[d, k, f], other[d, k, f] = true[best], best != home
    return g[begin[:-1]], out, other, top


def main():
    what, out = sys.argv[1], pathlib.Path(sys.argv[2])
    decide = {k: [] for k in range(len(FORMS))}
    for kind in KINDS:
        files = sorted(out.glob(f"{kind}-*-game.csv"))
        if not files:
            print(f"{kind}: nothing there")
            continue
        g = np.concatenate([rows(f) for f in files])
        t = np.concatenate([rows(f.with_name(f.name.replace("game", "told"))) for f in files])
        sessions = np.unique(t[:, 0])
        print(f"\n{kind}: {len(sessions)} evenings, {len(t)} answers to a bet after the flop, {len(g)} moves priced")
        if what != "read":
            continue
        # How often he folds to a bet: what somebody says who knows him, and how far the average of the four kinds is from it.
        several, over = t[:, 3] >= 2, t[:, 4] == 1
        for name, at in [("one other in, a bet", ~several & ~over), ("two or more others in, a bet", several & ~over), ("a raise of his own bet", over)]:
            p = t[at]
            if len(p) < 20:
                continue
            his = p[:, 6]
            by = {f: p[:, 7 + 4 * k:11 + 4 * k] for k, f in enumerate(FORMS)}
            off = "; ".join(f"{f} {(x.mean(1) - his).mean():+.3f} (by kind {' '.join(f'{v:+.2f}' for v in (x - his[:, None]).mean(0))})" for f, x in by.items())
            loss = {f: -(his[:, None] * np.log(np.clip(x, 1e-4, 1)) + (1 - his[:, None]) * np.log(np.clip(1 - x, 1e-4, 1))).mean() for f, x in by.items()}
            print(f"  {name}: {len(p)}, folds {his.mean():.3f}; forecast less truth {off}")
            print("     bits an answer that it foretells better than today: " + "; ".join(f"{f} {(loss['today'] - x) / np.log(2):+.4f}" for f, x in loss.items()))
        first, gain, other, top = picks(g)
        def sums(x, at=None):
            full = np.zeros(len(sessions))
            at = np.ones(len(first), bool) if at is None else at
            np.add.at(full, np.searchsorted(sessions, first[at, 0]), x[at])
            return full / LATER * 100
        print(f"  {len(first)} decisions of ours, {np.mean(first[:, 4] >= 2):.2f} against several; who knows them by heart wins {said(sums(top))} over the file")
        for k, rule in enumerate(("as the bot", "everything allowed")):
            print(f"  {rule}: today {said(sums(gain[:, k, 0]))}, another move in {other[:, k, 0].mean():.2f}")
            for f in range(1, len(FORMS)):
                d = gain[:, k, f] - gain[:, k, 0]
                one, many = first[:, 4] < 2, first[:, 4] >= 2
                print(f"     {FORMS[f]:9} more than today {said(sums(d))} | against one {said(sums(d, one))} | against several {said(sums(d, many))}; another pick in {np.mean(d != 0):.3f}")
                if k == 0 and kind in DECIDE:
                    decide[f].append(sums(d))
    if what == "read" and all(len(decide[f]) == len(DECIDE) for f in range(1, len(FORMS))):
        print("\nThe rule: learned and the folk together, half and half, as the bot")
        for f in range(1, len(FORMS)):
            mean = np.mean([x.mean() for x in decide[f]])
            err = np.sqrt(sum(x.var(ddof=1) / len(x) for x in decide[f])) / len(DECIDE)
            print(f"  {FORMS[f]:9} {mean:+.2f} ± {err:.2f}: {'goes on' if mean >= LEAST else 'dropped'}" + (" (only said, the rule asks the words one by one)" if f == 3 else ""))


main()

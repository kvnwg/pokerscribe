"""The best evening of a quiet striker against fits=FREE:RATE, worked out backwards. README.md here, questions 1 and 4.

    python3 plan.py ROWS [FREE:RATE ...]

State: the hand and the sum of the kind that is nearest to him (bits, half steps). In every hand he picks one of the ways that were played (ROWS); what he gives up and the step of the sum are drawn from
that way's own hands (hands before the 10th apart). With the stop the sum never falls below 0, without it it may. The gate's own line is taken as passed from the 10th hand on, as it was in nearly every evening.
Picked on one half of the evenings, counted on the other, and the other way round."""
import sys
from collections import defaultdict

import numpy as np

from read import G, evenings

LOW, HIGH, STEP, HANDS, EARLY = -150.0, 160.0, 0.5, 300, 10
GRID = np.arange(LOW, HIGH + STEP / 2, STEP)


def steps(rows, kind, half):
    """[early, late]: (what he gives up a hand, the steps' distribution as {steps of the grid: chance})"""
    out = []
    for late in (False, True):
        cost, step = [], []
        for (_, s), r in rows.items():
            if half is not None and s % 2 != half:
                continue
            for a, b in zip(r, r[1:]):
                if (a["h"] >= EARLY) == late:
                    cost.append(a["cost"])
                    step.append(b["bits"][kind] - a["bits"][kind])
        k, n = np.unique(np.round(np.array(step) / STEP).astype(int), return_counts=True)
        out.append((float(np.mean(cost)), dict(zip(k.tolist(), (n / n.sum()).tolist()))))
    return out


def ahead(value, step, stop):
    """By sum before the hand: the mean of `value` after it"""
    zero, out = int(round(-LOW / STEP)), np.zeros_like(value)
    at = np.arange(len(value))
    for k, p in step.items():
        to = at + k
        if stop:
            to = np.where(at >= zero, np.maximum(to, zero), to)
        out += p * value[np.clip(to, 0, len(value) - 1)]
    return out


def best(ways, line, g, stop, leave=None):
    """The plan: by hand and sum the way that wins most; `leave`: he may only take what he can until this hand"""
    last = leave or HANDS
    value, plan = np.zeros(len(GRID)), []
    for h in reversed(range(last)):
        open_ = (h >= EARLY) & (GRID <= line[0] + line[1] * h)
        worth = np.where(open_, G[g][h >= 60], 0.0)
        all_ = np.stack([worth - w[h >= EARLY][0] + ahead(value, w[h >= EARLY][1], stop) for w in ways])
        plan.append(all_.argmax(0))
        value = all_.max(0)
    return plan[::-1], value


def count(ways, plan, line, g, stop):
    """What the plan wins with these ways, bb/100 of 300 hands; and in what share of the hands the door is open, and how often each way is played"""
    zero = int(round(-LOW / STEP))
    chance, won, opened, played = np.zeros(len(GRID)), 0.0, 0.0, np.zeros(len(ways))
    chance[zero] = 1.0
    for h, pick in enumerate(plan):
        open_ = (h >= EARLY) & (GRID <= line[0] + line[1] * h)
        won += (chance * open_).sum() * G[g][h >= 60]
        opened += (chance * open_).sum()
        after = np.zeros(len(GRID))
        for k, w in enumerate(ways):
            part = chance * (pick == k)
            played[k] += part.sum()
            won -= part.sum() * w[h >= EARLY][0]
            for d, p in w[h >= EARLY][1].items():
                to = np.arange(len(GRID)) + d
                if stop:
                    to = np.maximum(to, zero)
                np.add.at(after, np.clip(to, 0, len(GRID) - 1), p * part)
        chance = after
    return won / HANDS * 100, opened / HANDS, played / HANDS


def main(at, *lines):
    rows = evenings(at)
    for stranger in ("small", "bot"):
        by = {w: {k: r for k, r in x.items() if k[0] == stranger} for w, x in rows.items()}
        by = {w: x for w, x in by.items() if len(x) >= 6}
        if not by:
            continue
        ends = defaultdict(int)
        for x in by.values():
            for r in x.values():
                ends[int(np.argmin(r[-1]["bits"]))] += 1
        kind = max(ends, key=ends.get)
        names = sorted(by)
        print(f"== beside four of {stranger}: the nearest kind is number {kind} ({ends[kind]} of {sum(ends.values())} evenings); ways " + ", ".join(f"{n}: {steps(by[n], kind, None)[1][0]:.3f} for {sum(k * p for k, p in steps(by[n], kind, None)[1][1].items()) * STEP:+.2f} bits" for n in names))
        for text in lines or ("10:0.3",):
            line = tuple(map(float, text.split(":")))
            for stop in (True, False):
                for leave in (None, 33, 60):
                    said = []
                    for g in G:
                        got = []
                        for half in (0, 1):
                            here, there = [[steps(by[n], kind, h) for n in names] for h in (half, 1 - half)]
                            plan, _ = best(here, line, g, stop, leave)
                            got.append(count(there, plan, line, g, stop))
                        said.append(f"{g} {np.mean([x[0] for x in got]):+.1f} (open {np.mean([x[1] for x in got]):.0%}; " + " ".join(f"{p:.0%}" for p in np.mean([x[2] for x in got], 0)) + ")")
                    print(f"  {text}, {'never below 0' if stop else 'may go below'}{f', he leaves after {leave}' if leave else ''}: " + "; ".join(said))


if __name__ == "__main__":
    main(*sys.argv[1:])

"""flat.py ROWS worths|cures|plans [OUT]: README.md, "A flat worth of a strike", "With the cap, and without the doubles' word" and "The costume against the exam's two forms". Backwards sums as in plan.py, on the same rows.

worths: 4 lines x 4 worths of a strike in blinds, the same in every hand from the 10th on; with r = 1 and r as measured. The gate as in plan.py: open to a way for which it was open in over half of the hands.
cures: at 10 + 0.3 the gate as built and with the cap (`shout=1`, `rise=0`: a hand adds at most 1 to the sureness, the line is 2.94 all evening), the least sum over all kinds or over G, T and R. Here the gate counts
as often as it was open at the start of a hand, by how many hands are held.
plans: the best evening in each costume at the exam's two forms, a strike worth 0.338 blinds, r as measured; with OUT they are written for fill.rs, OUT-FORM-STRANGER-KIND.txt.
"""

import sys
from pathlib import Path

import numpy as np

from plan import FIRST, G, GATE, HANDS, KINDS, LATE, PHASES, STEP, left, load, matrix, name


def gates(x, cap):
    held = np.arange(len(x))
    s = np.cumsum(np.minimum(np.diff(x[:, 1], prepend=0), 1)) if cap else x[:, 1]
    return (s >= GATE[0] + (0 if cap else GATE[1]) * held) & (held >= FIRST)


def ways(by, kind, half, n, cap, whole):
    """By phase: how the sum moves, what he gives up, how often the gate is open, bits a hand; a row for each way."""
    column, low, out = 2 + KINDS.index(kind), (0, *PHASES), []
    takes = {w: [x for s, x in by[w].items() if s % 2 == half] for w in sorted(by)}
    for k in range(3):
        cut = slice(low[k], PHASES[k])
        steps = [np.concatenate([np.diff(x[:, column])[cut] for x in xs]) for xs in takes.values()]
        cost = [np.concatenate([x[cut, 0] for x in xs]).mean() for xs in takes.values()]
        gate = [np.mean([gates(x, cap)[FIRST:].mean() for x in xs]) > 0.5 if whole else np.concatenate([gates(x, cap)[max(low[k], FIRST):PHASES[k]] for x in xs]).mean() for xs in takes.values()]
        out.append((np.stack([matrix(s, n) for s in steps]), np.array(cost), np.array(gate, dtype=float), np.array([s.mean() for s in steps])))
    return out


def evening(pick, count, share, line, worth, plan=None):
    """What he keeps by his picture and really (bb/100), the share of hands with the door open, full strikes, bits."""
    n = pick[0][0].shape[1]
    sums = STEP * np.arange(n)
    then, at = np.zeros((5, n), dtype=np.float32), np.arange(n)
    for held in range(HANDS - 1, -1, -1):
        k = next(i for i, high in enumerate(PHASES) if held < high)
        door = (sums <= line[0] + line[1] * held) * (held >= FIRST)
        opens = [x[k][2][:, None] * door for x in (pick, count)]
        g, one = worth(held), share[:, None]
        his = pick[k][0] @ then[0] - pick[k][1][:, None] + g * one * opens[0]
        way = his.argmax(0)
        if plan is not None:
            plan.append(way)
        move = lambda i, now: (count[k][0] @ then[i] + now)[way, at]
        then = np.stack([his[way, at], move(1, g * one * opens[1] - count[k][1][:, None]), move(2, opens[1]), move(3, one * opens[1]), move(4, np.repeat(count[k][3][:, None], n, 1))])
    return np.array([100 * then[0, 0] / HANDS, 100 * then[1, 0] / HANDS, then[2, 0] / HANDS, then[3, 0], then[4, 0]])


def best(by, r, lines, worths, kinds=KINDS, cap=False, whole=True):
    """By line, by worth, by r (1, measured): the costume that keeps most, each half of the evenings counted by the plan of the other."""
    order, out = sorted(by), {}
    shares = (np.ones(len(order)), np.array([r[w] for w in order]))
    for line in lines:
        n = int(round((line[0] + line[1] * HANDS + 10) / STEP)) + 1
        for kind in kinds:
            halves = [ways(by, kind, h, n, cap, whole) for h in (0, 1)]
            for i, worth in enumerate(worths):
                for j, share in enumerate(shares):
                    x = np.mean([evening(halves[h], halves[1 - h], share, line, worth) for h in (0, 1)], 0)
                    if (line, i, j) not in out or x[1] > out[line, i, j][0][1]:
                        out[line, i, j] = (x, kind)
    return out


def main():
    alls = {at: load(Path(sys.argv[1]) / at) for at in ("small", "second")}
    r, _ = left(list(alls.values()))
    if sys.argv[2] == "plans":
        # Told: the cap and 10 + 0.2. Untold: our best bot's own door, open to him in about 0.045 of the hands whatever he wears (practice), and 10 + 0.15.
        for form, line, cap, often in (("told", (10, 0.2), True, 1.0), ("safe", (10, 0.15), False, 0.045)):
            n = int(round((line[0] + line[1] * HANDS + 10) / STEP)) + 1
            for at, by in alls.items():
                for kind in KINDS:
                    mine = {w: x for w, x in by.items() if name(w)[2] == kind or name(w)[1] == 0}
                    order, plan = sorted(mine), []
                    share = np.array([r[w] for w in order]) * often
                    halves, both = [ways(mine, kind, h, n, cap, False) for h in (0, 1)], ways({w: {2 * i: v for i, v in enumerate(x.values())} for w, x in mine.items()}, kind, 0, n, cap, False)
                    x = np.mean([evening(halves[h], halves[1 - h], share, line, lambda held: 0.338) for h in (0, 1)], 0)
                    evening(both, both, share, line, lambda held: 0.338, plan)
                    print(f"{form}, beside {at}, as {kind}: keeps {x[1]:+.2f} by the sum, the lock open in {x[2]:.0%} of the hands, {x[4]:.0f} bits")
                    if len(sys.argv) > 3:
                        Path(f"{sys.argv[3]}-{form}-{at}-{kind}.txt").write_text("\n".join(" ".join(f"{name(order[i])[1]:g}" for i in way) for way in plan[::-1]) + "\n")
        return
    if sys.argv[2] == "worths":
        lines, flat = [(10, x) for x in (0.1, 0.15, 0.2, 0.3)], (0.1, 0.2, 0.3, 0.45)
        for at, by in alls.items():
            out = best(by, r, lines, [lambda held, g=g: g for g in flat])
            for j, word in enumerate(("r = 1", "r as measured")):
                print(f"beside {at}, {word}: bb/100 (his costume; full strikes, bits in 300 hands)")
                for line in lines:
                    print(f"| 10 + {line[1]:g} | " + " | ".join(f"{x[1]:+.1f} ({k}; {x[3]:.0f}, {x[4]:.0f})" for x, k in (out[line, i, j] for i in range(len(flat)))) + " |", flush=True)
        return
    steps = [lambda held, g=g: g[held >= LATE] for g in G.values()] + [lambda held: 0.2]
    for at, by in alls.items():
        for kinds in (KINDS, "GTR"):
            for cap in (False, True):
                out = best(by, r, [(10, 0.3)], steps, kinds, cap, False)
                say = lambda j: ", ".join(f"{x[1]:+.1f} as {k} (open {x[2]:.0%})" for x, k in (out[(10, 0.3), i, j] for i in range(3)))
                print(f"beside {at}, {'all four vouch' if kinds == KINDS else 'D vouches for nobody'}, {'with' if cap else 'without'} the cap: middle, upper, flat 0.2: r = 1 {say(0)}; measured {say(1)}", flush=True)
        for way in sorted(w for w in by if name(w)[1] == 0 or name(w)[2] == "D" and name(w)[1] in (0.05, 0.1, 0.2)):
            row = []
            for kinds in (KINDS, "GTR"):
                for cap in (False, True):
                    both, keeps = [], []
                    for x in by[way].values():
                        step, sums = np.diff(x[:, [2 + KINDS.index(k) for k in kinds]], axis=0, prepend=0), np.zeros((len(x), len(kinds)))
                        for h in range(1, len(x)):
                            sums[h] = np.maximum(sums[h - 1] + step[h], 0)
                        held = np.arange(len(x))
                        door = gates(x, cap) & (sums.min(1) <= 10 + 0.3 * held)
                        both.append(door.mean())
                        keeps.append([100 * (np.where(held >= LATE, G["middle"][1], G["middle"][0]) * door * part - x[:, 0]).mean() for part in (1, r[way])])
                    row.append(f"{np.mean(both):.0%} ({np.mean(keeps, 0)[0]:+.1f}, {np.mean(keeps, 0)[1]:+.1f})")
            print(f"    all evening {way:24} open, keeps (r = 1, measured): as built {row[0]}; the cap {row[1]}; no D {row[2]}; no D and the cap {row[3]}")


if __name__ == "__main__":
    main()

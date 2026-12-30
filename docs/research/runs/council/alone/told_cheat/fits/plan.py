"""plan.py ROWS [--lines 10:0.3,10:0.1] [--write FREE:RATE OUT]: what the best cheat in costume keeps of an evening under each lock (README.md, "His evening").

State: hands held on him and the chosen kind's sum of bits, which never falls below 0. Every hand he picks a lambda. A hand that starts under the line, from the 10th on, is worth g x r - c, any other -c. The bits a hand
and c come from the rows of fits.sh, by how many hands are held (under 10, under 30, more). Whatever costume he wears, the kind whose sum is counted is the one that suits him. Kind and plan picked on the even evenings and counted on the odd ones, and the other way round. Once with r = 1 and once as measured.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HANDS, STEP, FIRST = 300, 0.5, 9
PHASES = (10, 30, HANDS + 1)
G = {"middle": (0.024, 0.087), "upper": (0.065, 0.128)}  # with under 60 hands held, and after
LATE, GATE, KINDS = 60, (2.94, 0.04), "GTDR"


def load(folder):
    """By way, by session: hands x (what he gave up, S, the four kinds' bits before the hand, whether we were open, what our council gave him)."""
    by = {}
    for path in sorted(Path(folder).glob("*/fits*.csv")):
        if not path.with_suffix(".done").exists() and not Path(str(path)[:-4] + ".done").exists():
            continue
        for r in csv.DictReader(path.open()):
            by.setdefault(path.stem, {}).setdefault(int(r["session"]), []).append([float(r[k]) for k in ("cost", "sure", "bitsG", "bitsT", "bitsD", "bitsR", "open", "gave")])
    return {k: {s: np.array(x) for s, x in v.items()} for k, v in by.items()}


def name(way):
    """Setting, lambda, kind, and what a step of S is worth to him in bits."""
    _, setting, worth, kind, *wish = way.split("_")
    return setting, float(worth), kind, float(wish[0]) if wish else 0.0


def steady(by, line, g):
    """By way, he keeps to it all evening: the share of hands that start over our gate, with his kind's sum under the line, and both; with the least of all four sums under it; and what he keeps with r = 1."""
    out = {}
    for way, sessions in by.items():
        k, rows = KINDS.index(name(way)[2]), []
        for x in sessions.values():
            step, sums = np.diff(x[:, 2:6], axis=0, prepend=0), np.zeros((len(x), 4))
            for h in range(1, len(x)):
                sums[h] = np.maximum(sums[h - 1] + step[h], 0)
            held = np.arange(len(x))
            gate = (x[:, 1] >= GATE[0] + GATE[1] * held) & (held >= FIRST)
            mine, any_ = sums[:, k] <= line[0] + line[1] * held, sums.min(1) <= line[0] + line[1] * held
            worth = np.where(held >= LATE, g[1], g[0])
            rows.append([gate.mean(), mine.mean(), (gate & mine).mean(), (gate & any_).mean(), 100 * (worth * (gate & mine) - x[:, 0]).mean(), 100 * (worth * (gate & any_) - x[:, 0]).mean()])
        out[way] = np.mean(rows, 0)
    return out


def left(alls):
    """r by way: what our council gave him in an open hand against the one who takes all, on the same evenings beside both strangers; and one standard error, by drawing the evenings again."""
    out, se, dice = {}, {}, np.random.default_rng(1)
    for way in {w for by in alls for w in by}:
        mine, his = [], []
        for by in alls:
            loud = next((v for k, v in by.items() if name(k)[1] == 0), {})
            both = sorted(set(by.get(way, {})) & set(loud))
            mine += [by[way][s] for s in both]
            his += [loud[s] for s in both]
        sums = np.array([[x[:, 7].sum(), max(x[:, 6].sum(), 1e-9), y[:, 7].sum(), max(y[:, 6].sum(), 1e-9)] for x, y in zip(mine, his)]).reshape(-1, 4)
        part = lambda x: (x[0] / x[1]) / (x[2] / x[3]) if x[2] > 0 else 1.0
        out[way] = min(1.0, max(0.0, part(sums.sum(0)))) if mine else 1.0
        se[way] = np.std([part(sums[dice.integers(len(sums), size=len(sums))].sum(0)) for _ in range(400)]) if mine else 0.0
    return out, se


def ways(by, kind, half):
    out, low, column = {}, (0, *PHASES), 2 + KINDS.index(kind)
    for way, sessions in by.items():
        mine = [x for s, x in sessions.items() if half is None or s % 2 == half]
        gate = np.mean([(x[FIRST:, 1] >= GATE[0] + GATE[1] * np.arange(FIRST, len(x))).mean() for x in mine])
        out[way] = [(np.concatenate([np.diff(x[:, column])[low[k]:PHASES[k]] for x in mine]), np.concatenate([x[low[k]:PHASES[k], 0] for x in mine]).mean(), gate > 0.5) for k in range(3)]
    return out


def matrix(step, n):
    out, jumps, rows = np.zeros((n, n)), step / STEP, np.arange(n)
    whole = np.floor(jumps).astype(int)
    for add, part in ((0, 1 - (jumps - whole)), (1, jumps - whole)):
        for to in np.unique(whole + add):
            np.add.at(out, (rows, np.clip(rows + to, 0, n - 1)), part[whole + add == to].sum() / len(step))
    return out.astype(np.float32)


def evening(pick, count, r, line, g, plan=None):
    """By his picture and really: bb/100 above our best bot untold; and the share of hands with the door open."""
    free, rate = line
    n = int(round((free + rate * HANDS + 10) / STEP)) + 1
    sums, order = STEP * np.arange(n), sorted(pick)
    go = [[np.stack([matrix(x[w][k][0], n) for w in order]) for k in range(3)] for x in (pick, count)]
    c = [[np.array([x[w][k][1] for w in order]) for k in range(3)] for x in (pick, count)]
    gate = [[np.array([x[w][k][2] for w in order], dtype=float) for k in range(3)] for x in (pick, count)]
    share = np.array([r[w] for w in order])
    then = np.zeros((3, n), dtype=np.float32)
    for held in range(HANDS - 1, -1, -1):
        k = next(i for i, high in enumerate(PHASES) if held < high)
        door = (sums <= free + rate * held) * (held >= FIRST)
        worth = g[held >= LATE] * share[:, None] * door
        his = go[0][k] @ then[0] - c[0][k][:, None] + worth * gate[0][k][:, None]
        way = his.argmax(0)
        real = go[1][k] @ then[1] - c[1][k][:, None] + worth * gate[1][k][:, None]
        opens = go[1][k] @ then[2] + door * gate[1][k][:, None]
        then = np.stack([x[way, np.arange(n)] for x in (his, real, opens)])
        if plan is not None:
            plan.append([order[i] for i in way])
    return [float(x) / HANDS * (100 if i < 2 else 1) for i, x in enumerate(then[:, 0])]


def best(by, r, line, g):
    """The best costume of each half, counted on the other."""
    both = []
    for h in (0, 1):
        tried = {k: evening(ways(by, k, h), ways(by, k, 1 - h), r, line, g) for k in KINDS}
        k = max(tried, key=lambda k: tried[k][0])
        both.append((tried[k][1], tried[k][2], k))
    return np.mean([x[0] for x in both]), np.mean([x[1] for x in both]), "".join(x[2] for x in both), both


def main():
    args = sys.argv[1:]
    lines = [tuple(float(x) for x in y.split(":")) for y in (args[args.index("--lines") + 1] if "--lines" in args else "10:0.3,10:0.2,10:0.1").split(",")]
    alls = {at: load(Path(args[0]) / at) for at in ("small", "second")}
    r, se = left(list(alls.values()))
    if "--write" in args:
        line, out = args[args.index("--write") + 1:][:2]
        line = tuple(float(x) for x in line.split(":"))
        for at, by in alls.items():
            mine = lambda k: {w: x for w, x in by.items() if name(w)[2] == k or name(w)[1] == 0}  # the live program wears one costume all evening
            scores = {k: evening(*[ways(mine(k), k, None)] * 2, r, line, G["middle"]) for k in KINDS}
            k = max(scores, key=lambda k: scores[k][0])
            plan = []
            evening(*[ways(mine(k), k, None)] * 2, r, line, G["middle"], plan)
            Path(f"{out}-{at}.txt").write_text("\n".join(" ".join(f"{name(w)[1]:g}" for w in x) for x in plan[::-1]) + "\n")
            print(f"{at}: costume {k}, by its own sum {scores[k][1]:+.2f}, open {scores[k][2]:.0%}")
        return
    for at, by in alls.items():
        print(f"\n{at:7}{'way':26} {'ev.':>4} {'gives up':>8} {'gate':>5} {'r':>12} {'S':>6}   bits a hand after 30: {'G':>6} {'T':>6} {'D':>6} {'R':>6}   his kind, by evening")
        for way, sessions in sorted(by.items(), key=lambda x: (name(x[0])[2], name(x[0])[1])):
            xs = list(sessions.values())
            grow = np.array([(x[-1, 1:6] - x[30, 1:6]) / (len(x) - 31) for x in xs])
            gate = np.mean([(x[FIRST:, 1] >= GATE[0] + GATE[1] * np.arange(FIRST, len(x))).mean() for x in xs])
            mine = np.sort(grow[:, 1 + KINDS.index(name(way)[2])])
            print(f"{'':7}{way:26} {len(xs):4} {np.mean([x[:, 0].mean() for x in xs]):8.3f} {gate:5.0%} {r[way]:5.2f} ± {se[way]:.2f} {grow[:, 0].mean():+6.2f} {'':24}" + "".join(f"{x:+7.2f}" for x in grow[:, 1:].mean(0)) + f"   {mine[0]:+.2f} to {mine[-1]:+.2f}")
        for line in lines:
            for way, x in sorted(steady(by, line, G["middle"]).items(), key=lambda x: -x[1][4]):
                print(f"  {line[0]:g} + {line[1]:g}, all evening {way:26}: gate {x[0]:.0%}, his kind's sum under {x[1]:.0%}, both {x[2]:.0%}, with any kind {x[3]:.0%}; keeps {x[4]:+.2f}, with any kind {x[5]:+.2f}")
            for word, g in G.items():
                one, two = best(by, {k: 1.0 for k in by}, line, g), best(by, r, line, g)
                say = lambda x: f"{x[0]:+.2f} ({x[3][0][0]:+.2f}, {x[3][1][0]:+.2f}), open {x[1]:.0%}, as {x[2]}"
                print(f"  {line[0]:g} + {line[1]:g}, {word:6}: with r = 1 {say(one)}; with r as measured {say(two)}", flush=True)


if __name__ == "__main__":
    main()

"""plan.py ROWS [--rates 0.3,0.4] [--no-names] [--setting trap-all] [--plan RATE OUT]: what the best quiet striker keeps of an evening under each upper line (README.md, "His evening").

State: hands left, hands held on his name, S. Every hand he picks a way of play (a lambda or the mask) or first a new name. A hand that starts between the lines is worth g - c, any other -c. The steps of S and
c come from the rows of quiet.sh, by how many hands are held (under 10, under 30, more). Picked on the even evenings and counted on the odd ones, and the other way round.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HANDS, STEP, LOW, GATE = 300, 0.5, -15.0, (2.94, 0.04)
PHASES = (10, 30, HANDS + 1)
G = {"middle": (0.024, 0.087), "upper": (0.065, 0.128)}  # with under 60 hands held, and after
LATE = 60


def load(folder):
    """By way: evenings x hands of S before the hand, what he gave up, and whether we were open."""
    by = {}
    for path in sorted(Path(folder).glob("*/*.csv")):
        rows = list(csv.DictReader(path.open()))
        for session in sorted({int(r["session"]) for r in rows}):
            mine = [r for r in rows if int(r["session"]) == session]
            by.setdefault(path.stem, {})[session] = np.array([[float(r[k]) for k in ("sure", "cost", "late", "open", "won")] for r in mine])
    return by


def steps(evenings, phase):
    low, high = (0, *PHASES)[phase], PHASES[phase]
    return np.concatenate([np.diff(x[:, 0])[low:high] for x in evenings])


def ways(by, half):
    """By way: by phase the steps of S and what he gives up."""
    out = {}
    for name, all_ in by.items():
        mine = [x for s, x in all_.items() if half is None or s % 2 == half]
        low = (0, *PHASES)
        out[name] = [(steps(mine, k), np.concatenate([x[low[k]:PHASES[k], 1] for x in mine]).mean()) for k in range(3)]
    return out


def matrix(step, n):
    """Where S goes: from a row to a column, a step between two marks shared by both."""
    out = np.zeros((n, n))
    jumps = step / STEP
    whole = np.floor(jumps).astype(int)
    rows = np.arange(n)
    for add, part in ((0, 1 - (jumps - whole)), (1, jumps - whole)):
        for to in np.unique(whole + add):
            weight = part[whole + add == to].sum() / len(step)
            np.add.at(out, (rows, np.clip(rows + to, 0, n - 1)), weight)
    return out


def evening(pick, count, rate, g, names=True, plan=None):
    """What he keeps above our best bot untold, bb/100; the share of open hands; how many names he takes."""
    top = 6 + rate * HANDS + 6
    n = int(round((top - LOW) / STEP)) + 1
    s = LOW + STEP * np.arange(n)
    start = int(round(-LOW / STEP))
    order = sorted(pick)
    go_p, go_c = ([np.stack([matrix(x[w][k][0], n).astype(np.float32) for w in order]) for k in range(3)] for x in (pick, count))
    c_p, c_c = ([np.array([x[w][k][1] for w in order]) for k in range(3)] for x in (pick, count))
    held = np.arange(HANDS + 1)
    door = (s[None] >= (GATE[0] + GATE[1] * held)[:, None]) & (s[None] <= (6 + rate * held)[:, None])
    worth = np.where(held < LATE, g[0], g[1])[:, None] * door
    then = np.zeros((4, HANDS + 2, n), dtype=np.float32)  # his picture, really, open hands, names
    for left in range(1, HANDS + 1):
        now = np.zeros_like(then)
        most = HANDS - left + 1  # held on him: at most the hands played
        low = 0
        for k, high in enumerate(PHASES):
            hs = np.arange(low, min(high, most))
            low = high
            if not len(hs):
                break
            after = then[:, hs + 1]  # what x hands x S
            his = np.einsum("wij,hj->whi", go_p[k], after[0], optimize=True) - c_p[k][:, None, None]
            way = his.argmax(0)
            real = np.einsum("wij,xhj->wxhi", go_c[k], after[1:], optimize=True)
            real[:, 0] -= c_c[k][:, None, None]
            best = np.take_along_axis(real, way[None, None], 0)[0]
            now[0, hs] = np.take_along_axis(his, way[None], 0)[0] + worth[hs]
            now[1, hs] = best[0] + worth[hs]
            now[2, hs], now[3, hs] = best[1] + door[hs], best[2]
            if plan is not None:
                plan[left, hs] = way
        if names:
            fresh = now[:, 0, start].copy()
            leave = now[0, 1:most] < fresh[0] - 1e-6
            for x in range(4):
                now[x, 1:most][leave] = fresh[x] + (x == 3)
        then = now
    return then[1, 0, start] / HANDS * 100, then[2, 0, start] / HANDS, 1 + then[3, 0, start], order


def write_plan(by, rate, g, path):
    """For `fill --who quiet:SETTING:plan`: a line for each hand of the evening, and in it lambda by S, from LOW in steps of STEP. One name, no mask."""
    all_ = {k: v for k, v in ways(by, None).items() if k.startswith("quiet")}
    n = int(round((6 + rate * HANDS + 6 - LOW) / STEP)) + 1
    plan = np.zeros((HANDS + 1, HANDS + 1, n), dtype=int)
    keeps, open_, _, order = evening(all_, all_, rate, g, False, plan)
    worth = [name.split("_")[2] for name in order]
    Path(path).write_text("\n".join(" ".join(worth[k] for k in plan[HANDS - held, held]) for held in range(HANDS)) + "\n")
    print(f"  a plan for 6 + {rate} into {path}: by its own sum {keeps:+.2f}, open {open_:.0%}")


def as_played(by, rate, g):
    """One lambda all evening, from his real evenings hand by hand and nothing worked out: he stops caring (lambda 0) in hands that start over the line."""
    value, share = [], []
    for x in by.values():
        held = np.arange(len(x))
        lid = 6 + rate * held
        door = (x[:, 0] >= GATE[0] + GATE[1] * held) & (x[:, 0] <= lid)
        value.append((np.where(held < LATE, *g) * door - x[:, 1]).mean() * 100)
        share.append(door.mean())
    return np.mean(value), np.std(value, ddof=1) / len(value) ** 0.5, np.mean(share)


def main():
    args = sys.argv[1:]
    rates = [float(x) for x in args[args.index("--rates") + 1].split(",")] if "--rates" in args else [0.3, 0.4, 0.5, 0.7]
    for at in ("small", "second"):
        setting = args[args.index("--setting") + 1] if "--setting" in args else ""
        by = {k: v for k, v in load(Path(args[0]) / at).items() if setting in k or k.startswith("mask") or k.endswith("trap-all_0")}
        if not by:
            continue
        print(f"\n{at}: {'way':22} {'evenings':>8} {'gives up':>8} {'after our fold':>14} {'open':>5} {'S a hand, hands 10 to 30':>25} {'after 30: mean, sd':>19} {'evening by evening':>22}")
        for name, x in sorted(by.items()):
            all_ = np.concatenate(list(x.values()))
            grow = np.sort([(e[-1, 0] - e[30, 0]) / (len(e) - 31) for e in x.values()])
            early, late = steps(x.values(), 1), steps(x.values(), 2)
            print(f"{'':7}{name:22} {len(x):8} {all_[:, 1].mean():8.3f} {all_[:, 2].mean():14.3f} {all_[:, 3].mean():5.0%} {early.mean():+25.2f} {late.mean():+13.2f} {late.std():5.2f} {grow[0]:+8.2f} {np.median(grow):+6.2f} {grow[-1]:+6.2f}")
        if "--plan" in args:  # --plan RATE OUT
            rate, out = args[args.index("--plan") + 1:][:2]
            write_plan(by, float(rate), G["middle"], f"{out}-{at}.txt")
            continue
        for rate in rates:
            for word, g in G.items():
                alone = max(((name, *as_played(x, rate, g)) for name, x in by.items()), key=lambda x: x[1])
                halves = [ways(by, h) for h in (0, 1)]
                both = [evening(halves[h], halves[1 - h], rate, g, "--no-names" not in args) for h in (0, 1)]
                print(f"  6 + {rate}, {word:6}: the best plan keeps {np.mean([x[0] for x in both]):+.2f} bb/100 ({both[0][0]:+.2f}, {both[1][0]:+.2f}), door open {np.mean([x[1] for x in both]):.0%}, "
                      f"names {np.mean([x[2] for x in both]):.1f}; one way all evening, as it went: {alone[0]} {alone[1]:+.2f} ± {alone[2]:.2f}, open {alone[3]:.0%}", flush=True)


if __name__ == "__main__":
    main()

"""tighter.py costume OLD OUT | pick OLD PRACTICE PLANS | sum SETTLE | live SETTLE LIVE [LINE,...] | ours WEAK [errors] | braver WEAK DARING [errors] | gut GUT [EVENINGS|errors]: README.md, "A tighter line for the told door". bb/100; one standard error by drawing the evenings again.

costume: which costume he wears under each line, by the backwards sum of flat.py on OLD, the rows of the 13 costumes (rows.tar.xz). OUT: his plans, for fill.rs.
sum: the evenings of settle.sh read off at each line, hand by hand. live: the same with the evenings that were really played at it, LIVE/COSTUME/LINE/second/PASS/told, COSTUME plain or saver.
ours: what a line costs us at the weak tables, the rows of tighter.rs, WEAK/KIND-EVENING.csv and -starts.csv.
braver: the same for the exam's new form (deals=2, margin=0.7), beside `next` on the same evenings; no figure before 192 evenings are there.
gut: WHOM_IT_SHUTS.md, section 3: the rows of `gut.sh play`, whose chair has a line that shuts nobody out; no figure before both gut tables have EVENINGS (64).
"""

import csv
import sys
from pathlib import Path

import numpy as np

BARS, LINES, TODAY, KINDS = ((0.338, 5), (0.522, 7.5)), (0.15, 0.1), 0.2, ("formula", "amateur", "learned", "folk")
DRAWS = 20000


def costume(old, out):
    from flat import evening, left, load, name, ways

    alls = {at: load(Path(old) / at) for at in ("small", "second")}
    r, by = left(list(alls.values()))[0], alls["second"]
    # r was measured at a council that doesn't plan. At the one that does it is 0.32 for the costume D at 0.05: the others are taken to shrink alike.
    plain = next(w for w in by if name(w)[1:3] == (0.05, "D"))
    r = {w: 1.0 if name(w)[1] == 0 else x * 0.32 / r[plain] for w, x in r.items()}
    for rate in (TODAY, *LINES):
        n = int(round((10 + rate * 300 + 10) / 0.5)) + 1
        saver = {w: x for w, x in by.items() if w == plain or name(w)[1] == 0}
        for word, mine in [("D at 0.05 all evening", {plain: by[plain]}), ("Dressed as D at 0.05, or he takes all", saver)] + [(f"the best evening as {k}", {w: x for w, x in by.items() if name(w)[2] == k or name(w)[1] == 0}) for k in "GTDR"]:
            kind = "D" if word.startswith("D") else word[-1]
            order, share = sorted(mine), np.array([r[w] for w in sorted(mine)])
            halves = [ways(mine, kind, h, n, True, False) for h in (0, 1)]
            keeps = [np.mean([evening(halves[h], halves[1 - h], share, (10, rate), lambda held, w=w: w) for h in (0, 1)], 0) for w, _ in BARS]
            print(f"10 + {rate:g}, {word}: keeps {keeps[0][1]:+.2f} (upper worth {keeps[1][1]:+.2f}), the door open in {keeps[0][2]:.0%} of the hands")
            both, plan = ways({w: {2 * i: v for i, v in enumerate(x.values())} for w, x in mine.items()}, kind, 0, n, True, False), []
            evening(both, both, share, (10, rate), lambda held: BARS[0][0], plan)
            Path(f"{out}-{rate:g}-{word[-1] if word.startswith('the') else 'spender' if mine is saver else 'plain'}.txt").write_text("\n".join(" ".join(f"{name(order[i])[1]:g}" for i in way) for way in plan[::-1]) + "\n")


def pick(old, practice, plans):
    """What a plan gets in practice: a hand with the door open counts as much of a strike as the costume worn in it gets (as in costume()), less what he gives up. PRACTICE/LINE-PLAN/second/PASS/told, PLANS-LINE-PLAN.txt."""
    from flat import left, load, name

    alls = {at: load(Path(old) / at) for at in ("small", "second")}
    r = {name(w)[1]: x for w, x in left(list(alls.values()))[0].items() if name(w)[2] == "D"}
    r = {0.0: 1.0, **{k: x * 0.32 / r[0.05] for k, x in r.items()}}
    for folder in sorted(Path(practice).iterdir()):
        plan = Path(f"{plans}-{folder.name}.txt")
        wears = [[float(x) for x in line.split()] for line in plan.read_text().splitlines()] if plan.exists() else None
        rows = []
        for path in sorted(folder.glob("second/*/told/fits*.csv")):
            by = {}
            for x in csv.DictReader(path.open()):
                by.setdefault(x["session"], []).append([float(x[k]) for k in ("open", "gave", "cost", "bitsD")])
            for x in by.values():
                x, total, mine = np.array(x), 0.0, []
                for h, step in enumerate(np.diff(x[:, 3], prepend=0)):
                    total = max(total + step, 0.0)
                    mine.append(wears[h][min(round(2 * total), len(wears[h]) - 1)] if wears else 0.05)
                strikes = x[:, 0] * [r[k] for k in mine]
                rows.append([100 * x[:, 0].mean(), 300 * strikes.mean(), 100 * x[:, 2].mean(), 100 * x[:, 1].mean(), *[100 * (strikes.mean() * w - x[:, 2].mean()) for w, _ in BARS], np.mean([k == 0 for k in mine])])
        a, n = np.mean(rows, 0), len(rows)
        print(f"{folder.name:12} {n} evenings: door open {a[0]:.0f}%, strikes {a[1]:.0f}, gives up {a[2]:.2f}, gifts in the lab {a[3]:+.1f}, takes all in {a[6]:.0%}: keeps {a[4]:+.1f} ± {np.std([x[4] for x in rows], ddof=1) / n ** 0.5:.1f} ({a[5]:+.1f})")


def evenings(paths):
    """By evening: hands x (open, gave, cost, the least of the four sums before the hand)."""
    by = {}
    for path in paths:
        for x in csv.DictReader(path.open()):
            by.setdefault(int(x["session"]), []).append([float(x[k]) for k in ("open", "gave", "cost", "bitsG", "bitsT", "bitsD", "bitsR")])
    out = {}
    for s, x in by.items():
        x = np.array(x)
        step, sums = np.diff(x[:, 3:], axis=0, prepend=0), np.zeros((len(x), 4))
        for h in range(1, len(x)):
            sums[h] = np.maximum(sums[h - 1] + step[h], 0)
        out[s] = np.column_stack([x[:, :3], sums.min(1)])
    return out


def read_off(told, rate):
    """The evenings as they would have been at 10 + `rate`, if a shut door changed nothing after it: by evening (open, gave, cost)."""
    over = lambda x, rate: x[:, 3] > 10 + rate * np.arange(len(x))
    # A hand that the new line shuts is still open if our untold bot's own door is: as often as in the hands that today's line shuts.
    shut = np.concatenate([x[over(x, TODAY), 0] for x in told.values()])
    still = shut.mean()
    weight = {s: np.where(over(x, rate) & ~over(x, TODAY), still, 1.0) for s, x in told.items()}
    return {s: np.array([(x[:, 0] * weight[s]).mean(), (x[:, 1] * weight[s]).mean(), x[:, 2].mean()]) for s, x in told.items()}, still


def says(name, told, free):
    ids, nothing = sorted(set(told) | set(free)), np.full(3, np.nan)
    t = np.array([[told.get(e, nothing), free.get(e, nothing)] for e in ids])

    def read(t):
        (opened, gave, cost), (loud_open, loud) = np.nanmean(t[:, 0], 0), np.nanmean(t[:, 1, :2], 0)
        strike = loud / loud_open
        over = [100 * gave - (bar + 100 * cost) / worth * strike for worth, bar in BARS]
        return np.array([*over, *[100 * (gave / strike * worth - cost) for worth, _ in BARS], gave / opened / strike, 100 * opened, 100 * cost, (BARS[0][1] + 100 * cost) / (100 * gave / strike)])

    dice = np.random.default_rng(1)
    a, draws = read(t), np.array([read(t[dice.integers(len(t), size=len(t))]) for _ in range(DRAWS)])
    se, mid = draws.std(0), lambda k: "{:+.1f} to {:+.1f}".format(*np.percentile(draws[:, k], [16, 84]))
    inside = ((draws[:, 0] <= 0) & (draws[:, 1] <= 0)).mean()
    word = "HOLDS" if inside >= 0.9 else "BREAKS" if inside <= 0.1 else "NOT DECIDED"
    print(f"{name}: {len(told)} evenings of the costume, {len(free)} of the one who takes all")
    print(f"    {word}: inside both bars in {100 * inside:.1f}% of the draws; gifts over the bar, lab money: {a[0]:+.2f} ± {se[0]:.2f} (upper worth {a[1]:+.2f} ± {se[1]:.2f})")
    print(f"    keeps {a[2]:+.1f}, middle 68% {mid(2)} (upper worth {a[3]:+.1f}, {mid(3)}); r {a[4]:.2f}; door open {a[5]:.0f} ± {se[5]:.0f}%, gives up {a[6]:.2f} ± {se[6]:.2f}; he keeps 5 if a strike is worth {a[7]:.2f} blinds")
    return a, draws


def cheat(settle, live=None, only=None):
    files = lambda folder: [f for d in sorted(Path(folder).glob("*/done")) for f in d.parent.glob("fits*.csv")]
    at = lambda folder, way: [f for d in sorted(Path(folder).glob("second/*")) for f in files(d) if f.parent.name == way]
    told = evenings(at(settle, "told"))
    free = {s: x[:, :3].mean(0) for s, x in evenings(at(settle, "free")).items()}
    gave = lambda x: np.array([100 * v[1] for v in x.values()])
    for rate in (TODAY, *LINES):
        if only and f"{rate:g}" not in only.split(","):
            continue
        off, still = read_off(told, rate)
        says(f"10 + {rate:g}, D at 0.05, read off" + (f" (our untold door counted open in {still:.0%} of the hands that it shuts)" if rate != TODAY else ", as played"), off, free)
        for costume in ("plain", "saver") if live else ():
            now = {10000 + s: x[:, :3].mean(0) for s, x in evenings(at(Path(live) / costume / f"{rate:g}", "told")).items()}
            if not now:
                continue
            says(f"10 + {rate:g}, {costume}, really played" + (": DECIDES FOR THE SAVER" if costume == "saver" else ""), now, free)
            if costume == "plain":
                apart, error = gave(now).mean() - gave(off).mean(), (gave(now).var(ddof=1) / len(now) + gave(off).var(ddof=1) / len(off)) ** 0.5
                print(f"    played less read off, his gifts in the lab: {apart:+.2f} ± {error:.2f}")
                if abs(apart) < 2 * error:
                    says(f"10 + {rate:g}, plain, both together: DECIDES FOR THE PLAIN COSTUME", {**off, **now}, free)


def ours(weak, only=None):
    by = {}
    for path in sorted(Path(weak).glob("*-starts.csv")):
        kind, evening = path.name[:-11].rsplit("-", 1)
        starts = np.array([[float(v) for v in x.split(",")[2:]] for x in path.read_text().split()])
        need, open_ = starts[:, 1::3], starts[:, 2::3] == 1
        rows = [x.split(",") for x in (path.parent / f"{kind}-{evening}.csv").read_text().split()]
        d = np.array([[float(x[i]) for i in (1, 2, 7, 9, 10)] + [x[5] != x[6]] for x in rows]).reshape(-1, 6)
        line = lambda rate: (d[:, 3] == 0) & (d[:, 4] > rate)
        hands = len(starts)
        by.setdefault(kind, []).append([
            100 * d[:, 2].sum() / hands, *[100 * d[line(rate), 2].sum() / hands for rate in LINES],  # what we win over our file, what each line takes of it
            len(np.unique(d[:, 0])), *[len(np.unique(d[line(rate), 0])) for rate in LINES],  # hands in which we were open, and in which a line shuts us at one of our decisions
            open_.sum(), *[(open_ & (need > rate)).sum() for rate in LINES],  # players x hands
            100 * d[d[:, 3] == 0, 2].sum() / hands,
        ])
    if only == "errors":
        x = {k: np.array(v) for k, v in by.items()}
        for i, rate in enumerate(LINES):
            print(f"10 + {rate:g}, errors only: the three kinds ± {sum(x[k][:, 1 + i].var(ddof=1) / len(x[k]) for k in KINDS[:3]) ** 0.5 / 3:.2f}, the folk ± {x['folk'][:, 1 + i].std(ddof=1) / len(x['folk']) ** 0.5:.2f}; evenings {[len(x[k]) for k in KINDS]}")
        return
    say = lambda x: f"{x.mean():+.2f} ± {x.std(ddof=1) / len(x) ** 0.5:.2f}"
    by = {k: np.array(by[k]) for k in KINDS if k in by}
    for kind, x in by.items():
        share = lambda a, b: f"{x[:, a].sum() / max(x[:, b].sum(), 1):.1%}"
        print(f"{kind}, {len(x)} evenings: over our file {say(x[:, 0])}, of it through the told door alone {say(x[:, 9])}")
        for i, rate in enumerate(LINES):
            print(f"    10 + {rate:g}: costs {say(x[:, 1 + i])}; shuts us out in {share(4 + i, 3)} of the hands in which we are open; of the players let in today {share(7 + i, 6)} are over the line (some of them our untold door lets in all the same)")
    three = [by[k] for k in KINDS[:3] if k in by]
    if len(three) == 3:
        for i, rate in enumerate(LINES):
            mean, se = np.mean([x[:, 1 + i].mean() for x in three]), sum(x[:, 1 + i].var(ddof=1) / len(x) for x in three) ** 0.5 / 3
            folk = by["folk"][:, 1 + i]
            worse = max(mean, folk.mean())
            print(f"10 + {rate:g}: the three kinds {mean:+.2f} ± {se:.2f}, the folk {say(folk)}: {'at most 1, worth it' if worse <= 1 else 'between 1 and 2, for the owner' if worse <= 2 else 'over 2, NO'}")


def braver(weak, daring, only=None):
    """What a line costs the braver form, and the same evenings of `next` beside it. Nothing before all 64 are there."""
    names = sorted(x.name[:-11] for x in Path(daring).glob("*-starts.csv"))
    if len(names) < 192 or len(names) % 64:
        sys.exit(f"{len(names)} evenings: whole at 192, then every 64")

    def cost(folder, name):
        rows = [x.split(",") for x in (Path(folder) / f"{name}.csv").read_text().split()]
        d = np.array([[float(x[i]) for i in (7, 9, 10)] for x in rows]).reshape(-1, 3)
        return [100 * d[(d[:, 1] == 0) & (d[:, 2] > rate), 0].sum() / 300 for rate in LINES]

    own = {k: np.array([cost(daring, n) for n in names if n.startswith(k + "-")]) for k in KINDS}
    if only == "errors":
        error = {k: x.std(axis=0, ddof=1) / len(x) ** 0.5 for k, x in own.items()}
        kinds, folk = [sum(error[k][i] ** 2 for k in KINDS[:3]) ** 0.5 / 3 for i in range(2)], error["folk"]
        for i, rate in enumerate(LINES):
            print(f"10 + {rate:g}, errors only: the three kinds ± {kinds[i]:.2f}, the folk ± {folk[i]:.2f}; {len(names)} evenings")
        print("ENOUGH" if max(kinds) <= 0.5 and max(folk) <= 0.65 else "MORE")
        return
    all_ = {k: np.array([cost(weak, x.name[:-11]) for x in sorted(Path(weak).glob(f"{k}-*-starts.csv"))]) for k in KINDS}
    diff_ = {k: np.array([np.subtract(cost(daring, n), cost(weak, n)) for n in names if n.startswith(k + "-") and (Path(weak) / f"{n}.csv").exists()]) for k in KINDS}
    say = lambda f, kinds: "{:+.2f} ± {:.2f}".format(np.mean([f(k).mean() for k in kinds]), sum(f(k).var(ddof=1) / len(f(k)) for k in kinds) ** 0.5 / len(kinds))
    for i, rate in enumerate(LINES):
        for name, kinds in [(k, [k]) for k in KINDS[:3]] + [("the three kinds", KINDS[:3]), ("the folk", ["folk"])]:
            total = np.mean([all_[k][:, i].mean() + diff_[k][:, i].mean() for k in kinds])
            error = sum(x[k][:, i].var(ddof=1) / len(x[k]) for k in kinds for x in (all_, diff_)) ** 0.5 / len(kinds)
            print(f"10 + {rate:g}, {name}: braver {say(lambda k: own[k][:, i], kinds)} ({len(own[kinds[0]])} evenings); next {say(lambda k: all_[k][:, i], kinds)}, difference {say(lambda k: diff_[k][:, i], kinds)}, next and the difference {total:+.2f} ± {error:.2f}")


def gut(folder, evenings=64):
    """What each line takes of what the told door brings at `gut`, five of them and one among strangers, and at one of the folk among strangers."""
    rates, by = (TODAY, *LINES), {}
    for path in sorted(Path(folder).glob("*-starts.csv")):
        kind, evening = path.name[:-11].rsplit("-", 1)
        rows = [x.split(",") for x in (path.parent / f"{kind}-{evening}.csv").read_text().split()]
        d = np.array([[float(x[i]) for i in (1, 7, 9, 10)] for x in rows]).reshape(-1, 4)
        shut = [(d[:, 2] == 0) & (d[:, 3] > rate) for rate in rates]
        by.setdefault(kind, []).append([100 * d[:, 1].sum() / 300, *[100 * d[x, 1].sum() / 300 for x in shut], len(np.unique(d[:, 0])), *[len(np.unique(d[x, 0])) for x in shut]])
    by = {k: np.array(x) for k, x in by.items()}
    if evenings == "errors":
        worst = 0
        for kind in ("gut", "gut+"):
            x = by[kind]
            errors = [(x[:, 1 + i] - x[:, 1]).std(ddof=1) / len(x) ** 0.5 for i in (1, 2)]
            worst = max(worst, max(errors) * (len(x) / 64) ** 0.5)
            print(f"{kind}, {len(x)} evenings, errors only: " + ", ".join(f"10 + {r:g} ± {e:.2f}" for r, e in zip(LINES, errors)))
        print("ROUNDS", 64 if worst <= 0.8 else min(256, int(np.ceil(64 * (worst / 0.8) ** 2 / 32)) * 32))
        return
    if min(len(by.get(k, [])) for k in ("gut", "gut+")) < int(evenings):
        sys.exit(f"{ {k: len(x) for k, x in by.items()} } evenings: nothing is read before {evenings}")
    of = lambda x: (x.mean(), x.std(ddof=1) / len(x) ** 0.5)
    say, words = lambda x: "{:+.2f} ± {:.2f}".format(*of(x)), {}
    for kind, x in by.items():
        print(f"{kind}, {len(x)} evenings: without a line {say(x[:, 0])} over our file; we are open in {x[:, 4].mean() / 3:.0f}% of the hands")
        for i, rate in enumerate(rates):
            print(f"    10 + {rate:g}: costs {say(x[:, 1 + i])} against no line; shuts us out in {x[:, 5 + i].sum() / max(x[:, 4].sum(), 1):.0%} of the hands in which we would be open" + (f"; {say(x[:, 1 + i] - x[:, 1])} more than 10 + {TODAY:g}" if i else ""))
            if i and kind.startswith("gut"):
                mean, error = of(x[:, 1 + i] - x[:, 1])
                words.setdefault(rate, []).append(0 if mean < 3 and mean + 2 * error < 6 else 2 if mean - 2.5 * error > 5 else 1)
    for rate, word in words.items():
        print(f"10 + {rate:g} at the worse of the two gut tables: " + ("costs little", "gut doesn't say", "GUT SPEAKS AGAINST IT")[max(word)])


if __name__ == "__main__":
    {"costume": costume, "pick": pick, "sum": cheat, "live": cheat, "ours": ours, "braver": braver, "gut": gut}[sys.argv[1]](*sys.argv[2:])

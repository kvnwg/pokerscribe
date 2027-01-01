"""tighter.py costume OLD OUT | pick OLD PRACTICE PLANS | sum SETTLE | live SETTLE LIVE [LINE,...] | ours WEAK [errors] | braver WEAK DARING [errors] | gut GUT [EVENINGS|errors] | both ROWS...: README.md, "A tighter line for the told door". bb/100; one standard error by drawing the evenings again.

costume: which costume he wears under each line, by the backwards sum of flat.py on OLD, the rows of the 13 costumes (rows.tar.xz). OUT: his plans, for fill.rs.
sum: the evenings of settle.sh read off at each line, hand by hand. live: the same with the evenings that were really played at it, LIVE/COSTUME/LINE/second/PASS/told, COSTUME plain or saver.
ours: what a line costs us at the weak tables, the rows of tighter.rs, WEAK/KIND-EVENING.csv and -starts.csv.
braver: the same for the exam's new form (deals=2, margin=0.7), beside `next` on the same evenings (WEAK `-`: by itself); no figure before 192 evenings are there.
gut: WHOM_IT_SHUTS.md, section 3: the rows of `gut.sh play`, whose chair has no lock at all; no figure before both gut tables have EVENINGS (64).
These three want the rows of `gut.sh on`: what a tighter line takes is priced there with a council of that line playing on.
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


def rows_of(folder, name):
    """Our decisions of an evening: hand, what our move is worth over the file's with the file playing on, is our untold door open, how tight a line lets everybody in, what our move is worth over the one of a council with a tighter line with that council playing on (`gut.sh on`: 0 where nobody is over 10 + 0.1)."""
    rows = [x.split(",") for x in (Path(folder) / f"{name}.csv").read_text().split()]
    return np.array([[float(x[i]) for i in (1, 7, 9, 10, 15)] for x in rows]).reshape(-1, 5)


def takes(d, door, plan):
    """What the two locks take at each decision, in big blinds: where the told door is the only open one, what our move is worth over the file's; where the untold one lets him in all the same, what it is worth over the move of the council without its plan."""
    return np.where(d[:, 3] > np.where(d[:, 2] == 0, door, plan), d[:, 4], 0)


VERSIONS = (
    ("the door's lock alone", lambda d, rate: takes(d, rate, TODAY)),
    ("both locks", lambda d, rate: takes(d, rate, rate)),
    ("the door's lock alone by the ruler before", lambda d, rate: np.where((d[:, 2] == 0) & (d[:, 3] > rate), d[:, 1], 0)),
)


def mean_of(parts):
    """The mean of some kinds' means, its error."""
    return np.mean([x.mean() for x in parts]), sum(x.var(ddof=1) / len(x) for x in parts) ** 0.5 / len(parts)


def ours(weak, only=None):
    """Since 1 January: two versions of a tighter line, the door's lock alone (the plan's stays at 10 + 0.2) and both."""
    by = {}
    for path in sorted(Path(weak).glob("*-starts.csv")):
        kind, evening = path.name[:-11].rsplit("-", 1)
        starts = np.array([[float(v) for v in x.split(",")[2:]] for x in path.read_text().split()])
        need, open_, d, hands = starts[:, 1::3], starts[:, 2::3] == 1, rows_of(path.parent, f"{kind}-{evening}"), len(starts)
        line = lambda rate, other: (d[:, 2] == other) & (d[:, 3] > rate)
        by.setdefault(kind, []).append([
            100 * d[:, 1].sum() / hands, 100 * d[d[:, 2] == 0, 1].sum() / hands,  # what we win over our file, and through the told door alone
            *[100 * price(d, rate).sum() / hands for _, price in VERSIONS for rate in LINES],
            len(np.unique(d[:, 0])), *[len(np.unique(d[line(rate, other), 0])) for other in (0, 1) for rate in LINES],  # hands in which we were open, in which a line shuts us, in which it takes the plan
            open_.sum(), *[(open_ & (need > rate)).sum() for rate in LINES],  # players x hands
        ])
    by, say = {k: np.array(by[k]) for k in KINDS if k in by}, lambda parts: "{:+.2f} ± {:.2f}".format(*mean_of(parts))
    groups = [(k, [by[k][:, :]]) for k in by] + [("the three kinds", [by[k] for k in KINDS[:3] if k in by])]
    if only == "errors":
        for v, (version, _) in enumerate(VERSIONS):
            for i, rate in enumerate(LINES):
                print(f"10 + {rate:g}, {version}, errors only: " + ", ".join(f"{name} ± {mean_of([x[:, 2 + 2 * v + i] for x in parts])[1]:.2f}" for name, parts in groups if name in ("folk", "the three kinds")))
        return
    for kind, x in by.items():
        share = lambda a, b: f"{x[:, a].sum() / max(x[:, b].sum(), 1):.1%}"
        print(f"{kind}, {len(x)} evenings, by our file playing on: over our file {say([x[:, 0]])}, of it through the told door alone {say([x[:, 1]])}")
        for i, rate in enumerate(LINES):
            print(f"    10 + {rate:g}: the door's lock alone costs {say([x[:, 2 + i]])}, both locks {say([x[:, 4 + i]])} (by the ruler before, the door's alone {say([x[:, 6 + i]])}); of the hands in which we are open it shuts us out in {share(9 + i, 8)} and takes the plan in {share(11 + i, 8)}; of the players let in today {share(14 + i, 13)} are over the line")
    for v, (version, _) in enumerate(VERSIONS):
        for i, rate in enumerate(LINES):
            three, folk = [[x[:, 2 + 2 * v + i] for x in parts] for name, parts in sorted(groups, key=lambda g: g[0], reverse=True) if name in ("folk", "the three kinds")]
            worse = max(mean_of(three)[0], mean_of(folk)[0])
            print(f"10 + {rate:g}, {version}: the three kinds {say(three)}, the folk {say(folk)}: {'at most 1, worth it' if worse <= 1 else 'between 1 and 2, for the owner' if worse <= 2 else 'over 2, NO'}")


def braver(weak, daring, only=None):
    """What a line costs the braver form, and the same evenings of `next` beside it. Nothing before 192 evenings are there."""
    names = sorted(x.name[:-11] for x in Path(daring).glob("*-starts.csv"))
    if len(names) < 192 or len(names) % 64:
        sys.exit(f"{len(names)} evenings: whole at 192, then every 64")
    what = [(version, rate, price) for version, price in VERSIONS for rate in LINES]
    cost = lambda folder, name: (lambda d: [100 * price(d, rate).sum() / 300 for _, rate, price in what])(rows_of(folder, name))
    own = {k: np.array([cost(daring, n) for n in names if n.startswith(k + "-")]) for k in KINDS}
    if only == "errors":
        enough = {}
        for i, (version, rate, _) in enumerate(what):
            three, folk = mean_of([own[k][:, i] for k in KINDS[:3]])[1], mean_of([own["folk"][:, i]])[1]
            enough[version] = enough.get(version, True) and three <= 0.5 and folk <= 0.65
            print(f"10 + {rate:g}, {version}, errors only: the three kinds ± {three:.2f}, the folk ± {folk:.2f}; {len(names)} evenings")
        print("ENOUGH" if enough[what[0][0]] and (enough[what[2][0]] or len(names) >= 256) else "MORE")
        return
    if weak == "-":
        for i, (version, rate, _) in enumerate(what):
            print(f"10 + {rate:g}, {version}, {len(names)} evenings of the braver form: " + ", ".join("{} {:+.2f} ± {:.2f}".format(name, *mean_of([own[k][:, i] for k in kinds])) for name, kinds in [(k, [k]) for k in KINDS] + [("the three kinds", KINDS[:3])]))
        return
    all_ = {k: np.array([cost(weak, x.name[:-11]) for x in sorted(Path(weak).glob(f"{k}-*-starts.csv"))]) for k in KINDS}
    diff_ = {k: np.array([np.subtract(cost(daring, n), cost(weak, n)) for n in names if n.startswith(k + "-") and (Path(weak) / f"{n}.csv").exists()]) for k in KINDS}
    say = lambda x, kinds, i: "{:+.2f} ± {:.2f}".format(*mean_of([x[k][:, i] for k in kinds]))
    for i, (version, rate, _) in enumerate(what):
        for name, kinds in [(k, [k]) for k in KINDS[:3]] + [("the three kinds", KINDS[:3]), ("the folk", ["folk"])]:
            total = sum(mean_of([x[k][:, i] for k in kinds])[0] for x in (all_, diff_))
            error = sum(mean_of([x[k][:, i] for k in kinds])[1] ** 2 for x in (all_, diff_)) ** 0.5
            print(f"10 + {rate:g}, {version}, {name}: braver {say(own, kinds, i)} ({len(own[kinds[0]])} evenings); next {say(all_, kinds, i)}, difference {say(diff_, kinds, i)}, next and the difference {total:+.2f} ± {error:.2f}")
    for kind, x in own.items():
        print(f"{kind}: the braver form over our file " + "{:+.1f} ± {:.1f}".format(*mean_of([np.array([100 * rows_of(daring, n)[:, 1].sum() / 300 for n in names if n.startswith(kind + "-")])])))


def gut(folder, evenings=64):
    """What each line takes at `gut`, five of them and one among strangers, and at one of the folk among strangers; the chair has no lock at all, so today's line has its price too."""
    what = [("today's 10 + 0.2", (TODAY, TODAY))] + [(f"10 + {rate:g}, {version}", (rate, plan or rate)) for version, plan in (("the door's lock alone", TODAY), ("both locks", None)) for rate in LINES]
    by = {}
    for path in sorted(Path(folder).glob("*-starts.csv")):
        kind, evening = path.name[:-11].rsplit("-", 1)
        d = rows_of(folder, f"{kind}-{evening}")
        hands = lambda here: len(np.unique(d[here, 0]))
        by.setdefault(kind, []).append([100 * d[:, 1].sum() / 300, *[100 * takes(d, *locks).sum() / 300 for _, locks in what], hands(d[:, 0] >= 0), *[hands((d[:, 2] == 0) & (d[:, 3] > door)) for _, (door, _) in what], *[hands((d[:, 2] == 1) & (d[:, 3] > plan)) for _, (_, plan) in what]])
    by, n = {k: np.array(x) for k, x in by.items()}, len(what)
    if evenings == "errors":
        worst = 0
        for kind in ("gut", "gut+"):
            x = by[kind]
            errors = [mean_of([x[:, 1 + i] - x[:, 1]])[1] for i in range(1, n)]
            worst = max(worst, max(errors) * (len(x) / 64) ** 0.5)
            print(f"{kind}, {len(x)} evenings, errors only, more than today's line: " + "; ".join(f"{name} ± {e:.2f}" for (name, _), e in zip(what[1:], errors)))
        print("ROUNDS", 64 if worst <= 0.8 else min(256, int(np.ceil(64 * (worst / 0.8) ** 2 / 32)) * 32))
        return
    if min(len(by.get(k, [])) for k in ("gut", "gut+")) < int(evenings):
        sys.exit(f"{ {k: len(x) for k, x in by.items()} } evenings: nothing is read before {evenings}")
    say, words = lambda x: "{:+.2f} ± {:.2f}".format(*mean_of([x])), {}
    for kind, x in by.items():
        print(f"{kind}, {len(x)} evenings: without any lock {say(x[:, 0])} over our file; we are open in {x[:, 1 + n].mean() / 3:.0f}% of the hands")
        for i, (name, _) in enumerate(what):
            share = lambda a: f"{x[:, a].sum() / max(x[:, 1 + n].sum(), 1):.0%}"
            print(f"    {name}: costs {say(x[:, 1 + i])} against no lock; of the hands in which we would be open it shuts us out in {share(2 + n + i)} and takes the plan in {share(2 + 2 * n + i)}" + (f"; {say(x[:, 1 + i] - x[:, 1])} more than today's" if i else ""))
            if i and kind.startswith("gut"):
                mean, error = mean_of([x[:, 1 + i] - x[:, 1]])
                words.setdefault(name, []).append(0 if mean < 3 and mean + 2 * error < 6 else 2 if mean - 2.5 * error > 5 else 1)
    for name, word in words.items():
        print(f"{name}, at the worse of the two gut tables: " + ("costs little", "gut doesn't say", "GUT SPEAKS AGAINST IT")[max(word)])


def both(*folders):
    """What `lock=both` costs more than the same council without the word: whoever is over the line finds the untold door shut too, so the hand is our file's to the end and the file plays on in the prices. At `gut` the chair has no lock, so what today's line takes already goes off."""
    for folder in folders:
        names = sorted({p.name[:-11].rsplit("-", 1)[0] for p in Path(folder).glob("*-starts.csv")}, key=lambda k: KINDS.index(k) if k in KINDS else 9)
        parts = {}
        for kind in names:
            d = [rows_of(folder, p.name[:-11]) for p in sorted(Path(folder).glob(f"{kind}-*-starts.csv"))]
            free = kind not in KINDS
            x = np.array([100 / 300 * ((e[:, 1] * (e[:, 3] > TODAY)).sum() - takes(e, TODAY, TODAY).sum() if free else (e[:, 1] * ((e[:, 2] == 1) & (e[:, 3] > TODAY))).sum()) for e in d])
            parts[kind] = x
            print(f"{Path(folder).name} {kind}, {len(x)} evenings: lock=both costs {{:+.2f}} ± {{:.2f}}; decisions it shuts {np.mean(np.concatenate([(e[:, 2] == 1) & (e[:, 3] > TODAY) for e in d])):.1%}".format(*mean_of([x])))
        if all(k in parts for k in KINDS[:3]):
            print(f"{Path(folder).name} the three kinds {{:+.2f}} ± {{:.2f}}".format(*mean_of([parts[k] for k in KINDS[:3]])))


if __name__ == "__main__":
    {"costume": costume, "pick": pick, "sum": cheat, "live": cheat, "ours": ours, "braver": braver, "gut": gut, "both": both}[sys.argv[1]](*sys.argv[2:])

"""Big bets: what people do, what our models foretell, and how much of the council's gain hangs on it (PLAN.md here).

    python3 read.py count DIR              step 1, from `big count`: DIR/faced.bin and DIR/people.csv
    python3 read.py draw DIR CASES [1000]  step 2's sample, for `big ask` and `big truth`: so many cases a cell at most
    python3 read.py truth DIR TRUTH.csv [1000]           the control of the way: the practice players less what their own strategies say
    python3 read.py control DIR ASKED.csv TRUTH.csv MAKER [400]   the maker's own kind of model about its own players
    python3 read.py ask DIR ASKED.csv OFF  step 2's tables and the rule; OFF: the control's figure, for the stricter reading
    python3 read.py halves DIR LEARN.txt CHECK.txt        step 4: the same sample, half of the people in each
    python3 read.py learned DIR CURVES.csv                the correction, both forms, from `big learn` on the first half
    python3 read.py check DIR ASKED.csv CORRECTED.csv     the check on the other half, from `big ask` without and with `--shy`
    python3 read.py gain ROWS.moves.csv... step 3: all files of one maker together
    python3 read.py chips DIR              step 4's one run in chips, from chips.sh: all three tables and the rule
    python3 read.py beside DIR             after the stop: the learned table, and all tables in the exam's seating; decides nothing
    python3 read.py streets DIR            beside it: the bets of more than three pots after the flop, by street, without and with the correction
    python3 read.py moves ROWS.moves.csv... beside it: which moves V1b's bets of more than three pots after the flop are

Needs numpy.
"""

import csv
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

FACED = np.dtype([("line", "<u4"), ("table", "<u4"), ("person", "<u4"), ("move", "u1"), ("street", "u1"), ("live", "u1"), ("did", "u1"),
                  ("entered", "u1"), ("none", "u1"), ("size", "<f4")])
# In pots. A chip or two of rounding don't lift a bet of the pot into the next class.
EDGES = np.array([0.6, 1, 1.5, 3, 6]) + 0.01
SIZES = ["up to 0.6", "0.6 to 1", "1 to 1.5", "1.5 to 3", "3 to 6", "more than 6"]
BIG = (3, 4, 5)
STREETS = ["before the flop", "flop", "turn", "river"]
FOLD, CALL, RAISE = 0, 2, 3
LEAST_CASES, LEAST_PEOPLE = 200, 30
KNOWN = 60
SEED, A_CELL, A_PERSON = 1_318_536, 1000, 2
KINDS = "GTDRP"
FOUR = "GTDR"
CLEAR, ERRORS, NEAR = 0.05, 2.5, 0.03


def clustered(influence, group):
    """The error of a sum whose parts are `influence`, where parts of one group go together."""
    _, at = np.unique(group, return_inverse=True)
    sums = np.bincount(at, influence)
    n = len(sums)
    return float((((sums - sums.mean()) ** 2).sum() * n / (n - 1)) ** 0.5) if n > 1 else float("inf")


def share(yes, rows):
    """(share, its error by table or by person, the larger one) of cases `rows` where `yes`."""
    p = yes.mean()
    parts = (yes - p) / len(yes)
    return p, max(clustered(parts, rows["table"]), clustered(parts, rows["person"]))


def load(folder):
    faced = np.fromfile(f"{folder}/faced.bin", dtype=FACED)
    people = np.genfromtxt(f"{folder}/people.csv", delimiter=",", names=True, dtype=int)
    return faced, people


def looseness(faced, people):
    """0, 1, 2 for the share of their other hands that somebody entered: under 20%, 20 to 30%, more. 9: not enough hands."""
    hands, entered = people["hands"][faced["person"]], people["entered"][faced["person"]]
    other = (entered - faced["entered"]) / np.maximum(hands - 1, 1)
    return np.where(hands < KNOWN, 9, np.digitize(other, [0.2, 0.3]))


def cells(faced, people):
    """(title, the rows of the table's cells) in the order of the page."""
    after, size = faced["street"] > 0, np.digitize(faced["size"], EDGES)
    loose = looseness(faced, people)
    yield "after the flop", after, size
    for street in (1, 2, 3):
        yield STREETS[street], faced["street"] == street, size
    yield "after the flop, two still in", after & (faced["live"] == 2), size
    yield "after the flop, three or more", after & (faced["live"] > 2), size
    for k, name in enumerate(["under 20%", "20 to 30%", "more than 30%"]):
        yield f"after the flop, enters {name} of hands", after & (loose == k), size
    yield "before the flop", ~after, size


def show_count(folder):
    faced, people = load(folder)
    print(f"{len(faced)} decisions against a bet, {len(people)} people, {len(np.unique(faced['table']))} tables")
    for title, where, size in cells(faced, people):
        print(f"\n{title}\n| Bet, in pots | Cases | People | Fold | Call | Raise | Stay in |\n| --- | --- | --- | --- | --- | --- | --- |")
        for k, name in enumerate(SIZES):
            rows = faced[where & (size == k)]
            who = len(np.unique(rows["person"]))
            if len(rows) < LEAST_CASES or who < LEAST_PEOPLE:
                print(f"| {name} | {len(rows)} | {who} | too few | | | |")
                continue
            fold, call, up = (rows["did"] == FOLD).mean(), (rows["did"] == CALL).mean(), (rows["did"] == RAISE).mean()
            stay, error = share((rows["did"] != FOLD).astype(float), rows)
            print(f"| {name} | {len(rows)} | {who} | {fold:.3f} | {call:.3f} | {up:.3f} | {stay:.3f} ± {error:.3f} |")


def scrambled(x):
    """A hash of whole numbers (splitmix64)."""
    x = (np.asarray(x, dtype=np.uint64) + np.uint64(SEED)) * np.uint64(0x9E3779B97F4A7C15)
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return x ^ (x >> np.uint64(31))


def pool(faced, people):
    """Whom we may ask about: decisions after the flop of people from whom P hasn't learned."""
    return faced[(faced["street"] > 0) & (people["learned"][faced["person"]] == 0)]


def drawn(rows, a_cell=A_CELL):
    """Up to so many cases of each street and size, at most two of a person in a cell."""
    size = np.digitize(rows["size"], EDGES)
    order = np.argsort(scrambled(rows["line"].astype(np.uint64) * np.uint64(256) + rows["move"]), kind="stable")
    keep = []
    for street in (1, 2, 3):
        for k in range(len(SIZES)):
            mine, taken = order[(rows["street"][order] == street) & (size[order] == k)], defaultdict(int)
            chosen = []
            for i in mine:
                if len(chosen) == a_cell:
                    break
                who = int(rows["person"][i])
                if taken[who] < A_PERSON:
                    taken[who] += 1
                    chosen.append(i)
            keep.extend(chosen)
    return rows[np.sort(np.array(keep, dtype=int))]


def draw(folder, out, a_cell=A_CELL):
    sample = drawn(pool(*load(folder)), int(a_cell))
    with open(out, "w") as f:
        f.writelines(f"{r['line']} {r['move']}\n" for r in sample)
    print(len(sample), "cases")


def told(path):
    """{(line, move): the numbers}, and the names of the numbers."""
    with open(path) as f:
        names = f.readline().strip().split(",")[2:]
        rows = [x.strip().split(",") for x in f]
    return {(int(r[0]), int(r[1])): np.array(r[2:], dtype=float) for r in rows}, names


def stays(numbers, names, kinds, notes=""):
    """The chance of staying in by the plain average of `kinds`; `notes="0"`: without notes."""
    return np.mean([1 - numbers[:, names.index(f"{k}{notes}f")] for k in kinds], axis=0)


def weights(sample, population):
    """By class of size: for each case its weight in the mean of the class, where a street counts by its share of all cases of the class."""
    size, all_sizes = np.digitize(sample["size"], EDGES), np.digitize(population["size"], EDGES)
    out = []
    for k in range(len(SIZES)):
        w = np.zeros(len(sample))
        whole = (all_sizes == k).sum()
        for street in (1, 2, 3):
            mine = (size == k) & (sample["street"] == street)
            if mine.any():
                w[mine] = ((all_sizes == k) & (population["street"] == street)).sum() / whole / mine.sum()
        out.append(w)
    return out


def mean_of(x, w, sample):
    """(mean, its error by table or by person, the larger one), within streets."""
    centred = np.zeros(len(x))
    for street in (1, 2, 3):
        mine = (w > 0) & (sample["street"] == street)
        if mine.any():
            centred[mine] = x[mine] - x[mine].mean()
    on = w > 0
    return float((x * w).sum()), max(clustered((centred * w)[on], sample[key][on]) for key in ("table", "person"))


def rule(less, by_size, sample):
    """(gap, error, the classes that count): seen less foretold, the plain mean of the classes of more than 1.5 pots with enough cases."""
    size = np.digitize(sample["size"], EDGES)
    counts = [k for k in BIG if (size == k).sum() >= LEAST_CASES]
    if not counts:
        return None
    parts = np.zeros(len(sample))
    gap = 0.0
    for k in counts:
        gap += mean_of(less, by_size[k], sample)[0] / len(counts)
        for street in (1, 2, 3):
            mine = (by_size[k] > 0) & (sample["street"] == street)
            if mine.any():
                parts[mine] = (less[mine] - less[mine].mean()) * by_size[k][mine] / len(counts)
    on = np.isin(size, counts)
    return gap, max(clustered(parts[on], sample[key][on]) for key in ("table", "person")), counts


def answers(sample, path):
    """What `big` wrote, case by case, and the names of the numbers."""
    by_case, names = told(path)
    numbers = np.array([by_case[int(r["line"]), int(r["move"])] for r in sample])
    assert np.isfinite(numbers).all()
    return numbers, names


def show_truth(folder, path, a_cell=A_CELL):
    sample = drawn(pool(*load(folder)), int(a_cell))
    numbers, names = answers(sample, path)
    less = (sample["did"] != FOLD) - numbers[:, names.index("still_in")]
    parts = (less - less.mean()) / len(less)
    print(f"{len(sample)} cases, stayed in less the true strategies: {less.mean():+.4f} ± {max(clustered(parts, sample[k]) for k in ('table', 'person')):.4f}")


def off(folder, asked, truth, maker, a_cell=400):
    """[(size, cases, what the players truly do less what their own kind foretells, error, the same without notes, error)]"""
    population = pool(*load(folder))
    sample = drawn(population, int(a_cell))
    (numbers, names), (true, of) = answers(sample, asked), answers(sample, truth)
    true, by_size, size = true[:, of.index("still_in")], weights(sample, population), np.digitize(sample["size"], EDGES)
    few = [(size == k).sum() < LEAST_CASES for k in range(len(SIZES))]
    return [(SIZES[k], (size == k).sum(), *mean_of(true - stays(numbers, names, maker), by_size[k], sample), *mean_of(true - stays(numbers, names, maker, "0"), by_size[k], sample))
            for k in range(len(SIZES)) if not few[k]]


def show_control(*x):
    for name, n, a, b, c, d in off(*x):
        print(f"{x[3]} about its own players, {name:9} {n:5} cases: truly less foretold {a:+.3f} ± {b:.3f}, without notes {c:+.3f} ± {d:.3f}")


def clear(gap, error, off=0.0):
    """The rule: so big, and so many errors. `off`: as much of it as the control has too."""
    return abs(gap - off) >= CLEAR and abs(gap) >= ERRORS * error


def show_ask(folder, path, off):
    population = pool(*load(folder))
    sample = drawn(population)
    numbers, names = answers(sample, path)
    seen = (sample["did"] != FOLD).astype(float)
    by_size, size = weights(sample, population), np.digitize(sample["size"], EDGES)
    print(f"{len(sample)} cases of {len(np.unique(sample['person']))} people; hands of notes: half of them {np.median(numbers[:, 0]):.0f} or more, {(numbers[:, 0] == 0).mean():.2f} none")
    for notes, title in (("", "with notes"), ("0", "without notes")):
        print(f"\nStaying in, {title}\n| Bet, in pots | Cases | Seen | " + " | ".join(KINDS) + " | Four kinds | Seen less foretold | With P too | Seen less foretold |")
        print("| --- " * (len(KINDS) + 7) + "|")
        for k, name in enumerate(SIZES):
            n, w = (size == k).sum(), by_size[k]
            if n < LEAST_CASES:
                print(f"| {name} | {n} | too few |")
                continue
            each = [f"{(stays(numbers, names, x, notes) * w).sum():.3f}" for x in KINDS]
            four, five = stays(numbers, names, FOUR, notes), stays(numbers, names, KINDS, notes)
            show = lambda x: "{:+.3f} ± {:.3f}".format(*mean_of(seen - x, w, sample))
            print(f"| {name} | {n} | {(seen * w).sum():.3f} | " + " | ".join(each) + f" | {(four * w).sum():.3f} | {show(four)} | {(five * w).sum():.3f} | {show(five)} |")
    four = stays(numbers, names, FOUR)
    print("\nBy street, with notes, seen less foretold by the four kinds\n| Bet, in pots | flop | turn | river |\n| --- | --- | --- | --- |")
    for k, name in enumerate(SIZES):
        out = []
        for street in (1, 2, 3):
            mine = (size == k) & (sample["street"] == street)
            w = mine / max(mine.sum(), 1)
            out.append("{:+.3f} ± {:.3f} ({})".format(*mean_of(seen - four, w, sample), mine.sum()) if mine.sum() >= LEAST_CASES else f"too few ({mine.sum()})")
        print(f"| {name} | " + " | ".join(out) + " |")
    found = rule(seen - four, by_size, sample)
    if found is None:
        return print("\nThe rule: too few cases")
    gap, error, counts = found
    says = lambda x: "clear" if x else "not clear"
    print(f"\nThe rule, over {', '.join(SIZES[k] for k in counts)}: seen less foretold {gap:+.4f} ± {error:.4f}, {abs(gap) / error:.1f} errors: {says(clear(gap, error))}. Less the control's {float(off):+.3f}: {gap - float(off):+.4f}, {says(clear(gap, error, float(off)))}")


def halves(rows):
    """Which half of the people each row belongs to: True for the half that is learned from."""
    return (scrambled(rows["person"]) >> np.uint64(7)) % np.uint64(2) == 0


def write_halves(folder, learn, check):
    sample = drawn(pool(*load(folder)))
    mine = halves(sample)
    for out, rows in ((learn, sample[mine]), (check, sample[~mine])):
        with open(out, "w") as f:
            f.writelines(f"{r['line']} {r['move']}\n" for r in rows)
        print(out, len(rows), "cases of", len(np.unique(rows["person"])), "people")


def bits(chance, seen):
    """What a forecast of staying in loses, case by case."""
    return -np.log2(np.clip(np.where(seen > 0, chance, 1 - chance), 1e-6, 1))


def bent(curves, grid, c):
    """The chance of staying in with c between two values of the grid; `curves`: by case and grid."""
    k = min(int(np.searchsorted(grid, c, side="right")) - 1, len(grid) - 2)
    part = (c - grid[k]) / (grid[k + 1] - grid[k])
    return curves[:, k] * (1 - part) + curves[:, k + 1] * part


def fitted(curves, grid, seen, w):
    """The c where the mean of the forecast is what was seen; 0 if it is below that already."""
    if (curves[:, 0] * w).sum() <= (seen * w).sum():
        return 0.0
    low, high = 0.0, float(grid[-1])
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if (bent(curves, grid, middle) * w).sum() > (seen * w).sum() else (low, middle)
    return round((low + high) / 2, 2)


def correction(curves, grid, sample, population):
    """({form: {kind: [c by size]}}, {form: the bits of the average, case by case}); `curves`: {kind: by case and grid}. "no": without a correction."""
    seen, size, by_size = (sample["did"] != FOLD).astype(float), np.digitize(sample["size"], EDGES), weights(sample, population)
    average = np.mean([curves[k] for k in FOUR], axis=0)
    one = [fitted(average, grid, seen, w) for w in by_size]
    forms = {"no": dict.fromkeys(FOUR, [0.0] * len(SIZES)), "one": dict.fromkeys(FOUR, one), "each": {k: [fitted(curves[k], grid, seen, w) for w in by_size] for k in FOUR}}
    lost = {}
    for name, c in forms.items():
        chance = np.zeros(len(sample))
        for s in range(len(SIZES)):
            here = size == s
            chance[here] = np.mean([bent(curves[k][here], grid, c[k][s]) for k in FOUR], axis=0)
        lost[name] = bits(chance, seen)
    return forms, lost


def words(c):
    """As `shy=` takes it."""
    each = {k: ":".join(f"{x:g}" for x in c[k]) for k in FOUR}
    return each["G"] if len(set(each.values())) == 1 else "_".join(k + x for k, x in each.items())


def show_learned(folder, path):
    population = pool(*load(folder))
    sample = drawn(population)
    sample = sample[halves(sample)]
    numbers, names = answers(sample, path)
    grid = np.array([float(x[1:]) for x in names if x[0] == "G"])
    curves = {k: numbers[:, [i for i, x in enumerate(names) if x[0] == k and x != "notes"]] for k in FOUR}
    forms, lost = correction(curves, grid, sample, population)
    for name, c in forms.items():
        less = lost[name] - lost["no"]
        error = max(clustered((less - less.mean()) / len(less), sample[k]) for k in ("table", "person"))
        print(f"{name:5} {lost[name].mean():.4f} bits a decision, less than without {less.mean():+.4f} ± {error:.4f}   shy={words(c)}")
    print("Goes on:", min(("one", "each"), key=lambda x: lost[x].mean()))


def show_check(folder, plain, corrected):
    population = pool(*load(folder))
    sample = drawn(population)
    sample = sample[~halves(sample)]
    seen, size, by_size = (sample["did"] != FOLD).astype(float), np.digitize(sample["size"], EDGES), weights(sample, population)
    (before, names), (after, _) = answers(sample, plain), answers(sample, corrected)
    was, now = stays(before, names, FOUR), stays(after, names, FOUR)
    print(f"{len(sample)} cases of {len(np.unique(sample['person']))} people\n| Bet, in pots | Cases | Seen | Without | Seen less foretold | With the correction | Seen less foretold |\n| --- | --- | --- | --- | --- | --- | --- |")
    show = lambda x, w: "{:+.3f} ± {:.3f}".format(*mean_of(seen - x, w, sample))
    for k, name in enumerate(SIZES):
        if (size == k).sum() < LEAST_CASES:
            print(f"| {name} | {(size == k).sum()} | too few |")
            continue
        w = by_size[k]
        print(f"| {name} | {(size == k).sum()} | {(seen * w).sum():.3f} | {(was * w).sum():.3f} | {show(was, w)} | {(now * w).sum():.3f} | {show(now, w)} |")
    for street in (1, 2, 3):
        big = (size >= BIG[0]) & (sample["street"] == street)
        print(f"over 1.5 pots, {STREETS[street]:5} ({big.sum()} cases): seen less foretold {(seen - was)[big].mean():+.3f} without, {(seen - now)[big].mean():+.3f} with")
    for name, x in (("without", was), ("with the correction", now)):
        gap, error, counts = rule(seen - x, by_size, sample)
        print(f"The rule's figure {name}, over {', '.join(SIZES[k] for k in counts)}: {gap:+.4f} ± {error:.4f}")
    less = bits(now, seen) - bits(was, seen)
    error = max(clustered((less - less.mean()) / len(less), sample[k]) for k in ("table", "person"))
    print(f"Bits a decision: {bits(was, seen).mean():.4f} without, {bits(now, seen).mean():.4f} with, less {less.mean():+.4f} ± {error:.4f}, {-less.mean() / error:.1f} errors")
    print("The check:", "holds" if abs(gap) <= NEAR and -less.mean() >= ERRORS * error else "doesn't hold")


SESSIONS, HANDS = 40, 300


def ours(r):
    """How big our own bet is: the chips after it over the pot before it; 0 where the move is none."""
    return int(r["move"][1:]) / max(int(r["pot"]), 1) if r["move"][0] == "R" else 0.0


def gains(paths):
    """{arm: {part: [bb/100 by session]}} and the number of moves by arm and part, all files together."""
    won, count = defaultdict(lambda: defaultdict(lambda: np.zeros(SESSIONS * len(paths)))), defaultdict(int)
    for i, path in enumerate(paths):
        with open(path) as f:
            for r in csv.DictReader(x for x in f if not x.startswith("#")):
                x, after = ours(r), int(r["street"]) > 0
                parts = ["all"] + [f"over {n:g} pots" for n in (1.5, 3) if x > n] + [f"over {n:g} pots, after the flop" for n in (1.5, 3) if x > n and after]
                for part in parts:
                    won[r["arm"]][part][i * SESSIONS + int(r["session"]) % SESSIONS] += float(r["bb"]) * 100 / HANDS
                    count[r["arm"], part] += 1
    return won, count


PARTS = ["all", "over 1.5 pots", "over 1.5 pots, after the flop", "over 3 pots", "over 3 pots, after the flop"]


def show_gain(paths):
    won, count = gains(paths)
    error = lambda x: x.std(ddof=1) / len(x) ** 0.5
    for arm, name in (("1", "today's council"), ("2", "V1b")):
        whole = won[arm]["all"].mean()
        print(f"{name}, {SESSIONS * len(paths)} sessions")
        for part in PARTS:
            x = won[arm][part]
            # A share of a gain that isn't clearly there says nothing.
            of_it = f"{x.mean() / whole:5.0%} of the gain" if whole > ERRORS * error(won[arm]["all"]) else "no clear gain to share out"
            print(f"  {part:30} {x.mean():+6.2f} ± {error(x):4.2f} bb/100, {count[arm, part]:5} moves, {of_it}")


def show_moves(paths, arm="2"):
    spec = importlib.util.spec_from_file_location("council_room_reader", Path(__file__).resolve().parents[1] / "room" / "room.py")
    room = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(room)
    won, count = defaultdict(lambda: np.zeros(SESSIONS * len(paths))), defaultdict(int)
    for i, path in enumerate(paths):
        with open(path) as f:
            for r in csv.DictReader(x for x in f if not x.startswith("#")):
                if r["arm"] == arm and ours(r) > 3 and int(r["street"]) > 0:
                    won[room.kind_of_move(r)][i * SESSIONS + int(r["session"]) % SESSIONS] += float(r["bb"]) * 100 / HANDS
                    count[room.kind_of_move(r)] += 1
    for kind, x in sorted(won.items(), key=lambda x: -abs(x[1].mean())):
        print(f"  {kind:45} {x.mean():+6.2f} ± {x.std(ddof=1) / len(x) ** 0.5:4.2f} bb/100, {count[kind]:4} moves")


TABLES = ["formula", "amateur", "folk"]


def edges(paths, sessions=120):
    """{session: bb/100 that the corrected council wins more, priced} at one table, on the same cards; `paths`: its rows from chips.sh."""
    priced = defaultdict(dict)
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                assert int(r["illegal"]) == 0, r
                if "=" in r["arm"]:
                    assert int(r["hands"]) == HANDS and int(r["session"]) not in priced["shy=" in r["arm"]], r
                    priced["shy=" in r["arm"]][int(r["session"])] = float(r["priced"]) * 100 / HANDS
    assert priced[True].keys() == priced[False].keys() == set(range(sessions)), f"{paths}: sessions are missing"
    return {k: priced[True][k] - priced[False][k] for k in sorted(priced[True])}


def verdict(by_table):
    """The plan's rule on {table: edges}: (the plain mean of the tables, its error, what follows)."""
    means = {k: (np.mean(x), np.std(x, ddof=1) / len(x) ** 0.5) for k, x in by_table.items()}
    mean, error = np.mean([m for m, _ in means.values()]), sum(e * e for _, e in means.values()) ** 0.5 / len(means)
    behind = [k for k, (m, e) in means.items() if m < -ERRORS * e]
    return mean, error, f"STOP, behind at {', '.join(behind)}" if behind else "ON THE LIST" if mean > ERRORS * error else "NOTHING SHOWN"


def show_chips(folder):
    by_table = {}
    for table in TABLES:
        paths = sorted(Path(folder).glob(f"chips-{table}-???.csv"))
        x = np.array(list(edges(paths).values()))
        by_table[table] = x
        won, count = gains([p.with_suffix(".moves.csv") for p in paths])
        part = "over 3 pots"
        big = won["2"][part] - won["1"][part]
        print(f"{table:8} {x.mean():+6.2f} ± {x.std(ddof=1) / len(x) ** 0.5:4.2f} bb/100 more with the correction; in bets over 3 pots {big.mean():+6.2f} ± {big.std(ddof=1) / len(big) ** 0.5:4.2f}, "
              f"{count['1', part]} such bets without, {count['2', part]} with")
        for p in paths:
            print("         " + "; ".join(x.split()[-4] + " ms a move " + ("with" if "shy=" in x else "without") for x in p.with_suffix(".txt").read_text().splitlines() if x.startswith("salt=")))
    mean, error, what = verdict(by_table)
    print(f"together {mean:+6.2f} ± {error:4.2f}: {what}")


def show_beside(folder):
    """The plan's last part. The folk's table had all four kinds from the start."""
    seats = {"without the related kinds": ["chips-formula", "chips-amateur", "chips-learned", "chips-folk"], "all four kinds, as in the exam": ["all-formula", "all-amateur", "all-learned", "chips-folk"]}
    for title, names in seats.items():
        by_table = {n: np.array(list(edges(sorted(Path(folder).glob(f"{n}-???.csv"))).values())) for n in names}
        print(f"{title}: " + ", ".join(f"{n.split('-')[1]} {x.mean():+.2f} ± {x.std(ddof=1) / len(x) ** 0.5:.2f}" for n, x in by_table.items()))
        mean, error, _ = verdict(by_table)
        print(f"  the plain mean {mean:+.2f} ± {error:.2f}")


def by_street(paths):
    """{(street, arm): [bb/100 by session]} and {(street, arm): bets} for our bets of more than three pots after the flop."""
    won, count = defaultdict(lambda: np.zeros(SESSIONS * len(paths))), defaultdict(int)
    for i, path in enumerate(paths):
        with open(path) as f:
            for r in csv.DictReader(x for x in f if not x.startswith("#")):
                if ours(r) > 3 and int(r["street"]) > 0:
                    won[int(r["street"]), r["arm"]][i * SESSIONS + int(r["session"]) % SESSIONS] += float(r["bb"]) * 100 / HANDS
                    count[int(r["street"]), r["arm"]] += 1
    return won, count


def show_streets(folder):
    print("| Table | Street | Without: bets | bb/100 | bb a bet | With: bets | bb/100 | bb a bet | Difference |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for table in TABLES:
        won, count = by_street(sorted(Path(folder).glob(f"chips-{table}-???.moves.csv")))
        for a in "12":
            won[0, a], count[0, a] = sum(won[s, a] for s in (1, 2, 3)), sum(count[s, a] for s in (1, 2, 3))
        for street in (1, 2, 3, 0):
            cells = [f"{count[street, a]} | {won[street, a].mean():+.2f} | {won[street, a].sum() * HANDS / 100 / max(count[street, a], 1):+.1f}" for a in "12"]
            less = won[street, "2"] - won[street, "1"]
            print(f"| {table} | {STREETS[street] if street else 'all three'} | {' | '.join(cells)} | {less.mean():+.2f} ± {less.std(ddof=1) / len(less) ** 0.5:.2f} |")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    {"count": show_count, "draw": draw, "truth": show_truth, "control": show_control, "halves": write_halves, "learned": show_learned, "check": show_check, "ask": show_ask, "gain": lambda *x: show_gain(x), "chips": show_chips, "beside": show_beside, "streets": show_streets, "moves": lambda *x: show_moves(x)}[what](*rest)
